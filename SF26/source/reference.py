import bpy as b,sys,os
from pathlib import Path
from mathutils import Vector
r=Path(__file__).resolve().parents[1]
b.ops.wm.read_factory_settings(use_empty=True)
b.ops.import_scene.gltf(filepath=str(r.parent/'Garage/models/ferrari_sf26.glb'))
obs=list(b.context.scene.objects)
root=b.data.objects.new('Original',None);b.context.scene.collection.objects.link(root)
for o in obs:
 if not o.parent:o.parent=root
root.rotation_euler.z=3.141592653589793
root.location.z=.0268
exec((r/'source/studio.py').read_text())
