"""Reopen the release scene with auto-execution disabled and verify the saved data."""

import sys, json, os, hashlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio import bpy, np, scene, work, base, log
from photocar import _Road, _values, WHEELS

test = bool(os.getenv("TEST_LAYOUT"))
ob = next(o for o in scene.objects if o.name.startswith("Karussell  /  surveyed"))
road = _Road(ob)
draw = np.load(base / "game/work/extracted.npz")
pos = _values(ob.data.vertices, "co", draw["road"].shape)
max_error = float(np.abs(pos[:, :, [0, 2, 1]] * [1, 1, -1] - draw["road"]).max())
assert max_error <= 1e-6, max_error
faces = np.empty(len(ob.data.polygons), dtype="i")
ob.data.polygons.foreach_get("material_index", faces)
assert np.array_equal(faces, draw["material"].ravel())
assert scene.unit_settings.scale_length == 1 and not bpy.data.libraries
images = [x for x in bpy.data.images if x.source == "FILE"]
missing = [x.name for x in images if x.packed_file is None]
assert not missing, missing
assert bpy.context.window.workspace.name == "赛道摄影"
art = max(bpy.context.window.screen.areas, key=lambda a: a.width * a.height)
assert art.type == "IMAGE_EDITOR" and art.spaces.active.image.name.startswith("010 ")
model = bpy.data.workspaces["三维场景"]
assert model.object_mode == "OBJECT" and any(a.type == "VIEW_3D" for a in model.screens[0].areas)
assert bpy.data.workspaces["路面细节"]
assert scene.frame_current == 10 and scene.frame_step == 10 and scene.camera["Exposure frame"] == 10
assert scene.render.engine == "CYCLES" and scene.cycles.samples >= 128
assert [scene.render.resolution_x, scene.render.resolution_y] == [3840, 2560]
for n in (1, 2):
    im = next(x for x in images if x.name.startswith(f"0{n}0   /   ") and "Cycles" in x.name)
    if not test:
        file = base / "previews/Photo" / f"Karussell-{n:02d}.png"
        assert tuple(im.size) == (3840, 2560)
        assert hashlib.sha256(im.packed_file.data).digest() == hashlib.sha256(file.read_bytes()).digest()
frames = []
car = scene.objects["SF26"]
parts = [o for o in car.children_recursive if o.type == "MESH"]
assert len(parts) == 3107
for n in range(1, 10):
    scene.frame_set(n * 10)
    bpy.context.view_layer.update()
    cam = scene.camera
    visible = cam.get("Car station m") is not None
    assert cam["Exposure frame"] == n * 10
    assert all((not o.hide_render) == visible for o in parts)
    gaps = []
    if visible:
        for tyre in WHEELS:
            tread = scene.objects["P Zero • tread " + tyre]
            M = np.asarray(tread.matrix_world)
            points = _values(tread.data.vertices, "co", (len(tread.data.vertices), 3))
            world = points @ M[:3, :3].T + M[:3, 3]
            minimum = min(z - road.height(x, y) for x, y, z in world if z < world[:, 2].min() + 0.28)
            gaps.append(round(1000 * minimum, 4))
        assert max(map(abs, gaps)) < 0.35, gaps
    frame = dict(
        frame=n * 10,
        camera=cam.name,
        car_station_m=cam.get("Car station m"),
        lens_mm=round(cam.data.lens, 2),
        f_stop=round(cam.data.dof.aperture_fstop, 2),
        tyre_clearance_mm=gaps,
    )
    frames.append(frame)
    log("Checked", frame["frame"], frame["tyre_clearance_mm"])
bad = [
    (o.name, d.data_path)
    for o in car.children_recursive
    if o.animation_data
    for d in o.animation_data.drivers
    if not d.is_valid
]
assert not bad, bad
manifest = dict(
    scene=Path(bpy.data.filepath).name,
    blender=bpy.app.version_string,
    scale=scene.unit_settings.scale_length,
    packed_images=len(images),
    external_libraries=len(bpy.data.libraries),
    opening_image=art.spaces.active.image.name,
    car_meshes=len(parts),
    road_vertices=int(pos.size // 3),
    road_faces=len(faces),
    game_max_vertex_difference_m=max_error,
    invariant_material_ids=True,
    frames=frames,
)
out = work / "photographic/test-report.json" if test else base / "checks/photography.json"
out.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
