"""驾驶视点可见的跨线桥、计时桁架和 T13。

所有尺寸按米。沿用 furniture 的分组、Tint、字体和 ENU 坐标。
参考资料、实拍日期及近似项见 work/finish/gates/README.md。
"""

from __future__ import annotations

import itertools
import os
from pathlib import Path

import furniture as ft
import numpy as np
from furniture import UP, unit

# 每张面沿局部横轴、纵轴布线，正面朝二者叉积方向。
ROOT = Path(__file__).resolve().parents[1]
UV = np.array([[0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0]])
PAINT, ZINC, INOX, CAST, GLASS, CELL, VINYL, RUBBER, WALL, DAMP, CHEEK = range(11)
RENDER, PANE = range(11, 13)
SILVER, GREY, IRON, DARK = 0xB8BDBB, 0x747D7F, 0x41494C, 0x191D20
IVORY, RED = 0xECEBE4, 0xC72431
BAYS = (1091, 1306, 1521, 1736, 1951)
# 正面照从右向左量第二跨，负值在近端玻璃窗一侧。
CHARGERS = (-8.478, -2.486)
BRIDGES = {201: 263, 434: 528}
TRUSSES = {268: 428, 538: 704}


def survey(src):
    """按测绘文件的记录 ID 定位。同名标牌不能按对象名称搜索。"""
    with np.load(src) as raw:
        table = raw["structIndex"].reshape(-1, 4)
        data = raw["structFloat"]
        entries = {"outer": (raw["outer"].astype(float), raw["outerFlags"])}
        entries["bases"] = {
            side: np.column_stack((raw[key][:, :2], raw[key + "Base"]))
            for key, side in [("inner", -1), ("outer", 1)]
        }
    for uid in (
        *range(201, 710),
        *range(900, 2014),
        2482,
        2485,
        2490,
        *range(2493, 2752, 6),
        *range(3413, 3513),
        4528,
        6389,
        6433,
        6435,
        6438,
        6688,
    ):
        tag, start, size, _ = map(int, table[uid])
        arr = data[start : start + size].astype(float)
        if tag == ft.BOX:
            entries[uid] = arr.reshape(4, 3)
        elif tag == ft.TRI:
            entries[uid] = arr.reshape(3, 3)
        elif tag == ft.TEXT:
            entries[uid] = "".join(chr(int(k)) for k in arr[9:])
        elif tag == ft.GRID:
            entries[uid] = arr[1:].reshape(-1, int(arr[0]), 3)
    expected = {
        264: "Xiaomi SU7",
        429: "Audi Sport",
        529: "BILSTEIN",
        705: "NÜRBURGRING",
        1091: "T13",
        1306: "NÜRBURGRING",
        1521: "TEST & PERFORMANCE CENTER",
        1736: "NÜRBURGRING",
        1951: "T13",
    }
    for i, name in expected.items():
        if entries.get(i) != name:
            raise ValueError(f"跨线设施记录 {i} 与 edge-bars.npz 不一致")
    if entries[2012].shape[1] != 14 or entries[2013].shape[1] != 8:
        raise ValueError("T13 场坪网格对应关系已更改")
    return entries


def old_units():
    """只替换旧光伏排布、五个封死开口的装饰盒和两组估位的充电桩。"""
    ids = list(range(1975, 2009))
    for end in BAYS:
        ids.extend(range(end - 139, end - 11))
        ids.extend(range(end - 7, end - 2))
    return ids


def match_units(vertices, units):
    """按 float32 八角点同时匹配，避免误删同分组里的墙、路肩和护栏。"""
    if len(vertices) % 8:
        return []
    return [
        i
        for i, box in enumerate(np.asarray(vertices, "f").reshape(-1, 8, 3))
        if box.tobytes() in units
    ]


def retire_units(scene, rec, ids=None):
    import bmesh

    selected = list(ids) if ids is not None else old_units()
    if not selected:
        return 0
    old = ft.box_vertices([rec[i] for i in selected]).astype("f")
    keys = {a.tobytes() for a in old}
    groups = np.floor(old.mean(axis=1)[:, :2] / 225.0).astype(int)
    names = {f"Structure / {x} {y}" for x, y in groups}
    found = []
    for ob in scene.objects:
        if ob.name.split(".")[0] not in names or ob.type != "MESH":
            continue
        vertices = np.empty((len(ob.data.vertices), 3), "f")
        ob.data.vertices.foreach_get("co", vertices.ravel())
        idx = match_units(vertices, keys)
        if idx:
            found.append((ob, idx))
    count = sum(len(indices) for _, indices in found)
    if not count:
        print("[gates] 未载入旧件或已换装，省略移除步骤", flush=True)
        return 0
    if count != len(keys):
        raise ValueError(f"旧件精准匹配 {count}/{len(keys)}，未改动原网格")
    for ob, indices in found:
        bm = bmesh.new()
        try:
            bm.from_mesh(ob.data)
            bm.verts.ensure_lookup_table()
            picked = [bm.verts[i * 8 + j] for i in indices for j in range(8)]
            bmesh.ops.delete(bm, geom=picked, context="VERTS")
            bm.to_mesh(ob.data)
            ob.data.update()
        finally:
            bm.free()
    return count


class Parts:
    """与原工程的 box_vertices、mesh、labels 直接对接，每处仅分箱体和面片。"""

    def __init__(self, name):
        self.name = name
        self.boxes, self.faces, self.words = [], [], []
        self.face_uv = {}
        self.grades = {}

    def box(self, c, x, y, z, colour, mat=ZINC):
        self.boxes.append(((c, x, y, z), colour, mat))

    def post(self, a, b, width, colour=GREY, mat=ZINC):
        w = b - a
        v = unit(
            np.cross(w, UP if abs(unit(w)[2]) < 0.98 else np.array([0.0, 1.0, 0.0]))
        )
        self.box((a + b) * 0.5, v * width, unit(np.cross(w, v)) * width, w, colour, mat)

    def sheet(self, c, u, v, colour, mat=PAINT):
        self.faces.append((c + (UV - 0.5) @ np.array([u, v]), colour, mat))

    def polygon(self, points, colour, mat=PAINT):
        # 凸偶边形铺成四边形，避免退化的三角扇和重叠的中心点。
        for j in range(len(points) // 2 - 1):
            self.faces.append((points[[j, j + 1, -j - 2, -j - 1]], colour, mat))

    def disc(self, c, u, v, r, colour, mat=PAINT, count=32):
        a = (2 * np.pi / count) * np.arange(count)[:, None]
        self.polygon(c + r * (u * np.cos(a) + v * np.sin(a)), colour, mat)

    def bolt(self, c, u, v, r=0.016):
        # 螺帽带倒角，斜阳下能沿金属棱形成一圈断续高光。
        n = unit(np.cross(u, v))
        a = (np.pi / 3) * np.arange(6)[:, None]
        radial = (u * np.cos(a) + v * np.sin(a)) * r
        rim, cap = c + radial * 1.12, c + radial * 0.79 + n * (r * 0.51)
        for k in range(6):
            self.faces.append(([rim[k - 1], rim[k], cap[k], cap[k - 1]], GREY, ZINC))
        self.polygon(cap, SILVER, INOX)

    def label(self, c, u, v, title, colour=IVORY, bold=0.006, shear=0.0):
        # 抵消 furniture.labels 的默认留白，传入宽高均是字形外框。
        # 坡面上的水平向量略微上仰。先在牌面内正交化，防止 Blender
        # 分解矩阵时将斜切变换当成旋转，使宽字牌的一端穿入墙内。
        v = unit(np.cross(np.cross(u, v), u)) * np.linalg.norm(v)
        a = np.r_[c, u / 0.94, v / 0.845, [ord(letter) for letter in title]]
        self.words.append(((a, colour), bold, shear))

    def meshes(self):
        if self.boxes:
            boxes, colour, mat = zip(*self.boxes)
            boxes = np.asarray(boxes)
            verts = ft.box_vertices(boxes)
            quads = ft.box_indices(len(boxes))
            flip = np.repeat(np.linalg.det(boxes[:, 1:]) < 0.0, 6)
            quads[flip] = quads[flip, ::-1]
            yield (
                "Hardware",
                verts,
                quads,
                np.repeat(ft.srgb(colour), 8, axis=0),
                np.repeat(mat, 6),
            )
        if self.faces:
            verts, colour, mat = zip(*self.faces)
            quads = np.arange(len(verts) * 4).reshape(-1, 4)
            yield (
                "Surface",
                np.asarray(verts),
                quads,
                np.repeat(ft.srgb(colour), 4, axis=0),
                np.asarray(mat),
            )


def coated(name, tint, rough, metal, coat, rain=0.0):
    """板面沿重力方向有轻微流挂，涂层下仍能看出烤漆和镀锌件的粗糙度差。"""
    material = ft.material(name, tint, rough, metal, True)
    tree = material.node_tree
    bs = next(node for node in tree.nodes if node.type == "BSDF_PRINCIPLED")
    bs.inputs["Coat Weight"].default_value = coat
    bs.inputs["Coat Roughness"].default_value = max(0.09, rough * 0.72)
    if not rain:
        return material

    def node(kind, x, y):
        n = tree.nodes.new(kind)
        n.location = (x, y)
        return n

    link = tree.links.new
    position = node("ShaderNodeNewGeometry", -1350, -300)
    scale = node("ShaderNodeVectorMath", -1120, -300)
    scale.operation = "MULTIPLY"
    scale.inputs[1].default_value = (1.0, 1.0, 0.136)
    link(position.outputs["Position"], scale.inputs[0])
    noise = node("ShaderNodeTexNoise", -850, -300)
    for key, value in [("Scale", 6.1), ("Roughness", 0.58), ("Detail", 4.0)]:
        noise.inputs[key].default_value = value
    link(scale.outputs[0], noise.inputs["Vector"])
    paint = node("ShaderNodeMixRGB", -270, 265)
    paint.blend_type = "MULTIPLY"
    paint.inputs[0].default_value = rain
    link(bs.inputs["Base Color"].links[0].from_socket, paint.inputs[1])
    link(noise.outputs["Fac"], paint.inputs[2])
    link(paint.outputs[0], bs.inputs["Base Color"])
    gloss = node("ShaderNodeMapRange", -530, -86)
    gloss.inputs["To Min"].default_value = rough - rain * 0.4
    gloss.inputs["To Max"].default_value = rough + rain * 0.38
    link(noise.outputs["Fac"], gloss.inputs["Value"])
    link(gloss.outputs[0], bs.inputs["Roughness"])
    return material


def solar_glass():
    """每片单独布六列十行的暗蓝电池和导带，远处自动减弱缝线以免闪烁。"""
    mat = coated("T13 / anti-reflection glass", 0x202837, 0.307, 0.112, 0.088)
    tree = mat.node_tree
    bs = next(node for node in tree.nodes if node.type == "BSDF_PRINCIPLED")
    bs.inputs["Specular IOR Level"].default_value = 0.162
    link = tree.links.new

    def node(kind, x, y):
        n = tree.nodes.new(kind)
        n.location = (x, y)
        return n

    def op(kind, a, b, x, y):
        n = node("ShaderNodeMath", x, y)
        n.operation = kind
        link(a, n.inputs[0])
        if isinstance(b, float):
            n.inputs[1].default_value = b
        elif b is not None:
            link(b, n.inputs[1])
        return n.outputs[0]

    uv = node("ShaderNodeUVMap", -2010, -90)
    uv.uv_map = "Panel"
    split = node("ShaderNodeSeparateXYZ", -1820, -90)
    link(uv.outputs[0], split.inputs[0])
    lines = []
    for i, freq in enumerate([6.0, 10.0, 18.0]):
        y = -235 * i
        cells = op("MULTIPLY", split.outputs[i % 2], freq, -1630, y)
        mid = op("ADD", cells, 0.5, -1450, y)
        phase = op("FRACT", mid, None, -1270, y)
        seam = op("SUBTRACT", phase, 0.5, -1090, y)
        distance = op("ABSOLUTE", seam, None, -910, y)
        lines.append(op("LESS_THAN", distance, 0.014 if i == 2 else 0.009, -730, y))
    border = op("MAXIMUM", lines[0], lines[1], -545, -60)
    trace = op("MULTIPLY", lines[2], 0.4, -545, -395)
    grid = op("MAXIMUM", border, trace, -345, -88)
    camera = node("ShaderNodeCameraData", -720, -645)
    fade = node("ShaderNodeMapRange", -390, -570)
    fade.inputs["From Min"].default_value = 11.0
    fade.inputs["From Max"].default_value = 56.0
    fade.inputs["To Min"].default_value = 0.52
    fade.inputs["To Max"].default_value = 0.0
    link(camera.outputs["View Distance"], fade.inputs["Value"])
    strength = op("MULTIPLY", grid, fade.outputs[0], -145, -150)
    mix = node("ShaderNodeMixRGB", 35, 175)
    mix.inputs[2].default_value = tuple(ft.srgb(0x636E77)) + (1.0,)
    link(strength, mix.inputs[0])
    link(bs.inputs["Base Color"].links[0].from_socket, mix.inputs[1])
    link(mix.outputs[0], bs.inputs["Base Color"])
    # 组件下缘有很窄的积尘带，不能在整排组件上画锐利的白格。
    from blender_finish import mult, noise, plug, remap, tidy, world

    dust = noise(tree, world(tree), 4.8, 2.8)
    rim = remap(tree, split.outputs["Y"], 0.0, 0.059, 0.46, 0.0)
    film = mult(tree, mix.outputs[0], (1.44, 1.32, 1.19), rim)
    rough = remap(tree, dust, 0.26, 0.76, 0.236, 0.323)
    plug(tree, film, bs.inputs["Base Color"])
    plug(tree, op("ADD", rough, rim, 315, 190), bs.inputs["Roughness"])
    tidy(tree)
    return mat


def gallery_finish(glazed=False):
    """玻璃和外墙沿用原来的分件颜色。只给测试中心添加光泽和雨渍。"""
    from blender_finish import (
        bump,
        channels,
        make,
        mult,
        noise,
        plug,
        remap,
        tidy,
        uvmap,
        world,
    )

    if glazed:
        mat = coated("T13 / smoked vision panels", 0x263940, 0.16, 0.34, 0.43)
    else:
        mat = ft.material("T13 / exterior render", 0xD1CFC8, 0.78, 0.0, True)
    tree = mat.node_tree
    bs = next(node for node in tree.nodes if node.type == "BSDF_PRINCIPLED")
    colour = bs.inputs["Base Color"].links[0].from_socket
    pos = world(tree)
    scale = make(tree, "ShaderNodeVectorMath")
    scale.operation = "MULTIPLY"
    plug(tree, pos, scale.inputs[0])
    scale.inputs[1].default_value = (1.0, 1.0, 0.136)
    runoff = noise(tree, scale.outputs[0], 5.9, 4.2)
    if glazed:
        # 玻璃反射沿用实景光照，止水胶条下沿有一条浅色窄带。
        height = channels(tree, uvmap(tree, "Panel"))[1]
        tint = remap(tree, height, 0.067, 0.843, 0.59, 1.18)
        colour = mult(tree, colour, tint)
        colour = mult(tree, colour, remap(tree, height, 0.84, 1, 1, 0.56))
        rough = remap(tree, runoff, 0.32, 0.69, 0.099, 0.216)
    else:
        stain = noise(tree, pos, 1.35, 4.2, 0.61)
        colour = mult(tree, colour, remap(tree, stain, 0.208, 0.68, 0.794, 1.055))
        colour = mult(tree, colour, remap(tree, runoff, 0.265, 0.535, 0.87, 1.0))
        rough = remap(tree, stain, 0.2, 0.73, 0.66, 0.85)
        grit = noise(tree, pos, 81.0, 2.82)
        plug(tree, bump(tree, grit, 0.39, 0.0023), bs.inputs["Normal"])
    plug(tree, colour, bs.inputs["Base Color"])
    plug(tree, rough, bs.inputs["Roughness"])
    tidy(tree)
    return mat


def finishes():
    concrete = ft.concrete_shader()
    concrete.name = "Ring / bridge abutment  ·  lime run-off"
    return [
        coated("Lift gates / powder coat", GREY, 0.54, 0.14, 0.12, 0.24),
        coated("Bridge / dull zinc", GREY, 0.49, 0.65, 0.1, 0.31),
        coated("Bridge / cut steel", SILVER, 0.31, 0.81, 0.14, 0.19),
        concrete,
        coated("T13 / dark solar control glazing", 0x304348, 0.21, 0.24, 0.51, 0.105),
        solar_glass(),
        coated("Bridge / screen print", DARK, 0.59, 0.02, 0.09, 0.127),
        ft.material("T13 / cable insulation", DARK, 0.76, 0.015, True, 52.0),
        stripe_finish(),
        pier_finish(),
        pit_cheek_finish(),
        gallery_finish(),
        gallery_finish(True),
    ]


def surround(part, c, u, w, h, colour=GREY, screw_pitch=1.42):
    """包边、上下折线、铆钉和压在原牌面以外的独立安装夹。"""
    n = unit(np.cross(u, UP))
    for sign in (-1, 1):
        line = c + UP * (sign * (h * 0.5 - 0.018))
        part.box(line - n * 0.029, u * (w + 0.012), n * 0.091, UP * 0.038, colour)
        part.box(
            c + u * (sign * (w * 0.5 - 0.012)) - n * 0.033,
            u * 0.037,
            n * 0.095,
            UP * h,
            colour,
        )
        for x in np.linspace(
            -w * 0.5 + 0.122, w * 0.5 - 0.122, int(w / screw_pitch) + 2
        ):
            part.bolt(line + u * x + n * 0.017, u, UP, 0.0135)


def clearance(part, c, u, r=0.235):
    # 桥底限高牌是按现场外观估计的装饰图形，不作为道路限高信息。
    n = unit(np.cross(u, UP))
    part.box(c - n * 0.083, u * 0.086, n * 0.16, UP * 0.38, GREY)
    part.disc(c, u, UP, r, 0xB82326)
    part.disc(c + n * 0.003, u, UP, r * 0.813, 0xE5E3D7)
    part.label(c + n * 0.006, u * (r * 1.25), UP * (r * 0.45), "4,5", 0x282C2E, 0.011)
    for sign in (-1, 1):
        v = UP * sign
        part.sheet(c + v * (r * 0.552) + n * 0.005, u * (r * 0.26), v * (r * 0.1), DARK)


def sponsor(part, rec, key):
    """参考实拍的文字、色块和在版面中的比例，不载入商标贴图。"""
    origin, axis, _, vertical = rec[key]
    u = unit(axis)
    out = unit(np.cross(u, UP))
    w, h = np.linalg.norm(axis), np.linalg.norm(vertical)
    c = origin + out * 0.128
    if key == 263:
        colour, h = 0x131517, 2.21
        c += UP * 0.503
    elif key == 528:
        colour, h = 0x313946, 2.34
        c += UP * 0.559
    elif key == 428:
        colour = 0x1B1C20
        # 跨到两侧立柱，原白面板只覆住中间 21.8 米。
        left, right = rec[268][0], rec[283][0]
        span = np.dot(right - left, u)
        c += u * np.dot((left + right) * 0.5 - origin, u)
        w, h = span + 1.065, 2.236
    else:
        colour = 0x272D31
    part.box(c - out * 0.058, u * (w + 0.004), out * 0.116, UP * h, colour, VINYL)
    surround(part, c, u, w, h, 0x5C6264)
    for x in np.linspace(-w / 2, w / 2, int(w / 2.58) + 1)[1:-1]:
        part.sheet(
            c + out * 0.0025 + u * x, u * 0.011, UP * (h - 0.088), 0x363838, VINYL
        )
    ink = c + out * 0.006
    if key == 263:
        # 2025 年正面为白色小方标、浅色车名和偏金黄的斜体尾字。
        icon = ink - u * 7.84
        arcs = []
        for j in range(4):
            a = np.linspace(j * np.pi / 2, (j + 1) * np.pi / 2, 7)
            centre = np.sign([np.cos(a[3]), np.sin(a[3])]) * 0.368
            arcs.extend(
                icon
                + (0.322 * np.cos(a) + centre[0])[:, None] * u
                + (0.322 * np.sin(a) + centre[1])[:, None] * UP
            )
        part.polygon(np.array(arcs), 0xF2F0EB, VINYL)
        part.label(icon + out * 0.008, u * 0.932, UP * 0.59, "mi", 0x151719, 0.023)
        part.label(ink - u * 3.058, u * 6.25, UP * 0.91, "xiaomi", 0xF2F2EE, 0.017)
        part.label(ink + u * 2.05, u * 2.99, UP * 0.94, "SU7", 0xDCE0E5, 0.013, 0.074)
        part.label(ink + u * 5.79, u * 3.93, UP * 0.932, "Ultra", 0xF2B765, 0.01, 0.31)
    elif key == 528:
        part.label(ink, u * 11.69, UP * 1.17, "WAY AHEAD.", 0xE7E6DF, 0.012)
        for x in (-8.726, 8.726):
            logo = ink + u * x
            part.sheet(logo, u * 3.36, UP * 0.835, 0x0079AF, VINYL)
            part.label(
                logo - u * 0.443 + out * 0.008,
                u * 2.16,
                UP * 0.42,
                "BILSTEIN",
                IVORY,
                0.008,
            )
            gold = logo + u * 1.255 + out * 0.004
            part.sheet(gold, u * 0.85, UP * 0.835, 0xF3D245)
            slant = UP * 0.88 + u * 0.46
            cross = u * 0.88 - UP * 0.46
            part.sheet(gold + out * 0.006, cross * 0.108, slant * 0.727, 0x20232A)
            part.sheet(gold + out * 0.008, cross * 0.038, slant * 0.718, 0xC3CAD0)
            for j in range(4):
                part.sheet(
                    gold + slant * ((j - 1.5) * 0.132) + out * 0.011,
                    cross * 0.311 + slant * 0.071,
                    slant * 0.064,
                    0x252933,
                )
    elif key == 428:
        part.sheet(ink - u * 5.64, u * 1.804, UP * 1.501 + u * 0.775, 0xCD122A, VINYL)
        part.label(
            ink + u * 1.494, u * 11.386, UP * 1.318, "Audi Sport", 0xD3132C, 0.013
        )
        clearance(part, c + out * 0.04 - UP * (0.5 * h - 0.088) - u * 3.6, u, 0.249)
    else:
        part.label(ink - u * 0.52, u * 10.11, UP * 0.76, "NÜRBURGRING", IVORY, 0.012)
        part.sheet(ink + u * 7.59, u * 1.928, UP * 1.354, 0xBB1E27, VINYL)
        part.label(
            ink + u * 7.59 + out * 0.006, u * 1.34, UP * 0.684, "T13", IVORY, 0.018
        )


def camera_box(part, c, u):
    """黑色罩壳、遮光檐、光学窗口和接线盒。"""
    out = unit(np.cross(u, UP))
    part.box(c, u * 0.404, out * 0.409, UP * 0.209, 0x6A7173)
    part.box(c + UP * 0.114 + out * 0.04, u * 0.442, out * 0.568, UP * 0.031, 0x949997)
    front = c + out * 0.211
    part.sheet(front, u * 0.377, UP * 0.182, 0x131719)
    part.disc(front + out * 0.004, u, UP, 0.077, 0x566163, INOX, 16)
    part.disc(front + out * 0.009, u, UP, 0.058, 0x0B1A21, GLASS, 16)
    for sign in (-1, 1):
        part.bolt(front + u * (0.151 * sign), u, UP, 0.012)


def pier_finish():
    """桥台以护栏落脚标高估计地面，湿痕高度随混凝土孔隙和排水变化。"""
    mat = ft.concrete_shader()
    mat.name = "Ring / pier  ·  ground moisture and lichen"
    tree = mat.node_tree
    link = tree.links.new
    bs = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")

    def node(kind, x, y):
        n = tree.nodes.new(kind)
        n.location = x, y
        return n

    def mapped(value, bounds, output, x, y):
        m = node("ShaderNodeMapRange", x, y)
        m.clamp = True
        for key, default in zip(
            ("From Min", "From Max", "To Min", "To Max"), (*bounds, *output)
        ):
            m.inputs[key].default_value = default
        link(value, m.inputs["Value"])
        return m.outputs[0]

    uv = node("ShaderNodeUVMap", -1840, 1260)
    uv.uv_map = "ApronHeight"
    z = node("ShaderNodeSeparateXYZ", -1620, 1260)
    link(uv.outputs[0], z.inputs[0])
    position = node("ShaderNodeNewGeometry", -1880, 910)
    stains = []
    for i, scale in enumerate((1.275, 9.46)):
        noise = node("ShaderNodeTexNoise", -1590, 957 - i * 361)
        noise.inputs["Scale"].default_value = scale
        noise.inputs["Detail"].default_value = 4.5
        noise.inputs["Roughness"].default_value = 0.699
        link(position.outputs["Position"], noise.inputs["Vector"])
        stains.append(noise.outputs["Fac"])
    edge = mapped(stains[0], (0.26, 0.74), (-0.772, 0.641), -1370, 952)
    height = node("ShaderNodeMath", -1160, 1180)
    height.operation = "ADD"
    link(z.outputs["Y"], height.inputs[0])
    link(edge, height.inputs[1])
    wet = mapped(height.outputs[0], (0.297, 2.172), (0.948, 0.0), -935, 1205)
    moss = mapped(stains[1], (0.428, 0.719), (0.0, 0.845), -1160, 819)
    amount = node("ShaderNodeMath", -717, 897)
    amount.operation = "MULTIPLY"
    link(wet, amount.inputs[0])
    link(moss, amount.inputs[1])
    paint = node("ShaderNodeMixRGB", -491, 914)
    paint.blend_type = "MULTIPLY"
    link(wet, paint.inputs[0])
    link(bs.inputs["Base Color"].links[0].from_socket, paint.inputs[1])
    paint.inputs[2].default_value = (0.436, 0.452, 0.38, 1.0)
    green = node("ShaderNodeMixRGB", -278, 902)
    link(amount.outputs[0], green.inputs[0])
    link(paint.outputs[0], green.inputs[1])
    green.inputs[2].default_value = tuple(ft.srgb(0x495133)) + (1.0,)
    link(green.outputs[0], bs.inputs["Base Color"])
    link(mapped(wet, (0.0, 1.0), (0.835, 0.613), -480, 600), bs.inputs["Roughness"])
    return mat


def pier_patina(part, rec, side, start, c, u, wing):
    """小片旧封涂和手喷字迹。c 在原新增包面的外表面，贴花沿法线仅留毫米间距。"""
    feet = rec["bases"][side]
    grade = feet[np.argmin(np.linalg.norm(feet[:, :2] - c[:2], axis=1)), 2]
    # 翼墙外端埋入边坡，潮线略高于同侧桥下路肩。
    grade += 0.466 if wing else 0.139
    part.grades[len(part.boxes) - 1] = grade
    out = unit(np.cross(u, UP))
    base = c + UP * (grade - c[2])
    rng = np.random.default_rng(start + (20 if wing else 0) + side)
    # 薄薄的旧灰漆和边沿未盖净的污迹，保留前方模板缝。
    for _ in range(3 if wing else 2):
        p = base + u * rng.uniform(-1.72, 1.64) + UP * rng.uniform(0.721, 2.125)
        a = u * rng.uniform(0.244, 0.616) + UP * rng.uniform(-0.035, 0.019)
        b = UP * rng.uniform(0.131, 0.393)
        part.sheet(p + out * 0.0014, a, b, 0x7A776C, CAST)
        part.sheet(p + out * 0.0021 + UP * 0.013, a * 0.948, b * 0.935, 0x969588, CAST)

    def stroke(p, path, width, ink, gap):
        coords = np.asarray(path, float)
        nodes = p + coords[:, :1] * u + coords[:, 1:] * UP + out * gap
        for a, b in itertools.pairwise(nodes):
            delta = b - a
            cross = unit(np.cross(out, delta))
            broad = width * rng.uniform(0.813, 1.112)
            part.sheet(
                (a + b) * 0.5,
                delta + unit(delta) * (broad * 0.671),
                cross * broad,
                ink,
                CAST,
            )

    # 右侧翼墙留一抹旧蓝灰涂料，上方有几处褪色的折笔。
    feature = wing and side == 1 and start == 201
    if feature:
        at = base - u * 1.56 + UP * 0.626
        lines = [
            [
                (0.0, 0.0),
                (0.062, 0.666),
                (0.265, 0.763),
                (0.441, 0.361),
                (0.601, 0.802),
                (0.738, 0.13),
            ],
            [
                (0.824, 0.04),
                (0.871, 0.703),
                (1.358, 0.746),
                (1.219, 0.367),
                (0.968, 0.279),
                (1.405, -0.013),
            ],
            [
                (1.553, 0.084),
                (1.647, 0.808),
                (2.09, 0.714),
                (1.865, 0.515),
                (1.766, 0.429),
                (2.057, 0.117),
            ],
        ]
        for colour, width, gap in [(0x253135, 0.266, 0.0028), (0x435966, 0.16, 0.0036)]:
            for path in lines:
                stroke(at, path, width, colour, gap)
        stroke(
            at,
            [(0.04, 0.442), (0.634, 0.497), (1.385, 0.506), (1.941, 0.621)],
            0.047,
            0x71828A,
            0.0042,
        )
    count = 3 if feature else 1
    for k in range(count):
        scale = rng.uniform(0.241, 0.427) if feature else rng.uniform(0.158, 0.224)
        origin = base + u * (
            -1.252 + k * 0.967 if feature else rng.uniform(-1.561, 1.33)
        )
        origin += UP * (1.652 + 0.384 * k if feature else rng.uniform(1.13, 1.819))
        ink = (0x464746, 0x754941, 0x3D4A50)[k]
        for line in [
            [(0.0, 0.7), (0.57, 0.992), (0.061, 0.124), (0.938, 0.842), (0.612, 0.027)],
            [
                (0.884, 0.042),
                (1.37, 1.0),
                (1.13, 0.281),
                (1.87, 0.641),
                (1.315, 0.263),
                (1.823, 0.047),
            ],
            [(0.066, -0.09), (2.01, 0.021)],
        ]:
            stroke(origin, np.array(line) * scale, scale * 0.101, ink, 0.0031)


def concrete_span(part, rec, start):
    """桥面、挡板及翼墙全部使用既有梁和墩的真实坐标。"""
    key = BRIDGES[start]
    sponsor(part, rec, key)
    deck, across, _, height = rec[start]
    board, horizontal, _, _ = rec[key]
    t, n = unit(across), unit(horizontal)
    width = np.linalg.norm(across)
    front = board + t * 0.24
    front[2] = deck[2] + height[2] * 0.5
    centre = front + t * (width * 0.5)
    lower = front - UP * height[2]
    # 赛道方向的可见翼缘涂红，封闭式挡风板在两侧桥栏上重复。
    for sign in (-1, 1):
        edge = front + n * sign * 14.625
        part.box(
            edge - t * 0.066 - UP * 0.047,
            n * 6.725,
            t * 0.143,
            UP * 0.246,
            0x964048,
            PAINT,
        )
        for panel in range(5):
            p = front + n * sign * (11.92 + panel * 1.358)
            part.box(
                p + UP * 0.949 - t * 0.069,
                n * 1.347,
                t * 0.084,
                UP * 1.838,
                0x9CA29E,
                PAINT,
            )
            part.box(
                p - n * 0.656 + UP * 0.947 - t * 0.125,
                n * 0.064,
                t * 0.088,
                UP * 1.875,
                SILVER,
            )
            for h in (0.459, 0.931, 1.405, 1.852):
                part.box(
                    p + UP * h - t * 0.153, n * 1.354, t * 0.044, UP * 0.044, 0xA0A3A1
                )
        part.box(
            front + n * (sign * 10.535) - t * 0.115 + UP * 0.947,
            n * 1.62,
            t * 0.038,
            UP * 1.844,
            0x969A99,
            PAINT,
        )
    # 烟尘沉积的滴水沿、桥底管线、吊码、混凝土浇筑接头。
    part.box(
        lower + UP * 0.432 - t * 0.169,
        n * 22.661,
        t * 0.384,
        UP * 0.808,
        0xA8A798,
        CAST,
    )
    lower -= t * 0.36
    part.box(
        lower + UP * 0.113 - t * 0.027, n * 22.12, t * 0.059, UP * 0.203, 0x999B90, CAST
    )
    part.box(lower + UP * 0.031 - t * 0.082, n * 21.9, t * 0.083, UP * 0.071, 0x555C5B)
    for j, x in enumerate(np.linspace(-9.57, 9.57, 9)):
        part.box(
            lower + n * x + UP * 0.061 - t * 0.133,
            n * 0.058,
            t * 0.037,
            UP * 0.198,
            GREY,
        )
        part.bolt(lower + n * x + UP * 0.064 - t * 0.154, n, UP)
        part.sheet(
            centre + n * x - UP * 1.066, n * 0.016, t * (width - 0.082), 0x45463F, CAST
        )
        if j < 8:
            anchor = front + n * (x + 1.14) - t * 0.137
            part.box(anchor + UP * 0.136, n * 0.134, t * 0.202, UP * 1.57, IRON)
            part.post(
                anchor - t * 0.082 + UP * 0.571, anchor + t * 0.157 - UP * 0.205, 0.075
            )
    for k in range(4):
        pos, a, _, b = rec[start + 2 + k]
        cord = centre + t * np.dot(t, pos - centre)
        cord[2] = pos[2] - b[2] * 0.5
        for side in (-1, 1):
            part.box(
                cord + a * (side * 0.414),
                a * 0.125,
                n * 19.82,
                UP * 0.038,
                0x525349,
                CAST,
            )
    clearance(part, lower + UP * 0.308 - t * 0.163, n, 0.228)
    for side, uid in [(-1, start + 6), (1, start + 10)]:
        p, a, b, h = rec[uid]
        face = p - b * (side * 0.5)
        # 带模板接缝的桥台、支座和竖向排水管，避开护栏和下方道路。
        skin = face - b * side * 0.003
        part.box(skin, a * 0.996, n * 0.019, h * 0.996, 0xA6A394, DAMP)
        pier_patina(
            part, rec, side, start, skin - n * (side * 0.0095), -t * side, False
        )
        for x in (-0.345, -0.124, 0.124, 0.345):
            part.box(
                face + a * x - n * side * 0.02,
                t * 0.017,
                n * 0.014,
                h * 0.945,
                0x76766E,
                CAST,
            )
        for j in range(3):
            seam = face + UP * (j * 1.722 - 0.872) - n * side * 0.019
            part.box(seam, a * 0.996, n * 0.013, UP * 0.018, 0x74756E, CAST)
            for off in (-0.375, -0.152, 0.152, 0.375):
                part.disc(
                    seam + a * off + UP * 0.194 - n * side * 0.011,
                    t * side,
                    UP,
                    0.029,
                    0x63655F,
                    CAST,
                    10,
                )
        cap = rec[uid + 1][0]
        for x in (-0.325, 0.325):
            part.box(
                cap + a * x + UP * 0.408,
                t * 0.774,
                n * 1.426,
                UP * 0.188,
                0x373937,
                RUBBER,
            )
            part.box(
                cap + a * x + UP * 0.513, t * 0.871, n * 1.484, UP * 0.053, 0x636965
            )
        drain = face + a * 0.423 - n * side * 0.147
        part.box(drain - UP * 0.235, t * 0.124, n * 0.135, UP * 5.51, 0x515956)
        for level in (-1.4, 0.16, 1.72, 2.41):
            part.box(drain + UP * level, t * 0.18, n * 0.319, UP * 0.058, SILVER)
        wing, axis, thick, rise = rec[uid + 2]
        inward = unit(thick) * np.sign(np.dot(-side * n, thick))
        surface = wing + inward * (np.linalg.norm(thick) * 0.5 + 0.012)
        part.box(surface, axis * 0.992, inward * 0.019, rise * 0.978, 0xABA696, DAMP)
        pier_patina(
            part,
            rec,
            side,
            start,
            surface + inward * 0.0095,
            np.cross(UP, inward),
            True,
        )
        for x in (-0.327, -0.013, 0.291):
            part.box(
                surface + axis * x + inward * 0.015,
                unit(axis) * 0.014,
                inward * 0.012,
                rise * 0.962,
                0x746E63,
                CAST,
            )
    # 实拍中有摄像头吊装在桥下靠右一侧。
    camera = lower + n * 5.79 + t * 0.38 - UP * 0.242
    part.box(camera + UP * 0.169, n * 0.221, t * 0.26, UP * 0.151, 0x545955)
    camera_box(part, camera, n)


def truss(part, rec, start):
    key = TRUSSES[start]
    sponsor(part, rec, key)
    _, axis, route, _ = rec[start]
    t, n = unit(route), unit(axis)
    lower, _, across, _ = rec[start + 3]
    upper = rec[start + 4][0]
    width = np.linalg.norm(across)
    bay_count = round(width / 1.45)
    depth = np.linalg.norm(rec[start + 7][0] - lower)
    # 在上下弦杆间补水平斜撑、挂板和穿线槽，保持原门架位置及净高。
    for index, x in enumerate(np.linspace(-0.5, 0.5, bay_count + 1)):
        joint = lower + across * x
        for point in (joint, joint + upper - lower):
            part.box(point - t * 0.082, n * 0.235, t * 0.026, UP * 0.203, GREY)
            for sign in (-1, 1):
                part.bolt(point - t * 0.099 + n * (sign * 0.071), n, UP, 0.021)
        if index < bay_count:
            lo, hi = joint + UP * 0.037, joint + across / bay_count + UP * 0.037
            if index % 2:
                hi -= t * depth
            else:
                lo -= t * depth
            part.post(lo, hi, 0.058, 0x878F8F)
        if index % 3 == 0:
            part.box(
                joint - t * 0.292 - UP * 0.054, n * 0.068, t * 0.21, UP * 0.194, GREY
            )
    for dx, z, size, colour in (
        (0.265, 0.115, 0.061, IRON),
        (0.36, 0.116, 0.029, 0x2C2E2B),
    ):
        part.box(
            lower - t * dx - UP * z, n * (width - 0.025), t * size, UP * size, colour
        )
    for foot in (start, start + 15):
        p, _, _, _ = rec[foot]
        for post in (foot + 1, foot + 5):
            center, post_t, post_n, high = rec[post]
            base = rec[post + 1][0]
            part.box(base + UP * 0.103, n * 0.483, t * 0.473, UP * 0.027, 0x798080)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    part.bolt(
                        base + n * sx * 0.19 + t * sy * 0.183 + UP * 0.118, n, t, 0.028
                    )
            for f in (0.16, 0.48, 0.856):
                c = center + (f - 0.5) * high
                part.box(c, post_t * 1.18, post_n * 1.145, UP * 0.093, 0x626969)
                for sign in (-1, 1):
                    part.bolt(c - t * 0.136 + n * sign * 0.094, n, UP, 0.019)
        # 柱侧检修梯和防水接线箱。
        side = -1 if foot == start else 1
        rise = float(lower[2] - p[2] - 0.794)
        mid = p + UP * (rise * 0.5 + 0.803) + n * (side * 0.215)
        for direction in (-1, 1):
            part.box(
                mid + t * (direction * 0.254), n * 0.044, t * 0.049, UP * rise, SILVER
            )
        for z in np.arange(0.194, rise, 0.316):
            part.box(
                mid + UP * (z - rise * 0.5), n * 0.028, t * 0.528, UP * 0.028, GREY
            )
        cabinet = p - t * (depth * 0.5 + 0.15) + UP * 2.33
        part.box(cabinet, n * 0.592, t * 0.341, UP * 0.97, 0x878E8F)
        part.box(cabinet - t * 0.19, n * 0.57, t * 0.048, UP * 0.946, 0xA6AAA9)
        part.box(
            cabinet - t * 0.224 + n * 0.206, n * 0.031, t * 0.045, UP * 0.154, IRON
        )
        for h in np.linspace(-0.335, -0.234, 4):
            part.box(
                cabinet - t * 0.217 + UP * h, n * 0.336, t * 0.024, UP * 0.012, IRON
            )
    if key == 704:
        for i in (708, 709):
            head, _, _, _ = rec[i]
            camera_box(part, head - t * 0.244 - UP * 0.013, n)
            part.box(head + UP * 0.185, n * 0.354, t * 0.277, UP * 0.147, GREY)
        for uid in (2482, 2485):
            p, axis, _, height = rec[uid]
            u = unit(axis)
            surround(
                part,
                p + unit(np.cross(u, UP)) * 0.043,
                u,
                np.linalg.norm(axis),
                height[2],
                0x858887,
                1.07,
            )
    else:
        # 暗色幕板侧面压条接到现有立柱，下端延入立柱的竖向线缆护套。
        for foot in (start, start + 15):
            p = rec[foot][0].copy()
            p[2] = rec[key][0][2]
            anchor = p - t * (depth * 0.5 + 0.452)
            part.box(anchor, n * 0.129, t * 0.113, UP * 2.73, 0x959B9D)
            for h in (-1.166, -0.984, 0.984, 1.166):
                part.bolt(anchor - t * 0.057 + UP * h, n, UP, 0.025)
                part.box(
                    anchor + t * 0.221 + UP * h, n * 0.095, t * 0.443, UP * 0.077, GREY
                )


def charger_bays(tree, x, y, colour, wear):
    """把四个车位的旧漆写入原网格着色器，不叠放离地的独立贴花。"""
    from blender_finish import mix, op, remap

    def band(value, low, high, radius=0.012):
        enter = remap(tree, value, low - radius, low + radius, 0.0, 1.0)
        leave = remap(tree, value, high - radius, high + radius, 1.0, 0.0)
        return op(tree, "MINIMUM", enter, leave)

    # 以第二跨两组设备之间的中线为准，车挡在划线起点后方。
    spacing = (CHARGERS[1] - CHARGERS[0]) * 0.5
    centre = 23.0 + sum(CHARGERS) * 0.5
    dx = op(tree, "SUBTRACT", x, centre)
    repeat = op(tree, "PINGPONG", dx, spacing * 0.5)
    end = band(dx, -2 * spacing - 0.081, 2 * spacing + 0.081)
    mask = op(tree, "MULTIPLY", end, band(y, 4.59, 10.403))
    strength = op(tree, "MULTIPLY", mask, remap(tree, wear, 0.282, 0.641, 0.39, 0.864))
    separator = remap(tree, repeat, 0.024, 0.065, 1.0, 0.0)
    repeat = op(tree, "MULTIPLY", repeat, 2.29 / spacing)
    badge = op(tree, "MINIMUM", band(y, 5.04, 6.974), band(repeat, 0.407, 1.17))
    # 双脚插头和短线用矢量矩形表示。远景不拼写漫反射下不足一像素的字。
    pin = op(tree, "MINIMUM", band(y, 5.342, 5.78), band(repeat, 0.894, 1.017))
    plug = op(tree, "MINIMUM", band(y, 5.736, 6.26), band(repeat, 0.754, 1.17))
    cord = op(tree, "MINIMUM", band(y, 6.223, 6.672), band(repeat, 1.058, 1.17))
    white = op(
        tree,
        "MAXIMUM",
        op(tree, "MAXIMUM", pin, plug),
        op(tree, "MAXIMUM", cord, separator),
    )
    colour = mix(
        tree, colour, (0.384, 0.054, 0.052), op(tree, "MULTIPLY", strength, badge)
    )
    return mix(
        tree, colour, (0.78, 0.756, 0.669), op(tree, "MULTIPLY", strength, white)
    )


def apron_finish(blocks):
    """两块原场坪共享公制坐标。铺块接缝在远处逐渐减弱以免闪烁。"""
    from blender_finish import (
        bump,
        channels,
        make,
        mix,
        mult,
        noise,
        op,
        plug,
        remap,
        tidy,
        uvmap,
        world,
    )

    name = "charger paving" if blocks else "maintenance lane"
    base = 0x99968E if blocks else 0x646465
    mat = ft.material("T13 / " + name, base, 0.79, 0.0)
    tree = mat.node_tree
    bs = next(node for node in tree.nodes if node.type == "BSDF_PRINCIPLED")
    uv = uvmap(tree, "T13 Apron")
    x, y, _ = channels(tree, uv)
    pos = world(tree)
    broad = noise(tree, pos, 0.419, 4.9, 0.636)
    stain = noise(tree, pos, 3.53, 3.7, 0.594)
    grit = noise(tree, pos, 73, 3.1)
    colour = tuple(ft.srgb(base))
    normal = bump(tree, grit, 0.49, 0.0038)
    if blocks:
        paver = make(tree, "ShaderNodeTexBrick", name="T13 / grey interlocking paving")
        paver.offset = 0.5
        paver.offset_frequency = 2
        plug(tree, uv, paver.inputs["Vector"])
        for channel, value in [
            ("Scale", 1.0),
            ("Brick Width", 0.332),
            ("Row Height", 0.166),
            ("Mortar Size", 0.004),
            ("Mortar Smooth", 0.82),
            ("Color1", (0.213, 0.204, 0.188)),
            ("Color2", (0.396, 0.369, 0.328)),
            ("Mortar", (0.089, 0.088, 0.081)),
        ]:
            plug(tree, value, paver.inputs[channel])
        distance = make(tree, "ShaderNodeCameraData").outputs["View Distance"]
        nearby = remap(tree, distance, 9.0, 78.0, 0.916, 0.18)
        colour = mix(tree, colour, paver.outputs["Color"], nearby)
        height = op(tree, "MULTIPLY", paver.outputs["Fac"], nearby)
        normal = bump(tree, height, 0.58, 0.005, normal)
        normal.node.invert = True
        colour = charger_bays(tree, x, y, colour, grit)
    else:
        # 一道有轻微错口的摊铺冷缝，略深的留水带只跟随可见的沿墙一侧。
        wander = remap(tree, stain, 0.2, 0.8, -0.037, 0.037)
        joint = op(tree, "ADD", x, op(tree, "MULTIPLY", y, 0.117))
        joint = op(tree, "ADD", joint, wander)
        colour = mult(tree, colour, remap(tree, joint, 5.604, 5.652, 0.942, 1.053))
        gap = op(tree, "ABSOLUTE", op(tree, "SUBTRACT", joint, 5.628), 0)
        colour = mult(tree, colour, remap(tree, gap, 0.009, 0.043, 0.54, 1.0))
        start = remap(tree, x, -12.1, -11.3, 0, 1)
        finish = remap(tree, x, 103.6, 104.1, 1, 0)
        along = op(tree, "MINIMUM", start, finish)
        foot = op(tree, "ABSOLUTE", y, 0)
        damp = remap(tree, foot, 0.06, 0.753, 0.43, 1.0)
        colour = mult(tree, colour, damp, along)
        # 窄槽排水沟只随近端墙基，避开服务门的踏步。
        drain = op(tree, "ABSOLUTE", op(tree, "SUBTRACT", y, 0.654), 0)
        slot = remap(tree, drain, 0.017, 0.055, 0.41, 1.0)
        limit = op(tree, "MINIMUM", start, remap(tree, x, 8.729, 8.751, 1, 0))
        colour = mult(tree, colour, slot, limit)
    # 近窗的一道白漆从墙根延伸到车位外缘，跨两块实测网格。两边同一 UV。
    line_x = 23 + CHARGERS[0] - 0.5 * (CHARGERS[1] - CHARGERS[0])
    dist = op(tree, "ABSOLUTE", op(tree, "SUBTRACT", x, line_x), 0)
    end = remap(tree, y, 4.6, 4.62, 1.0, 0.0)
    start = remap(tree, y, 0.15, 0.174, 0.0, 1.0)
    white = op(
        tree,
        "MULTIPLY",
        remap(tree, dist, 0.024, 0.065, 1.0, 0.0),
        op(tree, "MINIMUM", start, end),
    )
    colour = mix(
        tree,
        colour,
        (0.78, 0.756, 0.669),
        op(tree, "MULTIPLY", white, remap(tree, grit, 0.282, 0.641, 0.39, 0.864)),
    )
    colour = mult(tree, colour, remap(tree, broad, 0.24, 0.728, 0.56, 1.332))
    colour = mult(tree, colour, remap(tree, stain, 0.268, 0.681, 0.768, 1.189))
    colour = mult(tree, colour, remap(tree, grit, 0.225, 0.763, 0.745, 1.235))
    plug(tree, colour, bs.inputs["Base Color"])
    plug(tree, remap(tree, broad, 0.29, 0.662, 0.593, 0.871), bs.inputs["Roughness"])
    plug(tree, normal, bs.inputs["Normal"])
    tidy(tree)
    return mat


def gallery_frame(rec, end):
    """原铭牌位于墙外 153 毫米，面层向外包住旧勒脚。"""
    edge, along, depth, _ = rec[end - 2]
    t, n = unit(along), unit(depth)
    return edge + UP * 0.57 - n * 0.256, t, n


def dress_apron(scene, rec):
    """场坪不依赖 Service lane 的顺序。逐点匹配后保留原顶点、材质槽和 Tint。"""
    from blender_road import corner_uv, get

    c, t, n = gallery_frame(rec, BAYS[0])
    axis = np.stack((unit(t[:2]), -n[:2]), axis=1)
    grids = {uid: rec[uid].reshape(-1, 3).astype("f") for uid in (2012, 2013)}
    found = 0
    for ob in scene.objects:
        if ob.type != "MESH" or not ob.name.startswith("Service lane / "):
            continue
        mesh = ob.data
        for uid, expected in grids.items():
            if len(mesh.vertices) != len(expected):
                continue
            points = get(mesh.vertices, "co", expected.shape)
            if not np.array_equal(points, expected):
                continue
            loop = get(mesh.loops, "vertex_index", (len(mesh.loops),), "i")
            uv = (points[:, :2] - c[:2]) @ axis
            corner_uv(mesh, "T13 Apron", uv[loop])
            mesh.materials[0] = apron_finish(uid == 2013)
            found += 1
    return found


def apron_height(rows, xy):
    """对场坪原四边形按两片三角形插值；双层交界取上层，保证护桩落地。"""
    q = np.stack([rows[:-1, :-1], rows[1:, :-1], rows[1:, 1:], rows[:-1, 1:]], axis=2)
    q = q.reshape(-1, 4, 3)
    ok = np.all(
        (xy >= q[:, :, :2].min(axis=1) - 0.001)
        & (xy <= q[:, :, :2].max(axis=1) + 0.001),
        axis=1,
    )
    elevations = []
    for quad in q[ok]:
        for i, j in [(1, 2), (2, 3)]:
            a, b, c = quad[[0, i, j]]
            coeffs = np.column_stack((b - a, c - a))
            if abs(np.linalg.det(coeffs[:2])) < 1.0e-8:
                continue
            w = np.linalg.solve(coeffs[:2], xy - a[:2])
            if w.min() >= -1.0e-5 and w.sum() <= 1.00001:
                elevations.append(a[2] + coeffs[2] @ w)
    return max(elevations, default=-np.inf)


def ground(rec, p):
    z = max(apron_height(rec[i], p[:2]) for i in (2012, 2013))
    if not np.isfinite(z):
        raise ValueError("测试中心设备不在实测场坪内")
    return np.r_[p[:2], z]


def charger(part, rec, xy, t, n):
    """两台四百千瓦桩及线缆，设备落点在官方照片的第二跨。"""
    pos = ground(rec, xy)
    part.box(pos - UP * 0.007, t * 1.48, n * 1.086, UP * 0.253, 0x92948C, CAST)
    part.box(pos + UP * 1.297, t * 0.992, n * 0.701, UP * 2.404, 0xE6E5DF, PAINT)
    part.box(pos + UP * 2.512, t * 1.058, n * 0.785, UP * 0.092, DARK, PAINT)
    part.box(pos + UP * 0.198, t * 1.052, n * 0.724, UP * 0.197, IRON)
    face = pos - n * 0.369
    for sign in (-1, 1):
        part.box(
            face + t * sign * 0.478 + UP * 1.387,
            t * 0.053,
            n * 0.081,
            UP * 2.164,
            0x9B9F9E,
        )
        for h in np.linspace(0.413, 2.189, 16):
            part.box(
                pos + t * (sign * 0.502) + UP * h,
                t * 0.031,
                n * 0.495,
                UP * 0.035,
                0xA6ABAA,
            )
        ear = face + t * sign * 0.422 + UP * 2.225
        part.box(ear, t * 0.18, n * 0.167, UP * 0.245, DARK, PAINT)
        # 弯垂电缆采用分段圆滑轨迹，端部有独立深蓝手柄。
        control = np.array(
            [
                [0.465, 2.248],
                [0.637, 2.188],
                [0.766, 1.451],
                [0.747, 0.711],
                [0.591, 0.433],
                [0.377, 0.512],
                [0.242, 1.124],
            ]
        )
        prev = None
        points = np.vstack([control[:1], control, control[-1:]])
        for k in range(len(control) - 1):
            a, b, c, d = points[k : k + 4]
            for x in (0.0, 0.25, 0.5, 0.75, 1.0):
                if x == 0 and prev is not None:
                    continue
                s, z = 0.5 * (
                    2 * b
                    + (c - a) * x
                    + (2 * a - 5 * b + 4 * c - d) * x * x
                    + (3 * (b - c) + d - a) * x**3
                )
                tip = face + t * (sign * s) + UP * z - n * 0.124
                if prev is not None:
                    part.post(prev, tip, 0.044, 0x191C21, RUBBER)
                prev = tip
        part.box(
            face + t * sign * 0.222 + UP * 1.22 - n * 0.117,
            t * 0.135,
            n * 0.263,
            UP * 0.244,
            0x28496A,
            PAINT,
        )
    part.sheet(face + UP * 1.72, -t * 0.852, UP * 1.31, 0xECEBE6, PAINT)
    part.label(
        face + UP * 2.001 - n * 0.01, -t * 0.697, UP * 0.21, "AVIA", RED, 0.016, 0.14
    )
    part.label(face + UP * 1.761 - n * 0.01, -t * 0.68, UP * 0.188, "VOLT", RED, 0.016)
    part.label(
        face + UP * 1.493 - n * 0.01, -t * 0.638, UP * 0.123, "400 kW", RED, 0.008
    )
    for side in (-1, 1):
        foot = ground(rec, pos + t * side * 1.037 - n * 0.712)
        part.box(foot + UP * 0.035, t * 0.21, n * 0.21, UP * 0.129, 0x878986)
        for i in range(7):
            part.box(
                foot + UP * (0.137 + i * 0.143),
                t * 0.114,
                n * 0.114,
                UP * 0.144,
                (IVORY, RED)[i % 2],
                PAINT,
            )
    return pos


def solar_rows(part, rec, end, rng):
    """沿实测台阶倾角布置面板。上四排十八块，下两排让开三列通道。"""
    backing, width, height, normal = rec[end - 139]
    t, slope, normal = unit(width), unit(height), unit(normal)
    pitch = np.linalg.norm(width) / 18.0
    step = np.linalg.norm(height) / 6.0
    centre = backing + normal * 0.162
    x0 = -0.5 * pitch
    palette = (0x111B29, 0x182331, 0x111A25, 0x172132, 0x1C2734, 0x161F2C)
    for row in range(6):
        c = centre + slope * step * (row - 2.5)
        spans = [(0, 7), (10, 18)] if row < 2 else [(0, 18)]
        for left, right in spans:
            axis = t * (pitch * (right - left))
            mid = c + t * (pitch * (left + right - 18) * 0.5)
            part.box(
                mid - normal * 0.158,
                axis,
                slope * (step - 0.008),
                normal * 0.191,
                0x2F383D,
            )
            for i in range(left, right):
                cell = c + t * ((i - 8.5) * pitch)
                u, v = t * (pitch - 0.016), slope * (step - 0.022)
                part.box(cell - normal * 0.028, u, v, normal * 0.124, 0x222B2F)
                # 压块公差反映在玻璃反光中。四角相对背板仍留 2 毫米以上。
                skew = rng.uniform(-0.0031, 0.0031, size=2)
                part.sheet(
                    cell + normal * 0.0395,
                    -u + normal * skew[0],
                    v + normal * skew[1],
                    palette[int(rng.integers(len(palette)))],
                    CELL,
                )
            for i in range(left, right + 1):
                outside = i in (left, right)
                rail = c + t * ((i - 9) * pitch)
                part.box(
                    rail + normal * 0.019,
                    t * (0.056 if outside else 0.019),
                    slope * step,
                    normal * 0.054,
                    0x757D83 if outside else 0x434D55,
                )
                if i % 2 == row % 2:
                    part.box(
                        rail + normal * 0.051,
                        t * 0.064,
                        slope * 0.073,
                        normal * 0.017,
                        0x8D938F,
                    )
            for side in [-1, 1] if row == 0 else [1]:
                line = mid + slope * (step * 0.5 * side)
                part.box(
                    line + normal * 0.022, axis, slope * 0.027, normal * 0.054, 0x495259
                )
            if row == 2:
                part.box(
                    mid + t * x0 - slope * (step * 0.5) + normal * 0.024,
                    t * (pitch * 3),
                    slope * 0.039,
                    normal * 0.071,
                    GREY,
                )
    # 仅在通道入口使用局部遮檐和侧墙，保留原来的混凝土台阶。
    top = centre + t * x0 - slope * step
    mid = centre - UP * 3.265 + t * x0
    foot = mid - unit(np.cross(t, UP)) * 5.02 + UP * 0.036
    n = unit(np.cross(t, UP))
    length = np.dot(top - foot, n)
    for side in (-1, 1):
        edge = t * (side * (1.5 * pitch - 0.055))
        start = foot + edge
        high = top + edge
        low = start + n * length
        rise = start + UP * 0.852
        part.faces.append(([start, low, high, rise], 0xA39F92, CAST))
        part.post(rise, high, 0.108, 0xADA897, CAST)
        part.box(
            (start + low) * 0.5 + UP * 0.11,
            t * 0.088,
            n * length,
            UP * 0.176,
            0x70695F,
            CAST,
        )
    part.box(
        foot + n * (length * 0.5) - UP * 0.084,
        t * (pitch * 3 - 0.06),
        n * length,
        UP * 0.143,
        DARK,
        CAST,
    )
    part.box(
        top - UP * 1.221 + n * 0.079,
        t * (pitch * 3 - 0.046),
        n * 0.188,
        UP * 2.506,
        0x171818,
        PAINT,
    )
    return top, t, n, pitch


def passage(part, top, t, n, pitch, outline):
    """沿五个入口用同一条测绘中心线绘制赛道轮廓。"""
    u = -t
    sign = top - UP * 0.682 - n * 0.496
    part.box(
        sign + n * 0.027,
        u * (pitch * 3 - 0.159),
        n * 0.059,
        UP * 1.264,
        0xB21C2D,
        VINYL,
    )
    part.box(
        sign + UP * 0.647 + n * 0.199,
        u * (pitch * 3 - 0.039),
        n * 0.538,
        UP * 0.091,
        GREY,
    )
    for k in (-1, 1):
        for m in (-1, 1):
            part.bolt(sign + t * k * 1.459 + UP * m * 0.538 - n * 0.005, u, UP, 0.02)
    path = sign - n * 0.017 + UP * 0.167 + outline[:, :1] * u + outline[:, 1:] * UP
    for a, b in itertools.pairwise(path):
        if np.linalg.norm(a - b) > 0.001:
            part.sheet(
                (a + b) * 0.5, (b - a) * 1.104, unit(np.cross(-n, b - a)) * 0.026, IVORY
            )
    part.label(
        sign - n * 0.023 - UP * 0.303,
        u * 1.601,
        UP * 0.228,
        "nürburgring",
        IVORY,
        0.009,
    )


def gallery_base(part, rec, c, t, n, bay):
    """实测坡度在各跨不同，勒脚下缘沿场坪逐段插入地面。"""
    height = (0.13, 0.224, 0.17, 0.17, 0.17)[bay]
    depth = 0.012 if bay < 2 else 0.055
    row = [ground(rec, c + t * x - n * depth) for x in np.linspace(-11.399, 11.399, 19)]
    tone = (0x727473, 0x848580, 0x666A6C, 0x636867, 0x6D706D)[bay]
    for a, b in itertools.pairwise(row):
        part.faces.append(
            (
                [b - UP * 0.073, a - UP * 0.073, a + UP * height, b + UP * height],
                tone,
                RENDER,
            )
        )
        part.sheet(
            (a + b) * 0.5 + UP * height - n * 0.002,
            a - b,
            UP * 0.018,
            0x555853,
            RENDER,
        )
    if bay == 1:
        # 充电设备后方的批灰分界和白墙上沿滴水条。
        for h in (-2.218, -0.215):
            joint = c + UP * h - n * 0.018
            part.box(joint, t * 22.836, n * 0.043, UP * 0.027, 0xA7A8A3, RENDER)
            part.sheet(joint - UP * 0.027, -t * 22.831, UP * 0.015, 0x797D7A, RENDER)
    if bay == 0:
        for h in (-3.374, -0.504):
            part.sheet(
                c + UP * h - n * 0.007, -t * 22.729, UP * 0.018, 0x505454, RENDER
            )
        for x in (-5.598, -0.288, 5.575):
            part.sheet(
                c + t * x - n * 0.006 - UP * 1.943,
                -t * 0.014,
                UP * 2.831,
                0x646969,
                RENDER,
            )


def service_corner(part, rec, c, t, n):
    """实拍门旁的挂式灭火器及带翻盖的深色箱，远视仅保留能分辨的外形。"""
    u = -unit(t * [1, 1, 0])
    bin_base = ground(rec, c + t * 11.926 - n * 0.42)
    part.box(bin_base + UP * 0.455, u * 0.525, n * 0.486, UP * 0.981, 0x252526, RUBBER)
    part.box(bin_base + UP * 0.978, u * 0.605, n * 0.566, UP * 0.093, 0x353735, PAINT)
    part.box(bin_base + UP * 1.047, u * 0.566, n * 0.482, UP * 0.054, 0x222324, RUBBER)
    part.sheet(bin_base + UP * 0.682 - n * 0.247, u * 0.188, UP * 0.204, 0xA7AA9F)
    part.disc(bin_base + UP * 0.688 - n * 0.251, u, UP, 0.061, 0x3B7456, count=12)
    foot = ground(rec, c + t * 11.136 - n * 0.142)
    centre = foot + UP * 1.177
    part.box(centre + n * 0.099, u * 0.127, n * 0.124, UP * 0.484, IRON)
    # 玻璃门外是贴墙的圆瓶，短管自阀顶折回左侧卡扣。
    rim = np.arange(13)[:, None] * np.pi / 6.0
    ring = centre + 0.094 * (np.cos(rim) * u + np.sin(rim) * n)
    for a, b in itertools.pairwise(ring):
        part.faces.append(
            (
                [a - UP * 0.226, b - UP * 0.226, b + UP * 0.226, a + UP * 0.226],
                0xA62725,
                PAINT,
            )
        )
    for side in (-1, 1):
        part.disc(centre + UP * side * 0.227, u, n * side, 0.094, RED, count=12)
    part.box(centre + UP * 0.254, u * 0.173, n * 0.062, UP * 0.057, DARK)
    part.sheet(centre - n * 0.096, u * 0.102, UP * 0.175, 0xDDD9C3, VINYL)
    hose = [
        centre + u * dx + UP * dz
        for dx, dz in [(0.0, 0.259), (-0.127, 0.245), (-0.164, 0.16), (-0.082, -0.051)]
    ]
    for a, b in itertools.pairwise(hose):
        part.post(a, b, 0.018, 0x1C1A18, RUBBER)


def service_shutter(part, rec, c, t, n):
    """正面远照中央灰色开间与禁停牌，在 110 机位右边缘可见。"""
    u = -unit(t * [1, 1, 0])
    door = c - UP * 2.249 - n * 0.045
    part.box(door, u * 3.872, n * 0.092, UP * 3.609, 0x9B9992, RENDER)
    for sign in (-1, 1):
        part.box(
            door + u * 1.935 * sign - n * 0.025,
            u * 0.075,
            n * 0.125,
            UP * 3.698,
            0x686F71,
        )
    for k in range(1, 8):
        fold = door + UP * (1.796 - 0.451 * k) - n * 0.05
        part.sheet(fold, u * 3.815, UP * 0.018, 0x706F6B, RENDER)
    foot = ground(rec, c - n * 0.489)
    part.box(foot + UP * 0.028, u * 0.499, n * 0.34, UP * 0.151, 0x383C3E, RUBBER)
    part.box(foot + UP * 0.814, u * 0.047, n * 0.047, UP * 1.51, GREY)
    sign = foot + UP * 1.403 - n * 0.034
    part.disc(sign, u, UP, 0.298, 0xA3212B, VINYL)
    part.disc(sign - n * 0.004, u, UP, 0.232, 0x173D73, VINYL)
    part.sheet(sign - n * 0.008, (u - UP) * 0.386, (u + UP) * 0.036, 0xA3212B, VINYL)
    part.box(sign - UP * 0.419, u * 0.464, n * 0.038, UP * 0.158, 0xD8D6CB, PAINT)


def gallery_windows(part, rec, c, t, n):
    """第一跨的铝框玻璃、实芯下围板和临近充电位的低门槛。"""
    u = -unit(t * [1, 1, 0])
    # 四组三扇铝窗，按正面图宽度比例给中央卷门留约四米宽的开口。
    for j, x in enumerate((-8.624, -4.378, 4.378, 8.624)):
        center = c + t * x - n * 0.048 - UP * 2.008
        if j == 3:
            # 整组三个窗格共享水平门槛。门外原场坪向车道方向仍有坡度。
            step = ground(rec, center - u * 1.325 - n * 0.348)
            part.box(
                step - UP * 0.009, u * 1.485, n * 0.729, UP * 0.352, 0x9F9586, CAST
            )
            part.box(
                step + UP * 0.15 - n * 0.358,
                u * 1.478,
                n * 0.035,
                UP * 0.034,
                0xB6A899,
                CAST,
            )
            center[2] = step[2] + 0.168 + 1.334
        part.box(center, u * 4.075, n * 0.105, UP * 2.668, 0x22292C, PAINT)
        for s in (-1, 1):
            frame = center + u * s * 2.022 - n * 0.052
            part.box(frame, u * 0.066, n * 0.079, UP * 2.689, 0x2B3232, PAINT)
        for i in range(3):
            pane = center - u * ((i - 1) * 1.325) - n * 0.061
            door = i == 2 and j == 3
            glass = pane if door else pane + UP * 0.506
            tint = (0x2E3E47, 0x24373B, 0x30414B, 0x27363F)[(i + 2 * j) % 4]
            tilt = n * (0.0041 * np.sin(3.13 * j + 4.83 * i))
            part.sheet(
                glass,
                u * 1.206 + tilt,
                UP * (2.442 if door else 1.435),
                0x475453 if door else tint,
                PANE,
            )
            # 窄黑色密封条、型材压线和窗台滴水边分开，玻璃面退入框内。
            for side in (-1, 1):
                seal = pane + u * side * 0.614 - n * 0.008
                part.box(seal, u * 0.029, n * 0.041, UP * 2.487, 0x141B1D, RUBBER)
            if not door:
                panel = pane - UP * 0.753
                part.sheet(panel, u * 1.203, UP * 0.945, 0x252C2E, PAINT)
                part.box(
                    pane - UP * 0.244 - n * 0.01,
                    u * 1.241,
                    n * 0.048,
                    UP * 0.081,
                    0x293031,
                    PAINT,
                )
                if j in (0, 2):
                    # 正面照片中一组卷帘的下缘只落到上窗的半高处。
                    blind = pane + UP * 0.901 - n * 0.006
                    part.sheet(blind, u * 1.202, UP * 0.638, 0x485668, PANE)
                    part.box(
                        blind - UP * 0.32, u * 1.208, n * 0.043, UP * 0.04, 0x949C9D
                    )
            else:
                grip = pane + u * 0.567 - UP * 0.207 - n * 0.05
                part.box(grip, u * 0.058, n * 0.093, UP * 0.143, GREY)
                part.box(
                    grip - u * 0.085 - n * 0.049,
                    u * 0.185,
                    n * 0.031,
                    UP * 0.034,
                    SILVER,
                    INOX,
                )
                part.box(
                    pane - UP * 1.298 - n * 0.018,
                    u * 1.224,
                    n * 0.111,
                    UP * 0.064,
                    GREY,
                )
        part.box(
            center + UP * 1.35 - n * 0.036, u * 4.138, n * 0.147, UP * 0.046, 0x676F70
        )
        span, shift = (2.792, 0.662) if j == 3 else (4.13, 0.0)
        sill = center - UP * 1.341 - n * 0.059 + u * shift
        part.box(sill, u * span, n * 0.245, UP * 0.051, 0x2C3234, PAINT)
        part.box(
            sill - n * 0.122 - UP * 0.027, u * span, n * 0.019, UP * 0.046, 0x1C2122
        )
    service_corner(part, rec, c, t, n)
    service_shutter(part, rec, c, t, n)


def gallery(part, rec, end, bay):
    """前缘栏杆、外墙檐口、伸缩缝及各跨不同的立面。"""
    c, t, n = gallery_frame(rec, end)
    u = -t
    colour = (0x8B8C89, 0xE7E6DF, 0x93999B, 0x858C91, 0x8A8D8A)[bay]
    part.box(
        c - UP * 2.248 + n * 0.069, t * 22.992, n * 0.135, UP * 5.04, colour, RENDER
    )
    gallery_base(part, rec, c, t, n, bay)
    part.box(c + UP * 0.256, t * 22.976, n * 0.407, UP * 0.146, 0xA3A09B, CAST)
    part.box(c + UP * 0.121 - n * 0.141, t * 22.982, n * 0.108, UP * 0.098, GREY)
    part.box(c + UP * 0.066 - n * 0.126, t * 22.979, n * 0.089, UP * 0.025, IRON)
    part.box(c + UP * 0.347 - n * 0.069, t * 22.969, n * 0.316, UP * 0.034, 0x727979)
    part.box(c + UP * 0.314 - n * 0.223, t * 22.971, n * 0.027, UP * 0.076, 0xA9AEAC)
    part.box(c + UP * 0.182 - n * 0.228, t * 22.966, n * 0.072, UP * 0.045, 0x606767)
    part.box(c - UP * 0.058 - n * 0.13, t * 22.967, n * 0.29, UP * 0.03, 0x717973)
    for x in (-11.427, 11.427):
        part.box(
            c + t * x - UP * 1.877, t * 0.109, n * 0.257, UP * 4.257, 0x8A8581, CAST
        )
    # 按照实拍，水平扶手之下是细直钢条；每隔一段设底座及角撑。
    rail = c + UP * 0.347 - n * 0.156
    for h in (0.077, 1.116):
        part.box(rail + UP * h, t * 22.956, n * 0.069, UP * 0.056, 0x939B99)
    part.box(rail + UP * 1.146, t * 22.96, n * 0.074, UP * 0.017, 0xADB0A8, INOX)
    for k, x in enumerate(np.linspace(-11.38, 11.38, 131)):
        post = rail + t * x
        if k % 10 == 0:
            part.box(post + UP * 0.562, t * 0.061, n * 0.072, UP * 1.176, 0x838A87)
            part.box(post - UP * 0.017, t * 0.229, n * 0.245, UP * 0.062, GREY)
            part.box(
                post - UP * 0.166 - n * 0.089,
                t * 0.088,
                n * 0.112,
                UP * 0.321,
                0x777E7E,
            )
            part.bolt(post - UP * 0.273 - n * 0.149, u, UP)
            part.box(
                post - UP * 0.364 - n * 0.021, t * 0.06, n * 0.28, UP * 0.068, IRON
            )
            part.post(
                post - UP * 0.113 - n * 0.153,
                post - UP * 0.366 - n * 0.091,
                0.038,
                0x666D6A,
            )
        else:
            part.box(post + UP * 0.579, t * 0.021, n * 0.023, UP * 1.046, 0x7A817F)
    # 立面检修坡梯、镀锌压条、穿孔防滑踏条。
    for side in (-1, 1):
        lo = c + t * (side * 10.887) + n * 0.718 + UP * 0.27
        for k in range(14):
            nose = lo + n * (k * 0.805) + UP * (k * 0.38)
            part.box(nose, t * 0.888, n * 0.086, UP * 0.069, 0x898F8B)
            part.box(
                nose + n * 0.338 + UP * 0.044,
                t * 0.962,
                n * 0.755,
                UP * 0.051,
                0x72797B,
            )
    if bay == 0:
        gallery_windows(part, rec, c, t, n)
        part.label(
            c + UP * 0.01 - n * 0.012 + t * 8.116,
            u * 4.135,
            UP * 0.111,
            "Test & Performance Center  |  T13",
            DARK,
            0.012,
        )
    elif bay == 1:
        # 实拍白底红字。闪电图形采用纯色几何近似。
        sign = c - UP * 1.279 - n * 0.006 + u * 2.724
        part.label(
            sign + u * 0.88, u * 10.612, UP * 1.161, "AVIA VOLT", 0xC6232D, 0.021, 0.062
        )
        icon = sign - u * 5.543
        part.disc(icon, u, UP, 0.605, RED)
        for x, h in [(-0.084, 0.216), (0.11, -0.244)]:
            part.sheet(
                icon + u * x + UP * h - n * 0.009,
                u * 0.318,
                UP * 0.692 + u * 0.289,
                IVORY,
            )
        part.sheet(icon - UP * 0.814, u * 0.302, UP * 0.534 + u * 0.201, RED)
        for x in CHARGERS:
            charger(part, rec, c + t * x - n * 3.688, unit(t * [1.0, 1.0, 0.0]), n)
    else:
        for i in range(78):
            dx = (i - 38.5) * 0.289
            part.box(
                c + t * dx - UP * 1.414 - n * 0.018,
                t * 0.021,
                n * 0.051,
                UP * 2.902,
                0x737B7D if i % 6 else 0x696F6F,
                PAINT,
            )
        for x in (-6.77, 6.77):
            box = c + t * x - n * 0.126 - UP * 0.262
            part.box(box, t * 0.373, n * 0.271, UP * 0.222, GREY)
            part.sheet(box - n * 0.139, -t * 0.278, UP * 0.158, 0xC1C5C1, GLASS)
    return c


def test_centre(part, rec, ribbon):
    road = ribbon.zero[np.linspace(0, len(ribbon.s) - 1, 131).astype(int)]
    outline = (
        (road - (road.max(axis=0) + road.min(axis=0)) * 0.5)
        / np.ptp(road, axis=0)
        * [1.093, 0.525]
    )
    rng = np.random.default_rng(510)
    for bay, uid in enumerate(BAYS):
        origin, t, n, pitch = solar_rows(part, rec, uid, rng)
        passage(part, origin, t, n, pitch, outline)
        gallery(part, rec, uid, bay)


def stripe_finish():
    """墙面连续斜带使用米制长度，保留混凝土原有的颗粒和渗水细节。"""
    mat = ft.concrete_shader()
    mat.name = "Ring / T13 pit wall  ·  weathered tricolour"
    tree = mat.node_tree
    link = tree.links.new
    bs = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    uv = tree.nodes.new("ShaderNodeUVMap")
    uv.location = (-1130, 715)
    uv.uv_map = "Panel"
    split = tree.nodes.new("ShaderNodeSeparateXYZ")
    split.location = (-951, 715)
    link(uv.outputs[0], split.inputs[0])
    phase = tree.nodes.new("ShaderNodeMath")
    phase.location = (-770, 715)
    phase.operation = "FRACT"
    link(split.outputs[0], phase.inputs[0])
    paint = tree.nodes.new("ShaderNodeValToRGB")
    paint.location = (-580, 715)
    link(phase.outputs[0], paint.inputs[0])
    ramp = paint.color_ramp
    ramp.interpolation = "CONSTANT"
    ramp.elements[1].position = 2.0 / 3.0
    ramp.elements.new(1.0 / 3.0)
    for stop, colour in zip(ramp.elements, (0xCF2B42, 0x173566, 0x4197D2)):
        stop.color = tuple(ft.srgb(colour)) + (1.0,)
    layer = tree.nodes.new("ShaderNodeMixRGB")
    layer.location = (-287, 660)
    layer.blend_type = "MULTIPLY"
    layer.inputs[0].default_value = 1.0
    link(bs.inputs["Base Color"].links[0].from_socket, layer.inputs[1])
    link(paint.outputs[0], layer.inputs[2])
    link(layer.outputs[0], bs.inputs["Base Color"])
    return mat


def pit_cheek_finish():
    """外侧近景挡墙。浅孔、泌水留痕和顶沿积灰共用表面坐标。"""
    mat = ft.concrete_shader()
    mat.name = "Ring / T13 formwork  ·  pinholes, drip edge"
    tree = mat.node_tree
    link = tree.links.new
    bs = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    point = next(n for n in tree.nodes if n.type == "NEW_GEOMETRY")
    prior = bs.inputs["Base Color"].links[0].from_socket
    prior.node.inputs[0].default_value = 0.586

    def node(kind, x, y):
        n = tree.nodes.new(kind)
        n.location = x, y
        return n

    def ramp(signal, stops, x, y):
        node_ramp = node("ShaderNodeValToRGB", x, y)
        link(signal, node_ramp.inputs[0])
        elements = node_ramp.color_ramp.elements
        for number, (at, value) in enumerate(stops):
            if number == 0:
                stop = elements[0]
            elif number == len(stops) - 1:
                stop = elements[-1]
            else:
                stop = elements.new(at)
            stop.position = at
            stop.color = (value, value, value, 1.0)
        return node_ramp.outputs["Color"]

    uv = node("ShaderNodeUVMap", -1780, 1520)
    uv.uv_map = "Panel"
    height = node("ShaderNodeSeparateXYZ", -1550, 1520)
    link(uv.outputs[0], height.inputs[0])
    trim = ramp(
        height.outputs["Y"],
        [
            (0.0, 0.475),
            (0.121, 0.791),
            (0.38, 0.995),
            (0.856, 1.0),
            (0.962, 0.855),
            (1.0, 0.486),
        ],
        -1310,
        1540,
    )
    broad = node("ShaderNodeTexNoise", -1630, 1060)
    broad.inputs["Scale"].default_value = 1.447
    broad.inputs["Detail"].default_value = 4.9
    broad.inputs["Roughness"].default_value = 0.612
    link(point.outputs["Position"], broad.inputs["Vector"])
    mottling = ramp(
        broad.outputs["Fac"], [(0.24, 0.464), (0.48, 0.928), (0.674, 1.0)], -1300, 1060
    )
    holes = node("ShaderNodeTexVoronoi", -1620, 681)
    holes.inputs["Scale"].default_value = 47.8
    link(point.outputs["Position"], holes.inputs["Vector"])
    pores = ramp(holes.outputs["Distance"], [(0.043, 0.329), (0.118, 1.0)], -1300, 658)
    for j, layer in enumerate((trim, mottling, pores)):
        mix = node("ShaderNodeMixRGB", -911 + j * 215, 1310 - j * 214)
        mix.blend_type = "MULTIPLY"
        mix.inputs[0].default_value = 1.0
        link(prior, mix.inputs[1])
        link(layer, mix.inputs[2])
        prior = mix.outputs[0]
    link(prior, bs.inputs["Base Color"])
    bump = node("ShaderNodeBump", -104, -335)
    bump.inputs["Strength"].default_value = 0.451
    bump.inputs["Distance"].default_value = 0.0028
    link(bs.inputs["Normal"].links[0].from_socket, bump.inputs["Normal"])
    link(pores, bump.inputs["Height"])
    link(bump.outputs[0], bs.inputs["Normal"])
    return mat


def pit_cheeks(part, rec, start, stop):
    """只覆 T13 广告外的原混凝土墙正面。背面、墙顶和外侧其他路段保持原状。"""
    cap, flags = rec["outer"]
    rng = np.random.default_rng(731)
    palette = (0xB0AEA4, 0xAAA89E, 0xB3AFA6, 0xB9B5AF, 0xABA79F)
    for first, last in ft.mask_runs((flags[:-1] & ft.CONCRETE) > 0):
        if not (first == 0 or last == len(flags) - 1):
            continue
        for i in range(first, last):
            if start <= i < stop:
                continue
            a, b = cap[i : i + 2]
            w = b - a
            u = -unit(w)
            front = unit(np.cross(u, UP))
            # 39 毫米表层包覆旧方头固定块。顶部凸缘使接缝阴影随太阳位置变化。
            centre = (a + b) * 0.5
            face = centre + front * 0.089
            tint = palette[int((i // 3) * 7 % len(palette))]
            part.face_uv[len(part.faces)] = UV.copy()
            part.sheet(face - UP * 0.608, -w * 1.001, UP * 1.103, tint, CHEEK)
            part.box(
                centre + front * 0.088,
                w * 1.007,
                front * 0.077,
                UP * 0.119,
                0xB4B3A8,
                CAST,
            )
            part.box(
                centre + front * 0.098 - UP * 0.062,
                w * 1.006,
                front * 0.049,
                UP * 0.018,
                0x67695D,
                CAST,
            )
            part.box(
                centre + front * 0.067 - UP * 1.144,
                w * 1.003,
                front * 0.043,
                UP * 0.059,
                0x68695E,
                CAST,
            )
            if (i - first) % 3 == 0:
                part.box(
                    face - UP * 0.57 + front * 0.002,
                    u * 0.013,
                    front * 0.009,
                    UP * 1.0,
                    0x56564F,
                    CAST,
                )
                for z in (-0.267, -0.737):
                    for dx in (-0.095, 0.095):
                        p = face + u * dx + UP * z + front * 0.003
                        part.disc(p, u, UP, 0.019, 0x696960, CAST, 10)
                        part.bolt(p + front * 0.002, u, UP, 0.012)
                        if rng.random() < 0.37:
                            part.sheet(
                                p - UP * 0.056 + front * 0.001,
                                u * 0.007,
                                UP * 0.08 + u * 0.005,
                                0x847464,
                                CAST,
                            )
            if rng.random() < 0.252:
                # 只留浅而断续的旧接触印，轴向长度随每道痕迹变化。
                p = face - UP * rng.uniform(0.501, 0.873) + front * 0.002
                for k in range(6):
                    q = (
                        p
                        + u * rng.uniform(-0.154, 0.151)
                        + UP * rng.uniform(-0.038, 0.039)
                    )
                    part.sheet(
                        q,
                        u * rng.uniform(0.029, 0.13) + UP * rng.uniform(-0.021, 0.014),
                        UP * rng.uniform(0.0021, 0.008),
                        (0x82796D, 0x726E66)[k % 2],
                        CAST,
                    )


def pit_banner(part, rec):
    """只沿 T13 前侧的原实测 45 根立杆及对应的混凝土墙安装广告。"""
    anchors = [rec[j] for j in (2490, *range(2493, 2752, 6))]
    base = np.array([p - w * 0.5 + UP * 0.04 for p, _, _, w in anchors])
    if len(base) != 45 or np.ptp(base[:, 2]) > 8.0:
        raise ValueError("T13 分隔墙定位异常")
    for k, (a, b) in enumerate(itertools.pairwise(base)):
        if k in (18, 19):
            continue
        u = unit(a - b)
        front = unit(np.cross(u, UP))
        rise = UP + front * 0.041
        c = (a + b) * 0.5 + UP * 0.524 + front * 0.123
        part.box(
            c - front * 0.012,
            (a - b) * 0.996,
            front * 0.025,
            rise * 0.928,
            0x10141A,
            VINYL,
        )
        mark = c + front * 0.005
        for sign in (-1, 1):
            part.bolt(
                c + (a - b) * (0.473 * sign) + rise * 0.414 + front * 0.002,
                u,
                rise,
                0.013,
            )
        if k % 2:
            mark += u * 0.666
            part.disc(mark, u, rise, 0.398, 0xB7BFC1, VINYL)
            part.disc(mark + front * 0.003, u, rise, 0.377, 0x10141A, VINYL)
            hub = mark + front * 0.006
            part.disc(hub, u, rise, 0.272, 0xE1E2DB, VINYL)
            for angle in (np.pi * 0.5, np.pi * 1.5):
                phase = np.linspace(angle, angle + np.pi * 0.5, 11)[:, None]
                sectors = hub + 0.269 * (np.cos(phase) * u + np.sin(phase) * rise)
                part.polygon(np.vstack((hub, sectors)) + front * 0.002, 0x1678AE, VINYL)
            part.label(
                mark + rise * 0.317 + front * 0.007,
                u * 0.241,
                rise * 0.054,
                "BMW",
                IVORY,
                0.01,
            )
        else:
            mark -= u * 0.616
            for j, tone in enumerate((0x5DABD7, 0x285990, 0xCD2637)):
                part.sheet(
                    mark + u * (j * 0.172 - 0.611),
                    u * 0.17,
                    rise * 0.517 + u * 0.28,
                    tone,
                    VINYL,
                )
            part.label(
                mark + u * 0.257, u * 0.729, rise * 0.483, "M", IVORY, 0.031, 0.264
            )
    # 墙面中心在外侧 116 毫米，厚 330 毫米。涂层避开下方暗条并保留原擦痕与螺帽。
    cap, flags = rec["outer"]
    start, stop = [
        np.argmin(np.linalg.norm(cap[:, :2] - p[:2], axis=1))
        for p in (base[0], base[-1])
    ]
    if not (start < stop and np.all(flags[start:stop] & ft.CONCRETE)):
        raise ValueError("T13 墙面条带超出实测混凝土段")
    pit_cheeks(part, rec, start, stop)
    at = 0.0
    for i in range(start, stop):
        a, b = cap[i : i + 2]
        forward = b - a
        length = np.linalg.norm(forward)
        n = unit(np.cross(forward, UP))
        distance = at + (1.0 - UV[:, 0]) * length
        part.face_uv[len(part.faces)] = np.column_stack(
            ((distance + 0.452 * UV[:, 1]) / 14.35, UV[:, 1])
        )
        part.sheet(
            (a + b) * 0.5 - n * 0.058 - UP * 0.574,
            -forward * 0.998,
            UP * 1.028,
            0xF2EFE9,
            WALL,
        )
        at += length


def pit_lights(part, rec):
    """沿激光测得的五组灯杆添加接线、散热筋和关灯状态下的反光杯。"""
    for base in range(3413, 3513, 20):
        pole, _, _, high = rec[base + 1]
        arm, along, depth, _ = rec[base + 7]
        t, n = unit(along), unit(depth)
        for sign, offset in ((-1, 8), (1, 14)):
            head, length, width, _ = rec[base + offset]
            part.post(arm - UP * 0.472, arm + t * (sign * 0.508), 0.052, 0x717978)
            for j in (-1, 1):
                part.box(
                    head + length * (j * 0.498),
                    t * 0.024,
                    width * 1.028,
                    UP * 0.238,
                    0x929999,
                )
                part.bolt(head - n * 0.315 + t * j * 0.304, -t, UP, 0.023)
            for x in np.linspace(-0.306, 0.306, 10):
                part.box(
                    head + t * x + UP * 0.178,
                    t * 0.015,
                    n * 0.525,
                    UP * 0.068,
                    0x7C8486,
                )
            for a in (-0.165, 0.0, 0.165):
                for b in (-0.229, -0.117, 0.0, 0.117, 0.229):
                    q = head + n * a + t * b - UP * 0.169
                    part.disc(q, t, n, 0.049, 0x666F74, INOX, 10)
                    part.disc(q - UP * 0.002, t, n, 0.037, 0xD5D3C4, GLASS, 10)
        part.box(pole - n * 0.094, n * 0.037, t * 0.039, high * 0.956, 0x383D3D, RUBBER)
        for k in range(4):
            q = rec[base + 3 + k][0] - n * 0.115
            part.bolt(q, -t, UP, 0.017)


def hotel_view(part, rec):
    """历史维修区后方的 Dorint 东北端。只细化 T13 龙门左侧能看到的上层。"""
    corner, joint = rec[6435][:2]
    foot, back = rec[6389][:2]
    notch, end = rec[6433][0], rec[6438][1]
    # LoD2 的 44Di 和 44Dv 在这里相接，几何来自原有测绘面片。
    if abs(corner[2] - 160.85) > 0.01 or abs(foot[2] - 146.564) > 0.01:
        raise ValueError("Dorint 迎角测绘端点与当前建筑数据不符")
    u = unit(corner - joint)
    out = np.cross(u, UP)
    width = np.linalg.norm(corner - joint)
    facade = (corner + joint) * 0.5
    part.box(
        facade + out * 0.025 - UP * 8.35,
        u * (width - 0.023),
        out * 0.095,
        UP * 16.68,
        0xC6C4BB,
        CAST,
    )
    part.box(
        facade + out * 0.097 - UP * 0.091,
        u * (width + 0.182),
        out * 0.382,
        UP * 0.263,
        0x6D7274,
    )
    for f in range(5):
        c = facade + out * 0.089 - UP * (2.06 + f * 3.079)
        for x in (-4.373, -3.256):
            p = c + u * x
            part.box(p, u * 0.813, out * 0.179, UP * 1.897, 0x606364)
            part.sheet(
                p + out * 0.094,
                u * 0.603,
                UP * 1.671,
                0x344751 if f % 3 else 0x58636A,
                GLASS,
            )
            part.box(
                p + out * 0.117 - UP * 0.917,
                u * 0.989,
                out * 0.243,
                UP * 0.131,
                0x9B9C98,
            )
        part.box(
            c - UP * 1.474, u * (width - 0.066), out * 0.059, UP * 0.039, 0x918E84, CAST
        )
    # 简化的蓝色酒店名称牌，下方的装饰语和活动横幅随年份变动，未推断。
    sign = facade + u * 1.355 + out * 0.276 - UP * 3.896
    part.box(sign - out * 0.098, u * 6.593, out * 0.251, UP * 5.086, 0x9A9A93)
    part.sheet(sign + out * 0.036, u * 6.302, UP * 4.821, 0x172447, VINYL)
    part.label(
        sign + out * 0.053 + UP * 0.34, u * 4.779, UP * 1.071, "Dorint", IVORY, 0.014
    )
    part.label(
        sign + out * 0.051 - UP * 0.843,
        u * 4.298,
        UP * 0.347,
        "HOTELS & RESORTS",
        IVORY,
    )
    # 三角端墙的黑色封檐、竖向顺水管和层间滴水线。
    part.post(corner + out * 0.139, foot + out * 0.139, 0.238, 0x565B5C)
    part.box(
        joint + u * 0.172 + out * 0.217 - UP * 8.32,
        u * 0.158,
        out * 0.241,
        UP * 16.609,
        0x626669,
    )
    for f in range(1, 5):
        tip = corner + (foot - corner) * (f * 0.2)
        run = np.dot(u, tip - corner)
        part.box(
            tip + out * 0.08 - u * run * 0.5,
            u * run,
            out * 0.124,
            UP * 0.074,
            0xA29F95,
            CAST,
        )

    # 叠退式长窗与混凝土栏板随测绘斜面下降。背向赛道的客房保留原外壳。
    def terrace(a, b, lower, columns, levels, colour):
        along = b - a
        drop = lower - a
        n = unit(np.cross(drop, along))
        length = np.linalg.norm(along)
        room = length / columns
        axis = unit(along)
        slope = unit(drop)
        stride = np.linalg.norm(drop) / levels
        for j in range(levels):
            line = a + drop * ((j + 0.5) / levels) + n * 0.138
            part.box(
                line + along * 0.5, along, slope * (stride - 0.063), n * 0.222, colour
            )
            for k in range(columns):
                p = line + axis * ((k + 0.5) * room) + n * 0.127
                for sign in (-1, 1):
                    width = room * 0.422
                    part.sheet(
                        p + axis * (sign * room * 0.222) - slope * 0.192,
                        axis * width,
                        -slope * (stride * 0.655),
                        (0x37434A, 0x45555E, 0x35474D, 0x576569)[
                            (k + j * 2 + sign) % 4
                        ],
                        GLASS,
                    )
                part.box(
                    p - axis * (room * 0.447),
                    axis * 0.175,
                    slope * stride,
                    n * 0.287,
                    0xB9BAB5,
                    CAST,
                )
            part.box(
                line + along * 0.5 + n * 0.299 + slope * (stride * 0.367),
                along,
                slope * (stride * 0.24),
                n * 0.371,
                0xB6B8B9,
                PAINT,
            )
        part.box(a + along * 0.5 + n * 0.127, along, slope * 0.237, n * 0.35, 0x90989A)
        for k in range(columns + 1):
            p = a + along * (k / columns) + n * 0.403
            part.post(p, p + drop, 0.172, 0x7E898B)

    terrace(corner, back, foot, 8, 4, 0x54575B)
    lower, far, start = rec[4528]
    terrace(start, far, lower, 13, 3, 0x3B555D)
    # 角楼朝历史维修区的一面在驾驶视角里形成左侧暗竖缝。
    axis = unit(notch - end)
    n = np.cross(axis, UP)
    east = (notch + end) * 0.5 + n * 0.09
    part.box(east - UP * 7.048, notch - end, n * 0.222, UP * 14.097, 0x696E6D)
    for i in range(3):
        window = east + axis * ((i - 1) * 2.308) + n * 0.124
        for k in range(4):
            p = window - UP * (2.041 + k * 3.174)
            part.sheet(
                p,
                axis * 1.927,
                UP * 2.236,
                0x374752 if (i + k) % 3 else 0x4B5A60,
                GLASS,
            )
            part.box(p - UP * 1.116, axis * 2.258, n * 0.234, UP * 0.129, 0xA1A49F)
    part.box(east + UP * 0.113, notch - end, n * 0.482, UP * 0.251, IRON)
    # 窄塔 44Dh 的上部露出屋顶约 1.4 米。
    roof_a = rec[6688]
    pin = (roof_a[0] + roof_a[2]) * 0.5
    a, b = roof_a[1] - roof_a[0], roof_a[2] - roof_a[1]
    part.box(pin - UP * 0.628, a * 1.063, b * 1.054, UP * 1.276, 0x868E8E)
    part.box(pin + UP * 0.036, a * 1.143, b * 1.125, UP * 0.129, IRON)


def build_parts(rec, ribbon):
    for key, name in [
        (201, "Aremberg"),
        (268, "Döttinger Höhe"),
        (434, "Antoniusbuche"),
        (538, "T13 / Timing"),
    ]:
        part = Parts(name)
        if key in BRIDGES:
            concrete_span(part, rec, key)
        else:
            truss(part, rec, key)
        yield part
    centre = Parts("T13 / Test & Performance Center")
    test_centre(centre, rec, ribbon)
    yield centre
    lights = Parts("T13 / Pit lighting")
    pit_lights(lights, rec)
    yield lights
    wall = Parts("T13 / Trackside wall")
    pit_banner(wall, rec)
    yield wall
    hotel = Parts("T13 / Dorint north-east wing")
    hotel_view(hotel, rec)
    yield hotel


def apply_gates(scene, r):
    """在 scenery 步骤中调用一次，使用与道路同批次的 edge-bars.npz。"""
    name = "23   /   Bridges, gantries and T13"
    if name in scene.collection.children:
        return scene.collection.children[name]
    src = Path(os.getenv("RING_RAILS", str(ROOT / "work/edge-bars.npz")))
    rec = survey(src)
    parts = list(build_parts(rec, r))
    cells = sum(mat == CELL for part in parts for _, _, mat in part.faces)
    if cells != 510:
        raise ValueError(f"T13 光伏板计数错误，得到 {cells} 块")
    root = ft.collection(scene.collection, name)
    mats = finishes()
    total, words = 0, []
    for part in parts:
        for suffix, verts, faces, colours, ids in part.meshes():
            uv = None
            if suffix == "Hardware" and part.grades:
                mapping = np.zeros((*verts.shape[:2], 2))
                for i, grade in part.grades.items():
                    mapping[i, :, 1] = verts[i, :, 2] - grade
                uv = ("ApronHeight", mapping)
            if suffix == "Surface" and (part.face_uv or np.any(ids == CELL)):
                mapping = np.tile(UV, (len(faces), 1, 1))
                for face, values in part.face_uv.items():
                    mapping[face] = values
                uv = ("Panel", mapping)
            ob = ft.mesh(
                root, part.name + " / " + suffix, verts, faces, mats, uv, colours, ids
            )
            ob.data.shade_flat()
            total += len(faces)
        words.extend(part.words)
    letters = ft.collection(root, "23   /   Enamel lettering")
    ft.labels(letters, [item for item, _, _ in words])
    for ob, (_, weight, skew) in zip(letters.objects, words):
        ob.data.offset = weight
        ob.data.shear = skew
    replaced = retire_units(scene, rec)
    scene["Gates / apron surfaces"] = dress_apron(scene, rec)
    scene["Gates / solar modules"] = cells
    scene["Gates / lettering"] = len(words)
    scene["Gates / dated units removed"] = replaced
    scene["Gates / detail quads"] = total
    print(
        "[gates]",
        total,
        "quads,",
        cells,
        "PV modules,",
        len(words),
        "labels,",
        replaced,
        "replaced units",
        flush=True,
    )
    return root


# DOP20 正射图的左上角为 (3080, 1840)，像元 0.20 米。端点间保留车辆通道。
PARK_ISLANDS = (
    ((3197.0, 1681.0), (3251.0, 1670.0), 2.175),
    ((3258.0, 1668.0), (3314.0, 1658.0), 2.275),
    ((3286.8, 1623.9), (3312.1, 1644.8), 1.611),
)
PARK_FENCES = (
    ((3187.25, 1747.14), (3190.51, 1714.05)),
    ((3190.55, 1711.67), (3192.33, 1681.38)),
    ((3192.46, 1679.53), (3191.92, 1653.27), (3193.06, 1644.34)),
)


def parking_ground(ground, origin=(3280., 1700., 64.)):
    """用与道路摄影机相同的 BVH 投影，在原地形网格取高，不改原顶点。"""
    from mathutils.bvhtree import BVHTree

    v, f = ground["v"], ground["f"]
    origin = np.asarray(origin)
    near = (abs(v[:, 0] - origin[0]) < 126) & (abs(v[:, 1] - origin[1]) < 109)
    indices = f[near[f].any(axis=1)]
    if not len(indices):
        raise ValueError(f"场地 {origin} 缺少地形三角形")
    unique, local = np.unique(indices, return_inverse=True)
    tree = BVHTree.FromPolygons(
        (v[unique] - origin).tolist(), local.reshape(-1, 3).tolist(), all_triangles=True
    )

    def point(xy):
        x, y = xy
        hit = tree.ray_cast((x - origin[0], y - origin[1], 70.0), (0, 0, -1), 160.0)[0]
        if hit is None:
            raise ValueError(f"场地落点超出地形 {x:.3f}, {y:.3f}")
        return np.array([x, y, hit.z + origin[2]])

    return point


def parking_mound(parent, point, material, section, rng, plants):
    """微抬的草土带，横断面两侧和端头收窄入地，中部略高。"""
    start, stop, width = PARK_ISLANDS[section]
    delta = np.subtract(stop, start)
    length = np.linalg.norm(delta)
    along = delta / length
    across = np.array([-along[1], along[0]])
    rows = int(np.ceil(length / 0.728)) + 1
    grid = np.empty((rows, 11, 3))
    inks = np.empty_like(grid)
    paths = np.linspace(0.0, length, rows)
    width_noise = np.convolve(
        rng.uniform(-0.296, 0.296, rows + 2), [0.25, 0.50, 0.25], "valid"
    )
    for i, d in enumerate(paths):
        # 北边两段中间约留七米。第三段贴着东南侧的斜向出入口。
        cap = min(d, length - d)
        half = (width + width_noise[i]) * np.sqrt(
            1 - np.clip(1.0 - cap / width, 0, 1) ** 2 * 0.954
        )
        centre = (
            np.asarray(start) + along * d + across * (0.09 * np.sin(d * 0.59 + section))
        )
        for j, q in enumerate(np.linspace(-1, 1, grid.shape[1])):
            p = point(centre + across * half * q)
            shoulder = min((1 - abs(q)) * 2.7, cap / 1.162, 1.0)
            crown = 0.238 + 0.066 * np.sin(d * 0.566) + rng.uniform(-0.032, 0.039)
            p[2] += -0.078 + shoulder * crown
            grid[i, j] = p
            soil = ft.srgb(0x706447)
            green = ft.srgb((0x656E36, 0x505D34, 0x6E7444, 0x586032)[rng.integers(4)])
            inks[i, j] = (soil * (1.0 - shoulder) + green * shoulder) * rng.uniform(
                0.71, 1.31
            )
    faces = ft.lattice(*grid.shape[:2])[:, ::-1]
    obj = ft.mesh(
        parent,
        f"Brünnchen / Raised bed {section + 1}",
        grid,
        faces,
        [material],
        tint=inks,
    )
    obj.data.shade_smooth()
    obj["DOP20 centreline m"] = length
    # 从已成形的坡面取重心坐标。茎基插入土坡，避免穿过两端的铺装。
    for i in range(2, rows - 2):
        for _ in range(rng.integers(3, 7)):
            j = rng.integers(1, 9)
            a, b, c = grid[i, j], grid[i + 1, j], grid[i, j + 1]
            x, y = rng.random(2)
            if x + y > 1:
                x, y = 1 - x, 1 - y
            foot = a + x * (b - a) + y * (c - a)
            # 第二段尾部植被较高，其余区域是低草和零星的蕨。
            dense = (
                (section == 0 and i <= 10)
                or (section == 1 and i > rows * 0.778)
                or section == 2
            )
            kind = 1 if dense or rng.random() < 0.38 else 0
            spread = rng.uniform(0.52, 1.33) * (1.19 if dense else 1.0)
            height = (
                rng.uniform(0.34, 0.52) * spread
                if kind == 0
                else rng.uniform(0.41, 0.72) * spread
            )
            plants[kind].append((foot - UP * 0.053, spread, height))
    return obj


def parking_stone(part, p, rng):
    """绿带边缘不等高的挡石，近地面宽、顶面略偏。"""
    angle = np.arange(8) * (np.pi / 4) + rng.uniform(0, 1.2)
    rays = np.column_stack((np.cos(angle), np.sin(angle), np.zeros(8)))
    rays *= rng.uniform(0.82, 1.17, (8, 1)) * np.array([0.367, 0.285, 0])
    top = rng.uniform(0.367, 0.536)
    base = p + rays - UP * 0.169
    rim = p + rays * 0.985 + UP * rng.uniform(0.157, 0.279, (8, 1))
    cap = p + rays * rng.uniform(0.431, 0.758) + UP * top
    tint = (0x8A8271, 0x746F61, 0x8A887D, 0x767363)[rng.integers(4)]
    for a, b in ((base, rim), (rim, cap)):
        for i in range(8):
            part.faces.append(([a[i - 1], a[i], b[i], b[i - 1]], tint, 2))
    part.polygon(cap, tint, 2)
    part.polygon(base[::-1], tint, 2)


def parking_wire():
    """深绿色双丝焊网。远景按视角计算钢丝覆盖率，减弱细丝摩尔纹。"""
    from blender_finish import channels, make, mix, op, plug, remap, tidy, uvmap

    mat = ft.material("Brünnchen / welded fence", 0x273633, 0.586, 0.26)
    tree = mat.node_tree
    bs = next(node for node in tree.nodes if node.type == "BSDF_PRINCIPLED")
    horizontal, vertical, _ = channels(tree, uvmap(tree, "Fence metres"))
    x = op(tree, "PINGPONG", horizontal, 0.0275)
    y = op(tree, "PINGPONG", vertical, 0.099)
    wire = op(
        tree,
        "MAXIMUM",
        remap(tree, x, 0.0016, 0.0037, 1, 0),
        remap(tree, y, 0.003, 0.006, 1, 0),
    )
    camera = make(tree, "ShaderNodeCameraData")
    fade = remap(tree, camera.outputs["View Distance"], 7.0, 48.0, 0.0, 1.0)
    facing = make(tree, "ShaderNodeLayerWeight").outputs["Facing"]
    coverage = remap(tree, facing, 0, 0.94, 0.128, 0.448)
    plug(tree, mix(tree, wire, coverage, fade), bs.inputs["Alpha"])
    tidy(tree)
    return mat


def parking_boundary(part, point, plants, rng):
    """停车区与看台间的三段网、两个行人通口。原有赛道防撞网不动。"""
    for path in PARK_FENCES:
        posts = []
        for a, b in itertools.pairwise(path):
            panels = int(np.ceil(np.linalg.norm(np.subtract(a, b)) / 2.52))
            posts.extend(point(xy) for xy in np.linspace(a, b, panels, endpoint=False))
        posts.append(point(path[-1]))
        for i, p in enumerate(posts):
            side = 0.092 if i in (0, len(posts) - 1) else 0.065
            part.post(p - UP * 0.155, p + UP * 1.491, side, 0x293A37, 0)
            part.post(p + UP * 1.484, p + UP * 1.517, side + 0.013, 0x3C4947, 0)
        for a, b in itertools.pairwise(posts):
            # 取两端的实测高程，网片底端随坡，留出下沿。
            part.face_uv[len(part.faces)] = UV * [np.linalg.norm(b - a), 1.386]
            part.faces.append(
                (
                    [a + UP * 0.041, b + UP * 0.041, b + UP * 1.427, a + UP * 1.427],
                    0x2E413D,
                    3,
                )
            )
            part.post(a + UP * 1.427, b + UP * 1.427, 0.018, 0x354844, 0)
            for _ in range(rng.integers(2, 6)):
                f = rng.random()
                xy = (a + f * (b - a))[:2] + [rng.uniform(-0.235, 0.0), 0.0]
                foot = point(xy)
                w = rng.uniform(0.411, 0.824)
                h = rng.uniform(0.48, 1.274) * (0.79 + 0.25 * np.sin(foot[1] * 0.693))
                plants[1].append((foot - UP * 0.05, w, h))
    # 照片中两排混凝土坐凳相互错开。纵坡改变处按各段两端高程调整。
    north = np.array(PARK_FENCES[0][0])
    direction = unit(np.subtract(PARK_FENCES[1][-1], north))
    track = np.array([direction[1], -direction[0]])
    for row, offset in enumerate((2.671, 6.342)):
        for j in range(9):
            station = 4.831 + j * 6.557 + row * 3.156
            if 31.6 < station < 37.3:
                continue
            centre = north + direction * station + track * offset
            a = point(centre - direction * 1.521)
            b = point(centre + direction * 1.521)
            mid = (a + b) * 0.5
            tone = (0xCBC4B4, 0xC6BCAC, 0xD2CCBB)[(row + j) % 3]
            part.box(
                mid + UP * 0.119, b - a, np.r_[track * 0.683, 0], UP * 0.587, tone, 1
            )
    bars = [
        point(north + direction * d + track * 9.345)
        for d in np.linspace(1.55, 67.5, 30)
    ]
    for p in bars:
        part.post(p - UP * 0.183, p + UP * 1.093, 0.063, 0x626660, 0)
    for a, b in itertools.pairwise(bars):
        for h, size in ((0.572, 0.043), (1.08, 0.057)):
            part.post(a + UP * h, b + UP * h, size, 0x737771, 0)
    # 看台通口木柱上的禁露营标志。自赛道侧看是镀锌背面和木柱。
    post = point((3192.523, 1679.056))
    east, width = np.array([1.0, 0.0, 0.0]), np.array([0.0, 1.0, 0.0])
    part.post(post - UP * 0.165, post + UP * 2.565, 0.092, 0x9E774D, 0)
    part.box(
        post + UP * 1.969 + east * 0.06,
        width * 0.612,
        east * 0.039,
        UP * 0.294,
        0x9C9B92,
        0,
    )
    centre = post + UP * 2.512 + east * 0.062
    part.disc(centre, -width, UP, 0.326, 0x8C8F89, 0, 20)
    part.disc(centre + east * 0.011, width, UP, 0.325, 0xAB2821, 0, 20)
    part.disc(centre + east * 0.016, width, UP, 0.26, 0xDAD8C9, 0, 20)
    for side in (-1, 1):
        part.sheet(
            centre + east * 0.02 + width * (side * 0.072),
            width * 0.044,
            UP * 0.257 - width * (side * 0.135),
            DARK,
            0,
        )
    part.sheet(
        centre + east * 0.024, (UP - width) * 0.398, -(UP + width) * 0.038, 0xAB2821, 0
    )


def parking_limits(part, point, rng):
    """分隔带和近端小径外缘的矮石。数量及位置按正射图上的离散暗影拟合。"""
    for start, stop, width in PARK_ISLANDS[:2]:
        delta = np.subtract(stop, start)
        t = unit(delta)
        n = np.array([-t[1], t[0]])
        for distance in np.linspace(1.0, np.linalg.norm(delta) - 0.83, 13):
            p = start + t * (distance + rng.uniform(-0.48, 0.48))
            p += n * (width + rng.uniform(0.084, 0.373))
            parking_stone(part, point(p), rng)
    for px, py in [
        (487, 393),
        (499, 407),
        (509, 417),
        (525, 437),
        (558, 443),
        (574, 448),
        (594, 449),
        (607, 452),
    ]:
        parking_stone(part, point((3080 + 0.2 * px, 1840 - 0.2 * py)), rng)
    # 林道口的短横杆见影像像素 (1498,439) 至 (1519,446)，没有横跨主路或停车入口。
    a, b = point((3379.60, 1752.20)), point((3383.80, 1750.80))
    for p in (a, b):
        part.post(p - UP * 0.184, p + UP * 1.072, 0.123, 0x696F65, 0)
    part.post(a + UP * 0.925, b + UP * 0.925, 0.091, 0xA9A89B, 0)
    # B412 入口北侧林缘的双三角指示板。赛道方向仅能看见背面。
    post = point((3387.0, 1755.35))
    u = np.array([0.50, 0.8660254, 0.0])
    n = np.cross(u, UP)
    part.post(post - UP * 0.175, post + UP * 3.275, 0.068, 0x6D7270, 0)
    part.box(
        post + UP * 1.602 + n * 0.056, u * 0.806, n * 0.063, UP * 0.535, 0xA4AAA6, 0
    )
    for h, size, tip in [(2.436, 0.929, 1), (3.182, 0.592, -1)]:
        mid = post + UP * h + n * 0.064
        down = UP * (-tip * size * 0.331)
        left, right = mid + down - 0.5 * size * u, mid + down + 0.5 * size * u
        top = mid - down * 1.62
        for a, b in ((left, right), (right, top), (top, left)):
            part.post(a, b, 0.046, 0x80867F, 0)
        # 分段三角面，给镀锌板背面留一点厚度。
        part.faces.append(
            ([left, right, top + 0.018 * u, top - 0.018 * u], 0x8D9391, 0)
        )


def apply_parking(scene, ground):
    """按实测场坪装配 Brünnchen。应在 apply_woodland 创建两种低灌原型之后调用。"""
    import bpy
    from grove import specimen

    title = "26   /   Brünnchen spectator bank"
    if title in scene.collection.children:
        return scene.collection.children[title]
    point = parking_ground(ground)
    rng = np.random.default_rng(20250905)
    models = [
        bpy.data.objects["Source / Eifel " + key]
        for key in ("18 bracken-fern", "19 bilberry-bush")
    ]
    root = ft.collection(scene.collection, title)
    soil = ft.material(
        "Brünnchen / verge and topsoil", 0x59602E, 0.918, 0.0, True, 4.53
    )
    plants = ([], [])
    for section in range(len(PARK_ISLANDS)):
        parking_mound(root, point, soil, section, rng, plants)
    part = Parts("Brünnchen / Spectator barriers")
    parking_boundary(part, point, plants, rng)
    parking_limits(part, point, rng)
    mats = [
        coated("Brünnchen / painted steel", 0x32433F, 0.574, 0.36, 0.06, 0.168),
        ft.material("Brünnchen / concrete seats", 0xBFB8AB, 0.85, 0.0, True, 21.6),
        ft.material("Brünnchen / shoulder rock", 0x827D70, 0.897, 0.0, True, 6.9),
        parking_wire(),
    ]
    for suffix, verts, faces, colours, ids in part.meshes():
        uv = None
        if suffix == "Surface":
            mapping = np.zeros((len(verts), 4, 2))
            for i, value in part.face_uv.items():
                mapping[i] = value
            uv = ("Fence metres", mapping)
        ob = ft.mesh(
            root, part.name + " / " + suffix, verts, faces, mats, uv, colours, ids
        )
        ob.data.shade_flat()
    for model, rows in zip(models, plants):
        points, widths, heights = zip(*rows)
        points, widths = np.array(points), np.array(widths)
        n = len(points)
        scale = np.column_stack((widths, widths * rng.uniform(0.72, 1.04, n), heights))
        rotation = rng.uniform(-0.125, 0.125, (n, 3))
        rotation[:, 2] = rng.uniform(-np.pi, np.pi, n)
        dye = rng.uniform(0.708, 1.18, (n, 1)) * np.array([1.06, 0.905, 0.774])
        specimen(
            root, model, points, scale, rotation, dye, 373.0, rng, 0.097, taper=79.0
        )
    root["Median strips"] = 2
    root["Edge strips"] = len(PARK_ISLANDS) - 2
    root["Fence sections"] = len(PARK_FENCES)
    root["Welded panels"] = len(part.face_uv)
    root["Low shrubs"] = sum(map(len, plants))
    root["Concrete seats"] = sum(mat == 1 for _, _, mat in part.boxes)
    print("[gates] Brünnchen", dict(root.items()), flush=True)
    return root
