"""Check all offline editions, their startup settings and all local links."""
from pathlib import Path
import re,zipfile
from wing_views import WING_START,WING_VIEWS
root=Path(__file__).resolve().parents[2]
car=root/'MP421'
for href in re.findall(r'\]\(([^)]+)\)',(car/'README.md').read_text())+re.findall(r'href="([^"]+)"',(car/'livery.html').read_text()):
    if not href.startswith(('http','#')):assert (car/href.split('#')[0]).exists(),href
game=(root/'index.html').read_bytes()
for block in (WING_START,WING_VIEWS):
    assert game.count(block.encode())==1,'Obsolete wing cameras'
for suffix in ('right','left','gap','inner','outer','middle-right','middle-left'):
    assert '#mp421-wing-'+suffix+"'" in WING_START
assert b'wing:inspectWing,wingInMotion,' in game
for name in ('chrome.js','studio.js','wing_mirror.js'):
    assert (car/'source'/name).read_bytes().strip() in game, name
for page in (car/'compare.html',car/'wing.html',root/'Play/MP421-Front.html',root/'Play/MP421-Wing.html',root/'Play/MP421-Middle.html'):
    target=re.search(r'href="([^"]+)"',page.read_text())[1].split('#')[0]
    assert (page.parent/target).is_file(),target
for name,choice in [('MP421',5),('RB20',4),('W11',3),('ValeDourado',3)]:
    archive=root/'Play'/(name+'.zip')
    html=(root/'index.html') if name=='ValeDourado' else archive.with_suffix('.html')
    with zipfile.ZipFile(archive) as z:
        assert z.namelist()==[html.name]
        src=z.read(html.name)
    assert src==html.read_bytes(),name
    assert f'let selection=initialCar>=0?initialCar:{choice};'.encode() in src
    if choice!=3:
        src=src.replace(b"vale-dourado.1997.garage."+name.lower().encode()+b"'", b"vale-dourado.1997.garage'")
        src=src.replace(f'let selection=initialCar>=0?initialCar:{choice};'.encode(),b'let selection=initialCar>=0?initialCar:3;')
        src=src[:src.index(b'<title>')]+game[game.index(b'<title>'):game.index(b'</title>')]+src[src.index(b'</title>'):]
    assert src==game,name
    print(name,'OK',flush=True)
