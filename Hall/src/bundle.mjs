import fs from 'node:fs'
import esbuild from 'esbuild'
import {fileURLToPath} from 'node:url'
import cars from './collection.json' with {type:'json'}
const h=fileURLToPath(new URL('../',import.meta.url))
let shadows={}
for(const car of cars)shadows[car.key]=fs.readFileSync(h+'assets/'+car.key+'-shadow.png').toString('base64')
for(const plate of JSON.parse(fs.readFileSync(h+'src/panels.json')))shadows[plate.name]=fs.readFileSync(h+'assets/'+plate.name+'.webp').toString('base64')
fs.writeFileSync(h+'src/shadows.json',JSON.stringify(shadows))
await esbuild.build({entryPoints:[h+'src/app.mjs'],outfile:h+'gallery.js',minify:true,format:'iife',bundle:true,platform:'browser',target:'es2021',legalComments:'inline'})
