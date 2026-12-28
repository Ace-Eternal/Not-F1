"""Re-use the current offline game's vehicle modules, inputs and renderer, without rewriting Vale Dourado."""
from pathlib import Path
import mmap,sys,hashlib,json,os
GAME=Path(__file__).resolve().parents[1]
KAR=GAME.parent
ROOT=KAR.parents[1]
CIR=ROOT/'Circuit/source'
WORK=GAME/'work'
SRC=GAME/'source'
ASSETS=GAME/'assets'
for folder in (WORK,ASSETS):folder.mkdir(exist_ok=True)
def between(body,start,end):
    a=body.index(start)
    return body[a:body.index(end,a+len(start))]
def cut(body,start,end,insert=''):
    return body.replace(between(body,start,end),insert+'\n',1)
def write(dst,data):
    # The page may be open during a repack. Never expose a half-written script.
    if isinstance(data,str):data=data.encode()
    if dst.exists() and dst.stat().st_size==len(data) and dst.read_bytes()==data:return
    tmp=dst.with_name('.'+dst.name+'.tmp')
    tmp.write_bytes(data);tmp.replace(dst)
def circ(name):return (CIR/(name+'.js')).read_text()
def script(srcfile):
    with srcfile.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as stream:
        pos=stream.rfind(b'<script>')
        return stream[pos:].decode()
def assets(srcfile):
    with srcfile.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as stream:
        i=stream.find(b'<script>')+8
        write(ASSETS/'engine.js',stream[i:stream.find(b'</script>',i)])
        for name in ('w11-data','rb20-data','mp421-data','vd-woodland','vd-engines','vd-gloves','vd-materials'):
            start=stream.find(b'>',stream.find(('<script id="'+name+'"').encode()))+1
            end=stream.find(b'</script>',start)
            data=stream[start:end]
            if name.endswith('-data'):
                write(ASSETS/(name+'.js'),b'window.krHybridSource='+data+b';')
            else:
                if name=='vd-woodland':data=b'"'+data+b'"'
                write(ASSETS/(name+'.js'),b'window.krRuntime["'+name.encode()+b'"]='+data+b';')
def shared():
    page=script(ROOT/'index.html')
    garage=between(page,'// Garage additions begin','const spine=new THREE.CatmullRomCurve3')
    renderer=between(page,'const scene=new THREE.Scene(), camera=new THREE.PerspectiveCamera','const silverArrows=prepareHybrid')
    renderer=renderer.replace('VALE DOURADO — 1997','Karussell').replace('vec(-.242,.331,-.94)','vec(-.83,.71,.46)')
    # One selected native model, not three offscreen cars on the start line.
    models=between(page,'const glassClip=new THREE.Matrix4()','// VD:acoustics')
    models=cut(models,'const source=document.getElementById(id),data=JSON.parse(source.textContent);','const loader=new THREE.TextureLoader(),images={};','const data=window.krHybridSource; delete window.krHybridSource;')
    tools=circ('outfit')
    cars=between(page,"const carKeys=['w11'",' // R26 game hooks')
    cars+=between(page,'function carPhysics(demo=false)','// The steering profile')
    keyboard=between(page,'const turnKeys=new Map','let dynamics=carPhysics()')
    audio=circ('acoustics')
    audio=cut(audio,'function curbLoad(s,side)','// All engines','''function curbLoad(s,side){
        const foot=contactFor(s), ax=foot.front||foot;
        const px=s.x+Math.cos(s.yaw)*side*ax.x-Math.sin(s.yaw)*ax.z;
        const pz=s.z+Math.sin(s.yaw)*side*ax.x+Math.cos(s.yaw)*ax.z;
        const q=nearRoad(px,pz),edge=krOffset(q.s,side<0?'left':'right');
        const ad=side*(q.d-edge);
        if(ad>=-.15&&ad<1.12)return smooth(-.15,.24,ad)*(1-smooth(.79,1.12,ad));
        return karOnSlab(q.s,q.d)?.16*Math.max(0,1-karJointDistance(q.s)*3.6):0;
    }
    ''')
    audio=cut(audio,'// Original eight-bar loop','function ease(param')
    audio=audio.replace('if(options.music && !score)queueScore();','')
    audio=cut(audio,'const bridge=1-smooth','const left=curbLoad','ease(reflectionGain,.050+.035*smooth(180,215,s.s)*(1-smooth(340,380,s.s)),t,.06);')
    audio=cut(audio,'let toStandX=', 'if(s.gear!==prevGear)','ease(crowd.amp,0,t);ease(scream.amp,0,t);')
    camera=circ('camera')
    camera=cut(camera,'// Keep the spring arm','const pitch=(v.formula?', '''// The finite section has no pit lane. Avoid clipping through the high outside bank.
   const eyeLoc=nearRoad(eye.x,eye.z);
   eye.y=Math.max(eye.y,roadY(eyeLoc.s,eyeLoc.d)+1.14);
   ''')
    camera=cut(camera,'} else if(grandPrix&&(', 'camera.position.copy(eye);', '''} else {
      const cell=Math.floor((v.s+12)/42);
      if(cell!==station){
        station=cell;
        const s=clamp(cell*42+23,15,506),p=sample(s);
        const d=krOffset(s,'left')-(s>206&&s<340?6.5:1.25);
        eye.set(p.x+p.rx*d,roadY(s,d)+3.45,p.z+p.rz*d);
        aim.set(v.x,v.y+.7,v.z)
      }
      target.set(v.x,v.y+.7,v.z);aim.lerp(target,1-Math.exp(-dt*25));target.copy(aim);
      fov=clamp(2*Math.atan(5.4/Math.max(1,target.distanceTo(eye)))*180/Math.PI,10,66);
    }
    ''')
    optics=circ('optics')
    optics=cut(optics,'let rw=Math.min(w,','}\n let ready=false;')
    optics=cut(optics,'if(ready)renderer.render(scene,camera);','v.copy(camera.position)','renderer.render(scene,camera);')
    pieces=[garage,renderer,models,tools,cars,keyboard,audio,camera,circ('visor'),circ('proximity'),optics]
    return '\n'.join(pieces)
if __name__=='__main__':
    write(WORK/'shared.js',shared())
    assets(ROOT/'index.html')
