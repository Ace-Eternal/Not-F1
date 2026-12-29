"""Trace sun visibility and diffuse sky occlusion at each measured surface point.

Run on the packed scene with Blender. The map stores lighting only, never image
colour. The coordinates on disk span -68..188 m east and -70..186 m north.
All dynamic contacts, the race car and its shadow remain live in the game.
"""

import sys, os, math
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio import bpy, scene, work, obj, shader, make, plug, log, Vector
from daylight import EAST, NORTH, UP

dst = work / "photographic"
dst.mkdir(exist_ok=True)
from photolight import daylight
import photo_forest

photo_forest.apply(scene)
daylight(scene, False)
s = scene
s.frame_set(1)
for marker in list(s.timeline_markers):
    s.timeline_markers.remove(marker)
for group in s.collection.children:
    if group.name.startswith("SF26") or "SF-26" in group.name:
        group.hide_render = True
s.compositing_node_group = None
s.render.use_compositing = False
s.render.use_motion_blur = False
s.render.film_transparent = False
s.render.resolution_percentage = 100
s.render.image_settings.file_format = "PNG"
s.render.image_settings.color_mode = "RGB"
s.render.image_settings.color_depth = "16"
s.view_settings.view_transform = "Raw"
s.view_settings.look = "None"
s.view_settings.exposure = 0.0
s.view_settings.gamma = 1.0
s.render.dither_intensity = 0
s.cycles.max_bounces = 0
s.cycles.transparent_max_bounces = 20
s.cycles.use_denoising = False
s.cycles.use_adaptive_sampling = False
s.cycles.samples = int(os.getenv("RAYS", "40"))
s.cycles.filter_width = 1.25
s.render.resolution_x = s.render.resolution_y = int(os.getenv("SIZE", "4096"))
s.world = bpy.data.worlds.new("No sky emission")
s.world.color = (0, 0, 0)
s.world.use_nodes = False
white, nt, bs = shader("Radiometer", (1, 1, 1))
nt.nodes.clear()
white.cycles.emission_sampling = "NONE"
level = (0, 0, 1)
direct = make(nt, "ShaderNodeBsdfDiffuse")
plug(nt, (1.0, 0.0, 0.0), direct.inputs["Color"])
plug(nt, level, direct.inputs["Normal"])
# Independent near-field occlusion and hemispherical visibility, also under
# fences, grassy shoulders and the mesh panels at the spectators' enclosure.
combine = make(nt, "ShaderNodeCombineXYZ")
for i, dist in enumerate((68.0, 1.65)):
    occ = make(nt, "ShaderNodeAmbientOcclusion")
    occ.samples = 1
    occ.inputs["Distance"].default_value = dist
    plug(nt, occ.outputs["AO"], combine.inputs[i + 1])
le = make(nt, "ShaderNodeEmission")
plug(nt, combine.outputs[0], le.inputs["Color"])
add = make(nt, "ShaderNodeAddShader")
plug(nt, direct.outputs[0], add.inputs[0])
plug(nt, le.outputs[0], add.inputs[1])
out = make(nt, "ShaderNodeOutputMaterial")
plug(nt, add.outputs[0], out.inputs["Surface"])
for o in s.objects:
    if o.type == "LIGHT":
        if o.data.type == "SUN":
            o.data.energy = math.pi * Vector((EAST, NORTH, UP)).length / UP
            o.data.color = (1, 0, 0)
        else:
            o.hide_render = True
    elif o.type not in {"CAMERA", "EMPTY"}:
        if o.name.startswith(("Karussell  /  surveyed", "Surface  /  Eifel")):
            log("Receiver", o.name)
            o.data.materials.clear()
            o.data.materials.append(white)
        else:
            o.visible_camera = False
            # No self shadowing of the ground from the extra millimetre-level
            # course strips. They have independent PBR contact and weathering.
            if any(x.name.startswith("01   /") for x in o.users_collection):
                o.hide_render = True
cam = obj("Light transport atlas", bpy.data.cameras.new("Orthographic"), s.collection)
cam.location = (60, 58, 195)
cam.data.type = "ORTHO"
cam.data.ortho_scale = 256
cam.data.clip_end = 350
s.camera = cam
s.render.filepath = str(dst / os.getenv("ATLAS", "light.png"))
bpy.ops.render.render(write_still=True)
