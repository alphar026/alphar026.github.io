"""Atelier local editor. No external API credentials or network listener."""
import argparse, datetime as dt, hashlib, http.server, io, json, mimetypes, os, re, secrets, shutil, subprocess, sys, threading, urllib.parse, uuid, webbrowser
from pathlib import Path
import yaml
from PIL import Image, ImageOps
try:
    import pillow_heif
    pillow_heif.register_heif_opener()
except ImportError:
    pass

HERE=Path(__file__).resolve().parent
ROOMS=('photography','poetry','music','writing','research','books','learning','visual-arts')
IMG={'.jpg','.jpeg','.png','.webp','.gif','.heic','.heif'}
AUDIO={'.mp3','.wav','.m4a','.ogg','.flac'}
VIDEO={'.mp4','.webm','.mov'}
MAX=45*1024*1024
LOCK=threading.RLock()
TOKEN=secrets.token_urlsafe(32)
ROOT=HERE.parent
STORE=None
GIT=None
def atomic(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_name('.'+path.name+'.'+secrets.token_hex(5)+'.tmp')
    temp.write_bytes(data)
    os.replace(temp,path)
def split(path):
    raw=path.read_bytes()
    s=raw.decode('utf-8-sig')
    m=re.match(r'^---\s*\r?\n(.*?)\r?\n---[^\S\r\n]*(?:\r?\n|$)(.*)$',s,re.S)
    if not m: raise ValueError('Entrada sin frontmatter YAML: '+path.name)
    data=yaml.safe_load(m[1]) or {}
    if not isinstance(data,dict): raise ValueError('Metadatos no válidos')
    return data,m[2],hashlib.sha256(raw).hexdigest()
def path_for(room,name):
    if room not in ROOMS or not re.fullmatch(r'[\w.-]+\.md',name,re.UNICODE) or name.startswith('.') or name=='introduction.md':
        raise ValueError('Entrada no editable o ruta inválida')
    p=ROOT/('_'+room)/name
    if p.resolve().parent!=(ROOT/('_'+room)).resolve(): raise ValueError('Ruta inválida')
    return p
def read_entries(room):
    if room not in ROOMS: raise ValueError('Disciplina no válida')
    result=[]
    for p in sorted((ROOT/('_'+room)).glob('*.md')):
        if p.name=='introduction.md': continue
        try:
            d,b,h=split(p)
            result.append(dict(name=p.name,data=d,body=b,hash=h))
        except Exception as e: result.append(dict(name=p.name,error=str(e)))
    return result
def git(*args,timeout=90):
    if not GIT: raise ValueError('Git no encontrado. Usa GitHub Desktop para publicar.')
    p=subprocess.run([GIT,*args],cwd=ROOT,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=timeout,env={**os.environ,'GIT_TERMINAL_PROMPT':'0'})
    if p.returncode: raise ValueError((p.stderr or p.stdout or 'Git error').strip()[-1600:])
    return p.stdout.strip()
def check_git():
    if git('branch','--show-current')!='main': raise ValueError('Selecciona main en GitHub Desktop.')
    if git('status','--porcelain'): raise ValueError('Hay cambios pendientes. Confírmalos o publícalos en GitHub Desktop antes de publicar desde Atelier.')
    git('fetch','origin','main')
    if git('rev-parse','HEAD')!=git('rev-parse','origin/main'):
        git('merge','--ff-only','origin/main')
        if git('rev-parse','HEAD')!=git('rev-parse','origin/main'):
            raise ValueError('Hay commits locales pendientes de subir. Usa Push origin en GitHub Desktop.')
def media_path(ref):
    if not isinstance(ref,str): raise ValueError('Referencia incorrecta')
    if ref.startswith('/draft-media/'):
        name=ref.split('/')[-1]
        if not re.fullmatch(r'[a-f0-9]{32}\.[a-z0-9]+',name): raise ValueError('Archivo inválido')
        f=STORE/'media'/name
        if not f.is_file(): raise ValueError('Archivo de borrador perdido')
        return f
    if ref.startswith('/assets/media/'):
        f=(ROOT/ref.lstrip('/')).resolve()
        if not f.is_relative_to((ROOT/'assets/media').resolve()): raise ValueError('Ruta inválida')
        return f
    return None
def validate(d,room):
    if room!='photography' and not str(d.get('title','')).strip(): raise ValueError('Escribe un título.')
    if room=='photography' and not (d.get('cover') or d.get('gallery')): raise ValueError('Agrega al menos una fotografía.')
    if room=='poetry' and not (d.get('poem') or d.get('body') or d.get('cover')): raise ValueError('Agrega el poema o la fotografía del libro.')
    for field,choices,default in [('atelier_font',('Georgia','Times New Roman','Arial','Instrument Serif'),'Georgia'),('atelier_align',('left','center','right'),'left'),('atelier_poetry_mode',('text','book','photo'),'text'),('atelier_layout',('single','diptych','triptych','grid','sequence'),'grid')]:
        if field in d and d[field] not in choices: d[field]=default
    for field,lo,hi,default in [('atelier_size',14,28,19),('atelier_leading',1.1,2.2,1.7),('atelier_gap',4,80,24)]:
        if field in d:
            try: d[field]=max(lo,min(hi,float(d[field])))
            except: d[field]=default
    if d.get('atelier_poetry_mode')=='book':
        if not d.get('poem'): raise ValueError('El libro recreado necesita texto.')
        if len(str(d.get('poem')).splitlines())>12 or len(str(d.get('poem')))>550: raise ValueError('El escenario fotográfico está optimizado para fragmentos breves (máximo 12 versos y 550 caracteres). Usa texto para poemas más largos.')
    if d.get('atelier_poetry_mode')=='photo' and not d.get('cover'): raise ValueError('Añade la fotografía de la página.')
def publish(payload):
    room=payload['room']; name=payload['name']; mode=payload.get('mode')
    if mode not in ('git','desktop'): raise ValueError('Modo no válido')
    p=path_for(room,name)
    if mode=='git': check_git()
    d=dict(payload['data']); b=str(payload.get('body',''))
    if p.exists():
        old,_,h=split(p)
        if h!=payload.get('hash'): raise ValueError('La entrada cambió desde que la abriste. Recarga y revisa tus cambios.')
        old.update(d); d=old
    elif payload.get('hash'): raise ValueError('La entrada ya no existe.')
    validate(d,room)
    d['published']=True
    d.setdefault('date',dt.date.today().isoformat())
    if room=='photography' and not str(d.get('title','')).strip(): d['title']='Untitled photograph'
    newfiles=[]
    def resolve(v):
        if isinstance(v,str) and v.startswith('/draft-media/'):
            f=media_path(v); dst=ROOT/'assets/media'/('atelier-'+f.name)
            if not dst.exists(): newfiles.append((f,dst))
            return '/assets/media/'+dst.name
        if isinstance(v,list): return [resolve(x) for x in v]
        if isinstance(v,dict): return {k:resolve(x) for k,x in v.items()}
        return v
    d=resolve(d)
    for field in ('cover','audio','video'):
        if d.get(field) and str(d[field]).startswith('/assets/media/') and not (media_path(d[field]).exists() or any(x[1]==media_path(d[field]) for x in newfiles)): raise ValueError('Archivo faltante: '+str(d[field]))
    for ref in d.get('gallery') or []:
        if isinstance(ref,str) and ref.startswith('/assets/media/') and not (media_path(ref).exists() or any(x[1]==media_path(ref) for x in newfiles)): raise ValueError('Archivo faltante: '+ref)
    # Preserve original metadata values not edited, write an atomic file.
    data=('---\n'+yaml.safe_dump(d,allow_unicode=True,sort_keys=False,width=1000)+'---\n'+b).encode('utf-8')
    for f,dst in newfiles: atomic(dst,f.read_bytes())
    atomic(p,data)
    result={'message':'Contenido preparado. En GitHub Desktop: Commit to main y Push origin.','name':name,'data':d,'body':b,'hash':hashlib.sha256(data).hexdigest(),'pushed':False,'prepared':True}
    if mode=='git':
        try:
            git('add','--',str(p.relative_to(ROOT)),*[str(dst.relative_to(ROOT)) for _,dst in newfiles])
            if git('diff','--cached','--name-only'): git('commit','-m','Atelier: '+str(d.get('title','Content'))[:100])
            git('push','origin','main')
            result.update(message='Enviado a GitHub. El sitio se actualizará cuando termine GitHub Actions.',pushed=True)
        except Exception as e: result['message']='Contenido guardado, pero Git no pudo completar la publicación. Abre GitHub Desktop y revisa los cambios (o Push origin). '+str(e)
    (STORE/'drafts'/f'{room}--{name}.json').unlink(missing_ok=True)
    return result
class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def send_data(self,status,content,mime='application/json'):
        if not isinstance(content,bytes): content=json.dumps(content,ensure_ascii=False,default=str).encode()
        self.send_response(status); self.send_header('Content-Type',mime); self.send_header('Content-Length',str(len(content))); self.send_header('Cache-Control','no-store'); self.send_header('X-Content-Type-Options','nosniff'); self.end_headers(); self.wfile.write(content)
    def auth(self):
        if self.headers.get('Host')!=f'127.0.0.1:{self.server.server_port}': raise ValueError('Host no autorizado')
        if self.headers.get('X-Atelier-Token')!=TOKEN: raise ValueError('Sesión no autorizada. Recarga Atelier.')
    def do_GET(self):
        try:
            u=urllib.parse.urlsplit(self.path); p=urllib.parse.unquote(u.path); q=urllib.parse.parse_qs(u.query)
            if self.headers.get('Host')!=f'127.0.0.1:{self.server.server_port}': return self.send_data(403,{'error':'Host no autorizado'})
            if p=='/':
                return self.send_data(200,(HERE/'index.html').read_text().replace('__TOKEN__',TOKEN).encode(),'text/html; charset=utf-8')
            if p in ('/app.js','/style.css'): return self.send_data(200,(HERE/p[1:]).read_bytes(),mimetypes.guess_type(p)[0])
            if p=='/instrument-serif.ttf': return self.send_data(200,(ROOT/'assets/fonts/instrument-serif.ttf').read_bytes(),'font/ttf')
            if p=='/book-scene.jpg': return self.send_data(200,(ROOT/'assets/atelier-book-scene.png').read_bytes(),'image/png')
            if p.startswith(('/draft-media/','/assets/media/')):
                f=media_path(p)
                if f and f.is_file(): return self.send_data(200,f.read_bytes(),mimetypes.guess_type(f)[0] or 'application/octet-stream')
            if p.startswith('/api/'):
                self.auth()
                if p=='/api/entries': return self.send_data(200,read_entries(q['room'][0]))
                if p=='/api/drafts':
                    room=q['room'][0]
                    if room not in ROOMS: raise ValueError('Disciplina inválida')
                    return self.send_data(200,[json.loads(x.read_text(encoding='utf-8')) for x in (STORE/'drafts').glob(room+'--*.json')])
            self.send_data(404,{'error':'No encontrado'})
        except Exception as e: self.send_data(400,{'error':str(e)})
    def do_POST(self):
        try:
            self.auth()
            n=int(self.headers.get('Content-Length','0'))
            if n<1 or n>MAX: raise ValueError('Archivo demasiado grande; máximo 45 MB por archivo.')
            raw=self.rfile.read(n)
            with LOCK:
                if self.path.startswith('/api/upload?'):
                    name=urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query)['name'][0]; ext=Path(name).suffix.lower()
                    if ext not in IMG|AUDIO|VIDEO: raise ValueError('Formato no compatible.')
                    if ext in IMG:
                        im=Image.open(io.BytesIO(raw)); im.verify()
                        if ext in {'.heic','.heif'}:
                            im=ImageOps.exif_transpose(Image.open(io.BytesIO(raw))).convert('RGB'); out=io.BytesIO(); im.save(out,'JPEG',quality=95,subsampling=0); raw=out.getvalue(); ext='.jpg'
                    f=STORE/'media'/(uuid.uuid4().hex+ext); atomic(f,raw)
                    return self.send_data(200,{'ref':'/draft-media/'+f.name})
                payload=json.loads(raw)
                if self.path=='/api/draft':
                    path_for(payload['room'],payload['name']); atomic(STORE/'drafts'/f"{payload['room']}--{payload['name']}.json",json.dumps(payload,ensure_ascii=False).encode()); return self.send_data(200,{'message':'Borrador privado guardado en tu equipo.'})
                if self.path=='/api/publish': return self.send_data(200,publish(payload))
                if self.path=='/api/discard':
                    path_for(payload['room'],payload['name']); (STORE/'drafts'/f"{payload['room']}--{payload['name']}.json").unlink(missing_ok=True); return self.send_data(200,{'message':'Borrador eliminado.'})
            self.send_data(404,{'error':'No encontrado'})
        except Exception as e: self.send_data(400,{'error':str(e)})
def main():
    global ROOT,STORE,GIT
    ap=argparse.ArgumentParser(); ap.add_argument('--root',type=Path,default=HERE.parent); ap.add_argument('--port',type=int,default=8765); ap.add_argument('--no-browser',action='store_true'); ap.add_argument('--store',type=Path); args=ap.parse_args()
    ROOT=args.root.resolve()
    if not (ROOT/'_config.yml').exists(): sys.exit('Copia _atelier dentro de tu repositorio Cartography.')
    STORE=args.store or Path.home()/'.cartography-atelier'/hashlib.sha256(str(ROOT).encode()).hexdigest()[:16]
    for x in ('drafts','media'): (STORE/x).mkdir(parents=True,exist_ok=True)
    GIT=shutil.which('git')
    if not GIT and os.name=='nt':
        paths=sorted((Path(os.environ.get('LOCALAPPDATA',''))/'GitHubDesktop').glob('app-*/resources/app/git/cmd/git.exe'),reverse=True)
        if paths: GIT=str(paths[0])
    srv=http.server.ThreadingHTTPServer(('127.0.0.1',args.port),Handler)
    url=f'http://127.0.0.1:{srv.server_port}/'; print('Atelier:',url,flush=True)
    if not args.no_browser: threading.Timer(.35,lambda:webbrowser.open(url)).start()
    try: srv.serve_forever()
    except KeyboardInterrupt: pass
if __name__=='__main__': main()
