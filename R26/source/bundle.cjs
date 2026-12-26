const fs=require('fs'),path=require('path'),zlib=require('zlib'),{execFileSync}=require('child_process')
const root=path.resolve(__dirname,'..')
process.chdir(root)
const tmp='work/viewer'
fs.mkdirSync(tmp,{recursive:true})
const src=fs.readFileSync('source/showroom.js','utf8')
const keys=Array.from(src.matchAll(/^ \['([a-zA-Z]+)',/gm),x=>x[1])
if(keys.length!==16)throw Error('Wrong number of cameras')
const nodePaths=[path.join(__dirname,'node_modules'),...(process.env.NODE_PATH||'').split(path.delimiter).filter(Boolean)]
const js=require('esbuild').buildSync({entryPoints:['source/showroom.js'],nodePaths,bundle:true,minify:true,target:'es2022',legalComments:'inline',write:false}).outputFiles[0].text
const license=fs.readFileSync(path.resolve(path.dirname(require.resolve('three')),'../LICENSE'),'utf8')
const html=fs.readFileSync('source/showroom.html','utf8').replace('/*APP*/',()=>js.replace(/<\/script/ig,'<\\/script')).split('<!--DATA-->')
const out=tmp+'/Showroom.html';fs.writeFileSync(out,html[0]+'\n<!--\n'+license+'\n-->\n')
function embed(id,buf){fs.appendFileSync(out,'<script type="application/octet-stream" id="'+id+'">'+buf.toString('base64')+'</script>\n')}
for(let i of [0,1]){
 let file=i?'R26-27.glb':'R26.glb'
 let c=tmp+'/'+file+'.gz'
 if(!fs.existsSync(c)||fs.statSync(c).mtimeMs<fs.statSync(file).mtimeMs)
   fs.writeFileSync(c,zlib.gzipSync(fs.readFileSync(file),{level:5}))
 embed('glb'+i,fs.readFileSync(c))
 for(let key of keys){
   const url=(i?'previews/27/':'previews/')+key+'.png'
   if(!fs.existsSync(url)&&process.argv.includes('--preview'))continue
   const jpg=tmp+'/'+i+key+'.jpg'
   if(!fs.existsSync(jpg)||fs.statSync(jpg).mtimeMs<fs.statSync(url).mtimeMs)
     execFileSync('sips',['-s','format','jpeg','-s','formatOptions','94',url,'--out',jpg])
   embed('img'+i+key,fs.readFileSync(jpg))
 }
}
fs.appendFileSync(out,html[1]);fs.renameSync(out,process.argv.includes('--preview')?'work/Showroom.html':'Showroom.html')
