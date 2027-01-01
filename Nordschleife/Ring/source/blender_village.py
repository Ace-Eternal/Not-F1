"""2026-12-29 · Codex · 驾驶视线中的 Nürburg、Breidscheid 与游客入口。

建筑外框、墙线、屋脊、塔位及高程按 EPSG:25832 测绘资料转至 Ring 的米制坐标。
© GeoBasis-DE / LVermGeoRP 2026, dl-de/by-2-0, www.lvermgeo.rlp.de [Daten bearbeitet].
https://geobasis-rlp.de/data/geb3dlo/current/gml/LoD2_32_354_5578_2_RP.gml
https://geobasis-rlp.de/data/geb3dlo/current/gml/LoD2_32_354_5582_2_RP.gml
https://geobasis-rlp.de/data/las/current/las/lpolpg_32_354_5579_1_rp.laz
https://geobasis-rlp.de/data/dgm1/current/tif/dgm1_32_354_5579_1_rp_2025.tif
https://lvermgeo.rlp.de/geodaten-geoshop/open-data
入口设施位置和地名 © OpenStreetMap contributors, ODbL 1.0.
https://www.openstreetmap.org/copyright
主塔直径及高度参照 https://www.ms-visucom.de/cgi-bin/ebidat.pl?id=180&m=o
餐厅外观参考 https://www.eifel.info/nl/gastro/devils-diner
公寓外观参考 https://www.booking.com/hotel/de/guesthouse-cockpit-adenau.de.html
小构件、分缝、窗洞、门牌和颜色为据照片作出的估计，未嵌入照片或商标图像。
"""

from itertools import pairwise

import numpy as np

# 长边中点框用来识别同一建筑的散列网格。数值分别是东、北、长、宽、方位、基底和最高点。
SURVEY = {
    "4bHw": (298.916, -866.258, 17.14, 14.00, 59.13, 90.464, 99.46),
    "4bHx": (312.704, -850.286, 9.70, 9.67, 149.17, 90.363, 97.00),
    "4bH3": (257.907, -910.167, 12.52, 6.58, 59.40, 92.380, 97.15),
    "4bGT": (121.180, -939.674, 20.30, 8.90, 19.67, 98.981, 106.20),
    "5hWQ": (-727.001, 2507.069, 24.00, 17.17, 133.80, -147.032, -137.06),
    "5hXz": (-656.495, 2557.086, 29.36, 10.54, 144.48, -146.230, -136.01),
    "5hXx": (-638.445, 2530.326, 17.41, 11.81, 145.29, -146.350, -134.59),
    "5hXu": (-673.230, 2487.377, 13.27, 10.04, 144.89, -145.967, -134.41),
}
MANAGED = {"DERPLP030000" + key for key in (*SURVEY, "44wH")}
UP = np.array([0., 0., 1.])
STEEL, GLASS, PAINT, ROOF, ROCK, CLOTH, STONE, PAVING = (i << 24 for i in range(1, 9))
ALLOY = STEEL | 0xACB3B3
SHADE = STEEL | 0x383E40
RIM = PAINT | 0xDFDED7
SCARLET = PAINT | 0xC72421
OCHRE = PAINT | 0x8D211D
PANES = (GLASS | 0x334248, GLASS | 0x415259, GLASS | 0x2F3C41, GLASS | 0x485458)


def frame(x, y, azimuth):
    angle = np.deg2rad(azimuth)
    along = np.array([np.sin(angle), np.cos(angle), 0.])
    inward = np.cross(UP, along)
    anchor = np.array([x, y, 0.])

    def point(a, b, z):
        return anchor + along * a + inward * b + UP * z

    return point, along, inward


def original_parts(vertices, key):
    """匹配整块原始三角形或整块原始盒体，避免删掉相邻共墙的局部顶点。"""
    x, y, width, depth, angle, ground, top = SURVEY[key]
    _, t, n = frame(x, y, angle)
    xy = (vertices[:, :, :2] - [x, y]) @ np.column_stack([t[:2], n[:2]])
    inside = (np.abs(xy) <= [width * .5 + .35, depth * .5 + .35]).all(axis=(1, 2))
    z = vertices[:, :, 2]
    upper = z.max(axis=1)
    inside &= (z.min(axis=1) > ground - 1.60) & (upper < top + .35)
    if key == "4bGT" and vertices.shape[1] == 3:
        # 另一栋北墙与谷仓短边共线，檐高为 103.655。
        inside &= upper > 104.
    if key == "5hWQ":
        # 东南共墙旁有低一层的房子。保留它自己的墙面、窗框、檐槽。
        if vertices.shape[1] == 3:
            inside &= np.abs(upper + 139.85) > .01
        else:
            inside &= (xy[:, :, 0].mean(axis=1) < 11.45) | (upper > -139.)
    if key == "5hXz":
        # 两端都有单层车棚与公寓共墙，屋檐标高约为 −143.81。
        if vertices.shape[1] == 3:
            inside &= upper > -143.
        else:
            inside &= xy[:, :, 0].mean(axis=1) < 13.9
    if key == "5hXu":
        # 北侧附房 DERPLP200003Iipm 的屋脊为 −140.337，西墙紧贴主楼。
        if vertices.shape[1] == 3:
            inside &= upper > -140.3
        else:
            inside &= xy[:, :, 1].mean(axis=1) < 4.8
    return inside


def clear_originals(scene):
    """沿用 furniture.buildings 的独立单元布局，保留分组和原有色层。"""
    import bmesh
    from blender_road import get

    removed = 0
    for obj in scene.objects:
        if obj.type != "MESH" or obj.get("Village subset cleared"):
            continue
        name = obj.name.split(".")[0]
        if not name.startswith(("Survey building / ", "Structure / ")):
            continue
        # 5hXu 横跨东坐标 −675 米的分组边界。用外接半径圈定可能含散件的分组。
        cell_x, cell_y = map(int, name.rsplit(" / ", 1)[1].split())
        keys = []
        for k, (x, y, width, depth, *_) in SURVEY.items():
            radius = .5 * np.hypot(width, depth) + .5
            if ((x - radius) // 225 <= cell_x <= (x + radius) // 225 and
                    (y - radius) // 225 <= cell_y <= (y + radius) // 225):
                keys.append(k)
        if not keys:
            continue
        data = obj.data
        stride = 3 if name.startswith("Survey building") else 8
        points = get(data.vertices, "co", (len(data.vertices), 3)).reshape(-1, stride, 3)
        selected = np.logical_or.reduce([original_parts(points, k) for k in keys])
        if not selected.any():
            continue
        edit = bmesh.new()
        try:
            edit.from_mesh(data)
            edit.verts.ensure_lookup_table()
            indices = np.flatnonzero(np.repeat(selected, stride))
            bmesh.ops.delete(edit, geom=[edit.verts[int(i)] for i in indices], context='VERTS')
            edit.to_mesh(data)
            data.update()
        finally:
            edit.free()
        obj["Village subset cleared"] = int(selected.sum())
        removed += int(selected.sum())
    return removed


def surfaces():
    """复用原场景的顶点色、材质与尺度噪声。不同材质分别保留粗糙度和反射。"""
    from furniture import material
    styles = [
        ("Lime render", .83, .01, 28.), ("Galvanised trim", .35, .69, 0.),
        ("Recessed glazing", .16, .39, 0.), ("Fired enamel", .41, .12, 0.),
        ("Standing seam", .49, .37, 34.), ("Volcanic outcrop", .94, .0, 1.16),
        ("Canvas", .86, .0, 45.), ("Eifel masonry", .89, .0, 3.37),
        ("Yard", .89, .0, 26.),
    ]
    mats = [material("Village / " + name, 0x8C8C86, rough, metal, True, grain)
            for name, rough, metal, grain in styles]
    for index, depth in ((5, .23), (7, .075)):
        tree = mats[index].node_tree
        bump = next(node for node in tree.nodes if node.type == 'BUMP')
        bump.inputs["Distance"].default_value = depth
        links = next(node for node in tree.nodes if node.type == 'MIX_RGB')
        links.inputs[0].default_value = .68
    return mats


class Site:
    """把同一处建筑的构件批量交给现有的 furniture 网格与字体接口。"""

    def __init__(self, name):
        self.name = name
        self.boxes = []
        self.faces = []
        self.labels = []

    def box(self, p, u, v, h, ink):
        self.boxes.append(((p, u, v, h), ink))

    def rod(self, a, b, width, ink, depth=None):
        axis = b - a
        d = axis / np.linalg.norm(axis)
        side = np.cross(d, UP if abs(d[2]) < .98 else np.array([0., 1., 0.]))
        side /= np.linalg.norm(side)
        self.box(.5 * (a + b), axis, side * width, np.cross(d, side) * (depth or width), ink)

    def panel(self, a, b, c, d, ink):
        self.faces.extend([((a, b, c), ink), ((a, c, d), ink)])

    def sign(self, p, u, height, text, ink=0xF4F3E9):
        self.labels.append((np.r_[p, u, UP * height, [ord(ch) for ch in text]], ink))

    def emit(self, root, mats, *, flat_masonry=False):
        from blender_road import group
        from furniture import box_indices, box_vertices, mesh, srgb

        col = group(root, self.name)
        for pieces, title in [(self.boxes, "Assembly"), (self.faces, "Skin")]:
            if not pieces:
                continue
            geometry, code = zip(*pieces)
            p = np.asarray(geometry)
            ink = np.asarray(code, dtype=np.int64)
            if title == "Assembly":
                verts, indices = box_vertices(p), box_indices(len(p))
                reverse = np.repeat(np.linalg.det(p[:, 1:]) < 0., 6)
                indices[reverse] = indices[reverse, ::-1]
                slots = np.repeat(ink >> 24, 6)
            else:
                verts = p
                indices = np.arange(len(p) * 3).reshape(-1, 3)
                slots = ink >> 24
            tint = np.repeat(srgb(ink), verts.shape[1], axis=0)
            obj = mesh(col, self.name + " / " + title, verts, indices, mats, tint=tint, ids=slots)
            if flat_masonry and title == "Assembly":
                # Blender 5 的批量面默认平滑。砌块、路缘石和楼梯不可跨直角平均法线。
                obj.data.polygons.foreach_set("use_smooth", slots != (STONE >> 24))
                obj.data.update()


def glazing(site, center, t, width, height, bays, trim=RIM, split=.57):
    """实体窗套、退入式深色玻璃、上亮和下侧滴水板。"""
    n = np.cross(t, UP)
    site.box(center + n * .025, t * width, n * .087, UP * height, SHADE)
    step = width / bays
    for i in range(bays):
        p = center + t * ((i + .5) * step - width * .5)
        site.box(p + n * .08, t * (step - .066), n * .036, UP * (height - .09), PANES[i % 4])
    for i in range(bays + 1):
        p = center + t * (i * step - width * .5)
        site.box(p + n * .104, t * .068, n * .099, UP * (height + .04), trim)
    for dv in (-.5, .5, split):
        if dv > .5:
            continue
        site.box(center + UP * (height * dv) + n * .11, t * width, n * .096, UP * .071, trim)
    site.box(center - UP * (.5 * height + .047) + n * .12, t * (width + .14), n * .268, UP * .058, ALLOY)


def circle(site, center, normal, u, radius, lip, base, metal, count=18):
    """圆窗或圆形金属盖，边圈在玻璃平面前方投下窄阴影。"""
    v = np.cross(normal, u)
    a = np.arange(count + 1) * (np.pi * 2 / count)
    ring = np.outer(np.cos(a), u) + np.outer(np.sin(a), v)
    for q, r in pairwise(ring):
        site.faces.append(((center, center + q * radius, center + r * radius), base))
        a, b = center + q * (radius + lip), center + r * (radius + lip)
        site.panel(a, b, b + normal * .05, a + normal * .05, metal)
        site.panel(a + normal * .05, b + normal * .05,
                   center + r * radius, center + q * radius, metal)


def vaulted_roof(site, point, t, n, half, reach, high, rise, frame_count):
    """金属筒拱按实测檐高和拱顶约束，用抛物线贴合弧形，端部露出桁架。"""
    def arch(x, y):
        return point(x, y, high - rise * (y / reach) ** 2)

    samples = np.linspace(-reach, reach, 25)
    for i, (y0, y1) in enumerate(pairwise(samples)):
        a, b = arch(-half, y0), arch(half, y0)
        c, d = arch(half, y1), arch(-half, y1)
        site.panel(a, b, c, d, ROOF | (0xBFC3C1 if i % 4 else 0xB5B9B9))
        site.panel(d - UP * .142, c - UP * .142, b - UP * .142, a - UP * .142, STEEL | 0x797E7D)
        for p, q in ((a, d), (c, b)):
            site.rod(p - .074 * UP, q - .074 * UP, .102, ALLOY, .194)
        if i % 2 == 0:
            site.rod(a + UP * .015, b + UP * .015, .023, ALLOY, .04)
    for y in (-reach, reach):
        site.box(arch(0., y) - UP * .083, t * (2 * half + .1), n * .173, UP * .202, ALLOY)
    for x in np.linspace(-half + .09, half - .09, frame_count):
        outer = abs(x) > half - .16
        gap = .48 if reach > 5. else .26
        for i in range(0, 24, 2):
            a = arch(x, samples[i]) - UP * .17
            b = arch(x, samples[i+2]) - UP * .17
            site.rod(a, b, .081, RIM, .106)
            if outer:
                site.rod(a - gap * UP, b - gap * UP, .092, ALLOY, .091)
                mid = arch(x, samples[i+1]) - UP * (.17 + gap)
                site.rod(a, mid, .049, ALLOY)
                site.rod(mid, b, .049, ALLOY)


def umbrella(site, point, t, n, x, y, radius, z):
    center = point(x, y, z)
    site.rod(center - .12 * UP, center + UP * 2.82, .062, ALLOY)
    site.box(center + .07 * UP, t * .52, n * .52, UP * .105, SHADE)
    top = center + UP * 2.86
    rim = [center + (t * a + n * b) * radius + UP * 2.24
           for a, b in ((1., 1.), (-1., 1.), (-1., -1.), (1., -1.))]
    for i, (a, b) in enumerate(zip(rim, rim[1:] + rim[:1])):
        mid = (a + b) * .5 + UP * .071
        for q, r in ((a, mid), (mid, b)):
            site.faces.append(((q, r, top), CLOTH | (0xD4372B if i % 2 else 0xC82720)))
            site.panel(q, q - UP * .14, r - UP * .14, r, CLOTH | 0xA6201D)
        site.rod(a - UP * .038, top - UP * .038, .042, ALLOY)
    site.box(center + UP * .754, t * 1.38, n * .92, UP * .048, PAINT | 0x928473)
    for e in (-1., 1.):
        seat = center + n * (.812 * e)
        site.box(seat + UP * .432, t * 1.38, n * .33, UP * .061, PAINT | 0x847561)
        for dx in [-.54, .54]:
            site.box(seat + t * dx + UP * .211, t * .052, n * .234, UP * .423, SHADE)


def entry_materials(mats):
    """游客入口单独使用低反射镀膜及近景纹理，与城堡岩石和远处窗户互不影响。"""
    palette = list(mats)
    glass = palette[2] = mats[2].copy()
    glass.name = "Ring / Döttinger Höhe • laminated façade glass"
    tree = glass.node_tree
    base = next(node for node in tree.nodes if node.type == "BSDF_PRINCIPLED")
    output = next(node for node in tree.nodes if node.type == "OUTPUT_MATERIAL")
    base.inputs["Roughness"].default_value = .138
    base.inputs["Metallic"].default_value = .29
    base.inputs["Coat Weight"].default_value = .48
    base.inputs["Coat Roughness"].default_value = .10
    clear = tree.nodes.new("ShaderNodeBsdfTransparent")
    clear.location = (0, 318)
    clear.inputs[0].default_value = (.858, .932, .942, 1.)
    mix = tree.nodes.new("ShaderNodeMixShader")
    mix.location = (332, 172)
    mix.inputs[0].default_value = .426
    tree.links.new(base.outputs[0], mix.inputs[1])
    tree.links.new(clear.outputs[0], mix.inputs[2])
    tree.links.new(mix.outputs[0], output.inputs[0])
    output.location = (631, 174)
    zinc = palette[4] = mats[4].copy()
    zinc.name = "Ring / Döttinger Höhe • weathered zinc"
    bs = next(node for node in zinc.node_tree.nodes if node.type == "BSDF_PRINCIPLED")
    bs.inputs["Roughness"].default_value = .64
    bs.inputs["Metallic"].default_value = .18
    bs.inputs["Specular IOR Level"].default_value = .29
    for slot, name, scale, depth, stretch, stain in [
            (5, "mown bank", 27.2, .052, (.91, 1., .73), (.31, .295, .174, 1.)),
            (7, "terrace • rain and aggregate", 38.7, .011, (2.43, 2.43, .59), (.354, .341, .257, 1.))]:
        surface = palette[slot] = mats[slot].copy()
        surface.name = "Ring / Döttinger Höhe • " + name
        tree = surface.node_tree
        base = next(node for node in tree.nodes if node.type == "BSDF_PRINCIPLED")
        pos = next(node for node in tree.nodes if node.type == "NEW_GEOMETRY")
        grain = next(node for node in tree.nodes if node.type == "TEX_NOISE")
        grain.inputs["Scale"].default_value = scale
        bump = next(node for node in tree.nodes if node.type == "BUMP")
        bump.inputs["Distance"].default_value = depth
        axis = tree.nodes.new("ShaderNodeVectorMath")
        axis.operation = "MULTIPLY"
        axis.location = (-974, -611)
        axis.inputs[1].default_value = stretch
        tree.links.new(pos.outputs["Position"], axis.inputs[0])
        noise = tree.nodes.new("ShaderNodeTexNoise")
        noise.location = (-755, -626)
        noise.inputs["Scale"].default_value = 1.34
        noise.inputs["Detail"].default_value = 5.5
        tree.links.new(axis.outputs[0], noise.inputs["Vector"])
        ramp = tree.nodes.new("ShaderNodeValToRGB")
        ramp.location = (-473, -595)
        ramp.color_ramp.elements[0].position = .309
        ramp.color_ramp.elements[0].color = stain
        ramp.color_ramp.elements[1].position = .612
        tree.links.new(noise.outputs["Fac"], ramp.inputs[0])
        tone = tree.nodes.new("ShaderNodeMixRGB")
        tone.blend_type = "MULTIPLY"
        tone.location = (-177, 416)
        tone.inputs[0].default_value = .774
        tree.links.new(base.inputs[0].links[0].from_socket, tone.inputs[1])
        tree.links.new(ramp.outputs[0], tone.inputs[2])
        tree.links.new(tone.outputs[0], base.inputs[0])
        if slot == 5:
            # 掠射角下单层草叶会透过阳光，不能以整块石材那样的镜面反射表现。
            base.inputs["Specular IOR Level"].default_value = .045
            green = tree.nodes.new("ShaderNodeBsdfTranslucent")
            green.location = (37, 397)
            tree.links.new(tone.outputs[0], green.inputs[0])
            mix = tree.nodes.new("ShaderNodeMixShader")
            mix.location = (343, 168)
            mix.inputs[0].default_value = .252
            tree.links.new(base.outputs[0], mix.inputs[1])
            tree.links.new(green.outputs[0], mix.inputs[2])
            output = next(node for node in tree.nodes if node.type == "OUTPUT_MATERIAL")
            tree.links.new(mix.outputs[0], output.inputs[0])
            output.location = (628, 163)
    return palette


def shopfront(site, center, t, width, height, count, split, doors=()):
    """入口两座弧顶楼的夹层玻璃幕墙。遮光帘、上亮和门框在玻璃两侧分开排布。"""
    n = np.cross(t, UP)
    step = width / count
    site.box(center, t * width, n * .041, UP * height, PAINT | 0x191F21)
    for i in range(count):
        p = center + t * ((i + .5) * step - width * .5)
        # 透过玻璃可见的层次限于窗洞。各窗上沿略有不同的卷帘高度。
        blind = (.07, .148, .354, .185, .09, .08, .243, .206)[i]
        length = .063 if i in doors else blind * height
        shade = p + n * .043 + UP * (.5 * height - .5 * length)
        site.box(shade, t * (step - .083), n * .021, UP * length, CLOTH | 0x939689)
        for dy in np.arange(.067, length, .063):
            site.box(shade + n * .014 + UP * (dy - .5 * length),
                     t * (step - .088), n * .011, UP * .014, PAINT | 0x565A50)
        # 每格独立的黑色胶条、窄铝夹和退入约 6 厘米的玻璃平面。
        face = p + n * .10
        a, b = t * (.5 * step - .027), UP * (.5 * height - .029)
        tint = (0x52646A, 0x516266, 0x495959, 0x4F6064)[i % 4]
        site.panel(face - a - b, face + a - b, face + a + b, face - a + b, GLASS | tint)
        for sign in (-1., 1.):
            site.box(p + t * (.5 * step - .042) * sign + n * .102,
                     t * .035, n * .018, UP * height, PAINT | 0x191B19)
        if i in doors:
            # 门内浅色防撞带，外侧各有一根不锈钢拉手。
            line = p + n * .116 - UP * (.5 * height - 1.17)
            site.box(line, t * (step - .074), n * .012, UP * .051, PAINT | 0xA4A7A0)
            handle = line + t * ((.5 * step - .136) * (1. if i == doors[0] else -1.))
            site.box(handle + n * .12, t * .038, n * .041, UP * .775, ALLOY)
            for h in (-.267, .267):
                site.box(handle + n * .061 + UP * h, t * .033, n * .131, UP * .039, ALLOY)
            site.box(p + n * .127 - UP * (.5 * height - .12),
                     t * (step - .056), n * .037, UP * .21, STEEL | 0x656B6D)
    for i in range(count + 1):
        p = center + t * (i * step - width * .5)
        site.box(p + n * .104, t * .067, n * .11, UP * (height + .036), SHADE)
        site.box(p + n * .163, t * .042, n * .013, UP * (height + .02), STEEL | 0x60686B)
    for dv in (-.5, .5, split):
        mid = center + n * .104 + UP * (height * dv)
        site.box(mid, t * (width + .048), n * .116, UP * .083, SHADE)
        site.box(mid + n * .062, t * width, n * .017, UP * .039, STEEL | 0x75797B)
    bottom = center - UP * (.5 * height + .047)
    site.box(bottom + n * .12, t * (width + .14), n * .268, UP * .058, ALLOY)
    site.box(bottom + n * .238 - UP * .037, t * (width + .14), n * .037, UP * .046, SHADE)


def terrace_wall(site, point, t, n):
    """沿餐厅台阶两侧收住实测高差。圆角外沿包住原地形的折线，内侧压到露台底下。"""
    rng = np.random.default_rng(29760)

    def arc(x, y, r, start, end, steps):
        return [(x + r * np.cos(a), y + r * np.sin(a))
                for a in np.deg2rad(np.linspace(start, end, steps + 1))]

    def facing(path, center, z, cover):
        edge = [point(x, y, z) for x, y in path]
        top = point(*center, z)
        shades = (0xA3998A, 0x99998A, 0x958D7F, 0xA09587, 0xA9A69B, 0x8C877B)
        for a, b in pairwise(edge):
            axis = b - a
            length = np.linalg.norm(axis)
            u = axis / length
            out = np.cross(u, UP)
            mid = (a + b) * .5
            site.faces.append(((a, b, top), cover))
            # 砂浆缝比饰面浅退约一厘米。随行高变化错开竖缝，避免长焦下形成深色方格。
            site.box(mid - out * .14 - UP * 1.78, axis + u * .027, out * .312, UP * 3.55,
                     STONE | 0x8D887C)
            level = .144
            for height in (.284, .198, .316, .223, .269, .189, .264, .328, .275, .276, .321):
                cuts = [0.]
                while length - cuts[-1] > .956:
                    cuts.append(cuts[-1] + rng.uniform(.348, .771))
                cuts.append(length)
                for left, right in pairwise(cuts):
                    p = a + u * (.5 * (left + right)) - UP * (level + height * .5)
                    site.box(p + out * rng.uniform(.003, .009), u * (right - left - .009),
                             out * .038, UP * (height - .008), STONE | shades[rng.integers(len(shades))])
                level += height
            count = max(1, round(length / 1.32))
            for j in range(count):
                p = a + axis * ((j + .5) / count)
                site.box(p - out * .043 - UP * .062, u * (length / count - .01),
                         out * .31, UP * .132, STONE | 0xA39E91)
                site.box(p + out * .093 - UP * .129, u * (length / count - .014),
                         out * .031, UP * .029, STEEL | 0x625F56)
                if length > 1.85 and j % 2 == 0:
                    hole = p + out * .033 - UP * 1.301
                    circle(site, hole, out, u, .037, .012, PAINT | 0x35342C, STEEL | 0x68695F, 8)

    # 南东转角沿停车场弧线折向东侧楼梯。压顶比观景台低一阶。
    front = [(-4.52, -6.84), (-4.52, -12.78), *arc(5.98, -10.43, 2.35, -90., 0., 6),
             *arc(9.32, -9.68, .99, 180., 90., 4), *arc(10.75, -7.54, 1.15, -90., 0., 4),
             (11.90, -6.901), (11.428, -6.901)]
    facing(front, (5.60, -6.), 92.793, STONE | 0x908B82)
    # 亭前狭长的绿化台抬到露台附近。弧形端部和灌木轮廓沿航片估计。
    bed = [(11.425, -4.488), (13.804, -4.488),
           *arc(17.18, -.584, 2.11, -58., 23., 8), (17.87, 2.86), (15.78, 4.91), (11.417, 5.852)]
    facing([*bed, bed[0]], (13.02, .5), 92.795, ROCK | 0x56542D)
    for i in range(13):
        f = i / 12.
        center = point(14.43 + 3.188 * np.sin(f * np.pi), -3.32 + 8.02 * f, 92.69)
        width = rng.uniform(.45, .76)
        height = rng.uniform(.34, .655)
        for j in range(94):
            theta = j * 2.4
            lean = rng.uniform(.0, 1.)
            radial = t * np.sin(theta) + n * np.cos(theta)
            u = np.cross(UP, radial) * rng.uniform(.054, .167)
            leaf = center + radial * width * lean + UP * height * (1. - lean ** 2) ** .5
            growth = UP * rng.uniform(.11, .24) + radial * .127
            tint = (0x394A24, 0x525F31, 0x67763D, 0x596733, 0x333F27)[rng.integers(5)]
            site.faces.append(((leaf - growth - u, leaf - growth + u, leaf + .26 * growth), ROCK | tint))


def diner():
    site = Site("Devil’s Diner • 19.306 km")
    point, t, n = frame(297.60, -867.035, 59.18)
    # 北东侧为主观景面。底座局部比停车场高 2.6 米，厨房体量纳入同一弧顶。
    site.box(point(0., 0., 91.02), t * 14.01, n * 13.95, UP * 3.72, 0x706E66)
    site.box(point(0., 0., 95.394), t * 13.94, n * 13.96, UP * 5.02, SCARLET)
    for side in [-1., 1.]:
        u = t * -side
        for x in np.linspace(-6.63, 6.63, 15):
            site.box(point(x, side * 6.998, 95.407), t * .021, n * .043, UP * 4.84, OCHRE)
        for z, height, color in [(92.946, .13, ALLOY), (94.066, .123, OCHRE),
                                 (96.604, .185, SHADE), (97.611, .084, RIM)]:
            site.box(point(0., side * 7.021, z), t * 14.08, n * .116, UP * height, color)
        shopfront(site, point(-.05, side * 7., 95.288), u, 11.94, 2.35, 8, .22)
        # 深红压边、分缝和向外伸出的白色钢柱。
        for x in np.linspace(-6.87, 6.87, 5):
            p = point(x, side * 7.19, 92.76)
            site.rod(p, p + UP * 4.82, .158, RIM, .192)
            site.box(p + .18 * UP, t * .28, n * .28, UP * .391, ALLOY)
            site.rod(p + UP * 3.39, p + n * (side * .83) + UP * 4.62, .089, RIM)
            if abs(x) > 6.:
                site.rod(p + UP * .15 + t * .27, p + UP * 4.99 + t * .27, .093, ALLOY)
        if side < 0:
            site.sign(point(0., -7.114, 97.115), t * 8.96, .866, "nürburgring")
    # 沿拱顶的端墙、两层横窗和舷窗，曲面两端另由弧框收口。
    for side in [-1., 1.]:
        axis = n * side
        for i in range(16):
            y = -6.98 + 13.96 * i / 16
            y1 = y + 13.96 / 16
            a = point(6.969 * side, y, 97.893)
            b = point(6.969 * side, y1, 97.893)
            upper_a = point(6.969 * side, y, 99.298 - 1.39 * (y / 7.) ** 2)
            upper_b = point(6.969 * side, y1, 99.298 - 1.39 * (y1 / 7.) ** 2)
            if side > 0:
                site.panel(a, b, upper_b, upper_a, SCARLET)
            else:
                site.panel(b, a, upper_a, upper_b, SCARLET)
        for y in np.linspace(-6.58, 6.58, 15):
            site.box(point(6.99 * side, y, 95.50), t * .044, n * .019, UP * 5.012, OCHRE)
        for y in [-4.38, 4.38]:
            shopfront(site, point(7. * side, y, 95.681), axis, 3.78, 1.978, 3, .21)
            for dy in [-.98, .98]:
                circle(site, point(7.053 * side, y + dy, 93.96), t * side, axis, .359, .072, PANES[2], ALLOY)
        shopfront(site, point(7. * side, 0., 94.81), axis, 3.91, 3.708, 4, .205, (1, 2))
        site.box(point(7.064 * side, 0., 96.804), t * .163, n * 13.88, UP * .119, RIM)
        if side > 0:
            site.sign(point(7.071, 0., 97.745), n * 9.58, 1.174, "Devil's Diner")
            site.sign(point(7.071, 0., 97.125), n * 4.87, .411, "NÜRBURGRING")
            site.box(point(8.208, .72, 96.26), t * 2.624, n * 6.64, UP * .167, ALLOY)
            for y in (-2.43, 3.87):
                site.box(point(9.172, y, 94.501), t * .144, n * .144, UP * 3.486, RIM)
                site.rod(point(9.172, y, 95.205), point(8.215, y, 96.16), .083, RIM)
    vaulted_roof(site, point, t, n, 7.95, 8.34, 99.46, 1.43, 5)
    # 正射图所见的 L 形观景台、东侧楼梯及四把方伞。挡墙埋入原有坡面。
    for x, y, w, d in [(1.65, -9.294, 10.78, 4.889), (9.325, -.924, 4.512, 13.547)]:
        site.box(point(x, y, 91.14), t * w, n * d, UP * 3.372, 0x8E8C84)
        site.box(point(x, y, 92.856), t * (w + .026), n * (d + .12), UP * .151, 0xB3AE9F)
    terrace_wall(site, point, t, n)
    for x, y, r in ((-2.1, -9.68, 1.46), (1.12, -9.68, 1.47), (4.33, -9.68, 1.48),
                    (9.43, -5.39, 1.68)):
        umbrella(site, point, t, n, x, y, r, 92.94)
    # 东端楼梯位于露台低侧，避开通往八角亭的高平台。
    last = None
    for start, end, count in [((-3.72, -11.77), (7.04, -11.77), 8), ((7.04, -11.77), (7.04, -7.75), 3),
                              ((7.04, -7.75), (11.582, -7.75), 3), ((11.582, -7.75), (11.582, -6.865), 1),
                              ((11.582, -4.575), (11.582, 5.89), 8)]:
        a, b = point(*start, 92.93), point(*end, 92.93)
        site.rod(a + UP, b + UP, .068, ALLOY)
        site.rod(a + UP * .116, b + UP * .116, .046, SHADE)
        for post in np.linspace(a, b, count + 1)[int(start == last):]:
            site.rod(post, post + UP * 1.025, .043, ALLOY)
            site.box(post + UP * .041, t * .153, n * .153, UP * .069, SHADE)
        last = end
        for y in (.27, .46, .65, .84):
            site.rod(a + UP * y, b + UP * y, .017, ALLOY)
    # 停车场下端在 z=90.10，踏面下用一整段斜板与两端基础相接。
    run = .342
    rise = .167
    site.box(point(11.575 + 8.5 * run, -5.72, 92.93 - 8.5 * rise - .304),
             (t * run - UP * rise) * 17., n * 2.256, UP * .391, STONE | 0x747068)
    for i in range(17):
        x = 11.575 + (i + .5) * run
        z = 92.93 - i * rise
        site.box(point(x, -5.72, z - .151), t * .341, n * 2.343, UP * .302, STONE | 0xA59E93)
        site.box(point(x + .161, -5.72, z - .016), t * .042, n * 2.347, UP * .043, STONE | 0xBDB8A9)
        site.box(point(x + .093, -5.72, z + .004), t * .045, n * 2.284, UP * .012, SHADE)
    for side in (-1., 1.):
        y = -5.72 + 1.145 * side
        axis = (t * run - UP * rise) * 17.
        start = point(11.582, y + .086 * side, 92.93)
        site.box(start + axis * .5 - UP * .421, axis, n * .123, UP * .64, STONE | 0x817D74)
        site.box(start + axis * .5 - UP * .125, axis, n * .145, UP * .091, STONE | 0xA9A49A)
        for height in (.504, 1.):
            a = point(11.582, y, 92.93 + height)
            site.rod(a, a + (t * run - UP * rise) * 17., .069, ALLOY)
        for i in (4, 8, 12, 16):
            post = point(11.582 + i * run, y, 92.86 - i * rise)
            site.rod(post, post + UP * 1.088, .062, ALLOY)
            site.box(post + UP * .085, t * .122, n * .125, UP * .086, SHADE)
    return site


def entrance_yard(site, road):
    """按正射图范围裁剪现有地形三角面，车道和护栏后的原 Visitors 铺装均保留。"""
    point, t, n = frame(297.60, -867.035, 59.18)
    with np.load(road.src.parent / "landscape" / "terrain.npz") as data:
        verts, faces = data["v"], data["f"]
    mask = (abs(verts[:, 0] - 287.) < 115.) & (abs(verts[:, 1] + 887.) < 100.)
    tri = verts[faces[mask[faces].any(axis=1)]].astype(float)
    local = (tri - point(0., 0., 0.)) @ np.stack([t, n, UP]).T
    lo, hi = local[:, :, :2].min(axis=1), local[:, :, :2].max(axis=1)

    def pave(shape, z, ink):
        poly = np.asarray(shape)
        use = ((lo <= poly.max(axis=0)) & (hi >= poly.min(axis=0))).all(axis=1)
        for corners in local[use]:
            for a, b in zip(poly, np.roll(poly, -1, axis=0)):
                v = b - a
                d = (corners[:, :2] - a) @ np.array([-v[1], v[0]])
                if d.min() >= 0.:
                    continue
                clipped = []
                for i, p in enumerate(corners):
                    if (d[i - 1] < 0) != (d[i] < 0):
                        ratio = d[i - 1] / (d[i - 1] - d[i])
                        clipped.append(corners[i - 1] + ratio * (p - corners[i - 1]))
                    if d[i] >= 0.:
                        clipped.append(p)
                corners = np.asarray(clipped)
                if len(corners) < 3:
                    break
            if len(corners) >= 3:
                pts = [point(*p) + UP * z for p in corners]
                for p, q in pairwise(pts[1:]):
                    area = np.cross(p - pts[0], q - pts[0])[2]
                    if abs(area) > .00002:
                        site.faces.append(((pts[0], p, q) if area > 0 else (pts[0], q, p), ink))

    # DOP20 中临赛道的一排车格止于坡肩。坡脚的既有 Visitors 和 Entry 道面维持原状。
    pave([(-82., -26.36), (62., -26.36), (69., -16.), (62., -.4),
          (33., 10.65), (-8., 15.), (-69., 11.), (-82., -14.)], .021, PAVING | 0x777878)
    for a, b, y in [(-78., -19., -25.63), (-68., -21., -21.53)]:
        pave([(a, y), (b, y), (b, y + .134), (a, y + .134)], .047, PAVING | 0xD5D2C8)
    for x in np.arange(9.68, 31., 2.57):
        pave([(x, -25.73), (x + .105, -25.73), (x + .105, -20.92), (x, -20.92)],
             .043, PAVING | 0xC8C5BB)
    for x in np.arange(13.9, 31., 2.79):
        pave([(x, -16.33), (x + .129, -16.33), (x + 3.73, -12.77), (x + 3.60, -12.77)],
             .043, PAVING | 0xD4D2C8)
    # 地形网格较疏。先剖出停车场边坡，再按铺装纵坡布设沿石和护栏外的窄草坡。
    y = -26.34
    pave([(5., -28.54), (62., -28.54), (62., y), (5., y)], .028, ROCK | 0x52592E)
    pave([(5., y), (62., y), (62., y + .42), (5., y + .42)], .043, PAVING | 0x494B49)
    next_corner = np.roll(local, -1, axis=1)

    def section(xs, offset):
        crossing = (local[:, :, 1] < offset) != (next_corner[:, :, 1] < offset)
        start = local[crossing]
        delta = next_corner[crossing] - start
        cut = start + ((offset - start[:, 1:2]) / delta[:, 1:2]) * delta
        cut = cut[np.argsort(cut[:, 0])]
        return np.interp(xs, cut[:, 0], cut[:, 2])

    xs = np.arange(5., 63.)
    heights = np.convolve(np.pad(section(xs, y), 6, mode="edge"), np.hanning(13) / 6., mode="valid")
    for i, (a, b) in enumerate(pairwise([point(x, y, h) for x, h in zip(xs, heights)])):
        mid = (a + b) * .5
        ink = (0x777368, 0x878477, 0x79776C, 0x7F7E74, 0x848276)[i % 5]
        site.box(mid - UP * .085, (b - a) * .991, n * .237, UP * .591, STONE | ink)
        site.box(mid + UP * .213, (b - a) * .987, n * .203, UP * .028, STONE | 0x979485)
        site.box(mid + UP * .21 - n * .111, (b - a) * .987, n * .024 + UP * .026,
                 UP * .011, STONE | 0x928F83)

    # 内侧滚坡压进沿石，外侧渐消到原有坡面。只覆盖正射图上可以辨认的草地。
    rng = np.random.default_rng(19306)
    samples = np.linspace(5., 62., 115)
    grade = np.interp(samples, xs, heights)
    rows = []
    for depth in np.linspace(.085, 2.197, 12):
        base = section(samples, y - depth)
        envelope = grade + .073 - .169 * depth - .072 * depth ** 2
        z = np.maximum(base + .042, envelope) + rng.uniform(.0, .016, len(samples))
        if depth > 2.:
            z = base - .017
        rows.append([point(x, y - depth, h) for x, h in zip(samples, z)])
    colors = (0x637334, 0x72843D, 0x918E47, 0x839451, 0x7B8A3C, 0x918A49, 0x9A9759)
    for j, (high, low) in enumerate(pairwise(rows)):
        for i, (a, b) in enumerate(pairwise(low)):
            c, d = high[i + 1], high[i]
            site.panel(a, b, c, d, ROCK | 0x576431)
            # 草叶只排在看得见的坡肩，根部埋入网格。近侧倒伏方向随小片风向改变。
            lean = .41 * np.sin(i * .53 + j * .87)
            density = 7 if j < 9 else 4 if j == 9 else 2
            for u, v, length, direction in rng.random((density, 4)):
                root = (a + (b - a) * u) * v + (d + (c - d) * u) * (1. - v) - UP * .018
                for k in range(4):
                    az = direction * 6.28 + k * 2.43
                    left = (t * np.cos(az) + n * np.sin(az)) * .01
                    drift = (t * (np.sin(az) + lean) - n * (.42 + np.cos(az))) * .044
                    p = root + drift * .28
                    tip = p + drift + UP * (.048 + .052 * length + .015 * np.cos(az))
                    site.faces.append(((p - left, p + left, tip), ROCK | colors[rng.integers(7)]))


def gate_farm(site):
    """闸口后方齐屋脊的农舍和东侧附屋。保留原 LoD2 实体，补朝驾驶方向可见的外皮。"""
    slate = ROOF | 0x515558
    zinc = ROOF | 0x757875
    # 4bGW、4bGY、4bGU 南北屋段、4bGZ 的两个方向。脊线长度及坡度取自地籍屋面交线。
    for x, y, az, length, half, eave, peak, tint in [
            (150.86, -914.31, .84, 8.32, 2.43, 103.15, 105.38, zinc),
            (153.95, -929.66, 90.84, 8.86, 4.163, 100.71, 102.59, ROOF | 0x797A75),
            (136.905, -926.68, -.45, 8.68, 3.88, 103.89, 106.71, ROOF | 0x686865),
            (135.97, -918.46, -.45, 7.80, 3.01, 104.42, 108.15, slate),
            (135.505, -909.18, -.45, 10.75, 2.61, 104.09, 108.08, slate),
            (139.015, -902.96, 89.55, 12.36, 4.085, 104.09, 109.09, slate)]:
        point, t, n = frame(x, y, az)
        slate_roof(site, point, t, n, -.5 * length, .5 * length, half, eave + .126, peak + .126, tint)
    # 4bGX 是较低的红瓦单坡，正射图可清楚区分它和南北两侧的灰屋面。
    point, t, n = frame(151.40, -921.97, .84)
    fall = n + UP * .248
    site.box(point(0., 0., 101.392), t * 7.24, fall * 4.16, UP * .157, ROOF | 0x8A4937)
    for x in np.linspace(-3.53, 3.53, 25):
        site.box(point(x, 0., 101.482), t * .055, fall * 4.16, UP * .046, ROOF | 0xA0634B)
    site.box(point(0., -2.078, 100.81), t * 7.39, n * .17, UP * .18, SHADE)

    def facade(x, y, az, width, base, eave, wall, ridge=None):
        point, t, n = frame(x, y, az)
        h = eave - base
        site.box(point(0., -.15, .5 * (eave + base) - .17), t * width, n * .169, UP * (h + .46), wall)
        site.box(point(0., -.201, base + .067), t * width, n * .134, UP * .73, STONE | 0x757366)
        for sign in (-1., 1.):
            site.box(point(sign * (width * .5 - .085), -.198, .5 * (eave + base)),
                     t * .197, n * .126, UP * h, STONE | 0x958D7E)
        if ridge is not None:
            a = point(-.5 * width, -.245, eave - .056)
            b = point(.5 * width, -.245, eave - .056)
            site.faces.append(((a, b, point(0., -.245, ridge)), wall))
            site.rod(a, b, .123, STEEL | 0x595852)
        return point, t, n

    # 东立面旧简模的门洞位置沿用 edge-bars；立面外移以包住原门板，门框向外再探出数厘米。
    point, t, n = facade(153.29, -914.345, .84, 8.32, 98.625, 103.15, 0xBAAC96)
    site.box(point(0., -.269, 100.236), t * 3.908, n * .154, UP * 3.262, SHADE)
    for j in range(8):
        c = point(0., -.353, 98.843 + j * .39)
        site.box(c, t * 3.683, n * .077, UP * .36, PAINT | 0x646C66)
        if j == 5:
            for x in (-1.32, -.44, .44, 1.32):
                site.box(c + t * x - n * .044, t * .712, n * .052, UP * .244, PANES[3])
    for x in (-2.935, 2.935):
        room_window(site, point(x, -.246, 100.91), 1.153, .932, t, 2, RIM)
    point, t, n = facade(153.174, -922., .84, 6.99, 98.45, 100.88, 0xA59783)
    for x in (-2.27, .0, 2.27):
        room_window(site, point(x, -.243, 99.79), 1.376, 1.124, t, 2, RIM)
    point, t, n = facade(158.38, -929.73, .84, 8.32, 98.08, 100.71, 0xB9B4A4, 102.59)
    for x in (-2.64, 0., 2.64):
        room_window(site, point(x, -.248, 99.53), 1.28, 1.12, t, 2, SHADE)
    for x in np.linspace(-.79, .79, 7):
        site.box(point(x, -.304, 101.389), t * .158, n * .158, UP * .692, STEEL | 0x4B4C46)
    point, t, n = facade(145.19, -902.91, -.45, 8.17, 99.742, 104.09, 0xCBC2AD, 109.09)
    for x in (-2.72, 0., 2.72):
        room_window(site, point(x, -.249, 102.13), 1.416, 1.428, t, 2, RIM)
    for x in (-1.09, 1.09):
        room_window(site, point(x, -.256, 105.45), 1.29, 1.248, t, 2, RIM)
    for x, y, length, base, eave in [(140.78, -926.65, 8.68, 99.12, 103.89),
                                      (138.98, -918.43, 7.79, 99.12, 104.42),
                                      (138.12, -910.8, 7.47, 99.74, 104.09)]:
        point, t, n = facade(x, y, -.45, length, base, eave, 0xAFA792)
        for u in (-.25, .25):
            room_window(site, point(length * u, -.242, eave - 1.334), 1.438, 1.104, t, 2, RIM)


def visitor_entry(road):
    site = Site("Touristenfahrten • 19.363 km")
    point, t, n = frame(257.907, -910.167, 59.40)
    entrance_yard(site, road)
    gate_farm(site)
    # 三条车道右侧的弧顶附楼。窗带顺着弧顶的长边布置。
    site.box(point(0., 0., 93.86), t * 12.5, n * 6.55, UP * 4.79, PAINT | 0x969794)
    for sign in [-1., 1.]:
        shopfront(site, point(0., sign * 3.284, 94.519), -sign * t, 11.29, 1.672, 8, .23)
        for z, h, ink in [(93.479, .129, ALLOY), (95.73, .581, SCARLET), (96.13, .103, SHADE)]:
            site.box(point(0., sign * 3.302, z), t * 12.555, n * .158, UP * h, ink)
        for x in np.linspace(-6.14, 6.14, 5):
            site.box(point(x, sign * 3.49, 94.225), t * .149, n * .14, UP * 3.642, RIM)
            site.box(point(x, sign * 3.49, 93.576), t * .192, n * .183, UP * .32, ALLOY)
            site.rod(point(x, sign * 3.49, 95.73), point(x, sign * 3.756, 96.17), .071, ALLOY)
        for x in (-6.205, 6.205):
            site.box(point(x, sign * 3.319, 94.465), t * .089, n * .112, UP * 3.54, SHADE)
        site.box(point(0., sign * 3.393, 95.412), t * 12.51, n * .078, UP * .042, ALLOY)
        shopfront(site, point(sign * 6.26, 0., 94.183), n * sign, 5.42, 2.238, 4, .366, (1, 2))
        site.box(point(sign * 6.283, 0., 95.73), t * .16, n * 6.664, UP * .584, SCARLET)
        arch = np.linspace(-3.274, 3.274, 13) * sign
        for y0, y1 in pairwise(arch):
            site.panel(point(sign * 6.25, y0, 96.24), point(sign * 6.25, y1, 96.24),
                       point(sign * 6.25, y1, 96.986 - .778 * (y1 / 3.76) ** 2),
                       point(sign * 6.25, y0, 96.986 - .778 * (y0 / 3.76) ** 2), PAINT | 0x9E9F9E)
    site.sign(point(0., -3.399, 95.732), t * 6.49, .501, "NORDSCHLEIFE")
    site.sign(point(6.395, 0., 95.73), n * 3.812, .484, "nürburgring")
    vaulted_roof(site, point, t, n, 6.81, 3.76, 97.15, .78, 4)
    # 按 OSM 三处杆位布置分道岛。抬起的栏杆和检票器均位于既有护栏外。
    for i, (x, y, z) in enumerate([(261.65, -915.95, 92.488), (263.37, -919.70, 92.388),
                                    (265.27, -922.82, 92.304)]):
        base = np.array([x, y, z]) + n * 1.371
        site.box(base + UP * .028, t * 4.62, n * .533, UP * .346, 0xB6B2A9)
        site.box(base + UP * .653, t * .523, n * .39, UP * 1.022, SCARLET)
        site.box(base + UP * 1.151, t * .595, n * .426, UP * .125, RIM)
        scan = base + t * 1.42
        site.box(scan + UP * .817, t * .246, n * .246, UP * 1.33, SHADE)
        site.box(scan + UP * 1.294, t * .366, n * .412, UP * .593, RIM)
        site.box(scan + UP * 1.296 + t * .194, t * .052, n * .302, UP * .404, PANES[2])
        site.box(scan + UP * 1.618, t * .416, n * .459, UP * .067, STEEL | 0x626868)
        site.box(scan + UP * 1.56 + t * .203, t * .141, n * .388, UP * .053, SHADE)
        site.box(scan + UP * 1.452 + t * .232, t * .028, n * .256, UP * .046, PAINT | 0x5CA464)
        site.box(scan + UP * 1.288 + t * .228, t * .029, n * .206, UP * .165, SHADE)
        site.box(scan + UP * 1.288 + t * .247, t * .016, n * .159, UP * .114, PAINT | 0x72939C)
        site.box(scan + UP * 1.128 + t * .234, t * .064, n * .238, UP * .046, ALLOY)
        for side in (-1., 1.):
            site.box(scan + n * (side * .209) + UP * 1.284, t * .195, n * .015, UP * .247, SCARLET)
            for y in (-.16, .16):
                site.box(scan + t * .188 + n * y + UP * (1.31 + side * .226),
                         t * .022, n * .026, UP * .026, ALLOY)
        pole = base - n * .22 + UP * .977
        direction = UP * .992 - n * .126
        site.box(pole + direction * 1.345, direction * 2.71, t * .087, n * .071, RIM)
        for j in range(4):
            site.box(pole + direction * (.316 + .641 * j), direction * .276, t * .094, n * .078, SCARLET)
        site.box(pole + direction * 2.705, direction * .051, t * .106, n * .087, SHADE)
        if i == 0:
            post = base - t * .756
            site.box(post + UP * 1.412, t * .066, n * .073, UP * 2.684, ALLOY)
            circle(site, post + UP * 2.665 + t * .055, t, n, .285, .054, RIM, SCARLET, 24)
            site.sign(post + UP * 2.665 + t * .092, n * .408, .361, "30", 0x171C1C)
    # 杆式信息屏实测顶端约 z=97.8。朝停车场的一侧为显示面，赛道侧是背板和检修风道。
    wall = np.array([315.81, -884.61, 95.967])
    site.box(wall - UP * 3.631, t * .534, n * .546, UP * 5.42, ALLOY)
    site.box(wall - UP * 5.381, t * 1.335, n * 1.246, UP * .96, 0x878681)
    site.box(wall, t * 6.31, n * .566, UP * 3.671, SHADE)
    site.box(wall + n * .306, t * 6.072, n * .079, UP * 3.42, PAINT | 0x151A1B)
    site.box(wall + n * .36 + UP * 1.347, t * 5.977, n * .035, UP * .416, SCARLET)
    site.sign(wall + n * .395 + UP * 1.336, -t * 4.67, .397, "TOURISTENFAHRTEN")
    site.sign(wall + n * .39, -t * 4.844, .712, "NORDSCHLEIFE")
    for x in np.linspace(-3.043, 3.043, 9):
        site.box(wall - n * .317 + t * x, t * .064, n * .086, UP * 3.65, STEEL | 0x53585A)
    for z in (-1.745, 1.745):
        site.box(wall - n * .365 + UP * z, t * 6.34, n * .108, UP * .128, ALLOY)
    # 八角亭有独立的折面屋面、斜撑和环窗，保留实测偏心脊点。
    center = np.array([312.704, -850.286, 94.97])
    high = np.array([312.21, -850.17, 97.0])
    ring = np.array([[313.46, -855.48], [316.89, -853.42], [317.91, -849.57],
                     [315.84, -846.11], [311.97, -845.10], [308.49, -847.15],
                     [307.51, -851.01], [309.58, -854.49]])
    ring = np.column_stack([ring, np.full(8, 94.97)])
    for i, (a, b) in enumerate(zip(ring, np.roll(ring, -1, axis=0))):
        u = (b - a) / np.linalg.norm(b - a)
        mid = .5 * (a + b)
        w = np.linalg.norm(b - a)
        q, r = center + (a - center) * 1.134, center + (b - center) * 1.134
        site.faces.append(((q, r, high), ROOF | (0xB7BAB7 if i % 2 else 0xA7ADAD)))
        site.rod(q, high, .042, ALLOY)
        site.rod(q, r, .166, RIM, .209)
        site.rod(a - UP * 5.69, a, .144, RIM)
        site.rod(a - UP * .712, q, .095, ALLOY)
        site.box(mid - UP * 2.764, b - a, np.cross(u, UP) * .144, UP * 5.522, PAINT | 0x858B89)
        glazing(site, mid - UP * 1.473 + np.cross(u, UP) * .068, u, w - .322, 2.168, 3, SHADE)
    return site


def barn():
    """入口西侧长谷仓。正射图上可辨认两排各五块屋面采光带。"""
    site = Site("Meadow barn • 19.496 km")
    point, t, n = frame(121.18, -939.674, 19.67)
    site.box(point(0., 0., 101.014), t * 20.22, n * 8.90, UP * 7.24, 0xB4B1A2)
    site.box(point(0., 0., 99.50), t * 20.29, n * 8.95, UP * 1.86, 0x79766B)
    for side in [-1., 1.]:
        def surface(x, y, direction=side):
            return point(x, y * direction, 106.20 - .3483 * y)
        slope = surface(0., 1.) - surface(0., 0.)
        up = (n * side * .3483 + UP) / 1.059
        site.box(surface(0., 2.384) - up * .073, t * 20.99, slope * 4.768, up * .15, ROOF | 0x696B6A)
        site.rod(surface(-10.51, 4.757), surface(10.51, 4.757), .163, SHADE, .15)
        for x in np.linspace(-10.46, 10.46, 34):
            site.rod(surface(x, .04) + up * .018, surface(x, 4.73) + up * .018, .035, ALLOY, .039)
        for dx in np.linspace(-7.74, 7.74, 5):
            p = surface(dx, 2.115)
            site.box(p + up * .058, t * .977, slope * 1.286, up * .142, SHADE)
            site.box(p + up * .141, t * .897, slope * 1.183, up * .037, GLASS | 0x778284)
            site.box(p + up * .172, t * .033, slope * 1.234, up * .035, ALLOY)
            glazing(site, point(dx, side * 4.455, 103.214), -t * side, 1.292, .896, 2, SHADE)
        end = side * 10.11
        site.faces.append(((point(end, -4.45 * side, 104.609), point(end, 4.45 * side, 104.609),
                            point(end, 0., 106.191)), 0xA4A395))
        for i in range(-7, 8):
            y = i * .566
            h = 1.51 - .344 * abs(y)
            site.box(point(end + .02 * side, y, 104.64 + .5 * h), t * .068, n * .526, UP * h, PAINT | 0x605D57)
        for x in (-9.88, 9.88):
            site.box(point(x, side * 4.553, 101.745), t * .126, n * .136, UP * 5.734, ALLOY)
    site.box(point(0., 0., 106.197), t * 21.04, n * .217, UP * .145, ALLOY)
    return site


def cockpit():
    """Breidscheid 桥头，保留实测 L 形错脊、斜切端墙和转角屋身。"""
    site = Site("Cockpit Apartments • 8.016 km")
    point, t, n = frame(-727.001, 2507.069, 133.8)
    low, eave = -148.56, -139.31
    outline = [(-7.19, -8.58), (12., -8.58), (11.83, 2.17), (-3.62, 2.38), (-3.57, 8.36),
               (-11.58, 8.58), (-11.76, 2.45), (-11.96, .82), (-12., -.69), (-10.72, -2.06),
               (-8.55, -2.13)]
    roof = [point(x, y, eave) for x, y in outline]
    for i, (a, b) in enumerate(zip(roof, roof[1:] + roof[:1])):
        site.panel(a - UP * (eave - low), b - UP * (eave - low), b, a, 0x626563 if i in (0, 5) else 0x98958B)
        site.rod(a - UP * .054, b - UP * .054, .143, SHADE, .158)
        if i in (0, 3, 4, 5, 9, 10):
            post = a + np.cross((b - a) / np.linalg.norm(b - a), UP) * .147
            site.rod(post, post - UP * 7.95, .115, ALLOY)
    apex = point(-7.26, -3.11, -137.06)
    hip = point(9.65, -3.24, -137.06)
    wing = point(-7.47, 3.93, -137.09)
    a, b, c, d, e, f, g, h, i, j, k = roof
    # 斜脊按 LoD2 转折，沿东北侧与北翼交界落谷。
    cap = point(11.95, -5.46, -137.98)
    far = point(11.88, -1.04, -137.98)
    valley = point(-8.84, -.90, -137.97)
    site.panel(b, c, far, cap, 0x97968F)
    groups = [(a, b, cap, hip, apex), (hip, cap, far), (far, c, d, apex, hip),
              (apex, d, wing), (wing, d, e), (wing, e, f), (wing, f, g), (g, valley, apex, wing),
              (j, k, valley, g, h, i), (a, apex, valley, k)]
    for seq, ring in enumerate(groups):
        for p, q in pairwise(ring[1:]):
            normal = np.cross(p - ring[0], q - ring[0])
            tri = (ring[0], p, q) if normal[2] > 0. else (ring[0], q, p)
            site.faces.append((tri, ROOF | [0x595B59, 0x646765, 0x56595A][seq % 3]))
    for p, q in [(apex, hip), (apex, wing), (wing, e), (wing, f), (apex, a), (wing, g), (hip, cap), (hip, far)]:
        site.rod(p + UP * .043, q + UP * .043, .178, ROOF | 0x535659, .123)
    # 用独立的脊瓦线和顺水方向的窄缝，避免远景产生规则的高频摩尔纹。
    for x in np.linspace(-6.96, 9.39, 22):
        z = (x + 7.26) / 16.91
        crest = apex * (1. - z) + hip * z
        site.rod(point(x, -8.58, eave + .021), crest + UP * .021, .034, SHADE)
    for x, y in ((-4.02, -2.2), (7.27, -4.41)):
        site.box(point(x, y, -137.164), t * .61, n * .859, UP * 2.41, 0x878780)
        site.box(point(x, y, -135.93), t * .736, n * .969, UP * .12, SHADE)
    for x in np.linspace(-5.37, 10.17, 6):
        glazing(site, point(x, -8.60, -140.889), t, 2.221, 1.543, 2, RIM, .244)
        glazing(site, point(x, -8.60, -144.118), t, 2.311, 2.196, 2, SHADE)
    site.box(point(2.39, -8.661, -142.279), t * 19.39, n * .24, UP * .967, SCARLET)
    site.sign(point(1.78, -8.817, -142.28), t * 6.46, .974, "cockpit")
    # 西北转角是入弯时仍在护栏上方的可见部分。
    for x in (-11.80, -3.51):
        sign = 1 if x > -6 else -1
        for y in (3.96, 6.891):
            glazing(site, point(x, y, -140.925), n * sign, 1.959, 1.741, 2, RIM, .247)
        site.box(point(x, 5.466, -142.277), t * .252, n * 6.24, UP * .952, SCARLET)
    for x in (-10.18, -7.48, -4.979):
        glazing(site, point(x, 8.57, -140.897), -t, 1.678, 1.915, 2, RIM, .234)
    site.box(point(-7.571, 8.571, -142.279), t * 8.179, n * .391, UP * .967, SCARLET)
    site.sign(point(-7.57, 8.808, -142.28), -t * 4.53, .934, "cockpit")
    site.box(point(-7.53, 9.096, -142.879), t * 8.21, n * 1.411, UP * .266, 0x8C8883)
    for z in np.linspace(-142.666, -141.841, 4):
        site.box(point(-7.53, 9.826, z), t * 8.247, n * .046, UP * .048, ALLOY)
    for x in np.linspace(-11.607, -3.441, 7):
        site.box(point(x, 9.826, -142.287), t * .063, n * .062, UP * 1.006, SHADE)
    return site


# DGM1 2025，西南角 (−658.5, −872.5)，采样间隔 6 米，单位为分米。
HILL = (
    (1663, 1663, 1670, 1686, 1708, 1713, 1717, 1725, 1732, 1741, 1745, 1752, 1749, 1756, 1755, 1750, 1751, 1753, 1746, 1762, 1758),
    (1689, 1688, 1704, 1720, 1735, 1742, 1745, 1749, 1754, 1760, 1764, 1778, 1786, 1791, 1788, 1779, 1781, 1774, 1766, 1771, 1777),
    (1710, 1731, 1741, 1746, 1753, 1759, 1763, 1772, 1772, 1787, 1799, 1810, 1811, 1811, 1814, 1811, 1809, 1808, 1808, 1793, 1789),
    (1722, 1746, 1750, 1762, 1775, 1783, 1785, 1796, 1811, 1825, 1828, 1829, 1833, 1842, 1847, 1848, 1842, 1840, 1838, 1846, 1810),
    (1735, 1765, 1772, 1787, 1805, 1803, 1815, 1833, 1845, 1852, 1856, 1858, 1863, 1873, 1877, 1876, 1872, 1867, 1855, 1849, 1837),
    (1744, 1786, 1805, 1810, 1812, 1835, 1848, 1865, 1872, 1871, 1880, 1891, 1889, 1908, 1911, 1925, 1892, 1887, 1858, 1847, 1828),
    (1747, 1784, 1808, 1824, 1837, 1851, 1867, 1882, 1898, 1904, 1909, 1914, 1927, 1947, 1937, 1927, 1896, 1896, 1857, 1836, 1829),
    (1755, 1790, 1835, 1835, 1838, 1857, 1882, 1912, 1919, 1944, 1941, 1942, 1953, 1945, 1937, 1936, 1923, 1881, 1853, 1842, 1822),
    (1779, 1797, 1841, 1844, 1845, 1872, 1918, 1929, 1969, 1964, 1963, 1961, 1951, 1937, 1937, 1932, 1876, 1862, 1856, 1822, 1791),
    (1809, 1806, 1847, 1872, 1873, 1920, 1932, 1978, 1969, 1965, 1958, 1932, 1930, 1937, 1913, 1885, 1870, 1843, 1820, 1787, 1774),
    (1815, 1820, 1845, 1901, 1917, 1929, 1980, 1980, 1979, 1940, 1928, 1927, 1916, 1906, 1874, 1873, 1823, 1802, 1781, 1761, 1742),
    (1805, 1834, 1846, 1907, 1921, 1966, 2002, 2005, 1939, 1935, 1917, 1900, 1880, 1875, 1826, 1806, 1789, 1763, 1748, 1732, 1712),
    (1795, 1835, 1855, 1887, 1925, 1989, 1995, 1997, 1917, 1883, 1880, 1878, 1850, 1822, 1798, 1775, 1751, 1732, 1727, 1704, 1683),
    (1781, 1822, 1848, 1873, 1920, 1940, 1911, 1896, 1882, 1881, 1858, 1838, 1814, 1787, 1761, 1737, 1717, 1699, 1691, 1674, 1651),
    (1772, 1813, 1833, 1859, 1881, 1884, 1881, 1879, 1855, 1833, 1820, 1796, 1775, 1750, 1728, 1711, 1697, 1659, 1652, 1644, 1622),
    (1766, 1799, 1812, 1829, 1840, 1848, 1833, 1832, 1821, 1798, 1776, 1754, 1738, 1722, 1696, 1682, 1651, 1630, 1629, 1616, 1594),
    (1750, 1775, 1786, 1776, 1803, 1805, 1781, 1785, 1771, 1761, 1745, 1721, 1698, 1677, 1666, 1647, 1631, 1628, 1616, 1585, 1563),
    (1721, 1729, 1718, 1751, 1761, 1760, 1736, 1745, 1737, 1717, 1701, 1681, 1664, 1652, 1641, 1632, 1613, 1605, 1574, 1551, 1537),
    (1680, 1699, 1716, 1715, 1718, 1717, 1694, 1702, 1700, 1677, 1662, 1642, 1639, 1631, 1617, 1593, 1574, 1565, 1541, 1525, 1514),
)


def castle_materials(mats):
    """城堡独用的石材与灰蓝岩板，保留公共建筑原材质。"""
    from blender_finish import bump, make, mix, mult, noise, plug, remap, tidy

    palette = list(mats)
    for rank, name in [(4, "Mosel slate"), (5, "Forest edge"), (7, "Porous rubble and lime")]:
        surface = palette[rank] = mats[rank].copy()
        surface.name = "Ring / Nürburg • " + name
        tree = surface.node_tree
        bs = next(n for n in tree.nodes if n.type == 'BSDF_PRINCIPLED')
        xyz = next(n for n in tree.nodes if n.type == 'NEW_GEOMETRY').outputs["Position"]
        base = bs.inputs["Base Color"].links[0].from_socket
        normal = bs.inputs["Normal"].links[0].from_socket
        bs.inputs["Metallic"].default_value = 0.
        bs.inputs["Specular IOR Level"].default_value = .176 if rank == 4 else .158
        # 先做几米宽的干湿分区。沿重力拉长的水渍保留远摄镜头下仍可辨认的灰度变化。
        vector = make(tree, "ShaderNodeVectorMath", name="Rain over a limestone joint")
        vector.operation = 'MULTIPLY'
        plug(tree, xyz, vector.inputs[0])
        vector.inputs[1].default_value = (1., 1., .29)
        runoff = noise(tree, vector.outputs[0], 1.14, 3.3, .61)
        patches = noise(tree, xyz, .312, 4.2, .695)
        if rank == 7:
            damp = remap(tree, runoff, .266, .585, .497, 1.102)
            tint = mix(tree, (.369, .383, .319), (1.416, 1.323, 1.249), remap(tree, patches, .276, .646, 0., 1.))
            base = mult(tree, mult(tree, base, damp), tint)
            # 竖向压扁的碎石与略浅的退缝，按米制三维位置连续跨过塔壁和切角。
            stone = make(tree, "ShaderNodeVectorMath", name="Flat courses in rubble masonry")
            stone.operation = 'MULTIPLY'
            plug(tree, xyz, stone.inputs[0])
            stone.inputs[1].default_value = (1.83, 1.83, 3.98)
            seam = make(tree, "ShaderNodeTexVoronoi", name="Recessed lime mortar")
            seam.feature = 'DISTANCE_TO_EDGE'
            seam.inputs["Scale"].default_value = 1.
            seam.inputs["Randomness"].default_value = .833
            plug(tree, stone.outputs[0], seam.inputs["Vector"])
            relief = remap(tree, seam.outputs["Distance"], .009, .087, 0., 1.)
            dry = mult(tree, base, (1.493, 1.444, 1.342))
            base = mix(tree, dry, base, relief)
            normal = bump(tree, relief, .621, .041, normal)
            rough = remap(tree, patches, .2, .76, .711, .947)
        elif rank == 4:
            base = mult(tree, base, remap(tree, runoff, .267, .686, .639, 1.288))
            rough = remap(tree, patches, .267, .76, .656, .791)
        else:
            tint = mix(tree, (.191, .259, .225), (1.021, 1.00, .793), remap(tree, patches, .346, .632, 0., 1.))
            base = mult(tree, base, tint)
            rough = .938
        plug(tree, base, bs.inputs["Base Color"])
        plug(tree, normal, bs.inputs["Normal"])
        plug(tree, rough, bs.inputs["Roughness"])
        tidy(tree)
    return palette


def castle_hill(site):
    """从 DGM1 还原峰顶，外缘压入原来的简化坡面，原有地形保持原位。"""
    levels = np.asarray(HILL) * .1
    height, width = levels.shape
    j, i = np.indices(levels.shape)
    rim = np.minimum.reduce((j, i, height - 1 - j, width - 1 - i))
    levels -= np.where(rim == 0, 19., np.where(rim == 1, 2.1, 0.))
    # 两米一段细分原地面，保留测点，在中间格插值，减轻朝向西南的大片三角反光。
    for _ in range(2):
        axis = np.arange(levels.shape[1])
        sample = np.linspace(0., axis[-1], 3 * len(axis) - 2)
        levels = np.stack([np.interp(sample, axis, row) for row in levels], axis=1)
    height, width = levels.shape
    j, i = np.indices(levels.shape)
    vary = (j % 3 != 0) | (i % 3 != 0)
    core = levels[1:-1, 1:-1]
    average = .25 * (levels[2:, 1:-1] + levels[:-2, 1:-1] + levels[1:-1, 2:] + levels[1:-1, :-2])
    core += (average - core) * (.76 * vary[1:-1, 1:-1])
    grid = np.stack([-658.5 + 2. * i, -872.5 + 2. * j, levels], axis=2)
    rng = np.random.default_rng(180)
    grid += rng.uniform(-1., 1., grid.shape) * [.164, .164, .136] * vary[:, :, None]
    for j in range(height - 1):
        for i in range(width - 1):
            a, b = grid[j, i:i + 2]
            d, c = grid[j + 1, i:i + 2]
            if np.linalg.norm(a - c) > np.linalg.norm(b - d):
                a, b, c, d = b, c, d, a
            ink = 0x77714F if max(a[2], b[2], c[2], d[2]) > 191.5 else 0x575E3D
            site.panel(a, b, c, d, ROCK | ink)


def tower_drum(site, center, normals, radius, eave, keep):
    """圆塔外皮按实际孔洞分段，洞壁和内衬退到塔身内部，檐石向外挑出。"""
    count = len(normals)
    stone = STONE | (0xBDB5A3 if keep else 0xA0927C)
    # 孔位据外景与层高估计。方位沿圆周量，避免将门窗排成均匀的多层阵列。
    if keep:
        slots = [(-19., 2, 213.21, 214.58), (62., 1, 213.53, 214.78),
                 (31., 1, 207.47, 208.63), (-46., 1, 206.74, 207.78),
                 (5., 2, 201.37, 203.04), (146., 1, 208.38, 209.41),
                 (177., 2, 202.35, 204.89), (241., 1, 212.61, 213.57)]
    else:
        start = (center[0] + center[1] * .7) % 89. - 39.
        slots = [(start + 114. * k, 1, eave - 3.26, eave - 2.02) for k in range(3)]
    holes = {}
    for angle, width, low, high in slots:
        begin = round(angle * count / 360.)
        for k in range(width):
            i = (begin + k) % count
            holes[i] = low, high
            u, v = normals[i], normals[(i + 1) % count]
            # 窗台、顶石和两侧洞壁均有厚度。最深处用不透光的阴影面封底。
            a = center + u * radius + UP * low
            b = center + v * radius + UP * low
            d, c = a - u * .637, b - v * .637
            h = UP * (high - low)
            site.panel(a, b, c, d, STONE | 0x948A77)
            site.panel(d + h, c + h, b + h, a + h, STONE | 0x504C42)
            site.panel(d, c, c + h, d + h, STONE | 0x171713)
            if k == 0:
                site.panel(a, d, d + h, a + h, STONE | 0x736956)
            if k == width - 1:
                site.panel(c, b, b + h, c + h, STONE | 0x615A4C)
            for dz, extend, tint in [(-.105, .11, 0xA89B81), (high - low + .132, .245, 0xC3B397)]:
                site.box(.5 * (a + b) + UP * dz, (b - a) * .986 + (v - u) * extend,
                         (u + v) * .098, UP * .203, STONE | tint)
    for i, u in enumerate(normals):
        v = normals[(i + 1) % count]
        foot = 191. if keep else 172.
        spans = [(foot, eave)]
        if i in holes:
            low, high = holes[i]
            spans = [(foot, low), (high, eave)]
        for low, high in spans:
            a, b = center + u * radius, center + v * radius
            site.panel(a + UP * low, b + UP * low, b + UP * high, a + UP * high, stone)


def castle_tower(site, x, y, radius, eave, peak, keep=False):
    center = np.array([x, y, 0.])
    count = 72 if keep else 32
    theta = np.arange(count) * (2. * np.pi / count)
    normals = np.column_stack((np.cos(theta), np.sin(theta), np.zeros(count)))
    tower_drum(site, center, normals, radius, eave, keep)
    rng = np.random.default_rng(round(-x * 100.))
    trim = STONE | 0xC6BCA6
    dark = STONE | 0x756B5B
    roof = ROOF | 0x373E44
    # 主塔是开敞观景台。保留连续石压顶与铁栏杆，不增设整齐的齿形城垛。
    levels = [(eave, radius, trim)]
    if keep:
        levels.extend([(eave + .065, radius + .161, dark), (eave + .257, radius + .161, trim),
                       (eave + .279, radius - .759, trim), (eave - .686, radius - .759, dark)])
    else:
        # 小塔的雷达剖面在檐口略有反曲。由下到上铺叠板岩，板边形成逐渐收窄的暗线。
        reach = radius + .274
        levels.extend([(eave + .056, reach, dark), (eave + .182, reach, roof)])
        rows = max(8, round((peak - eave) / .315))
        for j in range(1, rows):
            t = j / rows
            r = reach * (1. - t) * (1. - .092 * min(1., 5. * t))
            z = eave + .182 + (peak - eave - .182) * t
            levels.extend([(z - .046, r, ROOF | (0x42484D if j % 3 else 0x3D4247)),
                           (z, r + .035, ROOF | 0x23272B)])
        levels.append((peak, .061, roof))
    old = None
    for z, size, ink in levels:
        ring = center + normals * size + UP * z
        if old is not None:
            for j in range(count):
                site.panel(old[j - 1], old[j], ring[j], ring[j - 1], ink)
        old = ring
    for j in range(count):
        site.faces.append(((center + UP * levels[-1][0], old[j - 1], old[j]), dark if keep else roof))
    if keep:
        for j in range(0, count, 2):
            a, b = normals[j], normals[(j + 2) % count]
            p = center + (a + b) * (radius - .123) * .5 + UP * (eave + .244)
            site.box(p, (b - a) * (radius - .221), (a + b) * .282,
                     UP * rng.uniform(.085, .163), STONE | int(rng.choice([0xA69C87, 0xB8AC97, 0xC4BBA6])))
        rail = center + normals[::4] * (radius - .439) + UP * (eave + .24)
        for a, b in zip(rail, np.roll(rail, -1, axis=0)):
            site.rod(a, a + UP * 1.027, .073, SHADE)
            for dh in (.462, 1.):
                site.rod(a + UP * dh, b + UP * dh, .06, SHADE)
    else:
        site.rod(center + UP * (peak - .103), center + UP * (peak + .788), .087, SHADE)
        site.rod(center + UP * (peak - .364), center + UP * (peak + .061), .183, STEEL | 0x62635F)


def curtain(site, trace, thickness, openings=(), broken=False):
    """以高程折点保留台阶。开口用沿各墙段量取的起点、宽度、窗台和过梁标高描述。"""
    rng = np.random.default_rng(round(-100. * trace[0][0] - trace[0][1]))
    tint = STONE | (0xA29380 if broken else 0x9D927E)
    cap = (0xA69E8A, 0xA49C8A, 0x8C816E, 0xBCA98E)
    for index, (start, end) in enumerate(pairwise(trace)):
        a, b = np.array(start, dtype=float), np.array(end, dtype=float)
        span = np.linalg.norm((b - a)[:2])
        tangent = (b - a) / span
        axis = tangent.copy()
        axis[2] = 0.
        normal = np.cross(axis, UP)
        cuts = [(x, x + w, sill, head) for k, x, w, sill, head in openings if k == index]
        assert all(0. < x < y < span for x, y, _, _ in cuts)
        split = np.linspace(0., span, max(2, int(span / .857) + 1))
        joints = [x for x in split if not any(u - .188 < x < v + .188 for u, v, _, _ in cuts)]
        joints = sorted([*joints, *(x for cut in cuts for x in cut[:2])])
        # 每段内外两片墙身在端部相接。转角处轻微搭接，底端收进原地形。
        pts = a + np.outer(joints, tangent)
        pts[0] -= axis * .162
        pts[-1] += axis * .162
        n = len(joints)
        offsets = rng.uniform(-.076, .061, n)
        offsets[[0, -1]] = 0.
        pts += np.outer(offsets, normal)
        pts[:, 2] -= rng.uniform(.026, .32 if broken else .124, n)
        right = pts + .5 * normal * thickness
        left = pts - .5 * normal * thickness
        ground = 184. if broken and min(a[2], b[2]) >= 197. else 172.
        for j, (u, v) in enumerate(pairwise(joints)):
            p, q, r, s = right[j], right[j + 1], left[j + 1], left[j]
            upper = np.array([p, q, r, s])
            lower = upper.copy()
            lower[:, 2] = ground
            hole = next(((lo, hi) for f, g, lo, hi in cuts if f == u and g == v), None)
            spans = [(lower, upper)]
            if hole:
                lo, hi = hole
                sill, head = upper.copy(), upper.copy()
                sill[:, 2], head[:, 2] = lo, hi
                assert upper[:, 2].min() > hi + .022
                spans = [(lower, sill), (head, upper)]
                site.panel(*sill, STONE | 0x827564)
                site.panel(*head[::-1], STONE | 0x5C574F)
                site.panel(sill[0], sill[3], head[3], head[0], STONE | 0x7A705E)
                site.panel(sill[2], sill[1], head[1], head[2], STONE | 0x837464)
                for z, shade in [(lo - .093, 0x9E8B6E), (hi + .102, 0xB2A28A)]:
                    center = upper.mean(axis=0)
                    center[2] = z
                    site.box(center, axis * (v - u + .309), normal * (thickness + .118),
                             UP * .186, STONE | shade)
            for low, high in spans:
                site.panel(low[0], low[1], high[1], high[0], tint)
                site.panel(low[2], low[3], high[3], high[2], tint)
            if j == 0:
                site.panel(lower[3], lower[0], upper[0], upper[3], tint)
            if j == n - 2:
                site.panel(lower[1], lower[2], upper[2], upper[1], tint)
            site.panel(p, q, r, s, STONE | 0x918571)
            # 保留抹平的外墙压顶，内城断壁有少量裸露碎石。避免规则的锯齿形顶部。
            if not broken or rng.random() > .147:
                lift = rng.uniform(.153, .379 if broken else .207)
                site.box(upper.mean(axis=0) + UP * (lift * .33), (q - p) * .973,
                         normal * (thickness + rng.uniform(.061, .184)), UP * lift,
                         STONE | int(rng.choice(cap)))
            if broken and rng.random() < .54:
                ledge = p + (q - p) * .463 - UP * .311
                site.box(ledge, (q - p) * .826, normal * .178, UP * rng.uniform(.203, .395),
                         STONE | int(rng.choice(cap)))


def nurburg():
    site = Site("Nürburg • Bergfried and curtain walls")
    castle_hill(site)
    # 外墙和六座塔的平面位置取自 DOP20、LoD2 与 2025 航测。东北侧两座小塔之间墙顶仅 190.7 米。
    curtain(site, [(-635.2, -792.5, 197.3), (-626.9, -793.3, 197.3), (-626.2, -796.2, 198.4),
                   (-624.65, -796.3, 199.33), (-624.05, -796.48, 200.78),
                   (-621.85, -796.69, 201.64), (-619.95, -796.84, 200.66),
                   (-618.03, -796.76, 201.33), (-615.92, -796.61, 200.84),
                   (-615.02, -796.43, 198.70), (-606.6, -790.2, 195.7)], 1.47, broken=True)
    curtain(site, [(-606.6, -790.2, 190.8), (-587.7, -799.7, 190.65),
                   (-571.1, -808.5, 190.65), (-555.9, -818.1, 189.85)], 1.24)
    # 东侧入口并非整高的矩形。端柱、转折和最南侧短墙之间的高差超过四米。
    curtain(site, [(-555.9, -818.1, 194.68), (-556.5, -820.0, 194.67),
                   (-556.7, -820.3, 193.58), (-562.7, -837.75, 193.48),
                   (-563.12, -839.04, 194.46), (-565.43, -844.48, 194.91),
                   (-565.58, -844.72, 190.04), (-566.4, -849.6, 189.76)], 1.52,
            [(2, 4.82, .378, 190.78, 191.98), (2, 12.61, .368, 190.75, 191.93)])
    curtain(site, [(-566.4, -849.6, 195.52), (-570.1, -848.3, 195.35), (-576.6, -845.8, 194.57),
                   (-592.1, -839.4, 194.96), (-615.1, -837., 195.8), (-639.8, -807.9, 195.63),
                   (-636., -797.1, 196.3), (-635.2, -792.5, 197.3)], 1.44)
    # 北面高台的直立残壁有两级断口。西面墙段在 206.5 米处转折，接入高程约 202 米的短墙。
    curtain(site, [(-626.2, -805.45, 206.63), (-626.48, -801.34, 206.98),
                   (-616.87, -801.23, 206.86), (-616.42, -801.22, 204.78), (-611.7, -801.3, 204.46)],
            2.28, broken=True)
    curtain(site, [(-611.7, -801.3, 204.5), (-612.0, -804.42, 204.46),
                   (-612.6, -805.26, 203.36), (-613.01, -807.18, 203.07),
                   (-612.66, -807.68, 198.14), (-611.8, -809.7, 198.29)], 1.88, broken=True)
    curtain(site, [(-626.2, -805.45, 206.63), (-621.74, -812.07, 206.21),
                   (-621.28, -813.3, 203.24), (-620.45, -814.87, 202.25), (-617.93, -818.13, 202.05),
                   (-616.89, -819.24, 203.21), (-612.46, -823.53, 203.59),
                   (-610.43, -825.81, 202.9), (-609.84, -826.47, 199.62), (-603.18, -830.18, 197.18)],
            2.33, [(0, 2.65, 1.064, 202.08, 204.11), (5, 2.15, .686, 200.46, 202.11)], broken=True)
    curtain(site, [(-626.2, -805.45, 206.43), (-620.97, -805.85, 206.24),
                   (-620.39, -806.38, 202.32), (-611.8, -809.7, 201.03), (-608.42, -811.9, 199.35),
                   (-602., -815.63, 199.1), (-601.16, -816.11, 197.63),
                   (-588.23, -820.88, 197.86), (-585.41, -823.47, 196.47)], 1.74,
            [(2, 2.53, 1.1, 198.94, 200.88), (4, 1.44, .957, 196.28, 198.34)], broken=True)
    # 东南侧折返墙在近处角塔与主塔之间露出，原平顶地籍未区分内外墙。
    curtain(site, [(-600.8, -830.66, 198.3), (-592.9, -832.0, 198.97),
                   (-588.44, -833.68, 198.81), (-583.31, -836.07, 197.7),
                   (-582.19, -836.68, 200.54), (-578.22, -837.27, 200.74),
                   (-577.04, -837.36, 201.11), (-573.42, -839.58, 201.21), (-571.4, -840.0, 200.44),
                   (-568.57, -832.17, 200.31), (-568.43, -831.79, 196.49),
                   (-565.05, -825.08, 196.05)], 1.74,
            [(6, 1.05, 1.19, 197.47, 199.72), (8, 2.58, .814, 197.33, 199.24),
             (8, 5.07, .625, 197.61, 199.2)], broken=True)
    curtain(site, [(-578.11, -837.18, 200.81), (-577.9, -834.83, 197.81),
                   (-575.13, -830.2, 195.6), (-583.68, -824.72, 195.13)], 1.36, broken=True)
    # 通往东侧门房的高台和斜墙。瓦顶沿航测屋脊布置，降低被前一版本过度抬高的檐口。
    curtain(site, [(-611.7, -801.3, 195.67), (-594.03, -810.18, 194.71),
                   (-583.73, -815.23, 194.96), (-565.13, -825.04, 195.93)], 1.51)
    p, u, v = frame(-572.13, -817.15, 117.83)
    site.box(p(0., 0., 190.13), u * 12.57, v * 5.47, UP * 9.12, STONE | 0x938977)
    for side in [-1., 1.]:
        pitch = v * (side * 3.033) - UP * 1.879
        site.box(p(0., side * 1.516, 195.53), u * 13.214, pitch, UP * .137, ROOF | 0x383F46)
        site.box(p(0., side * 3.035, 194.55), u * 13.276, v * .18, UP * .192, SHADE)
        for row in range(1, 12):
            site.box(p(0., 0., 196.54) + pitch * (row / 12.), u * 13.208, pitch * .021,
                     UP * .062, ROOF | 0x292E31)
        # 门房山尖以石材闭合，明暗交界保留瓦片挑檐。
        site.faces.append(((p(side * 6.28, side * -2.73, 194.62), p(side * 6.28, side * 2.73, 194.62),
                            p(side * 6.28, 0., 196.47)), STONE | 0x92836F))
    site.box(p(0., 0., 196.51), u * 13.392, v * .233, UP * .164, ROOF | 0x4D4F50)
    for coords in [(-635.2, -792.5, 2.68, 198.84, 203.66), (-606.6, -790.2, 3.61, 196.93, 203.27),
                   (-587.7, -799.7, 2.31, 193.61, 198.24), (-571.1, -808.5, 2.48, 193.16, 198.1),
                   (-566.4, -849.6, 2.82, 198.27, 203.68), (-615.1, -837., 3.71, 198.19, 203.66)]:
        castle_tower(site, *coords)
    # 北塔中心有单独的细杆回波。只还原杆件，不猜测当时的旗面。
    site.rod(np.array([-606.6, -790.2, 203.68]), np.array([-606.64, -789.99, 206.93]), .084, SHADE)
    castle_tower(site, -597.8, -826.4, 4.80, 217.94, 218.2, keep=True)
    return site


def hillside_materials(mats):
    """涂灰层按世界高度拉长渗色纹理，粗细噪声独立于原有沥青与公共设施。"""
    palette = list(mats)
    surface = palette[0] = mats[0].copy()
    surface.name = "Ring / Breidscheid • runoff on mineral render"
    tree = surface.node_tree
    base = next(node for node in tree.nodes if node.type == "BSDF_PRINCIPLED")
    point = next(node for node in tree.nodes if node.type == "NEW_GEOMETRY")
    pigment = base.inputs["Base Color"].links[0].from_socket
    mult = tree.nodes.new("ShaderNodeVectorMath")
    mult.operation = "MULTIPLY"
    mult.location = (-1060, -625)
    mult.inputs[1].default_value = (1., 1., .157)
    tree.links.new(point.outputs["Position"], mult.inputs[0])
    runoff = tree.nodes.new("ShaderNodeTexNoise")
    runoff.location = (-832, -635)
    runoff.inputs["Scale"].default_value = 2.54
    runoff.inputs["Roughness"].default_value = .617
    runoff.inputs["Detail"].default_value = 3.25
    tree.links.new(mult.outputs[0], runoff.inputs["Vector"])
    stain = tree.nodes.new("ShaderNodeValToRGB")
    stain.location = (-513, -611)
    stain.color_ramp.elements[0].position = .244
    stain.color_ramp.elements[0].color = (.38, .354, .303, 1.)
    stain.color_ramp.elements[1].position = .538
    stain.color_ramp.elements[1].color = (1., 1., 1., 1.)
    tree.links.new(runoff.outputs["Fac"], stain.inputs[0])
    wear = tree.nodes.new("ShaderNodeMixRGB")
    wear.location = (-101, 440)
    wear.blend_type = "MULTIPLY"
    wear.inputs[0].default_value = .604
    tree.links.new(pigment, wear.inputs[1])
    tree.links.new(stain.outputs[0], wear.inputs[2])
    tree.links.new(wear.outputs[0], base.inputs["Base Color"])
    return palette


def room_window(site, p, width, height, t, sections=2, trim=RIM):
    """深色内衬和实体窗套分开。外沿超过玻璃面约九厘米，窗台另有滴水边。"""
    n = np.cross(t, UP)
    glazing(site, p, t, width, height, sections, trim)
    for sign in (-1., 1.):
        site.box(p + t * sign * (width * .5 + .065) + n * .078, t * .066, n * .222,
                 UP * (height + .144), 0x948D7D)
    site.box(p + UP * (height * .5 + .073) + n * .081, t * (width + .244), n * .222, UP * .109, 0xA09C91)
    site.box(p - UP * (height * .5 + .083) + n * .247, t * (width + .169), n * .039, UP * .065, SHADE)


def slate_roof(site, point, t, n, left, right, depth, eave, ridge, ink, rear_start=None):
    """分别保留前后屋面长度，露出山墙、排水槽和板条收边。"""
    pitch = (ridge - eave) / depth
    for side in (-1., 1.):
        start = rear_start if side > 0. and rear_start is not None else left
        length = right - start
        x0 = .5 * (start + right)
        run = depth + .342
        fall = n * side - UP * pitch
        up = UP + n * (side * pitch)
        up /= np.linalg.norm(up)
        high = point(x0, 0., ridge)
        site.box(high + fall * (run * .5) - up * .065, t * (length + .644), fall * run, up * .149, ink)
        for i, d in enumerate(np.linspace(.29, run - .195, int(2.7 * depth))):
            tile = 0x494B49 if i % 3 else 0x595A54
            site.box(high + fall * d + up * .012, t * (length + .64), fall * .029, up * .033, ROOF | tile)
        for x in (start - .327, right + .327):
            site.box(point(x, 0., ridge) + fall * (.5 * run) - up * .06,
                     t * .084, fall * (run + .092), up * .231, STEEL | 0x5A5F5C)
        lip = high + fall * run
        site.box(lip - UP * .091, t * (length + .811), n * .192, UP * .164, STEEL | 0x494E50)
        site.box(lip - UP * .168 + n * (side * .054), t * (length + .804), n * .137, UP * .029, ALLOY)
        for x in (start + .28, right - .28):
            drip = point(x, side * (depth + .103), eave - .62)
            site.rod(point(x, side * run, lip[2] - .122), drip, .132, ALLOY)
            site.rod(drip, drip - UP * 6.61, .112, STEEL | 0x666B68)
            for z in (.276, 2.34, 4.51):
                site.box(drip - UP * z, t * .157, n * .193, UP * .068, SHADE)
    start = rear_start if rear_start is not None else left
    site.box(point((start + right) * .5, 0., ridge + .053),
             t * (right - start + .82), n * .23, UP * .116, STEEL | 0x616360)


def breid_block(site, key, wall, ink, setback=0.):
    """实测短边朝西北。长立面朝向赛道，旅馆的楼梯间在背坡突出。"""
    x, y, width, depth, az, base, ridge = SURVEY[key]
    point, t, n = frame(x, y, az)
    left, right, d = -.5 * width + setback, .5 * width, depth * .5
    eave = {"5hXz": -139.545, "5hXx": -137.755, "5hXu": -138.498}[key]
    h = eave - base + 1.58
    mid = (left + right) * .5
    site.box(point(mid, 0., eave - h * .5), t * (right - left), n * depth, UP * h, wall)
    site.box(point(mid, 0., base + .232), t * (right - left + .107), n * (depth + .095), UP * 1.347, 0x716E64)
    for sign, end in [(-1., left), (1., right)]:
        site.faces.append(((point(end, -d * sign, eave), point(end, d * sign, eave),
                            point(end, 0., ridge)), wall))
        for side in (-1., 1.):
            corner = point(end, side * d, (eave + base) * .5)
            site.box(corner - t * (sign * .081) - n * (side * .079), t * .296, n * .279,
                     UP * (eave - base + .084), 0x948E80)
        # 檐下的勾缝和端部窄阴影从正面能分出山墙与楼层。
        site.box(point(end + .039 * sign, 0., eave - .289), t * .095, n * depth,
                 UP * .119, 0x9A9284)
    if setback:
        site.box(point(left - .5 * setback, d * .5 - .137, eave - .5 * h),
                 t * setback, n * (d + .274), UP * h, wall)
        site.panel(point(left - setback, -.274, eave - .019), point(left, -.274, eave - .019),
                   point(left, -.274, ridge - .173), point(left - setback, -.274, ridge - .173), wall)
        site.faces.append(((point(left - setback, d, eave), point(left - setback, -.274, eave),
                            point(left - setback, -.274, ridge - .173)), wall))
        site.box(point(left - .5 * setback, -.159, ridge - .113),
                 t * (setback + .629), n * .662, UP * .176, ink)
        for z in (base + 1.67, base + 4.44, base + 7.13):
            room_window(site, point(left - setback, d * .53, z), 1.291, 1.512, -n)
            room_window(site, point(left - setback * .524, -.28, z + .239), .913, 1.734, t, 1)
    slate_roof(site, point, t, n, left, right, d, eave, ridge, ink, left - setback)
    for x0 in (left + 1.82, right - 1.994):
        site.box(point(x0, .61, ridge - .025), t * .536, n * .614, UP * 1.376, 0x847E74)
        site.box(point(x0, .61, ridge + .711), t * .669, n * .738, UP * .123, SHADE)
    return point, t, n, left, right, d, eave, ridge, base


def breid_eaves(site):
    """桥下的餐饮亭和附房仅从护栏上方露出檐口。保留原墙体和屋面骨架。"""
    # 5hXX 的地籍轮廓合并成平顶，DOM1 则有两个独立峰值。共用一条谷沟。
    edge = np.array([(-700.81, 2519.23), (-696.90, 2518.51), (-693.69, 2520.80),
                     (-690.84, 2516.81), (-686.90, 2516.11), (-683.38, 2518.58),
                     (-682.77, 2522.20), (-685.60, 2526.44), (-689.73, 2527.18),
                     (-692.90, 2525.01), (-695.03, 2528.13), (-699.07, 2528.85),
                     (-702.56, 2526.36), (-703.19, 2522.61)])
    rim = np.column_stack((edge, np.full(len(edge), -142.268)))
    for a, b in zip(rim, np.roll(rim, -1, axis=0)):
        site.rod(a - UP * .066, b - UP * .066, .182, SHADE, .214)
    site.rod(rim[2], rim[9], .156, ALLOY)
    for indices, crown in [([0, 1, 2, 9, 10, 11, 12, 13], [-698.02, 2523.70, -141.56]),
                           ([2, 3, 4, 5, 6, 7, 8, 9], [-688.25, 2521.65, -141.48])]:
        peak = np.array(crown)
        for i, (a, b) in enumerate(pairwise(rim[indices + indices[:1]])):
            site.faces.append(((a, b, peak), ROOF | (0x535557 if i % 2 else 0x616264)))
            site.rod(a, peak, .036, STEEL | 0x888989)
        site.box(peak, np.array([.28, 0., 0.]), np.array([0., .28, 0.]), UP * .119, SHADE)
    # 5hWS 的单坡、檐下折边和窄排气罩。依照地籍四角保留不等长的两边。
    awning = np.array([[-701.78, 2562.42, -141.58], [-707.33, 2567.06, -141.58],
                       [-709.75, 2562.62, -142.52], [-705.59, 2559.18, -142.52]])
    site.panel(*awning, ROOF | 0x68696A)
    for a, b in zip(awning, np.roll(awning, -1, axis=0)):
        site.rod(a - UP * .06, b - UP * .06, .105, STEEL | 0x737576, .194)
    for w in np.arange(.125, 1., .125):
        site.rod((1. - w) * awning[0] + w * awning[1], (1. - w) * awning[3] + w * awning[2], .035, ALLOY)
    point, t, n = frame(-702.6, 2568.48, 49.26)
    for x in (-.89, .836):
        site.box(point(x, 0., -142.248), t * .469, n * .442, UP * .82, STEEL | 0x8C8C88)
        site.box(point(x, 0., -141.81), t * .629, n * .616, UP * .115, ALLOY)
    # 5hXO、5hXN 和 RqbR 分别为相连小屋及靠路的雨棚。
    for x, y, az, width, d, z, drop in [(-685.49, 2532.20, 11.32, 3.46, 3.49, -142.04, 1.05),
                                        (-686.17, 2528.82, 11.33, 3.44, 3.49, -142.13, .91),
                                        (-694.70, 2548.63, 47.63, 12.01, 1.50, -144.47, .28)]:
        point, t, n = frame(x, y, az)
        top = point(0., 0., z + .097)
        site.box(top, t * width, n * .159, UP * .089, ALLOY)
        for sign in (-1., 1.):
            fall = n * (sign * d) - UP * drop
            site.box(top + .505 * fall - UP * .027, t * (width - .012), fall * .99, UP * .103, ROOF | 0x5D6060)
            site.box(top + fall - UP * .097, t * width, n * .132, UP * .164, SHADE)
    # 五座平顶车库只露出 1–3 像素。旧壳保留，在压顶上区分浅色接缝和风化钢板。
    for x, y, az, width, depth, z in [(-661.78, 2574.99, 144.86, 5.99, 5.97, -143.81),
                                      (-636.51, 2545.91, 54.76, 5.99, 5.99, -143.79),
                                      (-617.47, 2520.14, 148.39, 16.15, 4.92, -142.89),
                                      (-612.22, 2506.78, 150.21, 8.98, 5.98, -142.79),
                                      (-606.99, 2495.56, 158.11, 14.96, 5.99, -142.79)]:
        point, t, n = frame(x, y, az)
        site.box(point(0., 0., z + .046), t * width, n * depth, UP * .116, ROOF | 0x686967)
        for offset in np.linspace(-width * .5, width * .5, 1 + round(width / 3.)):
            site.box(point(offset, 0., z + .094), t * .082, n * (depth + .046), UP * .093, ALLOY)
        for sign in (-1., 1.):
            site.box(point(0., sign * depth * .5, z), t * width, n * .132, UP * .211, SHADE)


def breidscheid():
    site = Site("Breidscheid • Trierer Straße")
    # 北栋正射图显示前后两坡各两段横向突出体和零散天窗。
    point, t, n, left, right, d, eave, ridge, base = breid_block(site, "5hXz", 0xC4BEAF, ROOF | 0x454648)
    for y in (-2.67, .02, 2.61):
        for z in (base + 1.67, base + 4.63):
            room_window(site, point(left, y, z), 1.43, 1.586, -n)
    room_window(site, point(left, 0., eave + 1.23), 1.805, 1.55, -n)
    for x in np.linspace(-12.62, 12.62, 8):
        room_window(site, point(x, -d, base + 1.816), 2.5, 1.798, t, 3, SHADE)
        room_window(site, point(x, -d, base + 4.853), 2.147, 1.728, t)
    site.box(point(0., -d - .093, base + 3.242), t * 29.42, n * .238, UP * .157, PAINT | 0x77766F)
    for sign in (-1., 1.):
        for x in (-6.812, 6.812):
            site.box(point(x, sign * 2.841, ridge - 1.746), t * 5.875, n * 2.951, UP * 2.076, ROOF | 0x6E7273)
            site.box(point(x, sign * 2.548, ridge - .73), t * 6.10, n * (sign * 3.921) - UP * .53,
                     UP * .128, ROOF | 0x84888B)
            glazing(site, point(x, sign * 4.332, ridge - 1.695), -t * sign, 5.44, 1.106, 5, ALLOY)
        for x in (-11.81, .36, 11.92):
            y = 2.82
            slope = n * sign - UP * ((ridge - eave) / d)
            p = point(x, sign * y, ridge - (ridge - eave) * (y / d))
            site.box(p + UP * .056, t * 1.009, slope * 1.097, UP * .123, ALLOY)
            site.box(p + UP * .133, t * .826, slope * .98, UP * .061, GLASS | 0x455056)
    # 中栋向西南的连续露台和格栅罩沿用航片的进深，逐层区分檐板、立柱和栏杆。
    point, t, n, left, right, d, eave, ridge, base = breid_block(site, "5hXx", 0xB8AB97, ROOF | 0x554C48, 2.86)
    cx = (left + right) * .5
    for z in (base + 1.51, base + 4.31, base + 7.11):
        for x in np.linspace(left + 1.84, right - 1.84, 4):
            glazing(site, point(x, -d, z), t, 2.803, 2.143, 3, SHADE, .223)
        room_window(site, point(left, -d * .52, z), 1.424, 1.548, -n)
        site.box(point(cx, -d - 1.343, z - 1.228), t * 14.473, n * 2.839, UP * .213, 0x969284)
        for lift in (-.933, -.676, -.421, -.158):
            site.box(point(cx, -d - 2.718, z + lift), t * 14.46, n * .048, UP * .061, STEEL | 0x4C4B48)
        for x in np.linspace(left + .076, right - .076, 9):
            site.box(point(x, -d - 2.716, z - .647), t * .067, n * .089, UP * 1.051, ALLOY)
    room_window(site, point(left, -1.731, eave + .975), 1.179, 1.182, -n)
    for x in np.linspace(left + .104, right - .104, 5):
        site.box(point(x, -d - 2.564, base + 3.997), t * .161, n * .219, UP * 8.395, 0xD1C6B1)
    site.box(point(cx, -d - 1.639, eave - .475), t * 14.592, n * 3.57 + UP * .626, UP * .094, GLASS | 0x738283)
    for x in np.linspace(left, right, 17):
        site.box(point(x, -d - 1.628, eave - .395), t * .053, n * 3.61 + UP * .625, UP * .092, ALLOY)
    site.box(point(cx, -d - 3.443, eave - .87), t * 14.688, n * .147, UP * .414, PAINT | 0x564A41)
    site.sign(point(cx, -d - 3.531, eave - .871), t * 10.691, .408, "Hotel an der Nordschleife")
    # 南侧可见一段浅墙山尖。保留毗邻附房与车库的完整旧网格。
    point, t, n, left, right, d, eave, ridge, base = breid_block(site, "5hXu", 0xBCB5A6, ROOF | 0x575F63)
    for z in (base + 1.336, base + 3.902, base + 6.128):
        for x in (-4.44, 0., 4.44):
            room_window(site, point(x, -d, z), 1.703, 1.384, t)
        for y in (-2.549, .0, 2.549):
            room_window(site, point(left, y, z), 1.361, 1.294, -n, 2, SHADE)
    for y in (-1.121, 1.121):
        room_window(site, point(left, y, eave + 1.145), 1.092, 1.237, -n)
    breid_eaves(site)
    return site


def apply_village(scene, r):
    """在已经装配护栏和地形的全圈场景中执行。"""
    from blender_road import group, log
    from furniture import labels

    title = "22   /   Nürburg, Döttinger Höhe and Breidscheid"
    if scene.collection.children.get(title):
        return
    hillside = breidscheid()
    castle = nurburg()
    restaurant, entrance = diner(), visitor_entry(r)
    sites = [restaurant, entrance, barn(), cockpit(), castle, hillside]
    root = group(scene.collection, title)
    mats = surfaces()
    entry = entry_materials(mats)
    palettes = {castle: castle_materials(mats), hillside: hillside_materials(mats),
                restaurant: entry, entrance: entry}
    for site in sites:
        site.emit(root, palettes.get(site, mats), flat_masonry=site in (restaurant, entrance))
    captions = [pair for site in sites for pair in site.labels]
    labels(group(root, "Lettering / public façades"), captions)
    count = clear_originals(scene)
    root["Replaced shell parts"] = count
    root["Survey"] = "© GeoBasis-DE / LVermGeoRP 2026 · dl-de/by-2-0 · Daten bearbeitet"
    root["Map"] = "© OpenStreetMap contributors · ODbL 1.0"
    root["Buildings"] = ", ".join(sorted(MANAGED))
    log("Village", count, "existing parts replaced,", sum(len(s.boxes) for s in sites), "assemblies,",
        sum(len(s.faces) for s in sites), "skin triangles,", len(captions), "signs")
    return root


def t13_garage():
    """沿 T13 西侧实测平屋面补封边和落水。下部沿用原工程的三个门洞和墙脚。"""
    from blender_road import WORK

    site = Site("T13 / west service bay")
    roof = np.array([[-950.040, -1707.173, 150.51], [-945.192, -1714.881, 150.51],
                     [-939.871, -1711.220, 150.51], [-945.027, -1703.724, 150.51]])
    # 在旧的压顶构件上包边，侧向退进的暗缝保留独立的天光反射。
    for a, b in zip(roof, np.roll(roof, -1, axis=0)):
        edge = b - a
        t = edge / np.linalg.norm(edge)
        n = np.cross(t, UP)
        mid = (a + b) / 2
        site.box(mid + n * .017 + UP * .024, edge + t * .15, n * .205, UP * .041, STEEL | 0x8C9392)
        site.box(mid + n * .083 - UP * .057, edge + t * .14, n * .055, UP * .14, STEEL | 0x525B5C)
        site.box(mid + n * .087 - UP * .145, edge + t * .09, n * .042, UP * .035, ALLOY)
        for f in np.linspace(.15, .85, 4):
            site.box(a + f * edge + n * .114 - UP * .042, t * .021, n * .011, UP * .144, SHADE)
    with np.load(WORK / "edge-bars.npz") as rail:
        desc = rail["structIndex"].reshape(-1, 4).astype(int)
        desc = desc[(desc[:, 0] == 1) & (desc[:, 3] == 0x838481)]
        data = rail["structFloat"][desc[:, 1, None] + np.arange(12)].reshape(-1, 4, 3)
    bays = data[np.linalg.norm(data[:, 0, :2] - roof.mean(axis=0)[:2], axis=1) < 6]
    assert len(bays) == 3
    for i, (p, u, v, h) in enumerate(bays):
        width = np.linalg.norm(u)
        t, n = u / width, v / np.linalg.norm(v)
        rib = (width - .12) * t
        top = p + h / 2
        # 烤漆门片、压条、顶部的透光条与底部黑色触地胶条。压条的折角形成窄亮边。
        for j, (lo, hi) in enumerate(pairwise([-1.14, -.67, -.18, .31, .81, 1.14])):
            m = (hi + lo) * .5
            level = p + m * UP + .048 * n
            site.box(level, rib, .032 * n, (hi - lo - .012) * UP, PAINT | (0x909492 if j % 2 else 0x898D8A))
            site.box(level + UP * (.5 * (hi - lo) - .027) + .02 * n,
                     rib, .015 * n + .005 * UP, .013 * UP - .0043 * n, ALLOY)
            if j == 3:
                for k in range(4):
                    c = level + (k - 1.5) * rib / 4
                    site.box(c + n * .024, rib * .215, n * .02, UP * .306, SHADE)
                    site.box(c + n * .036, rib * .195, n * .011, UP * .253, PANES[(k + i) % 4])
            else:
                for delta in (-.068, .068):
                    site.box(level + UP * delta + n * .018, rib, .007 * n, .009 * UP, STEEL | 0x696D6A)
        for side in (-1, 1):
            guide = p + u * side * .501
            site.box(guide + .052 * n, t * .095, n * .115, h, STEEL | 0x565D5E)
            site.box(guide + .113 * n, t * .033, n * .016, h, ALLOY)
        site.box(p - .48 * h + .075 * n, rib, n * .049, UP * .071, 0x272825)
        site.box(top + UP * .076 + .073 * n, u + .16 * t, n * .156, UP * .135, SHADE)
        site.box(top + UP * .148 + .118 * n, u + .205 * t, .28 * n, UP * .023, ALLOY)
        # 防水灯罩与遮雨帽，白天关灯，不人为抬亮墙面。
        site.box(top + UP * .423 + .029 * n, t * .838, n * .175, UP * .105, STEEL | 0x6F7675)
        site.box(top + UP * .40 + .081 * n, t * .802, n * .124, UP * .073, PAINT | 0xE1E2D7)
    # 在立面两角沿直立管做十二面圆截面，卡箍和弯头沿用同一管线。
    t = (roof[3] - roof[2]) / np.linalg.norm(roof[3] - roof[2])
    n = np.cross(t, UP)
    for a in [roof[2] + t * .235, roof[3] - t * .234]:
        base = a + .135 * n - 3.19 * UP
        for z0, z1, radius in [(0., 3.047, .05), (.49, .528, .064), (1.97, 2.008, .064), (2.88, 3.05, .073)]:
            angles = np.linspace(0, np.pi * 2, 13)
            arc = base + radius * (np.outer(np.cos(angles), n) + np.outer(np.sin(angles), t))
            for b, c in pairwise(arc):
                site.panel(b + z0 * UP, c + z0 * UP, c + z1 * UP, b + z1 * UP, ALLOY if z0 else STEEL | 0x686E6E)
        for z in (.51, 1.99):
            site.box(base - n * .073 + z * UP, t * .05, n * .155, UP * .036, SHADE)
    return site


def kallenhard():
    """在已有测绘八边形塔身的顶面续接。地表高程栅格可辨认塔顶和悬挑部位，细杆为估计。"""
    site = Site("Kallenhard / Adenau 1025")
    center = np.array([-1712.677, 2264.013, 0.])
    a = np.linspace(0., np.pi * 2, 25)
    directions = np.c_[np.cos(a), np.sin(a), np.zeros_like(a)]
    for z0, z1, r0, r1, ink in [
        (14.63, 31.56, 1.255, .857, 0xB8B5AB), (31.56, 41.10, .857, .711, 0xB2B1AA),
        (41.10, 42.58, .711, .608, 0xB8B8B1), (42.58, 42.66, .612, .36, ALLOY),
        (42.66, 44.56, .11, .044, ALLOY),
    ]:
        for u, v in pairwise(directions):
            site.panel(center + r0 * u + UP * z0, center + r0 * v + UP * z0,
                       center + r1 * v + UP * z1, center + r1 * u + UP * z1, ink)
    for z, radius in [(30.68, 2.06), (35.43, 1.98), (39.62, 1.686)]:
        base = center + UP * z
        for j, (u, v) in enumerate(pairwise(directions)):
            start, end = base + u * radius, base + v * radius
            site.panel(base + u * .64, start, end, base + v * .64, SHADE)
            site.panel(start - UP * .148, end - UP * .148, end, start, ALLOY)
            if j % 2 == 0:
                site.rod(start, start + UP * 1.1, .041, ALLOY)
            for rise in (.55, 1.1):
                site.rod(start + UP * rise, end + UP * rise, .04, ALLOY)
            if j % 4 == 0:
                site.rod(start - UP * .14, base + u * .72 - UP * 1.13, .102, SHADE)
        for u in directions[2:24:8]:
            tangent = np.cross(UP, u)
            p = base + u * (radius - .25)
            site.rod(p, p + 2.78 * UP, .073, STEEL | 0x666966)
            if z > 34:
                for side in (-1, 1):
                    site.box(p + side * tangent * .229 + u * .144 + UP * 1.757,
                             tangent * .315, u * .157, UP * 2.102, PAINT | 0xD7D8CE)
                for height in (1.21, 2.38):
                    site.box(p + height * UP + u * .034, tangent * .646, u * .138, UP * .09, SHADE)
            else:
                circle(site, p + u * .126 + 1.59 * UP, u, tangent, .442, .036, PAINT | 0xDADBD6, ALLOY)
    return site


def apply_landmarks(scene, village):
    from blender_road import group, log

    mats = next(o.data.materials for o in village.all_objects if o.type == "MESH" and len(o.data.materials) == 9)
    root = group(scene.collection, "24   /   T13 west and Kallenhard")
    for site, uid in [(t13_garage(), "44CZ"), (kallenhard(), "5i3I")]:
        site.emit(root, mats)
        root.children[site.name]["Survey ID"] = "DERPLP030000" + uid
        log(site.name, len(site.boxes), "assemblies,", len(site.faces), "skin triangles")
    return root
