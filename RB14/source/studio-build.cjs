const path=require('node:path'),fs=require('node:fs')
const root=path.resolve(__dirname,'..'),deps=path.resolve(root,'../Hall/src/node_modules')
const esbuild=require(path.join(deps,'esbuild'))
const decoder=fs.readFileSync(root+'/game/decoder.js','utf8').split('function rb14Views()')[0]
const src=fs.readFileSync(__dirname+'/studio.mjs','utf8').replace('/*DECODER*/',()=>decoder)
esbuild.buildSync({stdin:{contents:src,resolveDir:root,loader:'js'},bundle:true,format:'iife',nodePaths:[deps],outfile:root+'/studio.js',minify:true,legalComments:'inline',target:'es2021'})
