const {chromium}=require('playwright'),path=require('path'),fs=require('fs'),{pathToFileURL}=require('url'),assert=require('assert/strict')
const {keyboard}=require('../../Circuit/source/check_grandprix.cjs')
const root=path.resolve(__dirname,'../..'),folder=process.env.TEST_DIR||path.join(root,'R26/work/gp')
fs.mkdirSync(folder,{recursive:true})
const file=path.join(root,'.r26-event-'+process.pid+'.html')
function inject(keyboard){
 let run=null,previous=null;
 options.sound=false
 window.eventProbe=op=>{
   const gp=grandPrix
   if(gp!==previous){run=gp&&!gp.spectating?keyboard(gp,{sample,trackLength,gpRoute,makeDriver}):null;previous=gp}
   if(gp&&op)for(let i=0;i<48000;i++){
     if((op==='go'&&gp.phase==='race'&&gp.time>1.5)||(op==='lamps'&&gp.phase==='lights'&&gp.lights>2)||op==='finish'&&gp.phase==='results')break;
     gp.step(1/120,run?run():new Set());clock+=1/120
   }
   snap=true;paint(1/60)
   const gl=renderer.getContext()
   if(gl.isContextLost()||gl.getError())throw Error('WebGL error')
   return {model:carKeys[selection],phase:gp?.phase,grid:gp?.field.map(e=>e.model),times:gp?.order.map(e=>e.finish),rivals:scene.children.filter(o=>o.name.startsWith('GP · ')&&!o.name.includes('guide')).map(o=>o.children.length)}
 }
 paint(0)
}
const source=fs.readFileSync(path.join(root,'index.html'),'utf8')
fs.writeFileSync(file,source.replace('tick(0);','('+inject.toString()+')('+keyboard.toString()+');'))
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.VD_CHROMIUM,args:['--enable-gpu','--ignore-gpu-blocklist','--use-angle=metal']})
 try{
 const p=await b.newPage({viewport:{width:1344,height:756},offline:true}),errors=[]
 p.on('pageerror',e=>{errors.push(e.message);console.log('pageerror',e.stack?.slice(0,560))})
 p.on('console',m=>{if(m.type()==='error'||/INVALID_|GL_INVALID/.test(m.text())){errors.push(m.text().slice(-440));console.log(errors.at(-1))}})
 await p.goto(pathToFileURL(file).href+'#race',{timeout:100000})
 const snap=async(label,op)=>{
   const data=await p.evaluate(arg=>eventProbe(arg),op)
   console.log(label,JSON.stringify(data))
   await p.screenshot({path:path.join(folder,label+'.jpg'),quality:94})
   return data
 }
 const click=s=>p.locator(s).click(),select=(s,v)=>p.selectOption(s,v)
 await p.waitForFunction(()=>!!window.eventProbe,null,{timeout:80000})
 for(let round=0;round<2;round++){
   if(round){await click('[data-do=setup]');await click('[data-do="spectate"]')}
   await select('#gpCount','5');await select('#gpLaps','1')
   await click('[data-pos="0"] [data-do="position"]')
   let ids=round?['r26-27','r26','rb20','r26-27','x01']:['r26','r26-27','w11','rb20','r26']
   for(const [i,key] of ids.entries())await select('[data-pos="'+i+'"] [data-key="model"]',key)
   await p.screenshot({path:path.join(folder,'menu'+round+'.jpg'),quality:94})
   await click('.gpStart')
   await p.waitForFunction(n=>window.eventProbe().grid?.[0]===n,ids[0],{timeout:60000,polling:500})
   const grid=await snap('grid'+round)
   assert.deepEqual(grid.grid,ids);assert.equal(grid.rivals.length,4)
   assert.equal((await snap('lights'+round,'lamps')).phase,'lights')
   assert.equal((await snap('go'+round,'go')).phase,'race')
   const result=await snap('finished'+round,'finish');assert.equal(result.phase,'results')
   assert(result.times.every(t=>t>0))
 }
 assert.deepEqual(errors,[]);console.log('PASS')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1}).finally(()=>fs.rmSync(file,{force:true}))
