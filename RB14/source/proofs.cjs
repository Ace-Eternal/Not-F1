// Pair camera-matched renders and credited reference photos without moving either silhouette.
const path=require('path'),fs=require('fs'),sharp=require('../../Hall/src/node_modules/sharp'),base=path.resolve(__dirname,'..');
const cams=require('./cameras.json'),root=process.argv[2]||'checks/matched',w=+(process.env.WIDTH||1800)
;(async()=>{
fs.mkdirSync(path.join(base,root),{recursive:true})
for (const [name,c] of Object.entries(cams)){
 const car=name==='Spielberg'?'RB14':'RB14D'
 const source=path.join(base,process.argv[3]||'previews/'+car,name+'.png')
 if(!fs.existsSync(source))continue
 const [x,y,r,b]=c.crop,h=Math.round(w/c.ratio)
 const a=await sharp(path.join(base,c.photo)).extract({left:x,top:y,width:r-x,height:b-y}).resize(w,h,{fit:'fill'}).png().toBuffer()
 const m=await sharp(source).resize(w,h,{fit:'fill'}).png().toBuffer()
 const dir=path.join(base,root,name)
 await sharp(a).jpeg({quality:96,chromaSubsampling:'4:4:4'}).toFile(dir+'-photo.jpg')
 await sharp(m).jpeg({quality:96,chromaSubsampling:'4:4:4'}).toFile(dir+'-car.jpg')
 await sharp({create:{width:w,height:2*h+5,channels:3,background:'#f7f8fa'}}).composite([{input:a,top:0,left:0},{input:m,top:h+5,left:0}]).jpeg({quality:96,chromaSubsampling:'4:4:4'}).toFile(dir+'.jpg')
}
})().catch(e=>{console.error(e);process.exit(1)})
