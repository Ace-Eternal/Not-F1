const path=require('path'),fs=require('fs'),sharp=require('../../Hall/src/node_modules/sharp')
const root=path.resolve(__dirname,'..')
async function run(){
for(const car of ['RB14','RB14D']){
 const dir=path.join(root,'previews',car)
 fs.mkdirSync(dir+'/small',{recursive:true})
 for(const f of fs.readdirSync(dir).filter(n=>n.endsWith('.png'))){
    const pic=sharp(dir+'/'+f).removeAlpha(),name=f.replace('.png','.jpg')
    await pic.clone().jpeg({quality:97,chromaSubsampling:'4:4:4'}).toFile(dir+'/'+name)
    await pic.clone().resize(440,264,{fit:'contain',background:'#080c15'}).jpeg({quality:90}).toFile(dir+'/small/'+name)
    if(name==='Hero.jpg')await pic.clone().resize(1100,590,{fit:'contain',background:'#080c15'}).jpeg({quality:95}).toFile(root+'/../Garage/previews/'+car.toLowerCase()+'.jpg')
 }
}
}
run().catch(e=>{console.error(e);process.exit(1)})
