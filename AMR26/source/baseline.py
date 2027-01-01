"""Codex 2026-12-26 · 复用 W17 棚拍基准。"""
import bpy,os
from pathlib import Path
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(Path('work/base.glb').resolve()))
obj=bpy.context.object
print(obj, obj.matrix_world, obj.dimensions, len(obj.data.polygons), len(obj.data.uv_layers))
obj.location.z=.046
for m in obj.data.materials:
    print(m.name,[(n.name,n.image.name if n.image else '-') for n in m.node_tree.nodes if n.type=='TEX_IMAGE'])
os.environ.update(SHOTS='Hero,Right',FOLDER='checks',SPP='4',WIDTH='960',CYCLES_BACKEND='NONE')
exec(Path('../W17/source/studio.py').read_text(encoding='utf8'))
