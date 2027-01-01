const fs=require('fs'),path=require('path'),home=path.resolve('Hall/src'),lib=home+'/node_modules/',{chromium}=require(lib+'playwright'),es=require(lib+'esbuild')
;(async()=>{
const js=(await es.build({stdin:{contents:fs.readFileSync('.codex/reel02/scene.js','utf8'),resolveDir:home},bundle:true,write:false,plugins:[{name:'models',setup(b){b.onLoad({filter:/world\.mjs$/},a=>({contents:fs.readFileSync(a.path,'utf8')+'\nexport {carModel,release}'}))}}]})).outputFiles[0].text
const b=await chromium.launch({channel:'chrome',args:['--enable-gpu','--ignore-gpu-blocklist','--use-angle=d3d11','--allow-file-access-from-files']})
try{
let p=await b.newPage({viewport:{width:640,height:268}});p.on('pageerror',e=>console.log(e.message));p.on('console',m=>{if(m.type()==='error')console.log(m.text().slice(0,350))})
await p.goto(require('url').pathToFileURL(path.resolve('.codex/reel02/empty.html')).href)
await p.addScriptTag({content:js})
const list=process.argv[2]==="pass"?Array.from({length:72},(_,i)=>1872+i):process.argv[2]==='studio'?Array.from({length:1008},(_,i)=>i):process.argv[2]==='run'?Array.from({length:2400},(_,i)=>i).filter(i=>i<1008||i>=1128&&i<1440||i>=2208):process.argv.slice(2).map(t=>Math.round(t*24))
for(const i of list){
let f='.codex/reel02/'+String(i).padStart(4,'0')+'.jpg'
if(process.argv[2]==='run'&&i<1008)continue
let v=await p.evaluate(i=>window.shoot(i/24),i)
fs.writeFileSync(f,Buffer.from(v.split(',')[1],'base64'));if(i%48===0)console.log(i)
}
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})

