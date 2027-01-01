"""Build world-oriented floating point incident radiance for the playable sector."""

import sys, os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio import scene as s, bpy, obj, work, np, Vector, math, log
from photolight import daylight

dest = work / "photographic"
dest.mkdir(exist_ok=True)
import photo_forest, photo_road

photo_forest.apply(s)
photo_road.apply(s)
import photo_steel

photo_steel.apply(s)
daylight(s, False)
for marker in list(s.timeline_markers):
    s.timeline_markers.remove(marker)
for group in s.collection.children:
    if group.name.startswith("SF26") or "SF-26" in group.name:
        group.hide_render = True
s.compositing_node_group = None
s.render.use_compositing = False
s.render.use_motion_blur = False
s.render.use_persistent_data = True
s.render.image_settings.file_format = "HDR"
s.render.resolution_x = int(os.getenv("WIDTH", "2048"))
s.render.resolution_y = s.render.resolution_x // 2
s.render.resolution_percentage = 100
s.cycles.samples = int(os.getenv("RAYS", "20"))
s.cycles.adaptive_threshold = 0.025
cam = obj("Ambient radiance", bpy.data.cameras.new("Equidistant"), s.collection)
cam.data.type = "PANO"
cam.data.panorama_type = "EQUIRECTANGULAR"
cam.data.clip_end = 2500
cam.rotation_euler = (math.pi * 0.5, 0, -math.pi * 0.5)
s.camera = cam
data = np.load(work / "pavement.npz")
for sta in map(int, os.getenv("POINTS", "268").split(",")):
    k = np.argmin(abs(data["s"] - sta))
    d = 0.5 * (data["ci"][k] + data["co"][k])
    cam.location = Vector([np.interp(d, data["d"][k], a) for a in data["v"][k].T]) + Vector(
        (0.0, 0.0, 1.1)
    )
    log("Local reflection", sta, cam.location)
    s.render.filepath = str(dest / f"probe-{sta}.hdr")
    bpy.ops.render.render(write_still=True)
