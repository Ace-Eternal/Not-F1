"""Update the active garage build in place, preserving other cars and page assets."""
from pathlib import Path
import re,sys,os,tempfile
game=Path(__file__).resolve().parent
root=game.parents[1]
def build(page,publish):
    stamp=page.stat().st_mtime_ns
    # Keep the large embedded assets byte-identical.
    with page.open('rb') as f:
        lines=[];payload=[]
        for line in f:
            if len(line)>290000:
                lines.append('@@R26DATA%02d@@\n'%len(payload));payload.append(line)
            else:lines.append(line.decode())
    text=''.join(lines)
    def swap(a,b):
        nonlocal text
        if text.count(a)!=1:raise ValueError((page,a,text.count(a)))
        text=text.replace(a,b)
    def replace(a,b,src):
        nonlocal text
        i=text.index(a)+len(a);j=text.index(b,i)
        text=text[:i]+'\n'+src.strip()+'\n'+text[j:]
    def slot(key,src):
        replace('// '+key+'\n','// /'+key,src.read_text())
    if 'const carKeys=' not in text:raise ValueError('Requires full garage entry point')
    for k in ('dynamics','camera','pitmap','pitcrew','grandprix','raceui','details','acoustics'):
        slot('VD:'+k,root/'Circuit/source'/(k+'.js'))
    slot('W11:renderer',root/'W11/source/w11.js')
    replace('// Garage additions begin','// Garage additions end',
        (root/'Garage/source/loader.js').read_text()+'\n'+(root/'Garage/source/cars.js').read_text())
    if '// Audi R26 begin' not in text:
        swap('// Garage additions end','// Garage additions end\n// Audi R26 begin\n// Audi R26 end')
    replace('// Audi R26 begin','// Audi R26 end',(game/'audi.js').read_text())
    if '// R26 game hooks' not in text:
        swap(' const garageLink=additions.findIndex',""" // R26 game hooks
 const audiStart=/^#(r26-27|r26)(?:-(inspect|cockpit|pit|wing))?$/.exec(location.hash);
 const firstAudi=carKeys.indexOf('r26'),lastAudi=carKeys.indexOf('r26-27');
 const previousEnd=firstAudi-1;
 nextVehicle[lastAudi]=nextVehicle[previousEnd];
 nextVehicle[previousEnd]=firstAudi;nextVehicle[firstAudi]=lastAudi;
 const garageLink=additions.findIndex""")
        swap('const initialCar=garageLink>=0?',"""const initialCar=audiStart?carKeys.indexOf(audiStart[1]):garageLink>=0?""")
        swap('if(garageLink>=0||x01Start||','if(audiStart||garageLink>=0||x01Start||')
        swap(' const model=carKeys[selection];',""" const model=carKeys[selection];
 if(audiKey(model))return makePhysics(true,true,demo,false,false,false,false,false,model);""")
        swap('p.x01?3.04:p.mp421?', 'p.r26?3.4:p.x01?3.04:p.mp421?')
        swap("view:['#x01-cockpit'", "view:audiStart?.[2]==='cockpit'?1:['#x01-cockpit'")
        swap("if(location.hash==='#x01-pit'||","if(audiStart?.[2]==='pit'||location.hash==='#x01-pit'||")
        swap("let car=garage[selection]=factories[selection]();","""if(audiKey(carKeys[selection]))await prepareAudi(carKeys[selection]);
let car=garage[selection]=factories[selection]();""")
        swap('function changeCar(){\n if(grandPrix)return;',"""async function changeCar(){
 if(grandPrix||audiSwitching)return;""")
        swap(' options.studio=false;mountCar(nextVehicle[selection]);',""" const dest=nextVehicle[selection],key=carKeys[dest];
 if(audiKey(key)&&!audiAssets.has(key)){
   const current=selection;
   if(!await selectAudi(key)||current!==selection||grandPrix||(state.started&&!options.paused&&!options.watch))return;
 }
 options.studio=false;mountCar(dest);""")
        swap("a[2],a[3]+'  /  '+(a[0]==='e20'?", "a[2],audiKey(a[0])?'2026  /  V6 HYBRID  /  8 SPEED':a[3]+'  /  '+(a[0]==='e20'?")
        swap('detailCameras(views); for(const spec of additions)views.push(views[1].slice());',
             'for(const spec of additions)views.push(audiKey(spec[0])?audiViews(spec[0]):views[1].slice()); detailCameras(views);')
        swap('if(!state.mp421){setView(launchWing,true);return}',"""if(state.r26){setView(part===11?12:11,true);return}
   if(!state.mp421){setView(launchWing,true);return}""")
        swap('if(!(state.rb20||state.mp421)||state.started','if(!(state.r26||state.rb20||state.mp421)||state.started')
        swap("find('inspectWing').hidden=!(s.rb20||s.mp421);","find('inspectWing').hidden=!(s.r26||s.rb20||s.mp421);")
        swap("find('wingHelp').hidden=selection>=4||","find('wingHelp').hidden=selection>=4&&!s.r26||")
        swap("wingButton.innerHTML=s.x01?", "wingButton.innerHTML=s.r26?'<b>SHIFT</b> AERO':s.x01?")
        swap("hint.firstElementChild.innerHTML=s.x01?", "hint.firstElementChild.innerHTML=s.r26?'Active aero · straight above 120 km/h<kbd>Hold Shift</kbd>':s.x01?")
        swap("hint.lastElementChild.innerHTML=s.x01?", "hint.lastElementChild.innerHTML=s.r26?'Electric boost<kbd>Hold X</kbd>':s.x01?")
        swap("lastElementChild.hidden=!(s.w11||s.x01)", "lastElementChild.hidden=!(s.r26||s.w11||s.x01)")
        swap("setText(flap,s.drs>.5?", "setText(flap,s.r26?(s.drs>.5?'STRAIGHT':s.drsReady?'SHIFT · AERO':'CORNER')+'  '+(s.boost>205?'BOOST':''):s.drs>.5?")
        swap("if(rbLaunch){\n if(rbLaunch[1]", """if(audiStart?.[2]==='wing'){inspection.toggle();inspection.wing()}
if(rbLaunch){
 if(rbLaunch[1]""")
        swap("if(e.code==='KeyX'&&state.rb20)return;","if(e.code==='KeyX'&&state.rb20&&!state.r26)return;")
    if 'p.r26?1.47:p.hybrid?' not in text:
        swap('p.hybrid?1.58:1.48','p.r26?1.47:p.hybrid?1.58:1.48')
        swap('p.hybrid?1.12:1.05','p.r26?1:p.hybrid?1.12:1.05')
        swap('p.hybrid?.305:sport','p.r26?.34:p.hybrid?.305:sport')
    # The garage uses an external local asset directory. Never discard a
    # simultaneous edit by a different car builder.
    with tempfile.NamedTemporaryFile(dir=publish.parent,suffix='.audi.tmp',delete=False) as output:
        for chunk in re.split(r'(@@R26DATA\d+@@\n)',text):
            output.write(payload[int(chunk[9:-3])] if chunk.startswith('@@R26DATA') else chunk.encode())
    temp=Path(output.name)
    try:
        if page.stat().st_mtime_ns!=stamp:raise RuntimeError('Concurrent page update')
        temp.chmod(page.stat().st_mode&0o777);temp.replace(publish)
    finally:temp.unlink(missing_ok=True)
    print(publish,publish.stat().st_size)
if __name__=='__main__':
    build(root/'index.html',root/(sys.argv[1] if len(sys.argv)>1 else 'index.html'))
