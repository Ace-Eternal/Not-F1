"""2026-12-26 · Codex。用干净的 Blender 进程读回中立 GLB，验证打包资源不依赖外部贴图。"""
from pathlib import Path
import json
import sys
import bpy

model = Path(sys.argv[-1]).resolve() if "--" in sys.argv else Path(__file__).resolve().parents[1] / "W14.glb"
base = model.parent
cal = json.loads((base / "checks/calibration.json").read_text(encoding="utf8"))
report = json.loads((base / "checks/geometry.json").read_text(encoding="utf8"))
assert not bpy.context.preferences.filepaths.use_scripts_auto_execute
bpy.ops.wm.read_factory_settings(use_empty=True)
assert bpy.ops.import_scene.gltf(filepath=str(model)) == {"FINISHED"}
objects = bpy.context.scene.objects
meshes = [obj for obj in objects if obj.type == "MESH"]
images = [im for im in bpy.data.images if im.source == 'FILE']
for im in images:
    assert im.packed_file and min(im.size) > 0, im.name
assert len(images) > 60
assert len(meshes) == report["meshes"]
assert set(o.get("source_index") for o in meshes if o.get("source_index") is not None) == {
    int(i) for i, entry in cal["parts"].items() if entry[2] == "保留"}
for obj in meshes:
    if obj.get("source_index") in (97, 98):
        assert obj.parent == objects["RearFlap"]
    if obj.get("source_index") in (175, 176, 177):
        assert obj.parent == objects["Chassis"]
for corner, spec in cal["wheels"].items():
    carrier = objects['Carrier' + corner]
    assert carrier.parent == objects['Spin' + corner]
    assert carrier.parent.parent == objects['Axle' + corner]
    c = carrier.matrix_world.translation
    xyz = spec['center']
    assert max(abs(a-b) for a, b in zip(c, (xyz[0], -xyz[2], xyz[1]))) < .000002, (corner, c)
assert max(abs(v) for v in objects['RearFlap'].rotation_euler) < .00001
for name in ('NUMBERS_24', 'STICKERS_02', 'BODY_01', 'Telemetry'):
    assert name in bpy.data.materials
triangles = sum(len(obj.data.loop_triangles) for obj in meshes)
print('GLB Blender', len(meshes), 'meshes', triangles, 'triangles', len(images), 'packed images', flush=True)
assert triangles == report['triangles']
print('GLB IMPORT OK', flush=True)
