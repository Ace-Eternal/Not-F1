"""Create the two real single-file editions with all installed Vale race cars."""
from __future__ import annotations
import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
import gzip
import html
import json
from pathlib import Path
import re
import shutil
import tempfile
from install import ROOT, digest, stamp

NAMES = {'RB14':'RED BULL RB14 · 33', 'RB14D':'RED BULL RB14 DISRUPTOBULL · 3'}
SLOT=re.compile(rb'<script id="([a-z0-9-]+)" type="application/[^"]+">')
CARS = ['mercedes_w17_detail','cadillac_mac26_detail','mercedes_w14_detail','mercedes_w14',
        'lotus_e20','ferrari_sf26_44','rb22_03','audi_r26','audi_r26_27',
        'rb14_shared','rb14_33','rb14_03']


def rights(root):
    """Carry the actual license notices into a copied single-file game."""
    page=(root/'RB14/sources.html').read_text()
    page=page[:page.index('<h2>离线游戏')].replace('<a href="../Garage/index.html">返回车库</a>','')
    page+='<h2>其他展车与软件许可</h2><p>W14 和 E20 遵照 CC BY-NC-SA 4.0，限非商业用途。</p>'
    page+='<style>pre{white-space:pre-wrap;overflow-wrap:anywhere;color:#b3c2d6;font:14px/1.7 system-ui}summary{cursor:pointer;color:#93ceff}</style>'
    for name in ('Garage/CREDITS.md','W14/CREDITS.md','W17/CREDITS.md','MAC26/CREDITS.md',
                 'RB22/CREDITS.md','SF26/CREDITS.md','R26/source/assets/CREDITS.md',
                 'Garage/THREE-LICENSE.txt','Circuit/source/vendor/meshoptimizer/LICENSE.md','LICENSE'):
        source=(root/name).read_text()
        page+=f'<details><summary>{name}</summary><pre>{html.escape(source)}</pre></details>'
    return page+'</html>'


def write_data(out,key,data,compressed=False):
    tag=b' data-compressed' if compressed else b''
    out.write(b'<script type="application/octet-stream" id="'+key.encode()+b'"'+tag+b'>')
    out.write(base64.b64encode(data))
    out.write(b'</script>\n')


def pack_car(path):
    name=path.stem
    raw=path.read_bytes()
    marker=b'window.__vdCarData("'+name.encode()+b'","'
    encoded=raw.split(marker,1)[1].split(b'"',1)[0]
    data=base64.b64decode(encoded,validate=True)
    if data.startswith(b'glTF'):
        return gzip.compress(data,compresslevel=5,mtime=0),True
    if not data.startswith(b'\x1f\x8b'):
        raise ValueError(f'Unknown data format in {path}')
    return data,False


def standalone(js,name,credits):
    key=name.lower()
    def once(a,b):
        nonlocal js
        if js.count(a)!=1:
            raise ValueError(f'Expected one standalone hook {a!r}')
        js=js.replace(a,b)
    def span(a,b,text):
        nonlocal js
        if js.count(a)!=1 or js.count(b)!=1:raise ValueError((a,b))
        i=js.index(a)
        js=js[:i]+text+js[js.index(b,i):]
    loader=Path(__file__).with_name('standalone.js').read_text()
    span('const importsPending=new Map();','function importedCar(spec){',loader)
    once("(async()=>{'use strict';", """(async()=>{'use strict';
const offlineAlias=location.hash.slice(1);
if(!offlineAlias||/^(grid|race|spectate|inspect|cockpit|pit|wing|tyre|driver|helmet|dashboard|service|tail|studio|left|right|front|rear|top|grove|forest)$/.test(offlineAlias))
   history.replaceState(null,'','#"""+key+"""-'+(offlineAlias||'studio'));
const offlineProject=/\\/Play\\/RB14D?\\.html$/i.test(location.pathname);""")
    once("const garageKey='vale-dourado.1997.garage';",
         "const garageKey='vale-dourado.1997.garage."+key+"';")
    once("const silverArrows=prepareHybrid('w11-data'),redBull=prepareHybrid('rb20-data'),mclaren=prepareHybrid('mp421-data');",
         """let silverArrows,mclaren,redBull={data:{arms:await inflateBytes(embeddedBytes('vd-arms')).json()}};
await baseMaps;""")
    once('await Promise.all([silverArrows.ready,redBull.ready,mclaren.ready]);','')
    once('const nature=makeNature(),garage=carKeys.map(()=>null);',
         'const nature=makeNature(),garage=carKeys.map(()=>null);\nawait loadCarData(selection);')
    once(' const dest=nextVehicle[selection],key=carKeys[dest];',""" const dest=nextVehicle[selection],key=carKeys[dest];
 const pendingModel=offlineModel(key);
 if(pendingModel&&!offlineModels.has(pendingModel)){
   const before=selection; audiSwitching=true;
   const msg=document.createElement('div');
   msg.style.cssText='position:fixed;top:17%;left:50%;transform:translateX(-50%);padding:14px 23px;color:white;background:#10151dec;font:600 13px system-ui;border-radius:6px;z-index:501';
   msg.textContent=key.toUpperCase()+'   /   LOADING';document.body.append(msg);
   try{await loadCarData(dest)}finally{audiSwitching=false;msg.remove()}
   if(before!==selection||grandPrix||(state.started&&!options.paused&&!options.watch))return
 }""")
    once('href="Hall/index.html"', 'href="../Hall/index.html"')
    once(' const model=find(\'model\'),power=find(\'power\'),switchBtn=find(\'switch\');',
         """ if(!offlineProject)hud.querySelector('.hallDoor')?.remove();
 const attribution=document.createElement('a');
 attribution.className='legal';attribution.textContent='赛车来源与许可　↗';
 attribution.style.cssText='display:block;color:#bbb;text-align:center;font:13px system-ui;text-decoration:none;margin:9px auto 0';
 attribution.href=URL.createObjectURL(new Blob([OFFLINE_CREDITS],{type:'text/html;charset=utf-8'}));
 attribution.target='_blank';attribution.rel='noopener';hud.querySelector('.paused .sheet').append(attribution);
 const model=find('model'),power=find('power'),switchBtn=find('switch');""")
    once('OFFLINE_CREDITS',json.dumps(credits,ensure_ascii=False).replace('</script','<\\/script'))
    if '// Karussell start' in js:
        once("if (carKeys.includes('sf26') && /\\/(?:index\\.html)?$/i.test(location.pathname)) {","if (offlineProject) {")
        if "location.href='Play/'+path+'.html#'" in js:
            once("location.href='Play/'+path+'.html#'", "location.href=path+'.html#'")
        else:
            once("location.href='Play/Karussell.html#'", "location.href='Karussell.html#'")
    return js.encode()


def compile_base(root,target):
    raw=(root/'index.html').read_bytes()
    start=raw.index(b'<script>')
    end=raw.rindex(b'<script>')
    prefix=raw[:start].decode()
    js=raw[end:].decode()
    assert 'function makeRB14(key,remote=false)' in js
    other=raw[start:raw.index(b'</script>',start)+len(b'</script>')]
    inputs=[]
    for match in SLOT.finditer(raw,start,end):
        key=match.group(1).decode()
        data=raw[match.end():raw.index(b'</script>',match.end())]
        if key=='rb20-data':
            i=data.index(b'"arms":')+len(b'"arms":')
            arms,_=json.JSONDecoder().raw_decode(data[i:].decode())
            inputs.append(('vd-arms',json.dumps(arms,separators=(',',':')).encode()))
        inputs.append((key,data))
    assert {k for k,_ in inputs}=={'vd-arms','vd-woodland','vd-materials','vd-engines','vd-gloves','w11-data','rb20-data','mp421-data'}
    with target.open('wb') as out,ThreadPoolExecutor(max_workers=3) as executor:
        out.write(other+b'\n')
        tasks=[(key,executor.submit(gzip.compress,data,5,mtime=0)) for key,data in inputs]
        for key,future in tasks:
            write_data(out,key,future.result())
        for name in CARS:
            data,compressed=pack_car(root/'Garage/data'/(name+'.js'))
            write_data(out,'vd-car-'+name,data,compressed)
    return prefix,js


def build(root):
    play=root/'Play'
    play.mkdir(exist_ok=True)
    sources=[root/'index.html']+[root/'Garage/data'/(n+'.js') for n in CARS]
    stamps={p:stamp(p) for p in sources}
    records={}
    with tempfile.TemporaryDirectory(prefix='.rb14-standalone-',dir=play) as temp:
        temp=Path(temp)
        base=temp/'base'
        prefix,js=compile_base(root,base)
        credits=rights(root)
        for name,title in NAMES.items():
            f=temp/(name+'.html')
            head=prefix.replace('<title>VALE DOURADO — 1997</title>',f'<title>{title} | Vale Dourado</title>')
            with f.open('wb') as out,base.open('rb') as common:
                out.write(head.encode())
                shutil.copyfileobj(common,out,4*1024**2)
                out.write(standalone(js,name,credits))
            records[f.name]=dict(bytes=f.stat().st_size,sha256=digest(f))
            print(name,records[f.name],flush=True)
        if any(stamp(p)!=t for p,t in stamps.items()):
            raise RuntimeError('Concurrent game update. Run standalone.py again.')
        for name in records:
            (temp/name).replace(play/name)
    dest=root/'RB14/checks/game/standalone.json'
    dest.parent.mkdir(exist_ok=True,parents=True)
    dest.write_text(json.dumps(records,indent=2)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=ROOT)
    build(parser.parse_args().root.resolve())
