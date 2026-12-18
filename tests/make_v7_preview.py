"""Generate a standalone reference preview using embedded fictional evidence-bearing data."""
from pathlib import Path
import sys,re,json
root=Path(__file__).resolve().parents[1]
old=Path(sys.argv[1]).read_text()
css=(root/'assets/style.css').read_text().split('/* Optional inspection,',1)[1]
old=old.replace('</style>','/* Optional inspection,'+css+'</style>',1)
js=(root/'assets/cartography.js').read_text()
old,n=re.subn(r'<script>/\* One coupled field:.*?</script>',lambda _: '<script>'+js+'</script>',old,count=1,flags=re.S)
assert n==1
data=json.dumps(json.loads(Path(sys.argv[3]).read_text()),ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
old,n=re.subn(r'<script>window\.atlasPreview=.*?</script>',lambda _: '<script>window.atlasPreview='+data+'</script>',old,count=1,flags=re.S)
assert n==1
old=old.replace('Interactive study · 351 fictional entries, real neural relationships','Interactive study · fictional archive growth, neural relations and curated annotations')
Path(sys.argv[2]).write_text(old)
