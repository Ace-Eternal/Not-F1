"""Idempotent insertion in the current Vale Dourado offline garage.
Run with --publish only after the preview has passed the browser smoke check.
"""
from pathlib import Path
import json,sys,os,hashlib,shutil
base=Path(__file__).resolve().parents[1]
game=base/'game'
top=base.parent
page=top/'index.html'
publish='--publish' in sys.argv
def write(path,out,data):
    temp=out.with_suffix('.new-'+str(os.getpid()))
    temp.write_bytes(data)
    temp.replace(out)
def module():
    schema=json.loads((game/'groups.json').read_text())
    src=(game/'vehicle.js').read_text().replace('/*ASSEMBLIES*/null',json.dumps(schema,separators=(',',':')))
    return ((game/'decoder.js').read_text()+(game/'studio.js').read_text()+src.replace('/*FLEX*/',(game/'flex.js').read_text()).replace('/*ARM_KINEMATICS*/',(game/'arms.js').read_text()).replace('/*CONTACT*/',(game/'contact.js').read_text())).encode()
def install(s):
    def edit(a,b):
        nonlocal s
        if b.encode() in s:return
        if s.count(a.encode())!=1:raise ValueError((a,s.count(a.encode())))
        s=s.replace(a.encode(),b.encode())
    start=b'// RB22 car module begin';end=b'// RB22 car module end'
    script=b'\n'.join([start,module(),end])
    if start in s:s=s[:s.index(start)]+script+s[s.index(end)+len(end):]
    else:
        anchor=b'// Garage additions end'
        assert s.count(anchor)==1
        s=s.replace(anchor,anchor+b'\n'+script)
    edit('function importedCar(spec){',"function importedCar(spec){\n if(spec[0]==='rb22')return makeRB22();")
    edit("['rb22','rb22_2026','RED BULL • RB22',2026,1.70,-1.70,1,.66,.58]","['rb22','rb22_03','RED BULL • RB22  3',2026,1.70,-1.70,1,.679,.613]")
    edit("const r26=custom==='r26'||custom==='r26-27';","const rb22=custom==='rb22';\n  const r26=rb22||custom==='r26'||custom==='r26-27';")
    edit("x01,r26,steeringMode:1","x01,r26,rb22,steeringMode:1")
    edit("halfTrack:.783,front:1.70","halfTrack:rb22?.7635:.783,front:1.70")
    edit("halfLength:custom==='r26' ? 2.58 : 2.596,halfWidth:.84","halfLength:rb22?2.589:custom==='r26' ? 2.58 : 2.596,halfWidth:rb22?.834:.84")
    if b"rb22?.2395:custom" not in s:s=s.replace(b"custom==='r26'?.24:.256",b"rb22?.2395:custom==='r26'?.24:.256")
    edit("function contactFor(s){return s.r26?", "function contactFor(s){return s.rb22?rb22Contact:s.r26?")
    edit('const axle=v.r26?', 'const axle=v.rb22?(front?.791:.736):v.r26?')
    edit("views.push(audiKey(spec[0])?","views.push(spec[0]==='rb22'?rb22Views():audiKey(spec[0])?")
    edit("const initialCar=audiStart?", "const initialCar=rb22Link?carKeys.indexOf('rb22'):audiStart?")
    edit("if(audiStart||garageLink>=0", "if(rb22Link||audiStart||garageLink>=0")
    edit('if(audiKey(model))return makePhysics(true,true,demo,',"if(model==='rb22'||audiKey(model))return makePhysics(true,true,demo,")
    edit("view:audiStart?.[2]==='cockpit'?1:", "view:rb22Link?.[1]==='cockpit'||audiStart?.[2]==='cockpit'?1:")
    edit("if(audiStart?.[2]==='pit'||", "if(rb22Link?.[1]==='pit'||audiStart?.[2]==='pit'||")
    edit("if(audiKey(carKeys[selection]))await", "if(rb22Active())await prepareRB22();\nif(audiKey(carKeys[selection]))await")
    edit("if(audiStart?.[2]==='wing'){", """if(rb22Link&&['wing','tyre','driver','tail'].includes(rb22Link[1])){
 inspection.toggle();inspection.rb22View({wing:11,tyre:15,driver:13,tail:12}[rb22Link[1]])
}
if(audiStart?.[2]==='wing'){""")
    edit("return {toggle,orbit,stop,mainLens:", "return {toggle,orbit,stop,rb22View:i=>setView(i,true),mainLens:")
    edit("fleet.push([a[2],audiKey(a[0])?", "fleet.push([a[2],a[0]==='rb22'||audiKey(a[0])?")
    edit("options.studio=false;mountCar(dest);","""if(key==='rb22'&&!rb22Asset){
   const before=selection; audiSwitching=true;
   const message=document.createElement('div');
   message.style.cssText='position:fixed;z-index:200;top:17%;left:50%;transform:translateX(-50%);padding:14px 22px;color:white;background:#10151dec;font:600 13px system-ui;border-radius:6px';
   message.textContent='RB22   /   03   ·   LOADING';document.body.append(message);
   try{await prepareRB22();message.remove()}
   catch(e){console.error(e);message.textContent='RB22 · Check Garage/data';setTimeout(()=>message.remove(),4500);return}
   finally{audiSwitching=false}
   if(before!==selection||grandPrix||(state.started&&!options.paused&&!options.watch))return
 }
 options.studio=false;mountCar(dest);""")
    edit("studioButton.hidden=selection>=4||!(s.x01||s.mp421||s.rb20);","studioButton.hidden=!s.rb22&&(selection>=4||!(s.x01||s.mp421||s.rb20));")
    edit("if((s.x01||s.mp421||s.rb20)&&studioButton", "if((s.rb22||s.x01||s.mp421||s.rb20)&&studioButton")
    edit("if(selection>=4||!(state.x01||state.rb20||state.mp421)||!options.inspect","if((!state.rb22&&(selection>=4||!(state.x01||state.rb20||state.mp421)))||!options.inspect")
    edit("if(state.rb20&&options.inspect&&options.studio){","""if(state.rb22&&options.inspect&&options.studio){
   (rb22Studio??=makeRB22Studio())();
   lastReflection=false;lastShadow=-1;
 }else if(state.rb20&&options.inspect&&options.studio){""")
    edit("if(location.hash==='#x01-photo')options.studio=true;", "if(rb22Link?.[1]==='studio'){inspection.toggle();options.studio=true}\nif(location.hash==='#x01-photo')options.studio=true;")
    edit(" r26:['Audi R26 · Berlin',2026"," rb22:['Red Bull RB22 · 03',2026,'#729ef9'],\n r26:['Audi R26 · Berlin',2026")
    edit("model==='x01',model==='r26'||model==='r26-27'?model:''","model==='x01',model==='rb22'||model==='r26'||model==='r26-27'?model:''")
    edit("hybrid=model==='w11'||model==='rb20'||model==='r26'", "hybrid=model==='w11'||model==='rb20'||model==='rb22'||model==='r26'")
    edit("offset:p.r26?(entry.model", "offset:p.rb22?.2395:p.r26?(entry.model")
    edit("const gp=makeGrandPrix(entries,laps,", "if(entries.some(e=>e.model==='rb22'))await prepareRB22();\n     const gp=makeGrandPrix(entries,laps,")
    return s
src=page.stat().st_mtime_ns
s=install(page.read_bytes())
data=base/'work/rb22_03.js'
target=top/'Garage/data/rb22_03.js'
if data.is_file():write(data,target,data.read_bytes())
assert target.is_file()
if publish:
    assert src==page.stat().st_mtime_ns
write(page,page if publish else top/'.rb22-preview.html',s)
if publish:
    source=top/'Garage/source/cars.js'
    original=source.read_bytes()
    if b'return makeRB22()' not in original:
        patched=original.replace(b'function importedCar(spec){',b"function importedCar(spec){\n if(spec[0]==='rb22')return makeRB22();").replace(b"'rb22_2026','RED BULL \xe2\x80\xa2 RB22',2026,1.70,-1.70,1,.66,.58",b"'rb22_03','RED BULL \xe2\x80\xa2 RB22  3',2026,1.70,-1.70,1,.679,.613")
        assert original==source.read_bytes()
        write(source,source,patched)
print('Published' if publish else 'Prepared test',len(s))
