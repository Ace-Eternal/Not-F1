/* 2026-12-26 · Codex。复用 R26/source/bundle.cjs，拆分图集与按需载入的三维脚本。 */
const fs=require('node:fs')
const path=require('node:path')
const zlib=require('node:zlib')
const {createHash}=require('node:crypto')
const {execFileSync}=require('node:child_process')
const esbuild=require('esbuild')
const project=path.resolve(__dirname,'..')
const test=process.argv.includes('--draft')
const root=test?path.join(project,'work/web-draft'):project
const cache=path.join(root,'work/web')
const out=path.join(root,'preview')
const source=path.join(root,'MCL40.glb')
const relative=file=>path.relative(root,file).replaceAll('\\','/')
const read=name=>fs.readFileSync(path.join(__dirname,name),'utf8')
const json=name=>JSON.parse(fs.readFileSync(path.join(root,name),'utf8').replace(/^\uFEFF/,''))
const digest=bytes=>createHash('sha256').update(bytes).digest('hex')
const write=(file,bytes)=>{
  const temp=file+'.tmp'
  fs.writeFileSync(temp,bytes)
  fs.renameSync(temp,file)
}
const tmp=path.join(root,'work/web-temp')
fs.mkdirSync(tmp,{recursive:true})
fs.mkdirSync(out,{recursive:true})
const python=process.env.PYTHON||path.join(project,'../.venv',process.platform==='win32'?'Scripts/python.exe':'bin/python')
const env={...process.env,TEMP:tmp,TMP:tmp,TMPDIR:tmp,PYTHONDONTWRITEBYTECODE:'1',PYTHONIOENCODING:'utf-8'}
const cameraList={
  Hero:'左前全景',Low:'低机位',Front:'正前方',Side:'左侧面',Right:'右侧面',
  Tail:'右后全景',Rear:'正后方',Top:'俯视图',Underfloor:'底板仰视',Spine:'车身脊线',RearQuarter:'后侧低机位',
  Cockpit:'驾驶舱',Driver:'车手眼位',Onboard:'车载视角',
  WheelFront:'方向盘正面',WheelBack:'方向盘背面',WheelFace:'方向盘特写',
  ColumnDetail:'转向柱',Pedals:'踏板',CockpitTop:'座舱俯视',CockpitRear:'座舱后部',
  Backrest:'座椅靠背',Buckle:'安全带锁扣',Harness:'座椅与安全带',
  Halo:'Halo 保护架',HaloProof:'Halo 跃豹',Crown:'座舱上方',Mirror:'后视镜',Tcam:'车载摄像头',
  FrontWing:'前翼',FrontActuator:'前翼推杆',FrontDetail:'前翼细节',Nose:'鼻锥',Pitot:'测压管',
  Sidepod:'侧箱',ClubProof:'侧箱字标',Inlet:'侧箱入口',Airbox:'进气口',Rake:'引擎盖',RearWing:'后翼',RearActuator:'后翼推杆',
  Diffuser:'扩散器',Exhaust:'排气口',Suspension:'悬挂',Rim:'前轮',Lock:'中心锁',Brake:'制动器',Shield:'左前盘罩',Rotor:'制动盘贯孔',RearBrake:'左后制动器',Service:'拆轮检视',
  PowerUnit:'动力单元',Cooling:'侧箱散热器',UpperCooler:'中央冷却器',Headers:'排气歧管'
}
const sections={Hero:'整车',Cockpit:'驾驶舱',FrontWing:'车身与翼面',Suspension:'机械'}
// 图集严格使用七张成图。其余机位只有实时相机参数，无同名图像依赖。
const gallery=['Side','Front','Rear','Top','Driver','WheelFront','WheelBack']
const axes=json('checks/axes.json')
const cameras=json('checks/cameras.json')
let metadata
try{metadata=JSON.parse(fs.readFileSync(path.join(out,'build.json'),'utf8'))}catch{}
const names=(()=>{
  const data=fs.readFileSync(source)
  const {nodes}=JSON.parse(data.subarray(20,20+data.readUInt32LE(12)))
  return nodes.map(n=>n.name||'')
})()
const parts=['PowerUnit','Cooling','UpperCooler','Headers']
const powerReady=['Powertrain','CoolerL','CoolerR'].every(name=>names.includes(name)) &&
  ['Cell • monocoque','Cell • lower airbox'].every(prefix=>names.some(name=>name.startsWith(prefix)))
const shots=[]
let section=''
for(const [id,title] of Object.entries(cameraList)){
  if(sections[id])section=sections[id]
  const power=parts.includes(id)
  if(!cameras[id] || (power && !powerReady))continue
  const item={id,title,section,...cameras[id]}
  if(gallery.includes(id)){
    const file=path.join(root,'renders',id+'.png')
    const data=fs.readFileSync(file)
    item.size=[data.readUInt32BE(16),data.readUInt32BE(20)]
    item.photo_sha256=digest(data)
    item.img=relative(file)+'?v='+item.photo_sha256.slice(0,12)
  }
  if(power)item.power=true
  if(['Shield','Rotor','RearBrake'].includes(id))item.disc=true
  if(['WheelFront','WheelBack','WheelFace'].includes(id))item.isolate=true
  if(power || item.disc || ['Rim','Brake','FrontWing','FrontActuator','RearWing','RearActuator','Lock','Suspension','ColumnDetail','Pedals','Service','Underfloor'].includes(id))item.mechanical=true
  shots.push(item)
}
const photos=gallery.map(id=>shots.find(s=>s.id===id))
if(photos.some(s=>!s?.img) || shots[0]?.id!=='Hero')throw Error('缺少影棚图集或全景相机')
const rays=test && !process.argv.includes('--full-ao')?12:48
// 烘焙器以脚本位置确定工作区。草稿使用独立副本，避免污染交付缓存和临时目录。
if(test)for(const file of ['occlusion.py','softboxes.json'])fs.copyFileSync(path.join(__dirname,file),path.join(out,file))
execFileSync(python,['-B',path.join(out,'occlusion.py'),'--source',source,'--rays',String(rays)],{env,stdio:'inherit'})
const ambient=JSON.parse(fs.readFileSync(path.join(cache,'shaded.json'),'utf8'))
const original=fs.readFileSync(source)
if(ambient.source_sha256!==digest(original))throw Error('遮蔽与最新 GLB 不匹配')
const shaded=fs.readFileSync(path.join(cache,'shaded.glb'))
const originalStart=28+original.readUInt32LE(12),shadedStart=28+shaded.readUInt32LE(12)
if(!original.subarray(originalStart).equals(shaded.subarray(shadedStart,shadedStart+original.length-originalStart)))throw Error('预览的原始二进制属性发生变化')
const hash=digest(shaded)
const model=path.join(out,'model.js')
if(!fs.existsSync(model)||metadata?.shaded_sha256!==hash||metadata?.script_sha256!==digest(fs.readFileSync(model))){
  const compressed=zlib.gzipSync(shaded,{level:6})
  const step=768*1024
  const file=model+'.tmp'
  fs.writeFileSync(file,'/*! McLaren MCL40 • Dave Love SketchFab • CC BY 4.0 • adapted by Codex, see CREDITS.md */\nwindow.MCL40Data={hash:"'+hash+'",length:'+shaded.length+',blocks:[\n')
  for(let i=0;i<compressed.length;i+=step)fs.appendFileSync(file,'"'+compressed.subarray(i,i+step).toString('base64')+'",\n')
  fs.appendFileSync(file,']};\n')
  fs.renameSync(file,model)
}
function build(name,globalName) {
  return esbuild.buildSync({entryPoints:[path.join(__dirname,name)],bundle:true,
    format:'iife',globalName,minify:true,target:'es2022',legalComments:'inline',write:false,charset:'utf8'}).outputFiles[0].text
}
const engine=path.join(out,'live.min.js')
const license=fs.readFileSync(path.resolve(path.dirname(require.resolve('three')),'../LICENSE'),'utf8')
const engineBytes='/*!\n'+license+'\n*/\n'+build('engine.js','MCL40Live')
write(engine,engineBytes)
const scriptHash=digest(fs.readFileSync(model))
const config={axes,gallery,shots:shots.map(({photo_sha256,...shot})=>shot),
  engine:relative(engine)+'?v='+digest(engineBytes).slice(0,12),
  model:relative(model)+'?v='+scriptHash.slice(0,12),hash}
const style=esbuild.transformSync(read('surface.css'),{loader:'css',minify:true}).code
const main=read('page.html').replace('/*STYLE*/',()=>style)
  .replace('/*CATALOG*/',()=>('window.exhibit='+JSON.stringify(config)).replace(/<\/script/ig,'<\\/script'))
  .replace('/*GALLERY*/',()=>build('gallery.js').replace(/<\/script/ig,'<\\/script'))
write(path.join(root,'index.html'),main)
const record={date:'2026-12-27',author:'Codex',source_sha256:ambient.source_sha256,shaded_sha256:hash,
  script_sha256:scriptHash,engine_sha256:digest(engineBytes),index_sha256:digest(main),
  axes_sha256:digest(fs.readFileSync(path.join(root,'checks/axes.json'))),
  cameras_sha256:digest(fs.readFileSync(path.join(root,'checks/cameras.json'))),
  original_binary_prefix_identical:true,triangulated_primitives:ambient.primitives,occlusion_rays:ambient.rays,
  card_rays:ambient.card_rays,lights_sha256:ambient.lights_sha256,service_vertices:ambient.service_vertices,
  source_bytes:original.length,shaded_bytes:shaded.length,script_bytes:fs.statSync(model).size,
  photos:photos.map(({id,section,img,size,photo_sha256})=>({id,section,img,size,photo_sha256})),
  views:shots.map(({id,section,power,disc})=>({id,section,power,disc}))}
write(path.join(out,'build.json'),JSON.stringify(record,null,2)+'\n')
console.log('MCL40',test?'draft':'release',photos.length,'photos',shots.length,'interactive',hash.slice(0,12),record.script_bytes,'model.js bytes')

