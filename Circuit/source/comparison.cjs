/* Preserve the original WebGL frames without resampling them. Only the small
   previews are downsampled. Usage: node Circuit/source/comparison.cjs DIR_A DIR_B */
'use strict';
const sharp=require('sharp'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const dir=path.resolve(__dirname,'../previews/woodland');
const names=['RB20-chase','sunlit','bark','moss','bank','rise','armco','W11-driver',
             'RB20-detail','RB20-wheel','RB20-rear','W11-tread','W11-wheel','F97-detail','Box-stand','Box-axle'];
async function main(){
 if(process.argv.length!==4)throw Error('Provide the original and the new frame directories.');
 fs.mkdirSync(dir,{recursive:true});
 for(const name of names){
   let previous;
   for(const [n,label] of ['before','after'].entries()){
     const src=path.join(process.argv[n+2],name+'.jpg');
     const img=sharp(src);
     const meta=await img.metadata();
     assert.equal(meta.width,1920);assert.equal(meta.height,1080);
     const bytes=fs.readFileSync(src);
     if(previous)assert(!bytes.equals(previous),'Identical pair '+name);
     fs.writeFileSync(path.join(dir,label+'-'+name+'.jpg'),bytes);
     previous=bytes;
     if(n)await img.resize(288,162).jpeg({quality:89,mozjpeg:true}).toFile(path.join(dir,'thumb-'+name+'.jpg'));
   }
   console.log(name)
 }
}
main().catch(e=>{console.error(e);process.exitCode=1})
