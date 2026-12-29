"""Build the photographic copy without touching the original or HD files."""

import os, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio import bpy, scene as s, base, work, log
from photolight import daylight
from trackside import install, DRIVE

dst = work / "photographic" / os.getenv("SET", "proof")
dst.mkdir(exist_ok=True, parents=True)
which = [int(i) for i in os.getenv("PHOTO_IDS", "11,28,17,10,19,15,21,24,18").split(",")]
daylight(s)
s.render.fps = 60
s.render.fps_base = 1.0
s.render.use_motion_blur = True
s.render.motion_blur_shutter = float(os.getenv("SHUTTER", "0.09375"))
s.render.resolution_x = int(os.getenv("WIDTH", "3840"))
s.render.resolution_y = round(s.render.resolution_x * 2 / 3)
s.render.resolution_percentage = 100
s.cycles.samples = int(os.getenv("RAYS", "192"))
s.cycles.use_adaptive_sampling = True
s.cycles.adaptive_threshold = 0.0115
s.cycles.adaptive_min_samples = min(16, max(4, s.cycles.samples // 5))
s.render.use_persistent_data = True
s.render.filepath = "//previews/Photo/Frame-"
if not os.getenv("OLDWOOD"):
    import photo_forest

    photo_forest.apply(s)
if not os.getenv("OLDROAD"):
    import photo_road

    photo_road.apply(s)
import photo_steel

photo_steel.apply(s)
rig = None
if any(i <= len(DRIVE) for i in which):
    import photocar

    rig = photocar.attach(s)
    import photo_trim

    photo_trim.apply(rig)
cameras = install(rig, which)
s.name = "Karussell   /   Trackside"
s["Photography"] = (
    "Choose a timeline marker, then press F12 to render. Each marker is an individual exposure."
)
for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        view = area.spaces.active
        view.overlay.show_overlays = False
        view.region_3d.view_perspective = "CAMERA"
        view.region_3d.view_camera_zoom = 7
        view.shading.type = "SOLID"
        view.shading.color_type = "TEXTURE"
if os.getenv("SAVE_SCENE"):
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(base / os.getenv("SAVE_SCENE")), compress=True)
if not os.getenv("SKIP_RENDER"):
    for i, c in zip(which, cameras):
        s.frame_set(c["Exposure frame"])
        assert s.camera == c
        if rig:
            assert rig.root.children_recursive and any(
                o.type == "MESH" and not o.hide_render for o in rig.root.children_recursive
            ) == (i <= len(DRIVE))
        s.render.filepath = str(dst / f"Shot-{i:02d}.png")
        log("Rendering", i, c.name)
        bpy.ops.render.render(write_still=True)
