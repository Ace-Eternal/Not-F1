"""纽北干燥路面摄影版。原始顶点、材质编号、四套既有 UV 和车辆动画保持不变。"""

import json
import math
import os
import sys
from pathlib import Path

import bpy
import numpy as np
from blender_road import KAR, WORK, Ribbon, corner_uv, get, group, log
from mathutils import Vector

# 回旋弯摄影工程包含已校准的石材扫描及材质工具。避免继承它的工作目录。
_here = Path.cwd()
sys.path.insert(0, str(KAR / "source"))
try:
    from photo_road import photo, rotated
    from studio import (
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
finally:
    sys.path.pop(0)
    os.chdir(_here)

INK_UV = "Fan paint • 64 px per m"
INK = "Eifel / spectator paint"
RUBBER = "Eifel / racing line"
DATA = WORK / "finish"


def packed(name, path):
    img = bpy.data.images.load(str(path), check_existing=False)
    img.name = name
    img.colorspace_settings.name = "Non-Color"
    img.pack()
    assert img.packed_file and min(img.size) > 0
    return img


def layout(mesh, meta):
    """每个四边形按中心里程选格。跨格面由两米重叠区插值，空白面统一采样黑边。"""
    span, pad = meta["span"], meta["pad"]
    rows, cols = meta["rows"], meta["columns"]
    half = meta["half"]
    uv = get(mesh.uv_layers["Metres"].data, "uv", (len(mesh.loops) // 4, 4, 2))
    s, d = uv[:, :, 0], -uv[:, :, 1]
    lookup = np.full(20832 // span, -1, dtype=int)
    lookup[meta["indices"]] = np.arange(len(meta["indices"]))
    tile = np.floor(s.mean(axis=1) / span).astype(int)
    pos = lookup[tile]
    u = (s - tile[:, None] * span + pad) / (span + 2 * pad)
    v = 0.5 + d / (2 * half)
    assert u.min() > 0 and u.max() < 1
    uv[:, :, 0] = ((pos % cols)[:, None] + u) / cols
    uv[:, :, 1] = ((pos // cols)[:, None] + np.clip(v, 0.002, 0.998)) / rows
    uv[pos < 0] = (0.5 / cols, 0.003 / rows)
    assert np.isfinite(uv).all() and uv.min() >= 0 and uv.max() <= 1
    corner_uv(mesh, INK_UV, uv)
    mesh.uv_layers.active = mesh.uv_layers["Metres"]
    mesh.uv_layers["Metres"].active_render = True


def layer(t, im, uv):
    n = make(t, "ShaderNodeTexImage")
    n.name = n.label = im.name
    n.image = im
    n.extension = "EXTEND"
    plug(t, uv, n.inputs["Vector"])
    return n.outputs[0]


def original_channels(t, suffix):
    img = next(
        n for n in t.nodes if n.type == "TEX_IMAGE" and n.image.name.endswith(suffix)
    )
    return next(
        link.to_node
        for link in img.outputs[0].links
        if link.to_node.type == "SEPARATE_COLOR"
    ).outputs


def reduce_ghosts(t):
    # 原航片保留为退化旧漆的微弱底色。处理节点置于计时线与白漆取最大值之前。
    for ch in original_channels(t, " / marks")[:2]:
        targets = [lk.to_socket for lk in ch.links]
        value = remap(t, ch, 0.10, 0.66, 0.0, 0.047)
        for target in targets:
            plug(t, value, target)


def finish_mat(mat, slot, images):
    """在原始扫描材质上叠加颗粒、胎迹与题字，沿用旧有的混凝土接缝和几何法线。"""
    t = mat.node_tree
    bs = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    col, rough, normal = [
        bs.inputs[name].links[0].from_socket
        for name in ("Base Color", "Roughness", "Normal")
    ]

    def mul(a, b):
        return op(t, "MULTIPLY", a, b)

    def add(a, b):
        return op(t, "ADD", a, b)

    def inv(x):
        return op(t, "SUBTRACT", 1, x)

    def clamp(x, a=0.0, b=1.0):
        return remap(t, x, a, b, a, b)

    def grain_size(v, scale, label, octaves=2.0):
        field = noise(t, v, scale, octaves, 0.57)
        field.node.label = label
        return field

    pos = world(t)
    # 三种物理尺度，世界坐标保证跨越里程分区不会重置。坡面反射使用原切线法线。
    coarse = grain_size(pos, 1.85, "Drying / 54 cm", 4)
    grit = grain_size(pos, 23.0, "Stone clusters / 43 mm")
    fleck = grain_size(pos, 104.0, "Fine aggregate / 9.6 mm")
    stone = channels(
        t, photo(t, "stone.png", rotated(t, uvmap(t, "Metres"), 0.866, 0.263))
    )
    pebbles, _, pits = stone
    high = add(mul(grit, 0.45), mul(fleck, 0.55))
    exposure = remap(t, high, 0.27, 0.74, 0.39, 1.69)
    texture = mul(exposure, remap(t, pebbles, 0.27, 0.80, 0.67, 1.38))
    height = add(mul(high, 0.74), mul(pebbles, 0.26))
    if slot == 0:
        # 车轮经过处密实，旧沥青仍然保留漫反射，抑制原来宽而亮的塑料感反光。
        track = original_channels(t, "traffic" if images else "traffic.png")[0]
        bs.inputs["Specular IOR Level"].default_value = 0.167
        col = mult(t, col, (1.015, 1.012, 1.018))
        col = mult(t, col, remap(t, coarse, 0.25, 0.76, 0.864, 1.138))
        col = mult(t, col, inv(mul(track, 0.083)))
        rough = add(rough, remap(t, grit, 0.22, 0.75, -0.041, 0.146))
        if images:
            reduce_ghosts(t)
            deposit, seam, tone = channels(t, layer(t, images[1], uvmap(t, "Scuffs")))
            col = mult(t, col, remap(t, tone, 0.0, 1.0, 0.614, 1.384))
            ink = layer(t, images[0], uvmap(t, INK_UV))
            red, green, blue = channels(t, ink)
            coverage = op(t, "MAXIMUM", op(t, "MAXIMUM", red, green), blue)
            # 油漆已按通道预乘。橡胶覆盖颜料，表面孔洞和轮迹都会磨掉部分油漆。
            weather = clamp(
                add(remap(t, grit, 0.26, 0.74, 0.57, 1.18), mul(-0.68, pits))
            )
            weather = mul(weather, inv(mul(track, 1.02)))
            amount = mul(coverage, weather)
            col = mult(t, col, inv(amount))
            col = mix(t, col, mult(t, ink, (0.58, 0.575, 0.565)), weather, "ADD")
            col = mult(t, col, inv(mul(deposit, 0.69)))
            col = mult(t, col, inv(mul(seam, 0.59)))
            rough = add(rough, add(mul(deposit, -0.071), mul(seam, -0.14)))
            rough = add(rough, mul(amount, -0.038))
            height = add(height, add(mul(amount, 0.10), mul(seam, 0.18)))
        # 同样的日光下，压实面有更窄的掠射反光。仅橡胶堆积和灌缝允许更低的粗糙度。
        rough = clamp(add(rough, mul(track, 0.021)), 0.58, 0.90)
        if images:
            rough = add(rough, mul(-0.085, op(t, "MAXIMUM", deposit, seam)))
        col = mult(t, col, texture, 0.94)
        normal = bump(t, height, 0.59, 0.0031, normal)
    else:
        # 修补板、路肩、排水沟和边线分别保留原色，让暴露石子与漆膜的反光有区别。
        col = mult(t, col, texture, {1: 0.55, 2: 0.48, 3: 0.70, 5: 0.38}[slot])
        col = mult(t, col, remap(t, coarse, 0.29, 0.71, 0.87, 1.06))
        if slot == 2:
            col = mult(t, col, (1.08, 0.979, 0.956))
        if slot in (2, 5):
            # 沿着车轮方向分布的蹭痕有长短和断口，漆下的露骨料保留混凝土砂粒。
            local = uvmap(t, "Metres")
            stretch = make(t, "ShaderNodeVectorMath")
            stretch.operation = "MULTIPLY"
            plug(t, local, stretch.inputs[0])
            stretch.inputs[1].default_value = (0.64, 14.3, 1.0)
            rubber = grain_size(stretch.outputs[0], 2.42, "Shoulder / lateral scrub", 3.0)
            along = grain_size(local, 0.44, "Shoulder / tyre contact", 3.0)
            rub = mul(remap(t, rubber, 0.55, 0.76, 0, 1), remap(t, along, 0.51, 0.70, 0, 1))
            chip = add(mul(0.50, grit), add(mul(0.26, fleck), mul(0.24, coarse)))
            flake = remap(t, add(chip, mul(0.085, rub)), 0.605, 0.684, 0.0, 0.88)
            undercoat = (0.162, 0.142, 0.114) if slot == 2 else (0.065, 0.062, 0.054)
            col = mix(t, col, mult(t, undercoat, texture), flake)
            col = mult(t, col, inv(mul(rub, 0.57)))
            height = add(height, mul(flake, -0.34))
            rough = add(rough, add(mul(flake, 0.12), mul(rub, -0.079)))
        rough = clamp(add(rough, remap(t, high, 0.25, 0.75, -0.045, 0.096)), 0.43, 0.94)
        normal = bump(t, height, 0.40, 0.0021, normal)
    for name, output in [("Base Color", col), ("Roughness", rough), ("Normal", normal)]:
        plug(t, output, bs.inputs[name])
    tidy(t)
    mat["Finish"] = "Eifel / dry • v2"


def daylight(scene):
    """同一个西南偏西的太阳方向用于云层、车身反射、林间投影。"""
    azimuth, altitude = 259.66, 39.13
    a, e = math.radians(azimuth), math.radians(altitude)
    v = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
    sun = next(o for o in scene.objects if o.type == "LIGHT" and o.data.type == "SUN")
    sun.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler()
    sun.location = v * 100
    sun.name = "Eifel / sun WSW"
    sun.data.energy = 6.46
    sun.data.angle = math.radians(0.56)
    sun.data.color = (1.0, 0.89, 0.764)
    for node in scene.world.node_tree.nodes:
        if node.type == "MAPPING":
            node.inputs["Rotation"].default_value[2] = math.radians(
                180 - 360 * 2458.5 / 4096
            ) - math.atan2(v.y, v.x)
            node.inputs["Scale"].default_value[2] = math.tan(
                math.radians(90 - 180 * 356.5 / 2048)
            ) / math.tan(e)
        elif node.type == "BACKGROUND":
            node.inputs["Strength"].default_value = 1.59
        elif node.type == "MIX_RGB":
            node.inputs[2].default_value = (0.854, 0.977, 1.105, 1.0)
    scene.view_settings.exposure = 0.074
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.cycles.filter_width = 1.0
    scene.render.motion_blur_shutter = 0.026
    scene.cycles.adaptive_threshold = 0.009
    comp = scene.compositing_node_group.nodes
    comp["Path length in air"].inputs[1].default_value = 0.18
    comp["Coated lens • highlight diffusion"].inputs["Strength"].default_value = 0.036
    scene["Sun azimuth / elevation"] = (azimuth, altitude)


def apply(scene, road):
    if scene.get("Road finish"):
        raise ValueError("请使用原版 edge.blend，避免重复叠加材质")
    meta = json.loads((DATA / "ink.json").read_text())
    images = packed(INK, DATA / "ink.png"), packed(RUBBER, DATA / "rubber.png")
    assert images[0].size[:] == (
        meta["columns"] * (meta["span"] + 2 * meta["pad"]) * meta["pixels_per_metre"],
        meta["rows"] * 2 * meta["half"] * meta["pixels_per_metre"],
    )
    palettes = {}
    sections = [o for o in scene.objects if "Survey begin" in o]
    assert len(sections) == scene["Pavement sections"]
    for ob in sections:
        local = "Local station origin" in ob
        if not local:
            layout(ob.data, meta)
        mats = tuple(ob.data.materials)
        palettes.setdefault(local, mats)
        assert mats == palettes[local]
    for local, mats in palettes.items():
        for slot in (0, 1, 2, 3, 5):
            finish_mat(mats[slot], slot, None if local else images)
    daylight(scene)
    r = Ribbon(road)
    shoulder_material()
    kerb_grass(scene, r)
    loose_rubber(scene, r)
    install_details(scene, r)
    scene["Road finish"] = "Dry asphalt • Eifel"
    scene["Spectator paint"] = json.dumps(meta)
    log(
        "Dry surface",
        len(sections),
        "sections,",
        meta["inscriptions"],
        "artwork entries",
    )


# 各组参数依次为同步车辆的帧号、相机与目标的里程/偏距/高度、焦距、光圈、对焦距离。
# 独立副机位不触碰原有 32 个标记和追焦关键帧。
DETAILS = (
    (240, "Brünnchen", (14537.7, -4.78, 3.31), (14528.5, 0.07, 0.14), 32, 10, 9.5),
    (250, "Pflanzgarten", (15396.0, -1.94, 2.31), (15382.7, 0.74, -0.15), 38, 11, 10.5),
    (20, "Karussell", (12015.1, -0.8, 2.60), (12035, -0.85, -0.60), 29, 10, 8.5),
    (160, "Fuchsröhre", (4772, -3.50, 0.66), (4817, -1.36, -1.88), 33, 16, 4.5),
)


def install_details(scene, r):
    album = group(scene.collection, "15   /   Eifel  ·  pavement studies")

    def at(s, dx, h):
        return r.pose(s, r.middle(s) + dx, h)

    for f, name, eye, look, lens, stop, focus in DETAILS:
        label = f"Road {f:03d}  /  {name}"
        data = bpy.data.cameras.new(label)
        data.lens = lens
        data.sensor_width = 36
        data.clip_start, data.clip_end = 0.02, 20000
        data.dof.use_dof = True
        data.dof.focus_distance = focus
        data.dof.aperture_fstop = stop
        data.dof.aperture_blades = 9
        ob = bpy.data.objects.new(label, data)
        album.objects.link(ob)
        ob.location = at(*eye)
        ob.rotation_euler = (
            (at(*look) - ob.location).to_track_quat("-Z", "Y").to_euler()
        )
        ob["Pavement exposure"] = f


def select_details(scene):
    """只在命令行的临时渲染会话切换副机位。"""
    detail = {
        o["Pavement exposure"]: o for o in scene.objects if "Pavement exposure" in o
    }
    if not detail:
        raise ValueError("当前工程没有路面副机位")
    for marker in scene.timeline_markers:
        if marker.frame in detail:
            marker.camera = detail[marker.frame]


def shoulder_material():
    """增加草地的深浅过渡，保留林地与硬化地带的测绘分类，不更改地表轮廓。"""
    mat = bpy.data.materials["Eifel / Ring verge"]
    t = mat.node_tree
    bs = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    colour = bs.inputs["Base Color"].links[0].from_socket
    bands = next(n for n in t.nodes if n.type == "SEPARATE_COLOR")
    hard = op(t, "MAXIMUM", bands.outputs[1], bands.outputs[2])
    # 区段边界的 ringPaint.r 为零，和没有测绘分类的道路网格使用同一套草皮。
    boundary = op(t, "MULTIPLY", bands.outputs[0], hard)
    grass = op(t, "SUBTRACT", 1.0, boundary)
    p = world(t)
    density = noise(t, p, 0.26, 5, 0.63)
    tufts = noise(t, p, 8.0, 3, 0.66)
    spring = mix(
        t,
        (0.49, 0.82, 0.57),
        (0.89, 1.13, 0.89),
        remap(t, density, 0.29, 0.74, 0.0, 1.0),
    )
    colour = mult(t, colour, spring, grass)
    colour = mult(t, colour, remap(t, tufts, 0.31, 0.66, 0.56, 1.39), grass)
    plug(t, colour, bs.inputs["Base Color"])
    tidy(t)


def contact(r, i, j, x, y):
    """重用路带的三角剖分，将视觉细节贴在原始表面上。"""
    a, b, c, e = r.v[i, j], r.v[i, j + 1], r.v[i + 1, j + 1], r.v[i + 1, j]
    along = np.where(x < y, c - b, e - a)
    across = np.where(x < y, b - a, c - e)
    return a + x * along + y * across, along


def runoff_mask(s, left, d):
    """由正射图沿赛道法线量取四块浅砾带。d 表示到测绘路带外缘的公制距离。"""
    # 每个控制点依次为全圈里程、靠路侧和靠栏侧的退距。最大宽度另受护栏限制。
    profiles = (
        (True, [(3866., -.08, 1.8), (3876., -.25, 4.3), (3902., -.25, 11.1),
                (3920., -.25, 13.), (4008., -.25, 11.1), (4027., .03, 7.), (4055., .18, 4.4)]),
        (True, [(14571., .84, 4.8), (14586., .62, 6.47), (14620., .34, 6.48), (14637., .48, 2.37)]),
        (True, [(15407., .095, 3.25), (15420., .23, 5.62), (15443., 1.06, 8.42),
                (15465., 1.19, 8.73), (15493., 1.08, 8.19), (15514., .81, 7.87)]),
        (False, [(16793., .53, 2.13), (16813., .19, 6.1), (16834., .17, 5.02),
                 (16896., .18, 4.14), (16909., .85, 3.11)]),
    )
    s, left, d = np.broadcast_arrays(s, left, d)
    mask = np.zeros(s.shape, dtype="f")
    for side, knots in profiles:
        station, inner, outer = np.array(knots).T
        use = (left == side) & (s > station[0]) & (s < station[-1])
        if not use.any():
            continue
        q = s[use]
        end = np.minimum(q-station[0], station[-1]-q)
        width = np.minimum(d[use]-np.interp(q, station, inner), np.interp(q, station, outer)-d[use])
        mask[use] = np.clip(end / 4.5, 0., 1.) * np.clip(.5 + width*1.94, 0., 1.)
    return mask


def kerb_grass(scene, r):
    """仅在草地材质与路肩交接的窄带复用工程内的修剪羊茅。"""
    from grove import specimen

    edge = group(scene.collection, "17   /   Mown kerb edges")
    rng = np.random.default_rng(328)
    s = rng.uniform(0, r.s[-1], 184000)
    i = np.searchsorted(r.s, s, side="right") - 1
    j = rng.choice([0, 1, 120, 121], len(i))
    valid = r.style[i, j, 3] == 6
    if r.ks is not None:
        valid &= r.ks[i] < 0
    # 硬化的桥肩和场坪不长草，台阶处保留少量缝隙中可生长的植株。
    right = j > 60
    valid &= ~((s > 8025.) & (s < 8046.))
    valid &= ~(right & (s > 7994.) & (s < 8052.))
    valid &= ~(right & (s > 19197.) & (s < 19432.))
    valid &= ~(right & ((s < 108.) | (s > 20635.)))
    valid &= runoff_mask(s, ~right, -.06) < .34
    i, j, s = i[valid], j[valid], s[valid]
    x = ((s - r.s[i]) / (r.s[i + 1] - r.s[i]))[:, None]
    points, _ = contact(r, i, j, x, rng.uniform(0.08, 0.92, x.shape))
    points[:, 2] -= 0.005
    for k in range(4):
        obj = bpy.data.objects[f"Source / Fine fescue {k + 1}"]
        box = np.asarray(obj.bound_box)
        batch = points[k::4]
        n = len(batch)
        w = rng.uniform(0.098, 0.224, n) / np.mean(np.ptp(box[:, :2], axis=0))
        h = rng.uniform(0.019, 0.062, n) / box[:, 2].max()
        angles = np.c_[rng.normal(0.0, 0.14, (n, 2)), rng.uniform(-np.pi, np.pi, n)]
        colors = rng.uniform(0.75, 1.1, (n, 1)) * [0.79, 0.94, 0.78]
        specimen(edge, obj, batch, np.c_[w, w, h], angles, colors, 46.0, rng, 0.006, taper=16.0)
    scene["Kerb tufts"] = len(points)


def loose_rubber(scene, r):
    """在弯道外缘堆积少量橡胶粒。复用原工程的近景实例剔除，不写入物理接触层。"""
    import bmesh
    from grove import specimen
    from studio import shader

    rng = np.random.default_rng(551)
    where = group(scene.collection, "18   /   Rubber marbles  ·  loose surface")
    library = group(where, "Eifel / rubber library")
    library.hide_render = library.hide_viewport = True
    # 在原测绘左右法向上比较前后各 15 米的转角，正向右转时优先积在左侧。
    km = np.arange(0.0, 20832.0, 2.0)
    tangent = np.column_stack([np.interp(km, r.s, v) for v in r.basis.T])
    change = np.roll(tangent, -7, 0) - np.roll(tangent, 7, 0)
    turn = (change * tangent[:, ::-1] * [1.0, -1.0]).sum(axis=1)
    weights = 0.045 + np.minimum(abs(turn), 0.72)
    # 大回旋弯原有独立碎石与橡胶实例，防止在重合范围重复铺设。
    if r.ks is not None:
        low, high = r.s[r.ks > 0][[0, -1]]
        weights[(km >= low - 12) & (km <= high + 12)] = 0
    n = 4600
    centre = rng.choice(len(km), n, p=weights / weights.sum())
    side = np.where(
        rng.random(n) < 0.72, -np.sign(turn[centre]), rng.choice([-1.0, 1.0], n)
    )
    depth = rng.uniform(0.05, 1.46, n) ** 1.25
    population = 0
    for kind, color in enumerate(
        [(0.008, 0.008, 0.009), (0.016, 0.015, 0.014), (0.028, 0.026, 0.023)]
    ):
        cluster = rng.integers(0, n, 31200)
        s = (km[centre[cluster]] + rng.normal(0.0, 1.34, len(cluster))) % 20832.0
        i = np.searchsorted(r.s, s, side="right") - 1
        x = (s - r.s[i]) / (r.s[i + 1] - r.s[i])
        outside = side[cluster]
        edge = np.where(
            outside < 0, np.interp(s, r.s, r.left), np.interp(s, r.s, r.right)
        )
        d = edge - outside * (depth[cluster] + rng.normal(0.0, 0.245, len(s)))
        j = np.zeros_like(i)
        for k in range(0, len(i), 2048):
            q = slice(k, k + 2048)
            a = r.d[i[q]]
            grid = a + x[q, None] * (r.d[i[q] + 1] - a)
            j[q] = np.clip((grid < d[q, None]).sum(1) - 1, 0, grid.shape[1] - 2)
        take = np.isin(r.style[i, j, 3], [0, 2, 3, 5])
        i, j, d, x = (data[take] for data in (i, j, d, x))
        low = r.d[i, j] + x * (r.d[i + 1, j] - r.d[i, j])
        high = r.d[i, j + 1] + x * (r.d[i + 1, j + 1] - r.d[i, j + 1])
        y = np.clip((d - low) / np.maximum(high - low, 0.001), 0, 1)[:, None]
        x = x[:, None]
        points, along = contact(r, i, j, x, y)
        m = len(points)
        size = 0.0024 + 0.014 * rng.random(m) ** 2.2
        scales = np.c_[
            size, size * rng.uniform(0.28, 0.68, m), size * rng.uniform(0.18, 0.41, m)
        ]
        yaw = np.arctan2(along[:, 1], along[:, 0]) + rng.normal(0.0, 0.46, m)
        pitch = -np.arctan2(along[:, 2], np.hypot(along[:, 0], along[:, 1]))
        angles = np.c_[rng.normal(0.0, 0.17, m), pitch, yaw]
        # 三个独立的碎块原型，贴着底面埋入，避免漂浮。
        mesh = bpy.data.meshes.new(f"Fragment {kind}")
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
        for v in bm.verts:
            v.co *= rng.uniform(0.76, 1.24)
        bm.to_mesh(mesh)
        bm.free()
        mat, _, _ = shader(f"Tyre debris {kind}", color, rough=0.78)
        mesh.materials.append(mat)
        model = bpy.data.objects.new(f"Source / Tyre debris {kind}", mesh)
        library.objects.link(model)
        assert np.isfinite(points).all() and np.isfinite(angles).all()
        specimen(
            where, model, points, scales, angles, np.ones_like(scales), 55.0, rng, 0.008, taper=20.0
        )
        population += m
    scene["Loose rubber count"] = population
    log("Rubber fragments", population)


# 沿全圈取驾驶视线。跨线设施前后、铺装分界与连续弯分别留出多个观察点。
DRIVER_STATIONS = (
    0, 31, 54, 83, 105, 120, 160, 529, 929, 1030, 1668, 1950, 2454, 2850, 3450, 3860,
    3980, 4029, 4040, 4105, 4310, 4500, 4772, 4884, 5020, 5350, 5728, 6090, 6128, 6530,
    6981, 7470, 7710, 7774, 7786, 7884, 7944, 8260, 8810, 9344, 9870, 10211, 10690, 11168,
    11408, 11992, 12128, 12676, 13260, 13720, 14130, 14490, 14516, 14539, 15030, 15369,
    15401, 15890, 16331, 16962, 17400, 17982, 18063, 18081, 18101, 18350, 18785, 19130,
    19252, 19258, 19341, 19345, 19603, 19775, 19813, 19829, 20012, 20480, 20660, 20735, 20763,
    20818, 20822,
)


def apply_scenery(scene, road):
    """把驾驶可见的建筑、绿化和路边细部加到已通过路面检查的工程。"""
    from blender_gates import apply_gates, apply_parking
    from blender_verge import apply_banks, apply_verge, spectator_ground
    from blender_views import driver_views
    from blender_village import apply_landmarks, apply_village
    from blender_woodland import apply_woodland

    if "Road finish" not in scene or "Driver stations" in scene:
        raise ValueError("请以已完成 finish 且尚未装配驾驶场景的工程为输入")
    r = Ribbon(road)
    # 先做分组网格的精确换件，再追加门、塔和植物，避免在新构件中匹配旧轮廓。
    village = apply_village(scene, r)
    gates = apply_gates(scene, r)
    install_signs(scene, gates)
    apply_landmarks(scene, village)
    slope = apply_verge(scene, r)
    apply_woodland(scene, r)
    apply_banks(scene, *slope)
    spectator_ground(scene, slope[0])
    apply_parking(scene, slope[0])
    fence_wire()
    surface_polish(scene)
    stripe_edges(scene)
    # 混交林一根射线可穿过数十层透明枝叶。避免透明卡片间的空隙被着成黑色。
    scene.cycles.transparent_max_bounces = 128
    scene.cycles.min_transparent_bounces = 12
    eyes = driver_views(scene, r, DRIVER_STATIONS)
    install_landscape(scene, eyes, r)
    scene["Driver stations"] = sorted(eyes)
    scene["Driver still frame"] = next(
        m.frame for m in scene.timeline_markers if m.camera and "Car station m" not in m.camera
    )
    bpy.context.view_layer.update()
    log("Driver cameras", len(eyes), "at height 0.846 m")


def install_landscape(scene, eyes, r):
    """保留原追焦动画，通过移轴留出桥口、路牌和建筑的边界。"""
    album = group(scene.collection, "18   /   Landscape and track architecture")
    cameras = {m.frame: m.camera for m in scene.timeline_markers if m.camera}
    shots = {
        110: (1.15, .122, .02),
        150: (.71, .127, .012),
        190: (.785, .084, .003),
        280: (1.13, .077, -.023),
    }
    for f, (zoom, x, y) in shots.items():
        cam = cameras[f].copy()
        cam.data = cameras[f].data.copy()
        cam.name = cam.data.name = f"Track {f:03d}  /  {cam['Lap sector']}"
        cam.data.lens *= zoom
        cam.data.shift_x, cam.data.shift_y = x, y
        cam["Pavement exposure"] = f
        album.objects.link(cam)
    # 取车手的真实眼位。长焦便于检查远景细节，保留道路、建筑及树木间的真实遮挡。
    def study(f, sector, station, eye, target, lens, aperture):
        name = f"Study {f:03d}  /  {sector}"
        cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
        cam.location = eye.copy()
        aim = Vector(target) - cam.location
        cam.rotation_euler = aim.to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens
        cam.data.clip_start, cam.data.clip_end = .019, 12000.
        cam.data.dof.use_dof = True
        cam.data.dof.aperture_fstop = aperture
        cam.data.dof.aperture_blades = 9
        cam.data.dof.focus_distance = aim.length
        cam["Pavement exposure"] = f
        cam["Lap sector"] = sector
        cam["Camera station m"] = float(station)
        album.objects.link(cam)

    landmarks = (
        (100, "Devil’s Diner", 19252, (299.7, -866.2, 94.35), 81.),
        (180, "Breidscheid", 7884, (-671.5, 2540., -140.24), 93.),
        (270, "Nürburg", 18350, (-594.5, -826.1, 188.4), 266.),
        (290, "Touristenfahrten", 19341, (255.3, -911.5, 94.18), 43.),
    )
    for f, sector, station, target, length in landmarks:
        study(f, sector, station, eyes[station].location, target, length, 11.)
    # 镜头贴着路表拍摄红白路缘和弯外题字，目标横距与 Metres 的 d 坐标一致。
    def edge(s, x, height):
        return r.pose(s, float(np.interp(s, r.s, r.left)) + x, height)

    study(140, "Fuchsröhre", 4776.4, edge(4776.4, .695, .24), edge(4778.65, -.065, .033), 40., 11.)
    study(210, "Brünnchen", 14531.8, r.pose(14531.8, -4.42, .425), r.pose(14530.25, -3.2, .039), 29., 9.)
    scene["Landscape exposures"] = sorted([*shots, *(x[0] for x in landmarks), 140, 210])


def fence_wire():
    """沿原网片的公制 UV 按菱格织入镀锌钢丝。远距用像素覆盖率代替尖锐锯齿。"""
    for mat in bpy.data.materials:
        if not mat.name.startswith(("Ring / diamond catch mesh", "Zinc mesh • diamond weave")):
            continue
        t = mat.node_tree
        bs = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
        if mat.get("Diamond wire mm"):
            continue
        for node in list(t.nodes):
            if node.type not in {"OUTPUT_MATERIAL", "BSDF_PRINCIPLED"}:
                t.nodes.remove(node)
        uv = channels(t, uvmap(t, "Fence"))
        camera = make(t, "ShaderNodeCameraData")
        distance = camera.outputs["View Distance"]
        geo = make(t, "ShaderNodeNewGeometry")
        dot = make(t, "ShaderNodeVectorMath")
        dot.operation = "DOT_PRODUCT"
        plug(t, geo.outputs["Normal"], dot.inputs[0])
        plug(t, geo.outputs["Incoming"], dot.inputs[1])
        facing = op(t, "ABSOLUTE", dot.outputs["Value"], 0)
        # 线径沿视线投影，斜看时双股钢丝必然遮住更多背景。
        radius = remap(t, facing, .15, .92, .066, .037)
        fade = remap(t, distance, 15, 68, 0, 1)
        feather = remap(t, distance, 2, 42, .009, .095)
        d = []
        for op_name in ("ADD", "SUBTRACT"):
            phase = op(t, "MULTIPLY", op(t, op_name, uv[0], uv[1]), 10.0)
            loop = op(t, "FRACT", op(t, "ADD", phase, .5), 0)
            d.append(op(t, "ABSOLUTE", op(t, "SUBTRACT", loop, .5), 0))
        strand = op(t, "MINIMUM", *d)
        lo, hi = (op(t, name, radius, feather) for name in ("SUBTRACT", "ADD"))
        opacity = remap(t, strand, lo, hi, 1, 0)
        coverage = op(t, "MULTIPLY", radius, 3.68)
        alpha = mix(t, opacity, coverage, fade)
        plug(t, alpha, bs.inputs["Alpha"])
        relief = remap(t, strand, 0, radius, 1, 0)
        shine = remap(t, noise(t, world(t), 37, 2.0), .27, .69, .61, 1.24)
        steel = mult(t, (.108, .121, .117), shine)
        plug(t, steel, bs.inputs["Base Color"])
        plug(t, bump(t, relief, .62, .0021), bs.inputs["Normal"])
        bs.inputs["Metallic"].default_value = .67
        bs.inputs["Roughness"].default_value = .43
        mat["Diamond wire mm"] = 5.23
        tidy(t)


def surface_polish(scene):
    """车手掠射视角下的压光带、施工纹路和裸露石料。旧漆和胎迹仍由各段的测量遮罩控制。"""
    palettes = {
        "Local station origin" in ob: ob.data.materials[0]
        for ob in scene.objects if "Survey begin" in ob
    }
    for local, mat in palettes.items():
        if mat.get("Aggregate polish"):
            continue
        t = mat.node_tree
        bs = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
        col, rough, normal = [
            bs.inputs[key].links[0].from_socket for key in ("Base Color", "Roughness", "Normal")
        ]
        track = original_channels(t, "traffic.png" if local else "traffic")[0]
        along, across, _ = channels(t, uvmap(t, "Metres"))
        # 把全长卷成圆作为噪声域。经过 T13 计时线时纵向纹理和一阶导数均连续。
        radius = 20832 / math.tau
        angle = op(t, "MULTIPLY", along, 1 / radius)
        lane = make(t, "ShaderNodeCombineXYZ")
        for i, key in enumerate(("SINE", "COSINE")):
            plug(t, op(t, "MULTIPLY", op(t, key, angle, 0), radius * .16), lane.inputs[i])
        plug(t, op(t, "MULTIPLY", across, 6.2), lane.inputs[2])
        striation = noise(t, lane.outputs[0], .63, 3.4)
        striation.node.label = "Asphalt / finishing roller"
        drag = noise(t, lane.outputs[0], 3.66, 2.3)
        drag.node.label = "Asphalt / shoulder of tyre"
        mixline = op(t, "ADD", op(t, "MULTIPLY", striation, .65), op(t, "MULTIPLY", drag, .35))
        load = remap(t, track, .06, .58, 0, 1)
        polish = op(t, "MULTIPLY", load, remap(t, mixline, .28, .73, .24, 1.13))
        col = mult(t, col, remap(t, striation, .25, .73, .934, 1.064))
        col = mult(t, col, (.833, .842, .86), polish)
        rough = op(t, "ADD", rough, remap(t, polish, .0, 1., .012, -.076))
        # 颗粒中心的亮屑分布在旧沥青和高频沥青骨料内部，控制裸石密度以免呈连续斑点。
        p = world(t)
        bits = noise(t, p, 131, 2.3)
        bits.node.label = "Basalt / aggregate chips"
        quartz = remap(t, bits, .683, .738, 0, .54)
        col = mix(t, col, (.249, .238, .211), quartz)
        rough = op(t, "ADD", rough, op(t, "MULTIPLY", quartz, -.21))
        rough = remap(t, rough, .44, .94, .44, .94)
        normal = bump(t, quartz, .41, .0012, normal)
        for key, value in [("Base Color", col), ("Roughness", rough), ("Normal", normal)]:
            plug(t, value, bs.inputs[key])
        tidy(t)
        mat["Aggregate polish"] = True


def stripe_edges(scene):
    """用原始白线两个半幅的横向距离约束边缘剥落，欧制白线和混凝土均不改形。"""
    from blender_road import M, attribute

    label = "Stripe edge m"
    mats = set()
    for ob in scene.objects:
        if "Survey begin" not in ob:
            continue
        mesh = ob.data
        mats.add(mesh.materials[5])
        d = get(mesh.attributes["Offset m"].data, "value", (len(mesh.vertices) // M, M))
        depth = np.zeros_like(d)
        for center in (13, 110):
            depth[:, center] = .5 * (d[:, center + 1] - d[:, center - 1])
        attribute(mesh, label, "FLOAT", "POINT", depth)
    for mat in mats:
        if mat.get("Enamel wear"):
            continue
        t = mat.node_tree
        bs = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
        col, rough, normal = [
            bs.inputs[key].links[0].from_socket for key in ("Base Color", "Roughness", "Normal")
        ]
        dist = make(t, "ShaderNodeAttribute")
        dist.attribute_name = label
        position = world(t)
        stone = noise(t, position, 95, 2.5)
        rub = noise(t, position, 9.7, 3.5)
        scratch = op(t, "ADD", op(t, "MULTIPLY", rub, .68), op(t, "MULTIPLY", stone, .47))
        erosion = remap(t, scratch, .375, .84, 0., .013)
        border = op(t, "SUBTRACT", erosion, dist.outputs["Fac"])
        loss = remap(t, border, -.002, .001, 0., .91)
        grain = remap(t, stone, .25, .78, .49, 1.48)
        substrate = mult(t, (.068, .066, .062), grain)
        plug(t, mix(t, col, substrate, loss), bs.inputs["Base Color"])
        plug(t, op(t, "ADD", rough, op(t, "MULTIPLY", loss, .054)), bs.inputs["Roughness"])
        plug(t, bump(t, op(t, "SUBTRACT", 1., loss), .55, .00083, normal), bs.inputs["Normal"])
        tidy(t)
        mat["Enamel wear"] = True


def sign_layout(src):
    """把 31 块路段牌和 20 块里程牌装在护栏后的可用带宽内，保持原纵向里程。"""
    from furniture import BOX, LOCAL, NET, TEXT, UP, unit

    with np.load(src) as bars:
        records = bars["structIndex"].reshape(-1, 4)
        data = bars["structFloat"].astype(float)
        rails = [bars[side].astype(float) for side in ("inner", "outer")]
    boxes, tags, strips, overhang = {}, {}, [], []
    for j, (kind, start, length, code) in enumerate(records):
        if code & LOCAL:
            continue
        v = data[start:start + length]
        if kind == NET:
            path = v.reshape(-1, 3)
            strips.append(path)
            direction = unit(np.gradient(path[:, :2], axis=0))
            side = -1 if code & 1 else 1
            overhang.append(direction[:, ::-1] * [-side, side] * .49)
        elif kind == BOX:
            boxes[j] = v.reshape(4, 3)
        elif kind == TEXT:
            tags[j] = (v[:3], "".join(chr(int(a)) for a in v[9:]))
    segments = np.concatenate([np.stack((s[:-1], s[1:]), 1) for s in strips])
    arms = np.concatenate([np.stack((s[:-1], s[1:]), 1) for s in overhang])
    mids = segments[:, :, :2].mean(1)
    reach = np.linalg.norm(segments[:, 1, :2] - mids, axis=1) + 4.

    def clearance(p, edges):
        # 在 XY 平面计算到网格各跨的最短距离。用连续线段，避免低估两根网柱间的遮挡。
        if not len(edges):
            return 50.
        first = edges[:, 0]
        move = edges[:, 1] - first
        sq = np.maximum(np.sum(move * move, axis=1), 1.e-9)
        d = p[:, None, :2] - first
        along = np.clip((d * move).sum(-1) / sq, 0, 1)
        return float(np.linalg.norm(d - move * along[..., None], axis=-1).min())

    layouts, targets, old_tags = [], {}, {}
    for j, (_, word) in tags.items():
        if word not in ("FALKEN", "km"):
            continue
        section = word == "FALKEN"
        idx = j - 3 if section else j + 1
        ids = [j - 8, j - 7, j - 6, j - 5, j - 4, j - 2, j - 1, j + 1] if section else [j - 3, j - 2, j - 1]
        targets.update({i: boxes[i] for i in ids})
        old_tags.update({idx: tags[idx], j: tags[j]})
        origin, span = boxes[idx - 1 if section else j - 2][:2]
        distances = [np.linalg.norm(origin[:2] - a[:, :2], axis=1) for a in rails]
        k = int(distances[0].min() > distances[1].min())
        side = 2 * k - 1
        i = distances[k].argmin()
        rail = rails[k]
        path = rail[np.arange(i - 4, i + 5) % (len(rail) - 1), :2]
        edge = np.stack((path[:-1], path[1:]), 1)
        # 逆转原 landmarks.circuit_signs 中的 0.21 偏向，取该段道路的真实横向。
        u = unit(span)
        cross = unit(u + side * .21 * np.cross(UP, u))
        outward = side * cross
        t = np.cross(UP, cross)
        ref = origin - outward * .74
        near = np.linalg.norm(mids - origin[:2], axis=1) < reach
        wire = segments[near, :, :2]
        # 下坡处网顶的折返斜臂可能低于标牌上沿。取每一跨顶端在牌高以下的水平包络。
        edge_z = origin[2] + (.402 if section else .438)
        fraction = np.clip((edge_z + .10 - segments[near, :, 2].min(1) - 2.42) / .45, 0., 1.)
        offset = fraction[:, None, None] * arms[near]
        tips = np.concatenate([(wire + f * offset)[fraction > 0.] for f in np.linspace(.1, 1., 10)])
        w = 2.04 if section else .704
        foot = boxes[ids[0]]
        base = foot[0, 2] - .5 * foot[3, 2]
        # 正常地段迎向车流。路侧非常窄时牌面贴近护网方向，避免杆件穿过文字。
        for angle in range(23 if section else 12, 91):
            a = math.radians(angle)
            u = cross * math.cos(a) - t * side * math.sin(a)
            n = np.cross(u, UP)
            c = ref + outward * (.136 + .5 * w * math.cos(a))
            if section:
                c = c - .126 * UP
            sample = c + np.linspace(-.5, .5, 31)[:, None] * w * u
            back = c + np.array([[-.34], [.34]]) * w * u - n * .107
            probe = np.vstack((sample, back))
            rail_gap, net_gap = clearance(probe, edge), clearance(probe, wire)
            arm_gap = clearance(probe, tips)
            if rail_gap > .111 and net_gap > .17 and arm_gap > .091:
                break
        else:
            raise ValueError("护栏和网片间没有安装净空 " + tags[idx][1])
        layouts.append((tags[idx][1], section, c, u, n, base, w, angle, rail_gap, net_gap, arm_gap))
    if len(layouts) != 51 or sum(l[1] for l in layouts) != 31:
        raise ValueError("标牌与 edge-bars.npz 版本不符")
    return layouts, targets, old_tags


def make_signs(positions):
    """几何和可编辑实体字分别装配。参考 Falken 发布的 Brünnchen 路牌照片。"""
    from blender_gates import CAST, GREY, INOX, SILVER, VINYL, ZINC, Parts
    from furniture import UP

    part = Parts("Sections  /  vitreous enamel")
    for name, section, c, u, n, floor, w, *_ in positions:
        h = 1.056 if section else .876
        centre = c + .024 * n
        part.box(c, w * u, -.046 * n, UP * h, 0x171E27 if section else 0xE5E4DB, VINYL)
        for sign in (-1., 1.):
            part.box(c + sign * (w * .5 - .006) * u, .013 * u, .048 * n, (h - .011) * UP,
                     0x373C40 if section else GREY, ZINC)
            part.box(c + sign * (.5 * h - .006) * UP, w * u, .048 * n, .012 * UP, 0x373C40, ZINC)
            for z in (-.5 * h + .044, .5 * h - .044):
                part.bolt(centre + sign * (.5 * w - .033) * u + UP * z, u, UP, .0085)
        for x in (-.34, .34) if section else (0.,):
            axis = c + x * w * u - .107 * n
            toe = axis + UP * (floor - axis[2])
            top = axis + UP * (.5 * h - .028)
            part.box((toe + top) * .5, .056 * u, .060 * n, top - toe, SILVER, ZINC)
            part.box(top, .063 * u, .067 * n, .018 * UP, GREY, INOX)
            part.box(toe + .159 * UP, .214 * u, .204 * n, .354 * UP, 0x8A8981, CAST)
            for z in [-.32, .29]:
                part.box(axis + n * .047 + UP * z, .228 * u, .086 * n, .042 * UP, GREY, ZINC)
        if section:
            for y in (.420, -.155):
                part.sheet(centre + y * UP, (w - .019) * u, .016 * UP, 0xC2283C, VINYL)
            width = min(.843 * w, sum(.053 if s in "ilrf-t" else .145 if s in "mw" else .109 for s in name))
            part.label(centre + .003 * n + .133 * UP, width * u, .185 * UP, name, 0xEAEFEE, .0008)
            part.label(centre + .003 * n - .305 * UP, .988 * u, .122 * UP, "FALKEN", 0xEBEEF0, .039, .236)
            part.label(centre + .003 * n + .348 * u - .436 * UP, .252 * u, .061 * UP,
                       "TYRES", 0xEBEEF0, .026, .206)
            p = centre + n * .008 - u * .476 - UP * .312
            part.polygon(np.array([p - .05 * u + .006 * UP, p + .086 * u - .037 * UP,
                                   p + .122 * u + .007 * UP, p - .041 * u + .012 * UP]), 0xD31733, VINYL)
        else:
            part.sheet(centre + UP * .306, u * .668, UP * .211, 0x295F7E, VINYL)
            part.label(centre + .003 * n + UP * .306, u * .283, UP * .135, "km", 0xEEEFE9)
            part.label(centre + .003 * n - UP * .102, u * (.24 if len(name) == 1 else .432),
                       UP * .376, name, 0x24282B, .008)
    return part


def install_signs(scene, gates):
    """复用门架的实体件、漆面和贴字工具。只替换已按八顶点及文字锚点核实的指示牌。"""
    import furniture as ft
    from blender_gates import retire_units

    positions, targets, old_tags = sign_layout(Path(os.getenv("RING_RAILS", str(WORK / "edge-bars.npz"))))
    originals = [ob for ob in scene.objects if ob.type == "FONT"]
    selected = []
    for point, text in old_tags.values():
        matches = [o for o in originals if o.data.body == text and (o.location - Vector(point)).length < .002]
        if len(matches) != 1:
            raise ValueError(f"{text} 标牌坐标未匹配 {len(matches)}")
        selected.extend(matches)
    part = make_signs(positions)
    mats = next(ob.data.materials[:] for ob in gates.objects if ob.type == "MESH" and len(ob.data.materials) >= 11)
    replaced = retire_units(scene, targets, ids=list(targets))
    assert replaced == len(targets)
    for ob in selected:
        bpy.data.objects.remove(ob, do_unlink=True)
    col = ft.collection(scene.collection, "25   /   Nordschleife  ·  direction signs")
    for suffix, vertices, faces, colours, ids in part.meshes():
        ft.mesh(col, part.name + " / " + suffix, vertices, faces, mats, tint=colours, ids=ids)
    letters = ft.collection(col, "25   /   Editable names and distances")
    ft.labels(letters, [item for item, _, _ in part.words])
    for ob, (_, weight, skew) in zip(letters.objects, part.words):
        ob.data.offset, ob.data.shear = weight, skew
    col["Sections"] = sum(l[1] for l in positions)
    col["Distance boards"] = len(positions) - col["Sections"]
    col["Panel to arm m"] = min(l[-1] for l in positions)
    col["Panel to net m"] = min(l[-2] for l in positions)
    col["Panel to rail m"] = min(l[-3] for l in positions)
    col["Board hardware"] = replaced
    log("Direction signs", len(positions), "boards,", replaced, "replaced units,", len(part.words), "labels")
