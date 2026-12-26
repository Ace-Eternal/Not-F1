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
 s.render.engine='BLENDER_WORKBENCH';sh=s.display.shading;sh.light='STUDIO';sh.color_type='SINGLE';sh.show_cavity=True;sh.cavity_type='WORLD';sh.show_specular_highlight=True
 s.render.resolution_x=1500;s.render.resolution_y=720;s.render.resolution_percentage=100
 s.display.render_aa='8'
 for view,target,offset,width in [('full',(0,0,.52),(7,-9,4),5.85),('wing',(0,-2.13,.32),(3,-9,3),2.45),('pod',(0,0,.51),(10,-4,4),3.15)]:
  cam.location=Vector(target)+Vector(offset);cam.rotation_euler=(-Vector(offset)).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=width
  s.render.filepath=os.path.abspath(name+'-'+view+'.png')
  if view=='full':b.ops.wm.save_as_mainfile(filepath=os.path.abspath(name+'.blend'))
  b.ops.render.render(write_still=True)
