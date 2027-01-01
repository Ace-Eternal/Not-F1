"""Blender helpers shared by the measured site and its detailing passes."""

import bpy, numpy as np, math, os, time, sys
from mathutils import Vector, Matrix
from pathlib import Path

base = Path(__file__).resolve().parents[1]
os.chdir(base)
work = base / "work"
circuit = base.parents[1] / "Circuit"
scene = bpy.context.scene


def log(*msg):
    print("[Karussell]", *msg, flush=True)


def collection(name, parent=None):
    obj = bpy.data.collections.new(name)
    (parent or scene.collection).children.link(obj)
    return obj


def put(arr, key, data, dt="f"):
    arr.foreach_set(key, np.ascontiguousarray(data, dtype=dt).ravel())


def obj(name, data, where):
    ob = bpy.data.objects.new(name, data)
    where.objects.link(ob)
    return ob


def geo(name, where, vertices, faces, materials=(), mids=None, smooth=True, uv=None, color=None):
    vertices = np.asarray(vertices, "f").reshape(-1, 3)
    faces = np.asarray(faces, "i")
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(vertices))
    put(me.vertices, "co", vertices)
    if faces.size:
        n, k = faces.shape
        me.loops.add(n * k)
        me.polygons.add(n)
        put(me.loops, "vertex_index", faces, "i")
        put(me.polygons, "loop_start", np.arange(n) * k, "i")
        if smooth:
            me.polygons.foreach_set("use_smooth", np.ones(n, bool))
        for mat in materials:
            me.materials.append(mat)
        if mids is not None:
            put(me.polygons, "material_index", mids, "i")
        if uv is not None:
            for key, arr in uv.items():
                uvmap = me.uv_layers.new(name=key)
                put(uvmap.data, "uv", np.asarray(arr).reshape(-1, 2)[faces])
        if color is not None:
            attr = me.color_attributes.new(name="Tint", type="FLOAT_COLOR", domain="CORNER")
            rgba = np.ones((n, 4), "f")
            rgba[:, :3] = color
            put(attr.data, "color", np.repeat(rgba, k, axis=0))
        me.update(calc_edges=True)
    return obj(name, me, where)


def lattice(n, m):
    i = (np.arange(n - 1)[:, None] * m + np.arange(m - 1)).ravel()
    return np.stack([i, i + 1, i + 1 + m, i + m], axis=-1)


def uvmap(t, name):
    node = make(t, "ShaderNodeUVMap", -1380, 100)
    node.uv_map = name
    return node.outputs[0]


def make(t, kind, x=0, y=0, name=None):
    n = t.nodes.new(kind)
    n.location = x, y
    if name:
        n.name = n.label = name
    return n


def plug(t, source, target):
    if isinstance(source, bpy.types.NodeSocket):
        t.links.new(source, target)
    elif isinstance(source, (tuple, list)) and len(source) == 3 and target.type == "RGBA":
        target.default_value = (*source, 1)
    else:
        target.default_value = source


def shader(name, rgb, rough=0.65, metal=0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1)
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    bs = make(t, "ShaderNodeBsdfPrincipled", 500, 80)
    out = make(t, "ShaderNodeOutputMaterial", 830, 80)
    plug(t, bs.outputs[0], out.inputs[0])
    plug(t, rgb, bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Metallic"].default_value = metal
    return m, t, bs


def simple(*args):
    return shader(*args)[0]


def op(t, kind, a, b):
    n = make(t, "ShaderNodeMath")
    n.operation = kind
    plug(t, a, n.inputs[0])
    plug(t, b, n.inputs[1])
    return n.outputs[0]


def mix(t, a, b, f=1.0, mode="MIX"):
    n = make(t, "ShaderNodeMixRGB")
    n.blend_type = mode
    for i, inp in enumerate([f, a, b]):
        plug(t, inp, n.inputs[i])
    return n.outputs[0]


def mult(t, a, b, f=1):
    return mix(t, a, b, f, "MULTIPLY")


def scaled(t, vec, s):
    n = make(t, "ShaderNodeVectorMath")
    n.operation = "SCALE"
    plug(t, vec, n.inputs[0])
    plug(t, s, n.inputs["Scale"])
    return n.outputs[0]


def world(t):
    return make(t, "ShaderNodeNewGeometry").outputs["Position"]


def noise(t, vec, scale, detail=3, rough=0.57):
    n = make(t, "ShaderNodeTexNoise")
    for j, v in [("Vector", vec), ("Scale", scale), ("Detail", detail), ("Roughness", rough)]:
        plug(t, v, n.inputs[j])
    return n.outputs[0]


def tint(t):
    n = make(t, "ShaderNodeVertexColor")
    n.layer_name = "Tint"
    return n.outputs[0]


def channels(t, src):
    n = make(t, "ShaderNodeSeparateColor")
    plug(t, src, n.inputs[0])
    return n.outputs[:3]


def remap(t, x, a, b, c, d):
    n = make(t, "ShaderNodeMapRange")
    for j, v in enumerate([x, a, b, c, d]):
        plug(t, v, n.inputs[j])
    return n.outputs[0]


def tex(t, file, vec, raw=False, mode="REPEAT"):
    n = make(t, "ShaderNodeTexImage")
    n.image = bpy.data.images.load(str(file), check_existing=True)
    if raw:
        n.image.colorspace_settings.name = "Non-Color"
    n.extension = mode
    plug(t, vec, n.inputs[0])
    return n.outputs[0]


def normal(t, file, uv, amt):
    n = make(t, "ShaderNodeNormalMap")
    plug(t, tex(t, file, uv, True), n.inputs[1])
    n.inputs[0].default_value = amt
    return n.outputs[0]


def bump(t, heights, strength, distance, norm=None):
    n = make(t, "ShaderNodeBump")
    n.inputs["Strength"].default_value = strength
    n.inputs["Distance"].default_value = distance
    plug(t, heights, n.inputs["Height"])
    if norm:
        plug(t, norm, n.inputs["Normal"])
    return n.outputs[0]


def tidy(t):
    # Topological layout of shader nodes for editing.
    depths = {}

    def mark(n, l):
        if depths.get(n, -1) >= l:
            return
        depths[n] = l
        for i in n.inputs:
            for lk in i.links:
                mark(lk.from_node, l + 1)

    for n in t.nodes:
        if n.type in ("OUTPUT_MATERIAL", "OUTPUT_WORLD"):
            mark(n, 0)
    levels = {}
    for n, d in depths.items():
        loc = levels.get(d, 0)
        n.location = (880 - 300 * d, 440 - loc)
        levels[d] = loc + {
            "TEX_IMAGE": 355,
            "BSDF_PRINCIPLED": 660,
            "TEX_NOISE": 480,
            "NEW_GEOMETRY": 410,
            "MAP_RANGE": 330,
        }.get(n.type, 265)


def sun():
    from math import radians
    from daylight import EAST, NORTH, UP, ROTATION, VERTICAL_SCALE

    scene.world = bpy.data.worlds.new("Eifel • late summer")
    scene.world.use_nodes = True
    t = scene.world.node_tree
    t.nodes.clear()
    hdr = make(t, "ShaderNodeTexEnvironment", -440, 0)
    hdr.image = bpy.data.images.load(str(work / "sky.hdr"))
    mapping = make(t, "ShaderNodeMapping", -720, 0)
    mapping.inputs["Rotation"].default_value[2] = radians(ROTATION)
    mapping.inputs["Scale"].default_value[2] = VERTICAL_SCALE
    coords = make(t, "ShaderNodeTexCoord", -1000, 0)
    plug(t, coords.outputs["Generated"], mapping.inputs["Vector"])
    plug(t, mapping.outputs[0], hdr.inputs["Vector"])
    cap = make(t, "ShaderNodeVectorMath", -165, 0)
    cap.operation = "MINIMUM"
    cap.inputs[1].default_value = (4, 4, 4)
    plug(t, hdr.outputs[0], cap.inputs[0])
    b = make(t, "ShaderNodeBackground", 450, 100)
    b.inputs[1].default_value = 1.53
    plug(t, mult(t, cap.outputs[0], (0.907, 0.969, 1.10)), b.inputs[0])
    out = make(t, "ShaderNodeOutputWorld", 750, 100)
    plug(t, b.outputs[0], out.inputs[0])
    light = bpy.data.lights.new("Late afternoon", "SUN")
    light.energy = 4.61
    light.angle = radians(1.14)
    light.color = (1.0, 0.878, 0.705)
    ob = obj("Sun • south southwest", light, scene.collection)
    ob.location = (100 * EAST, 100 * NORTH, 100 * UP)
    ob.rotation_euler = Vector((-EAST, -NORTH, -UP)).to_track_quat("-Z", "Y").to_euler()


def devices():
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    try:
        pref = bpy.context.preferences.addons["cycles"].preferences
        for backend in ["METAL", "OPTIX", "CUDA", "HIP"]:
            try:
                pref.compute_device_type = backend
                devs = pref.get_devices_for_type(backend)
                if not any(d.type == backend for d in devs):
                    continue
                for d in devs:
                    d.use = d.type == backend
                scene.cycles.device = "GPU"
                log("rendering device", backend)
                break
            except (TypeError, RuntimeError):
                pass
    except Exception as e:
        log(e)


def settings():
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    devices()
    scene.cycles.samples = 128
    scene.cycles.filter_width = 1.14
    scene.cycles.preview_samples = 10
    scene.cycles.use_denoising = True
    scene.cycles.use_preview_denoising = True
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transparent_max_bounces = 18
    scene.cycles.sample_clamp_indirect = 3.0
    scene.cycles.adaptive_threshold = 0.014
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = -0.32
    scene.render.filepath = "//previews/Render.png"
    scene.render.use_file_extension = True
    bpy.context.preferences.filepaths.save_version = 0
    scene["Origin / ETRS89 UTM 32N"] = "356783.2 E • 5581925.4 N • 555.00 m"
    scene["Survey"] = "© GeoBasis-DE / LVermGeoRP 2026, dl-de/by-2-0, www.lvermgeo.rlp.de [Daten bearbeitet]"


def daylight_air():
    """Small distance-dependent light contribution from the hazy sky above the valley."""
    scene.view_layers[0].use_pass_mist = True
    mist = scene.world.mist_settings
    mist.start = 5.0
    mist.depth = 525.0
    mist.falloff = "LINEAR"
    nodes = bpy.data.node_groups.new("Aerial perspective   /   Eifel", "CompositorNodeTree")
    scene.compositing_node_group = nodes
    nodes.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    view = make(nodes, "CompositorNodeRLayers", -620, 130)
    air = make(nodes, "ShaderNodeMath", -360, -65, "Path length in air")
    air.operation = "MULTIPLY"
    plug(nodes, view.outputs["Mist"], air.inputs[0])
    air.inputs[1].default_value = 0.172
    mixair = make(nodes, "ShaderNodeMix", -140, 125, "Veiling light")
    mixair.data_type = "RGBA"
    plug(nodes, air.outputs[0], mixair.inputs[0])
    plug(nodes, view.outputs["Image"], mixair.inputs[6])
    mixair.inputs[7].default_value = (0.398, 0.505, 0.629, 1.0)
    out = make(nodes, "NodeGroupOutput", 115, 125)
    plug(nodes, mixair.outputs[2], out.inputs[0])
