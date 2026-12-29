"""Physically scaled paving: mineral faces, asphalt binder, paint, tyre transfer and tar."""

from studio import *


def relief(t, uv, strength, asphalt=False):
    # XY is linear tangent space. Z is reconstructed instead of reading the
    # roughness stored in the blue channel as an upward-pointing normal.
    if asphalt:
        src = tex(t, circuit / "textures/asphaltNR.webp", uv, True)
    else:
        src = tex(t, work / "mineralNR.png", uv, True)
    r, g, rough = channels(t, src)
    combine = make(t, "ShaderNodeCombineColor")
    plug(t, r, combine.inputs[0])
    plug(t, g, combine.inputs[1])
    combine.inputs[2].default_value = 1.0
    n = make(t, "ShaderNodeNormalMap")
    n.uv_map = "Metres"
    n.inputs[0].default_value = strength
    plug(t, combine.outputs[0], n.inputs[1])
    return n.outputs[0], rough


def pavement(key):
    label = {
        "blacktop": "01   Dense asphalt • rubber and aggregate",
        "mix": "02   Exposed aggregate | worn and renewed plates",
        "border": "03   Worn kerb • painted concrete",
        "gutter": "04   Cast verge • damp drainage",
        "joint": "05   Bitumen inlay",
        "line": "06   Edge paint • fragmented beads",
    }
    m, t, b = shader(label[key], (0.09, 0.093, 0.097), 0.76)
    b.inputs["Specular IOR Level"].default_value = 0.22 if key == "mix" else 0.275
    metres = uvmap(t, "Metres")
    uv = scaled(t, metres, 1.0 / 2.048)
    p = world(t)
    face = tint(t)
    density, cement, pit = channels(t, tex(t, work / "mineral.png", uv, True))
    fine = noise(t, p, 309, 2, 0.57)
    wide, edge, oxidation = channels(t, tex(t, work / "lane.png", uvmap(t, "Exposure"), True, "EXTEND"))
    leaf = op(t, "ADD", op(t, "MULTIPLY", pit, 0.69), op(t, "MULTIPLY", fine, 0.31))
    chip = op(t, "ADD", oxidation, leaf)
    if key in ("blacktop", "line", "joint"):
        scan = scaled(t, metres, 0.392)
        norm, rough = relief(t, scan, 0.85, True)
        sat = tex(t, circuit / "textures/asphalt.webp", scan)
        grey = make(t, "ShaderNodeRGBToBW")
        plug(t, sat, grey.inputs[0])
        col = mult(t, (0.062, 0.064, 0.069), remap(t, grey.outputs[0], 0.001, 0.048, 0.70, 1.72))
        col = mult(t, col, remap(t, density, 0.13, 0.86, 0.52, 1.51))
        col = mult(t, col, face)
        col = mult(t, col, remap(t, wide, 0.16, 0.84, 0.67, 1.37))
        col = mix(t, col, (0.155, 0.133, 0.102), op(t, "MULTIPLY", edge, 0.34))
        rough = remap(t, rough, 0.67, 0.97, 0.56, 0.92)
        height = op(t, "MULTIPLY", density, 0.23)
        if key == "joint":
            col = mult(t, (0.018, 0.015, 0.013), remap(t, pit, 0.13, 0.8, 0.57, 1.2))
            rough = 0.53
        if key == "line":
            white = mult(t, (0.69, 0.681, 0.615), remap(t, cement, 0.17, 0.83, 0.56, 1.23))
            opacity = remap(t, chip, 0.93, 1.34, 0.99, 0.045)
            col = mix(t, col, white, opacity)
            rough = remap(t, chip, 0.72, 1.18, 0.71, 0.87)
            height = op(t, "ADD", height, op(t, "MULTIPLY", 0.22, opacity))
    else:
        norm, rough = relief(t, uv, 0.65)
        # Bind the aggregate to the local material class: bright newer panels
        # expose considerably less coarse stone than the weathered adjacent slabs.
        if key == "mix":
            gray = channels(t, face)[0]
            old = remap(t, gray, 0.81, 1.14, 0.97, 0.08)
            tone = mix(t, (0.355, 0.332, 0.301), (0.167, 0.163, 0.16), old)
            detail = mix(
                t, remap(t, cement, 0.25, 0.77, 0.77, 1.21), remap(t, density, 0.21, 0.83, 0.43, 1.74), old
            )
            col = mult(t, tone, detail)
            col = mult(t, col, remap(t, wide, 0.17, 0.86, 0.75, 1.22))
            col = mult(t, col, remap(t, noise(t, p, 1.28, 5), 0.18, 0.8, 0.83, 1.10))
            rough = op(t, "ADD", remap(t, rough, 0.44, 0.89, 0.68, 0.867), op(t, "MULTIPLY", old, 0.033))
            height = op(t, "MULTIPLY", density, remap(t, gray, 0.8, 1.15, 0.72, 0.18))
        elif key == "border":
            base = mult(t, (0.244, 0.229, 0.201), remap(t, density, 0.15, 0.86, 0.44, 1.54))
            colour = mult(t, (0.33, 0.314, 0.284), face)
            worn = remap(t, chip, 0.79, 1.24, 1.0, 0.048)
            col = mix(t, base, colour, worn)
            col = mult(t, col, remap(t, cement, 0.22, 0.82, 0.72, 1.18))
            col = mult(t, col, remap(t, wide, 0.17, 0.84, 0.69, 1.29))
            col = mult(t, col, remap(t, edge, 0.23, 0.9, 1.0, 0.79))
            height = op(t, "ADD", density, op(t, "MULTIPLY", 0.28, worn))
            rough = remap(t, chip, 0.45, 1.3, 0.62, 0.9)
        else:
            col = mult(t, (0.189, 0.182, 0.161), face)
            col = mult(t, col, remap(t, density, 0.18, 0.82, 0.53, 1.52))
            col = mult(t, col, remap(t, wide, 0.16, 0.84, 0.62, 1.25))
            rough = 0.815
            height = density
    if key in ("blacktop", "mix", "border", "line", "gutter"):
        uvw = uvmap(t, "Scuffs")
        chalk, gold, wear = channels(t, tex(t, work / "paint.png", uvw, True, "CLIP"))
        cracks, repair, spalls = channels(t, tex(t, work / "patina.png", uvw, True, "CLIP"))
        if key in ("blacktop", "mix"):
            col = mult(t, col, (0.50, 0.515, 0.53), repair)
            col = mult(t, col, (0.21, 0.213, 0.22), cracks)
            col = mix(t, col, (0.414, 0.379, 0.326), op(t, "MULTIPLY", spalls, 0.5))
            if key == "blacktop":
                opacity = remap(t, chip, 0.67, 1.19, 1.0, 0.32)
                white = mult(t, (0.699, 0.684, 0.623), remap(t, density, 0.12, 0.86, 0.66, 1.1))
                col = mix(t, col, white, op(t, "MULTIPLY", chalk, opacity))
                col = mix(t, col, (0.79, 0.47, 0.057), op(t, "MULTIPLY", gold, opacity))
            rough = op(t, "SUBTRACT", rough, op(t, "MULTIPLY", cracks, 0.19))
            rough = op(t, "SUBTRACT", rough, op(t, "MULTIPLY", repair, 0.1))
            rough = op(t, "ADD", rough, op(t, "MULTIPLY", spalls, 0.08))
            height = op(t, "SUBTRACT", height, op(t, "MULTIPLY", spalls, 1.8))
            height = op(t, "SUBTRACT", height, op(t, "MULTIPLY", cracks, 2.1))
        col = mult(t, col, (0.22, 0.214, 0.21), wear)
        rough = op(t, "SUBTRACT", rough, op(t, "MULTIPLY", wear, 0.18))
    col = mult(t, col, remap(t, fine, 0.2, 0.84, 0.8, 1.21))
    if key == "mix":
        # Distances are reconstructed from the surveyed joint list. A narrow
        # discontinuous band of eroded cement remains at the edges of the pour.
        attr = make(t, "ShaderNodeAttribute", name="Distance from the casting edge")
        attr.attribute_name = "Joint distance"
        bound = attr.outputs["Fac"]
        bond = noise(t, p, 15.4, 4, 0.68)
        vein = noise(t, p, 84.5, 3, 0.644)
        decay = op(t, "ADD", op(t, "MULTIPLY", bond, 0.69), op(t, "MULTIPLY", vein, 0.31))
        outer = op(t, "SUBTRACT", bound, remap(t, decay, 0.24, 0.79, -0.009, 0.027))
        fray = remap(t, outer, 0.003, 0.027, 0.97, 0.0)
        speck = remap(t, op(t, "ADD", vein, op(t, "MULTIPLY", pit, 0.28)), 0.23, 0.89, 0.145, 1.0)
        stain = mult(t, (0.106, 0.087, 0.062), speck)
        col = mix(t, col, stain, fray)
        col = mult(t, col, remap(t, outer, 0.018, 0.073, 0.74, 1.0))
        fleck = op(t, "MULTIPLY", remap(t, leaf, 0.55, 0.78, 0.0, 0.82), fray)
        col = mix(t, col, (0.32, 0.271, 0.211), fleck)
        height = op(t, "SUBTRACT", height, op(t, "MULTIPLY", fray, 2.14))
        height = op(t, "ADD", height, op(t, "MULTIPLY", fleck, 0.87))
        rough = op(t, "ADD", rough, op(t, "MULTIPLY", fray, 0.061))
    plug(t, col, b.inputs["Base Color"])
    plug(t, rough, b.inputs["Roughness"])
    plug(t, bump(t, fine, 0.24, 0.001, bump(t, height, 0.51, 0.0022, norm)), b.inputs["Normal"])
    tidy(t)
    return m


def drainage():
    m, t, b = shader("Concrete • rounded precast lip", (0.28, 0.27, 0.24), 0.83)
    uv = scaled(t, uvmap(t, "Metres"), 1.0 / 2.048)
    grit, cement, pit = channels(t, tex(t, work / "mineral.png", uv, True))
    norm, rough = relief(t, uv, 0.63)
    col = mult(t, (0.328, 0.316, 0.307), tint(t))
    col = mult(t, col, remap(t, grit, 0.18, 0.84, 0.54, 1.6))
    col = mult(t, col, remap(t, noise(t, world(t), 1.71, 4), 0.24, 0.8, 0.74, 1.18))
    plug(t, col, b.inputs["Base Color"])
    plug(t, bump(t, grit, 0.4, 0.0015, norm), b.inputs["Normal"])
    tidy(t)
    return m


def earth():
    m, t, b = shader("Volcanic soil • wheel ruts and summer dryness", (0.088, 0.127, 0.053), 0.92)
    p = world(t)
    forest, dirt, moisture = channels(t, tex(t, work / "meadow.png", uvmap(t, "Ground"), True, "EXTEND"))
    foot = noise(t, p, 0.64, 3)
    pore = noise(t, p, 42.0, 2)
    pasture = tex(t, work / "aerial_grass_rock_Diffuse.jpg", scaled(t, p, 0.141))
    hue = mix(t, (0.142, 0.115, 0.065), (0.066, 0.104, 0.042), remap(t, moisture, 0.22, 0.7, 0.0, 1.0))
    grass = mix(t, mult(t, pasture, (0.53, 0.79, 0.64)), hue, 0.64)
    grass = mult(t, grass, remap(t, foot, 0.12, 0.89, 0.58, 1.34))
    grass = mult(t, grass, remap(t, pore, 0.14, 0.84, 0.55, 1.37))
    wood = mult(t, tex(t, circuit / "textures/humus.webp", scaled(t, p, 0.214)), (0.83, 0.78, 0.70))
    soil = tex(t, work / "grass_path_2_Diffuse.jpg", scaled(t, p, 0.276))
    sand = tex(t, work / "gravelly_sand_Diffuse.jpg", scaled(t, p, 0.32))
    soil = mix(t, soil, sand, 0.34)
    floor = mix(t, grass, wood, forest)
    floor = mix(t, floor, soil, dirt)
    plug(t, floor, b.inputs["Base Color"])
    plug(t, bump(t, pore, 0.43, 0.012, bump(t, foot, 0.46, 0.078)), b.inputs["Normal"])
    b.inputs["Specular IOR Level"].default_value = 0.17
    tidy(t)
    return m
