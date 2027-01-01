// 2026-12-26 · Codex。真实离线游戏的键盘、部件、轮胎和双镜回归，使用临时探针版。
const assert=require('node:assert/strict')
const path=require('node:path')
const {pathToFileURL}=require('node:url')
const {chromium}=require(require.resolve('playwright',{paths:[__dirname+'/../../Hall/src']}))
const url=pathToFileURL(path.resolve(__dirname,'../work/game-preview.html')).href
const chrome=process.env.VD_CHROMIUM||'C:/Program Files/Google/Chrome/Application/chrome.exe'
const mode=process.argv[2]||'drive'
const grab=process.argv.includes('--capture')
const args=['--enable-gpu','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--disable-background-networking']
async function test(){
 const browser=await chromium.launch({executablePath:chrome,headless:true,args})
 try{
   const errors=[],files=[]
   const p=await browser.newPage({viewport:{width:1366,height:768},offline:true})
   p.setDefaultTimeout(110000)
   p.on('pageerror',e=>{errors.push(e.message);console.log('PAGE ERROR',e.stack?.slice(0,700))})
   p.on('request',r=>{if(/^http/.test(r.url()))errors.push(r.url());if(r.url().includes('Garage/data'))files.push(r.url().split('/').pop())})
   p.on('console',m=>{if(m.type()==='error'||/INVALID_|WebGL.*warning|GLTFLoader:/.test(m.text())){
     console.log(m.type(),m.text().slice(0,380));if(m.type()==='error'||/INVALID_/.test(m.text()))errors.push(m.text().slice(0,180))
   }})
   const read=()=>p.evaluate(()=>amrTest.read())
   const press=k=>p.keyboard.press(k),down=k=>p.keyboard.down(k),up=k=>p.keyboard.up(k)
   const wait=fn=>p.waitForFunction(fn)
   const show=async name=>{
     await p.waitForTimeout(410)
     const o=await read()
     if(grab)await p.screenshot({path:path.resolve(__dirname,'../work/test-'+name+'.jpg'),quality:92})
     console.log(name,JSON.stringify(o))
     assert(!o.lost&&o.gl===0)
     return o
   }
   const open=async hash=>{
     const start=Date.now()
     await p.goto(url+'#'+hash,{waitUntil:'commit'})
     await wait(()=>window.amrTest&&!document.querySelector('#vd-loading'))
     console.log('open',hash,Date.now()-start,'ms',files)
   }
   if(mode==='drive'||mode==='look'){
     await open('amr26-cockpit')
     const first=await show('eyes')
     assert(first.loaded&&first.model==='amr26'&&first.view===1&&first.display.diodes===15&&first.display.flags===6)
     assert.deepEqual(files,['aston_martin_amr26_14.js'])
     await down('z');await p.waitForTimeout(360);await show('lcd')
     await down('q');await show('glove');await up('q');await up('z')
     await press('p');await show('inspect')
     await press('l');await show('studio')
     await press('g');await down('Shift');await wait(()=>amrTest.state.drs>.999)
     const wing=await show('wing')
     assert(wing.flap===-.15&&wing.wing===-.25&&wing.links[0]===1)
     await press('g');await show('tail');await up('Shift')
     await press('y');await show('wheel')
     await press('p')
     await down('a');await wait(()=>amrTest.state.steer<-.27)
     const left=await show('left')
     assert(left.rack< -1.9&&left.fl>left.fr&&left.suspension[0]>.9)
     await up('a');await down('d');await wait(()=>amrTest.state.steer>.27)
     const right=await show('right')
     assert(right.rack>1.9&&right.fr<right.fl&&right.suspension[1]>.9)
     await up('d')
     if(mode==='drive'){
       await wait(()=>Math.abs(amrTest.state.steer)<.001)
       await down('w');await down('x');await down('Shift')
       await wait(()=>amrTest.state.speed>39&&amrTest.state.drs>.97)
       const straight=await show('straight')
       assert(straight.speed>139&&straight.spin!==0&&straight.display.speed>120&&straight.display.gear>1&&straight.display.aero>95)
       await up('w');await up('x');await up('Shift');await down('s')
       await wait(()=>amrTest.state.drs===0)
       const stop=await show('brake')
       assert(!stop.flap&&stop.display.brake>0)
       await up('s');await press('Escape');await press('v');await wait(()=>amrTest.read().model==='w11')
       await show('w11')
     }
   }else if(mode==='pit'){
     await open('amr26-pit')
     const sample=()=>p.evaluate(()=>{
       const {car,state}=amrTest
       return ['FL','FR','RL','RR'].map(k=>{
         const spin=car.rig['Spin'+k],reserve=car.root.getObjectByName('Reserve '+k)
         return {tag:k,shift:spin.position.length(),rim:spin.children.filter(o=>o.userData.wheel_role==='rim_tyre').length,
           hub:spin.parent.children.filter(o=>o.userData.wheel_role==='hub').length,carry:reserve?.visible,tyres:reserve?.children.length,
           t:state.pit.service}
       })
     })
     assert((await read()).pit)
     await press('b');await wait(()=>!amrTest.state.pit.practice)
     await press('b');await wait(()=>amrTest.state.pit.practice)
     await down('w')
     await wait(()=>amrTest.state.pit.service>1.26)
     const change=await sample()
     console.log('change',JSON.stringify(change))
     assert(change.every(w=>w.shift>.57&&w.carry&&w.tyres===9&&w.rim===9&&w.hub===9))
     await show('service')
     await wait(()=>amrTest.state.pit.stops===1)
     assert((await sample()).every(w=>w.shift<.001&&w.rim===9&&w.hub===9))
     await wait(()=>amrTest.state.s>190&&amrTest.state.s<265&&amrTest.state.d<4&&!amrTest.state.pit.guiding)
     await up('w')
     const merge=await show('merge')
     assert(merge.practice.stops===1&&!merge.practice.lane&&(await sample()).every(w=>!w.carry))
   }else if(mode==='eyes'){
     await open('amr26-cockpit')
     await press('h')
     for(const key of ['q','e']){
       await down(key)
       await p.waitForTimeout(500)
       await show('mirror-'+key)
       await up(key);await p.waitForTimeout(440)
     }
     await wait(()=>amrTest.car.mirrors.faces.every(m=>m.passes>0))
     const rays=(await read()).mirrors
     assert(rays.every(r=>r[0]>0&&r[1][2]>.4))
     await press('h');await press('j')
     await p.selectOption('#gpCount','2')
     for(const option of await p.locator('.gpModel').all())await option.selectOption('amr26')
     await p.click('.gpStart')
     await p.locator('#vd97.gpActive .gpRow.mine').waitFor()
     const wide=await show('wide')
     assert(wide.mirrors.every(r=>r[0]>0&&r[1][2]>.8))
     const span=await p.evaluate(()=>{
       const {camera,car}=amrTest
       return car.mirrors.faces.map(({screen})=>{
         const vertices=screen.geometry.attributes.position,point=camera.position.clone()
         let edge=0
         for(let i=0;i<vertices.count;i++){
           point.fromBufferAttribute(vertices,i).applyMatrix4(screen.matrixWorld).project(camera)
           edge=Math.max(edge,Math.abs(point.x),Math.abs(point.y))
         }
         return edge
       })
     })
     console.log('mirror edges',span)
     assert(span.every(x=>x<1))
   }else if(mode==='switch'){
     await open('r26-27')
     assert.equal(files.length,1)
     await press('v');await wait(()=>amrTest.read().model==='amr26')
     await show('grid')
     const cycle=await p.evaluate(()=>{
       const a=amrTest,result=[];let id=0
       do{result.push(a.carKeys[id]);id=a.nextVehicle[id]}while(id!==0&&result.length<=a.carKeys.length)
       return [result,a.carKeys,localStorage.getItem('vale-dourado.1997.garage')]
     })
     console.log('cycle',cycle)
     assert.deepEqual(cycle[0].slice().sort(),cycle[1].slice().sort())
     assert.equal(cycle[2],'amr26')
     await press('v');await wait(()=>amrTest.read().model==='w11')
     assert.deepEqual(files,['audi_r26_27.js','aston_martin_amr26_14.js'])
   }else{
     await open(mode)
     await show(mode)
   }
   assert.deepEqual(errors,[])
   console.log('PASS',mode)
 }finally{await browser.close()}
}
test().catch(e=>{console.error(e);process.exitCode=1})
