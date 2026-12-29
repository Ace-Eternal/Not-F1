"""Refine the packed Karussell-HD woodland in memory before the photographic pass.

No external libraries or image files are linked. The instancer point sets retain
their survey coordinates and the existing population/clearance checks still work.
"""

import bpy
import numpy as np


def _positions(mesh):
    points = np.empty((len(mesh.vertices), 3), "f")
    mesh.vertices.foreach_get("co", points.ravel())
    return points


def _attribute(mesh, name, fn):
    attr = mesh.attributes[name].data
    values = np.empty((len(attr), 3), "f")
    attr.foreach_get("vector", values.ravel())
    attr.foreach_set("vector", np.ascontiguousarray(fn(values), dtype="f").ravel())
    mesh.update()


def _sward(obj, rng):
    # Retain the stem origins of every blade. A mown leaf bows low, changes
    # width along its length and often has a torn or folded tip.
    me = obj.data
    coords = _positions(me)
    blade = coords.reshape(-1, 3, 2, 3)
    root = blade[:, 0].mean(axis=1)
    n = len(blade)
    angle = rng.uniform(0, 2 * np.pi, n)
    lean = np.c_[np.cos(angle), np.sin(angle)]
    drift = lean * rng.uniform(0.014, 0.072, (n, 1)) + [0.014, -0.001]
    dry = rng.random(n) ** 1.55
    for k, t in [(1, 0.5), (2, 1.0)]:
        mid = blade[:, k].mean(axis=1)
        side = blade[:, k] - mid[:, None]
        mid[:, :2] += drift * t**1.65
        mid[:, 2] = root[:, 2] + (mid[:, 2] - root[:, 2]) * (1.0 - 0.42 * dry * t**1.8)
        tip = 0.15 + 0.66 * dry if k == 2 else 0.87 + 0.15 * dry
        if k == 2:
            # Existing pointed tips are only 1/40th as wide as the root.
            side = (blade[:, 0] - root[:, None]) * 0.58
        side[:, :, 2] += np.array([-1, 1])[None] * rng.uniform(-0.0015, 0.0015, (n, 1))
        blade[:, k] = mid[:, None] + tip[:, None, None] * side
    me.vertices.foreach_set("co", coords.ravel())
    me.update()


def _leaf_tint(material):
    # Some of the imported leaf shaders use a group rather than a top-level
    # Principled node. Insert colour modulation before their scattering model.
    if not material or not material.node_tree:
        return
    tree = material.node_tree
    knots = tree.nodes
    if knots.get("Eifel • sunlit and shaded leaves"):
        return
    image = next(
        (n for n in knots if n.type == "TEX_IMAGE" and n.image and "_diff" in n.image.name.lower()), None
    )
    if not image or not image.outputs["Color"].is_linked:
        return
    links = [link.to_socket for link in image.outputs["Color"].links]
    tint = knots.new("ShaderNodeAttribute")
    tint.attribute_type = "INSTANCER"
    tint.attribute_name = "variation"
    tint.location = image.location.x, image.location.y + 330
    blend = knots.new("ShaderNodeMixRGB")
    blend.name = blend.label = "Eifel • sunlit and shaded leaves"
    blend.blend_type = "MULTIPLY"
    blend.inputs[0].default_value = 0.64
    blend.location = image.location.x + 360, image.location.y + 340
    tree.links.new(image.outputs["Color"], blend.inputs[1])
    tree.links.new(tint.outputs["Color"], blend.inputs[2])
    for socket in links:
        tree.links.new(blend.outputs[0], socket)


def _replace_crown(holder, prototype):
    node = next(
        node
        for node in holder.modifiers[0].node_group.nodes
        if node.bl_idname == "GeometryNodeObjectInfo"
    )
    source = node.inputs["Object"]
    old = source.default_value

    # Match the max radius around the actual root and surveyed crown height.
    # This conservative envelope also handles the asymmetric island tree.
    def envelope(model):
        p = _positions(model.data)
        return np.array([np.linalg.norm(p[:, :2], axis=1).max()] * 2 + [p[:, 2].max()])

    ratio = envelope(old) / envelope(prototype)
    _attribute(holder.data, "size", lambda a: a * ratio)
    source.default_value = prototype


def apply(scene):
    if scene.get("Eifel photographic understory"):
        return
    rng = np.random.default_rng(557281)
    for i in range(1, 5):
        _sward(bpy.data.objects[f"Source / Fine fescue {i}"], rng)
    for name in (
        "island_tree_02_leaves",
        "tree_small_02_leaves",
        "shrub_03",
        "grass_medium_01",
        "grass_bermuda_01",
    ):
        _leaf_tint(bpy.data.materials.get(name))

    # Use the same packed 3D Poly Haven specimens for the second row of the
    # woodland, keeping the lower-poly models only on the distant hillsides.
    firs = [bpy.data.objects[f"Source / fir_tree_01_{key}_LOD2"] for key in "abc"]
    broad = [bpy.data.objects[f"Source / {key}_LOD1"] for key in ("tree_small_02", "island_tree_02")]
    pines = leaves = grass = 0
    for ob in sorted(scene.objects, key=lambda item: item.name):
        if not ob.get("Population"):
            continue
        name = ob.name
        mesh = ob.data
        if name.startswith("Pine • "):
            _replace_crown(ob, firs[pines % 3])
            pines += 1
        elif name.startswith("Laurel • "):
            _replace_crown(ob, broad[leaves % 2])
            leaves += 1
        elif name.startswith("Fine fescue"):
            xy = _positions(mesh)[:, :2]
            x, y = xy.T
            streak = (
                0.5
                + 0.25 * np.sin(0.68 * x + 0.23 * y)
                + 0.18 * np.cos(1.83 * x - 0.87 * y)
                + 0.07 * np.sin(3.32 * y - 0.51 * x)
            )
            n = len(x)
            sizes = np.c_[
                1.035 + 0.08 * streak,
                1.025 + 0.085 * streak,
                rng.uniform(0.83, 1.16, n) * (0.72 + 0.45 * streak),
            ]
            _attribute(mesh, "size", lambda a, d=sizes: a * d)
            color = np.c_[1.02 + 0.24 * streak, 1.05 + 0.06 * streak, 1.32 - 0.10 * streak]
            _attribute(mesh, "variation", lambda a, d=color: a * d)
            grass += n
        elif name.startswith("shrub_03"):
            _attribute(mesh, "size", lambda a: a * [0.97, 0.97, 0.75])
            _attribute(mesh, "variation", lambda a: a * [0.83, 0.93, 0.94])
        elif name.startswith("Scrub • "):
            _attribute(mesh, "variation", lambda a: a * [0.89, 0.91, 1.04])
        elif name.startswith("fir_tree_01"):
            _attribute(mesh, "variation", lambda a: a * [1.01, 1.08, 1.15])
    scene["Eifel photographic understory"] = (
        f"{pines + leaves} layered crown groups; {grass} bent turf patches"
    )
    bpy.context.view_layer.update()
