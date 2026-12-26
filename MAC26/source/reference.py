import bpy as b,sys,os
from pathlib import Path
from mathutils import Vector
r=Path(__file__).resolve().parents[1]
b.ops.wm.read_factory_settings(use_empty=True)
b.ops.import_scene.gltf(filepath=str(r.parent/'Garage/models/cadillac_mac26.glb'))
obs=list(b.context.scene.objects)
root=b.data.objects.new('Original',None);b.context.scene.collection.objects.link(root)
for o in obs:
 if not o.parent:o.parent=root
root.rotation_euler.z=3.141592653589793
root.scale=(1,)*3
root.location.z=0.04
for o in obs:
 if o.type=='MESH' and o.active_material and 'BLUR' in o.active_material.name.upper():o.hide_render=True
# 复用同一个对照摄影棚，默认输出到独立文件夹以保护五张基准。
exec(compile((r/'source/studio.py').read_text(encoding='utf8'),'studio.py','exec'))
