import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parents[1]
def fmt(p):return ' '.join('% .3f'%v for v in p)
for car in ['serra','veloce','f97']:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.import_scene.gltf(filepath=str(D/'assets'/f'{car}.glb'),merge_vertices=False)
 sc=bpy.context.scene
 bpy.context.view_layer.update()
 with open(D/'logs'/f'{car}.txt','w') as f:
  for o in sc.objects:
   if o.type=='EMPTY':print(o.name,fmt(o.matrix_world.translation),fmt(o.rotation_quaternion),fmt(o.scale),o.parent.name if o.parent else '',len(o.children),file=f)
  for o in sc.objects:
   if o.type=='MESH':print('Mesh',o.name,fmt(o.matrix_world@(sum((Vector(c) for c in o.bound_box),Vector())/8)),fmt(o.dimensions),o.parent.name if o.parent else '',o.active_material.name if o.active_material else '',len(o.data.polygons),file=f)
  for m in bpy.data.materials:
   bs=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None) if m.node_tree else None
   if bs:print('Material',m.name,fmt(bs.inputs['Base Color'].default_value),*[round(bs.inputs[q].default_value,3) for q in ['Roughness','Metallic','Alpha']],file=f)
 bpy.ops.file.pack_all()
 bpy.ops.wm.save_as_mainfile(filepath=str(D/'assets'/f'{car}.blend'),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(D.parent/'Circuit/ValeDourado.blend'))
s=bpy.context.scene
road=next(o for o in s.objects if o.name.startswith('Race surface'))
path=next(o for o in s.objects if o.type=='CURVE' and o.name.startswith('Circuit'))
pts=[list(p.co)[:3] for p in path.data.splines[0].points]
json.dump(pts,open(D/'assets/path.json','w'))
print('road',len(pts),pts[:3],[fmt(p.co) for p in road.data.vertices[:14]])
print('Sun',[(o.rotation_euler.to_matrix()@Vector((0,0,1))) for o in s.objects if o.type=='LIGHT'])
