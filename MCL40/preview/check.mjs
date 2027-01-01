/* 2026-12-26 · Codex。在本机比对离线后备模型、母版、取景数据及运动函数。 */
import assert from 'node:assert/strict'
import path from 'node:path'
import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
import {gunzipSync} from 'node:zlib'
import {createHash} from 'node:crypto'
import {execFileSync} from 'node:child_process'
import {Group,Mesh,Matrix4,Vector3,Quaternion,Raycaster} from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {cutaway,optimise} from './studio.js'
import {mechanism,printBoundary,cameras as cameraControls} from './engine.js'
import validator from 'gltf-validator'
import {gearAt,revs,neutral,example,motionAt,pull,wrap,ease,litCount,wingMS,slowWingMS} from './motion.js'

const project=path.dirname(path.dirname(fileURLToPath(import.meta.url)))
const draft=process.argv.includes('--draft')
const root=draft?path.join(project,'work/web-draft'):project
const read=name=>fs.readFileSync(path.join(root,name.split('?')[0]))
const json=name=>JSON.parse(read(name).toString('utf8').replace(/^\uFEFF/,''))
const hash=bytes=>createHash('sha256').update(bytes).digest('hex')
const build=json('preview/build.json')
const axes=json('checks/axes.json')
const cameras=json('checks/cameras.json')
const out=path.join(root,'checks/web')
fs.mkdirSync(out,{recursive:true})
const report={date:new Date().toISOString(),author:'Codex',draft,source_sha256:build.source_sha256}
const near=(a,b,e=1e-5)=>assert.ok(Math.abs(a-b)<e,[a,b,e].join(' / '))

function motion() {
  assert.equal(gearAt(0),0)
  assert.equal(revs(0,0),neutral().rpm)
  assert.equal(gearAt(209),5)
  assert.equal(revs(209,5),example().rpm)
  assert.equal(litCount(example().rpm),10)
  assert.equal(litCount(neutral().rpm),0)
  assert.equal(litCount(15000),15)
  for(let i=0;i<15;i++){
    assert.equal(litCount(9300+i*200-1),i)
    assert.equal(litCount(9300+i*200),i+1)
  }
  assert.equal(gearAt(350),8)
  assert.equal(wrap(36000),0)
  assert.equal(wrap(-181),179)
  assert.equal(wrap(181),-179)
  assert.equal(pull(-.01),0)
  assert.equal(pull(0),0)
  assert.equal(pull(.075),1)
  assert.equal(pull(.23),0)
  assert.equal(ease(-1),0)
  assert.equal(ease(.5),.5)
  assert.equal(ease(1.3),1)
  const gears=new Set()
  let last=motionAt(0)
  const samples=1601
  for(let i=0;i<samples;i++){
    const p=motionAt(i/100)
    assert.ok(p.gear>=1 && p.gear<=8 && p.speed>=0 && p.speed<=350)
    assert.ok(p.energy>=0 && p.energy<=100 && p.aero>=0 && p.aero<=1)
    assert.ok(p.rpm>=0 && p.rpm<=15000 && Math.abs(p.power)<=350)
    assert.ok(p.steer>=axes.controls.Steer[0] && p.steer<=axes.controls.Steer[1])
    assert.ok(Math.abs(p.speed-last.speed)<3 && Math.abs(p.steer-last.steer)<.5)
    assert.equal(p.throttle*p.brake,0)
    gears.add(p.gear)
    last=p
  }
  assert.equal(gears.size,8)
  assert.deepEqual(motionAt(16),motionAt(0))
  assert.equal(wingMS,190)
  assert.equal(slowWingMS,1900)
  let wingSamples=0
  for(const [start,from,to] of [[2.4,0,1],[8,1,0]]){
    for(let ms=0;ms<=wingMS;ms++){
      near(motionAt(start+ms/1000).aero,from+(to-from)*ease(ms/wingMS))
      wingSamples++
    }
    near(motionAt(start-.001).aero,from)
    near(motionAt(start+.191).aero,to)
    near(motionAt(start,true).aero,to)
  }
  report.motion={samples,gears:[...gears],ledThresholds:15,wingMS,slowWingMS,wingSamples}
}

function testCutaway() {
  // 三维层级单元测试，覆盖加载器清理空格前后的节点名和两个冷却器分支。
  const root=new Group()
  function add(parent,name,Constructor=Group){
    const obj=new Constructor()
    obj.name=name
    parent.add(obj)
    return obj
  }
  const chassis=add(root,'Chassis'), power=add(chassis,'Powertrain')
  const cell=add(chassis,'Cell_•_monocoque_and_roll_structure',Mesh)
  const stay=add(chassis,'Cell • lower airbox stay',Mesh)
  const exhaust=add(add(power,'Exhaust'),'Exhaust pipes',Mesh)
  const coolerL=add(add(power,'CoolerL'),'Cooler core 1',Mesh)
  const coolerR=add(add(power,'CoolerR'),'Cooler core 2',Mesh)
  const camber=add(root,'CamberFL'),spin=add(camber,'SpinFL')
  const tire=add(add(spin,'CarrierFL'),'Tyre',Mesh)
  const rotor=add(spin,'Rotor • open galleries FL',Mesh)
  const caliper=add(camber,'Caliper • bridge FL',Mesh)
  const outer=add(camber,'Shroud • edge roll FL',Mesh)
  const foil=add(camber,'Shroud • disc jacket FL',Mesh)
  const socket=add(add(camber,'Shroud_•_disc_socket_FL'),'Primitive_0',Mesh)
  const wheel=add(add(chassis,'Rack'),'PaddleR',Mesh)
  const body=add(chassis,'Cell • bonded return',Mesh)
  const cover=add(chassis,'Brake shield',Mesh)
  const rear=add(root,'CamberRL'),rearSpin=add(rear,'SpinRL')
  const rearTire=add(add(rearSpin,'CarrierRL'),'Tyre RL',Mesh)
  const backDisc=add(rearSpin,'Rotor • open galleries RL',Mesh)
  const backCaliper=add(rear,'Caliper • bridge RL',Mesh)
  const pins=add(rear,'Caliper_•_pin_bank_RL',Mesh)
  const skirt=add(rear,'Shroud • edge roll RL',Mesh)
  const frame=add(add(rear,'Shroud_•_rear_window_frame_RL'),'Primitive_0',Mesh)
  const screen=add(rear,'Shroud • rear vent RL',Mesh)
  const pieces=[cell,stay,exhaust,coolerL,coolerR,tire,wheel,body,cover,rotor,caliper,outer,foil,socket,
    rearTire,backDisc,backCaliper,pins,skirt,frame,screen]
  const trim=cutaway(root)
  function check(item,expected,shroud=false){
    trim.set(item,shroud)
    assert.deepEqual(pieces.filter(o=>o.visible).map(o=>o.name),expected.map(o=>o.name),item.id)
  }
  for(const id of ['PowerUnit','Cooling','UpperCooler'])check({id,power:true},[cell,exhaust,coolerL,coolerR])
  check({id:'Headers',power:true},[cell,exhaust])
  check({id:'WheelBack',isolate:true},[wheel])
  check({id:'Brake'},pieces.filter(o=>![tire,foil,socket].includes(o)))
  check({id:'Brake'},pieces.filter(o=>![tire,foil,socket,cover,outer,skirt,frame,screen].includes(o)),true)
  check({id:'Shield'},[rotor,caliper,foil,socket])
  check({id:'Shield'},[rotor,caliper],true)
  check({id:'Rotor'},[rotor])
  check({id:'RearBrake'},[backDisc,backCaliper,pins,frame,screen])
  check({id:'RearBrake'},[backDisc,backCaliper,pins],true)
  check({id:'Hero'},pieces)
  report.visibilityCases=13
}

function resources() {
  assert.equal(hash(fs.readFileSync(path.join(project,'preview/softboxes.json'))),build.lights_sha256)
  for(const [name,want] of [['checks/cameras.json',build.cameras_sha256],['checks/axes.json',build.axes_sha256],
    ['index.html',build.index_sha256],['preview/live.min.js',build.engine_sha256]]){
    assert.equal(hash(read(name)),want,name)
  }
  const page=read('index.html').toString('utf8')
  const photos=['Side','Front','Rear','Top','Driver','WheelFront','WheelBack']
  assert.deepEqual(build.photos.map(shot=>shot.id),photos)
  for(const shot of build.photos){
    assert.ok(cameras[shot.id] && shot.section,shot.id)
    assert.equal(hash(read(shot.img)),shot.photo_sha256,shot.img)
    assert.ok(page.includes(shot.img))
    assert.equal(shot.img,'renders/'+shot.id+'.png?v='+shot.photo_sha256.slice(0,12))
  }
  const power=['PowerUnit','Headers','Cooling','UpperCooler']
  const views=build.views.map(item=>item.id)
  assert.equal(views[0],'Hero')
  assert.ok(page.includes('主片、赛道、仪表、技术短片与 30 张摄影'))
  assert.deepEqual(build.views.filter(v=>v.disc).map(v=>v.id),['Shield','Rotor','RearBrake'])
  assert.equal(views.length,55)
  for(const id of ['ClubProof','HaloProof','Shield','Rotor','RearBrake']){
    assert.ok(views.includes(id) && !page.includes('renders/'+id+'.png'),id)
  }
  assert.deepEqual(views.filter(id=>!power.includes(id)).sort(),
    Object.keys(cameras).filter(id=>!id.startsWith('Photo') && !power.includes(id)).sort())
  const exposed=build.views.filter(v=>v.power)
  if(exposed.length){
    assert.deepEqual(exposed.map(v=>v.id).sort(),power.sort())
    assert.ok(exposed.every(v=>v.section==='机械'))
  }
  report.interactiveViews=views.length
  report.dismantledViews=exposed.length
  assert.ok(page.includes('preview/live.min.js?v='+build.engine_sha256.slice(0,12)))
  assert.ok(page.includes('preview/model.js?v='+build.script_sha256.slice(0,12)))
  report.photosVerified=build.photos.length
  const script=read('preview/model.js')
  assert.equal(hash(script),build.script_sha256)
  const chunks=script.toString('utf8').split('\n').filter(s=>s.startsWith('"'))
  const compressed=Buffer.concat(chunks.map(line=>Buffer.from(line.slice(1,-2),'base64')))
  const binary=gunzipSync(compressed)
  assert.equal(binary.length,build.shaded_bytes)
  assert.equal(hash(binary),build.shaded_sha256)
  return binary
}

function parse(data) {
  assert.equal(data.toString('ascii',0,4),'glTF')
  assert.equal(data.readUInt32LE(4),2)
  assert.equal(data.readUInt32LE(8),data.length)
  const end=20+data.readUInt32LE(12)
  return {doc:JSON.parse(data.toString('utf8',20,end)),bin:data.subarray(end+8)}
}

function verifyModel(source,preview) {
  const original=parse(source),{doc,bin}=parse(preview)
  assert.ok(bin.subarray(0,original.bin.length).equals(original.bin))
  for(const key of ['images','materials','textures','samplers','scenes']){
    assert.deepEqual(doc[key],original.doc[key],key)
  }
  assert.equal(doc.nodes.length,original.doc.nodes.length)
  const nodes=new Map()
  let triangles=0,meshes=0,hullFaces=0
  const service={},profiles={normal:0,bench:0,headers:0}
  const counts={carrier:0,rotating:0,stationary:0,jacket:0,outer:0,other:0}
  const backCounts={...counts}
  const covers={FL:{pieces:0,triangles:0},FR:{pieces:0,triangles:0}}
  const duct={},coatings={}
  let galleries=0,backGalleries=0,pinBank=0,vents=0,pins=0,windows=0
  function walk(index,parent,power=false,cooler=false,role='other',rearRole='other',isPins=false) {
    const node=doc.nodes[index],sourceNode=original.doc.nodes[index]
    assert.equal(sourceNode.name,node.name)
    if(node.name==='CamberFL')role='stationary'
    if(node.name==='SpinFL')role='rotating'
    if(node.name==='CarrierFL')role='carrier'
    if(role==='stationary' && node.name?.startsWith('Shroud • ')){
      role=node.name.startsWith('Shroud • disc ')?'jacket':'outer'
    }
    if(node.name==='CamberRL')rearRole='stationary'
    if(node.name==='SpinRL')rearRole='rotating'
    if(node.name==='CarrierRL')rearRole='carrier'
    if(rearRole==='stationary' && node.name?.startsWith('Shroud • ')){
      rearRole=node.name.startsWith('Shroud • rear ')?'jacket':'outer'
    }
    if(node.name==='Caliper • pin bank RL'){
      assert.equal(rearRole,'stationary')
      pins=node.extras?.pins
      isPins=true
    }
    if(node.name==='Shroud • rear window frame RL'){
      assert.equal(rearRole,'jacket')
      windows=node.extras?.windows
    }
    power=power || node.name==='Powertrain' || /^Cell • monocoque/.test(node.name)
    cooler=cooler || ['CoolerL','CoolerR'].includes(node.name)
    for(const key of ['matrix','translation','rotation','scale','children']){
      assert.deepEqual(node[key],sourceNode[key])
    }
    const local=node.matrix?new Matrix4().fromArray(node.matrix):new Matrix4().compose(
      new Vector3(...(node.translation||[0,0,0])),new Quaternion(...(node.rotation||[0,0,0,1])),
      new Vector3(...(node.scale||[1,1,1])))
    const matrix=parent.clone().multiply(local)
    if(node.name)nodes.set(node.name,{node,matrix,world:new Vector3().setFromMatrixPosition(matrix)})
    if(node.mesh!=null){
      const primitives=doc.meshes[node.mesh].primitives
      const src=original.doc.meshes[sourceNode.mesh].primitives
      const side=/^Shroud • disc .+ (F[LR])(?:\.\d+)?$/.exec(node.name)?.[1]
      if(side)covers[side].pieces++
      assert.equal(primitives.length,src.length)
      for(const [i,prim] of primitives.entries()){
        const {attributes,...p}=prim
        const {_MCLAO,_MCLBENCH,_MCLHEADERS,...base}=attributes
        assert.deepEqual({...p,attributes:base},src[i])
        assert.equal(_MCLBENCH!=null,power,node.name)
        assert.equal(_MCLHEADERS!=null,power&&!cooler,node.name)
        for(const [name,id] of Object.entries({_MCLAO,_MCLBENCH,_MCLHEADERS})){
          if(id==null && name!=='_MCLAO')continue
          const attr=doc.accessors[id]
          assert.equal(attr.type,'VEC4')
          assert.equal(attr.componentType,5121)
          assert.equal(attr.normalized,true)
          assert.equal(attr.count,doc.accessors[base.POSITION].count)
          if(power){
            if(name!=='_MCLAO')service[name]=(service[name]||0)+attr.count
            const block=doc.bufferViews[attr.bufferView]
            const key=name==='_MCLAO'?'normal':name==='_MCLBENCH'?'bench':'headers'
            for(const value of bin.subarray(block.byteOffset,block.byteOffset+block.byteLength))profiles[key]+=value
          }
        }
        assert.equal(prim.mode??4,4)
        const faces=doc.accessors[prim.indices??base.POSITION].count/3
        counts[role]+=faces
        backCounts[rearRole]+=faces
        const material=doc.materials[prim.material]?.name
        if(side)covers[side].triangles+=faces
        if(node.name==='Shroud • disc caliper duct FL'){
          assert.equal(role,'jacket')
          const {vent_mouths:mouths,mouth_centres_mm:centresMM}=node.extras
          assert.equal(mouths,2)
          assert.equal(centresMM.length,2*mouths)
          assert.ok(centresMM.every(Number.isFinite))
          Object.assign(duct,{triangles:faces,material,mouths,centresMM})
        }
        if(side==='FL' && ['Resin','Woven','Shield • spun foil'].includes(material) && !coatings[material]){
          const mat=doc.materials[prim.material],paint=mat.pbrMetallicRoughness
          const image=t=>t?doc.images[doc.textures[t.index].source].name:null
          const maps={base:image(paint.baseColorTexture),normal:image(mat.normalTexture),roughness:image(paint.metallicRoughnessTexture)}
          assert.equal(maps.normal,'Carbon_N')
          assert.equal(maps.roughness,'Carbon_R')
          if(material!=='Shield • spun foil')assert.equal(maps.base,'Carbon')
          coatings[material]={...maps,metallic:paint.metallicFactor,coat:mat.extensions.KHR_materials_clearcoat.clearcoatFactor}
        }
        if(isPins){
          assert.equal(material,'Caliper • pin finish')
          pinBank+=faces
        }
        if(rearRole==='jacket' && material==='Brake • vent cloth')vents+=faces
        if(node.name==='Rotor • open galleries RL'){
          assert.equal(rearRole,'rotating')
          backGalleries+=faces
        }
        triangles+=faces
        if(node.name==='Rotor • open galleries FL'){
          assert.equal(role,'rotating')
          galleries+=faces
        }
        meshes++
      }
    }
    for(const child of node.children||[])walk(child,matrix,power,cooler,role,rearRole,isPins)
  }
  for(const index of doc.scenes[doc.scene??0].nodes)walk(index,new Matrix4())
  const at=(name,xyz)=>{
    const scene=nodes.get(name)
    assert.ok(scene,name)
    near(scene.world.distanceTo(new Vector3(...xyz)),0)
  }
  at('Rack',axes.rack)
  for(const side of ['L','R']){
    at('Mirror'+side,axes.mirrors[side].center)
    for(const [axle,set] of [['F',axes.front],['R',axes.rear]]){
      at('King'+axle+side,[side==='L'?-set.x:set.x,set.y,set.z])
    }
  }
  for(const name of ['Rack','CarrierFL','CarrierFR','CarrierRL','CarrierRR','PedalL','PedalR']){
    const hull=nodes.get(name).node.extras.framing_hull
    assert.ok(hull.length%3===0 && hull.length>12)
    hullFaces+=hull.length/3
  }
  for(const [name,h] of Object.entries(axes.hinges)){
    at(name,h.center)
    const extras=nodes.get(name).node.extras
    h.axis.forEach((v,i)=>near(v,extras.axis_GLTF[i]))
    near(h.degrees,extras.travel_deg)
  }
  const links=[],rods=[]
  for(const [name,{node,world,matrix}] of nodes){
    const data=node.extras||{}
    if(data.track_target || data.suspension_target){
      const goal=nodes.get(data.track_target||data.suspension_target)
      const forward=new Vector3(0,0,data.track_target?1:-1).transformDirection(matrix)
      const ray=goal.world.clone().sub(world)
      near(ray.clone().normalize().dot(forward),1,.00005)
      if(data.suspension_target){
        near(ray.length(),data.suspension_length,.0001)
        rods.push(name)
      }else links.push(name)
    }
  }
  if(!draft){
    assert.equal(links.length,6)
    assert.equal(rods.length,4)
  }
  assert.equal(meshes,build.triangulated_primitives)
  assert.deepEqual(service,build.service_vertices)
  if(nodes.has('Powertrain')){
    assert.ok(service._MCLBENCH>service._MCLHEADERS && service._MCLHEADERS>0)
    assert.ok(profiles.bench!==profiles.normal && profiles.headers!==profiles.bench)
    if(!draft)assert.ok(nodes.has('CoolerCentre'))
    assert.equal(report.dismantledViews,nodes.has('CoolerCentre')?4:3)
  }
  report.powertrain={service,profiles}
  assert.ok(Object.values(counts).every(n=>n>0))
  assert.ok(galleries>0 && galleries<counts.rotating)
  assert.equal(duct.material,'Resin')
  assert.equal(Object.keys(coatings).length,3)
  assert.deepEqual(covers.FL,covers.FR)
  assert.equal(covers.FL.triangles,counts.jacket)
  report.brake={counts,galleries,covers,duct,coatings,visible:{
    Brake:{...counts,carrier:0,jacket:0},
    Shield:{...counts,carrier:0,outer:0,other:0},
    uncovered:{...counts,carrier:0,outer:0,other:0,jacket:0},
    Rotor:{...counts,carrier:0,stationary:0,outer:0,other:0,jacket:0}
  }}
  assert.ok(Object.values(backCounts).every(n=>n>0))
  assert.ok(backGalleries>0 && backGalleries<backCounts.rotating)
  assert.equal(windows,8)
  assert.equal(pins,97)
  assert.ok(pinBank>0 && vents>0)
  report.rearBrake={counts:backCounts,galleries:backGalleries,pinBank,ventCloth:vents,windows,pins,visible:{
    RearBrake:{...backCounts,carrier:0,outer:0,other:0},
    uncovered:{...backCounts,carrier:0,outer:0,other:0,jacket:0}
  }}
  report.model={sourceBytes:source.length,shadedBytes:preview.length,
    shaded_sha256:hash(preview),unchangedOriginalBytes:original.bin.length,
    nodes:doc.nodes.length,primitives:meshes,triangles,images:doc.images.length,
    materials:doc.materials.length,framingVertices:hullFaces,links,rods}
}

function alphaBounds(doc,bin,mesh){
  const node=doc.nodes.find(n=>n.name===mesh)
  const primitive=doc.meshes[node.mesh].primitives[0]
  const material=doc.materials[primitive.material]
  assert.equal(material.alphaMode,'BLEND')
  const base=material.pbrMetallicRoughness.baseColorTexture
  assert.equal(base.texCoord??0,0)
  assert.equal(base.extensions?.KHR_texture_transform,undefined)
  const image=doc.images[doc.textures[base.index].source]
  const view=doc.bufferViews[image.bufferView]
  const input=bin.subarray(view.byteOffset,view.byteOffset+view.byteLength)
  const python=process.env.PYTHON||path.join(project,'../.venv',process.platform==='win32'?'Scripts/python.exe':'bin/python')
  const code="import io,json,sys;from PIL import Image;img=Image.open(io.BytesIO(sys.stdin.buffer.read()));print(json.dumps([img.size,img.getchannel('A').getbbox()]))"
  const [size,box]=JSON.parse(execFileSync(python,['-B','-c',code],{input,encoding:'utf8'}))
  assert.ok(box && box[2]>box[0] && box[3]>box[1])
  return {mesh,material:material.name,size,box,uv:box.map((x,i)=>x/size[i%2])}
}

function visibilityRays(root,eye,material){
  // 不能只计入看不见的网格。向代表三角形的中心发射射线，核对第一层命中的材质。
  const objects=[]
  root.traverseVisible(o=>{if(o.isMesh)objects.push(o)})
  const patch=objects.find(o=>o.material.name===material)
  assert.ok(patch,material)
  const {index,attributes:{position}}=patch.geometry
  const triangles=(index?.count??position.count)/3
  const ray=new Raycaster(),point=new Vector3(),target=new Vector3()
  let samples=0,hits=0
  for(let i=0;i<triangles;i+=Math.ceil(triangles/48)){
    target.set(0,0,0)
    for(let j=i*3;j<i*3+3;j++)target.add(point.fromBufferAttribute(position,index?index.getX(j):j))
    target.multiplyScalar(1/3).applyMatrix4(patch.matrixWorld)
    ray.set(eye,target.sub(eye).normalize())
    if(ray.intersectObjects(objects,false)[0]?.object.material.name===material)hits++
    samples++
  }
  assert.ok(hits>0,material)
  return {material,samples,hits}
}

function checkDuct(axle,camera,centres){
  // 与 source/wheel_assembly.py 的 front_mounts 一致。将 Blender 轮轴坐标旋到 glTF 的 Y 向上。
  const objects=[]
  axle.traverseVisible(o=>{if(o.isMesh)objects.push(o)})
  const duct=objects.find(o=>o.userData.vent_mouths===2)
  assert.ok(duct?.visible)
  const ray=new Raycaster(),test=[]
  for(let k=0;k<centres.length;k+=2){
    const x=centres[k],y=centres[k+1]
    let through=0,rim=0
    const position=(r,dx=0,dy=0)=>{
      const a=-2.53+(y+dy)/190
      return new Vector3(-(x+dx)*.001,r*Math.cos(a),r*Math.sin(a)).applyMatrix4(axle.matrixWorld)
    }
    // 孔心与 6 毫米内圈必须贯通，16 毫米外圈必须命中实体边缘。
    for(const radius of [0,6,16]){
      for(let i=0;i<(radius?16:1);i++){
        const phi=2*Math.PI*i/16,dx=radius*Math.cos(phi),dy=radius*Math.sin(phi)
        const origin=position(.202,dx,dy)
        ray.set(origin,position(0,dx,dy).sub(origin).normalize())
        ray.far=.021
        const hit=ray.intersectObjects(objects,false)[0]
        if(radius===16){
          assert.ok(hit?.object===duct,'前罩边缘出现缺面')
          rim++
        }else{
          assert.ok(!hit,'前罩风口被堵塞')
          through++
        }
      }
    }
    const centre=position(.191)
    const screen=centre.clone().project(camera)
    assert.ok(Math.max(Math.abs(screen.x),Math.abs(screen.y))<.9)
    ray.set(camera.position,centre.clone().sub(camera.position).normalize())
    ray.far=Infinity
    const hit=ray.intersectObjects(objects,false)[0]
    assert.ok(hit && hit.object!==duct,'左前盘罩机位无法透过风口')
    const depthMM=(hit.distance-centre.distanceTo(camera.position))*1000
    assert.ok(depthMM>10)
    test.push({x,y,through,rim,screen:screen.toArray(),material:hit.object.material.name,depthMM})
  }
  return test
}

async function checkViews(preview){
  const {doc,bin}=parse(preview)
  const marks={ClubProof:'Club Avolta • Shanghai R',HaloProof:'Halo • Shanghai Cat'}
  report.prints=Object.fromEntries(Object.entries(marks).map(([id,mesh])=>[id,alphaBounds(doc,bin,mesh)]))
  // Node 只验证网格和材质分组。保留真实属性与层级，省去依赖浏览器的图片解码。
  for(const material of doc.materials){
    for(const key of ['extensions','normalTexture','occlusionTexture','emissiveTexture'])delete material[key]
    const surface=material.pbrMetallicRoughness
    if(surface){
      delete surface.baseColorTexture
      delete surface.metallicRoughnessTexture
    }
  }
  for(const key of ['images','textures','extensionsUsed','extensionsRequired'])delete doc[key]
  const json=Buffer.from(JSON.stringify(doc)),size=(json.length+3)&~3
  const data=Buffer.alloc(28+size+bin.length,32)
  preview.copy(data,0,0,20)
  json.copy(data,20)
  data.writeUInt32LE(data.length,8)
  data.writeUInt32LE(size,12)
  preview.copy(data,20+size,20+preview.readUInt32LE(12))
  const {scene}=await new GLTFLoader().parseAsync(data.buffer,'')
  const batches=optimise(scene,{capabilities:{getMaxAnisotropy:()=>8}},{value:0})
  assert.equal(batches.triangles,report.model.triangles)
  const rig=mechanism(scene,axes),trim=cutaway(scene)
  const pose=roll=>{
    rig.apply({...example(),roll})
    scene.updateMatrixWorld(true)
    return trim.brakeSample()
  }
  // 复用网页真实的轨道控制及取景流程。以标准事件对象提供画布输入，整个检查不需要 WebGL。
  const viewport={},body=new EventTarget()
  const canvas=Object.assign(new EventTarget(),{parentElement:viewport,style:{},getRootNode:()=>body})
  const focus=cameraControls(canvas,{setDrawingBufferSize(){}},axes,rig,()=>{})
  function frame(id,w,h){
    const shot=cameras[id]
    Object.assign(viewport,{clientWidth:w,clientHeight:h})
    focus.frame({id,...shot})
    const camera=focus.camera
    camera.updateMatrixWorld(true)
    focus.fit(false)
    const aim=new Vector3(...shot.aim).sub(camera.position).normalize()
    near(camera.position.distanceTo(new Vector3(...shot.eye)),0)
    near(aim.angleTo(camera.getWorldDirection(new Vector3())),0)
    return camera
  }
  pose(0)
  for(const [id,ink] of Object.entries(report.prints)){
    const mesh=scene.getObjectByName(ink.mesh.replaceAll(' ','_'))
    ink.projection={}
    for(const [key,w,h] of [['desktop',1440,712],['portrait',393,652]]){
      const camera=frame(id,w,h)
      const result=printBoundary(mesh,ink.uv,camera)
      assert.equal(result.material,ink.material)
      assert.ok(result.count>0 && result.clipped===0,id)
      assert.ok(result.max[0]-result.min[0]>.25 && result.max[1]-result.min[1]>.05,id)
      ink.projection[key]=result
    }
  }
  for(const [id,ref] of [['Shield',report.brake],['RearBrake',report.rearBrake]]){
    const rear=id==='RearBrake'
    for(const [key,expected] of Object.entries(ref.visible)){
      const open=key==='uncovered'
      trim.set({id:open?id:key},open)
      const state=pose(0)
      assert.equal(state.station,rear?'RL':'FL')
      assert.deepEqual(state.counts,expected,key)
      assert.equal(state.galleries,ref.galleries)
      if(rear){
        assert.equal(state.pinBank,ref.pinBank)
        assert.equal(state.pins,ref.pins)
        assert.equal(state.windows,open?0:ref.windows)
        assert.equal(state.ventCloth,open?0:ref.ventCloth)
      }else if(key==='Shield'){
        for(const field of Object.keys(ref.duct))assert.deepEqual(state.duct[field],ref.duct[field])
      }else assert.equal(state.duct,null)
    }
    trim.set({id},false)
    const a=pose(0).anchors,b=pose(73).anchors
    const distance=key=>new Vector3(...a[key]).distanceTo(new Vector3(...b[key]))
    const movement={rotor:distance('rotor'),caliper:distance('caliper'),shield:distance('shield')}
    assert.ok(movement.rotor>.1)
    near(movement.caliper,0)
    near(movement.shield,0)
    const fixed=rear?'pins':'duct'
    movement[fixed]=distance(fixed)
    near(movement[fixed],0)
    ref.travel73deg=movement

    ref.projection={}
    for(const [key,w,h] of [['desktop',1440,712],['portrait',393,652],['landscape',920,330],['narrow',320,570]]){
      pose(0)
      const camera=frame(id,w,h)
      if(rear && key==='desktop'){
        ref.sight={
          pins:visibilityRays(scene,camera.position,'Caliper • pin finish'),
          vents:visibilityRays(scene,camera.position,'Brake • vent cloth')
        }
      }
      if(!rear && key==='desktop')ref.sight=checkDuct(rig.nodes.CamberFL,camera,ref.duct.centresMM)
      const max=[0,0]
      for(let angle=0;angle<360;angle+=30){
        pose(angle)
        const bounds=focus.limits()
        bounds.forEach((v,i)=>max[i]=Math.max(max[i],v))
      }
      assert.ok(max.every(v=>v>0 && v<.98) && Math.max(...max)>.55,id+' '+key+' '+max.join(' / '))
      ref.projection[key]={max,zoom:camera.zoom}
    }
  }
}

async function lint(source,preview) {
  const run=async binary=>{
    const analysis=await validator.validateBytes(new Uint8Array(binary.buffer,binary.byteOffset,binary.byteLength),
      {maxIssues:50000,writeTimestamp:false})
    const {numErrors,numWarnings,numInfos,numHints,messages}=analysis.issues
    const issues={}
    for(const entry of messages)issues[entry.code]=(issues[entry.code]||0)+1
    assert.equal(numErrors,0,JSON.stringify(messages.filter(m=>m.severity===0).slice(0,5)))
    return {validator:analysis.validatorVersion,numErrors,numWarnings,numInfos,numHints,issues}
  }
  report.original=await run(source)
  report.preview=await run(preview)
  assert.ok(report.preview.numWarnings<=report.original.numWarnings)
}

try{
  motion()
  testCutaway()
  const preview=resources(),source=read('MCL40.glb')
  assert.equal(hash(source),build.source_sha256)
  verifyModel(source,preview)
  await checkViews(preview)
  await lint(source,preview)
  report.pass=true
  console.log(JSON.stringify(report,null,2))
}catch(error){
  report.pass=false
  report.failure=String(error.stack||error)
  console.error(report.failure)
  process.exitCode=1
}finally{
  fs.writeFileSync(path.join(out,'integrity.json'),JSON.stringify(report,null,2)+'\n')
}
