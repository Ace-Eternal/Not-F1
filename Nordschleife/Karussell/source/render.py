from pathlib import Path
import sys, os

sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio import *

devices()
scene.render.resolution_x = int(os.getenv("WIDTH", "960"))
scene.render.resolution_y = round(scene.render.resolution_x * 9 / 16)
scene.cycles.samples = int(os.getenv("SAMPLES", "5"))
scene.cycles.use_denoising = True
scene.render.use_persistent_data = True
if scene.cycles.samples <= 8:
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 1
for key in os.getenv("FRAMES", "1 2 3").split():
    scene.frame_set(int(key))
    bpy.context.view_layer.update()
    out = os.getenv("OUT", "work/draft")
    scene.render.filepath = str(base / (out + "-" + key + ".png"))
    log("view", scene.camera.name, scene.render.filepath)
    bpy.ops.render.render(write_still=True)
