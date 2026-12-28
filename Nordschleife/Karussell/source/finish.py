from studio import *


def pavement(key):
    colors = {
        "blacktop": (0.09, 0.096, 0.11),
        "mix": (0.285, 0.275, 0.258),
        "border": (0.37, 0.37, 0.34),
        "gutter": (0.22, 0.215, 0.2),
        "joint": (0.021, 0.022, 0.027),
        "line": (0.72, 0.71, 0.65),
    }
    asph = key in ("blacktop", "line", "joint")
    m, t, b = shader(
        {
            "blacktop": "01   Dense asphalt",
            "mix": "02   Exposed aggregate | slabs",
            "border": "03   Worn kerb paint",
            "gutter": "04   Cast verge",
            "joint": "05   Bitumen inlay",
            "line": "06   Edge paint",
        }[key],
        colors[key],
        0.74,
    )
    p = world(t)
    macro = noise(t, p, 0.46, 4)
    patch = noise(t, p, 3.1, 4)
    grit = noise(t, p, 129, 2)
    b.inputs["Specular IOR Level"].default_value = 0.26 if key != "mix" else 0.208
    if asph:
        uv = scaled(t, uvmap(t, "Metres"), 0.34)
        texel = tex(t, circuit / "textures/asphalt.webp", uv)
        grey = make(t, "ShaderNodeRGBToBW")
        plug(t, texel, grey.inputs[0])
        variation = remap(t, grey.outputs[0], 0.001, 0.06, 0.59, 2.3)
        col = mult(t, (0.054, 0.054, 0.058), variation)
        micro = normal(t, circuit / "textures/asphaltNR.webp", uv, 0.86)
    else:
        uv = scaled(t, uvmap(t, "Metres"), 0.28)
        a = tex(t, work / "concrete_floor_02_Diffuse.jpg", uv)
        grey = make(t, "ShaderNodeRGBToBW")
        plug(t, a, grey.inputs[0])
        col = mult(t, colors[key], remap(t, grey.outputs[0], 0.04, 0.35, 0.48, 1.49))
        micro = normal(t, work / "concrete_floor_02_nor_gl.jpg", uv, 0.69)
    col = mult(t, col, remap(t, macro, 0.24, 0.76, 0.77, 1.17))
    col = mult(t, col, remap(t, patch, 0.08, 0.86, 0.7, 1.26))
    col = mult(t, col, remap(t, grit, 0.14, 0.8, 0.56, 1.41))
    col = mult(t, col, tint(t))
    if key == "mix":
        col = mult(t, col, tint(t), 0.91)
        col = mult(t, col, remap(t, noise(t, p, 56.3, 4), 0.29, 0.74, 0.52, 1.62))
    if key in ("blacktop", "mix"):
        ink, ochre, wear = channels(t, tex(t, work / "paint.png", uvmap(t, "Scuffs"), True, "CLIP"))
        if key == "blacktop":
            fade = remap(t, grit, 0.22, 0.68, 0.21, 1)
            col = mix(t, col, (0.73, 0.72, 0.67), op(t, "MULTIPLY", ink, fade))
            col = mix(t, col, (0.92, 0.55, 0.04), op(t, "MULTIPLY", ochre, fade))
        col = mult(t, col, (0.15, 0.15, 0.18), wear)
        b.inputs["Roughness"].default_value = 0.73
        plug(t, remap(t, wear, 0, 0.79, 0.87, 0.795), b.inputs["Roughness"])
    if key == "line":
        col = mix(t, col, (0.74, 0.73, 0.694), remap(t, op(t, "ADD", patch, grit), 0.62, 1.14, 0.04, 0.94))
    elif key == "border":
        col = mix(t, (0.173, 0.159, 0.14), col, remap(t, op(t, "ADD", patch, grit), 0.58, 0.84, 0.1, 1))
    elif key == "joint":
        col = mult(t, col, (0.19, 0.19, 0.18))
    plug(t, col, b.inputs["Base Color"])
    plug(t, bump(t, grit, 0.25, 0.003, micro), b.inputs["Normal"])
    tidy(t)
    return m


def earth():
    m, t, b = shader("Volcanic soil • worn summer grass", (0.159, 0.208, 0.044), 0.94)
    p = world(t)
    forest, dirt, humidity = channels(t, tex(t, work / "land.png", uvmap(t, "Ground"), True, "EXTEND"))
    foot = noise(t, p, 0.64, 3)
    pore = noise(t, p, 41.0, 2)
    grass = tex(t, work / "aerial_grass_rock_Diffuse.jpg", scaled(t, p, 0.082))
    grass = mult(t, grass, (0.65, 1.04, 1.16))
    grass = mix(t, grass, (0.096, 0.15, 0.033), 0.65)
    grass = mult(t, grass, remap(t, foot, 0.15, 0.8, 0.67, 1.27))
    grass = mix(t, grass, mult(t, grass, (1.18, 1.02, 0.82)), remap(t, humidity, 0.38, 0.72, 0, 1))
    wood = tex(t, circuit / "textures/humus.webp", scaled(t, p, 0.214))
    soil = tex(t, work / "grass_path_2_Diffuse.jpg", scaled(t, p, 0.276))
    sand = tex(t, work / "gravelly_sand_Diffuse.jpg", scaled(t, p, 0.32))
    soil = mix(t, soil, sand, 0.24)
    floor = mix(t, grass, wood, forest)
    floor = mix(t, floor, soil, dirt)
    floor = mult(t, floor, remap(t, humidity, 0.22, 0.76, 0.52, 1.3))
    plug(t, floor, b.inputs["Base Color"])
    plug(t, bump(t, pore, 0.47, 0.017, bump(t, foot, 0.48, 0.088)), b.inputs["Normal"])
    tidy(t)
    return m


def steel():
    m, t, b = shader("Hot-dip galvanized steel", (0.43, 0.467, 0.48), 0.49, 0.74)
    p = world(t)
    fine = noise(t, p, 83, 2.8)
    wide = noise(t, p, 0.33, 4)
    scuff = noise(t, scaled(t, uvmap(t, "Rolled"), 1), 5, 3)
    basec = mix(t, (0.26, 0.29, 0.315), (0.65, 0.67, 0.68), remap(t, wide, 0.24, 0.8, 0.21, 1.0))
    basec = mult(t, basec, remap(t, fine, 0.2, 0.78, 0.65, 1.3))
    basec = mix(t, basec, (0.067, 0.058, 0.042), remap(t, scuff, 0.62, 0.89, 0, 0.85))
    plug(t, basec, b.inputs["Base Color"])
    plug(t, remap(t, scuff, 0.3, 0.77, 0.32, 0.74), b.inputs["Roughness"])
    plug(t, bump(t, fine, 0.24, 0.001), b.inputs["Normal"])
    tidy(t)
    return m
