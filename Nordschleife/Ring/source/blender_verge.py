"""驾驶视线内的碎石、压实草带、修剪痕迹和开花林缘。单位为米。"""

import math
from itertools import pairwise

import bpy
import numpy as np
from blender_finish import (
    bump,
    channels,
    make,
    mix,
    mult,
    noise,
    op,
    photo,
    plug,
    remap,
    rotated,
    runoff_mask,
    tidy,
    uvmap,
    world,
)
from blender_road import WORK, corner_uv, get, group, log, put
from furniture import material, mesh
from grove import specimen
from mathutils.kdtree import KDTree

FIELD = "Grass to road"
DECK = "Breidscheid / deck"
LANE = "Visitors / metres to rail"
GRIT = "Runoff / trap and metres"
UP = np.array((0.0, 0.0, 1.0))


def field(mesh_data, values, name=FIELD):
    ch = mesh_data.attributes.new(name=name, type="FLOAT_VECTOR", domain="POINT")
    put(ch.data, "vector", values)


def grass_distance(r, ground):
    """找护栏内侧距画面的真实可用宽度。仅以沿线点作为索引，坡面仍采自原三角网。"""
    with np.load(WORK / "edge-bars.npz") as bars:
        lp, rp = bars["inner"], bars["outer"]
    index = KDTree(len(r.s) - 1)
    for i, a in enumerate((r.v[:-1, 0] + r.v[:-1, -1]) * 0.5):
        index.insert(a, i)
    index.balance()
    d = ground["distance"]
    which = np.flatnonzero(d < 36.)
    v = ground["v"][which]
    i = np.fromiter((index.find(t)[1] for t in v), dtype=int, count=len(which))
    sign = np.where(((v[:, :2] - r.zero[i]) * r.basis[i]).sum(1) < r.middle(r.s[i]), -1, 1)
    rail = np.where((sign < 0)[:, None], lp[i], rp[i])
    offset = (sign * np.sum((rail[:, :2] - v[:, :2]) * r.basis[i], axis=1)).clip(-12, 12)
    margin = np.full(len(d), -12, dtype="f")
    margin[which] = offset
    along = np.zeros(len(d), dtype="f")
    along[which] = r.s[i]
    # T13 只排除真实硬化的工作区和 GP 接口，保留起点左边三角形的草地。
    start = (r.s[i] < 148) | (r.s[i] > 20654)
    paved = ((r.s[i] > 45) & (r.s[i] < 94)) | ((r.s[i] > 20654) & (r.s[i] < 20831))
    service = (
        (start & ((sign > 0) | paved))
        | ((r.s[i] > 19166) & (r.s[i] < 19462) & (sign > 0))
        | ((r.s[i] > 11922) & (r.s[i] < 12315))
        | ((r.s[i] > 8021) & (r.s[i] < 8052))
        | ((sign > 0) & (r.s[i] > 7990) & (r.s[i] < 8064))
    )
    margin[which[service]] = -24
    return margin, along


def bridge_band(s, left):
    """按正射影像辨识桥面浅色翼缘和右侧旧硬地。两岸按各自斜交角收口。"""
    start = np.where(left, 8025.7, 7993.)
    end = np.where(left, 8044., 8051.)
    return np.clip((s - start) * .7, 0., 1.) * np.clip((end - s) * .45, 0., 1.)


def deck_attr(data, mask):
    attr = data.attributes.new(name=DECK, type="FLOAT", domain="POINT")
    put(attr.data, "value", mask)


def runoff_finish(t, col, normal, p, mineral, clumps, moss, straw, patches):
    """弯外砾石床。级配细料、碎石断面和铲平时沿弯道留下的浅齿痕叠到地面。"""
    attr = make(t, "ShaderNodeAttribute")
    attr.attribute_name = GRIT
    cover, dist, _ = channels(t, attr.outputs["Vector"])
    edge = op(t, "ADD", cover, remap(t, moss, .22, .76, -.125, .125))
    area = remap(t, edge, .29, .69, 0., 1.)
    stone = make(t, "ShaderNodeTexVoronoi")
    stone.voronoi_dimensions = "2D"
    stone.feature = "DISTANCE_TO_EDGE"
    plug(t, p, stone.inputs["Vector"])
    stone.inputs["Scale"].default_value = 47.
    facets = remap(t, stone.outputs["Distance"], .009, .18, .0, 1.)
    sand = mix(t, (.311, .278, .222), mineral, .49)
    sand = mult(t, sand, remap(t, facets, .04, .81, .64, 1.16))
    sand = mult(t, sand, remap(t, straw, .19, .76, .52, 1.54))
    # 压实的通道偏暗，修整机行进到进口/出口后会留下断续的起伏。
    windrow = op(t, "ADD", op(t, "MULTIPLY", dist, 14.21), op(t, "MULTIPLY", patches, 6.73))
    ripple = op(t, "ADD", windrow, remap(t, clumps, .31, .71, -.36, .36))
    ridge = remap(t, op(t, "SINE", ripple, 0.), -.85, .85, .0, 1.)
    ridge = op(t, "MULTIPLY", ridge, remap(t, patches, .29, .642, .29, 1.))
    sand = mult(t, sand, remap(t, ridge, .0, 1., .91, 1.127))
    sand = mult(t, sand, remap(t, patches, .26, .72, .79, 1.13))
    sand = mult(t, sand, remap(t, dist, .0, .49, .72, 1.))
    relief = op(t, "ADD", op(t, "MULTIPLY", facets, .81), op(t, "MULTIPLY", ridge, 2.31))
    normal = bump(t, op(t, "MULTIPLY", area, relief), .71, .011, normal)
    return mix(t, col, sand, area), normal


def turf(scene, r, ground, margin, along):
    """越靠近弯道的路缘，轮胎压痕与露土变化越明显。边界在两个网格中完全接续。"""
    dist = ground["distance"]
    reach = np.clip(1.0 - dist / 16, 0, 1)
    near = np.clip(0.36 - dist * 0.69, 0, 1)
    if r.ks is not None:
        old = r.s[r.ks > 0][[0, -1]]
    for ob in scene.objects:
        if "Survey begin" not in ob:
            continue
        a, b = ob["Survey begin"], ob["Survey end"] + 1
        if "Local station origin" in ob:
            continue
        data = np.zeros((b - a, r.d.shape[1], 3), "f")
        data[:, :, 1] = 1.0
        data[:, [0, 1, 2], 0] = [0.36, 0.55, 1.0]
        data[:, [-1, -2, -3], 0] = [0.36, 0.55, 1.0]
        if r.ks is not None:
            data[:, :, :] *= np.minimum(1, np.abs(r.s[a:b, None, None] - old).min(axis=-1, keepdims=True) / 9)
        field(ob.data, data)
        cols = r.d[a:b] < r.middle(r.s[a:b])[:, None]
        d = np.where(cols, r.d[a:b, 0:1] - r.d[a:b], r.d[a:b] - r.d[a:b, -1:])
        area = runoff_mask(r.s[a:b, None], cols, d)
        if area.any():
            field(ob.data, np.stack([area, d, np.broadcast_to(r.s[a:b, None], d.shape)], -1), GRIT)
        if r.s[b-1] > 7992 and r.s[a] < 8052:
            deck_attr(ob.data, bridge_band(r.s[a:b, None], cols))
    terrain = scene.objects["Eifel / DGM1 surveyed ground"].data
    i = np.searchsorted(r.s, along).clip(1, len(r.s) - 1)
    i -= (along - r.s[i - 1] < r.s[i] - along)
    u = np.sum((ground["v"][:, :2] - r.zero[i]) * r.basis[i], axis=1)
    is_left = u < r.middle(along)
    ground["grit"] = runoff_mask(along, is_left, dist) * np.clip((margin + .48) * 1.3, 0., 1.)
    field(terrain, np.c_[ground["grit"], dist, along], GRIT)
    deck = bridge_band(along, is_left) * np.clip((np.where(is_left, 3.1, 4.3) - dist) * .88, 0., 1.)
    deck_attr(terrain, deck)
    field(
        terrain,
        np.c_[near, reach, np.clip(1.0 - abs(margin) / 1.2, 0, 1)],
    )
    mat = bpy.data.materials["Eifel / Ring verge"]
    t = mat.node_tree
    bs = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    col = bs.inputs["Base Color"].links[0].from_socket
    norm = bs.inputs["Normal"].links[0].from_socket
    attr = make(t, "ShaderNodeAttribute")
    attr.attribute_name = FIELD
    edge, reach, shoulder = channels(t, attr.outputs["Vector"])
    local = remap(t, reach, .3125, .75, 0, 1)
    bands = next(n for n in t.nodes if n.type == "SEPARATE_COLOR" and n != edge.node)
    surface = op(t, "MAXIMUM", bands.outputs[1], bands.outputs[2])
    sod = op(t, "SUBTRACT", 1, op(t, "MULTIPLY", bands.outputs[0], surface))
    p = world(t)
    clumps = noise(t, p, 1.75, 4.5)
    moss = noise(t, p, 14.1, 3.5)
    straw = noise(t, p, 59, 2)
    streaks = noise(t, p, 0.34, 4.0)
    raw = op(t, "ADD", clumps, op(t, "MULTIPLY", moss, 0.77))
    exposed = op(t, "ADD", raw, op(t, "MULTIPLY", edge, 0.58))
    cuts = op(t, "MULTIPLY", sod, remap(t, exposed, 1.078, 1.59, 0.0, 1.0))
    # 利用已有实地尺度砂砾贴图，而非改变铺装几何。
    grass_map = next(n for n in t.nodes if n.type == "TEX_IMAGE" and n.image.name == "grass_path_2_Diffuse.jpg")
    dirt_map = next(n for n in t.nodes if n.type == "TEX_IMAGE" and n.image.name == "gravelly_sand_Diffuse.jpg")
    cut_grass = mix(t, grass_map.outputs[0], dirt_map.outputs[0], 0.58)
    cut_grass = mult(t, cut_grass, (0.88, 0.69, 0.48))
    changes = op(t, "MULTIPLY", sod, local)
    baked = remap(t, streaks, 0.41, 0.70, 0, 1)
    sun_cured = mix(t, (0.68, 0.914, 0.84), (1.34, 1.01, 0.65), baked)
    col = mult(t, col, sun_cured, changes)
    col = mult(t, col, remap(t, clumps, 0.31, 0.72, 0.65, 1.32), changes)
    col = mix(t, col, cut_grass, op(t, "MULTIPLY", cuts, 0.92))
    col = mult(t, col, remap(t, straw, 0.23, 0.71, 0.58, 1.49), changes)
    # 路旁草甸的草茬随修剪方向有细微明暗差。林下和砾石带不参与。
    lane = op(t, "ADD", op(t, "MULTIPLY", reach, 37.8), op(t, "MULTIPLY", streaks, 2.7))
    stripe = remap(t, op(t, "SINE", lane, 0), -.68, .68, .90, 1.065)
    col = mult(t, col, stripe, changes)
    recess = op(t, "MULTIPLY", changes, remap(t, edge, .05, .94, 1., 0.))
    col = mult(t, col, (.79, .85, .62), recess)
    col = mult(t, col, (0.54, 0.64, 0.46), op(t, "MULTIPLY", sod, shoulder))
    # 护栏后的土坡有落叶窝、湿苔和根系，和施肥修剪过的草带使用不同颜色。
    on_bank = make(t, "ShaderNodeAttribute")
    on_bank.attribute_name = "Bank cover"
    humus = next(n for n in t.nodes if n.type == "TEX_IMAGE" and n.image.name == "humus.webp")
    leaves = mult(t, humus.outputs[0], (.78, .73, .59))
    greens = mult(t, grass_map.outputs[0], (.39, .58, .232))
    vigour = op(t, "ADD", clumps, op(t, "MULTIPLY", moss, .43))
    cover = mix(t, leaves, greens, remap(t, vigour, .41, .825, .035, .925))
    cover = mult(t, cover, remap(t, straw, .27, .75, .53, 1.41))
    # 陡坎上的细泥会沿落水方向剥离。按坡度控制局部湿润腐殖质和露出的细石。
    axis = make(t, "ShaderNodeSeparateXYZ")
    plug(t, p.node.outputs["Normal"], axis.inputs[0])
    slope = remap(t, axis.outputs["Z"], .935, .619, 0., 1.)
    profile = make(t, "ShaderNodeVectorMath")
    profile.operation = "MULTIPLY"
    plug(t, p, profile.inputs[0])
    profile.inputs[1].default_value = (1.82, 1.82, .47)
    groove = noise(t, profile.outputs[0], 1.32, 4.2)
    broken = op(t, "ADD", groove, op(t, "MULTIPLY", clumps, .65))
    rock = mix(t, leaves, mult(t, dirt_map.outputs[0], (.59, .53, .407)),
               remap(t, broken, .685, 1.025, .07, .79))
    rock = mult(t, rock, remap(t, moss, .21, .75, .41, 1.38))
    scars = remap(t, broken, .72, .985, .03, .81)
    cover = mix(t, cover, rock, op(t, "MULTIPLY", slope, scars))
    cover = mult(t, cover, remap(t, groove, .19, .699, .57, 1.03), slope)
    col = mix(t, col, cover, op(t, "MULTIPLY", on_bank.outputs["Fac"], .82))
    height = op(t, "ADD", op(t, "MULTIPLY", moss, 0.68), op(t, "MULTIPLY", straw, 0.32))
    normal = bump(t, op(t, "MULTIPLY", height, changes), 0.46, 0.013, norm)
    trench = op(t, "MULTIPLY", on_bank.outputs["Fac"], op(t, "MULTIPLY", slope, broken))
    normal = bump(t, trench, .48, .056, normal)
    # Breidscheid 桥翼原先因下穿道路的树冠遮蔽被判成草坪。沾灰和磨砂层连续跨过路带接缝。
    floor = make(t, "ShaderNodeAttribute")
    floor.attribute_name = DECK
    cement = mix(t, (.082, .080, .069), (.257, .247, .208), remap(t, clumps, .24, .78, .18, .95))
    cement = mult(t, cement, remap(t, straw, .24, .76, .48, 1.46))
    cement = mult(t, cement, remap(t, streaks, .29, .72, .62, 1.14))
    cement = mix(t, cement, dirt_map.outputs[0], .236)
    # 桥跨沿东北方向，桥台施工缝和排水槽都按其局部轴布置。
    axis = make(t, "ShaderNodeVectorMath")
    axis.operation = "DOT_PRODUCT"
    plug(t, p, axis.inputs[0])
    axis.inputs[1].default_value = (.518, .855, 0.)
    wobble = remap(t, moss, .27, .69, -.008, .008)
    pitch = op(t, "ADD", axis.outputs["Value"], wobble)
    gap = op(t, "PINGPONG", pitch, 1.517)
    seam = remap(t, gap, .002, .026, 1., 0.)
    cement = mult(t, cement, remap(t, gap, .005, .065, .53, 1.))
    dirt = op(t, "ADD", moss, op(t, "MULTIPLY", edge, .37))
    cement = mult(t, cement, remap(t, dirt, .58, .86, .83, .47))
    normal = bump(t, op(t, "MULTIPLY", seam, floor.outputs["Fac"]), .47, .007, normal)
    normal.node.invert = True
    col = mix(t, col, cement, floor.outputs["Fac"])
    col, normal = runoff_finish(t, col, normal, p, dirt_map.outputs[0], clumps, moss, straw, streaks)
    plug(t, col, bs.inputs["Base Color"])
    plug(t, normal, bs.inputs["Normal"])
    tidy(t)


def foliage():
    """叶片正反两侧均散射，尖端颜色和根部遮蔽由每个真实顶点提供。"""
    mat = bpy.data.materials.new("Eifel / Poaceae and roadside flowers")
    mat.diffuse_color = (0.14, 0.23, 0.057, 1)
    mat.use_nodes = True
    t = mat.node_tree
    bs = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    out = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL")
    tint = make(t, "ShaderNodeVertexColor")
    tint.layer_name = "Tint"
    variation = make(t, "ShaderNodeAttribute")
    variation.attribute_type = "INSTANCER"
    variation.attribute_name = "variation"
    col = mult(t, tint.outputs["Color"], variation.outputs["Vector"])
    plug(t, col, bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.73
    bs.inputs["Specular IOR Level"].default_value = 0.18
    trans = make(t, "ShaderNodeBsdfTranslucent")
    plug(t, col, trans.inputs["Color"])
    shader = make(t, "ShaderNodeMixShader")
    shader.inputs[0].default_value = 0.225
    plug(t, bs.outputs[0], shader.inputs[1])
    plug(t, trans.outputs[0], shader.inputs[2])
    plug(t, shader.outputs[0], out.inputs[0])
    tidy(t)
    return mat


def blade_model(library, material, kind, rng):
    """修剪羊茅、抽穗细草和原野花穗都用立体弯曲的叶片、花瓣及茎，不用朝向相机的平片。"""
    verts, faces, colour = [], [], []

    def planar(a):
        return np.array((math.cos(a), math.sin(a), 0.0))

    def lamina(foot, axis, length, rise, half, ink, curl=0.0):
        # 叶脉两侧略向内弯，贴地处掩入土中，顶端单独收尖。
        u = np.cross(axis, UP) * half
        n = len(verts)
        stem = foot + axis * (0.28 * length) + 0.61 * rise * UP
        tip = foot + length * axis + (rise - curl) * UP
        verts.extend([foot - u, foot + u, stem - 0.78 * u, stem + 0.78 * u, tip])
        colour.extend([ink * 0.31, ink * 0.42, ink * 0.84, ink, ink * 1.19])
        faces.extend([(n, n + 1, n + 2), (n + 2, n + 1, n + 3), (n + 2, n + 3, n + 4)])

    def stemline(base, tip, radius, ink):
        k = len(verts)
        for j in range(3):
            side = radius * planar(j * 2.0944)
            verts.extend([base + side, tip + 0.73 * side])
            colour.extend([ink * 0.4, ink])
        for i in (0, 2, 4):
            j = (i + 2) % 6
            faces.extend([(k + i, k + j, k + i + 1), (k + i + 1, k + j, k + j + 1)])

    golden = np.array((0.37, 0.255, 0.073))
    green = np.array((0.135, 0.224, 0.045))
    if kind in (0, 1, 2):
        # 细剪后的底层几乎连续，散生的黄梢、种穗和花冠保留独立轮廓。
        for _ in range((123, 69, 28)[kind]):
            radius = (.257, .211, .177)[kind]
            base = rng.random() ** (.49 if kind < 2 else .85) * radius * planar(rng.uniform(0, 6.283))
            base[2] = -0.003
            count = rng.integers(3, 6)
            phase = rng.random() * 6.283
            straw = rng.random() < (0.076 if kind == 0 else 0.226)
            ink = (golden if straw else green) * rng.uniform(0.63, 1.51)
            for k in range(count):
                theta = phase + 2.388 * k
                half = rng.uniform(0.0013, 0.0029)
                h = rng.uniform(*((.021, .056), (.045, .087), (.09, .20))[kind])
                lamina(base, planar(theta), h * rng.uniform(0.28, 0.91), h, half, ink, h * rng.uniform(0, 0.63))
            if kind == 2 and rng.random() < 0.46:
                head = base + UP * rng.uniform(0.16, 0.33) + planar(phase) * 0.049
                stemline(base, head, 0.0015, golden)
                for k in range(8):
                    a = head - UP * (0.006 * k)
                    lamina(a, planar(k * 2.39), 0.009, 0.017, 0.0023, golden * 1.30)
    else:
        # 路旁局部高草及粉紫色花穗，按每株分层旋转排列。
        for j in range(5 if kind == 4 else 8):
            root = planar(j * 2.397) * rng.uniform(0.037, 0.23)
            root[2] = -0.012
            h = rng.uniform(0.42, 0.87) if kind == 4 else rng.uniform(0.11, 0.24)
            tip = root + UP * h + planar(rng.uniform(0, 6.28)) * h * 0.19
            stemline(root, tip, 0.0029, green)
            for k in range(13):
                origin = root + (tip - root) * (0.051 * k + 0.08)
                lamina(origin, planar(k * 2.399), 0.078, 0.038, 0.011, green, rng.random() * 0.044)
            if kind == 4:
                for k in range(19):
                    pos = tip - UP * 0.009 * k + planar(k * 2.39) * (0.008 + k * 0.0022)
                    stemline(tip - UP * (0.009 * k + 0.016), pos, 0.0013, green)
                    for v in range(4):
                        violet = np.array((0.56, 0.034, 0.187)) * rng.uniform(0.64, 1.66)
                        lamina(pos, planar(v * 1.571 + k), 0.012, 0.009, 0.006, violet)
            else:
                for k in range(12):
                    petal = np.array((0.81, 0.765, 0.62)) if j % 3 else np.array((0.94, 0.56, 0.037))
                    lamina(tip, planar(k * 0.524), 0.015, 0.007, 0.003, petal)
                stemline(tip - 0.005 * UP, tip + 0.006 * UP, 0.005, golden)
    title = ("Bentgrass", "Mown sward", "Ryegrass", "Daisies", "Willowherb")[kind]
    return mesh(library, "Source / Eifel " + title, verts, faces, [material], tint=np.clip(colour, 0, 1))


def scatter(scene, r, ground, margin, along):
    """在地形三角形内按实测草地概率散布。路口、铺装、排水沟不种，护栏后才生高草。"""
    dist = ground["distance"]
    faces = ground["f"]
    cover = ground["paint"].astype("f") / 255
    cells = faces[(dist[faces].max(1) < 10.7) & (margin[faces].min(1) > -3.4)]
    s = along[cells[:, 0]]
    points = ground["v"][cells]
    a, b, c = points.transpose((1, 0, 2))
    normal = np.cross(b - a, c - a)
    gradient = -normal[:, :2] / np.maximum(normal[:, 2:], 0.0001)
    area = np.where(np.linalg.norm(gradient, axis=1) < 0.76, np.maximum(normal[:, 2] * 0.5, 0), 0)
    midpoint = points.mean(1)
    gamma = np.clip((cover[cells, 3].mean(1) - 0.116) / 0.57, 0, 1)
    gamma *= 1 - np.clip((cover[cells, 2].mean(1) - 0.03) * 5, 0, 1)
    gamma *= 1 - 0.9 * cover[cells, 1].mean(1)
    d, rail = dist[cells].mean(1), margin[cells].mean(1)
    x, y = midpoint[:, :2].T
    # 局部团簇而非等距点阵。沿里程和实际坡面位置采用不同尺度。
    band = np.cos(x * 0.295 + y * 0.201) + 0.56 * np.sin(x * 0.65 - y * 0.30)
    clumps = np.clip(0.56 + 0.3 * np.sin(s * 0.267) + band * 0.24, 0.085, 1.0)
    density = area * gamma
    short = density * np.clip(1.28 - d / 6.5, 0, 1) * (rail > 0.06)
    bank = density * (rail < 0.92) * (rail > -2.4) * (d > 0.7)
    weeds = bank * (rail < -0.38)
    flowers = np.clip((np.sin(s * 0.09) + 0.71 * np.cos(x * 0.3 - y * 0.17) - 0.68) * 2, 0, 1)
    chances = (
        10.6 * short * (0.68 + 0.32 * clumps),
        5.2 * short * (1.09 - 0.63 * clumps),
        4.4 * bank * (0.36 + 0.64 * clumps),
        0.60 * bank * flowers * (rail < 0.58),
        1.16 * weeds * flowers * np.clip((band - 0.42) * 1.9, 0, 1),
    )
    rng = np.random.default_rng(19270619)
    library = group(scene.collection, "19   /   Meadow  ·  plant specimens")
    library.hide_viewport = library.hide_render = True
    where = group(scene.collection, "19   /   Meadow  ·  mown strips and banks")
    material = foliage()
    stats = {}
    for kind, (chance, limit) in enumerate(zip(chances, [52.0, 74.0, 98.0, 91.0, 125.0])):
        count = np.floor(chance + rng.random(len(chance))).astype(int)
        idx = np.repeat(np.arange(len(cells)), count)
        uv = rng.random((len(idx), 2))
        uv[uv.sum(1) > 1] = 1 - uv[uv.sum(1) > 1]
        bary = np.c_[1 - uv.sum(1), uv]
        offset = np.sum(bary * dist[cells[idx]], axis=1)
        outside = np.sum(bary * margin[cells[idx]], axis=1)
        # 低草可以扎根到测绘路带边缘，最大冠幅按离路肩的剩余距离单独限制。
        ok = offset > (.045 if kind == 0 else .135 if kind == 1 else .49)
        if "grit" in ground:
            ok &= np.einsum("ij,ij->i", bary, ground["grit"][cells[idx]]) < .23
        if kind == 4:
            ok &= outside < -0.32
        if kind == 3:
            ok &= outside < 0.61
        valid = np.einsum("ij,ij->i", bary, cover[cells[idx], 2]) < 0.125
        ok &= valid
        idx, bary = idx[ok], bary[ok]
        p = np.einsum("ij,ijk->ik", bary, points[idx])
        p[:, 2] -= 0.003
        n = len(p)
        assert n > 0 and np.isfinite(p).all()
        yaw = rng.random(n) * (2 * np.pi)
        tx, ty = gradient[idx].T
        u = np.arctan((-tx * np.sin(yaw) + ty * np.cos(yaw)) / np.hypot(1, tx * np.cos(yaw) + ty * np.sin(yaw)))
        v = -np.arctan(tx * np.cos(yaw) + ty * np.sin(yaw))
        rotation = np.c_[u, v, yaw]
        width = rng.uniform(0.68, 1.31, n)
        height = rng.uniform(0.72, 1.08, n) * (0.87 + 0.28 * clumps[idx])
        if kind < 2:
            width = np.minimum(width, (offset[ok] + .125) / .327)
            height *= np.clip(.62 + offset[ok] * .84, .62, 1.)
        scale = np.c_[width, width * rng.uniform(0.78, 1.15, n), height]
        value = (0.66 + clumps[idx] * 0.49) * rng.uniform(0.79, 1.21, n)
        warmth = rng.uniform(0.73, 1.15, n) + 0.104 * np.sin(s[idx] * 0.041)
        color = np.c_[value * warmth, value, value * (1.48 - 0.46 * warmth)]
        model = blade_model(library, material, kind, rng)
        specimen(where, model, p, scale, rotation, color, limit, rng, 0.002, taper=limit * 0.5)
        stats[model.name[9:]] = n
    scene["Meadow specimens"] = stats
    log("Mown ground", stats)


def gravel(scene, ground, margin):
    """近处以独立多面体破开砂砾床边缘轮廓，按实际网格面积均匀取样。"""
    faces, weight = ground["f"], ground["grit"]
    cells = faces[weight[faces].max(1) > .61]
    points = ground["v"][cells]
    a, b, c = points.transpose((1, 0, 2))
    normal = np.cross(b - a, c - a)
    flat = np.linalg.norm(normal[:, :2], axis=1) < .6 * normal[:, 2]
    rng = np.random.default_rng(19830528)
    repeats = rng.poisson(26. * np.maximum(normal[:, 2], 0.) * flat)
    ix = np.repeat(np.arange(len(cells)), repeats)
    uv = rng.random((len(ix), 2))
    mirror = uv.sum(1) > 1.
    uv[mirror] = 1. - uv[mirror]
    bary = np.c_[1. - uv.sum(axis=1), uv]
    f = cells[ix]
    ok = np.sum(weight[f] * bary, axis=1) > .61
    ok &= np.sum(margin[f] * bary, axis=1) > .12
    ok &= np.sum(ground["distance"][f] * bary, axis=1) > .021
    p = np.einsum("ij,ijk->ik", bary[ok], points[ix[ok]])
    assert len(p) and np.isfinite(p).all()
    n = len(p)
    library = group(scene.collection, "27   /   Runoff  ·  pebble specimens")
    library.hide_viewport = library.hide_render = True
    where = group(scene.collection, "27   /   Runoff  ·  washed gravel")
    mat = material("Runoff / limestone and shale", 0x998F79, .839)
    t = mat.node_tree
    bs = next(node for node in t.nodes if node.type == "BSDF_PRINCIPLED")
    tint = make(t, "ShaderNodeAttribute")
    tint.attribute_type = "INSTANCER"
    tint.attribute_name = "variation"
    plug(t, tint.outputs["Vector"], bs.inputs["Base Color"])
    bs.inputs["Specular IOR Level"].default_value = .238
    tidy(t)
    radius = .005 + .013 * rng.random(n) ** 1.65
    scale = np.c_[radius, radius * rng.uniform(.57, 1.05, n), radius * rng.uniform(.44, .95, n)]
    p[:, 2] += scale[:, 2] * rng.uniform(-.38, .31, n)
    rotation = rng.uniform([-1., -.54, 0.], [1., .54, 2. * np.pi], (n, 3))
    # 灰色碎页岩混在暖色圆砾里。同一个石形也有不同层理颜色。
    grey = rng.random((n, 1)) ** 1.9
    color = (.31, .257, .19) + grey * (-.089, -.037, .027)
    color *= rng.uniform(.29, 1.71, (n, 1))
    for kind in range(3):
        source = bpy.data.objects[f"Source / Tyre debris {kind}"].data
        shard = source.copy()
        shard.name = f"Runoff pebble {kind}"
        shard.materials[0] = mat
        model = bpy.data.objects.new(f"Source / Runoff pebble {kind}", shard)
        library.objects.link(model)
        i = slice(kind, None, 3)
        specimen(where, model, p[i], scale[i], rotation[i], color[i], 45., rng, .002, taper=15.)
    scene["Loose gravel"] = n
    log("Runoff stones", n)


def tourist_paving():
    """入口的旧沥青和护栏边的渗水带。两个场坪共享计量坐标与骨料扫描。"""
    mat = material("Visitors / basalt and runoff", 0x65635F, .79)
    tree = mat.node_tree
    bs = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    uv = uvmap(tree, LANE)
    x, y, _ = channels(tree, uv)
    point = world(tree)
    grain, _, pit = channels(tree, photo(tree, "stone.png", rotated(tree, uv, .611, .472)))
    fine = noise(tree, point, 82., 2.5)
    scab = noise(tree, point, 6.4, 3.3)
    shade = noise(tree, point, .53, 4.3)
    wear = noise(tree, point, .098, 3.7)
    grit = op(tree, "ADD", op(tree, "MULTIPLY", grain, .69), op(tree, "MULTIPLY", fine, .31))
    base = mix(tree, (.059, .057, .054), (.201, .193, .184), remap(tree, shade, .26, .76, .11, .93))
    base = mult(tree, base, remap(tree, grit, .28, .72, .44, 1.57))
    base = mult(tree, base, remap(tree, scab, .27, .71, .63, 1.25))
    base = mult(tree, base, remap(tree, pit, .03, .78, 1., .61))
    # 水泥边条与旧料接缝有细小错台。逐块微差避免重复的明暗锯齿。
    raw = op(tree, "ADD", y, remap(tree, scab, .25, .70, -.014, .014))
    line = op(tree, "SUBTRACT", raw, 1.01)
    joint = op(tree, "ABSOLUTE", line, 0.)
    across = op(tree, "ADD", x, remap(tree, fine, .13, .86, -.005, .005))
    div = op(tree, "PINGPONG", across, 1.09)
    strip = remap(tree, joint, .087, .102, 1., 0.)
    edge = op(tree, "MINIMUM", div, op(tree, "SUBTRACT", .1, joint))
    slabs = mult(tree, (.269, .251, .211), remap(tree, grit, .22, .73, .54, 1.27))
    slabs = mult(tree, slabs, remap(tree, edge, .0, .021, .22, 1.0))
    slabs = mult(tree, slabs, remap(tree, shade, .30, .72, .62, 1.12))
    base = mult(tree, base, remap(tree, joint, .114, .154, .48, 1.))
    base = mix(tree, base, slabs, strip)
    # 铁轨状的长直线会显得僵硬，低矮的野草与露底暗土沿护栏不等宽分布。
    d = op(tree, "ABSOLUTE", op(tree, "SUBTRACT", raw, .106), 0.)
    border = op(tree, "ADD", d, remap(tree, shade, .30, .68, -.079, .088))
    cover = remap(tree, border, .642, .819, 1., 0.)
    green = op(tree, "ADD", op(tree, "MULTIPLY", wear, .68), op(tree, "MULTIPLY", scab, .32))
    turf = mix(tree, (.066, .046, .026), (.088, .128, .041), remap(tree, green, .33, .59, .02, 1.))
    turf = mult(tree, turf, remap(tree, fine, .23, .71, .41, 1.58))
    turf = mult(tree, turf, remap(tree, scab, .25, .72, .55, 1.37))
    base = mix(tree, base, turf, cover)
    base = mult(tree, base, remap(tree, wear, .19, .74, .72, 1.19))
    base = mult(tree, base, remap(tree, d, .16, .88, .55, 1.))
    bs.inputs["Specular IOR Level"].default_value = .218
    height = op(tree, "ADD", grit, op(tree, "MULTIPLY", scab, .206))
    normal = bump(tree, height, .59, .0058)
    normal = bump(tree, op(tree, "MULTIPLY", strip, remap(tree, edge, .002, .021, 0., 1.)), .68, .021, normal)
    normal = bump(tree, op(tree, "MULTIPLY", scab, cover), .47, .025, normal)
    plug(tree, base, bs.inputs["Base Color"])
    plug(tree, remap(tree, scab, .29, .74, .65, .896), bs.inputs["Roughness"])
    plug(tree, normal, bs.inputs["Normal"])
    tidy(tree)
    return mat


def t13_service(lanes):
    """补齐 T13 旧车道、硬路肩和窄排水带。保留三块网格各自的测绘色和几何边线。"""
    source = bpy.data.materials["Ring / Service apron"]
    lanes = [m for m in lanes if m.materials[0] == source]
    assert len(lanes) == 3
    mat = source.copy()
    mat.name = "Ring / T13 · worn service lane"
    for m in lanes:
        m.materials[0] = mat
    t = mat.node_tree
    bs = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    col = bs.inputs["Base Color"].links[0].from_socket
    normal = bs.inputs["Normal"].links[0].from_socket
    p = world(t)
    light, _, pit = channels(t, photo(t, "stone.png", rotated(t, p, .482, .31)))
    salt = noise(t, p, 14., 3.)
    scuff = noise(t, p, 1.07, 3.6)
    aged = noise(t, p, .192, 4.7)
    col = mult(t, col, remap(t, light, .28, .74, .38, 1.6))
    col = mult(t, col, remap(t, pit, .05, .83, 1., .55))
    col = mult(t, col, remap(t, salt, .27, .75, .55, 1.33))
    col = mult(t, col, remap(t, scuff, .31, .72, .69, 1.21))
    col = mult(t, col, remap(t, aged, .28, .65, .63, 1.014))
    micro = op(t, "SUBTRACT", light, op(t, "MULTIPLY", pit, .65))
    normal = bump(t, micro, .59, .0071, normal)
    normal = bump(t, scuff, .22, .008, normal)
    plug(t, col, bs.inputs["Base Color"])
    plug(t, normal, bs.inputs["Normal"])
    plug(t, remap(t, aged, .29, .73, .657, .857), bs.inputs["Roughness"])
    bs.inputs["Specular IOR Level"].default_value = .204
    tidy(t)


def visitor_lane(scene, r):
    """仅替换入口内外两块场坪。用测绘网格坐标匹配，不依赖物体序号。"""
    with np.load(WORK / "edge-bars.npz") as bars:
        table, data, outer = bars["structIndex"].reshape(-1, 4), bars["structFloat"], bars["outer"]
    lanes = [o.data for o in scene.objects if o.type == "MESH" and o.name.startswith("Service lane / ")]
    mat = tourist_paving()
    for uid, start, end in [(2014, 19135., 19391.), (2015, 19236., 19285.)]:
        tag, off, size, _ = map(int, table[uid])
        assert tag == 7
        grid = data[off+1:off+size].reshape(-1, int(data[off]), 3).astype("f")
        lane = next(m for m in lanes if len(m.vertices) == grid.size // 3
                    and np.array_equal(get(m.vertices, "co", grid.shape), grid))
        q = np.linspace(start, end, len(grid))
        axle = np.stack([np.interp(q, r.phase + r.q[0] - 20832., a) for a in outer[:, :2].T], axis=-1)
        across = grid[:, -1, :2] - grid[:, 0, :2]
        across /= np.linalg.norm(across, axis=1)[:, None]
        dist = np.einsum("ijk,ik->ij", axle[:, None] - grid[:, :, :2], across)
        uv = np.stack([np.broadcast_to(q[:, None] - 19135., dist.shape), dist], axis=-1)
        loop = get(lane.loops, "vertex_index", (len(lane.loops),), "i")
        corner_uv(lane, LANE, uv.reshape(-1, 2)[loop])
        lane.materials[0] = mat
        if uid == 2014:
            visitor_sward(scene, grid, dist)
    t13_service(lanes)
    scene["Visitors / measured pavement"] = 2


def visitor_sward(scene, grid, dist):
    """在两道护栏脚之间按原有格网三角面插值，避免穿进车道或漂在斜坡上。"""
    rng = np.random.default_rng(230922)
    layer = group(scene.collection, "26B   /   Visitors  ·  barrier strip")
    for kind, count, radius in [("Bentgrass", 4280, .542), ("Mown sward", 1418, .42)]:
        row = rng.uniform(26., len(grid) - 32., count)
        i = row.astype(int)
        a = row - i
        lateral = rng.uniform(.106 - radius, .106 + radius, count)
        v = dist[i] * (1-a[:, None]) + dist[i+1] * a[:, None]
        col = (v[:, 0] - lateral) * (v.shape[1] - 1) / (v[:, 0] - v[:, -1])
        ok = (col > 0.) & (col < v.shape[1] - 1)
        i, a, col = i[ok], a[ok], col[ok]
        j = col.astype(int)
        b = col - j
        p = ((1-a[:, None]) * ((1-b[:, None]) * grid[i, j] + b[:, None] * grid[i, j+1])
             + a[:, None] * ((1-b[:, None]) * grid[i+1, j] + b[:, None] * grid[i+1, j+1]))
        p[:, 2] -= .006
        n = len(i)
        angles = np.zeros((n, 3))
        angles[:, 2] = rng.uniform(0., 2*math.pi, n)
        size = rng.uniform(.57, 1.03, (n, 3))
        size[:, 2] *= rng.uniform(.64, 1.29, n) * (.84 + .20 * np.cos(row[ok] * .47))
        hue = rng.uniform(.55, 1.05, (n, 1)) * np.array([.86, .89, .73])
        specimen(layer, bpy.data.objects["Source / Eifel " + kind], p, size, angles, hue, 48., rng, .016, taper=13.)
    scene["Visitors / tufts"] = sum(o["Population"] for o in layer.objects)


def apply_verge(scene, r):
    with np.load(WORK / "landscape/terrain.npz") as data:
        ground = {k: data[k] for k in ("v", "f", "distance", "paint")}
    margin, along = grass_distance(r, ground)
    turf(scene, r, ground, margin, along)
    scatter(scene, r, ground, margin, along)
    gravel(scene, ground, margin)
    visitor_lane(scene, r)
    return ground, margin, along


def bridge_limits(xy):
    """Aremberg 跨线桥按桥面、翼墙和两座桥台的实测平面边界退让。"""
    with np.load(WORK / "edge-bars.npz") as bars:
        table, data = bars["structIndex"].reshape(-1, 4), bars["structFloat"]
    clearance = np.full(len(xy), np.inf)
    for uid in (201, *range(207, 215)):
        tag, start, n, _ = map(int, table[uid])
        assert tag == 1
        c, u, v, _ = data[start:start+n].reshape(4, 3)
        basis = np.array([u[:2], v[:2]], dtype=float)
        spans = np.linalg.norm(basis, axis=1)
        distances = abs((xy - c[:2]) @ (basis / spans[:, None]).T) - .5 * spans
        clearance = np.minimum(clearance, np.linalg.norm(np.maximum(distances, 0.), axis=1))
    return clearance


def apply_banks(scene, ground, margin, along):
    """在实测林下土坡散布矮越橘、蕨、落叶。以近景林缘为限，不填平田地和采伐空地。"""
    v, faces, dist = (ground[x] for x in ("v", "f", "distance"))
    cover = ground["paint"].astype("f") / 255
    bridge = (along > 4006) & (along < 4092)
    protected = (
        (along < 226) | (along > 20653) | (bridge & (dist > 17.))
        | ((along > 7680) & (along < 8086)) | ((along > 19013) & (along < 19495))
        | ((along > 19792) & (along < 19897))
    )
    protected[bridge] |= bridge_limits(v[bridge, :2]) < .82
    # 用同一地形三角网处理林下地表和植株。避免跨越路口和护栏另一侧的三角形。
    eligible = (dist < 35.) & (margin > -15) & (margin < -.46) & ~protected
    wood = np.clip((cover[:, 1] - .025) / .63, 0., 1.)
    soil = np.clip((.46 - cover[:, 2]) / .41, 0., 1.)
    fade = np.clip((35. - dist) / 14., 0., 1.)
    catch = eligible * fade * soil * np.sqrt(wood)
    terrain = scene.objects["Eifel / DGM1 surveyed ground"].data
    band = terrain.attributes.new(name="Bank cover", type="FLOAT", domain="POINT")
    put(band.data, "value", catch)
    cells = faces[eligible[faces].all(axis=1) & (catch[faces].mean(axis=1) > .11)
                  & (dist[faces].mean(axis=1) < 24.)]
    points = v[cells]
    a, b, c = points.transpose(1, 0, 2)
    normal = np.cross(b - a, c - a)
    gradient = -normal[:, :2] / np.maximum(normal[:, 2:], .0001)
    slope = np.linalg.norm(gradient, axis=1)
    area = np.maximum(normal[:, 2], 0.) * .5
    grade = np.clip((slope - .052) * 6.1, 0., 1.) * np.clip((2.16 - slope) * 2.1, 0., 1.)
    steep = np.clip((slope - .50) * 1.86, 0., 1.)
    area *= catch[cells].mean(1) * grade * (1. + .48 * steep)
    x, y = points.mean(1)[:, :2].T
    light = np.sin(x * .43 - y * .41) * .56 + np.cos(x * .72 + y * .41) * .64
    tufts = .094 + .906 * np.clip(.46 + light, 0., 1.)
    rng = np.random.default_rng(19951001)
    where = group(scene.collection, "19   /   Cut banks  ·  ferns and litter")
    jobs = [
        ("Eifel 18 bracken-fern", .325 * tufts, .72, 1.48, 129., .52),
        ("Eifel 19 bilberry-bush", 1.04 * tufts, .22, .72, 107., .42),
        ("Leaves", 1.21 * (1.05 - tufts * .58), .26, .53, 47., .92),
        ("Wood", .068 * (1.08 - tufts * .35), .20, .54, 39., .9),
        ("Eifel Ryegrass", (.83 + 2.85 * tufts) * (.065 + .935 * steep), .23, .55, 72., .91),
    ]
    stats = {}
    for key, density, width_lo, width_hi, limit, tilt in jobs:
        model = bpy.data.objects["Source / " + key]
        hits = np.floor(area * density + rng.random(len(area))).astype(int)
        i = np.repeat(np.arange(len(cells)), hits)
        uv = rng.random((len(i), 2))
        uv[uv.sum(1) > 1] = 1. - uv[uv.sum(1) > 1]
        bary = np.c_[1. - uv.sum(1), uv]
        parts = cells[i]
        off = np.sum(margin[parts] * bary, axis=1)
        valid = np.sum(cover[parts, 2] * bary, axis=1) < .165
        good = valid & (off < -(.55 + width_hi * .52))
        # 不能仅靠三角形的顶点判定，朝向翼墙的一条长边也可能掠过混凝土外角。
        close = bridge[parts].any(axis=1)
        feet = np.einsum("ij,ijk->ik", bary[close], points[i[close], :, :2])
        good[close] &= bridge_limits(feet) > width_hi * .76 + .21
        i, bary = i[good], bary[good]
        p = np.einsum("ij,ijk->ik", bary, points[i])
        widths = rng.uniform(width_lo, width_hi, len(p))
        if tilt < .8:
            widths *= 1. - .23 * steep[i]
        box = np.asarray(model.bound_box)
        size = widths / np.ptp(box[:, :2], axis=0).mean()
        scale = np.c_[size, size, size * rng.uniform(.73, 1.15, len(p))]
        p[:, 2] -= ((.006 if tilt > .8 else .045) + .018 * steep[i]) * widths
        yaw = rng.uniform(-math.pi, math.pi, len(p))
        tx, ty = ((tilt + (1. - tilt) * .38 * steep[i, None]) * gradient[i]).T
        u = np.arctan((-tx * np.sin(yaw) + ty * np.cos(yaw)) / np.hypot(1, tx * np.cos(yaw) + ty * np.sin(yaw)))
        w = -np.arctan(tx * np.cos(yaw) + ty * np.sin(yaw))
        rotation = np.c_[u, w, yaw]
        warmth = rng.uniform(.86, 1.25, len(p))
        dye = rng.uniform(.66, 1.13, (len(p), 1)) * np.c_[warmth, np.ones(len(p)), 1.39 - .4 * warmth]
        assert len(i) and np.all(np.isfinite(scale)) and np.all(widths > 0)
        specimen(where, model, p, scale, rotation, dye, limit, rng, .003, taper=limit * .36)
        where.objects[-1]["Bank plants"] = len(i)
        stats[key] = len(i)
    scene["Wooded banks"] = stats
    log("Sloped woodland floor", stats)


def access_map(parking):
    """依据州测绘的米制轮廓还原观赛路网与 T13 草坡。只写分类和边界，不烘入航片阴影。"""
    # 绿地覆盖、旧硬地、碎石便道按三通道存放。坐标原点和环线测绘网一致。
    ox, oy, width, height = (3168., 1602., 208, 188) if parking else (2720., 970., 172, 300)
    if parking == "T13":
        ox, oy, width, height = -1010., -1785., 120, 68
    x = (np.arange(width*5, dtype="f")[None, :] + .5) * .2 + ox
    y = (np.arange(height*5, dtype="f")[:, None] + .5) * .2 + oy
    base = np.zeros((height*5, width*5), dtype="f")

    def ramp(a, b, value):
        z = ((value - a) / (b-a)).clip(0, 1)
        return z*z*(3 - 2*z)

    def path(vertices, radius, feather):
        # 每一段只在自己的包围盒里计算，保留分叉口圆肩。
        result = np.zeros_like(base)
        for (x0, y0), (x1, y1) in pairwise(vertices):
            ext = radius + feather
            left, right = np.searchsorted(x[0], [min(x0, x1)-ext, max(x0, x1)+ext])
            a, b = np.searchsorted(y[:, 0], [min(y0, y1)-ext, max(y0, y1)+ext])
            dx, dy = x1-x0, y1-y0
            u, v = x[:, left:right]-x0, y[a:b]-y0
            k = ((u*dx+v*dy)/(dx*dx+dy*dy)).clip(0., 1.)
            score = ramp(radius+feather, radius-feather, np.hypot(u-k*dx, v-k*dy))
            band = result[a:b, left:right]
            np.maximum(band, score, out=band)
        return result

    def corridor(west, east, y0, y1, feather):
        def edge(samples):
            return np.interp(y, *np.array(samples, dtype="f").T).astype("f")
        bottom = ramp(y0-feather, y0+feather, y)
        top = ramp(y1+feather, y1-feather, y)
        return bottom*top*ramp(-feather, feather, np.minimum(x-edge(west), edge(east)-x))

    if parking == "T13":
        # GP 接口后方的泪滴状灰色硬地。朝向车手的一边为反坡，沿草脊保留两条窄辙。
        area = corridor(
            [(-1776, -966), (-1757, -995), (-1742, -990), (-1721, -955)],
            [(-1776, -929), (-1770, -911), (-1758, -910), (-1741, -913),
             (-1730, -920), (-1718, -931)], -1775., -1720., 1.86,
        )
        hard = corridor(
            [(-1761, -950), (-1758, -975), (-1750, -991), (-1746, -995),
             (-1743, -973), (-1730, -960), (-1722, -940)],
            [(-1761, -950), (-1757, -932), (-1752, -917), (-1744, -916),
             (-1737, -918), (-1729, -925), (-1722, -940)], -1759.7, -1724.7, .87,
        )
        hard = np.maximum(hard, path([(-989., -1746.), (-971., -1720.)], 3.26, .67))
        inner = [(-979., -1757.8), (-970.6, -1761.5), (-958., -1764.9), (-945.4, -1765.1),
                 (-932., -1763.4), (-919., -1759.2), (-912., -1756.5)]
        grit = path(inner, .234, .36)
        grit = np.maximum(grit, path([(u, v-1.6) for u, v in inner], .18, .23))
        grit = np.maximum(grit, path([(-953., -1761.), (-938., -1760.3), (-916., -1753.)], .46, .81)*.39)
    elif parking:
        # Brünnchen 外侧，旧场坪在绿带中间有步行通道，靠车道的裸土路保持连续。
        area = corridor(
            [(1631, 3192), (1650, 3182), (1724, 3178), (1754, 3170), (1778, 3174)],
            [(1623, 3281), (1645, 3319), (1690, 3342), (1706, 3346), (1736, 3219),
             (1752, 3211), (1772, 3186)], 1626, 1774, 2.6,
        )
        south = np.interp(x, [3184, 3230, 3284, 3319], [1644, 1639, 1626, 1646]).astype("f")
        area *= ramp(-3.8, 3.8, y-south)
        close = [(3191.8, 1647.), (3191.4, 1685.), (3189.6, 1713.6), (3187.5, 1745.)]
        walk = [(3188.4, 1648.), (3186., 1679.), (3183.7, 1713.), (3182.2, 1744.),
                (3174.5, 1766.), (3158., 1775.)]
        grit = path(walk, 5.56, 1.34)
        grit = np.maximum(grit, path([(3175., 1768.), (3197., 1751.), (3213., 1746.)], 3.15, 1.59))
        grit = np.maximum(grit, path(close, .78, .47))
        green = path([(3198., 1680.2), (3212., 1677.), (3250., 1669.8)], 2.15, .77)
        green = np.maximum(green, path([(3259., 1669.), (3286., 1662.4), (3313., 1658.)], 2.59, .85))
        hard = ramp(-.28, .36, x - (3193.4 - .058*(y-1652.))) * (1. - green)
        hard = np.maximum(hard, path([(3184., 1764.), (3194., 1753.)], 4.82, .74))
        # 在向林缘抬升的上半区留下几条已经褪色的浅色定位线。
        for j in range(4):
            a, b = 3199.+j*19.4, 1736.-j*4.74
            paint = path([(a-5.4, b-20.7), (a, b), (a+13., b-3.25), (a+7.8, b-24.)], .112, .19)
            grit = np.maximum(grit, paint*.57)
        hard *= .89 + .109*ramp(0., 2., 1680. - .193*(x-3200.)-y)
    else:
        # Pflanzgarten，林缘内有一条狭窄脚道和岔往外侧公路的碎石路。
        area = corridor(
            [(999, 2743.), (1025, 2741.), (1095, 2739.), (1134, 2747.), (1192, 2751.), (1240, 2761.)],
            [(998, 2790.), (1058, 2804.), (1148, 2844.), (1204, 2873.), (1236, 2782.)],
            994., 1244., 4.35,
        )
        track = [(2749., 1013.), (2751.7, 1033.), (2761.8, 1083.),
                 (2767.8, 1109.), (2777.7, 1130.), (2780.6, 1154.), (2783., 1175.),
                 (2788., 1180.), (2803., 1189.), (2829., 1198.)]
        verge = [(2744., 1015.), (2744.2, 1056.), (2742.3, 1090.), (2745.2, 1114.)]
        road = [(2758., 970.), (2762., 999.), (2768., 1025.), (2779., 1051.),
                (2798., 1097.), (2813., 1128.), (2833., 1161.), (2866., 1200.)]
        grit = path(track, 2.31, .93)
        grit = np.maximum(grit, path(verge, 1.46, .68))
        grit = np.maximum(grit, path([(2783., 1176.), (2779., 1196.), (2779., 1216.)], .78, .43))
        grit = np.maximum(grit, path([(2771., 1126.), (2766., 1120.), (2754., 1095.)], .42, .32)*.52)
        hard = path(road, 3.99, .39)
        hard = np.maximum(hard, path([(2750., 1013.), (2766., 1011.)], 3.77, .82))
        grit *= (1. - hard*.84)
    assert np.isfinite(area).all() and area.max() > .98 and hard.max() > .89 and grit.max() > .95
    pixels = np.stack([area, hard, grit, np.ones_like(area)], axis=-1)
    return (ox, oy, width, height), pixels.astype("f")


def service_bank(scene, ground):
    """用 T13 计时线西侧实测的弧形边线安放次级防护网和前坡上的草丛。"""
    from blender_gates import parking_ground
    from furniture import fencing

    point = parking_ground(ground, (-954., -1747., 144.))
    where = group(scene.collection, "26C   /   T13  ·  service bank")
    # 此处为 GP 接口北侧，与原独立防撞栏和靠弯道的主防护网保持间距。
    path = [(-993., -1757.), (-970., -1765.), (-957., -1770.), (-948., -1771.8),
            (-938., -1771.7), (-929., -1771.), (-920., -1769.4), (-915., -1767.)]
    posts = []
    for a, b in pairwise(path):
        count = int(np.ceil(np.linalg.norm(np.subtract(a, b)) / 2.9))
        posts.extend(point(q) for q in np.linspace(a, b, count, endpoint=False))
    posts.append(point(path[-1]))
    fencing(where, np.array(posts), -1, bpy.data.materials["Ring / diamond catch mesh"],
            bpy.data.materials["Ring / Woven mesh supports"], 1301)
    where["Posts"] = len(posts)
    # 暖黄草茬与青绿细草相间，散布边界沿起伏的车辙向下收窄。
    rng = np.random.default_rng(1021)
    axis = np.array([(-980., -1759.), (-972., -1762.), (-959., -1765.5), (-946., -1765.4),
                     (-932., -1763.7), (-919., -1759.3), (-912., -1756.7)])
    x = rng.uniform(axis[0, 0], axis[-1, 0], 2680)
    y = np.interp(x, *axis.T) + rng.uniform(-3.45, 2.16, len(x))
    p = np.stack([point(q) for q in zip(x, y)])
    p[:, 2] -= .023
    n = len(p)
    size = rng.uniform(.48, 1.1, n)
    scale = np.c_[size, size, size*rng.uniform(.52, .99, n)]
    angle = np.c_[np.zeros((n, 2)), rng.uniform(0., 6.283, n)]
    tint = rng.uniform(.61, 1.08, (n, 1)) * np.array([1.24, .91, .77])
    plant = bpy.data.objects["Source / Eifel Ryegrass"]
    specimen(where, plant, p, scale, angle, tint, 118., rng, .026, taper=24.)
    where["Tufts"] = n


def spectator_ground(scene, ground):
    """观赛区和 T13 共用原地形顶点、植被着色和法线。用世界坐标采样分类图。"""
    terrain = scene.objects["Eifel / DGM1 surveyed ground"].data
    ids = get(terrain.polygons, "material_index", (len(terrain.polygons),), "i")
    v = ground["v"]
    for parking, title in [(True, "Brünnchen"), (False, "Pflanzgarten"), ("T13", "T13")]:
        (ox, oy, width, height), pixels = access_map(parking)
        x, y = v[:, :2].T
        inside = (x > ox) & (x < ox+width) & (y > oy) & (y < oy+height)
        cells = ground["f"]
        # 只替换框内及紧邻的三角面，框外遮罩完全透明。
        selected = inside[cells].any(axis=1)
        assert not ids[selected].any()
        ids[selected] = len(terrain.materials)
        surf = terrain.materials[0].copy()
        surf.name = "Eifel / " + title + "  ·  spectator paths"
        terrain.materials.append(surf)
        label = title + " / DOP20 ground classes"
        h, w = pixels.shape[:2]
        im = bpy.data.images.new(label, w, h, alpha=False, is_data=True)
        im.colorspace_settings.name = "Non-Color"
        im.pixels.foreach_set(np.ascontiguousarray(pixels).ravel())
        im.update()
        im.pack()
        assert im.packed_file and im.size[:] == (w, h)
        tree = surf.node_tree
        p = world(tree)
        origin = make(tree, "ShaderNodeVectorMath")
        origin.operation = "SUBTRACT"
        plug(tree, p, origin.inputs[0])
        origin.inputs[1].default_value = (ox, oy, 0.)
        uv = make(tree, "ShaderNodeVectorMath")
        uv.operation = "MULTIPLY"
        plug(tree, origin.outputs[0], uv.inputs[0])
        uv.inputs[1].default_value = (1./width, 1./height, 0.)
        tex = make(tree, "ShaderNodeTexImage")
        tex.image = im
        tex.extension = "CLIP"
        plug(tree, uv.outputs[0], tex.inputs[0])
        amount, parking_area, foot = channels(tree, tex.outputs[0])
        # 地表类别与冠高交叠的林缘回到林下材质，只有能确认的硬化路面优先。
        canopy = next(n for n in tree.nodes if n.type == "ATTRIBUTE" and n.attribute_name == "ringPaint")
        wood = channels(tree, canopy.outputs["Color"])[1]
        clearing = remap(tree, wood, .29, .85, 1., .035)
        hard = op(tree, "MAXIMUM", parking_area, foot)
        amount = op(tree, "MULTIPLY", amount, op(tree, "MAXIMUM", clearing, hard))
        bs = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
        base = bs.inputs["Base Color"].links[0].from_socket
        stains = noise(tree, p, .074, 3.7)
        dust = noise(tree, p, .67, 3.4)
        gravel = noise(tree, p, 2.8, 2.3)
        marks = op(tree, "ADD", op(tree, "MULTIPLY", dust, .39), op(tree, "MULTIPLY", stains, .61))
        dry = remap(tree, marks, .32, .75, .03, .79)
        turf = mix(tree, (.052, .095, .024), (.168, .153, .072), dry)
        paving = mix(tree, (.068, .065, .06), (.18, .174, .17), dry)
        paving = mult(tree, paving, remap(tree, stains, .32, .61, .79, 1.145))
        walk = mix(tree, (.179, .141, .101), (.301, .259, .209), dry)
        ground_colour = mix(tree, turf, paving, parking_area)
        ground_colour = mix(tree, ground_colour, walk, foot)
        ground_colour = mult(tree, ground_colour, remap(tree, gravel, .22, .78, .67, 1.29))
        ground_colour = mult(tree, ground_colour, remap(tree, dust, .24, .77, .65, 1.24))
        plug(tree, mix(tree, base, ground_colour, amount), bs.inputs["Base Color"])
        tidy(tree)
        surf["Coverage / square metres"] = round(float(pixels[:, :, 0].sum())/25., 2)
        scene[label] = int(selected.sum())
        log(label, int(selected.sum()), "triangles", surf["Coverage / square metres"], "m²")
    put(terrain.polygons, "material_index", ids, "i")
    service_bank(scene, ground)
