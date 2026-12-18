from pathlib import Path
import json, re
import yaml
root=Path(__file__).resolve().parents[1]
config=yaml.safe_load((root/'_config.yml').read_text())
entries=[]
for category in config['collections']:
    for p in sorted((root/('_'+category)).glob('*.md')):
        parts=re.split(r'^---\s*$',p.read_text(encoding='utf-8'),maxsplit=2,flags=re.M)
        meta=yaml.safe_load(parts[1]); body=parts[2].strip()
        if meta.get('published') is False: continue
        entries.append(dict(id=f'{category}/{p.stem}',title=meta['title'],category=category,summary=meta.get('summary',''),body=body,relations=meta.get('relations',[]),date=meta.get('date'),url=f'/{category}/{p.stem}/'))
assert len({e['id'] for e in entries})==len(entries)
print(json.dumps(entries,ensure_ascii=False,default=str,indent=2))
