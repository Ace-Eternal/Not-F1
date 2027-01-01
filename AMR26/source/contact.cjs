// Codex 2026-12-26 · 按渲染件原比例拼出本地质检缩略图，不回写原图。
const sharp=require(require.resolve('sharp',{paths:[__dirname+'/../../Hall/src']}))
const fs=require('node:fs')
const args=process.argv.slice(2)
const name=args.shift(),w=Number(args.shift()),cols=Number(args.shift()),h=Math.round(w*9/16)
async function run(){
  const tiles=[]
  for(const [i,n] of args.entries()){
    const file='renders/'+n+'.png'
    if(!fs.existsSync(file))throw Error('Missing '+file)
    const img=sharp(file)
    const meta=await img.metadata()
    if(meta.width<1600||meta.width*9!==meta.height*16)throw Error(file+' resolution')
    tiles.push({input:await img.resize(w,h).png().toBuffer(),left:(i%cols)*w,top:Math.floor(i/cols)*h})
    console.log(file,meta.width,meta.height)
  }
  await sharp({create:{width:cols*w,height:Math.ceil(args.length/cols)*h,channels:3,background:'#081612'}}).composite(tiles).png().toFile('checks/'+name+'.png')
}
run().catch(e=>{console.error(e);process.exitCode=1})
