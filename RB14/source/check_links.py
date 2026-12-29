"""Resolve local navigation, media and credit links in the deliverable."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import json,re
rb=Path(__file__).resolve().parents[1]
pages=[]
for folder in [rb,rb/'livery',rb/'crew',rb/'game']:
 pages.extend(sorted(p for p in folder.iterdir() if p.is_file() and p.suffix in ('.html','.md')))
class Links(HTMLParser):
 def __init__(self):
    super().__init__();self.links=[]
 def handle_starttag(self,tag,attrs):
    for key,v in attrs:
        if key in ['href','src','poster'] and v:self.links.append(v)
report={}
for p in pages:
 s=p.read_text()
 if p.suffix=='.html':
    doc=Links();doc.feed(s);links=doc.links
 else:
    links=re.findall(r'\]\(([^)\n]+)\)',s)
 local=[]
 for href in links:
    url=urlsplit(href)
    if url.scheme or url.netloc or not url.path:continue
    dest=p.parent/unquote(url.path)
    local.append((url.path,dest.exists()))
 missing=[a for a,b in local if not b]
 report[str(p.relative_to(rb))]=dict(local=len(local),missing=missing)
 if missing:print(p.name,missing)
(rb/'checks/navigation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
assert not any(x['missing'] for x in report.values())
print('PASS',len(report),'pages',sum(x['local'] for x in report.values()),'links')
