"""Publish only the SF-26 module and keyed hooks into the LIVE game.
All shared files are re-read, checked for unique anchors and checked again before
an atomic rename. The normal path stages an isolated playable preview first.
"""
import hashlib,json,os,sys,shutil,re,time
from pathlib import Path
GAME=Path(__file__).resolve().parent
BASE=GAME.parent
TOP=BASE.parent
STAGE=BASE/'work/site'
PREVIEW=STAGE/'index.html'
PUBLISH='--publish' in sys.argv
def sha(v):return hashlib.sha256(v).hexdigest()
def module():
    groups=json.loads((GAME/'groups.json').read_text(encoding='utf-8'))
    def code(name):return (GAME/(name+'.js')).read_text(encoding='utf-8')
    payload=code('vehicle').replace('/*ASSEMBLIES*/null',json.dumps(groups,separators=(',',':')))
    for slot,src in [('FLEX','flex'),('ARM_KINEMATICS','arms'),('CONTACT','contact')]:
        assert payload.count('/*'+slot+'*/')==1
        payload=payload.replace('/*'+slot+'*/',code(src))
    return ('// SF26 car module begin\n'+code('decoder')+'\n'+code('studio')+'\n'+payload+'\n// SF26 car module end').encode()
def patch(v,file):
    whole=file=='index.html'
    # 跳过大型内嵌二进制资源，仅对游戏逻辑执行替换。
    prefix=b""
    if whole:
        pos=v.index(b"// Garage additions begin")
        prefix,v=v[:pos],v[pos:]
    n=0
    def edit(a,b,count=1):
        nonlocal v,n
        a=a.encode();b=b.encode()
        if v.count(b)==count:return
        if v.count(a)!=count:raise ValueError((file,a,v.count(a),count))
        v=v.replace(a,b);n+=1
    if whole or file=='Garage/source/cars.js':
        edit(" ['sf26','ferrari_sf26','FERRARI • SF-26',2026,1.518,-2.007,1,.44,.65]"," ['sf26','ferrari_sf26_44','FERRARI • SF-26  44',2026,1.521979,-2.010998,1,.452,.6668]")
        edit("function importedCar(spec){","function importedCar(spec){\n if(spec[0]==='sf26')return makeSF26();")
    if whole or file=='Circuit/source/dynamics.js':
        edit("const r26=w17||rb22||mac26||custom==='r26'||custom==='r26-27';","""const sf26=custom==='sf26';
  // r26 is the shared 2026 power unit switch. sf26 identifies the Ferrari.
  const r26=sf26||w17||rb22||mac26||custom==='r26'||custom==='r26-27';""")
        edit("x01,r26,mac26,rb22,w17,steeringMode:1","x01,r26,mac26,rb22,w17,sf26,steeringMode:1")
        edit('const target=input*(w14?Math.PI/10:w17?Math.PI/10:formula?.474:.526);','const target=input*(sf26?Math.PI/10:w14?Math.PI/10:w17?Math.PI/10:formula?.474:.526);')
        edit('const range=formula?(.019+.455/', 'const rackRange=formula?(.019+.455/')
        edit('const opposite=cmd*p.steer<0;', 'const range=sf26?Math.min(Math.PI/10,rackRange):rackRange;\n    const opposite=cmd*p.steer<0;')
        edit('mass:768,wheelbase:3.4,halfTrack:rb22?.7635:.783,front:1.70,inertia:1188,wheelRadius:.354,',
             'mass:768,wheelbase:sf26?3.532977:3.4,halfTrack:sf26?.781847:rb22?.7635:.783,front:sf26?1.521979:1.70,inertia:sf26?1282:1188,wheelRadius:sf26?.35763:.354,')
        edit('halfLength:rb22?2.589:', 'halfLength:sf26?2.653:rb22?2.589:')
        edit('halfWidth:rb22?.834:', 'halfWidth:sf26?.870:rb22?.834:')
        edit("r26?(mac26?.273429:w17?.169:rb22?.2395:custom","r26?(sf26?.025:mac26?.273429:w17?.169:rb22?.2395:custom",2)
    if whole or file=='Circuit/source/acoustics.js':
        edit('function contactFor(s){return s.w17?', 'function contactFor(s){return s.sf26?sf26Contact:s.w17?')
    if whole or file=='Circuit/source/pitcrew.js':
        edit("const navy=0x10213b,blue=0x1c3458,red=0xd83823,yellow=0xfcc442,white=0xf4eee3,black=0x13171e,grey=0x939a9d;",
             "const black=0x13171e,grey=0x939a9d;")
        edit("function mechanic(base,z,phase,front,side,carrier,clock,axle,rim,station){","""function mechanic(base,z,phase,front,side,carrier,clock,axle,rim,station){
   const ferrari=car?.modelKey==='sf26';
   const [navy,blue,red,yellow,white]=ferrari?[0xba0b18,0xea1623,0xf2f2e9,0xfdd032,0x191a20]:[0x10213b,0x1c3458,0xd83823,0xfcc442,0xf4eee3];
   const driveReach=ferrari?(front?.369:.354):.242;""")
        edit("axle+.242,phase.wrench","axle+driveReach,phase.wrench",2)
        edit('const radius=v.w14?.363:', 'const radius=v.sf26?.35792:v.w14?.363:')
        edit('const axle=v.w17?', 'const axle=v.sf26?(front?.800125:.763569):v.w17?')
        edit('const offset=v.w17?(front?-1.615315923:1.784913652):','const offset=v.sf26?(front?-1.521979:2.010998):v.w17?(front?-1.615315923:1.784913652):')
    if whole or file=='Circuit/source/pitmap.js':
        edit('const f=s.w14?1.9956338:', 'const f=s.sf26?1.521979:s.w14?1.9956338:')
        edit(',r=s.w14?1.5947785:', ',r=s.sf26?2.010998:s.w14?1.5947785:')
        edit('tyre(.78*side,f,.54,.91,dark);tyre(.78*side,-r,.63,.94,dark);',
             'const xf=s.sf26?.800125:.78,xr=s.sf26?.763569:.78;\n       tyre(xf*side,f,.54,.91,dark);tyre(xr*side,-r,.63,.94,dark);')
        edit('tyre(.78*side,f,.32,.72,white);tyre(.78*side,-r,.42,.76,white)','tyre(xf*side,f,s.sf26?.338:.32,.72,white);tyre(xr*side,-r,s.sf26?.406:.42,s.sf26?.72:.76,white)')
    if whole or file=='Circuit/source/camera.js':
        edit('const tilt=v.mac26?', 'const tilt=v.sf26?.118:v.mac26?')
        edit('Math.atan((v.mac26?', 'Math.atan((v.sf26?1.678:v.mac26?')
        edit('fov=Math.max(v.x01?69:', 'fov=Math.max(v.sf26?85:v.x01?69:')
        edit('if(v.mac26)palm.set(', 'if(v.sf26)palm.set(detail>0?.121:-.121,.004,.047);\n     else if(v.mac26)palm.set(')
    if whole or file=='Circuit/source/grandprix.js':
        edit(" rb22:['Red Bull RB22 · 03'", " sf26:['Ferrari SF-26 · 44',2026,'#ff4038'],\n rb22:['Red Bull RB22 · 03'")
        edit("model==='rb22'||model==='r26'||model==='r26-27'","model==='sf26'||model==='rb22'||model==='r26'||model==='r26-27'",2)
        edit("offset:p.w17?.169:", "offset:p.sf26?.025:p.w17?.169:")
    if whole or file=='Circuit/source/raceui.js':
        edit("if(entries.some(e=>e.model==='rb22'))await prepareRB22();","if(entries.some(e=>e.model==='sf26'))await prepareSF26();\n     if(entries.some(e=>e.model==='rb22'))await prepareRB22();")
    if whole or file=='Circuit/source/rendering.js':
        edit("if(state.rb22&&options.inspect&&options.studio){","""if(state.sf26&&options.inspect&&options.studio){
   (sf26Studio??=makeSF26Studio())();
   lastReflection=false;lastShadow=-1;
 }else if(state.rb22&&options.inspect&&options.studio){""")
    if whole:
        # Limit the Ferrari demonstration driver's corner envelope. The race
        # AI has a separate speed planner. Player tyre forces stay unchanged.
        edit("formula?(p.r26?1.47:p.hybrid?1.58:", "formula?(p.sf26?1.28:p.r26?1.47:p.hybrid?1.58:")
        edit("p.r26?3.4:p.x01?3.04","p.sf26?3.532977:p.r26?3.4:p.x01?3.04")
        edit("views.push(spec[0]==='w17'?","views.push(spec[0]==='sf26'?sf26Views():spec[0]==='w17'?")
        edit("const initialCar=w17Link?", "const initialCar=sf26Link?carKeys.indexOf('sf26'):w17Link?")
        edit("if(w17Link||mac26Link||","if(sf26Link||w17Link||mac26Link||")
        edit("if(model==='w17'||model==='mac26'||model==='w14'||model==='rb22'||audiKey(model))return makePhysics", "if(model==='sf26'||model==='w17'||model==='mac26'||model==='w14'||model==='rb22'||audiKey(model))return makePhysics")
        edit("view:w17Link?.[1]==='cockpit'?", "view:sf26Link?.[1]==='cockpit'||w17Link?.[1]==='cockpit'?") if b"view:w17Link?.[1]==='cockpit'?" in v else edit("view:w17Link?.[1]==='cockpit'||","view:sf26Link?.[1]==='cockpit'||w17Link?.[1]==='cockpit'||")
        edit("if(w17Link?.[1]==='pit'||", "if(sf26Link?.[1]==='pit'||w17Link?.[1]==='pit'||")
        edit("if(rb22Active())await prepareRB22();","if(sf26Active())await prepareSF26();\nif(rb22Active())await prepareRB22();")
        edit("if(rb22Link?.[1]==='studio')","""if(sf26Link?.[1]==='studio'){inspection.toggle();options.studio=true}
if(sf26Link&&['wing','tyre','driver','tail','controls'].includes(sf26Link[1])){
 inspection.toggle();inspection.sf26View({wing:11,tyre:15,driver:13,tail:12,controls:7}[sf26Link[1]])
}
if(rb22Link?.[1]==='studio')""")
        edit("part=n;lensCut=cut;goal.set(views[selection][part]);","if(state.sf26&&(part===7||n===7))cut=true;\n  part=n;lensCut=cut;goal.set(views[selection][part]);")
        edit("const wing=state.rb20&&part===launchWing,wide=state.rb20&&part===launchWide;", "if(state.sf26&&part===7)return sf26Controls(p);\n  const wing=state.rb20&&part===launchWing,wide=state.rb20&&part===launchWide;")
        edit("if(options.inspect&&turnKeys.has(e.code)){", "if(options.inspect&&!state.sf26&&turnKeys.has(e.code)){")
        edit("tyre:()=>setView(state.mac26?", "tyre:()=>setView(state.sf26?15:state.mac26?")
        edit("return {toggle,orbit,stop,w17View:", "return {toggle,orbit,stop,sf26View:i=>setView(i,true),w17View:")
        edit("a[0]==='rb22'||audiKey", "a[0]==='sf26'||a[0]==='rb22'||audiKey")
        edit("if(key==='rb22'&&!rb22Asset){","""if(key==='sf26'&&!sf26Asset){
   const before=selection; audiSwitching=true;
   const message=document.createElement('div');
   message.style.cssText='position:fixed;z-index:200;top:17%;left:50%;transform:translateX(-50%);padding:14px 22px;color:white;background:#180c0eee;font:600 13px system-ui;border-left:3px solid #ef3022';
   message.textContent='SF-26   /   44   ·   LOADING';document.body.append(message);
   try{await prepareSF26();message.remove()}
   catch(e){console.error(e);message.textContent='SF-26 · Check Garage/data';setTimeout(()=>message.remove(),4500);return}
   finally{audiSwitching=false}
   if(before!==selection||grandPrix||(state.started&&!options.paused&&!options.watch))return
 }
 if(key==='rb22'&&!rb22Asset){""")
        edit("studioButton.hidden=!s.w17&&","studioButton.hidden=!s.sf26&&!s.w17&&")
        edit("if((s.w17||s.mac26||s.w14||s.rb22||s.x01||s.mp421||s.rb20)&&studioButton","if((s.sf26||s.w17||s.mac26||s.w14||s.rb22||s.x01||s.mp421||s.rb20)&&studioButton")
        edit("if((!state.w17&&!state.mac26&&","if((!state.sf26&&!state.w17&&!state.mac26&&")
        start=b'// SF26 car module begin';end=b'// SF26 car module end'
        script=module()
        if start in v:
            assert v.count(start)==v.count(end)==1
            v=v[:v.index(start)]+script+v[v.index(end)+len(end):]
        else:
            anchor=b'// Garage additions end'
            assert v.count(anchor)==1
            v=v.replace(anchor,anchor+b'\n'+script)
    if file=='Garage/index.html':
        edit("['sf26','Ferrari','SF-26',2026]","['sf26','Ferrari','SF-26 · 44',2026]")
        edit('W17、MAC-26、RB22 与两款 Audi R26 使用 2026 混动参数，分别记录圈速。W14 使用 2023 八挡混动与后翼 DRS。E20 沿用 MP4-21，SF-26 沿用 RB20。','W17、MAC-26、SF-26、RB22 与两款 Audi R26 使用 2026 混动参数，分别记录圈速。W14 使用 2023 八挡混动与后翼 DRS。E20 沿用 MP4-21。')
        edit('previews/${id}.jpg','previews/${id==="sf26"?"sf26-44":id}.jpg')
        edit('${id==="w17"?', '''${id==="sf26"?'<a href="../SF26/index.html">图集</a>':id==="w17"?''')
    if file=='Garage/CREDITS.md' and b'../SF26/CREDITS.md' not in v:
        v+=('\n- [SF-26 · 44 号车](../SF26/CREDITS.md) · 保留原始车身与涂装，制作轮组、制动、主动翼机构、驾驶设备、车手和灯光。游戏数据为 `ferrari_sf26_44.js`。\n').encode()
    return prefix+v

files=['index.html','Garage/source/cars.js','Garage/index.html','Garage/CREDITS.md']+['Circuit/source/'+k+'.js' for k in ['acoustics','camera','dynamics','pitmap','pitcrew','grandprix','raceui','rendering']]
def write(dest,data,old=None):
    dest.parent.mkdir(exist_ok=True,parents=True)
    tmp=dest.parent/('.sf26-'+str(os.getpid())+'-'+dest.name)
    try:
        tmp.write_bytes(data)
        if old is not None:assert dest.read_bytes()==old,('Shared source changed',dest)
        tmp.replace(dest)
    finally:tmp.unlink(missing_ok=True)
def release_bytes(path):
    data=path.read_bytes()
    # Each source launcher is also clickable from SF26/game/entries. Resolve
    # its document path again when placing it one level below the root.
    if path.parent==GAME/'entries':
        assert data.count(b'../../../index.html#sf26')==2
        data=data.replace(b'../../../index.html#sf26',b'../index.html#sf26')
    return data
def install():
    snapshots={};details={}
    for name in files:
        original=(TOP/name).read_bytes();result=patch(original,name)
        assert patch(result,name)==result,('idempotence',name)
        if name=='index.html':
            assert original.count(b'// RB22 car module begin')==1
            for car in [b'RB22 car module',b'Audi R26']:
                def segment(s):return s.split(b'// '+car+b' begin')[1].split(b'// '+car+b' end')[0]
                assert segment(original)==segment(result)
        snapshots[name]=(original,result);details[name]=dict(before=sha(original),after=sha(result))
    data=BASE/'work/ferrari_sf26_44.js'
    if not data.exists():data=TOP/'Garage/data/ferrari_sf26_44.js'
    other={'Garage/data/ferrari_sf26_44.js':data}
    other.update({f'Play/{p.name}':p for p in sorted((GAME/'entries').glob('SF26*.html'))})
    if (BASE/'previews/garage.jpg').exists():other['Garage/previews/sf26-44.jpg']=BASE/'previews/garage.jpg'
    if not PUBLISH:
        for name,(_,result) in snapshots.items():write(STAGE/name,result)
        for path in (TOP/'Garage/data').glob('*.js'):
            if path.name=='ferrari_sf26_44.js':continue
            dest=STAGE/'Garage/data'/path.name
            dest.parent.mkdir(parents=True,exist_ok=True)
            if not dest.exists():dest.symlink_to(path)
        for name,path in other.items():write(STAGE/name,release_bytes(path))
        (BASE/'work/preview.json').write_text(json.dumps(details,indent=2))
        print('Preview',PREVIEW,len(snapshots['index.html'][1]),flush=True);return
    # Catch parallel changes before publishing. Retest the current preview on
    # any difference. Never overwrite a changed source with an old snapshot.
    for name,(old,data) in snapshots.items():
        if (STAGE/name).read_bytes()!=data:raise RuntimeError('Refresh preview on latest '+name)
        assert (TOP/name).read_bytes()==old
    isolated={}
    for name,path in other.items():
        data=release_bytes(path)
        if (STAGE/name).read_bytes()!=data:raise RuntimeError('Refresh preview for '+name)
        old=(TOP/name).read_bytes() if (TOP/name).exists() else None
        isolated[name]=(old,data)
    if all(old==data for old,data in [*isolated.values(),*snapshots.values()]):
        print('Already installed',sha(snapshots['index.html'][1]));return
    for name,(old,data) in isolated.items():
        if old is None:
            assert not (TOP/name).exists()
        if data!=old:write(TOP/name,data,old)
    for name in files[1:]+files[:1]:
        old,data=snapshots[name]
        if data!=old:write(TOP/name,data,old)
        assert (TOP/name).read_bytes()==data
    (BASE/'checks/integration.json').write_text(json.dumps(dict(shared=details,isolated={k:sha(d) for k,(_,d) in isolated.items()}),indent=2))
    print('Installed',sha(snapshots['index.html'][1]))
if __name__=='__main__':install()
