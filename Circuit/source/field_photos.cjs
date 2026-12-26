/* Repeatable, matched-lens stills from the running WebGL renderer. The source
   document is never modified. VD_GAME can point to a previous standalone build. */
'use strict';
const fs=require('node:fs'),path=require('node:path');
const {edit,withGame}=require('./browser.cjs');
const folder=path.resolve(process.argv[2]||'Circuit/previews/woodland');
const width=Number(process.env.VD_WIDTH||1920);
const frames=[
  ['grove',1230,0,1.22,23,0,3.2,56],
  ['hillside',500,0,1.3,29,.4,2.38,51],
  ['pines',746,-2.5,1.31,26,2,4.6,62],
  ['canopy',2706,-2,1.02,27,0,7.55,63],
  ['valley',2178,1,1.43,32,-3,4.81,39],
  ['armco',1333,-5.2,1.23,12,-10,2.27,47],
  ['fern',1267,7.3,1.12,4.4,13,1.18,38],
  ['bark',1213,-6.84,1.31,8.5,-15,3.9,41],
  ['bank',548,4.9,1.23,13,13.2,3.2,47],
  ['crest',2861,0,1.4,36,0,4,51],
  ['sunlit',694,-3.21,.96,34,-.7,1.56,55],
  ['braking',666,2,1.12,40,1.3,2.18,51],
  ['moss',1222,10.57,1.25,5.11,16,1.22,42],
  ['rise',189,-3.61,1.19,40,-1,0,52],
  ['overhang',1226,-3.48,1.04,36,.82,.77,57],
  ['foothills',612,3.1,1.25,34,3.2,2.92,53],
  ['F97-tyre','wheel',0,[-2.33,.312,8.76,-.83,.326,-1.62]],
  ['F97-detail','wheel',0,[-2.184,.527,5.641,-.83,.485,-1.68]],
  ['Box-axle','pit',4,1.35,[-1.51,.81,-3.52,-1.097,.40,-1.9,38]],
  ['Box-look','pit',4,1.319,[-1.33,1.45,-4.49,-1.44,.61,-1.86,41]],
  ['Box-spare','pit',3,1.169,[-2.16,1.56,-4.24,-1.752,.58,-2.148,45]],
  ['Box-low','pit',3,1.43,[-1.34,.686,-3.258,-1.3,.414,-2,43]],
  ['Box-angle','pit',4,1.42,[-1.228,.913,-.698,-1.276,.522,-1.836,53]],
  ['Box-rear','pit',4,1.36,[-1.751,.771,3.229,-1.182,.347,1.744,44]],
  ['Box-stand','pit',3,0,[-3.424,.779,-4.462,-2.07,.42,-3.046,30]],
  ...[4,3].flatMap(id=>{
    const name=id===4?'RB20':'W11',h=id===4?.36:.335,z=id===4?-1.90:-2;
    return [[name+'-wheel','wheel',id,[-1.94,.20,10.4,-.804,h,z]],
            [name+'-tread','wheel',id,[-2.65,.325,7.42,-.84,h+.063,z-.09]],
            [name+'-detail','wheel',id,[-2.18,.53,5.38,-.84,h+.199,z-.08]],
            [name+'-rear','wheel',id,[-1.04,.27,10,-.838,h,1.74]],
            [name+'-chase','drive',id,1209,0],
            [name+'-driver','drive',id,2726,1]];
  })
];
for(const s of (process.env.VD_STATIONS||'').split(',').filter(Boolean))frames.push(['road-'+s,+s,0,1.37,30,0,4.45,52]);
function cameraRig(){
 options.hud=false;options.sound=false;
 const rig=(s,d,h)=>{
    const p=sample(s);
    return vec(p.x+p.rx*d,roadY(s,d)+h,p.z+p.rz*d)
 };
 window.vdTool=([tag,kind,a,b,c,d,e,f])=>{
   options.watch=false;options.inspect=false;options.view=0;window.overrideLens=null;
   mountCar(typeof kind==='string'?a:4);car.root.visible=typeof kind==='string';
   clock=0;dynamics=carPhysics();state=dynamics.state;
   if(kind==='wheel'){
     options.inspect=true;
     window.overrideLens=()=>{
       const [az,el,field,x,y,z]=b,point=vec(state.x+x,state.y+y,state.z+z);
       camera.up.set(0,1,0);camera.fov=field;
       camera.position.set(Math.sin(az)*Math.cos(el),Math.sin(el),Math.cos(az)*Math.cos(el)).multiplyScalar(5.85).add(point);
       camera.lookAt(point)
     };
   }else if(kind==='pit'){
     const [x,y,z,tx,ty,tz,lens]=c;
     if(b){
       dynamics.pitRequest();
       let i=0;const gas=new Set(['KeyW']);
       while(state.pit.service<b&&i++<12000)dynamics.step(1/120,gas);
       if(i>=12000)throw Error('No service');
       clock=i/120;
     }
     window.overrideLens=()=>{
       camera.up.set(0,1,0);camera.fov=lens;
       camera.position.set(PIT.stall+x,y,-PIT.stop+z);
       camera.lookAt(PIT.stall+tx,ty,-PIT.stop+tz);
     }
   }else if(kind==='drive'){
     options.watch=true;options.view=c;startProLap();
     let i=0;while((!state.timing||state.s<b)&&i++<14000)dynamics.step(1/120,held);
     clock=i/120;
   }else{
     const p=sample(kind);
     Object.assign(state,{s:kind,x:p.x,y:p.y,z:p.z,yaw:Math.atan2(p.tx,-p.tz)});
     window.overrideLens=()=>{
       camera.up.set(0,1,0);camera.fov=f;
       camera.position.copy(rig(kind,a,b));camera.lookAt(rig(kind+c,d,e));
     }
   }
   for(let i=0;i<3;i++){snap=true;paint(1/120)}
   const buffers=nature.layout().buffers;
   return {jpg:canvas.toDataURL('image/jpeg',.976).split(',')[1],
      count:buffers.filter(o=>o.visible).reduce((n,o)=>n+o.count*(o.geometry.index?.count??o.geometry.attributes.position.count)/3,0)}
 }
}
const defer='if(window.overrideLens){window.overrideLens();camera.updateProjectionMatrix();camera.updateMatrixWorld()}else ';
const scope=process.env.VD_ONLY?new RegExp(process.env.VD_ONLY):null;
fs.mkdirSync(folder,{recursive:true});
withGame({hash:'#rb20',width,height:Math.round(width*9/16),modify:src=>{
   if(process.env.VD_GAME)src=fs.readFileSync(process.env.VD_GAME,'utf8');
   const name='if(options.inspect)inspection.orbit(state,dt);';
   src=edit(src,name,defer+name);
   return edit(src,'tick(0);','('+cameraRig.toString()+')();')
}},async page=>{
 for(const shot of frames){
   if(scope&&!scope.test(shot[0]))continue;
   const data=await page.evaluate(input=>vdTool(input),shot);
   fs.writeFileSync(path.join(folder,shot[0]+'.jpg'),Buffer.from(data.jpg,'base64'));
   console.log(shot[0],data.count)
 }
}).catch(e=>{console.error(e);process.exitCode=1})
