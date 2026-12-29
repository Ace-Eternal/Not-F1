"""Eifel verge detail shared between the pre-rendered model and the drivable scene.

Extra plants are intermittent, deterministic proxies for photographed habitats.
All new roots use the Blender distribution's existing TIN samples. Local axes
remain east, north and up. This module can run without bpy when packing the game.
"""

from pathlib import Path

import numpy as np

WORK = Path(__file__).resolve().parents[1] / "work"


def field(raw, xy):
    """Bilinear sample in survey coordinates with cell-centred addressing."""
    p = np.clip((xy + 140) * (len(raw) / 320.0) - 0.5, 0, len(raw) - 1.0001)
    x, y = np.floor(p).astype(np.int32).T
    u, v = (p - np.floor(p)).T
    return (raw[y, x] * (1 - u) + raw[y, x + 1] * u) * (1 - v) + (
        raw[y + 1, x] * (1 - u) + raw[y + 1, x + 1] * u
    ) * v


def slopes(raw, xy):
    """Approximate the local terrain tangent; exact root elevation stays fixed."""
    dx, dy = np.array([0.21, 0]), np.array([0, 0.21])
    return np.clip(
        np.c_[field(raw, xy + dx) - field(raw, xy - dx), field(raw, xy + dy) - field(raw, xy - dy)] / 0.42,
        -0.74,
        0.74,
    )


def local_cover(canopy, xy):
    """Look for crowns above each root. Gaps between tall crowns admit daylight."""
    offsets = np.array(
        [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1], [2.9, 1.7], [-1.7, 2.9], [-2.9, -1.7], [1.7, -2.9]]
    )
    return sum(np.clip((field(canopy, xy + delta) - 1.4) / 8, 0, 1) for delta in offsets) / len(offsets)


def habitat():
    """Return additional local plants [E, N, Z, width, height, yaw] in metres."""
    rng = np.random.default_rng(196815)
    with np.load(WORK / "plants.npz") as plants, np.load(WORK / "ground.npz") as surface:
        # These two groups were already filtered against the road polygon,
        # service path and infield's bare earth.
        act = np.vstack([plants["weeds"], plants["ferns"]])
        x, y = act[:, :2].T
        shade = local_cover(surface["trees"], act[:, :2])
        dry = (
            0.5
            + 0.23 * np.cos(x * 0.79 + y * 0.41)
            + 0.18 * np.cos(y * 2.123 - x * 0.202)
            + 0.09 * np.sin(y * 3.3 + x * 2.14)
        )
        moist = (0.5 + 0.5 * np.sin(x * 1.48 + 0.91 * y)) * (0.7 + 0.3 * np.cos(y * 0.57))
        # Sparse litter on the exposed return, dense at the woodland margin.
        out = {}
        for name, chance, across, up in [
            ("leaves", 0.008 + 0.69 * shade**0.77 + 0.015 * dry, (0.12, 0.31), (0.018, 0.059)),
            ("wood", 0.001 + 0.32 * shade**1.6, (0.17, 0.28), (0.025, 0.068)),
            ("sorrel", (0.013 + 0.32 * shade) * moist + 0.003, (0.075, 0.245), (0.041, 0.17)),
            ("straw", (0.008 + 0.11 * (1 - shade)) * dry**2, (0.097, 0.205), (0.15, 0.32)),
        ]:
            roots = act[rng.random(len(act)) < chance, :3]
            n = len(roots)
            out[name] = np.c_[
                roots, rng.uniform(*across, n), rng.uniform(*up, n), rng.uniform(-np.pi, np.pi, n)
            ]
        # The mown infield gets very small individual daisies in a few patches.
        grass = plants["grass"]
        xg, yg = grass[:, :2].T
        band = np.clip(
            0.32 + 0.53 * np.cos(0.65 * xg - 1.2 * yg) + 0.49 * np.sin(0.77 * xg - 1.75 * yg), 0, 1
        )
        okay = (rng.random(len(grass)) < 0.009 * band**3) & (grass[:, 4] > 0.063)
        roots = grass[okay, :3]
        out["bloom"] = np.c_[
            roots,
            rng.uniform(0.046, 0.112, len(roots)),
            rng.uniform(0.073, 0.136, len(roots)),
            rng.uniform(-np.pi, np.pi, len(roots)),
        ]
    return out


# DGM1 (ground) and DOM1 (first returns), acquisition year 2025.
# © GeoBasis-DE / LVermGeoRP 2026, dl-de/by-2-0, www.lvermgeo.rlp.de [Daten bearbeitet].
# https://lvermgeo.rlp.de/geodaten-geoshop/open-data
RELIEF = WORK.parent / "game" / "work" / "growth" / "relief"
CACHE = RELIEF / "Eifel.npz"
CHECKS = {
    "dgm1_32_356_5581_1_rp_2025.tif": "d757bc7adfed07683d414647b0229559614a4c0d36eb15f295b4a58bd1a2a763",
    "dgm1_32_356_5582_1_rp_2025.tif": "d8ab24d471f35e1a722d9134b8274d305db237e916dccbbda35eeba676460068",
    "dgm1_32_357_5581_1_rp_2025.tif": "479c307199db5997d4851fa80ade308e3ebc5731be4fda39e66543650ecf0f8a",
    "dgm1_32_357_5582_1_rp_2025.tif": "b89dba0202626e28998a7d677d2519111b5f1417cd89e520c0172480a4ce4c4f",
    "dom1_32_356_5581_1_rp_2025.tif": "1d1150cc0f08c2e51e44e3138a6ea51e68b265e4b73afbbb39269f35739f42bc",
    "dom1_32_356_5582_1_rp_2025.tif": "61bb72244a3abb6c14b4a82375f76de2c9de45554b768b83617aa580154ffb8b",
    "dom1_32_357_5581_1_rp_2025.tif": "b3fcdb319793316bd63c2ed6d746ec83c1fba74af9301b691651149f6cbd993d",
    "dom1_32_357_5582_1_rp_2025.tif": "e3f1f9fd103804312b041b3122049850e96ea60b2255dbf359abfe9f5ec6e97c",
}


def generate_relief():
    """Build terrain and canopy outside the laser mesh for distant views only.

    Run with the normal data Python, before Blender. The 8 source GeoTIFFs
    and reduced relief stay in the work cache. No requests during playback.
    """
    import hashlib
    import subprocess

    import rasterio
    from scipy.ndimage import gaussian_filter, map_coordinates, maximum_filter

    RELIEF.mkdir(exist_ok=True, parents=True)
    arrays = {k: np.empty((2000, 2000), "f") for k in ("dgm1", "dom1")}
    for name, check in CHECKS.items():
        kind, _, east, north, *_ = name.split("_")
        tile = RELIEF / name
        if not tile.exists():
            url = f"https://geobasis-rlp.de/data/{kind}/current/tif/{name}"
            subprocess.run(
                ["curl", "-fsSL", "--retry", "3", "--max-time", "120", url, "-o", str(tile)], check=True
            )
        if hashlib.sha256(tile.read_bytes()).hexdigest() != check:
            raise ValueError(f"Wrong GeoBasis data for {name}")
        x, y = (int(east) - 356) * 1000, (int(north) - 5581) * 1000
        with rasterio.open(tile) as src:
            if src.bounds.left != 356000 + x or src.bounds.bottom != 5581000 + y or src.res != (1.0, 1.0):
                raise ValueError("Unexpected DGM/DOM footprint: " + name)
            arrays[kind][y : y + 1000, x : x + 1000] = src.read(1)[::-1]

    # Local origin E 356783.2 N 5581925.4 DHHN2016 height 555.00 m.
    off = np.array([782.7, 924.9])
    rng = np.random.default_rng(5582)
    ground = arrays["dgm1"] - 555.0
    tops = np.clip(arrays["dom1"] - arrays["dgm1"], 0, 42)
    broad = gaussian_filter(tops, 5.2)

    def at(a, xy):
        return map_coordinates(a, (xy + off).T[::-1], order=1, mode="nearest")

    # Square rings surround a hole matched to the 320 m local survey. A
    # short apron intersects that surface from below, outside the route.
    axis = np.linspace(-1, 1, 128, endpoint=False)
    unit = np.ones_like(axis)
    contour = np.concatenate([np.c_[axis, -unit], np.c_[unit, axis], np.c_[-axis, unit], np.c_[-unit, -axis]])
    rings = np.r_[155, 158, 160, np.arange(162, 239, 4), np.geomspace(242, 774, 30)]
    xy = 20 + (rings[:, None, None] * contour[None]).reshape(-1, 2)
    radius = np.repeat(rings, len(contour))
    jitter = np.minimum(0.04 * (radius - 160), 0.44).clip(min=0)
    xy += rng.uniform(-1, 1, xy.shape) * jitter[:, None]
    xy += np.clip(xy - 395, 0, None) ** 2 * [0.0022, 0.0013]
    shade = at(broad, xy)
    stand = np.clip((shade - 1) / 8, 0, 1)
    # A low solid canopy beneath the distant individual tree silhouettes,
    # with the original ground heights at the inner edge and in clearings.
    fade = np.clip((radius - 215) / 145, 0, 1) ** 1.25
    rise = np.minimum(34.0, shade * 0.65 + at(tops, xy) * 0.35)
    h = at(ground, xy) - np.clip((161 - radius) / 5, 0, 1) * 0.72 + fade * rise * 0.43
    color = (1 - stand[:, None]) * [0.105, 0.125, 0.055] + stand[:, None] * [0.029, 0.059, 0.035]
    color *= rng.uniform(0.68, 1.22, (len(color), 1)) * (1.0 - 0.33 * stand[:, None] * (1 - fade[:, None]))
    i = np.arange((len(rings) - 1) * len(contour))
    j = i + 1 - (i % len(contour) == len(contour) - 1) * len(contour)
    # Upward winding. These triangles never participate in collision.
    faces = np.vstack([np.c_[i, i + len(contour), j], np.c_[j, i + len(contour), j + len(contour)]])
    a, b, c = np.c_[xy, h][faces].transpose(1, 0, 2)
    assert np.all(np.cross(b - a, c - a)[:, 2] > 0)
    # Locate crown peaks independently from the height-only terrain.
    f = gaussian_filter(tops, 1.06)
    peaks = np.argwhere((f == maximum_filter(f, 9)) & (f > 4.5))[:, ::-1] - off
    edge = np.max(abs(peaks - 20), axis=1)
    peaks = peaks[(edge > 158.5) & (edge < 735)]
    peakheight = np.minimum(39.0, at(tops, peaks) * 0.65 + at(f, peaks) * 0.35)
    groundz = at(ground, peaks)
    # Retain close stems, plus peaks forming a skyline from any of four
    # characteristic positions. Hidden tops are represented by the mesh.
    keep = (np.max(abs(peaks - 20), axis=1) < 213) & (peakheight > 5)
    for point in [[10, 0, 4], [144, 97, 1], [126, 134, -7], [46, 32, 2]]:
        diff = peaks - point[:2]
        ang = np.floor((np.arctan2(diff[:, 1], diff[:, 0]) + np.pi) * 120).astype(int)
        slopes = (groundz + peakheight - point[2]) / np.linalg.norm(diff, axis=1)
        limit = np.full(756, -np.inf)
        np.maximum.at(limit, ang, slopes)
        keep |= (slopes >= limit[ang] - 0.009) & (peakheight > 6)
        # Several depths of crowns remain visible on the opposite hillside,
        # below the skyline. Check occlusion along the view ray as well.
        d = np.linalg.norm(diff, axis=1)
        sector = ang
        ring = np.minimum((d / 14).astype(int), 75)
        occlusion = np.full((756, 76), -1e6)
        np.maximum.at(occlusion, (sector, ring), (groundz + 0.47 * peakheight - point[2]) / d)
        lower = np.maximum.accumulate(occlusion, axis=1)[sector, ring]
        visible = (slopes > lower - 0.005) & (d < 615) & (peakheight > 6)
        keep |= visible & (diff[:, 0] > 20) & (diff[:, 1] > -72) & (rng.random(len(d)) < 0.64)
    px = peaks[keep]
    ht = peakheight[keep]
    pine = rng.random(len(px)) < np.clip(0.29 + 0.04 * (ht - 16), 0.15, 0.82)
    width = np.clip(ht * rng.uniform(0.33, 0.64, len(px)) * np.where(pine, 0.8, 1.08), 2, 17)
    treeline = np.c_[
        px,
        groundz[keep],
        width,
        ht,
        rng.uniform(-np.pi, np.pi, len(px)),
        pine * 8 + rng.integers(0, 3, len(px)),
    ]
    palette = canopy_palette()
    from tempfile import NamedTemporaryFile

    with NamedTemporaryFile(dir=RELIEF, delete=False, suffix=".npz") as f:
        np.savez_compressed(
            f,
            ground=np.c_[xy, h].astype("f"),
            colors=color.astype("f"),
            palette=palette,
            faces=faces.astype("uint16"),
            peaks=treeline.astype("f"),
        )
    Path(f.name).replace(CACHE)


def canopy_palette():
    """Relative canopy colour, not baked shadows, from the 2023 DOP20 tiles."""
    import rasterio
    from scipy.ndimage import gaussian_filter

    tiles = []
    for name, rows in [("north", (9473, 10000)), ("south", (0, 1073))]:
        with rasterio.open(WORK / (name + ".jp2")) as ortho:
            tiles.append(ortho.read([1, 2, 3], window=(rows, (3216, 4816))))
    # Reduce to a 1 m grid with the same cell centres as the laser products.
    # Reject soil and the bluish shadows between tree crowns. Ratios avoid
    # treating strong photographic light direction as a material colour.
    r, g, b = np.concatenate(tiles, axis=1)[:, ::-1].reshape(3, 320, 5, 320, 5).mean((2, 4))
    with np.load(WORK / "ground.npz") as src:
        canopy = src["trees"].reshape(320, 2, 320, 2).max((1, 3))
    weight = np.clip((g - 39) / 37, 0, 1) * np.clip((canopy - 1.3) / 5, 0, 1)
    confidence = gaussian_filter(weight, 1.6)

    def sample(channel):
        values = gaussian_filter(weight * np.clip(channel, -1.0, 1.0), 1.6)
        return values / np.maximum(0.37, confidence)

    # Channel means and scales measured from sunlit crowns over this site.
    return np.stack(
        [
            sample((r / np.maximum(1, g) - 0.868) * 13.8),
            sample((b / np.maximum(1, g) - 0.874) * 11.6),
            sample((g - 82.0) / 31.0),
        ]
    ).astype("f")


def foliage(palette, xy):
    return np.column_stack([field(channel, xy) for channel in palette])


def relief():
    if not CACHE.exists():
        generate_relief()
    with np.load(CACHE) as r:
        return dict(r)


def herbs():
    """Small, solid meshes in ENU. Game and Blender use the very same shapes."""
    rng = np.random.default_rng(1988)
    z = np.array([0.0, 0.0, 1.0])

    def axis(angle):
        return np.array([np.cos(angle), np.sin(angle), 0.0])

    def prototype(name):
        verts, faces, colors = [], [], []

        def vertex(p, tint):
            verts.append(p)
            colors.append(tint)
            return len(verts) - 1

        def segment(a, b, r0, r1, tint):
            # Thin tapered stems have an actual triangular cross section.
            v = (b - a) / np.linalg.norm(b - a)
            x = np.cross(v, [0.53, 0.67, 0.15])
            x /= np.linalg.norm(x)
            y = np.cross(v, x)
            base = len(verts)
            for j in range(3):
                ray = x * np.cos(j * np.pi * 2 / 3) + y * np.sin(j * np.pi * 2 / 3)
                vertex(a + r0 * ray, np.asarray(tint) * 0.65)
                vertex(b + r1 * ray, tint)
            for j, k in ((0, 2), (2, 4), (4, 0)):
                faces.extend([(base + j, base + k, base + k + 1), (base + j, base + k + 1, base + j + 1)])
            faces.append((base + 1, base + 3, base + 5))

        def leaf(start, angle, length, width, lift, bow, color, notch=0.05):
            # Offset the two halves relative to the central vein and roll the tip.
            forward, side = axis(angle), axis(angle + np.pi / 2)
            col = np.array(color) * rng.uniform(0.83, 1.13)
            v = vertex(start, col * 0.64)
            tip = vertex(start + forward * length + lift * z + side * width * 0.19, col * 1.06)
            midp = start + forward * length * 0.47 + z * (0.5 * lift + bow)
            mid = vertex(midp, col * 0.82)

            def edge(sign, fraction, w, h, light):
                p = (
                    start
                    + forward * (length * fraction)
                    + side * (width * w * sign)
                    + z * (lift * fraction + bow * h + width * 0.27 * w)
                )
                return vertex(p, col * light)

            for sign in (-1, 1):
                i = edge(sign, 0.3, 1.0, 0.83, 0.88)
                j = edge(sign, 0.62 + notch, 0.88, 0.96, 1.07)
                k = edge(sign, 0.91, 0.4 + notch, 0.27, 0.99)
                f = [(v, i, mid), (i, j, mid), (j, k, mid), (k, tip, mid)]
                faces.extend(f if sign < 0 else [q[::-1] for q in f])

        if name == "leaves":
            for j in range(5):
                a = rng.uniform(0, 6.28)
                base = axis(a) * rng.uniform(0, 0.11) + z * 0.002
                size = rng.uniform(0.052, 0.113)
                leaf(
                    base,
                    a + rng.uniform(-1, 1),
                    size,
                    0.23 * size,
                    rng.uniform(0.002, 0.019),
                    rng.uniform(0.002, 0.012),
                    rng.choice(
                        [
                            [0.117, 0.049, 0.019],
                            [0.21, 0.111, 0.039],
                            [0.14, 0.108, 0.028],
                            [0.075, 0.038, 0.011],
                            [0.25, 0.15, 0.067],
                        ]
                    ),
                )
        elif name == "wood":
            joint = np.array([0.017, 0.02, 0.007])
            for a, b, c, d in [
                ([-0.145, -0.02, 0.002], joint, 0.007, 0.006),
                (joint, [0.15, 0.032, 0.009], 0.006, 0.0027),
                (joint, [0.08, 0.079, 0.022], 0.0036, 0.002),
                ([-0.028, 0.07, 0.002], [0.074, -0.04, 0.011], 0.004, 0.0018),
            ]:
                segment(np.array(a), np.array(b), c, d, [0.094, 0.052, 0.025])
        elif name == "sorrel":
            for j in range(4):
                az = 2.4 * j
                p = axis(az) * (0.011 * j) - 0.009 * z
                q = p + z * rng.uniform(0.054, 0.122) + axis(az) * 0.041
                segment(p, q, 0.0018, 0.0012, [0.088, 0.147, 0.029])
                col = rng.choice([[0.074, 0.132, 0.021], [0.084, 0.155, 0.028], [0.119, 0.17, 0.032]])
                for k in range(3):
                    leaf(q, az + k * 2.094, 0.034, 0.014, rng.uniform(-0.015, 0.008), 0.004, col, 0.11)
        elif name == "straw":
            for j in range(3):
                az = 2.4 * j
                p = axis(az) * 0.025 - 0.023 * z
                q = p + z * rng.uniform(0.158, 0.241) + axis(az) * 0.035
                top = q + 0.069 * z + axis(az) * 0.018
                segment(p, q, 0.0018, 0.0011, [0.23, 0.205, 0.086])
                segment(q, top, 0.0011, 0.0006, [0.286, 0.226, 0.099])
                leaf(p * 0.62 + q * 0.38, az + 0.88, 0.071, 0.0037, 0.023, 0.023, [0.176, 0.171, 0.044])
                for k in range(6):
                    t = k / 6
                    mid = q * (1 - t) + top * t
                    end = mid + z * 0.013 + axis(k * 2.4 + az) * 0.007
                    segment(mid, end, 0.0022, 0.00036, [0.352, 0.264, 0.126])
        elif name == "bloom":
            p = -z * 0.015
            q = z * 0.084 + axis(2.4) * 0.02
            segment(p, q, 0.0017, 0.001, [0.125, 0.155, 0.035])
            for j in range(4):
                leaf(p + z * 0.019, j * 2.4, 0.038, 0.006, 0.012, 0.009, [0.077, 0.112, 0.015])
            for j in range(9):
                leaf(
                    q,
                    j * 2 * np.pi / 9,
                    0.0125,
                    0.0022,
                    rng.uniform(-0.002, 0.004),
                    0.001,
                    [0.64, 0.598, 0.48],
                )
            segment(q, q + z * 0.004, 0.004, 0.0032, [0.498, 0.257, 0.023])
        return np.asarray(verts), np.asarray(faces), np.asarray(colors)

    return {k: prototype(k) for k in ("leaves", "wood", "sorrel", "straw", "bloom")}


def orient(ob, ground, amount=1.0):
    """Rotate the patch plane onto the measured local slope before placing it."""
    from studio import put

    mesh = ob.data
    pts = np.empty((len(mesh.vertices), 3), "f")
    mesh.vertices.foreach_get("co", pts.ravel())
    attr = mesh.attributes["orientation"].data
    rot = np.empty_like(pts)
    attr.foreach_get("vector", rot.ravel())
    dx, dy = (slopes(ground, pts[:, :2]) * amount).T
    c, s = np.cos(rot[:, 2]), np.sin(rot[:, 2])
    along, across = dx * c + dy * s, dy * c - dx * s
    rot[:, 0] = np.arctan(across / np.hypot(1, along))
    rot[:, 1] = -np.arctan(along)
    put(attr, "vector", rot)
    mesh.update()


def build(trees, under):
    """Called after woodland.build; new geometry stays separate from the road."""
    from studio import (
        bpy,
        collection,
        geo,
        make,
        mult,
        plug,
        put,
        remap,
        shader,
        tidy,
        tint,
    )
    from woodland import place

    layer = collection("Forest floor • herbs, twigs and dry leaves", under)
    src = collection("10   /   Herbarium • editable meshes")
    src.hide_render = src.hide_viewport = True
    material, t, b = shader("Ground cover / field edges", (0.104, 0.106, 0.04), 0.82)
    attr = make(t, "ShaderNodeAttribute")
    attr.attribute_type = "INSTANCER"
    attr.attribute_name = "variation"
    plug(t, mult(t, tint(t), attr.outputs["Color"]), b.inputs["Base Color"])
    b.inputs["Specular IOR Level"].default_value = 0.16
    tidy(t)
    with np.load(WORK / "ground.npz") as survey:
        ground = survey["H"]
    templates = herbs()
    for name, rows in habitat().items():
        v, f, c = templates[name]
        model = geo("Source / " + name.capitalize(), src, v, f, [material], smooth=False, color=c[f].mean(1))
        # Refresh bound_box before place() computes per-instance scale.
        bpy.context.view_layer.update()
        inst = place(layer, model, rows, (0.97, 0.98, 0.97), True)
        orient(inst, ground, 0.67 if name in ("bloom", "straw") else 1.0)
    # Keep every surveyed root in place. Slope-correct the whole turf patch;
    # darkest values are restricted to blades near the root.
    for obj in under.all_objects:
        if obj.get("Population") and obj.name.startswith("Fine fescue "):
            orient(obj, ground)
    for m in bpy.data.materials:
        if not m.name.startswith("Fescue /") or not m.node_tree:
            continue
        t = m.node_tree
        bs = next(node for node in t.nodes if node.type == "BSDF_PRINCIPLED")
        col = bs.inputs["Base Color"].links[0].from_socket
        height = make(t, "ShaderNodeSeparateXYZ")
        plug(t, make(t, "ShaderNodeTexCoord").outputs["Generated"], height.inputs[0])
        light = remap(t, height.outputs["Z"], 0, 0.82, 0.38, 1.12)
        shaded = mult(t, mult(t, col, (0.88, 0.86, 1.02)), light)
        plug(t, shaded, bs.inputs["Base Color"])
        plug(t, shaded, bs.inputs["Emission Color"])
        bs.inputs["Emission Strength"].default_value = 0.065
        tidy(t)
    background = collection("Eifel • distant slopes and skyline", trees)
    far = relief()
    for holder in (*trees.all_objects, *under.all_objects):
        if not holder.get("Population"):
            continue
        if holder.name.startswith(
            ("Fine fescue", "Grass", "grass", "Fern", "Leaves", "Wood", "Bloom", "Straw", "Sorrel")
        ):
            continue
        mesh = holder.data
        verts = np.empty((len(mesh.vertices), 3), "f")
        mesh.vertices.foreach_get("co", verts.ravel())
        attr = mesh.attributes["variation"].data
        dye = np.empty_like(verts)
        attr.foreach_get("vector", dye.ravel())
        warmth, cool, bright = foliage(far["palette"], verts[:, :2]).T
        scale = np.c_[1.0 + warmth * 0.23, 0.974 + warmth * 0.02, 1.081 + cool * 0.23] * (
            0.97 + 0.17 * bright[:, None]
        )
        put(attr, "vector", dye * scale)
        mesh.update()
    mat, t, b = shader("Eifel / wooded terrain", (0.045, 0.082, 0.046), 0.94)
    from studio import noise, world

    relief_tint = mult(t, tint(t), remap(t, noise(t, world(t), 0.25), 0.25, 0.77, 0.45, 1.24))
    plug(t, relief_tint, b.inputs["Base Color"])
    b.inputs["Specular IOR Level"].default_value = 0.08
    # Sky haze muted on the nearest ring.
    depth = make(t, "ShaderNodeCameraData").outputs["View Distance"]
    plug(t, (0.339, 0.417, 0.491), b.inputs["Emission Color"])
    plug(t, remap(t, depth, 72, 938, 0, 0.235), b.inputs["Emission Strength"])
    tidy(t)
    hill = geo(
        "Relief / 2025 DGM1 + DOM1 • backdrop",
        background,
        far["ground"],
        far["faces"],
        [mat],
        color=far["colors"][far["faces"]].mean(1),
    )
    hill["Source"] = "© GeoBasis-DE / LVermGeoRP 2026, dl-de/by-2-0, www.lvermgeo.rlp.de [Daten bearbeitet]"
    models = {
        0: "Laurel • hillside",
        1: "Laurel • river",
        2: "Laurel • fork",
        8: "Pine • ridge",
        9: "Pine • spire",
        10: "Pine • broken skirt",
    }
    # Matching aerial perspective on the tree cutouts and the terrain.
    # Never alter the foreground material graph or the master library.
    haze_materials = {}
    for index, name in models.items():
        data = far["peaks"][far["peaks"][:, 6] == index, :6]
        proxy = bpy.data.objects["Source / " + name].copy()
        proxy.name = "Source / Hinterland " + name
        proxy.data = proxy.data.copy()
        src.objects.link(proxy)
        for slot in proxy.material_slots:
            mat = slot.material
            if mat not in haze_materials:
                duplicate = mat.copy()
                haze_materials[mat] = duplicate
                t = duplicate.node_tree
                for node in list(t.nodes):
                    if node.type != "BSDF_PRINCIPLED":
                        continue
                    depth = make(t, "ShaderNodeCameraData", -720, -410).outputs["View Distance"]
                    for channel in ("Emission Color", "Emission Strength"):
                        for link in list(node.inputs[channel].links):
                            t.links.remove(link)
                    plug(t, (0.339, 0.417, 0.491), node.inputs["Emission Color"])
                    plug(t, remap(t, depth, 72, 938, 0, 0.235), node.inputs["Emission Strength"])
                tidy(t)
            slot.link = "DATA"
            slot.material = haze_materials[mat]
        place(background, proxy, data, (0.88, 0.93, 1.03), True)


if __name__ == "__main__":
    generate_relief()
