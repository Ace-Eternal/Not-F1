"""MAC-26 增量装配。预览版与正式版来自同一份当前源码，保留并发更新。"""
from datetime import datetime
from pathlib import Path
import difflib
import hashlib
import json
import os
import re
import sys

base=Path(__file__).resolve().parents[1]
game=base/'game'
top=base.parent
sys.path.insert(0,str(base/'source'))
import arms

def compact(data):
    return json.dumps(data,separators=(',',':'),ensure_ascii=False)

def module():
    def read(name):
        return (game/name).read_text(encoding='utf8')
    schema=json.loads(read('groups.json'))
    table=arms.payload()
    table['poses']=table['poses'][:1]
    src=read('vehicle.js').replace('/*ASSEMBLIES*/null',compact(schema))
    for label,file in [('FLEX','flex'),('ARM_KINEMATICS','arms'),('CONTACT','contact')]:
        src=src.replace('/*'+label+'*/',read(file+'.js'))
    src=src.replace('/*ARM_TABLE*/null',compact(table))
    assert '/*' not in src
    return '\n'.join(['// MAC26 car module begin',read('decoder.js'),read('studio.js'),src,'// MAC26 car module end'])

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
    if main:
        start='// MAC26 car module begin'
        end='// MAC26 car module end'
        if start in s:
            assert s.count(start)==s.count(end)==1
            s=s[:s.index(start)]+code+s[s.index(end)+len(end):]
        else:
            anchor='// RB22 car module end'
            patch(anchor,anchor+'\n'+code,start)
    if main or name=='cars.js':
        prefix("if(spec[0]==='rb22')return makeRB22();","if(spec[0]==='mac26'&&spec[1]==='cadillac_mac26_detail')return makeMAC26();\n ")
        patch("['mac26','cadillac_mac26','CADILLAC • MAC-26',2026,1.60,-1.79,1,.53,.62]",
              "['mac26','cadillac_mac26_detail','CADILLAC • MAC-26  11',2026,1.700035,-1.700035,1,.622691,.65905]")
    if main or name=='dynamics.js':
        prefix("const rb22=custom==='rb22';","const mac26=custom==='mac26';\n  ")
        patch("rb22||custom==='r26'","rb22||mac26||custom==='r26'","||mac26||custom==='r26'")
        patch("x01,r26,","x01,r26,mac26,")
        prefix('const {mass,wheelbase,halfTrack,front,inertia,wheelRadius,halfLength,halfWidth,radius,',
               'if(mac26)Object.assign(chassis,{wheelbase:3.400071,halfTrack:.7533505,front:1.7000355,halfLength:2.613053,halfWidth:.855496});\n  ')
        if not re.search(r'(?<!\.)mac26\?\.273429:',s):
            # 保持另一车型的连续标记，避免对方重新装配时添加重复条件。
            anchor=('w17?.169:' if 'w17?.169:rb22?.2395:custom' in s else '')+'rb22?.2395:custom'
            patch(anchor,'mac26?.273429:'+anchor,n=2)
        patch('p.steer+=(target-p.steer)*ease(input?4.85:8.55,h);',
              'p.steer+=((mac26?input*Math.PI/10:target)-p.steer)*ease(input?4.85:8.55,h);')
        prefix('if(!cmd&&Math.abs(p.steer)<.00002)p.steer=0;', 'if(mac26)p.steer=clamp(p.steer,-Math.PI/10,Math.PI/10);\n    ')
        # 路肩按两种轮距采样，不依赖另一车的接入顺序。
        prefix('const f=formula?front:wheelbase*.5,r=formula?rear:f;', '''if(mac26){
        const at=(dist,x)=>shoulder(p.s+dist*along+x*across,p.d+dist*across-x*along);
        const fl=at(front,.772688),fr=at(front,-.772688),rl=at(-rear,.734013),rr=at(-rear,-.734013);
        p.y+=(fl+fr+rl+rr)*.25;
        p.slope+=(fl+fr-rl-rr)/(2*wheelbase);
        p.bank+=.25*((fr-fl)/.772688+(rr-rl)/.734013);
        return
      }
      ''')
    if main or name=='camera.js':
        prefix('eye.x-=clamp(gSide*', 'if(v.mac26&&grandPrix)eye.z+=.078;\n   ')
        prefix('v.r26?.188:', 'v.mac26?(grandPrix?.151:.175):')
        prefix('v.r26?1.64:', 'v.mac26?1.82:')
        prefix('v.mp421?.035:-.009','v.mac26?.012:')
        prefix('if(v.mp421||v.hybrid)palm.set(', 'if(v.mac26)palm.set(detail>0?.121:-.121,.008,.041);\n     else ')
    if main or name=='acoustics.js':
        prefix('s.rb22?rb22Contact:','s.mac26?mac26Contact:')
    if main or name=='pitcrew.js':
        prefix('v.rb22?(front?.791:.736):','v.mac26?(front?.772688:.734013):')
        prefix('v.r26?(front?-1.7:1.7):','v.mac26?(front?-1.7000355:1.7000355):')
    if main or name=='rendering.js':
        prefix('if(state.rb22&&options.inspect&&options.studio){','''if(state.mac26&&options.inspect&&options.studio){
   (mac26Studio??=makeMAC26Studio())();
   lastReflection=false;lastShadow=-1;
 }else ''')
    if main or name=='grandprix.js':
        prefix(" rb22:['Red Bull RB22"," mac26:['Cadillac MAC-26 · 11',2026,'#eae5dd'],\n")
        prefix("model==='rb22'||","model==='mac26'||",3 if main else 2)
        prefix('p.rb22?.2395:','p.mac26?.273429:')
    if main or name=='raceui.js':
        prefix("if(entries.some(e=>e.model==='rb22'))await prepareRB22();","if(entries.some(e=>e.model==='mac26'))await prepareMAC26();\n     ")
    if main:
        prefix("spec[0]==='rb22'?rb22Views():","spec[0]==='mac26'?mac26Views():")
        prefix("a[0]==='rb22'||","a[0]==='mac26'||")
        prefix("rb22Link?carKeys.indexOf('rb22'):","mac26Link?carKeys.indexOf('mac26'):")
        prefix("rb22Link||audiStart||","mac26Link||")
        prefix("rb22Link?.[1]==='cockpit'||","mac26Link?.[1]==='cockpit'||")
        prefix("rb22Link?.[1]==='pit'||","mac26Link?.[1]==='pit'||")
        prefix("if(rb22Active())await prepareRB22();","if(mac26Active())await prepareMAC26();\n")
        prefix("rb22View:i=>setView(i,true),","mac26View:i=>setView(i,true),")
        prefix("if(rb22Link?.[1]==='studio')", """if(mac26Link?.[1]==='studio'){inspection.toggle();options.studio=true}
if(mac26Link&&['wing','tyre','driver','tail','right','wheel','left','top','dash'].includes(mac26Link[1])){
 inspection.toggle();inspection.mac26View({wing:11,tyre:15,driver:13,tail:12,right:18,wheel:4,left:1,top:10,dash:7}[mac26Link[1]])
}
""")
        prefix("if(key==='rb22'&&!rb22Asset){","""if(key==='mac26'&&!mac26Asset){
   const before=selection; audiSwitching=true;
   const message=document.createElement('div');
   message.style.cssText='position:fixed;z-index:200;top:17%;left:50%;transform:translateX(-50%);padding:14px 22px;color:white;background:#10151dec;font:600 13px system-ui;border-radius:6px';
   message.textContent='MAC-26   /   11   ·   LOADING';document.body.append(message);
   try{await prepareMAC26();message.remove()}
   catch(e){console.error(e);message.textContent='MAC-26 · Check Garage/data';setTimeout(()=>message.remove(),4500);return}
   finally{audiSwitching=false}
   if(before!==selection||grandPrix||(state.started&&!options.paused&&!options.watch))return
 }
 """)
        prefix('!s.rb22&&','!s.mac26&&')
        prefix('s.rb22||s.x01','s.mac26||')
        prefix('!state.rb22&&','!state.mac26&&')
        patch("tyre:()=>setView(state.formula?", "tyre:()=>setView(state.mac26?15:state.formula?")
    if path==top/'Garage/index.html':
        patch("['mac26','Cadillac','MAC-26',2026]","['mac26','Cadillac','MAC-26 · 11',2026]")
        prefix('id==="rb22"?',"""id==="mac26"?'<a href="../MAC26/index.html">图集</a>':""")
        if 'MAC-26、' not in s and 'MAC-26 与' not in s and 'MAC-26，' not in s:
            s=s.replace('RB22 与两款 Audi R26','MAC-26、RB22 与两款 Audi R26')
            s=s.replace('其余两辆沿用 RB20','其余一辆沿用 RB20').replace('其余三辆沿用 RB20','其余两辆沿用 RB20').replace('其余四辆沿用 RB20','其余三辆沿用 RB20')
    if path==top/'Garage/CREDITS.md':
        tag='Local file: cadillac_mac26.glb.'
        patch(tag,tag+' 精细版、11 号车手和游戏适配见 [MAC-26 署名与变更](../MAC26/CREDITS.md)。')
    if name=='collection.json':
        before=json.loads(s)
        patch('"name":"MAC-26","variant":"CADILLAC FORMULA 1"','"name":"MAC-26 · 11","variant":"CADILLAC FORMULA 1"')
        patch('"file":"Garage/models/cadillac_mac26.glb"','"file":"MAC26/MAC26.glb"')
        assert [x for x in before if x['key']!='mac26']==[x for x in json.loads(s) if x['key']!='mac26']
    return s

def update(path,raw,code):
    # 保留离线入口中的大型资源行，避免将数百 MB 的二进制编码反复转成宽字符。
    cache=[]
    def protect(match):
        cache.append(match.group())
        return b'/*MAC26-BINARY-%d*/'%len(cache)
    text=re.sub(rb'(?m)^[^\n]{150000,}',protect,raw).decode('utf-8')
    sep='\r\n' if '\r\n' in text else '\n'
    changed=install(path,text.replace('\r\n','\n'),code)
    assert install(path,changed,code)==changed,('重复装配产生差异',path)
    # 写入简短接入差异，保留关键锚点和文件摘要，排除模型内嵌数据。
    def listing(value):
        value=re.sub(r'(?s)// MAC26 car module begin.*?// MAC26 car module end','/* MAC26 · 模型和着色器由 game 目录装配 */',value)
        return [line for line in value.splitlines() if len(line)<1000]
    diff=list(difflib.unified_diff(listing(text),listing(changed),fromfile=str(path.relative_to(top)),tofile=str(path.relative_to(top)),n=1,lineterm=''))
    if diff:
        (base/'work'/('patch-'+path.parent.name+'-'+path.name+'.diff')).write_text('\n'.join(diff),encoding='utf8')
    payload=changed.replace('\n',sep).encode()
    assert payload.count(b'/*MAC26-BINARY-')==len(cache)
    return re.sub(rb'/\*MAC26-BINARY-(\d+)\*/',lambda m:cache[int(m[1])-1],payload)

def stamp(path):
    return path.stat().st_mtime_ns if path.is_file() else None

def digest(data):
    return hashlib.sha256(data).hexdigest()

def write(path,data,ts):
    tmp=path.with_suffix('.mac26-'+str(os.getpid()))
    try:
        tmp.write_bytes(data)
        if stamp(path)!=ts:raise RuntimeError('文件已被另一会话更新，请重新装配 '+str(path))
        tmp.replace(path)
    finally:tmp.unlink(missing_ok=True)

def run():
    publish='--publish' in sys.argv
    code=module()
    (base/'work').mkdir(exist_ok=True)
    (base/'work'/'module.js').write_text(code,encoding='utf8')
    parts=['Garage/source/cars.js','Garage/index.html','Garage/CREDITS.md','Hall/src/collection.json']+['Circuit/source/'+k+'.js' for k in ('dynamics','acoustics','camera','pitcrew','rendering','grandprix','raceui')]
    changes={};report=[]
    for name in parts+['index.html']:
        p=top/name
        if not p.exists() and name!='index.html':continue
        ts=stamp(p);raw=p.read_bytes()
        patched=update(p,raw,code)
        report.append(dict(file=name,mtime_ns=ts,old=digest(raw),new=digest(patched),delta=len(patched)-len(raw)))
        if raw!=patched:changes[p]=(ts,patched)
    data=base/'work/cadillac_mac26_detail.js'
    target=top/'Garage/data'/data.name
    if data.exists() and (not target.is_file() or data.read_bytes()!=target.read_bytes()):
        write(target,data.read_bytes(),stamp(target))
    assert target.is_file()
    if publish:
        thumb=top/'Garage/previews/mac26.jpg'
        pic=(base/'previews/AfterHero.jpg').read_bytes()
        if not thumb.exists() or pic!=thumb.read_bytes():changes[thumb]=(stamp(thumb),pic)
        assert all(stamp(p)==t for p,(t,b) in changes.items())
        for p,(t,b) in changes.items():write(p,b,t)
    else:
        dest=top/'.mac26-preview.html'
        write(dest,patched,stamp(dest))
    log=base/'checks'/('publish.json' if publish else 'preview.json')
    if not publish or changes or not log.exists():
        log.write_text(json.dumps({'time':datetime.now().astimezone().isoformat(),'files':report},indent=1),encoding='utf-8')
    print('Published' if publish else 'Prepared preview',len(patched),'bytes, changed',list(str(p.relative_to(top)) for p in changes))

if __name__=='__main__':run()
