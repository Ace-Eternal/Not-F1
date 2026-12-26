/* Silent 60 Hz film from the offline game. Real suspension, contact, tyre
   exposure and wind. Camera tracks are evaluated in the car or course frame.
   Pass a destination .mp4, or use VD_CONTACT=1 and a folder of sample stills. */
'use strict';
const {edit,withGame,root}=require('./browser.cjs');
const {spawn}=require('node:child_process'),{once}=require('node:events');
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const contact=!!process.env.VD_CONTACT,width=+(process.env.VD_WIDTH||(contact?960:1920)),fps=60;
const dest=path.resolve(process.argv[2]||path.join(root,'Circuit/previews/Forest-and-rubber.mp4'));
const shots=[
 // Vehicle, frames, trajectory and lens at the in/out points.
 {id:4,n:209,run:1101,view:0},
 {id:4,n:191,orbit:[[-1.85,.20,11.15,-.803,.362,-1.94],[-2.31,.502,5.52,-.832,.541,-1.98]]},
 {id:4,n:163,run:541,follow:[[-1.746,.614,.59,-.72,.49,-1.88,45],[-1.67,.59,-.59,-.78,.452,-1.878,47]]},
 {id:4,n:164,track:[[682,-3.37,.951,33,-.58,1.94,55],[698,-3.20,.919,35,-.61,1.53,55]]},
 {id:4,n:149,track:[[1211.5,-6.54,1.24,9.53,-15,3.31,39],[1214,-6.51,1.46,8.2,-15,3.77,40]]},
 {id:4,n:152,track:[[1221.2,10.79,1.09,5.84,15.91,1.25,40],[1222.5,10.78,1.27,4.91,16.2,1.42,39]]},
 {id:0,n:177,orbit:[[-2.58,.39,9.41,-.816,.349,-1.667],[-2.155,.546,5.53,-.828,.474,-1.68]]},
 {id:3,n:165,orbit:[[-2.43,.437,7.32,-.826,.436,-2.063],[-1.91,.203,10.51,-.835,.33,-2.052]]},
 {id:4,n:171,service:.235,pit:[[-1.44,1.272,-4.86,-1.23,.59,-1.84,39],[-1.34,1.05,-4.12,-1.257,.48,-1.822,41]]},
 {id:3,n:200,run:2613,view:1},
 {id:4,n:181,run:544,follow:[[-4.63,1.33,-6.44,-.09,.433,-.825,30],[-3.72,1.083,-6.93,-.09,.39,-.776,29]]},
 {id:4,n:207,run:2814,view:0}
];
function rig(shots){
  const keys=new Set(),dt=1/120;
  const point=(s,d,y)=>{
    const p=sample(s);
    return vec(p.x+d*p.rx,roadY(s,d)+y,p.z+d*p.rz)
  };
  const chase=(x,y,z)=>vec(x,y,z).applyQuaternion(car.root.quaternion).add(car.root.position);
  const box=(x,y,z)=>vec(PIT.stall+x,y,-PIT.stop+z);
  const blend=(a,b,k)=>a.map((v,i)=>v+(b[i]-v)*k);
  const advance=()=>{
    dynamics.step(dt,keys);clock+=dt;
    if(state.impact>.04||state.surface!=='road')throw Error('Unexpected contact '+state.s)
  };
  let which=-1,prev=-1;
  options.hud=options.sound=options.music=false;
  quality=2;film.resize(2);
  function draw(i,j,output){
    const q=shots[i],progress=j/(q.n-1);
    if(i!==which||j<=prev){
      which=i;prev=0;keys.clear();clock=0;
      options.inspect=!!q.orbit;options.watch=!!q.run;options.view=q.view||0;
      mountCar(q.id);car.root.visible=!q.track;
      dynamics=carPhysics();state=dynamics.state;
      if(q.run)startProLap();
      if(q.pit){dynamics.pitRequest();keys.add('KeyW')}
      for(let count=0;(q.run&&(!state.timing||state.s<q.run))||(q.pit&&state.pit.service<q.service);count++){
        if(count>16000)throw Error('No entry '+i);
        advance()
      }
      snap=true
    }
    const k=q.orbit||q.pit ? progress*(.42+.58*progress*(3-2*progress)):progress;
    const keysForPose=q.orbit||q.pit||q.follow||q.track;
    const p=keysForPose?blend(...keysForPose,k):null;
    window.vdEye=null;
    if(q.run||q.pit){
      for(let step=0;step<(j-prev)*2;step++)advance()
    }else{
      clock=j/60;
      if(q.track){
        const r=sample(p[0]);
        Object.assign(state,{s:p[0],x:r.x,y:r.y,z:r.z,yaw:Math.atan2(r.tx,-r.tz)})
      }
    }
    if(p)window.vdEye=()=>{
      camera.up.set(0,1,0);
      if(q.orbit){
        const [a,b,field,x,y,z]=p;
        const focus=vec(state.x+x,state.y+y,state.z+z);
        camera.fov=field;
        camera.position.set(Math.sin(a)*Math.cos(b),Math.sin(b),Math.cos(a)*Math.cos(b)).multiplyScalar(5.85).add(focus);
        camera.lookAt(focus)
      }else{
        const [x,y,z,u,v,w,field]=p,place=q.track?point:q.pit?box:chase;
        camera.fov=field;camera.position.copy(place(x,y,z));camera.lookAt(place(q.track?x+u:u,v,w))
      }
      camera.updateProjectionMatrix();camera.updateMatrixWorld()
    };
    const gl=renderer.getContext();
    if(j===0){paint(0);snap=true;paint(0);snap=true}
    if(j>prev+1)snap=true;
    paint(1/60);prev=j;
    if(gl.isContextLost()||gl.getError()!==gl.NO_ERROR)throw Error('WebGL failed at '+i+' / '+j);
    if(output)return {jpg:canvas.toDataURL('image/jpeg',.982).split(',')[1],s:state.s,service:state.pit.service,kph:state.speed*3.6}
  }
  window.vdTool=draw
}
async function main(){
 const folder=contact?dest:path.dirname(dest);
 fs.mkdirSync(folder,{recursive:true});
 await withGame({hash:'#rb20',width,height:Math.round(width*9/16),modify:src=>{
   src=edit(src,'if(options.inspect)inspection.orbit(state,dt);','if(window.vdEye)window.vdEye();else if(options.inspect)inspection.orbit(state,dt);');
   // The live game can alternate reflection frames. Sample them at the full
   // recording rate so they move continuously over a virtual camera cut.
   src=edit(src,'if(planar&&(snap||!lastReflection||','if(planar&&(window.vdTool||snap||!lastReflection||');
   return edit(src,'tick(0);','('+rig.toString()+')('+JSON.stringify(shots)+');')
 }},async page=>{
   const temp=path.join(folder,'.vale-'+process.pid+'.mp4');
   const enc=contact?null:spawn(process.env.FFMPEG||'ffmpeg',['-nostdin','-loglevel','error','-y','-f','image2pipe','-framerate',String(fps),'-vcodec','mjpeg','-i','pipe:0',
     '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-an','-c:v','libx264','-threads','5','-preset','fast','-crf','16',
     '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',temp],{stdio:['pipe','inherit','inherit']});
   const done=enc?once(enc,'close'):null;
   let total=0;
   try{
     for(let i=0;i<shots.length;i++){
       const id=String(i+1).padStart(2,'0');
       if(contact&&process.env.VD_ONLY&&!new RegExp(process.env.VD_ONLY).test(id))continue;
       const n=shots[i].n,frames=contact?[0,Math.floor(n*.5),n-1]:Array.from({length:n},(_,j)=>j);
       for(const j of frames){
         const info=await page.evaluate(([i,j])=>vdTool(i,j,true),[i,j]);
         const bytes=Buffer.from(info.jpg,'base64');
         assert(bytes.length>10000,'Empty frame '+j);
         if(contact)fs.writeFileSync(path.join(dest,id+'-'+String(j).padStart(3,'0')+'.jpg'),bytes);
         else if(!enc.stdin.write(bytes))await once(enc.stdin,'drain');
         total++;
         if(contact||j===n-1)console.log('Shot',id,'frame',j,Math.round(info.s)+'m',Math.round(info.kph)+'km/h',info.service.toFixed(2)+'s',total)
       }
     }
   }finally{if(enc)enc.stdin.end()}
   if(enc){
     assert.equal((await done)[0],0);assert.equal(total,shots.reduce((sum,q)=>sum+q.n,0));
     fs.renameSync(temp,dest);console.log(total,'frames',dest)
   }
 })
}
main().catch(e=>{console.error(e);process.exitCode=1})
