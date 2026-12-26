"""Local file URLs in the shipped project, including the Markdown credits."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import sys,re,json
top=Path(sys.argv[1]).resolve()
checked=[]
def check(asset,href):
    url=urlsplit(href)
    if url.scheme in ('http','https','data','blob','mailto') or not url.path:return
    assert not url.netloc and not url.scheme,href
    p=(asset.parent/unquote(url.path)).resolve()
    assert p.is_relative_to(top) and p.is_file(),(str(asset.relative_to(top)),href)
    checked.append(str(p.relative_to(top)))
class Links(HTMLParser):
    def handle_starttag(self,tag,attrs):
        for key,value in attrs:
            if key in ['src','href','poster'] and value:check(self.asset,value)
for p in top.rglob('*'):
    if not p.is_file() or any(part in ('node_modules','work','.git') for part in p.relative_to(top).parts):continue
    if p.suffix=='.md':
        for link in re.findall(r'\]\(([^)]+)\)',p.read_text()):check(p,link)
    elif p.suffix=='.html' and p!=top/'index.html':
        parser=Links();parser.asset=p;parser.feed(p.read_text());parser.close()
    elif p.suffix=='.css':
        for link in re.findall(r'url\([\x22\x27]?([^\x22\x27)]+)',p.read_text()):check(p,link)
doc=(top/'index.html').read_bytes()
for href in re.findall(rb'\s(?:src|href)\s*=\s*["\x27]([^"\x27]{1,156})',doc):
    check(top/'index.html',href.decode())
assert b'href="SF26/index.html"' in doc and b'href="Hall/index.html"' not in doc
assert doc.count(b'// SF26 car module begin')==doc.count(b'// SF26 car module end')==1
assert b"script.src='Garage/data/'+id+'.js'" in doc
for name in ['ferrari_sf26_44','mercedes_w17','cadillac_mac26','mercedes_w14','lotus_e20','rb22_03','audi_r26','audi_r26_27']:
    check(top/'index.html','Garage/data/'+name+'.js')
for p in (top/'Play').glob('SF26*.html'):
    assert p.read_bytes()==(top/'SF26/game/entries'/p.name).read_bytes().replace(b'../../../index.html#sf26',b'../index.html#sf26')
print('Local links OK',len(checked),'references')
