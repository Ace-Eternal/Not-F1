"""Stationary inspection in the concrete lane. Changes apply to this render session only."""

from pathlib import Path
import sys, os

sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio import *

devices()
scene.frame_set(3)
cam = scene.camera
cam.data.type = "PANO"
cam.data.panorama_type = "EQUIRECTANGULAR"
cam.rotation_euler.x = math.pi * 0.5
cam.rotation_euler.y = 0
scene.render.resolution_x = int(os.getenv("PANO_WIDTH", "6144"))
scene.render.resolution_y = scene.render.resolution_x // 2
scene.render.resolution_percentage = 100
scene.cycles.samples = int(os.getenv("PANO_SAMPLES", "48"))
scene.cycles.adaptive_threshold = 0.032
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 95
scene.render.filepath = str(base / os.getenv("PANO_OUT", "previews/Karussell-360.jpg"))
bpy.ops.render.render(write_still=True)
