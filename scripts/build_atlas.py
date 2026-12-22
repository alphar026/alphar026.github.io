"""Offline multilingual semantic graph and immutable observed archive states."""
from pathlib import Path
import argparse, datetime as dt, hashlib, json, os, re
import numpy as np
import yaml
from relations import Analyzer, relation, TYPES, DIRECTED, METHOD, NLI_REVISION

ROOT=Path(__file__).resolve().parents[1]
MODEL="intfloat/multilingual-e5-small"
REVISION="614241f622f53c4eeff9890bdc4f31cfecc418b3"
WEIGHTS="onnx/model_qint8_avx512_vnni.onnx"
CATEGORIES=("research","writing","photography","poetry","music")
THRESHOLD=.84
VERSION=4

def read(path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default
def write(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_suffix(".tmp")
    temp.write_text(json.dumps(data,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
    temp.replace(path)
def digest(obj):
    return hashlib.sha256(json.dumps(obj,ensure_ascii=False,sort_keys=True).encode()).hexdigest()
def entries(root):
    out=[]
    for category in (yaml.safe_load((root/"_config.yml").read_text(encoding="utf-8")).get("collections") or CATEGORIES):
        for f in sorted((root/("_"+category)).rglob("*.md")):
            parts=re.split(r"^---\s*$",f.read_text(encoding="utf-8"),maxsplit=2,flags=re.M)
            if len(parts)!=3: continue
            m=yaml.safe_load(parts[1]) or {}
            if m.get("published") is not True or m.get("alt") == "Illustrative design preview, not original work": continue
            title=str(m.get("title") or ("Untitled photograph" if category=="photography" else f.stem))
            text="\n".join([title,str(m.get("summary") or ""),str(m.get("semantic_description") or ""),str(m.get("transcript") or ""),parts[2]])
            out.append(dict(id=f.relative_to(root).as_posix(), title=title, category=category,date=str(m.get("date") or "")[:10],url=f"/{category}/{f.stem}/",text=text,metadata={k:m.get(k) for k in ("cover","gallery","audio","video","format","featured","order","alt")},manual=m.get("connections") or [],reject=m.get("rejected_connections") or [],typed=m.get("typed_connections") or []))
    return sorted(out,key=lambda x:x["id"])

class Encoder:
    def __init__(self, model_dir=None):
        from tokenizers import Tokenizer
        import onnxruntime as ort
        if model_dir:
            tokenizer=Path(model_dir)/"tokenizer.json"
            weights=Path(model_dir)/"model.onnx"
        else:
            from huggingface_hub import hf_hub_download
            tokenizer=hf_hub_download(MODEL,"tokenizer.json",revision=REVISION)
            weights=hf_hub_download(MODEL,WEIGHTS,revision=REVISION)
        self.tokenizer=Tokenizer.from_file(str(tokenizer))
        self.tokenizer.enable_truncation(max_length=256)
        self.tokenizer.enable_padding(pad_id=1,pad_token="<pad>")
        opts=ort.SessionOptions(); opts.intra_op_num_threads=2;opts.inter_op_num_threads=1
        self.session=ort.InferenceSession(str(weights),sess_options=opts,providers=["CPUExecutionProvider"])
        self.names={x.name for x in self.session.get_inputs()}
    def encode(self,texts):
        result=[]
        for start in range(0,len(texts),12):
            batch=self.tokenizer.encode_batch(["passage: "+t for t in texts[start:start+12]])
            ids=np.array([e.ids for e in batch],dtype=np.int64)
            mask=np.array([e.attention_mask for e in batch],dtype=np.int64)
            lookup={"input_ids":ids,"attention_mask":mask,"token_type_ids":np.zeros_like(ids)}
            h=self.session.run(None,{k:lookup[k] for k in self.names})[0]
            v=(h*mask[...,None]).sum(axis=1)/mask.sum(axis=1)[:,None]
            v/=np.linalg.norm(v,axis=1,keepdims=True).clip(1e-9)
            result.extend(v.astype(np.float32))
        return np.array(result)

def embed(data,cache_path,model_dir=None):
    cache=read(cache_path,{})
    if cache.get("model")!=REVISION: cache={"model":REVISION,"vectors":{}}
    vectors=cache["vectors"]; keys=[digest(x["text"]) for x in data]
    # Encode long articles by overlapping word chunks; every chunk contributes.
    missing=list(dict.fromkeys(k for k in keys if k not in vectors))
    if missing:
        by_key=dict(zip(keys,data)); enc=Encoder(model_dir)
        for k in missing:
            words=by_key[k]["text"].split()
            chunks=[" ".join(words[i:i+110]) for i in range(0,max(1,len(words)),90)]
            v=enc.encode(chunks).mean(axis=0); v/=max(np.linalg.norm(v),1e-9)
            vectors[k]=v.round(7).tolist()
    write(cache_path,{"model":REVISION,"vectors":{k:vectors[k] for k in set(keys)}})
    return np.array([vectors[k] for k in keys],dtype=np.float32).reshape(len(keys),384)

def graph(data,v):
    ids={x["id"]:i for i,x in enumerate(data)}; manual=set(); rejected=set()
    for i,e in enumerate(data):
        for field, dest in [("manual",manual),("reject",rejected)]:
            for target in e[field]:
                j=ids.get(str(target))
                if j is not None and i!=j: dest.add(tuple(sorted((i,j))))
    picked={}
    # Bounded-memory all-entry nearest-neighbor comparison.
    for start in range(0,len(data),128):
        scores=v[start:start+128]@v.T
        for row,ss in enumerate(scores):
            i=start+row;ss[i]=-1
            candidates=0
            for j in np.argsort(-ss,kind="stable"):
                if ss[j]<THRESHOLD: break
                pair=tuple(sorted((i,int(j))))
                if pair in rejected or pair in manual: continue
                picked[pair]=max(picked.get(pair,0),float(ss[j]))
                candidates+=1
                if candidates==5: break
    chosen=set(picked)
    edges=[dict(a=data[i]["id"],b=data[j]["id"],weight=round(picked[i,j],5),kind="neural") for i,j in sorted(chosen)]
    edges.extend(dict(a=data[i]["id"],b=data[j]["id"],weight=1,kind="manual") for i,j in sorted(manual-rejected))
    # Editorial edges can exist without being nearest neighbors. Rejection always wins.
    by_pair={(e["a"],e["b"]):e for e in edges}
    for i,item in enumerate(data):
        for t in item.get("typed",[]):
            if not isinstance(t,dict):continue
            j=ids.get(str(t.get("target")))
            kind=t.get("type")
            if j is None or i==j or kind not in TYPES or kind=="uncertain" or tuple(sorted((i,j))) in rejected:continue
            if kind=="influence" and not str(t.get("note") or "").strip():continue
            a,b=sorted((item["id"],data[j]["id"]))
            e=by_pair.get((a,b))
            if e is None:
                e=dict(a=a,b=b,weight=1,kind="manual");edges.append(e);by_pair[a,b]=e
            direction=("ab" if item["id"]==a else "ba") if kind in DIRECTED else None
            r=relation(kind,"editorial",a,b,direction=direction,note=str(t.get("note") or "")[:500])
            if r not in e.setdefault("editorial",[]):e["editorial"].append(r)
    return edges

def dynamics(edge):
    """Signed couplings: attraction vs tension. Scores are confidence, not truth."""
    positive=.55*edge["weight"];negative=0;extension=0
    for r in edge.get("relations",[]):
        typ=r["type"];score=r.get("score",1 if r["source"] in ("editorial","manual") else .45)
        if typ in ("contradiction","opposition"):negative=max(negative,score*(1.25 if typ=="contradiction" else 1.05))
        elif typ in ("entailment","equivalence","support","complementarity"):positive+=.40*score
        elif typ in ("analogy","extension","influence","reference"):extension+=.38*score
    return dict(attraction=round(min(1.6,positive),5),repulsion=round(min(1.6,negative),5),growth=round(min(1,extension),5))

def layout(data,v,edges,previous=None):
    n=len(data)
    if not n:return []
    if n==1: xy=np.array([[.54,.43]])
    else:
        z=v-v.mean(axis=0); u,s,_=np.linalg.svd(z,full_matrices=False)
        xy=u[:,:2]*s[:2]
        if xy.shape[1]<2:xy=np.pad(xy,((0,0),(0,2-xy.shape[1])))
        for d in range(2):
            k=np.argmax(abs(xy[:,d]))
            if xy[k,d]<0:xy[:,d]*=-1
        xy=xy/np.maximum(np.max(abs(xy),axis=0),1e-8)*[.34,.32]+[.5,.5]
    old={x["id"]:x["position"] for x in (previous or {}).get("entries",[]) if "position" in x}
    for i,e in enumerate(data):
        if e["id"] in old: xy[i]=.42*xy[i]+.58*np.array(old[e["id"]])
        # stable slight jitter for exact or near-duplicate embeddings
        h=int(digest(e["id"])[:8],16);xy[i]+=[((h%997)/997-.5)*.024,(((h//997)%997)/997-.5)*.024]
    # Sparse spring graph gives semantic and explicit links influence on positions.
    ids={e["id"]:i for i,e in enumerate(data)}
    ea=np.array([ids[e["a"]] for e in edges],dtype=int);eb=np.array([ids[e["b"]] for e in edges],dtype=int)
    weights=np.array([e.get("dynamics",{}).get("attraction",e["weight"]) for e in edges]); repulsion=np.array([e.get("dynamics",{}).get("repulsion",0) for e in edges]); anchor=xy.copy()
    for _ in range(16):
        d=xy[eb]-xy[ea]
        r=np.linalg.norm(d,axis=1)
        # Repelling signed edges retain thematic proximity but take a longer rest distance.
        force=d*(.018*weights[:,None]) if len(weights) else d
        if len(weights):force-=.016*repulsion[:,None]*d/np.maximum(r[:,None],.025)*np.maximum(0,.30-r[:,None])
        delta=(anchor-xy)*.08
        np.add.at(delta,ea,force);np.add.at(delta,eb,-force)
        xy=np.clip(xy+np.clip(delta,-.025,.025),.08,.92)
    return xy.round(6).tolist()

def content_hash(data):
    return digest([(e["id"],e["title"],e["date"],e["text"],e["manual"],e["reject"],e.get("typed",[]),e.get("metadata",{})) for e in data])

def snapshot(data,v,previous=None,analyzer=None):
    edges=graph(data,v)
    if analyzer is None:raise ValueError("A real NLI analyzer is required for v4 states")
    analyzer.analyze(data,edges)
    for e in edges:
        e["relations"].extend(e.pop("editorial",[]))
        e["dynamics"]=dynamics(e)
    positions=layout(data,v,edges,previous)
    public=[{k:e[k] for k in ("id","title","category","date","url")}|{"position":p} for e,p in zip(data,positions)]
    h=content_hash(data)
    return {"version":VERSION,"model":MODEL,"revision":REVISION,"relationModel":analyzer.signature,"contentHash":h,"entries":public,"edges":edges,"seed":int(h[:8],16)}

def build(root,cache,model_dir=None,at=None,nli_dir=None,argument_model=None,argument_limit=8):
    dest=root/"assets/atlas";index_path=dest/"index.json"
    index=read(index_path,{"version":VERSION,"history":[]})
    previous=read(dest/index["history"][-1]["file"],{}) if index["history"] else None
    data=entries(root)
    analyzer=Analyzer(cache.parent/"relations.json",lambda:Encoder(model_dir),nli_dir,argument_model,argument_limit,dest/"argument-proposals.json")
    if previous and previous.get("contentHash")==content_hash(data) and previous.get("revision")==REVISION and previous.get("version")==VERSION and previous.get("relationModel")==analyzer.signature:
        print("No archive change:",len(data),"entries");return previous
    v=embed(data,cache,model_dir)
    snap=snapshot(data,v,previous,analyzer)
    at=at or dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    name=f"state-{len(index['history'])+1:05d}-{snap['contentHash'][:12]}.json"
    write(dest/name,snap)
    index["version"]=VERSION
    index["history"].append({"at":at,"file":name,"entries":len(data),"edges":len(snap["edges"])})
    write(index_path,index)
    print(f"Recorded {name}: {len(data)} entries, {len(snap['edges'])} edges")
    return snap

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--root",type=Path,default=ROOT);p.add_argument("--cache",type=Path,default=ROOT/".atlas-cache/embeddings.json");p.add_argument("--model-dir",type=Path,default=os.environ.get("ATLAS_MODEL_DIR"))
    p.add_argument("--nli-dir",type=Path,default=os.environ.get("ATLAS_NLI_DIR"))
    p.add_argument("--argument-model",default=os.environ.get("ATLAS_ARGUMENT_MODEL"))
    p.add_argument("--argument-limit",type=int,default=8)
    args=p.parse_args();build(args.root,args.cache,args.model_dir,nli_dir=args.nli_dir,argument_model=args.argument_model,argument_limit=max(0,args.argument_limit))
