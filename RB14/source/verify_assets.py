"""Cross-check neutral car, packed scene, real-time levels, credits and photographs."""
from pathlib import Path
import hashlib,json,zipfile,struct
from PIL import Image
from collections import Counter
from urllib.parse import unquote
from html.parser import HTMLParser
here=Path(__file__).resolve().parents[1]
top=here.parent
report={}
def digest(p):
 with p.open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def read(p):return json.loads((here/p).read_text())
def measure(p):
 with Image.open(p) as im:
    im.verify()
 with Image.open(p) as im:
    im.thumbnail((160,160))
    lo,hi=im.convert('L').getextrema()
    assert hi-lo>42,p
 with Image.open(p) as im:return list(im.size)
def validate():
 with zipfile.ZipFile(here/'original/2018-redbull-rb14.zip') as z:
    assert not z.testzip()
    for n in z.namelist():
        if not n.endswith('/'):assert z.read(n)==(here/'original'/n).read_bytes()
 track=read('checks/game/data.json')
 for key,code in [('RB14','rb14_33'),('RB14D','rb14_03')]:
    glb=here/(key+'.glb')
    blend=here/(key+'.blend')
    validation=read(f'checks/{key}-validation.json')
    native=read(f'checks/{key}-native.json')
    clearance=read(f'checks/{key}-clearance.json')
    item=track['models'][code]
    assert not validation['errors'] and not validation['warnings']
    assert not any(clearance.values())
    assert digest(glb)==item['source']
    assert validation['triangles']==item['triangles'][-1]
    assert all(a<b for a,b in zip(item['triangles'],item['triangles'][1:]))
    assert len(native['images'])==validation['textures']
    assert all(not q['errors'] for q in native['controls'])
    with glb.open('rb') as f:
        h=f.read(20);doc=json.loads(f.read(struct.unpack_from('<I',h,12)[0]));buf=f.read()[8:]
    maps={}
    for im in doc['images']:
        v=doc['bufferViews'][im['bufferView']];start=v.get('byteOffset',0)
        maps[im['name']]=hashlib.sha256(buf[start:start+v['byteLength']]).hexdigest()
    wall='white' if key=='RB14D' else 'soft'
    assert digest(here/'textures'/wall/'Sidewall.png') in maps.values()
    assert digest(top/'W11/textures/Slick.png') in maps.values()
    assert not any('Cinturato' in m['name'] for m in doc['meshes'])
    for path in ('Disruptobull.png','Disruptobull_Film.png'):
        assert (digest(here/'livery'/path) in maps.values())==(key=='RB14D')
    assert (digest(here/'textures/Race26.png') in maps.values())==(key=='RB14')
    assert not any('FrontFlap' in m['name'] for m in doc['nodes'])
    assert len([m for m in doc['nodes'] if m['name'].startswith('Link') and 'mesh' not in m])==27
    record=report[key]=dict(glb=digest(glb),blend=digest(blend),triangles=item['triangles'],packedMaps=len(native['images']),sidewall=wall,images={})
    for name in 'Hero Driver Headgear DRS Closed Left Right HeadOn Back Overhead Tail Halo Front Inlet Rim Brake Service Suspension Rear Cabin Airbox'.split():
        loc=here/'previews'/key
        record['images'][name]=measure(loc/(name+'.png'))
        for p in [loc/(name+'.jpg'),loc/'small'/(name+'.jpg')]:measure(p)
    for name in ('hero','dashboard','tyre','drs','left','right','top','driver','brake','tail','wing','front','inlet','quarter','rear'):
        measure(here/'previews/game'/f'{key.lower()}-{name}.jpg')
    for name in ('html',):
        assert (top/'Play'/f'{key}.{name}').stat().st_size>200_000_000
    assert (top/'Garage/previews'/(key.lower()+'.jpg')).is_file()
    assert (top/'Hall/plates'/(key.lower()+'-small.webp')).is_file()
 for entry in [*track['models'].values(),track['bundle']]:
    p=top/'Garage/data'/(entry['key']+'.js')
    assert p.stat().st_size==entry['payloadBytes'],(p,p.stat().st_size,entry['payloadBytes'])
 for name in read('source/cameras.json'):
    base=here/'checks/matched'
    assert measure(base/(name+'-car.jpg'))==measure(base/(name+'-photo.jpg'))
    measure(base/(name+'.jpg'))
 report['shared']=track['bundle']
 report['gameFilesBytes']=track['total']
 report['mipBytes']=track['jointTextureBytes']
 report['matched']=list(read('source/cameras.json'))
 (here/'checks/delivery.json').write_text(json.dumps(report,indent=2))
 print('Verified both builds and their game banks.')
if __name__=='__main__':validate()
