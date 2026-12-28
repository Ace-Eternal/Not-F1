from studio import *

rng = np.random.default_rng(483)


def place(where, prototype, data, shade, sparse=False):
    pts, width, height, yaw = data[:, :3].copy(), data[:, 3], data[:, 4], data[:, 5]
    n = len(pts)
    if not n:
        return
    nm = prototype.name.replace("Source / ", "")
    key = f"{nm}   ·   {n:,}"
    low = np.min(prototype.bound_box, axis=0)
    high = np.max(prototype.bound_box, axis=0)
    sxy = width / np.mean((high - low)[:2])
    scales = np.column_stack((sxy, sxy * rng.uniform(0.88, 1.15, n), height / max(0.01, high[2])))
    pitch = 0.037 if np.mean(height) > 2 else 0.1
    rot = np.column_stack((rng.normal(0, pitch, n), rng.normal(0, pitch, n), yaw))
    dye = rng.uniform(0.81, 1.23, n)[:, None] * np.asarray(shade) * rng.uniform(0.91, 1.12, (n, 3))
    pts[:, 2] -= np.minimum(0.12, height * 0.048)
    me = bpy.data.meshes.new(key)
    me.vertices.add(n)
    put(me.vertices, "co", pts)
    for k, v in [("orientation", rot), ("variation", dye), ("size", scales)]:
        a = me.attributes.new(k, "FLOAT_VECTOR", "POINT")
        put(a.data, "vector", v)
    if sparse:
        near = np.linalg.norm(pts[:, :2], axis=1)
        ok = rng.random(n) < (
            np.where(near < 60, 0.85, 0.18) if np.mean(height) > 1 else np.where(near < 50, 0.22, 0.02)
        )
        a = me.attributes.new("viewport_set", "BOOLEAN", "POINT")
        put(a.data, "value", ok, "?")
    me.update()
    ob = obj(key, me, where)
    ob["Population"] = n
    g = bpy.data.node_groups.new(key, "GeometryNodeTree")
    for side in ["INPUT", "OUTPUT"]:
        g.interface.new_socket(name="Geometry", in_out=side, socket_type="NodeSocketGeometry")
    first = make(g, "NodeGroupInput", -630, 500)
    end = make(g, "NodeGroupOutput", 384, 360)
    src = make(g, "GeometryNodeObjectInfo", -640, 0)
    src.inputs["Object"].default_value = prototype
    inst = make(g, "GeometryNodeInstanceOnPoints", 82, 350)
    plug(g, first.outputs[0], inst.inputs["Points"])
    plug(g, src.outputs["Geometry"], inst.inputs["Instance"])
    for j, field in enumerate(["orientation", "size"]):
        a = make(g, "GeometryNodeInputNamedAttribute", -644, -288 - 196 * j)
        a.data_type = "FLOAT_VECTOR"
        a.inputs["Name"].default_value = field
        if j:
            plug(g, a.outputs[0], inst.inputs["Scale"])
        else:
            e = make(g, "FunctionNodeEulerToRotation", -308, -144)
            plug(g, a.outputs[0], e.inputs[0])
            plug(g, e.outputs[0], inst.inputs["Rotation"])
    if sparse:
        a = make(g, "GeometryNodeInputNamedAttribute", -640, 280)
        a.data_type = "BOOLEAN"
        a.inputs["Name"].default_value = "viewport_set"
        viewport = make(g, "GeometryNodeIsViewport", -640, 690)
        switch = make(g, "GeometryNodeSwitch", -264, 530)
        switch.input_type = "BOOLEAN"
        plug(g, viewport.outputs[0], switch.inputs[0])
        switch.inputs["False"].default_value = True
        plug(g, a.outputs[0], switch.inputs["True"])
        plug(g, switch.outputs[0], inst.inputs["Selection"])
    plug(g, inst.outputs["Instances"], end.inputs[0])
    ob.modifiers.new("Habitat / surveyed distribution", "NODES").node_group = g
    return ob


def build(trees, under, grass):
    src = collection("09   /   Plant library • editable meshes")
    src.hide_render = src.hide_viewport = True
    names = {
        "spruce": ["Pine • ridge", "Pine • spire", "Pine • broken skirt"],
        "beech": ["Laurel • hillside", "Laurel • river", "Laurel • fork"],
        "scrub": ["Scrub • willow", "Scrub • evergreen", "Scrub • golden"],
        "ferns": ["Fern 1", "Fern 2", "Fern 3", "Fern 4"],
    }
    names["secondary"] = names["spruce"] + names["beech"]
    need = set(sum(names.values(), [])) | {"Tufts", "Stump", "Forest litter", "Meadow", "Wildflowers"}
    with bpy.data.libraries.load(str(circuit / "ValeDourado.blend"), link=False) as (a, b):
        b.objects = sorted([o for o in a.objects if o.startswith("Source / ") and o[9:] in need])
    models = {o.name[9:]: o for o in b.objects}
    assert not (need - set(models)), need - set(models)
    for o in b.objects:
        src.objects.link(o)
    for mat in bpy.data.materials:
        if mat.name.startswith("VD / sprays"):
            for n in mat.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    n.inputs["Emission Strength"].default_value = 0.049
    pops = np.load(work / "plants.npz")
    from verge import young

    young(under, trees, src, pops, place)
    for k, protos in names.items():
        p = pops[k]
        if k == "spruce":
            continue
        if k == "beech":
            p = p[np.linalg.norm(p[:, :2], axis=1) >= 76]
        grp = collection(
            {
                "spruce": "Conifer canopy",
                "beech": "Broadleaf canopy",
                "secondary": "Lower crowns",
                "scrub": "Edge shrubs",
                "ferns": "Ferns",
            }[k],
            trees if k in ("beech", "spruce", "secondary") else under,
        )
        indices = rng.integers(0, len(protos), len(p))
        for i, key in enumerate(protos):
            q = p[indices == i]
            shade = (0.92, 0.96, 1.1) if key.startswith("Pine") else (1.12, 0.97, 0.92)
            place(grp, models[key], q, shade, True)
    if grass:
        from verge import plant

        plant(under, src, models, place)
    log("woodland ready")
