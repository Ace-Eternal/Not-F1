"""Blender assembly from landscape.data() and the packed Karussell plant library.

Run grove.apply(scene) on a scene in the shared Ring frame. The measured
clearance markers, object prototypes and terrain remain independently editable.
"""

from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "work/landscape"
LIBRARY = ROOT.parent / "Karussell" / "Karussell-Photo.blend"
ORIGINAL = np.array([1783.2, 1925.4, 75.0])


def group(parent, name):
    collection = bpy.data.collections.new(name)
    parent.children.link(collection)
    return collection


def put(data, key, values, dtype="f"):
    data.foreach_set(key, np.ascontiguousarray(values, dtype=dtype).ravel())


def library(scene):
    existing = {o.name[9:]: o for o in bpy.data.objects if o.name.startswith("Source / ")}
    if not {"Fine fescue 1", "tree_small_02_LOD1", "fir_tree_01_a_LOD2"}.issubset(existing):
        with bpy.data.libraries.load(str(LIBRARY), link=False) as (a, b):
            b.objects = [k for k in a.objects if k.startswith("Source / ") and k[9:] not in existing]
        collection = group(scene.collection, "Ring / Editable vegetation library")
        collection.hide_viewport = collection.hide_render = True
        for item in b.objects:
            collection.objects.link(item)
            existing[item.name[9:]] = item
    needed = {
        "aerial_grass_rock_Diffuse.jpg",
        "grass_path_2_Diffuse.jpg",
        "humus.webp",
        "gravelly_sand_Diffuse.jpg",
    }
    absent = needed - set(bpy.data.images.keys())
    if absent:
        with bpy.data.libraries.load(str(LIBRARY), link=False) as (a, b):
            b.images = sorted(absent)
    return existing


def surface_material():
    mat = bpy.data.materials.get("Eifel / Ring verge")
    if mat:
        return mat
    mat = bpy.data.materials.new("Eifel / Ring verge")
    mat.diffuse_color = (0.097, 0.13, 0.051, 1.0)
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()

    def node(kind, x, y):
        a = tree.nodes.new(kind)
        a.location = (x, y)
        return a

    def bind(v, pin):
        if isinstance(v, bpy.types.NodeSocket):
            tree.links.new(v, pin)
        elif isinstance(v, tuple):
            pin.default_value = (*v, 1.0)
        else:
            pin.default_value = v

    def mix(a, b, f, x, y, mode="MIX"):
        n = node("ShaderNodeMixRGB", x, y)
        n.blend_type = mode
        bind(f, n.inputs[0])
        bind(a, n.inputs[1])
        bind(b, n.inputs[2])
        return n.outputs[0]

    position = node("ShaderNodeNewGeometry", -2150, 400).outputs["Position"]

    def tile(name, scale, y):
        scale_node = node("ShaderNodeVectorMath", -1890, y)
        scale_node.operation = "SCALE"
        bind(position, scale_node.inputs[0])
        bind(scale, scale_node.inputs["Scale"])
        n = node("ShaderNodeTexImage", -1660, y)
        n.image = bpy.data.images[name]
        n.extension = "REPEAT"
        n.projection = "FLAT"
        bind(scale_node.outputs[0], n.inputs["Vector"])
        return n.outputs[0]

    grass = tile("aerial_grass_rock_Diffuse.jpg", 0.147, 850)
    path = tile("grass_path_2_Diffuse.jpg", 0.253, 420)
    soil = tile("humus.webp", 0.193, -34)
    pebbles = tile("gravelly_sand_Diffuse.jpg", 0.422, -1070)
    control = node("ShaderNodeAttribute", -1580, -510)
    control.attribute_name = "ringPaint"
    shade = node("ShaderNodeAttribute", -1570, -816)
    shade.attribute_name = "ringTint"
    bands = node("ShaderNodeSeparateColor", -1200, -540)
    bind(control.outputs["Color"], bands.inputs[0])
    # On road panels these attributes are absent (zero) and only the shared
    # world-space grass/earth blend is used, without a separate UV seam.
    leaf = mix(grass, (0.54, 0.71, 0.59), 1.0, -1260, 846, "MULTIPLY")
    sod = mix(leaf, (0.094, 0.112, 0.045), 0.61, -990, 760)
    verge = mix(sod, path, 0.168, -780, 620)
    meadow = mix(verge, shade.outputs["Color"], 0.57, -510, 504)
    humus = mix(soil, (0.68, 0.65, 0.61), 1.0, -1040, -30, "MULTIPLY")
    wood = mix(meadow, humus, bands.outputs[1], -284, 371)
    grit = mix(path, pebbles, 0.68, -863, -196)
    gravel = mix(grit, shade.outputs["Color"], 0.42, -580, -72)
    mineral = mix(wood, gravel, bands.outputs[2], -48, 234)
    color = mix(verge, mineral, bands.outputs[0], 166, 519)
    b = node("ShaderNodeBump", -112, -276)
    b.inputs["Strength"].default_value = 0.32
    b.inputs["Distance"].default_value = 0.037
    raised = mix(soil, pebbles, bands.outputs[2], -460, -342)
    bind(raised, b.inputs["Height"])
    bs = node("ShaderNodeBsdfPrincipled", 445, 462)
    bind(color, bs.inputs["Base Color"])
    bind(b.outputs[0], bs.inputs["Normal"])
    bs.inputs["Roughness"].default_value = 0.925
    bs.inputs["Specular IOR Level"].default_value = 0.186
    out = node("ShaderNodeOutputMaterial", 800, 428)
    bind(bs.outputs[0], out.inputs["Surface"])
    return mat


def terrain(where, mat):
    name = "Eifel / DGM1 surveyed ground"
    mesh = bpy.data.meshes.new(name)
    with np.load(CACHE / "terrain.npz") as data:
        v = data["v"]
        f = data["f"]
        mesh.vertices.add(len(v))
        put(mesh.vertices, "co", v)
        mesh.loops.add(f.size)
        mesh.polygons.add(len(f))
        put(mesh.loops, "vertex_index", f, "i")
        put(mesh.polygons, "loop_start", np.arange(len(f)) * 3, "i")
        put(mesh.polygons, "use_smooth", np.ones(len(f)), bool)
        for key, field in [("paint", "ringPaint"), ("tint", "ringTint")]:
            a = mesh.color_attributes.new(name=field, domain="POINT", type="FLOAT_COLOR")
            color = np.ones((len(v), 4), "f")
            val = data[key].astype("f") / 255.0
            color[:, : val.shape[1]] = val if key == "paint" else val * val
            put(a.data, "color", color)
    mesh.materials.append(mat)
    mesh.update(calc_edges=True)
    ob = bpy.data.objects.new(name, mesh)
    where.objects.link(ob)
    ob["Survey"] = "© GeoBasis-DE / LVermGeoRP 2026, dl-de/by-2-0, www.lvermgeo.rlp.de [Daten bearbeitet]"
    return ob


def specimen(where, model, points, scales, angles, colors, limit, rng, view_fraction, canopy=False, taper=0):
    if not len(points):
        return
    name = "Eifel / " + model.name[9:] + " • " + format(len(points), ",")
    mesh = bpy.data.meshes.new(name)
    mesh.vertices.add(len(points))
    put(mesh.vertices, "co", points)
    for key, source in [("orientation", angles), ("size", scales), ("variation", colors)]:
        attribute = mesh.attributes.new(key, "FLOAT_VECTOR", "POINT")
        put(attribute.data, "vector", source)
    visible = mesh.attributes.new("viewport_set", "BOOLEAN", "POINT")
    put(visible.data, "value", rng.random(len(points)) < view_fraction, bool)
    mesh.update()
    ob = bpy.data.objects.new(name, mesh)
    where.objects.link(ob)
    ob["Population"] = len(points)
    # Keep the same marker convention as Karussell so existing geometry
    # validation can inspect every placement even when culled for the view.
    tree = bpy.data.node_groups.new(name, "GeometryNodeTree")
    for side in ("INPUT", "OUTPUT"):
        tree.interface.new_socket(name="Geometry", in_out=side, socket_type="NodeSocketGeometry")

    def node(kind, x, y):
        n = tree.nodes.new(kind)
        n.location = x, y
        return n

    connect = tree.links.new
    source = node("NodeGroupInput", -860, 390)
    dest = node("NodeGroupOutput", 496, 320)
    proto = node("GeometryNodeObjectInfo", -850, 4)
    proto.inputs["Object"].default_value = model
    emit = node("GeometryNodeInstanceOnPoints", 219, 324)
    connect(source.outputs[0], emit.inputs["Points"])
    connect(proto.outputs["Geometry"], emit.inputs["Instance"])
    connect(emit.outputs["Instances"], dest.inputs[0])
    for j, key in enumerate(("orientation", "size")):
        field = node("GeometryNodeInputNamedAttribute", -807, -260 - j * 222)
        field.data_type = "FLOAT_VECTOR"
        field.inputs["Name"].default_value = key
        if j:
            connect(field.outputs[0], emit.inputs["Scale"])
        else:
            convert = node("FunctionNodeEulerToRotation", -410, -210)
            connect(field.outputs[0], convert.inputs[0])
            connect(convert.outputs[0], emit.inputs["Rotation"])
    view = node("GeometryNodeIsViewport", -618, 797)
    flag = node("GeometryNodeInputNamedAttribute", -450, 672)
    flag.data_type = "BOOLEAN"
    flag.inputs["Name"].default_value = "viewport_set"
    switch = node("GeometryNodeSwitch", -20, 713)
    switch.input_type = "BOOLEAN"
    connect(view.outputs[0], switch.inputs[0])
    connect(flag.outputs[0], switch.inputs["True"])
    if limit:
        camera = node("GeometryNodeInputActiveCamera", -1453, 1125)
        info = node("GeometryNodeObjectInfo", -1203, 1137)
        position = node("GeometryNodeInputPosition", -1193, 843)
        distance = node("ShaderNodeVectorMath", -899, 1107)
        distance.operation = "DISTANCE"
        compare = node("FunctionNodeCompare", -559, 1085)
        compare.data_type = "FLOAT"
        compare.operation = "LESS_THAN"
        connect(camera.outputs[0], info.inputs["Object"])
        connect(info.outputs["Location"], distance.inputs[0])
        connect(position.outputs[0], distance.inputs[1])
        connect(distance.outputs["Value"], compare.inputs["A"])
        compare.inputs["B"].default_value = limit
        select = compare.outputs[0]
        if taper:
            # 仅对很小的地被细节收拢尺寸，避免在前进时看到整圈草丛突然出现。
            fade = node("ShaderNodeMapRange", -599, 429)
            fade.interpolation_type = "SMOOTHERSTEP"
            fade.inputs["From Min"].default_value = max(0, limit - taper)
            fade.inputs["From Max"].default_value = limit
            fade.inputs["To Min"].default_value = 1
            fade.inputs["To Max"].default_value = 0
            connect(distance.outputs["Value"], fade.inputs[0])
            amount = node("GeometryNodeSwitch", -316, 449)
            amount.input_type = "FLOAT"
            amount.inputs["True"].default_value = 1
            connect(view.outputs[0], amount.inputs["Switch"])
            connect(fade.outputs[0], amount.inputs["False"])
            size = node("ShaderNodeVectorMath", -18, -249)
            size.operation = "SCALE"
            connect(emit.inputs["Scale"].links[0].from_socket, size.inputs[0])
            connect(amount.outputs[0], size.inputs["Scale"])
            connect(size.outputs[0], emit.inputs["Scale"])
        if canopy:
            # The orthographic circuit overview is kilometres above the
            # render distance. Only trees are needed at this ground scale.
            split = node("ShaderNodeSeparateXYZ", -927, 1440)
            high = node("FunctionNodeCompare", -602, 1470)
            high.data_type = "FLOAT"
            high.operation = "GREATER_THAN"
            high.inputs["B"].default_value = 6000.0
            high.label = "Full canopy for aerial views"
            union = node("FunctionNodeBooleanMath", -304, 1160)
            union.operation = "OR"
            connect(info.outputs["Location"], split.inputs[0])
            connect(split.outputs["Z"], high.inputs["A"])
            connect(high.outputs[0], union.inputs[0])
            connect(compare.outputs[0], union.inputs[1])
            select = union.outputs[0]
        connect(select, switch.inputs["False"])
    else:
        switch.inputs["False"].default_value = True
    connect(switch.outputs[0], emit.inputs["Selection"])
    ob.modifiers.new("Current camera / linked plant geometry", "NODES").node_group = tree


def clip_open_ends(scene, discard):
    """Remove only old point markers overlapping the newly joined road."""
    if not len(discard):
        return 0
    import bmesh

    removed = 0
    for ob in scene.objects:
        if not ob.get("Population") or not ob.name.startswith("Scrub • "):
            continue
        v = np.empty((len(ob.data.vertices), 3), "f")
        ob.data.vertices.foreach_get("co", v.ravel())
        world = v[:, :2] + np.array(ob.matrix_world.translation)[:2]
        # Game roots use 1/8 metre coordinates. The maximum shift per
        # axis from the original continuous ENU sample is 6.75 cm.
        remove = np.any(np.max(np.abs(world[:, None] - discard[None]), axis=2) < 0.072, axis=1)
        indices = np.flatnonzero(remove)
        if len(indices):
            bm = bmesh.new()
            bm.from_mesh(ob.data)
            bm.verts.ensure_lookup_table()
            bmesh.ops.delete(bm, geom=[bm.verts[int(k)] for k in indices], context="VERTS")
            bm.to_mesh(ob.data)
            bm.free()
            ob.data.update()
            ob["Population"] = len(ob.data.vertices)
            removed += len(indices)
    return removed


def apply(scene):
    """Append to the current metric scene. Returns the terrain object."""
    found = next((obj for obj in scene.objects if obj.name == "Eifel / DGM1 surveyed ground"), None)
    if found:
        return found
    if not (CACHE / "vegetation.npz").is_file():
        raise FileNotFoundError("Run landscape.data() with the project Python before Blender.")
    keep = any(o.get("Population") and o.name.startswith("Fine fescue") for o in scene.objects)
    models = library(scene)
    collection = group(scene.collection, "12   /   Eifel terrain and woodland")
    floor = terrain(collection, surface_material())
    crown = group(collection, "LiDAR / disjoint crown peaks")
    edge = group(collection, "Laser returns / undergrowth")
    meadow = group(collection, "Terrain / mown shoulders")
    rng = np.random.default_rng(3195)
    with np.load(CACHE / "vegetation.npz") as raw:
        data = dict(raw)
    if keep and "retired" in data:
        scene["Eifel / Retired shrubs at new joins"] = clip_open_ends(scene, data["retired"])
    trees = data["trees"].astype("f")
    mask = ~data["old"] if keep else np.ones(len(trees), bool)
    canopy = {
        0: "tree_small_02_LOD1",
        1: "island_tree_02_LOD1",
        2: "tree_small_02_LOD1",
        8: "fir_tree_01_a_LOD2",
        9: "fir_tree_01_b_LOD2",
        10: "fir_tree_01_c_LOD2",
        12: "Scrub • evergreen",
        13: "Scrub • golden",
        14: "Scrub • willow",
        16: "Fern 1",
        17: "Fern 2",
        18: "Fern 3",
        19: "Fern 4",
    }
    distant = {
        0: "Hinterland Laurel • fork",
        1: "Hinterland Laurel • hillside",
        2: "Hinterland Laurel • river",
        8: "Hinterland Pine • spire",
        9: "Hinterland Pine • ridge",
        10: "Hinterland Pine • broken skirt",
    }
    props = []
    for code, key in canopy.items():
        which = mask & (trees[:, 6] == code)
        if code in distant:
            far = data["offset"] > 85
            props.append((distant[code], which & far, crown, 1700.0, 0.09))
            which &= ~far
        props.append(
            (
                key,
                which,
                crown if code < 12 else edge,
                1300.0 if code < 12 else 465.0 if code < 16 else 118.0,
                0.24 if code < 12 else 0.055,
            )
        )
    for key, selected, where, limit, ratio in props:
        if not np.any(selected):
            continue
        rows = trees[selected]
        p = rows[:, [0, 2, 1]] * [0.125, -0.125, 0.01]
        model = models[key]
        bbox = np.asarray(model.bound_box)
        z = rows[:, 4] * 0.002
        w = rows[:, 3] * 0.002 / np.mean(np.ptp(bbox[:, :2], axis=0))
        scale = np.c_[w, w, z / max(0.01, bbox[:, 2].max())]
        p[:, 2] -= np.minimum(0.12, z * 0.048)
        angles = np.c_[np.zeros((len(rows), 2)), rows[:, 5] * 0.0001]
        warm, cool, lum = (data["chroma"][selected].astype("f").T - 128) / 127.0
        color = np.c_[1.0 + 0.23 * warm, 0.987 + 0.026 * warm, 1.063 + 0.25 * cool]
        color *= (0.95 + 0.19 * lum[:, None]) * rng.uniform(0.91, 1.125, (len(rows), 1))
        specimen(where, model, p, scale, angles, color, limit, rng, ratio, canopy=where == crown)

    grass = data["lawn"].astype("f")
    pitch = data["turf"].astype("f")
    grass_index = np.arange(len(grass))

    def patches(key, indices, ratio=1.0):
        if not len(indices):
            return
        rows = grass[indices]
        info = pitch[indices]
        p = rows[:, [0, 2, 1]] * [0.125, -0.125, 0.01]
        p[:, 2] += (info[:, 2] - 128) * 0.00005 - 0.005
        model = models[key]
        bbox = np.asarray(model.bound_box)
        w = rows[:, 3] * 0.002 * ratio / np.mean(np.ptp(bbox[:, :2], axis=0))
        h = rows[:, 4] * 0.00167 / max(0.01, bbox[:, 2].max())
        scale = np.c_[w, w, h]
        yaw = rows[:, 5] * 0.0001
        c, s = np.cos(yaw), np.sin(yaw)
        dx, dy = ((info[:, :2] - 128) / [150.0, -150.0]).T
        along, across = dx * c + dy * s, dy * c - dx * s
        angles = np.c_[np.arctan(across / np.hypot(1, along)), -np.arctan(along), yaw]
        color = rng.uniform(0.81, 1.21, (len(p), 1)) * [0.95, 0.97, 0.86] * (1.0 - info[:, 3:4] * 0.001)
        specimen(meadow, model, p, scale, angles, color, 185.0, rng, 0.018)

    for i in range(4):
        patches("Fine fescue " + str(i + 1), grass_index[i::4])
    for i, k in enumerate("abc"):
        patches(
            "grass_bermuda_01_seedling_" + k, grass_index[(grass[:, 6] == 21) & (grass_index % 3 == i)], 0.37
        )
    for j, k in enumerate(["Leaves", "Wood", "Sorrel", "Straw", "Bloom"]):
        selector = (pitch[:, 3] > 119) if j < 3 else (pitch[:, 3] < 130)
        patches(
            k, grass_index[selector & (grass_index % (39 if j < 4 else 157) == j)], 0.36 if j < 4 else 0.169
        )
    scene["Eifel / Surveyed crowns"] = int(mask.sum())
    scene["Eifel / Grass patches"] = len(grass)
    return floor
