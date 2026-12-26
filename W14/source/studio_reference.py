"""Codex · 2026-12-26。借用成品工程的相机与光照，为模型图集拍摄同画幅 VTX 原件。只处理内存中的场景。"""
from hashlib import sha256
from math import pi
from pathlib import Path
from mathutils import Matrix, Vector
import json
import os
import sys

import bpy

root = Path(__file__).resolve().parents[1]
scene = bpy.context.scene
render = scene.render
cal = json.loads((root / "checks/calibration.json").read_text(encoding="utf8"))
source_path = root.parent / "Garage/models/mercedes_w14.glb"
assert sha256(source_path.read_bytes()).hexdigest() == cal["source_sha256"]
old = set(scene.objects)
cameras = {o.name: o for o in old if o.type == "CAMERA"}
assert len(cameras) == 30
for obj in old:
    if obj.type == "MESH" and not any(c.name.startswith(("92  •", "93  •")) for c in obj.users_collection):
        obj.hide_render = True
assert len([o for o in old if o.type == "MESH" and not o.hide_render]) == 3
assert len([o for o in old if o.type == "LIGHT" and not o.hide_render]) == 9

# 原始基准的尺度、车头方向、地面偏移和隐藏的模糊层均与 reference.py 保持一致。
bpy.ops.import_scene.gltf(filepath=str(source_path))
incoming = set(scene.objects) - old
frame = bpy.data.objects.new("VTX reference", None)
scene.collection.objects.link(frame)
meshes = {}
for obj in incoming:
    if not obj.parent:
        obj.parent = frame
    if obj.type != "MESH":
        continue
    index = int(obj.data.name.split(".")[0].split("_")[-1])
    assert index not in meshes
    meshes[index] = obj
    if obj.active_material and "BLUR" in obj.active_material.name.upper():
        obj.hide_render = True
assert set(meshes) == set(range(180)), len(meshes)
frame.rotation_euler.z = pi
frame.scale = (cal["scale"],) * 3
frame.location.z = cal["offset"][1]
bpy.context.view_layer.update()

def point(vec):
    return Vector((vec[0], -vec[2], vec[1]))

# 只移动原网格的整件轮组。原制动件 #50 保留完整，未给原件添加盘、卡钳或驱动器。
wheel_parts = {}
for i, obj in meshes.items():
    parent = cal["parts"][str(i)][1]
    if parent.startswith("Carrier"):
        corner = parent[-2:]
        wheel_parts[i] = (obj, obj.matrix_world.copy(), point(cal["wheels"][corner]["axis"]), corner)
assert {i for i, row in wheel_parts.items() if row[3] == "FL"} == set(range(54, 59))
for index, corner in ((58, "FL"), (67, "FR"), (73, "RR"), (91, "RL")):
    obj = meshes[index]
    actual = sum((obj.matrix_world @ Vector(v) for v in obj.bound_box), Vector()) / 8
    assert (actual - point(cal["wheels"][corner]["center"])).length < .007, (index, actual, corner)
exec((root / "source/device.py").read_text(encoding="utf8"))
dest = root / os.getenv("DEST", "previews/original")
dest.mkdir(parents=True, exist_ok=True)
scene.cycles.samples = int(os.getenv("SPP", "64"))
render.image_settings.file_format = "JPEG"
render.image_settings.quality = 98
render.resolution_percentage = 100
print("VTX studio", len(meshes), "meshes", len(wheel_parts), "wheel parts", len(cameras), "cameras", flush=True)
for arg in sys.argv[sys.argv.index("--")+1:]:
    name, width = arg.split(":")
    scene.camera = cam = cameras[name]
    for obj, matrix, axis, corner in wheel_parts.values():
        obj.hide_render = corner == "FL" and name in ("Service", "Axle", "Rotor")
        obj.matrix_world = Matrix.Translation(axis * .71) @ matrix if name == "Brake" else matrix
    bpy.context.view_layer.update()
    render.resolution_x = int(width)
    render.resolution_y = round(int(width) / cam["ratio"])
    render.filepath = str(dest / (name + ".jpg"))
    bpy.ops.render.render(write_still=True)
