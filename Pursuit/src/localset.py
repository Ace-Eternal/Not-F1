# Keep linked assets untouched. Use a per-shot copy of the visible plant populations.
import bmesh
from mathutils import Vector
def localset(s,name):
 if name not in 'forest shoulder kerb pursuit apex titanium velocity aerial grid pass das drs pan'.split():return
 forest=name in 'forest shoulder kerb pursuit apex titanium pan'.split()
 s.frame_set((s.frame_start+s.frame_end)//2)
 center=s.camera.location.copy()
 world=next(c for c in s.collection.children if c.name.startswith('03  •  Vale Dourado'))
 plants=next(c for c in world.children if c.name.startswith('11 '))
 import bpy
 tree=bpy.context.view_layer.layer_collection.children[world.name]
 tree.children[plants.name].exclude=True
 if forest:
  for node in tree.children:
   if node.name.startswith(('03 ','04 ','08 ','09 ')):node.exclude=True
 else:
  for node in tree.children:
   if node.name.startswith(('06 ','08 ','09 ')):node.exclude=True
 for orig in plants.objects:
  cutoff=213 if forest else 420
  if orig.name.startswith(('Tufts','Meadow','Fern','Shingle','Wild','Granite','Forest litter')):cutoff=93
  ob=orig.copy();ob.data=orig.data.copy()
  bm=bmesh.new();bm.from_mesh(ob.data)
  outside=[v for v in bm.verts if (v.co-center).length_squared>cutoff**2]
  bmesh.ops.delete(bm,geom=outside,context='VERTS');bm.to_mesh(ob.data);bm.free()
  if len(ob.data.vertices)>0:s.collection.objects.link(ob)
