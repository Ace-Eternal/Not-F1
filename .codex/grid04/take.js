;(async()=>{
const order=['x01','sf26','w17','rb22','mac26','r26','w14','rb20','w11','r26-27','e20','mp421']
const roster=[]
options.view=0;options.inspect=false;options.watch=false
renderer.setPixelRatio(1);renderer.setSize(960,402,false)
camera.aspect=768/322;camera.near=.065
car.root.visible=false
for(const key of order){
 const fn={sf26:prepareSF26,w17:prepareW17,rb22:prepareRB22,w14:prepareW14,mac26:prepareMAC26}[key]
 if(fn)await fn()
 if(audiKey(key))await prepareAudi(key)
 const i=carKeys.indexOf(key)
 const model=garage[i]??=factories[i]()
 const motor=makePhysics(true,true,false,key==='w11',key==='rb20',key==='mp421'||key==='e20',true,key==='x01',key)
 scene.add(model.root)
 roster.push({model,p:motor.state,key})
 console.log(key,model.ready)
}
for(let n=0;n<400&&roster.some(e=>e.model.ready===false||e.key==='e20'&&!e.model.ready);n++)await new Promise(f=>setTimeout(f,40))
console.log('loaded',roster.map(e=>e.model.ready))
const xs=[0,1.72,-1.72,3.44,0,-3.44,5.1,1.7,-1.7,-5.1,3.4,-3.4],lag=[0,7,7,14,14,14,21,21,21,21,28,28]
const at=(s,x,y)=>{let a=sample(s);return new THREE.Vector3(a.x+x*a.rx,roadY(s,x)+y,a.z+x*a.rz)}
const eye=(st,x,y,ref,lat,h,f)=>{camera.position.copy(at(st,x,y));camera.lookAt(at(ref,lat,h));camera.fov=f;camera.updateProjectionMatrix()}
const output=document.createElement('canvas');output.width=768;output.height=322;let ctx=output.getContext('2d')

const shrunk=new Set()
for(const {model} of roster)model.root.traverse(o=>{
 if(!o.material)return
 for(const tex of Object.values(o.material)){
 if(!tex?.isTexture||shrunk.has(tex)||!tex.image||tex.isRenderTargetTexture)continue
 shrunk.add(tex)
 const img=tex.image,f=512/Math.max(img.width,img.height)
 if(f<1&&(img instanceof HTMLImageElement||img instanceof ImageBitmap||img instanceof HTMLCanvasElement)){
 const c=document.createElement('canvas');c.width=Math.round(img.width*f);c.height=Math.round(img.height*f)
 c.getContext('2d').drawImage(img,0,0,c.width,c.height);tex.image=c;tex.needsUpdate=true
 }
 }
})
window.roll=(t,run,src)=>{

 eval(src)
 return output.toDataURL('image/jpeg',.97)
}
})().catch(e=>{console.log(e.stack);window.err=true})
