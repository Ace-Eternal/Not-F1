"""In a fresh Blender process, compare the saved HD scene against the archived survey."""

from pathlib import Path
import bpy, numpy as np, json, hashlib

base = Path(__file__).resolve().parents[1]
scene = bpy.context.scene
current = Path(bpy.data.filepath)
prior = base / "Karussell.blend"
assert prior != current
assert scene.unit_settings.scale_length == 1.0 and scene.unit_settings.system == "METRIC"


def digest(data):
    return hashlib.sha256(data.tobytes()).hexdigest()


def array(obj, field, n, dtype):
    v = np.empty(n, dtype)
    obj.foreach_get(field, v.ravel())
    assert np.isfinite(v).all()
    return v


def signature(ob):
    mesh = ob.data
    assert np.allclose(ob.matrix_world, np.eye(4))
    v = array(mesh.vertices, "co", (len(mesh.vertices), 3), "f")
    faces = array(mesh.loops, "vertex_index", len(mesh.loops), "i")
    result = {"vertex_count": len(v), "vertices_sha256": digest(v), "indices_sha256": digest(faces)}
    for key in ["Station m", "Offset m", "Slab index"]:
        if attr := mesh.attributes.get(key):
            values = array(attr.data, "value", len(attr.data), "i" if key == "Slab index" else "f")
            result[key] = digest(values)
    return result


parts = ["Karussell  /", "Surface  /  Eifel"]
objects = [next(o for o in scene.objects if o.name.startswith(key)) for key in parts]
report = {
    "metres_per_unit": scene.unit_settings.scale_length,
    "previous": prior.name,
    "current": current.name,
    "geometry": {o.name: signature(o) for o in objects},
    "matched_cameras": [],
}
cam = {m.frame: m.camera for m in scene.timeline_markers}
with bpy.data.libraries.load(str(prior), link=False) as (src, dest):
    dest.scenes = [name for name in src.scenes if "Karussell" in name]
original = dest.scenes[0]
assert original.unit_settings.scale_length == 1.0
for i, prefix in enumerate(parts):
    item = next(o for o in original.objects if o.name.startswith(prefix))
    assert signature(item) == report["geometry"][objects[i].name]
for marker in original.timeline_markers:
    a, b = cam[marker.frame], marker.camera
    assert np.allclose(a.location, b.location, rtol=0, atol=1e-6)
    assert np.allclose(a.rotation_euler, b.rotation_euler, rtol=0, atol=1e-6)
    assert a.data.lens == b.data.lens and a.data.type == b.data.type
    assert a.data.ortho_scale == b.data.ortho_scale
    report["matched_cameras"].append(marker.frame)
assert len(report["matched_cameras"]) == 8
report["matched_cameras"].sort()
report["same_road_vertices_and_topology"] = True
report["same_local_terrain_vertices_and_topology"] = True
report["same_station_offset_and_slab_indices"] = True
report["new_cameras"] = [cam[i].name for i in sorted(cam) if i > 8]
report["note"] = (
    "Original local terrain only. Surface material labels, texture coordinates, verge objects, background terrain and lighting are not part of geometry equality."
)
(base / "checks/mesh-comparison.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
print("Matched both meshes, station attributes and original camera poses.")
