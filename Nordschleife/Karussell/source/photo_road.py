"""Install measured and CC0 scan-based road materials into the loaded Karussell scene.

Use apply(bpy.context.scene) after loading the HD scene. All additional geometry
is visual. The measured ribbon, its contact stations and wheel heights are kept.
"""

from pathlib import Path

import bpy
import numpy as np
from studio import (
    bump,
    channels,
    geo,
    make,
    mix,
    mult,
    op,
    plug,
    remap,
    scaled,
    shader,
    tidy,
    tint,
    uvmap,
)

ROOT = Path(__file__).resolve().parents[1]
SCAN = ROOT / "work" / "photographic" / "surface"


def photo(t, name, uv, mode="REPEAT"):
    im = bpy.data.images.get(name)
    if im is None:
        im = bpy.data.images.load(str(SCAN / name), check_existing=True)
    if name != "asphalt.webp":
        im.colorspace_settings.name = "Non-Color"
    node = make(t, "ShaderNodeTexImage")
    node.image = im
    node.extension = mode
    plug(t, uv, node.inputs[0])
    return node.outputs[0]


def attribute(t, name):
    n = make(t, "ShaderNodeAttribute")
    n.attribute_name = name
    return n.outputs["Fac"]


def basis(t, rough, strength):
    rgba = make(t, "ShaderNodeCombineColor")
    plug(t, rough[0], rgba.inputs[0])
    plug(t, rough[1], rgba.inputs[1])
    rgba.inputs[2].default_value = 1.0
    n = make(t, "ShaderNodeNormalMap")
    n.uv_map = "Metres"
    plug(t, strength, n.inputs["Strength"])
    plug(t, rgba.outputs[0], n.inputs["Color"])
    return n.outputs[0]


def rotated(t, uv, angle, size):
    n = make(t, "ShaderNodeVectorRotate")
    n.rotation_type = "Z_AXIS"
    n.inputs["Angle"].default_value = angle
    plug(t, uv, n.inputs["Vector"])
    return scaled(t, n.outputs[0], size)


def asphalt_layer(material, key):
    """Rebuild the material in place so existing assignments and editing names remain usable."""
    t = material.node_tree
    t.nodes.clear()
    bs = make(t, "ShaderNodeBsdfPrincipled")
    out = make(t, "ShaderNodeOutputMaterial")
    plug(t, bs.outputs[0], out.inputs["Surface"])
    bs.inputs["Specular IOR Level"].default_value = 0.246 if key == "slab" else 0.275

    def m(a, b):
        return op(t, "MULTIPLY", a, b)

    def plus(a, *terms):
        for term in terms:
            a = op(t, "ADD", a, term)
        return a

    def delta(a, b):
        return op(t, "SUBTRACT", a, b)

    def dist(a, b):
        return op(t, "ABSOLUTE", delta(a, b), 0)

    def minimum(a, b):
        return op(t, "MINIMUM", a, b)

    def sat(a):
        return remap(t, a, 0, 1, 0, 1)

    def change(a, b, rate):
        return plus(a, m(delta(b, a), rate))

    def gain(dye, *weights):
        for q in weights:
            dye = mult(t, dye, q)
        return dye

    metre = uvmap(t, "Metres")
    uv = scaled(t, metre, 0.5)
    exposure = uvmap(t, "Exposure")
    stripe = uvmap(t, "Scuffs")
    face = tint(t)
    stone = photo(t, "stone.png", uv)
    source = channels(t, stone)
    grain, cement, void = source
    worn, stain, fissure = channels(t, photo(t, "stone.png", rotated(t, metre, 0.572, 0.173)))
    rel = channels(t, photo(t, "stoneNR.png", uv))
    wide, edge, oxide = channels(t, photo(t, "lane.png", exposure, "EXTEND"))
    track, veil, soil = channels(t, photo(t, "traffic.png", exposure, "EXTEND"))
    ink, yellow, wear = channels(t, photo(t, "paint.png", stripe, "CLIP"))
    crack, repair, spall = channels(t, photo(t, "patina.png", stripe, "CLIP"))
    element = attribute(t, "Road column")
    street = attribute(t, "Station m")
    # The exposed stone and slab are differently aged. Avoid a repeating second
    # stain layer by matching its depth to the 506 m non-tiling exposure field.
    age = sat(plus(soil, m(0.31, delta(worn, 0.49))))
    stain_amt = delta(veil, 0.52)
    flow = delta(wide, 0.49)
    grit = delta(grain, 0.475)
    paste = delta(cement, 0.565)
    wearpath = plus(m(1.17, track), m(0.93, wear))
    burnish = remap(t, plus(track, m(0.54, wear)), 0.066, 0.64, 0, 1)
    pits = remap(t, plus(void, m(0.21, delta(0.52, cement))), 0.04, 0.79, 0, 1)
    quartz = remap(t, grain, 0.68, 0.96, 0, 1)
    fault = m(remap(t, fissure, 0.072, 0.49, 0, 1), remap(t, age, 0.14, 0.83, 0, 1))
    tone = remap(
        t,
        plus(0.99, m(0.69, flow), m(0.47, stain_amt), m(0.14, delta(stain, 0.55))),
        0.57,
        1.42,
        0.57,
        1.42,
    )

    if key in ("tarmac", "stripe"):
        asphalt = scaled(t, metre, 0.487)
        base = photo(t, "asphalt.webp", asphalt)
        grey = make(t, "ShaderNodeRGBToBW")
        plug(t, base, grey.inputs[0])
        coat = channels(t, photo(t, "asphaltNR.webp", asphalt))
        fine = remap(t, grey.outputs[0], 0, 0.054, -0.31, 0.82)
        binder = remap(
            t, plus(0.973, m(0.51, fine), m(0.215, grit), m(0.115, paste)), 0.27, 2.13, 0.27, 2.13
        )
        col = gain((0.064, 0.065, 0.068), tone, binder, face)
        dirt = m(plus(0.09, m(0.48, soil), m(0.22, delta(worn, 0.5))), edge)
        powder = gain((0.12, 0.112, 0.098), plus(0.37, grain))
        col = mix(t, col, powder, dirt)
        col = mix(t, col, (0.265, 0.229, 0.165), m(quartz, m(0.12, plus(0.23, soil))))
        rough = plus(remap(t, coat[2], 0.745, 0.908, 0.52, 0.71), m(0.10, delta(rel[2], 0.765)))
        norm = basis(t, coat, m(0.43, delta(1, m(0.42, burnish))))
        depth = plus(m(0.14, fine), m(0.085, grit))
        if key == "stripe":
            rim = minimum(dist(element, 13), dist(element, 110))
            flake = plus(void, m(0.75, fissure), m(-0.43, grit), m(0.35, stain_amt))
            feather = remap(t, plus(rim, m(0.235, flake), m(0.099, soil)), 0.65, 1.04, 0, 1)
            rub = remap(t, plus(flake, m(0.29, oxide), m(0.09, wearpath)), 0.35, 0.74, 0, 1)
            coverage = sat(plus(1, m(-0.93, feather), m(-0.79, rub)))
            white = gain(
                (0.643, 0.626, 0.553),
                plus(1, m(0.74, paste), m(0.31, grit)),
                plus(0.97, m(0.25, stain_amt)),
            )
            col = mix(t, col, white, coverage)
            rough = change(rough, plus(0.668, m(0.11, paste)), coverage)
            depth = plus(depth, m(0.76, coverage))
    elif key == "slab":
        old = sat(
            plus(
                remap(t, channels(t, face)[0], 0.81, 1.14, 0.975, 0.055),
                m(0.22, stain_amt),
                m(0.038, grit),
            )
        )
        # Traffic wears the cement paste into a shallow satin finish.
        # Keep aggregate in the broken shoulders, where the seal is gone.
        limit = minimum(dist(element, 22), dist(element, 54))
        boundary = remap(t, limit, 0.12, 1.85, 1.0, 0.0)
        joint = remap(t, attribute(t, "Joint distance"), 0.018, 0.084, 1.0, 0.0)
        margin = sat(plus(boundary, joint, m(0.57, spall)))
        finish = plus(0.99, m(-0.41, burnish), m(1.3, margin))
        ref = plus(
            1,
            m(
                finish,
                change(plus(m(0.31, paste), m(0.12, grit)), plus(m(0.42, grit), m(0.195, paste)), old),
            ),
        )
        variation = plus(1, m(0.48, flow), m(0.37, stain_amt), m(0.14, delta(worn, 0.49)))
        col = mix(t, (0.32, 0.305, 0.28), (0.163, 0.161, 0.157), old)
        col = gain(
            col, remap(t, ref, 0.205, 2.17, 0.205, 2.17), remap(t, variation, 0.58, 1.38, 0.58, 1.38)
        )
        col = mix(t, col, (0.46, 0.426, 0.366), m(0.041, m(quartz, old)))
        col = mult(t, col, (0.89, 0.875, 0.84), m(pits, finish))
        rough = plus(
            0.535, m(0.29, delta(rel[2], 0.755)), m(0.036, old), m(0.04, stain_amt), m(0.11, margin)
        )
        norm = basis(t, rel, m(plus(0.105, m(0.092, old)), finish))
        depth = m(finish, plus(m(plus(0.105, m(0.15, old)), plus(grit, m(0.53, paste))), m(-0.26, pits)))
        fault = m(fault, plus(0.38, m(0.22, old), m(0.33, margin)))
    elif key == "kerb":
        chips = plus(
            m(0.43, oxide),
            m(0.91, void),
            m(0.43, soil),
            m(0.46, fissure),
            m(-0.32, grit),
            m(0.092, wearpath),
        )
        lacquer = remap(t, chips, 0.38, 0.75, 1, 0)
        bed = gain(
            (0.201, 0.184, 0.151), remap(t, plus(1, m(1.41, grit), m(0.4, paste)), 0.32, 1.90, 0.32, 1.9)
        )
        painted = gain((0.322, 0.3, 0.269), face, plus(1, m(0.85, paste), m(0.28, grit)))
        col = gain(mix(t, bed, painted, lacquer), tone, delta(1, m(0.21, edge)))
        rough = plus(change(0.839, 0.58, lacquer), m(0.19, delta(rel[2], 0.76)))
        depth = plus(m(1.1, grit), m(0.81, lacquer))
        norm = basis(t, rel, delta(1.02, m(0.30, lacquer)))
    elif key == "gutter":
        col = gain(
            (0.16, 0.152, 0.139),
            face,
            remap(t, plus(1, m(1.74, grit), m(0.68, paste)), 0.21, 2.02, 0.21, 2.02),
            tone,
        )
        rough = plus(0.82, m(0.27, delta(rel[2], 0.76)))
        norm = basis(t, rel, 0.916)
        depth = m(1.24, grit)
    else:
        raise ValueError(key)

    if key in ("slab", "tarmac"):
        col = mult(t, col, (0.456, 0.469, 0.493), repair)
        col = mult(t, col, (0.19, 0.194, 0.196), crack)
        col = mix(t, col, gain((0.387, 0.35, 0.294), plus(0.63, m(0.83, grain))), m(0.57, spall))
        rough = plus(rough, m(-0.172, crack), m(-0.104, repair), m(0.074, spall))
        depth = plus(depth, m(-2.2, crack), m(0.45, repair), m(-1.46, spall))
        if key == "tarmac":
            film = sat(plus(1.01, m(-0.34, void), m(-0.58, soil), m(-0.32, pits), m(0.24, paste)))
            paint = gain((0.61, 0.596, 0.553), plus(1, m(0.62, grit), m(0.51, paste)))
            col = mix(t, col, paint, m(ink, film))
            col = mix(t, col, (0.652, 0.412, 0.058), m(yellow, film))
            depth = plus(depth, m(0.28, ink))
        # Keep the lip in the original contact profile. Its broken mortar and
        # the contact-dark band straddle both adjoining material assignments.
        bound = minimum(dist(element, 22), dist(element, 54))
        core = m(remap(t, street, 203.3, 204.1, 0, 1), remap(t, street, 344.2, 344.9, 1, 0))
        span = plus(0.43, m(0.64, fissure), m(0.58, void))
        lip = m(core, delta(1, sat(op(t, "DIVIDE", delta(bound, 0.03), span))))
        rim = sat(plus(0.21, m(0.72, void), m(0.23, stain)))
        col = gain(col, delta(1, m(lip, plus(0.27, m(0.55, rim)))))
        depth = plus(depth, m(-2.4, lip))

    if key == "slab":
        distance = attribute(t, "Joint distance")
        fray = plus(m(0.38, fissure), m(0.51, void), m(0.23, cement), m(0.22, spall))
        edgewidth = plus(0.012, m(0.053, fray))
        damage = delta(1, sat(op(t, "DIVIDE", delta(distance, 0.009), edgewidth)))
        chip = gain((0.061, 0.051, 0.041), plus(0.53, grain))
        col = mix(t, col, chip, m(0.83, damage))
        depth = plus(depth, m(-2.8, damage))
        rough = plus(rough, m(0.073, damage))
    col = gain(col, delta(1, m(0.41, fault)))
    depth = plus(depth, m(-1.5, fault))
    rubber = sat(plus(m(0.78, wear), m(0.53, track)))
    falloff = minimum(0.71, m(rubber, delta(0.91, m(0.23, quartz))))
    col = gain(col, delta(1, falloff))
    col = mix(t, col, gain((0.19, 0.15, 0.101), plus(0.24, grain)), m(0.14, m(soil, edge)))
    rough = plus(rough, m(-0.087, burnish), m(-0.044, wear), m(0.076, fault))
    rough = remap(t, rough, 0.394, 0.91, 0.394, 0.91)
    plug(t, col, bs.inputs["Base Color"])
    plug(t, rough, bs.inputs["Roughness"])
    plug(t, bump(t, depth, 0.48, 0.001, norm), bs.inputs["Normal"])
    tidy(t)


def apply(scene):
    road = next(o for o in scene.objects if o.type == "MESH" and o.name.startswith("Karussell  /"))
    mesh = road.data
    n, k = road["shape"]
    if k != 123 or len(mesh.vertices) != n * k:
        raise ValueError("Unsupported Karussell road grid")
    col = mesh.attributes.get("Road column") or mesh.attributes.new("Road column", "FLOAT", "POINT")
    col.data.foreach_set("value", np.tile(np.arange(k, dtype="f"), n))
    for tag, i in [("tarmac", 0), ("slab", 1), ("kerb", 2), ("gutter", 3), ("stripe", 5)]:
        asphalt_layer(mesh.materials[i], tag)
    granules(road)
    for name in ("stone.png", "stoneNR.png", "traffic.png"):
        img = bpy.data.images[name]
        if not img.packed_file:
            img.pack()
    road["Photo finish"] = "CC0 mineral scans • station-space tyre polish, grime and worn edges"
    print("[Surface]", n * k, "survey vertices unchanged; five materials rebuilt", flush=True)


def granules(road):
    """Loose pieces are attached to individual sample triangles, in metres.

    The actual contact mesh stays unmodified. Discontinuous pockets of small
    silicates gather outside the stripe and around casting edges. Rubber torn
    from tyres collects farther out on the little-used bypass lane.
    """
    where = road.users_collection[0]
    name = "Surface deposits • quartz, fractured lip and rubber"
    if name in where.objects:
        return
    me = road.data
    n, k = road["shape"]
    co = np.empty((n, k, 3), dtype="f")
    ref = np.empty((n, k), dtype="f")
    me.vertices.foreach_get("co", co.ravel())
    me.attributes["Station m"].data.foreach_get("value", ref.ravel())
    s = ref[:, 0]
    rng = np.random.default_rng(524734)
    # Distribute grains in narrow windrows. Select centres first, then let
    # individual granules settle against the edge or on the lower side.
    count = 19200
    categories = rng.choice(6, count, p=[0.183, 0.109, 0.18, 0.293, 0.17, 0.065])
    nip = np.load(ROOT / "work" / "pavement.npz")["joints"]
    early = (categories == 0) | (categories == 1) | (categories == 2) | (categories == 5)
    clusters = rng.uniform(208, 340, 193)
    anchors = rng.choice(clusters, count)
    t = np.where(
        early,
        np.where(
            rng.random(count) < 0.55, anchors + rng.normal(0, 0.42, count), rng.uniform(206, 342, count)
        ),
        rng.uniform(13, 513, count),
    )
    fragile = categories == 0
    side = np.where(rng.random(count) < 0.5, 1, -1)
    t[fragile] = (rng.choice(nip, count) + side * (0.011 + 0.041 * rng.random(count) ** 2.1))[fragile]
    t = np.clip(t, 11, 515)
    bypass = categories == 1
    seam = categories == 2
    gutter = categories == 3
    line = categories == 4
    prism = categories == 5
    q = np.zeros(count)
    fractions = rng.random(count)
    q[fragile] = (np.where(side > 0, 53.96 - 15.95 * fractions**2.6, 22.04 + 15.95 * fractions**2.6))[
        fragile
    ]
    q[bypass] = (83 + 24.5 * fractions**0.38)[bypass]
    q[seam] = np.where(side > 0, 54.012 + 3.2 * fractions**2, 21.983 - 0.78 * fractions)[seam]
    q[gutter] = np.where(side > 0, 115.02 + 6.74 * fractions, 3.27 + 8.54 * fractions)[gutter]
    q[line] = np.where(side > 0, 110.86 + 2.31 * fractions, 12.23 - 1.81 * fractions)[line]
    q[prism] = np.where(side > 0, 54.12 + 2.5 * fractions, 14.11 + 1.92 * fractions)[prism]
    i = np.clip(np.searchsorted(s, t) - 1, 0, n - 2)
    j = np.floor(q).astype(int)
    x = ((t - s[i]) / (s[i + 1] - s[i]))[:, None]
    y = (q - j)[:, None]
    a, b, c, e = co[i, j], co[i, j + 1], co[i + 1, j + 1], co[i + 1, j]
    # Use the same diagonal as the WebGL ribbon. Every footprint subsequently
    # extends slightly into the substrate to avoid hovering at steep changes.
    B = np.where(x < y, b - a, c - e)
    T = np.where(x < y, c - b, e - a)
    origin = a + B * y + T * x

    def unit(v):
        return v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-7)

    z = unit(np.cross(B, T))
    assert z[:, 2].min() > 0.63 and np.isfinite(z).all()
    v = unit(T)
    u = unit(np.cross(v, z))
    rubber = bypass | (prism & (fractions > 0.63)) | (seam & (fractions < 0.37))
    angle = rng.uniform(-np.pi, np.pi, count) * np.where(rubber, 0.166, 1.0)
    rr = np.cos(angle)[:, None]
    ss = np.sin(angle)[:, None]
    length = 0.00098 + 0.0056 * rng.random(count) ** 2.32
    length[fragile] *= 0.43
    length[prism] *= 0.49
    length[rubber] *= 2.53
    span = length * rng.uniform(0.48, 0.987, count) * np.where(rubber, 0.307, 1)
    height = span * rng.uniform(0.31, 0.86, count) * np.where(rubber, 0.55, 1)
    size = length[:, None]
    width = span[:, None]
    major = (rr * v + ss * u) * size
    minor = (-ss * v + rr * u) * width
    h = height[:, None] * z
    # Five irregular corners, an off-centre crown, and a buried foot. The
    # neighbouring grains have different inclinations and chipped faces.
    theta = (np.arange(5) * 2 * np.pi / 5)[None, :] + rng.uniform(-0.246, 0.246, (count, 5))
    radius = rng.uniform(0.68, 1.1, (count, 5, 1))
    ring = origin[:, None, :] + radius * (
        major[:, None, :] * np.cos(theta)[:, :, None] + minor[:, None, :] * np.sin(theta)[:, :, None]
    )
    ring += rng.uniform(-0.42, 0.23, (count, 5, 1)) * h[:, None, :]
    top = (
        origin
        + h
        + major * rng.uniform(-0.27, 0.24, (count, 1))
        + minor * rng.uniform(-0.24, 0.26, (count, 1))
    )
    bottom = origin - h * 1.49
    vertices = np.concatenate((ring, top[:, None, :], bottom[:, None, :]), axis=1)
    scheme = [((j + 1) % 5, j, 5) for j in range(5)] + [(j, (j + 1) % 5, 6) for j in range(5)]
    faces = (np.arange(count)[:, None, None] * 7 + np.array(scheme)[None, :, :]).reshape(-1, 3)
    # Mixed sizes, fracture faces and mineral colours should survive a low sun.
    colors = np.array(
        [
            (0.185, 0.168, 0.139),
            (0.111, 0.099, 0.081),
            (0.32, 0.297, 0.236),
            (0.071, 0.073, 0.067),
            (0.05, 0.036, 0.022),
            (0.38, 0.36, 0.32),
        ]
    )
    color = colors[rng.choice(6, count, p=[0.22, 0.195, 0.075, 0.303, 0.164, 0.043])]
    tint = rng.uniform(0.59, 1.16, (count, 1))
    color *= tint
    color[rubber] = rng.uniform(0.004, 0.022, (rubber.sum(), 1)) * [1, 1.008, 1.02]
    color[fragile] *= 0.77
    tone = np.repeat(color, 10, axis=0) * rng.uniform(0.64, 1.13, (count * 10, 1))
    mat, nodes, bs = shader("Deposits • basalt, quartz and rolled rubber", (0.093, 0.082, 0.063), 0.812)
    pigment = nodes.nodes.new("ShaderNodeVertexColor")
    pigment.layer_name = "Tint"
    plug(nodes, pigment.outputs[0], bs.inputs["Base Color"])
    tidy(nodes)
    piece = geo(name, where, vertices, faces, [mat], smooth=False, color=tone)
    piece["Surface reference"] = (
        "Clipped against the original measured surface, no dynamics or collision change"
    )
    piece["fragments"] = int(count)
    piece["maximum_relief_mm"] = float(height.max() * 1000)
    print("[Surface] Mineral deposits", count, "peak mm", piece["maximum_relief_mm"], flush=True)
