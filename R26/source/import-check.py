"""Load both delivery files through Blender's glTF importer, independent of authoring."""
import bpy
from mathutils import Vector as V
from pathlib import Path
root=Path(__file__).resolve().parents[1]
for file in ('R26.glb','R26-27.glb'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    result=bpy.ops.import_scene.gltf(filepath=str(root/file),import_pack_images=True)
    assert 'FINISHED' in result
    s=bpy.context.scene
    bpy.context.view_layer.update()
    car=[o for o in s.objects if o.type=='MESH']
    for k in ('R26','Chassis','Steering','Front flap L','Front flap R','Rear flap','SpinFL','SpinFR','SpinRL','SpinRR'):
        assert k in s.objects and s.objects[k].children,k
    xyz=[o.matrix_world@V(pt) for o in car for pt in o.bound_box]
    extents=tuple(round(max(a)-min(a),5) for a in zip(*xyz))
    assert abs(extents[0]-1.90)<.001 and 5.37<extents[1]<5.43
    assert abs(min(p.z for p in xyz))<.0005
    assert all(i.packed_file and i.size[0]>0 for i in bpy.data.images if i.source=='FILE')
    print('IMPORT',file,'meshes',len(car),'dimensions',extents,'images',len(bpy.data.images),'PASS')
