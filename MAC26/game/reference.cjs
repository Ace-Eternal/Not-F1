// 在离线主页面副本增加拍摄机位，保留原有加载、渲染和材质逻辑。
const {chromium}=require('playwright-core'),fs=require('node:fs'),path=require('node:path');
const {pathToFileURL}=require('node:url'),assert=require('node:assert/strict');
const detail=process.env.DETAIL==='1';
const root=path.resolve(__dirname,'../..'),folder=path.join(root,detail?'MAC26/previews/game':'MAC26/reference/game');
const src=path.resolve(process.argv[2]||path.join(root,detail?'index.html':'MAC26/work/OriginalIndex.html'));
const probe=path.join(root,'.mac26-original-'+process.pid+'.html');
const lenses={
 FrontLeft:[-2.29,.234,33.5,0,.44,-.82],FrontRight:[2.29,.234,33.5,0,.44,-.82],
 Left:[-Math.PI/2,.087,34.8,0,.54,-.36],Right:[Math.PI/2,.087,34.8,0,.54,-.36],
 Wheel:[-1.875,.172,9.2,-.773,.36,-1.80],Cockpit:[-.32,.96,6.1,0,.648,-.675],
 Wing:[2.86,.42,12.7,0,.251,-2.78],RearWing:[.39,.265,10.94,0,.834,2.085],
 Tail:[-.21,.18,13.6,0,.526,2.119],Top:[Math.PI,1.561,54.4,0,.39,-.37]
};
function instrument(){
 const s=fs.readFileSync(src,'utf8'),mark='return {toggle,orbit,stop,';
 assert.ok(s.includes(detail?"['mac26','cadillac_mac26_detail',":"['mac26','cadillac_mac26',"));assert.equal(s.split(mark).length,2);
 const data=s.replace(mark,mark+'shot(a){part=1;p.set(a);goal.set(a);lensCut=dirty=snap=true;},')
 .replace('tick(0);\n\n\n})','window.macShot=a=>{if(a)inspection.shot(a);return [carKeys[selection],!!car.ready,options.inspect,renderer.info.render.triangles]};tick(0);\n\n\n})');
 assert.ok(data.includes('window.macShot'));fs.writeFileSync(probe,data)
}
(async()=>{
 fs.mkdirSync(folder,{recursive:true});instrument();
 const b=await chromium.launch({headless:true,executablePath:process.env.VD_CHROMIUM,args:['--enable-gpu','--ignore-gpu-blocklist','--enable-unsafe-swiftshader']});
 try{
 const errors=[],p=await b.newPage({offline:true,viewport:{width:1920,height:1080}});
 p.on('pageerror',e=>{errors.push(e.message);console.log(e.message.slice(-450))});
 p.on('console',m=>{if(m.type()==='error'||/INVALID_/.test(m.text())){errors.push(m.text().slice(-300));console.log(errors.at(-1))}});
 p.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url())});
 p.setDefaultTimeout(100000);await p.goto(pathToFileURL(probe).href+'#mac26-inspect');
 await p.waitForFunction(()=>window.macShot?.()[1]);await p.waitForTimeout(850);
 for(const [name,a] of Object.entries(lenses)){
  // 原车通用加载器在纵向减去 195 毫米，新模型减去 95.9995 毫米，两轴中心同步平移。
  if(detail)a[5]+=.0990005;
  const meta=await p.evaluate(a=>macShot(a),a);assert.deepEqual(meta.slice(0,3),['mac26',true,true]);
  await p.waitForTimeout(500);await p.screenshot({path:path.join(folder,name+'.jpg'),quality:96});console.log(name,meta);
 }
 assert.deepEqual(errors,[]);console.log(detail?'PASS detailed MAC-26 / offline':'PASS original GLB / offline');
 }finally{await b.close();fs.rmSync(probe,{force:true})}
})().catch(e=>{console.error(e);process.exitCode=1});
