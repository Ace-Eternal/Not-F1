"""2026-12-26 · Codex。用实际 Blender 导入器核对只读原件的工作副本。"""
from pathlib import Path
import bpy, json
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(ROOT/'work/donor.glb'),merge_vertices=False)
s=bpy.context.scene
out={'version':bpy.app.version_string,'scale':s.unit_settings.scale_length,'unit':s.unit_settings.system,'parts':[]}
for ob in s.objects:
    if ob.type!='MESH': continue
    d=ob.data
    normals=np.empty((len(d.loops),3),dtype='f')
    d.corner_normals.foreach_get('vector',normals.ravel())
    lengths=np.linalg.norm(normals,axis=1)
    obj=dict(name=ob.name,rotation=tuple(ob.rotation_quaternion),matrix=[list(row) for row in ob.matrix_world],
             size=list(ob.dimensions),vertex=len(d.vertices),faces=len(d.polygons),uv=[l.name for l in d.uv_layers],
             norms=[float(lengths.min()),float(lengths.max())],split=d.has_custom_normals)
    obj['materials']=[dict(name=m.name,alpha=bool(next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Alpha'].is_linked)) for m in d.materials]
    out['parts'].append(obj)
out['images']=[dict(name=im.name,packed=bool(im.packed_file),size=list(im.size),colors=im.colorspace_settings.name) for im in bpy.data.images if im.type!='RENDER_RESULT']
assert len(out['parts'])==1 and len(out['images'])==28
assert len(obj['materials'])==27 and obj['uv'] and .999<obj['norms'][0]
print(json.dumps({k:v for k,v in obj.items() if k!='materials'}),flush=True)
(ROOT/'checks/import-source.json').write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding='utf8')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'work/Original.blend'),compress=True)
