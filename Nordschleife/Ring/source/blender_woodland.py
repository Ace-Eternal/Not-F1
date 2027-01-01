"""全圈驾驶视距内的艾费尔混交林。保留原测绘根点、远景、回旋弯和草地。"""

import json
import os
import sys
from pathlib import Path

import bpy
import numpy as np
from blender_road import KAR, WORK, attribute, get, group, log
from grove import specimen

# 沿用摄影版的材质、UV 与实例约定，避免引入单独的模型导入插件。
_here = Path.cwd()
sys.path.insert(0, str(KAR / "source"))
try:
    import studio as _s
finally:
    sys.path.pop(0)
    os.chdir(_here)

__all__ = ["apply_woodland"]
_DATA = WORK / "finish" / "forest-research" / "baked"
_TITLE = "21   /   Eifel mixed woodland"
# 前两项是同种植物的网格切换距离，第三项是回到原全圈植被的距离。
_CROWN = (86.0, 207.0, 545.0)
_SCRUB = (47.0, 104.0, 235.0)
_FLOOR = (0.0, 0.0, 69.0)


def _material(slot, images):
    """树冠保留原图透明轮廓与局部遮阴，太阳能从薄叶背面透出。"""
    leaf = slot["mask"]
    needle = "needle" in slot["label"]
    preview = (0.060, 0.111, 0.024) if leaf else (0.134, 0.110, 0.087)
    if needle:
        preview = (0.030, 0.067, 0.032)
    mat, t, bs = _s.shader("Eifel • " + slot["label"], preview, slot["rough"])
    bs.inputs["Specular IOR Level"].default_value = 0.18 if leaf else 0.23
    uv = _s.uvmap(t, "Woodland")

    def sample(key):
        file = slot[key]
        if file not in images:
            im = bpy.data.images.load(str(_DATA / file), check_existing=False)
            im.name = "Eifel • " + Path(file).stem
            im.colorspace_settings.name = "Non-Color" if key == "normal" else "sRGB"
            im.pack()
            if not im.packed_file or not min(im.size):
                raise ValueError(f"植被图像未能打包 {file}")
            images[file] = im
        tex = _s.make(t, "ShaderNodeTexImage")
        tex.image = images[file]
        _s.plug(t, uv, tex.inputs["Vector"])
        return tex.outputs

    base = sample("color")
    normal = _s.make(t, "ShaderNodeNormalMap")
    normal.uv_map = "Woodland"
    normal.inputs["Strength"].default_value = 0.64 if leaf else 0.94
    _s.plug(t, sample("normal")["Color"], normal.inputs["Color"])
    _s.plug(t, normal.outputs[0], bs.inputs["Normal"])
    ao = _s.make(t, "ShaderNodeAttribute")
    ao.attribute_name = "Branch shelter"
    variation = _s.make(t, "ShaderNodeAttribute")
    variation.attribute_type = "INSTANCER"
    variation.attribute_name = "variation"
    albedo = _s.mult(t, base["Color"], tuple(slot["factor"][:3]))
    albedo = _s.mult(t, albedo, ao.outputs["Fac"], 0.42)
    albedo = _s.mult(t, albedo, variation.outputs["Color"], 0.75 if leaf else 0.27)

    if not leaf:
        # 阴湿根部颜色沿树皮起伏渐变，枝梢保持原本的树种色差。
        if "bark" in slot["label"]:
            coords = _s.make(t, "ShaderNodeTexCoord").outputs["Generated"]
            height = _s.channels(t, coords)[2]
            lichen = _s.noise(t, coords, 16.5, 3.0)
            damp = _s.op(
                t, "MULTIPLY", lichen, _s.remap(t, height, 0.01, 0.18, 1.0, 0.0)
            )
            albedo = _s.mult(t, albedo, (0.44, 0.63, 0.36), damp)
            # 河谷密林背光处保留树皮纹理，减弱裸露树干的高光。仅对应树点具有此属性。
            shelter = _s.make(t, "ShaderNodeAttribute")
            shelter.attribute_type = "INSTANCER"
            shelter.attribute_name = "Coppice shelter"
            shade = _s.op(
                t,
                "MULTIPLY",
                shelter.outputs["Fac"],
                _s.remap(t, height, 0.16, 0.71, 1.0, 0.15),
            )
            albedo = _s.mult(t, albedo, (0.235, 0.207, 0.184), shade)
        _s.plug(t, albedo, bs.inputs["Base Color"])
    else:
        # 双面叶片的反射和薄层散射共享直射光源，不叠加自发光。
        albedo = _s.mult(
            t, albedo, (1.09, 1.125, 1.13) if needle else (1.04, 1.075, 1.18)
        )
        # 树冠缩到数个像素后，少量高亮叶片不应主导整棵树的色调。空气透视由全景统一处理。
        depth = _s.make(t, "ShaderNodeCameraData").outputs["View Distance"]
        mean = (0.032, 0.058, 0.024) if needle else (0.054, 0.084, 0.027)
        albedo = _s.mix(t, albedo, mean, _s.remap(t, depth, 118.0, 468.0, 0.0, 0.17))
        _s.plug(t, albedo, bs.inputs["Base Color"])
        trans = _s.make(t, "ShaderNodeBsdfTranslucent")
        back = _s.mult(t, albedo, (1.24, 1.35, 0.84))
        _s.plug(t, back, trans.inputs["Color"])
        _s.plug(t, normal.outputs[0], trans.inputs["Normal"])
        thin = _s.make(t, "ShaderNodeMixShader")
        thin.inputs[0].default_value = 0.115 if needle else 0.235
        _s.plug(t, bs.outputs[0], thin.inputs[1])
        _s.plug(t, trans.outputs[0], thin.inputs[2])
        clear = _s.make(t, "ShaderNodeBsdfTransparent")
        cutout = _s.make(t, "ShaderNodeMixShader")
        a = slot["clip"]
        coverage = _s.remap(t, base["Alpha"], a - 0.24, a + 0.19, 0.0, 1.0)
        _s.plug(t, coverage, cutout.inputs[0])
        _s.plug(t, clear.outputs[0], cutout.inputs[1])
        _s.plug(t, thin.outputs[0], cutout.inputs[2])
        out = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL")
        _s.plug(t, cutout.outputs[0], out.inputs["Surface"])
    _s.tidy(t)
    return mat


def _library(parent):
    """原型只建一次。每棵树的三个层级复用同一组原生分辨率贴图。"""
    lib = group(parent, "21   /   Prototypes • Tevy CC0")
    lib.hide_render = lib.hide_viewport = True
    manifest = json.loads((_DATA / "library.json").read_text(encoding="utf8"))
    images, models, slots = {}, [], {}
    for i, record in enumerate(manifest["meshes"]):
        key = record["name"]
        stem = key.split("-lod")[0]
        if key == stem:
            slots[stem] = [_material(m, images) for m in record["materials"]]
        # Collection Info 的分离子对象按名称排序，编号与 stands 中的原型索引一致。
        name = f"Source / Eifel {i:02} {key}"
        with np.load(_DATA / (key + ".npz")) as a:
            obj = _s.geo(
                name,
                lib,
                a["v"],
                a["f"],
                materials=slots[stem],
                mids=a["mid"],
                uv={"Woodland": a["uv"]},
            )
            obj.data.normals_split_custom_set_from_vertices(a["normal"].tolist())
            attribute(obj.data, "Branch shelter", "FLOAT", "POINT", a["tint"][:, 0])
        obj["Source"] = record["source"]
        obj["License"] = manifest["license"]
        obj["Native width m"] = record["width"]
        obj["Native height m"] = record["height"]
        models.append(obj)
    if len(images) != len(manifest["textures"]) or len(models) != 20:
        raise ValueError("森林原型或图像清单不完整")
    return lib, models


def _near(obj, library, data, index, ranges, extra=False):
    """在原 GN 的相机、航拍和视口筛选之后，互斥选择原网格与林缘网格。"""
    mesh = obj.data
    t = next(m.node_group for m in obj.modifiers if m.type == "NODES")
    emit = next(n for n in t.nodes if n.bl_idname == "GeometryNodeInstanceOnPoints")
    dest = next(n for n in t.nodes if n.type == "GROUP_OUTPUT")
    view = next(n for n in t.nodes if n.bl_idname == "GeometryNodeIsViewport")
    dist = next(
        n
        for n in t.nodes
        if n.bl_idname == "ShaderNodeVectorMath" and n.operation == "DISTANCE"
    )
    before = emit.inputs["Selection"].links[0].from_socket
    link = t.links.new
    prefix = "extra_" if extra else ""
    first, second, end = ranges

    def node(kind, x, y, label=""):
        n = t.nodes.new(kind)
        n.location = (x, y)
        n.label = label
        return n

    def field(name, key, x, y, kind="FLOAT"):
        values = data[prefix + key][index]
        if kind == "FLOAT_VECTOR":
            attribute(mesh, name, kind, "POINT", values, "vector")
        else:
            attribute(mesh, name, kind, "POINT", values)
        read = node("GeometryNodeInputNamedAttribute", x, y)
        read.data_type = kind
        read.inputs["Name"].default_value = name
        return read.outputs[0]

    def math(op, a, b, x, y):
        n = node("ShaderNodeMath", x, y)
        n.operation = op
        _s.plug(t, a, n.inputs[0])
        _s.plug(t, b, n.inputs[1])
        return n.outputs[0]

    def both(a, b, x, y):
        n = node("FunctionNodeBooleanMath", x, y)
        n.operation = "AND"
        link(a, n.inputs[0])
        link(b, n.inputs[1])
        return n.outputs[0]

    if not extra and np.any(data["skip"][index]):
        # 少量原始低矮回波位于护栏内的修剪带。保留原根点用于测绘复核，仅阻止实例化。
        hidden = field("Inside barrier", "skip", -1140, 364)
        visible = math("LESS_THAN", hidden, 0.5, -892, 365)
        before = both(before, visible, -390, 431)
    jitter = field("Crown range", "jitter", -1590, -1080)
    kind = field("Woodland index", "kind", -1590, -1310)
    # 每株独立抖动切换点，避免整条林线同时换型。原镜头距离和航拍规则继续生效。
    d = math("DIVIDE", dist.outputs["Value"], jitter, -1340, -1030)
    active = both(
        math("GREATER_THAN", kind, -0.5, -1050, -830),
        math("LESS_THAN", d, end, -1050, -615),
        -790,
        -602,
    )
    old = node("FunctionNodeBooleanMath", -554, -623)
    old.operation = "NOT"
    link(active, old.inputs[0])
    link(both(before, old.outputs[0], -106, 522), emit.inputs["Selection"])
    promoted = both(before, active, 226, -91)
    number = kind
    if first:
        if not extra and ranges == _CROWN:
            # Pflanzgarten 草甸尽头可直接望入完整林缘。保留该方向中等档的树枝和树皮遮阴。
            shelter = field("Coppice shelter", "rim", -1590, -1560)
            second = math(
                "ADD",
                second,
                math("MULTIPLY", shelter, 222.0, -1340, -1760),
                -1130,
                -1545,
            )
        mids = math("GREATER_THAN", d, first, -1040, -1070)
        far = math("GREATER_THAN", d, second, -1040, -1275)
        level = math("ADD", mids, far, -795, -1075)
        preview = node("GeometryNodeSwitch", -518, -1080, "Lightweight viewport")
        preview.input_type = "FLOAT"
        link(view.outputs[0], preview.inputs["Switch"])
        link(level, preview.inputs["False"])
        preview.inputs["True"].default_value = 2.0
        number = math("ADD", kind, preview.outputs[0], -242, -1110)
    elif "shelter" in data:
        # 透过山谷能直接看到数百米外的林带。按株改用同种前一级网格，视口仍用原简化档。
        shelter = field("Coppice shelter", "shelter", -1540, -1580)
        enable = math("GREATER_THAN", shelter, 0.01, -1070, -1440)
        extent = math(
            "ADD", 410.0, math("MULTIPLY", shelter, 105.0, -1300, -1840), -1060, -1680
        )
        within = math("LESS_THAN", d, extent, -817, -1610)
        use = node("GeometryNodeSwitch", -485, -1225, "Valley canopy")
        use.input_type = "FLOAT"
        link(view.outputs[0], use.inputs["Switch"])
        link(both(enable, within, -675, -1160), use.inputs["False"])
        use.inputs["True"].default_value = 0.0
        number = math("SUBTRACT", kind, use.outputs[0], -237, -1080)
    source = node("GeometryNodeCollectionInfo", 30, -697, "Tevy • CC0")
    source.inputs["Collection"].default_value = library
    source.inputs["Separate Children"].default_value = True
    source.inputs["Reset Children"].default_value = True
    detail = node("GeometryNodeInstanceOnPoints", 541, -206, "Camera woodland")
    detail.inputs["Pick Instance"].default_value = True
    link(emit.inputs["Points"].links[0].from_socket, detail.inputs["Points"])
    link(promoted, detail.inputs["Selection"])
    link(source.outputs[0], detail.inputs["Instance"])
    link(number, detail.inputs["Instance Index"])
    if extra:
        # 复用 grove 已有的地被收拢和朝向计算。
        for k in ("Rotation", "Scale"):
            link(emit.inputs[k].links[0].from_socket, detail.inputs[k])
    else:
        convert = node("FunctionNodeEulerToRotation", 243, -895)
        link(field("Crown lean", "tilt", -18, -980, "FLOAT_VECTOR"), convert.inputs[0])
        link(convert.outputs[0], detail.inputs["Rotation"])
        link(
            field("Crown extent", "size", 231, -1132, "FLOAT_VECTOR"),
            detail.inputs["Scale"],
        )
    joined = node("GeometryNodeJoinGeometry", 843, 246)
    link(emit.outputs["Instances"], joined.inputs[0])
    link(detail.outputs["Instances"], joined.inputs[0])
    dest.location = (1085, 278)
    link(joined.outputs[0], dest.inputs[0])
    obj["Woodland candidates"] = int(
        np.count_nonzero(data[prefix + "kind"][index] >= 0)
    )


def _groups(scene, data):
    """通过根坐标核验原始点云，避免重复树种名和本地回旋弯实例误配。"""
    candidates = [
        o
        for o in scene.objects
        if o.type == "MESH" and o.name.startswith("Eifel / ") and o.get("Population")
    ]
    for code in np.unique(data["code"]):
        idx = np.flatnonzero(data["code"] == code)
        expected = data["root"][idx]
        for obj in candidates:
            if len(obj.data.vertices) != len(idx):
                continue
            actual = get(obj.data.vertices, "co", expected.shape)
            if np.allclose(expected, actual, atol=0.00015, rtol=0):
                yield obj, idx, _CROWN if code < 12 else _SCRUB if code < 16 else _FLOOR
                break
        else:
            raise ValueError(
                f"原始植被点云与预计算位置不符，类型 {code}，数量 {len(idx)}"
            )


def _slope_color(scene, ridge):
    """保留既有路肩与地面的连线，仅在有实测林冠的可见坡面调整林底色。"""
    ground = scene.objects["Eifel / DGM1 surveyed ground"].data
    if len(ground.vertices) != int(ridge["vertices"]):
        raise ValueError("林坡掩模与当前地形点数不符")
    amount = np.zeros(len(ground.vertices), "f")
    amount[ridge["vertex"]] = ridge["tone"]
    attribute(ground, "Upland woodland", "FLOAT", "POINT", amount)
    # 长直道东坡的草甸与 Breidscheid 的次生林只影响各自的局部坡面。
    amount.fill(0.0)
    amount[ridge["scrub_vertex"]] = ridge["scrub_shade"]
    attribute(ground, "Meadow and coppice", "FLOAT", "POINT", amount)
    amount[ridge["scrub_vertex"]] = ridge["forest_edge"]
    attribute(ground, "Surveyed forest edge", "FLOAT", "POINT", amount)
    t = bpy.data.materials["Eifel / Ring verge"].node_tree
    bs = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    old = bs.inputs["Base Color"].links[0].from_socket
    attr = _s.make(t, "ShaderNodeAttribute")
    attr.attribute_name = "Upland woodland"
    paint = _s.make(t, "ShaderNodeAttribute")
    paint.attribute_name = "ringPaint"
    _, trees, hard = _s.channels(t, paint.outputs["Color"])
    mask = _s.op(
        t,
        "MULTIPLY",
        _s.remap(t, trees, 0.40, 0.82, 0.0, 1.0),
        _s.remap(t, hard, 0.03, 0.19, 1.0, 0.0),
    )
    strength = _s.op(t, "MULTIPLY", attr.outputs["Fac"], mask)
    # 同一山坡可能靠近赛道的另一段。从对面远望时仍要显示林底，驶近后逐渐显出土石。
    depth = _s.make(t, "ShaderNodeCameraData").outputs["View Distance"]
    strength = _s.op(t, "MULTIPLY", strength, _s.remap(t, depth, 74.0, 155.0, 0.0, 1.0))
    point = _s.world(t)
    stands = _s.noise(t, point, 0.049, 2.6)
    leaf = _s.noise(t, point, 0.276, 2.2)
    foliage = _s.mix(
        t,
        (0.015, 0.032, 0.014),
        (0.054, 0.092, 0.031),
        _s.remap(t, stands, 0.29, 0.69, 0.0, 1.0),
    )
    foliage = _s.mult(t, foliage, _s.remap(t, leaf, 0.27, 0.73, 0.66, 1.19))
    # 保留既有腐殖质细节，禁止覆盖同一材质之前已经接好的近景土石、草与法线。
    below = _s.mix(t, foliage, _s.mult(t, old, (0.38, 0.68, 0.35)), 0.20)
    woodland = _s.mix(t, old, below, strength)
    patch = _s.make(t, "ShaderNodeAttribute")
    patch.attribute_name = "Meadow and coppice"
    amount = _s.op(
        t, "MULTIPLY", patch.outputs["Fac"], _s.remap(t, depth, 74.0, 144.0, 0.0, 0.85)
    )
    # DOP20 可辨的浅草地仍然开阔。保留林缘交错的暖草色、叶下湿色和已有地形细节。
    dapple = _s.remap(t, stands, 0.29, 0.70, 0.0, 1.0)
    meadow = _s.mix(t, (0.030, 0.057, 0.012), (0.066, 0.105, 0.028), dapple)
    meadow = _s.mult(t, meadow, _s.remap(t, leaf, 0.32, 0.73, 0.69, 1.14))
    litter = _s.mix(t, (0.45, 0.43, 0.32), (0.86, 0.91, 0.61), dapple)
    coppice = _s.mix(t, meadow, _s.mult(t, woodland, litter), mask)
    ground_color = _s.mix(t, woodland, coppice, amount)
    # 车棚外缘的硬地顶点在稀疏三角面上跨过了林线。局部按冠高、林地遮罩修正，不动停车场。
    edge = _s.make(t, "ShaderNodeAttribute")
    edge.attribute_name = "Surveyed forest edge"
    shelter = _s.op(
        t,
        "MULTIPLY",
        _s.remap(t, edge.outputs["Fac"], 0.23, 0.67, 0.0, 1.0),
        _s.remap(t, hard, 0.08, 0.33, 0.0, 0.93),
    )
    shelter = _s.op(t, "MULTIPLY", shelter, _s.remap(t, depth, 74.0, 144.0, 0.0, 1.0))
    forest = _s.mult(t, foliage, litter)
    _s.plug(t, _s.mix(t, ground_color, forest, shelter), bs.inputs["Base Color"])
    _s.tidy(t)


def _middle_slope(scene, root, ridge, rng, models):
    """复用同一组简化混交林树冠，避免远近树种在上坡转弯处突然变色。"""
    _slope_color(scene, ridge)
    layer = group(root, "21   /   Distant wooded slopes • surveyed crown returns")
    for i in np.unique(ridge["kind"]):
        idx = np.flatnonzero(ridge["kind"] == i)
        specimen(
            layer,
            models[i],
            ridge["root"][idx],
            ridge["size"][idx],
            ridge["tilt"][idx],
            ridge["dye"][idx],
            2130.0,
            rng,
            0.022,
            taper=135.0,
        )
        layer.objects[-1]["Woodland slope"] = len(idx)
    scene["Eifel / Woodland slope"] = len(ridge["root"])
    scene["Eifel / Woodland hidden inside rail"] = len(ridge["mute"])


def _low_sky(scene):
    """取环境图中真实低云替换异地地平线。原采光、反射、太阳映射和其余机位不变。"""
    world = scene.world
    if world is None or world.node_tree is None:
        return
    t = world.node_tree
    mapping = next((n for n in t.nodes if n.type == "MAPPING"), None)
    if mapping is None or not mapping.inputs["Vector"].is_linked:
        return
    pin = mapping.inputs["Vector"]
    direction = pin.links[0].from_socket

    def smooth(value, a, b, high=1.0):
        out = _s.remap(t, value, a, b, 0.0, high)
        out.node.interpolation_type = "SMOOTHSTEP"
        return out

    def mul(a, b):
        return _s.op(t, "MULTIPLY", a, b)

    def split(value):
        separate = _s.make(t, "ShaderNodeSeparateXYZ")
        _s.plug(t, value, separate.inputs[0])
        return separate.outputs[:3]

    def cone(vector):
        dot = _s.make(t, "ShaderNodeVectorMath")
        dot.operation = "DOT_PRODUCT"
        _s.plug(t, direction, dot.inputs[0])
        dot.inputs[1].default_value = vector
        return dot.outputs["Value"]

    # 按相机原点和方位限制混合，避免非相关镜头和城堡天空受影响。
    camera = _s.make(t, "ShaderNodeVectorTransform", name="Eifel / observer in world")
    camera.vector_type = "POINT"
    camera.convert_from = "CAMERA"
    camera.convert_to = "WORLD"
    camera.inputs["Vector"].default_value = (0.0, 0.0, 0.0)
    x, y, z = split(camera.outputs[0])
    west = mul(smooth(x, -2160.0, -2570.0), smooth(y, -365.0, 63.0))
    west = mul(
        mul(west, smooth(y, 1320.0, 730.0)),
        smooth(cone((-0.883, 0.469, 0.0)), 0.59, 0.735),
    )
    southeast = mul(smooth(x, 2330.0, 2780.0), smooth(y, 1220.0, 1630.0))
    southeast = mul(
        mul(southeast, smooth(y, 2460.0, 2130.0)),
        smooth(cone((0.860, -0.510, 0.0)), 0.62, 0.80),
    )
    path = _s.make(t, "ShaderNodeLightPath").outputs["Is Camera Ray"]
    south = mul(smooth(x, 690.0, 1100.0), smooth(x, 2250.0, 1690.0))
    south = mul(south, mul(smooth(y, -790.0, -570.0), smooth(y, 250.0, -114.0)))
    south = mul(south, smooth(cone((-0.46, -0.888, 0.0)), 0.925, 0.977))
    amount = mul(path, _s.op(t, "MAXIMUM", south, _s.op(t, "MAXIMUM", west, southeast)))
    amount = mul(amount, smooth(z, 440.0, 240.0))
    _, _, slope = split(direction)
    # 连续、单调地上移采样，地表下方和约 6 度以上保持恒等。
    lift = mul(smooth(slope, -0.145, -0.056), smooth(slope, 0.115, -0.046, 0.076))
    delta = _s.scaled(t, (0.0, 0.0, 1.0), mul(amount, lift))
    add = _s.make(t, "ShaderNodeVectorMath", name="Eifel / surveyed skyline")
    add.operation = "ADD"
    _s.plug(t, direction, add.inputs[0])
    _s.plug(t, delta, add.inputs[1])
    _s.plug(t, add.outputs[0], pin)
    _s.tidy(t)


def _skyline(scene, root):
    """补足实测外圈。仅在远距接入北、东坡连续林冠，不改变原地形和近林实例。"""
    layer = group(root, "21   /   Eifel skyline • ground and canopy")
    with np.load(_DATA / "skyline.npz") as pack:
        for part, title in [
            ("west", "Western hills"),
            ("southeast", "Southeastern hills"),
            ("south", "Southern hills"),
            ("east", "Northern treetops"),
        ]:
            mat, t, bs = _s.shader("Eifel • " + title, (0.035, 0.071, 0.023), 0.94)
            bs.inputs["Specular IOR Level"].default_value = 0.08
            color = _s.make(t, "ShaderNodeAttribute")
            color.attribute_name = "Hill tint"
            point = _s.world(t)
            noise = _s.noise(t, point, 0.136, 2.15)
            dye = _s.mult(
                t, color.outputs["Vector"], _s.remap(t, noise, 0.265, 0.735, 0.67, 1.21)
            )
            _s.plug(t, dye, bs.inputs["Base Color"])
            if part == "east":
                far = _s.make(t, "ShaderNodeAttribute")
                far.attribute_name = "Hill range"
                depth = _s.make(t, "ShaderNodeCameraData").outputs["View Distance"]
                delta = _s.op(t, "SUBTRACT", depth, far.outputs["Fac"])
                fade = _s.remap(t, delta, 0.0, 350.0, 0.0, 1.0)
                fade.node.interpolation_type = "SMOOTHSTEP"
                output = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL")
                mix = _s.make(t, "ShaderNodeMixShader")
                _s.plug(t, fade, mix.inputs[0])
                _s.plug(
                    t, _s.make(t, "ShaderNodeBsdfTransparent").outputs[0], mix.inputs[1]
                )
                _s.plug(t, bs.outputs[0], mix.inputs[2])
                _s.plug(t, mix.outputs[0], output.inputs["Surface"])
            _s.tidy(t)
            ob = _s.geo(
                "Eifel / " + title, layer, pack[part + "_v"], pack[part + "_f"], [mat]
            )
            data = pack[part + "_color"]
            attribute(
                ob.data, "Hill tint", "FLOAT_VECTOR", "POINT", data[:, :3], "vector"
            )
            if part == "east":
                attribute(ob.data, "Hill range", "FLOAT", "POINT", data[:, 3])
            # 只为远处视线保留测绘轮廓，避免给原工程增加重复阴影与全局光反弹。
            ob.visible_shadow = False
            ob.visible_diffuse = False
            ob.visible_glossy = False
            ob.visible_transmission = False
            ob["Survey"] = (
                "© GeoBasis-DE / LVermGeoRP 2026, dl-de/by-2-0, www.lvermgeo.rlp.de [Daten bearbeitet]"
            )
    scene["Eifel / Skyline faces"] = sum(len(o.data.polygons) for o in layer.objects)
    _low_sky(scene)


def apply_woodland(scene, r):
    """向已加载的 edge.blend 加入驾驶位混交林。独立使用原测绘点云，不改变原始计数。"""
    if scene.get("Eifel / Woodland candidates"):
        return scene.collection.children[_TITLE]
    with np.load(_DATA / "stands.npz") as src:
        data = dict(src)
    with np.load(_DATA / "ridge.npz") as src:
        ridge = dict(src)
    data["skip"] = np.zeros(len(data["kind"]), "f")
    data["skip"][ridge["mute"]] = 1.0
    data["size"][:, :2] *= ridge["fullness"][:, None]
    data["rim"] = ridge["rim"]
    far = {k[4:]: v for k, v in ridge.items() if k.startswith("far_")}
    far["skip"] = np.zeros(len(far["kind"]), "f")
    far["jitter"] = np.ones(len(far["kind"]), "f")
    if not np.allclose(r.v[::31, (0, 61, 122)], data["ribbon"], atol=0.001, rtol=0):
        raise ValueError("植被与赛道坐标不一致，需要用当前 edge.npz 复建林缘数据")
    original = list(_groups(scene, data))
    distant = list(_groups(scene, far))
    root = group(scene.collection, _TITLE)
    library, models = _library(root)
    for obj, idx, ranges in original:
        _near(obj, library, data, idx, ranges)
    for obj, idx, _ in distant:
        # 保留测绘点和航拍分支，仅让可见坡面使用无自发光的同源简化网格。
        _near(obj, library, far, idx, (0.0, 0.0, 1730.0))
        colors = obj.data.attributes["variation"]
        current = get(colors.data, "vector", (len(idx), 3))
        change = far["kind"][idx] >= 0
        current[change] = 0.32 * current[change] + 0.68 * far["dye"][idx[change]]
        attribute(obj.data, "variation", "FLOAT_VECTOR", "POINT", current, "vector")
    edge = group(root, "21   /   Forest edge • ground cover and young stems")
    rng = np.random.default_rng(2330482)
    for kind in np.unique(data["extra_kind"]):
        idx = np.flatnonzero(data["extra_kind"] == kind)
        low = kind >= 18
        model = models[kind if low else kind + 2]
        specimen(
            edge,
            model,
            data["extra_root"][idx],
            data["extra_size"][idx],
            data["extra_tilt"][idx],
            data["extra_dye"][idx],
            80.0 if low else 246.0,
            rng,
            0.009 if low else 0.035,
            taper=23.0 if low else 46.0,
        )
        ob = edge.objects[-1]
        ob["Woodland accents"] = len(idx)
        if not low:
            _near(ob, library, data, idx, _SCRUB, extra=True)
    _middle_slope(scene, root, ridge, rng, models)
    _skyline(scene, root)
    scene["Eifel / Woodland distant crowns"] = int(np.count_nonzero(far["kind"] >= 0))
    count = int(np.count_nonzero(data["kind"] >= 0))
    scene["Eifel / Woodland candidates"] = count
    scene["Eifel / Woodland accents"] = len(data["extra_root"])
    scene["Eifel / Woodland prototypes"] = len(models)
    log(
        "Mixed woodland",
        count,
        "surveyed markers,",
        len(data["extra_root"]),
        "understorey details",
        len(ridge["root"]),
        "secondary woodland crowns",
    )
    return root
