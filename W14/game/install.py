"""Codex · 2026-12-26。W14 入口装配。默认只生成临时入口，--publish 在当前文件上增量更新。"""
from pathlib import Path
import hashlib, json, os, re, sys
from datetime import datetime
base=Path(__file__).resolve().parents[1]
game=base/'game'
top=base.parent
sys.path.insert(0,str(base/'source'))
import arms

def read(f):
    return f.read_text(encoding='utf-8')

def compact(data):
    return json.dumps(data,separators=(',',':'),ensure_ascii=False)

def module():
    schema=json.loads(read(game/'groups.json'))
    axes=json.loads(read(base/'checks/wheels.json'))
    decoder=read(game/'decoder.js').replace('/*W14_AXLES*/null',compact(axes)).replace('/*W14_ARMS*/null',compact(arms.payload()))
    src=read(game/'vehicle.js').replace('/*ASSEMBLIES*/null',compact(schema))
    for label,file in [('FLEX','flex'),('ARM_KINEMATICS','arms'),('CONTACT','contact')]:
        src=src.replace('/*'+label+'*/',read(game/(file+'.js')))
    return '\n'.join(['// W14 car module begin',decoder,read(game/'studio.js'),src,'// W14 car module end'])

def install(path,s,code):
    name=path.name
    main=path==top/'index.html'
    def patch(old,new,token=None,n=1):
        nonlocal s
        if s.count(token or new)==n:return
        if s.count(old)!=n:raise ValueError((str(path),old,n,s.count(old)))
        s=s.replace(old,new)
    def prefix(old,add,n=1):
        patch(old,add+old,add,n)
    def suffix(old,add):
        patch(old,old+add,add)
    if main:
        begin='// W14 car module begin'
        end='// W14 car module end'
        if begin in s:
            assert s.count(begin)==s.count(end)==1
            s=s[:s.index(begin)]+code+s[s.index(end)+len(end):]
        else:
            suffix('// RB22 car module end','\n'+code)
    if main or name=='cars.js':
        patch("['w14','mercedes_w14','MERCEDES • W14',2023,2.542,-2.031,.785,1.08,.75]",
              "['w14','mercedes_w14_detail','MERCEDES • W14  44',2023,1.995634,-1.594779,1,.856494,.536817]")
        prefix("if(spec[0]==='rb22')return makeRB22();","if(spec[0]==='w14')return makeW14();\n ")
        patch("const ground={w14:.036,", "const ground={'w14-original':.036,w14:.036,")
    if main or name=='dynamics.js':
        prefix("const rb22=custom==='rb22';","const w14=custom==='w14'&&!rb20;\n  ")
        patch('const hybrid=w11||rb20||r26;','const hybrid=w11||rb20||w14||r26;')
        patch('sport,formula,w11,rb20,mp421,hybrid,','sport,formula,w11,rb20,mp421,hybrid,w14,')
        # 本车质量、齿比、功率和气动是游戏调校。碰撞盒采用实测外廓减去圆角。
        prefix('const chassis=r26?', '/* W14 · 44 · 2023 */\n  ')
        patch('const chassis=r26?', '''const chassis=w14?{
    mass:798,wheelbase:3.5904123,halfTrack:.8248169,front:1.9956338,inertia:1330,wheelRadius:.3601224,
    halfLength:2.644926,halfWidth:.938006,radius:.111,finalDrive:4.42,limitRPM:15000,
    ratios:[4.52,3.89,3.045,2.448,2.044,1.735,1.481,1.253,1.068],
    torque:[52,67,94,126,159,194,241,297,342,378,398,424,445,462,478,491,505,520,532,547,548,535,523,505,480,456,431,401,368,329],
    gripF:153700,gripR:191000,airDrag:.789,brakeAccel:49.35
  }:r26?''')
        prefix('const f=formula?front:wheelbase*.5,r=formula?rear:f;', '''if(w14){
        const at=(dist,x)=>shoulder(p.s+dist*along+x*across,p.d+dist*across-x*along);
        const fl=at(front,.8367273),fr=at(front,-.8367227),rl=at(-rear,.8129095),rr=at(-rear,-.8129081);
        p.y+=(fl+fr+rl+rr)*.25;
        p.slope+=(fl+fr-rl-rr)/(2*wheelbase);
        p.bank+=.25*((fr-fl)/.836725+(rr-rl)/.8129088);
        return
      }
      ''')
        patch('radius-gap-(r26?','radius-gap-(w14?.5155455*f:r26?')
        patch('const offset=r26?','const offset=w14?.5155455:r26?')
        patch('const target=input*(', 'const target=input*(w14?Math.PI/10:')
        prefix('if(!cmd&&Math.abs(p.steer)<.00002)p.steer=0;', 'if(w14)p.steer=clamp(p.steer,-Math.PI/10,Math.PI/10);\n    ')
        patch("p.drs=clamp(p.drs+((keys.has('ShiftLeft')","p.drs=clamp(p.drs+((!(w14&&back)&&(keys.has('ShiftLeft')")
        patch("keys.has('DemoDRS'))?5:-8)*h,0,1);","keys.has('DemoDRS')))?5:-8)*h,0,1);")
        patch("if(shaft>up && p.gear<ratios.length-1 && p.throttle>.24)", "if(shaft>up && p.gear<ratios.length-1 && p.throttle>.24 && (!w14||!braking&&p.brake<.02&&gas))")
        prefix('rb20?7620+1340*p.throttle','w14?7480+1450*p.throttle+1910*p.brake:')
        patch('const pass=r26&&','const pass=(r26||w14)&&')
        patch('const electric=r26?','const electric=w14?(pass?120:82):r26?')
        prefix('rb20?.000321*U*U','w14?.000314*U*U*(1-.134*p.drs):')
        prefix('rb20?1-.195*p.drs','w14?1-.184*p.drs:')
    if main or name=='acoustics.js':
        prefix('s.rb22?rb22Contact:','s.w14?w14Contact:')
        prefix('s.rb20?675+2010*rev','s.w14?644+1950*rev:')
    if main or name=='camera.js':
        prefix('v.r26?.188:', 'v.w14?(grandPrix?.148:.167):')
        prefix('v.r26?1.64:', 'v.w14?1.86:')
        prefix('v.mp421?.035:-.009','v.w14?.023:')
        prefix('if(v.mp421||v.hybrid)palm.set(', 'if(v.w14)palm.set(detail>0?.126:-.126,.016,.048);\n     else ')
        prefix('eye.x-=clamp(gSide*','if(v.w14&&grandPrix)eye.z+=.052;\n   ')
    if main or name=='pitmap.js':
        patch('const f=s.r26?1.70:', 'const f=s.w14?1.9956338:s.r26?1.70:')
        patch(',r=s.r26?1.70:', ',r=s.w14?1.5947785:s.r26?1.70:')
    if main or name=='pitcrew.js':
        prefix('v.rb22?(front?.791:.736):','v.w14?(front?.836725:.8129088):')
        prefix('v.r26?(front?-1.7:1.7):','v.w14?(front?-1.9956338:1.5947785):')
        patch('const radius=v.r26?.354:', 'const radius=v.w14?.363:v.r26?.354:')
        patch('PIT.stall+turn.x,contactFor(v).r,','PIT.stall+turn.x,v.w14?w14Wheels[spin.name.slice(-2)].center[1]:contactFor(v).r,')
    if main or name=='rendering.js':
        prefix('if(state.rb22&&options.inspect&&options.studio){','''if(state.w14&&options.inspect&&options.studio){
   (w14Studio??=makeW14Studio())();
   lastReflection=false;lastShadow=-1;
 }else ''')
    if main or name=='grandprix.js':
        prefix(" rb22:['Red Bull RB22"," w14:['Mercedes-AMG W14 · 44',2023,'#82e7c2'],\n")
        prefix("model==='rb22'||","model==='w14'||",3 if main else 2)
        prefix("p.rb22?.2395:","p.w14?.5155455:")
    if main or name=='raceui.js':
        prefix("if(entries.some(e=>e.model==='rb22'))await prepareRB22();","if(entries.some(e=>e.model==='w14'))await prepareW14();\n     ")
    if main:
        prefix('p.r26?3.4:', 'p.w14?3.5904123:')
        prefix("spec[0]==='rb22'?rb22Views():","spec[0]==='w14'?w14Views():")
        prefix("rb22Link?carKeys.indexOf('rb22'):","w14Link?carKeys.indexOf(w14Original?'w14-original':'w14'):")
        prefix("rb22Link||audiStart||","w14Link||")
        prefix("rb22Link?.[1]==='cockpit'||","w14Link?.[1]==='cockpit'||")
        prefix("rb22Link?.[1]==='pit'||","w14Link?.[1]==='pit'||")
        prefix('if(rb22Active())await prepareRB22();','if(w14Active())await prepareW14();\n')
        prefix('rb22View:i=>setView(i,true),','w14View:i=>setView(i,true),w14Part:()=>part,')
        prefix("if(rb22Link?.[1]==='studio')", """if(w14Link?.[1]==='studio'){inspection.toggle();options.studio=true}
if(w14Link&&['wing','tyre','driver','tail','helmet','dashboard','service'].includes(w14Link[1])){
 inspection.toggle();inspection.w14View({wing:11,tyre:15,driver:6,tail:8,helmet:13,dashboard:7,service:16}[w14Link[1]]);
 if(['dashboard','service'].includes(w14Link[1]))options.studio=true
}
if(w14Original)inspection.toggle();
""")
        prefix('const garageLink=additions.findIndex(', "if(w14Original)nextVehicle[carKeys.indexOf('w14-original')]=nextVehicle[carKeys.indexOf('w14')];\n")
        patch("fleet.push([a[2],","fleet.push([a[2],a[0]==='w14'?'2023  /  V6 HYBRID  /  8 SPEED':")
        patch('selection>=4&&!s.r26||','selection>=4&&!s.r26&&!s.w14||')
        patch("hint.lastElementChild.innerHTML=s.r26?","hint.lastElementChild.innerHTML=s.w14?'ERS overtake<kbd>Hold X</kbd>':s.r26?")
        patch("lastElementChild.hidden=!(s.r26||s.w11||s.x01);","lastElementChild.hidden=!(s.w14||s.r26||s.w11||s.x01);")
        patch("find('inspectWing').hidden=!(s.r26||s.rb20||s.mp421);","find('inspectWing').hidden=!(s.w14||s.r26||s.rb20||s.mp421);")
        prefix("const hint=find('drsControl');","""find('inspectWing').innerHTML=s.w14?'<b>G</b> WINGS':'<b>G</b> FRONT WING';
      find('inspectWing').title=s.w14?'Front wing / rear DRS (G)':'Front wing (G)';
      """)
        patch("if(state.r26){setView(part===11?12:11,true);return}","if(state.w14||state.r26){setView(part===11?12:11,true);return}")
        patch('if(!(state.r26||state.rb20||state.mp421)||','if(!(state.w14||state.r26||state.rb20||state.mp421)||')
        prefix('part=n;lensCut=cut;goal.set(views[selection][part]);', "if(state.w14&&(part===7||n===7||part===16||n===16))cut=true;\n   ")
        patch("const dist=state.x01&&part===0?10.30763:5.85;","const dist=state.w14&&part===7?.416:state.x01&&part===0?10.30763:5.85;")
        patch("if(car.helmet)car.helmet.visible=options.inspect||options.view!==1;","if(car.helmet)car.helmet.visible=!car.hideHead&&(options.inspect||options.view!==1);")
        patch("setText(flap,s.r26?","setText(flap,s.w14?(s.drs>.5?'DRS OPEN':s.drsReady?'SHIFT · DRS':s.started?'DRS  —':'SHIFT · DRS')+(s.boost>98?'  /  X':''):s.r26?")
        prefix("if(key==='rb22'&&!rb22Asset){","""if(key==='w14'&&!w14Asset){
   const before=selection; audiSwitching=true;
   const message=document.createElement('div');
   message.style.cssText='position:fixed;z-index:200;top:17%;left:50%;transform:translateX(-50%);padding:14px 22px;color:white;background:#10151dec;font:600 13px system-ui;border-radius:6px';
   message.textContent='W14   /   44   ·   LOADING';document.body.append(message);
   try{await prepareW14();message.remove()}
   catch(e){console.error(e);message.textContent='W14 · Check Garage/data';setTimeout(()=>message.remove(),4500);return}
   finally{audiSwitching=false}
   if(before!==selection||grandPrix||(state.started&&!options.paused&&!options.watch))return
 }
 """)
        prefix('!s.rb22&&','!s.w14&&')
        if not re.search(r'if\(\([^\n]*s\.w14\|\|[^\n]*studioButton\.getAttribute',s):
            patch('s.rb22||s.x01','s.w14||s.rb22||s.x01')
        prefix('!state.rb22&&','!state.w14&&')
    if path==top/'Garage/index.html':
        patch("['w14','Mercedes','W14',2023]","['w14','Mercedes','W14 · 44',2023]")
        prefix('id==="rb22"?',"""id==="w14"?'<a href="../W14/index.html">图集</a>':""")
        if 'W14 使用 2023' not in s:
            s=s.replace('E20 沿用 MP4-21','W14 使用 2023 八挡混动与后翼 DRS。E20 沿用 MP4-21')
            s=s.replace('其余两辆沿用 RB20','SF-26 沿用 RB20').replace('其余三辆沿用 RB20','其余两辆沿用 RB20').replace('其余四辆沿用 RB20','其余三辆沿用 RB20')
    if path==top/'Garage/CREDITS.md':
        tag='Local file: mercedes_w14.glb.'
        suffix(tag,' 精细版、44 号装备和游戏适配见 [W14 署名和变更](../W14/CREDITS.md)。')
    if name=='collection.json':
        before=json.loads(s)
        patch('"name":"W14","variant":"E PERFORMANCE"','"name":"W14 · 44","variant":"E PERFORMANCE"')
        patch('"file":"Garage/models/mercedes_w14.glb","scale":0.785','"file":"W14/W14.glb"')
        assert [x for x in before if x['key']!='w14']==[x for x in json.loads(s) if x['key']!='w14']
    return s

def update(path,raw,code):
    # 保留离线入口中的大型资源行，避免将数百 MB 的二进制编码反复转成宽字符。
    cache=[]
    def protect(match):
        cache.append(match.group())
        return b'/*W14-BINARY-%d*/'%len(cache)
    text=re.sub(rb'(?m)^[^\n]{150000,}',protect,raw).decode('utf-8')
    sep='\r\n' if '\r\n' in text else '\n'
    changed=install(path,text.replace('\r\n','\n'),code)
    assert install(path,changed,code)==changed,('重复装配产生差异',path)
    payload=changed.replace('\n',sep).encode()
    assert payload.count(b'/*W14-BINARY-')==len(cache)
    return re.sub(rb'/\*W14-BINARY-(\d+)\*/',lambda m:cache[int(m[1])-1],payload)

def stamp(path):
    return path.stat().st_mtime_ns if path.is_file() else None

def digest(data):
    return hashlib.sha256(data).hexdigest()

def write(path,data,ts):
    tmp=path.with_suffix('.w14-'+str(os.getpid()))
    try:
        tmp.write_bytes(data)
        if stamp(path)!=ts:raise RuntimeError('文件已被另一会话更新，请重新装配 '+str(path))
        tmp.replace(path)
    finally:tmp.unlink(missing_ok=True)

def run():
    publish='--publish' in sys.argv
    code=module()
    (base/'work/module.js').write_text(code,encoding="utf-8")
    parts=['Garage/source/cars.js','Garage/index.html','Garage/CREDITS.md','Hall/src/collection.json']+['Circuit/source/'+k+'.js' for k in ('dynamics','acoustics','camera','pitmap','pitcrew','rendering','grandprix','raceui')]
    changes={};report=[]
    for name in parts+['index.html']:
        p=top/name
        if not p.exists() and name!='index.html':continue
        ts=stamp(p);raw=p.read_bytes()
        patched=update(p,raw,code)
        report.append(dict(file=name,mtime_ns=ts,old=digest(raw),new=digest(patched),delta=len(patched)-len(raw)))
        if raw!=patched:changes[p]=(ts,patched)
    data=base/'work/mercedes_w14_detail.js'
    target=top/'Garage/data'/data.name
    if data.exists() and (not target.is_file() or data.read_bytes()!=target.read_bytes()):
        write(target,data.read_bytes(),stamp(target))
    assert target.is_file()
    if publish:
        thumb=top/'Garage/previews/w14.jpg'
        pic=(base/'previews/Garage.jpg').read_bytes()
        if not thumb.exists() or pic!=thumb.read_bytes():changes[thumb]=(stamp(thumb),pic)
        assert all(stamp(p)==t for p,(t,b) in changes.items())
        for p,(t,b) in changes.items():write(p,b,t)
    else:
        dest=top/'.w14-preview.html'
        write(dest,patched,stamp(dest))
    log=base/'checks'/('publish.json' if publish else 'preview.json')
    # 只刷新主图时保留首次装配共享源码的前后摘要。
    if not publish or top/'index.html' in changes or not log.exists():
        log.write_text(json.dumps({'time':datetime.now().astimezone().isoformat(),'files':report},indent=1),encoding='utf-8')
    print('Published' if publish else 'Prepared preview',len(patched),'bytes, changed',list(str(p.relative_to(top)) for p in changes))

if __name__=='__main__':run()
