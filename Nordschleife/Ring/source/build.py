"""Link the surveyed circuit to the project's existing, offline vehicle renderer."""
import argparse,sys,os,re,hashlib,base64
from pathlib import Path
from physics import adapt_dynamics
from finish import pavement
here=Path(__file__).resolve().parent
base=here.parent
repo=base.parents[1]
sector=base.parent/'Karussell/game/source'
sys.path.append(str(sector))
from share import write,shared,circ

def module(name):return (here/(name+'.js')).read_text()
def original(name):return (sector/(name+'.js')).read_text()

def change(js,old,new):
    if js.count(old)!=1:raise ValueError(f'Expected one instance: {old[:90]}')
    return js.replace(old,new)

def loader(stage):
    text=original('loader').split('async function loadResources()')[0]
    folder='work/stage' if stage else 'assets'
    text=f"const ringBase='../Nordschleife/Ring/{folder}/';\n"+text
    text=text.replace('not-f1.karussell.','not-f1.nordschleife.')
    text=change(text,'s.src=krBase+name+',"""s.src=((name.startsWith('ring-')||name==='sectors')?ringBase:krBase)+name+""")
    text=change(text,'const types={int16:',"const types={int8:Int8Array,int32:Int32Array,int16:")
    return text

def lights():
    text=original('lighting').split('// end station, camera station')[0]
    text=change(text,'(xy+vec2(68.,70.))*(1./256.)','(xy+vec2(3200.,2048.))/vec2(6528.,5248.)')
    text=text.replace('*(255./252.)','')
    return text

def camera():
    text=original('photomode').replace('Karussell-','Nordschleife-')
    text=change(text,'clamp(v.s+delta,12,513)','wrapStation(v.s+delta)')
    text=change(text,'const bend=v.s>202&&v.s<341;',"""const bend=[K.joints,K.littleJoints].some(pts=>v.s>pts[0]-5&&v.s<pts.at(-1)+5);""")
    text=change(text,'const front=v.s<485?1:-1,back=v.s>44?-1:1;','const front=1,back=-1;')
    text=text.replace('   const q=nearRoad(eye.x,eye.z);','   const q=nearRoad(eye.x,eye.z);')
    return text

def controls():
    text=original('controls')
    a=text.index('function menu(');b=text.index('function resume()',a)
    text=text[:a]+module('menu')+text[b:]
    a=text.index('function restart(');b=text.index("  el('sheet').hidden=true;",a)
    text=text[:a]+"""function restart(auto=false,station=run?.spawn??0){
  startRing(station,auto);
"""+text[b:]
    text=text.replace("if(a==='reset')return restart();","""if(a==='reset')return restart();
 if(a==='sectors')return options.paused&&el('sheet').dataset.kind==='sectors'?resume():menu('sectors');
 if(a.startsWith('sector-'))return driveFrom(Number(a.slice(7)));""")
    text=change(text,"if(a==='auto'){if(options.sound)audio.start();return restart(run.ended||!options.watch)}","""if(a==='auto'){
    if(options.sound)audio.start();
    releaseInputs();setRingDemo(!options.watch);
    if(options.paused)resume();
    note(options.watch?'示范驾驶　·　按 O 切回手动':'手动驾驶',1.9);
    dirty=snap=true;return
 }""")
    text=change(text,"const shortcuts={KeyJ","const shortcuts={KeyN:'sectors',KeyJ")
    text=change(text,"[['pick','cars']","[['spawns','sectors'],['pick','cars']")
    text=text.replace("const url=new URL(location.href);url.hash=key;", "const url=new URL(location.href);url.searchParams.delete('view');url.hash=key;")
    return text

def bundle(stage):
    core=shared()
    if stage:core=core.replace("+'Garage/data/'","+'../Garage/data/'")
    # The camera spring is anchored to the local high side of the bank.
    core=core.replace('const eyeLoc=nearRoad(eye.x,eye.z);','const eyeLoc=nearRoad(eye.x,eye.z,v.s);')
    clock=original('run')
    clock=clock[clock.index('function renderDrive('):clock.index('async function bootSection(')]
    return '\n'.join(["""(async()=>{'use strict';
if(typeof VD_ENGINE==='undefined')throw Error('找不到渲染器 engine.js');
if(typeof DecompressionStream==='undefined')throw Error('请使用支持 WebGL 2 和 DecompressionStream 的浏览器');
const {THREE,RoundedBoxGeometry,mergeGeometries}=VD_ENGINE;""",
        core, adapt_dynamics(circ('dynamics')),loader(stage),
        lights(),module('broadcast'),original('reflections'),original('rubber'),
        module('contact'),module('guide'),module('lap'),module('land'),pavement(),
        module('road'),module('forest'),module('rails'),camera(),controls(),
        module('trip'),clock,module('bootstrap'),"""await launchRing();
})().catch(e=>{
 console.error(e);
 const info=document.getElementById('loadInfo');
 if(info){info.textContent='加载失败，'+(e.message||String(e));document.getElementById('loadFail').hidden=false}
});"""])

def main_html(stage):
    shell=(sector/'shell.html').read_text()
    shell=shell.replace('Karussell · Nordschleife | Not-F1','Nürburgring Nordschleife · 20.832 km | Not-F1')
    shell=shell.replace('Karussell 练习路段','纽北 20.832 公里完整北环')
    shell=shell.replace('NORDSCHLEIFE</small><strong>Karussell','NÜRBURGRING　20.832 KM</small><strong>Nordschleife')
    shell=shell.replace('<div id="toolbar">','<div id="toolbar"><button id="spawns" title="选择路段"><kbd>N</kbd>路段</button>')
    shell=shell.replace('452 m','0.00 km').replace('width="540" height="247"','width="452" height="360"')
    shell=shell.replace('KARUSSELL','NORDSCHLEIFE').replace('../Nordschleife/Karussell/game/README.md','../Nordschleife/Ring/README.md')
    shell=shell.replace('../Garage/index.html#karussell','../Garage/index.html')
    shell=shell.replace('</style>',(here/'trip.css').read_text()+'\n</style>')
    folder='work/stage' if stage else 'assets'
    shell=shell.replace('../Nordschleife/Karussell/game/assets/race.js',f'../Nordschleife/Ring/{folder}/race.js')
    cover=base/'previews/cover.webp'
    if cover.exists():
        image='data:image/webp;base64,'+base64.b64encode(cover.read_bytes()).decode()
        shell=shell.replace('../Nordschleife/Karussell/previews/Karussell-1.png',image)
    if stage:shell=shell.replace('<head>','<head><base href="../../../../Play/">',1)
    return shell

def build(stage=False,check=False):
    target=base/('work/stage' if stage else 'assets')
    target.mkdir(exist_ok=True,parents=True)
    page=target/'index.html' if stage else repo/'Play/Nordschleife.html'
    products={target/'race.js':bundle(stage).encode(),page:main_html(stage).encode()}
    inputs=[target/(name+'.js')for name in ('ring-road','ring-land','ring-maps','sectors')]
    inputs+=[sector.parent/'assets'/(name+'.js') for name in ('kar-trees','driver','kar-maps','vd-woodland','engine','vd-materials','vd-engines','vd-gloves')]
    if not stage:
        digest=[]
        for file in [*inputs,*products]:
            data=products[file] if file in products else file.read_bytes()
            digest.append(hashlib.sha256(data).hexdigest()+'  '+file.relative_to(repo).as_posix())
        products[base/'checks/playable.sha256']=('\n'.join(digest)+'\n').encode()
    for f,value in products.items():
        if check:
            if f.read_bytes()!=value:raise ValueError(f)
        else:write(f,value)
    print('Verified' if check else 'Built',page)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--stage',action='store_true')
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    build(args.stage,args.check)
