// Codex · 2026-12-26。按展厅原有导入器单独读取 W14，不重写全馆资产和其他车辆的报告。
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {list,read} from '../../Hall/src/geo.mjs'
const object=list.find(a=>a.key==='w14')
assert(object&&list.filter(a=>a.key==='w14').length===1)
const previous={...object,file:'Garage/models/mercedes_w14.glb',scale:.785}
const car=process.argv.includes('--preview')?{...object,file:'W14/W14.glb',scale:1}:object
assert(car.file==='W14/W14.glb'&&(car.scale??1)===1)
async function measure(item){
 const {parts,shift,span}=await read(item)
 const materials=[...new Set(parts.map(o=>o.name))]
 const triangles=parts.reduce((n,p)=>n+(p.geom.index?.count||p.geom.attributes.position.count)/3,0)
 return {file:item.file,scale:item.scale??1,span:span.toArray(),shift:shift.toArray(),triangles,materials}
}
const stock=await measure(previous),detail=await measure(car)
assert.equal(stock.triangles,350614)
assert(detail.triangles>930000&&detail.triangles<1167312)
assert(detail.span.every((x,i)=>Math.abs(stock.span[i]-x)<.02))
assert(!detail.materials.includes('Glove1')&&!detail.materials.includes('Nomex1'))
assert(detail.materials.includes('NUMBERS_24')&&detail.materials.includes('STICKERS_02'))
const result={reader:'Hall/src/geo.mjs',slot:car.key,preview:process.argv.includes('--preview'),stock,detail}
fs.writeFileSync(new URL('../checks/hall.json',import.meta.url),JSON.stringify(result,null,2))
console.log(stock.span,detail.span,detail.triangles,'HALL OK')
