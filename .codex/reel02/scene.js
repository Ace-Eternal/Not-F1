import * as T from 'three'
import {Gallery,carModel,release} from './world.mjs'
import {studio} from './room.mjs'
import {RectAreaLightUniformsLib} from 'three/addons/lights/RectAreaLightUniformsLib.js'
import shadows from './shadows.json' with {type:'json'}
import cars from './collection.json' with {type:'json'}
const canvas=document.createElement('canvas'),r=new T.WebGLRenderer({canvas,antialias:true,preserveDrawingBuffer:true})
r.setSize(960,402);r.toneMapping=T.ACESFilmicToneMapping;r.toneMappingExposure=1.12
const s=new T.Scene(),cam=new T.PerspectiveCamera(26,960/402,.04,650),env=studio(r,s)
cam.layers.enable(1)
const box=new T.BoxGeometry(),V=(...v)=>new T.Vector3(...v),PI=Math.PI
function block(x,y,z,w,h,d,c,basic=false){
 const o=new T.Mesh(box,basic?new T.MeshBasicMaterial({color:c}):new T.MeshStandardMaterial({color:c}));o.position.set(x,y,z);o.scale.set(w,h,d);s.add(o);return o
}
async function vehicle(i,hd){
 let a=await carModel(i,hd);a.rotation.y=0;a.position.set(0,0,0)
 a.traverse(o=>{if(o.material?.envMapRotation)o.material.envMapRotation.y=0})
 let map=await new T.TextureLoader().loadAsync('data:image/png;base64,'+shadows[cars[i].key])
 let sh=new T.Mesh(new T.PlaneGeometry(3.8,7.6),new T.MeshBasicMaterial({color:0,alphaMap:map,opacity:1,transparent:true,depthWrite:false}))
 sh.rotation.x=-PI/2;sh.position.y=.008;a.add(sh);s.add(a);return a
}
function aim(x,y,z,a,b,c,f){cam.position.set(x,y,z);cam.lookAt(a,b,c);cam.fov=f;cam.updateProjectionMatrix()}
const clamp=t=>Math.min(1,Math.max(0,t)),sm=t=>clamp(t)**2*(3-2*clamp(t))
RectAreaLightUniformsLib.init()
s.background=new T.Color(0x09111c);s.fog=new T.FogExp2(0x07111d,.046)
s.environmentIntensity=.64
const floor=block(0,-.055,0,120,.11,120,0x1e2a3a);floor.material.roughness=.52;floor.material.metalness=.42
const key=new T.RectAreaLight(0xe8f5ff,14,5,.52),rim=new T.RectAreaLight(0xffe3c9,10,.58,5)
s.add(key,rim)
const fill=new T.SpotLight(0xe1ebff,42,14,.78,.85);fill.position.set(-1,5,-1);s.add(fill)
let hero,idx=-1,gallery,pack
// 起始秒、车号索引、环绕起止角、距离、高度、焦点纵深和视场
const cuts=[
[0,4,102,68,3.25,1.5,1.08,.83,.77,-.75,17],
[2.5,4,61,103,3.85,1,.47,.36,.36,1.82,17],
[4.5,4,35,-10,4.8,.48,.19,.19,.19,2.28,16],
[6.5,4,-49,-92,3.4,2.4,1.75,.82,.79,.08,17],
[8.5,4,-26,-72,7.25,1.5,2.12,.5,.48,0,22],
[12,1,59,13,7.15,.56,1.13,.48,.45,0,22],
[15,2,141,100,7.36,1.14,1.75,.53,.45,0,21],
[17,3,81,96,7.4,.92,1.05,.48,.46,0,22],
[18,4,96,111,7.4,1.05,1.2,.48,.46,0,22],
[19,6,111,134,7.4,1.2,1.45,.48,.46,0,22],
[20.5,7,45,10,4.95,.72,.34,.28,.25,2.12,17],
[21.5,7,21,64,7.1,1.17,1.88,.51,.48,0,22],
[24,5,-50,-73,7.3,1.8,1.31,.48,.48,0,22],
[25.5,10,-73,-96,7.3,1.31,.85,.48,.48,0,22],
[27,8,-135,-112,7.38,.75,1.17,.52,.5,0,22],
[28.5,9,-112,-89,7.38,1.17,1.59,.52,.5,0,22],
[30,11,-35,35,7.05,1.6,.66,.52,.49,0,21],
[32.5,0,125,39,6.65,1.3,.66,.53,.48,0,22],
[36,0,26,-24,4.05,1.4,1.04,.83,.8,.12,18],
[38,0,-70,-114,3.95,.67,.4,.41,.4,-1.52,16],
[40,0,179,146,5.3,.39,.74,.53,.45,-1.46,20]]
async function salon(t){
const [start,i,a,b,d,y,h,l,m,z,f]=cuts.filter(k=>k[0]<=t).at(-1),u=(t-start)/((cuts.find(k=>k[0]>t)?.[0]||42)-start)
if(idx!==i){if(hero){s.remove(hero);release(hero)}hero=await vehicle(i,true);idx=i}
const theta=(a+(b-a)*u)*PI/180
aim(d*Math.sin(theta),y+(h-y)*u,d*Math.cos(theta),0,l+(m-l)*u,z,f)
key.position.set(3.7*Math.cos(u*PI),2.7,4.6-9.2*u);key.lookAt(0,.4,0)
rim.position.set(-3.4,1.8,-3+6*u);rim.lookAt(0,.6,0)
s.environmentRotation.y=.8*t
r.toneMappingExposure=1.18*(.02+.98*sm(t/1.35))
}
window.shoot=async t=>{
 if(t>=92)return hall(t)
 if(t<42)await salon(t);else await grid(t)
 r.render(s,cam);return canvas.toDataURL('image/jpeg',.96)
}
async function track(){
 s.clear();s.fog=new T.FogExp2(0xffddb3,.0076);s.background=new T.Color(0xffddb3);s.environmentIntensity=.37
 const sun=new T.DirectionalLight(0xffd198,3.4);sun.position.set(-12,7,-10);s.add(sun,new T.HemisphereLight(0xffebdb,0x978a80,.68))
 const sky=new T.Mesh(new T.SphereGeometry(480,48,24),new T.ShaderMaterial({side:T.BackSide,vertexShader:'varying vec3 P;void main(){P=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`varying vec3 P;void main(){vec3 d=normalize(P);float a=distance(d,normalize(vec3(-.135,.068,-1.)));vec3 c=mix(vec3(1.,.82,.63),vec3(.32,.5,.7),smoothstep(.0,.31,d.y));gl_FragColor=vec4(c+vec3(1.,.7,.35)*(.11*exp(-6.*a)+.45*exp(-30.*a)+.7*(1.-smoothstep(.011,.013,a))),1.);}`}))
 s.add(sky)
 let seed=48;const rnd=()=>((seed=seed*16807%2147483647)/2147483647)
 const tex=document.createElement('canvas');tex.width=tex.height=1024
 let g=tex.getContext('2d'),pix=g.createImageData(1024,1024)
 for(let j=0;j<pix.data.length;j+=4){let k=44+rnd()*43;pix.data.set([k,k+1,k+3,255],j)}
 g.putImageData(pix,0,0)
 for(let j=0;j<150;j++){g.fillStyle='rgba(20,15,15,.055)';g.fillRect(rnd()*1024,0,rnd()*14,1024)}
 const road=block(0,-.1,-130,16,.2,400,0xffffff),map=new T.CanvasTexture(tex);map.wrapS=map.wrapT=T.RepeatWrapping;map.repeat.set(1,25);map.colorSpace=T.SRGBColorSpace;map.anisotropy=16;road.material.map=map;road.material.roughness=.79
 const chalk=0xf1eee3
 block(0,-.22,-130,280,.25,430,0x776945)
 block(0,.001,0,16,.004,.46,chalk)
 for(let i=0;i<12;i++){
 const z=-5-i*5.2,x=i%2?2.72:-2.72
 block(x,.002,z+2.95,2.65,.004,.11,chalk)
 for(const sign of [-1,1])block(x+sign*1.28,.002,z+2.36,.1,.003,1.19,chalk)
 }
 for(const a of [-1,1]){
 block(a*7.1,.002,-130,.17,.004,395,chalk)
 block(a*9,.57,-130,.44,1.14,400,0xaaa9a5)
 for(let j=0;j<65;j++){
 let z=30-j*5
 block(a*7.65,.004,z,.72,.02,5,j%2?chalk:0xb9432c)
 block(a*9,2.08,z,.082,2.34,.085,0x272833)
 block(a*8.74,.56,z,.07,.84,4.9,j%4<2?0x162336:0xad301d)
 if(j%4===0){
 block(a*11,4.5,z,.13,9,.13,0x363641)
 block(a*10,9,z,2.2,.13,.3,0xe6e1ce)
 }
 if(j%2===0){
 const h=4+rnd()*7
 const tree=new T.Mesh(new T.ConeGeometry(3+rnd()*3,h,8),new T.MeshStandardMaterial({color:0x39412a}));tree.position.set(a*(15+rnd()*8),h/2,z);s.add(tree)
 }
 }
 for(let y of [1.6,2.35,3.17])block(a*9,y,-130,.04,.038,400,0x313039)
 }
 for(let i=0;i<21;i++){
 const z=14-i*7
 block(15,3.3,z,8,6.6,6.99,0x494745);block(10.94,2,z, .14,3.55,6.5,0x22252a)
 block(10.9,5.38,z,.2,1.9,6.76,0x354454);block(14.7,6.71,z,10,.2,7,0xd5c8b0)
 block(11,4.18,z,1.4,.13,6.94,0xe1d6c1);block(10.6,3.88,z,.14,.09,5.8,0xffeac2,true)
 block(-16,8.2,z,12,.3,7,0x525256);block(-19,4,z,.3,8,.3,0x292c35)
 for(let k=0;k<8;k++)block(-11.3-k*1.12,1.35+k*.55,z,1.14,.66,7,k%2?0x473b35:0x6f6052)
 }
 for(const z of [-110,-225]){
 block(0,6.8,z,23,1.4,.7,0x243144)
 for(const a of [-10,10])block(a,3,z,.55,6,.55,0x30303a)
 let sign=document.createElement('canvas');sign.width=1024;sign.height=64
 let ctx=sign.getContext('2d');ctx.font='italic bold 49px Arial';ctx.fillStyle='white';ctx.textAlign='center';ctx.fillText('VALE DOURADO     /     MOTORSPORT',512,50)
 const label=block(0,6.8,z+.37,21,1.34,.02,0xffffff,true);label.material.map=new T.CanvasTexture(sign);label.material.transparent=true
 }
 r.shadowMap.enabled=true
 r.shadowMap.type=T.PCFShadowMap
 sun.castShadow=true
 sun.shadow.mapSize.set(2048,2048)
 Object.assign(sun.shadow.camera,{left:-45,right:45,bottom:-45,top:45,near:.5,far:200})
 sun.shadow.bias=-.00022;sun.shadow.normalBias=.025;s.add(sun.target)
 road.receiveShadow=true
 s.traverse(o=>{if(o.isMesh&&o.geometry===box&&o.position.y>1)o.castShadow=true})
 pack=await Promise.all([0,7,6,10,11,8,4,5,3,9,2,1].map(i=>vehicle(i,false)))
 pack.forEach(a=>a.traverse(o=>{if(o.isMesh&&!o.material.transparent)o.castShadow=true}))
 window.sun=sun
}
async function grid(t){
 if(!pack)await track()
 if(t>=78){
 const u=(t-78)/3,lead=-111+u*122
 pack.forEach((o,i)=>{
 o.visible=i===1||i===2
 o.position.set(i===1?1.49:-1.49,0,lead+(i===1?2:-2)*(1-2*u))
 })
 window.sun.target.position.set(0,0,lead);window.sun.position.set(-52,42,lead-29)
 s.fog.density=.009
 aim(-6.3,.67+.61*u,lead+5.9-10*u,-.45,.54,lead+.22,26)
 return
 }
 const v=t-47
 const xs=[0,1.67,-1.67,3.4,-3.4,0,-1.75,1.75,-5.18,5.18,-3.45,3.45],ds=[0,7,7,14,14,14,21,21,21,21,28,28]
 const z=v<6?-83+(v-6)*35:-83+78*(1-(1-clamp((v-6)/4.46))**2)
 window.sun.target.position.set(0,0,z-21);window.sun.position.set(-52,42,z-50)
 pack.forEach((o,i)=>{
 const q=sm((v-7.55-i*.084)/2.31),k=sm((v-6.85)/2.95)
 o.position.set(xs[i]*(1-q)+(i%2?2.72:-2.72)*q,0,z-ds[i]-(i*5.2-ds[i])*k-0.39*i*sm((v-8)/2.2)*(1-sm((v-10.2)/1.95)))
 o.rotation.y=(i%2?1:-1)*.093*Math.sin(PI*q)
 o.visible=v>=1.95
 })
 r.toneMappingExposure=1.08
 if(v<6){
 s.fog.density=.005+.009*(1-sm((v-1.9)/1.9))
 aim(0,.19,2.1,0,.84,-90,14.2-11.05*sm((v-.85)/3.95))
 }else if(v<9.1){
 s.fog.density=.007
 aim(1.8-(v-6)*1.3,12+(v-6)*1.1,z+18,0,0,z-10,37)
 }else{
 aim(-5.6+(v-9.1)*.55,2.9+(v-9.1)*.83,9,0,.28,-9,29)
 }
}
async function hall(t){
 if(!gallery){
 const c=document.createElement('canvas')
 gallery=new Gallery(c,{progress(){},location(){},error:console.error})
 await gallery.load()
 }
 const a=gallery.camera,u=1-(1-clamp((t-92)/6.5))**2
 a.position.set(.2*(1-u),1.14+3.03*u,-3.45+5.64*u)
 a.lookAt(0,.78+1.32*u,-8.75-7*u);a.fov=28+11*u;a.updateProjectionMatrix()
 gallery.draw(true)
 return gallery.canvas.toDataURL('image/jpeg',.96)
}

