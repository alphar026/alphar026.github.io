"""Make a standalone study from the previous standalone preview; preserve its embedded demo and fonts."""
from pathlib import Path
import re
import sys
root=Path(__file__).resolve().parents[1]
old=Path(sys.argv[1]).read_text()
css=(root/'assets/style.css').read_text()
# The previous file has the same fonts embedded; preserve that CSS and append only the new rules.
extra_css=css.split('/* Temporal palimpsest:',1)[1]
old=old.replace('</style>', '/* Temporal palimpsest:'+extra_css+'</style>',1)
figure=re.search(r'<figure class="hero-photo enter">.*?</figure>',(root/'index.html').read_text(),re.S).group()
figure=figure.replace("{{ '/assets/atlas/index.json' | relative_url }}","assets/atlas/index.json")
old=re.sub(r'<figure class="hero-photo enter">.*?</figure>',lambda _:figure,old,count=1,flags=re.S)
new_js=(root/'assets/cartography.js').read_text()
old=re.sub(r'<script>/\* One coupled field:.*?</script>',lambda _:'<script>'+new_js+'</script>',old,count=1,flags=re.S)
old=old.replace('Interactive study · fictional archive growth, real neural relationships','Interactive study · fictional archive growth, real neural relationships')
if len(sys.argv)>3:
 data=Path(sys.argv[3]).read_text().replace('</','<\\/')
 old=re.sub(r'<script>window\.atlasPreview=.*?</script>',lambda _: '<script>window.atlasPreview='+data+'</script>',old,count=1,flags=re.S)
 old=old.replace('Interactive study · fictional archive growth, real neural relationships','Interactive study · 351 fictional entries, real neural relationships')
Path(sys.argv[2]).write_text(old)
