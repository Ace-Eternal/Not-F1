"""Integrate the same X-01 source in the lazy-loading offline page.
Keep its other three car blobs and their existing inflate routine unchanged."""
from pathlib import Path
import base64,json,sys,tempfile,os
root=Path(__file__).resolve().parents[2]
file=root/'Play/ValeDourado-Offline.html'
stamp=file.stat().st_mtime_ns
prefix,tag,body=file.read_bytes().rpartition(b'<script>')
assert tag and b'async function loadCarData(index)' in body
s=body.decode('ascii')
full=(root/'index.html').read_bytes().rpartition(tag)[2].decode()
def part(source,a,b):
    start=source.index(a);return source[start:source.index(b,start+len(a))]
def replace(a,b):
    global s
    assert s.count(a)==1,(a[:55],s.count(a))
    s=s.replace(a,b)
def block(a,b,fn=lambda x:x):
    replace(part(s,a,b),fn(part(full,a,b)))
if 'const x01Start=' not in s:
    replace('rb20|w11|mp421)', 'rb20|w11|mp421|x01)')
    replace("['w11','rb20','mp421'],factories=[makeW11,makeRB20,makeMP421]", "['w11','rb20','mp421','x01'],factories=[makeW11,makeRB20,makeMP421,makeX01]")
    replace('const nextVehicle=[1,2,0];','const nextVehicle=[3,2,0,1];\n'+part(full,'const x01Start=','const rbLaunch='))
    replace('const initialCar=rbLaunch?', 'const initialCar=x01Start?3:rbLaunch?')
    replace('async function loadCarData(index){',"""async function loadCarData(index){
 if(index===3)return;""")
    replace("if(rbLaunch||studioStart||detailRequest||","if(x01Start||rbLaunch||studioStart||detailRequest||")
    replace("if(options.view===3&&['f97','w11','rb20','mp421'].includes", "if(options.view===3&&['f97','w11','rb20','mp421','x01'].includes")
    replace('// VD:acoustics\n','// VD:x01\n// /VD:x01\n// VD:acoustics\n')
    if b'id="vd-gloves"' not in prefix:
        glove=base64.b64encode((root/'Circuit/models/single.bin').read_bytes()).decode('ascii')
        prefix+=('<script id="vd-gloves" type="application/json">'+json.dumps({'single':glove})+'</script>\n').encode()
for name in ('pitmap','pitcrew','optics','x01','acoustics'):
    block('// VD:'+name+'\n','// /VD:'+name)
block('// VD:outfit\n','// VD:timing\n',lambda text:text.replace('silverArrows.images.Glove44_N','null').replace('silverArrows.images.Glove44_R','null'))
block('function makeDriver(p)','// VD:dynamics')
block('function carPhysics(demo=false)','// The steering profile')
block('const options={studio:studioStart','const inspection=makeInspection()')
block('function previewMechanism(key)','const film=makeFilm()')
block('function alignCar(dt','// VD:sunlight')
block('enterDetails();\n','// VD:racecars')
def dashboard(text):
    start=text.index("    ['AURORA F97'")
    end=text.index("    ['MERCEDES",start)
    return (text[:start]+text[end:]).replace('const carId=s.x01?6:s.mp421?5:s.rb20?4:s.w11?3:s.formula?0:s.sport?1:2;', 'const carId=s.x01?3:s.mp421?2:s.rb20?1:0;')
block('function makeHUD(actions)','// Showroom camera',dashboard)
block('function detailCameras(views)','// /VD:details')
def inspection(text):
    return text.replace(' const launchWing=views[4]', ' views.splice(0,3);\n const launchWing=views[1]').replace('views[4].push','views[1].push').replace('views[5].','views[2].').replace('views[6]=','views[3]=')
block('function makeInspection()', '// Separate planar cameras',inspection)
payload=prefix+tag+s.encode('ascii','backslashreplace')
if '--check' in sys.argv:
    assert payload==file.read_bytes()
elif '--preview' in sys.argv:
    Path(sys.argv[sys.argv.index('--preview')+1]).write_bytes(payload)
else:
    with tempfile.NamedTemporaryFile(dir=file.parent,delete=False) as tmp:tmp.write(payload)
    assert file.stat().st_mtime_ns==stamp
    os.chmod(tmp.name,0o644);os.replace(tmp.name,file)
print('Compact edition',len(payload))
