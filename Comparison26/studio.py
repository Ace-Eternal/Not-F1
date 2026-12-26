import bpy as b,glob,os
from mathutils import Vector
for f in ['../RB20/RB20.glb']+glob.glob('*.glb'):
 b.ops.wm.read_factory_settings(use_empty=True)
 b.ops.import_scene.gltf(filepath=os.path.abspath(f))
 obs=[o for o in b.context.scene.objects if o.type=='MESH']
 def bounds(obs):
  return [(round(min(a),3),round(max(a),3)) for a in zip(*(o.matrix_world@Vector(v) for o in obs for v in o.bound_box))]
 print('CAR',f,len(obs),sum(len(o.data.loop_triangles) for o in obs),len(b.data.materials),len(b.data.images),bounds(obs))
 for o in sorted(obs,key=lambda o:len(o.data.polygons),reverse=True)[:5]:print('PART',o.name,bounds([o]),len(o.data.polygons))
 s=b.context.scene
 name='RB20' if 'RB20' in f else ('SF26' if 'ferrari' in f else 'RB22')
 root=b.data.objects.new(name,None);s.collection.objects.link(root)
 for o in list(s.objects):
  if o!=root and not o.parent:o.parent=root
 root.rotation_euler.z=3.14159265 if name=='RB20' else 0
 b.context.view_layer.update()
 bb=bounds(obs);root.location=(0,-sum(bb[1])/2,-bb[2][0])
 b.ops.object.camera_add()
 cam=s.camera=b.context.object;cam.data.type='ORTHO'
 s.render.engine='CYCLES'
 p=b.context.preferences.addons['cycles'].preferences
 try:
  p.compute_device_type='METAL';p.refresh_devices()
  for d in p.devices:d.use=d.type=='METAL'
  if any(d.use for d in p.devices):s.cycles.device='GPU'
 except:pass
 s.cycles.samples=int(os.getenv('SAMPLES','32'));s.cycles.use_denoising=True;s.cycles.max_bounces=5;s.cycles.transparent_max_bounces=16
 s.render.resolution_x=int(os.getenv('WIDTH','2048'));s.render.resolution_y=s.render.resolution_x//2;s.render.resolution_percentage=100
 s.world=b.data.worlds.new('Studio');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.42,.45,.51,1)
 b.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.001))
 m=b.data.materials.new('Studio floor');m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs[0].default_value=(.31,.33,.36,1);bs.inputs['Roughness'].default_value=.41;b.context.object.data.materials.append(m)
 for pos,x,y,w in [((3,-3,6),5,3,650),((-4,1,4),5,2,620),((1,5,4),4,2,340),((-2,-5,2),3,2,270)]:
  b.ops.object.light_add(type='AREA',location=pos);a=b.context.object;a.rotation_euler=(-Vector(pos)).to_track_quat('-Z','Y').to_euler();a.data.shape='RECTANGLE';a.data.size=x;a.data.size_y=y;a.data.energy=w
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
 for view,target,offset,width in [('full',(0,0,.49),(7,-9,4),5.95),('wing',(0,-2.13,.35),(3,-9,3),2.65),('pod',(0,0,.53),(10,-4,4),3.3)]:
  cam.location=Vector(target)+Vector(offset);cam.rotation_euler=(-Vector(offset)).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=width
  s.render.filepath=os.path.abspath('Studio/'+name+'-'+view+'.png')
  if os.getenv('TEST') and view!='full':continue
  b.ops.render.render(write_still=True)
