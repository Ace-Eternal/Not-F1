import bpy,sys,os,collections
from pathlib import Path
from mathutils import Vector
def fmt(p):return ' '.join('% .3f'%v for v in p)
for p in Path('.').glob('*/*.blend'):
 if p.parent.name=='Pursuit':continue
 bpy.ops.wm.open_mainfile(filepath=str(p.resolve()))
 s=bpy.context.scene
 with open('Pursuit/logs/%s.txt'%p.parent,'w') as f:
  def show(*args):print(*args,file=f)
  show(p,len(s.objects),sum(len(m.polygons) for m in bpy.data.meshes),s.frame_start,s.frame_end,s.world.name,s.view_settings.look, s.view_settings.exposure)
  for c in s.collection.children:show('Collection',c.name,len(c.all_objects),c.hide_render)
  for o in s.objects:
   if o.type=='EMPTY' and (len(o.children)>0 or not o.parent):show('E',o.name,fmt(o.matrix_world.translation),fmt(o.rotation_euler),o.rotation_mode,o.parent.name if o.parent else '',len(o.children),o.hide_render)
  for o in s.objects:
   if o.type!='EMPTY':show(o.type,o.name,fmt(o.matrix_world@(sum((Vector(c) for c in o.bound_box),Vector())/8)),fmt(o.dimensions),o.parent.name if o.parent else '',o.hide_render, o.active_material.name if o.type=='MESH' and o.active_material else '',len(o.data.polygons) if o.type=='MESH' else '')
  for m in bpy.data.materials:
   bs=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None) if m.node_tree else None
   show('Mat',m.name,[(k,round(bs.inputs[k].default_value,3) if not bs.inputs[k].is_linked else '*') for k in ('Roughness','Metallic','Coat Weight','Alpha')] if bs else '')
