from studio import *


def append_model(src, asset, names):
    file = work / "library" / asset / (asset + ".blend")
    with bpy.data.libraries.load(str(file), link=False) as (pool, load):
        load.objects = [n for n in names if n in pool.objects]
    items = load.objects
    assert items, asset
    for o in items:
        o.parent = None
        o.location = (0, 0, 0)
        o.hide_render = False
        o.hide_viewport = False
        src.objects.link(o)
        o.name = "Source / " + o.name
    return items


def young(under, trees, src, q, place):
    broad = [append_model(src, j, [j + "_LOD1"])[0] for j in ["tree_small_02", "island_tree_02"]]
    fir = append_model(src, "fir_tree_01", ["fir_tree_01_" + i + "_LOD2" for i in "abc"])
    col = collection("Close forest and scrub", trees)
    p = q["edge"]
    for i, ob in enumerate(broad):
        place(col, ob, p[i::2], (1.0, 1.0, 1.0), True)
    for i, ob in enumerate(fir):
        place(col, ob, q["spruce"][i::3], (1.0, 1.0, 1.0), True)
    p = q["beech"]
    m = np.linalg.norm(p[:, :2], axis=1) < 76
    for i, ob in enumerate(broad):
        place(col, ob, p[m][i::2], (1.0, 1.0, 1.0), True)
    # Modulate foliage from the cloud's per-point variation attribute. Normal maps and
    # cut-outs retain the library's own UV layout.
    for mat in bpy.data.materials:
        if not any(k in mat.name for k in ["_leaves", "_twig", "_branches"]):
            continue
        if not mat.node_tree:
            continue
        t = mat.node_tree
        for b in list(t.nodes):
            if b.type != "BSDF_PRINCIPLED" or not b.inputs["Base Color"].links:
                continue
            pin = b.inputs["Base Color"].links[0].from_socket
            attr = make(t, "ShaderNodeAttribute", b.location.x - 480, b.location.y + 250, "Leaf colour")
            attr.attribute_type = "INSTANCER"
            attr.attribute_name = "variation"
            adjusted = mult(t, pin, attr.outputs["Color"], 0.68)
            adjusted.node.location = b.location.x - 225, b.location.y + 310
            plug(t, adjusted, b.inputs["Base Color"])


def plant(under, src, models, place):
    out = collection("Short grass and wild herbs", under)
    pops = np.load(work / "plants.npz")
    from meadow import sod

    sods = sod(src)
    grass = pops["grass"]
    for i, clump in enumerate(sods):
        q = grass[i::4].copy()
        q[:, 3] = np.maximum(q[:, 3] * 2.05, 0.26)
        q[:, 4] *= 0.87
        place(out, clump, q, (0.93, 0.94, 0.79), True)
    short = append_model(
        src,
        "grass_medium_01",
        ["grass_medium_01_tiny_" + i + "_LOD1" for i in "abc"] + ["grass_medium_01_small_a_LOD1"],
    )
    tall = append_model(src, "grass_bermuda_01", ["grass_bermuda_01_seedling_" + i for i in "abcd"])
    tall += append_model(src, "shrub_03", ["shrub_03_b_LOD1"])
    for name, items in [("grass", short), ("weeds", tall)]:
        p = pops[name]
        for i, ob in enumerate(items):
            q = p[i :: len(items)].copy()
            if name == "grass":
                q = q[::9]
                q[:, 3] *= 0.64
                q[:, 4] *= 0.68
            if name == "weeds":
                if "shrub" in ob.name:
                    q = q[::4]
                    q[:, 3] *= 0.76
                else:
                    q = q[::4]
                    q[:, 4] *= 0.42
            place(out, ob, q, (1, 1, 1), True)
