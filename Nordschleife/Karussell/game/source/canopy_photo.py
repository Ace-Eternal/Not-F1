"""Extract the existing CC0 Poly Haven library for the standalone road.

Run with the normal project Python. Only the extraction and texture baking
phases launch a clean, background Blender. Source geometry keeps its UV seams.
No Blender or web requests are needed at runtime.
"""

import os
import subprocess
import sys
from pathlib import Path

import numpy as np

BASE = Path(__file__).resolve().parents[2]
LIB = BASE / "work" / "library"
CACHE = BASE / "game" / "work" / "canopy-photo"
RAW = CACHE / "raw"
BLENDER = os.environ.get("BLENDER", "/Applications/Blender.app/Contents/MacOS/Blender")
OBJECTS = {
    "tree_small_02": ["tree_small_02_LOD1"],
    "island_tree_02": ["island_tree_02_LOD1"],
    "fir_tree_01": [f"fir_tree_01_{x}_LOD2" for x in "abc"],
    "shrub_03": [f"shrub_03_{x}_LOD1" for x in "abc"],
    "grass_bermuda_01": [f"grass_bermuda_01_seedling_{x}" for x in "abc"],
    "grass_medium_01": [f"grass_medium_01_tiny_{x}_LOD1" for x in "abc"],
}


def blender(mode):
    subprocess.run(
        [
            BLENDER,
            "-b",
            "--factory-startup",
            "--disable-autoexec",
            "-t",
            "4",
            "--python-exit-code",
            "1",
            "--python",
            str(Path(__file__).resolve()),
            "--",
            mode,
        ],
        check=True,
    )


def fetch_objects():
    import bpy

    bpy.ops.wm.read_factory_settings(use_empty=True)
    for tag, names in OBJECTS.items():
        with bpy.data.libraries.load(str(LIB / tag / (tag + ".blend")), link=False) as (_, dest):
            dest.objects = names
        for obj in dest.objects:
            yield tag, obj


def extract():
    RAW.mkdir(parents=True, exist_ok=True)
    for tag, obj in fetch_objects():
        me = obj.data
        me.calc_loop_triangles()

        def read(pool, key, width, dtype="f"):
            data = np.empty(len(pool) * width, dtype)
            pool.foreach_get(key, data)
            return data.reshape(-1, width)

        vert = read(me.vertices, "co", 3)
        normal = read(me.vertices, "normal", 3)
        index = read(me.loop_triangles, "vertices", 3, "i")
        loops = read(me.loop_triangles, "loops", 3, "i")
        mat = read(me.loop_triangles, "material_index", 1, "i")[:, 0]
        uv = me.attributes.get("UVMap")
        if uv is None:
            raise ValueError(obj.name + " is missing UVMap")
        coord = read(uv.data, "vector", 3 if uv.data_type == "FLOAT_VECTOR" else 2)[:, :2].copy()
        names = [m.name for m in me.materials]
        if tag.startswith(("tree", "island")):
            mask = np.array(["_leaves" in name for name in names])[mat]
        elif tag.startswith("fir"):
            mask = np.array(["_twig" in name for name in names])[mat]
        else:
            mask = np.ones(len(index), bool)
        print(obj.name, len(vert), np.bincount(mat), coord.min(0), coord.max(0), mask.sum(), flush=True)
        np.savez(
            RAW / (obj.name + ".npz"),
            positions=vert,
            normals=normal,
            index=index,
            coords=coord[loops],
            leaves=mask,
        )


# The files are already validated by the Blender data preparation. Include
# their content, not timestamps, in the derived asset cache key.
def texture(tag):
    from PIL import Image

    stem = {
        "tree_small_02": "tree_small_02_leaves",
        "island_tree_02": "island_tree_02_leaves",
        "fir_tree_01": "fir_tree_01_twig",
    }.get(tag, tag)
    path = LIB / tag / "textures"
    rgb = np.asarray(Image.open(next(path.glob(stem + "_diff_1k.*"))).convert("RGB")).astype("f")
    alpha = np.asarray(Image.open(path / (stem + "_alpha_1k.png")).convert("L"))
    if tag == "tree_small_02":
        rgb[rgb.min(2) > 180] = [92, 113, 55]
        gain = [0.82, 0.957, 0.98]
    elif tag == "island_tree_02":
        rgb[rgb.min(2) > 183] = [115, 119, 52]
        gain = [0.88, 1.122, 1.42]
    elif tag == "fir_tree_01":
        gain = [0.81, 1.105, 1.17]
    elif tag == "shrub_03":
        gain = [0.705, 0.852, 1.4]
    elif tag == "grass_bermuda_01":
        gain = [1.25, 1.28, 1.29]
    else:
        gain = [0.99, 1.11, 1.03]
    rgb = np.clip(rgb * gain, 0, 255).astype("u1")
    if tag.startswith("grass"):
        tone = (0.68 + 0.54 * np.clip(rgb[:, :, 1].astype("f") / 126, 0, 1))[:, :, None]
        rgb = np.clip(rgb * 0.34 + tone * [88, 92, 49], 0, 255).astype("u1")
    return np.dstack((rgb, alpha))


def normalize(a):
    return a / np.maximum(1.0e-6, np.linalg.norm(a, axis=1, keepdims=True))


def source_mesh(tag, name):
    """Normalize metrics about the trunk base without recentering the crown."""
    from scipy.ndimage import gaussian_filter, map_coordinates

    with np.load(RAW / (name + ".npz")) as raw:
        p = raw["positions"][:, [0, 2, 1]].copy()
        p[:, 2] *= -1
        normal = raw["normals"][:, [0, 2, 1]].copy()
        normal[:, 2] *= -1
        idx = raw["index"]
        uv = raw["coords"]
        leaf = raw["leaves"]
    if tag == "shrub_03":
        # A shrub is a small stand of overlapping, differently aged stems.
        rng = np.random.default_rng(47 + ord(name[9]))
        sets = []
        for k in range(6):
            t = k * 2.399
            rot = np.array([[np.cos(t), 0, -np.sin(t)], [0, 1, 0], [np.sin(t), 0, np.cos(t)]])
            q = p @ rot
            q *= rng.uniform(0.67, 1.0) if k else 1.0
            if k:
                q[:, ::2] += (0.029 + 0.31 * q[:, 1, None]) * [np.sin(t), np.cos(t)]
            sets.append((q, normal @ rot, idx + len(p) * k))
        p, normal, idx = (np.vstack(group) for group in zip(*sets))
        uv = np.tile(uv, (6, 1, 1))
        leaf = np.tile(leaf, 6)
    w = np.ptp(p[:, ::2], axis=0).mean()
    p[:, ::2] /= w
    p[:, 1] /= p[:, 1].max()
    if tag == "island_tree_02":
        # Trunks from the low, wide specimen should not become metre-wide
        # cylinders on tall crowns. Preserve the root and maximum crown span.
        taper = np.clip((p[:, 1] - 0.08) / 0.57, 0, 1)
        p[:, ::2] *= (0.71 + 0.29 * taper * taper * (3 - 2 * taper))[:, None]
    # Woody and foliage normals are distinct. Preserve leaf venation and the
    # upward light response of groups at every scale, including distant views.
    woody = np.unique(idx[~leaf])
    leaf_ids = np.unique(idx[leaf])
    radial = p.copy()
    radial[:, 1] -= 0.61 if tag != "shrub_03" else 0.41
    radial[:, 1] *= 0.64
    radial = normalize(radial)
    # For two-sided leaf clusters choose the hemisphere open to the sky.
    light = normal.copy()
    light[np.sum(light * (radial + [0, 0.67, 0]), axis=1) < 0] *= -1
    light = normalize(0.70 * light + 0.55 * radial + [0, 0.34, 0]).astype("f")
    normal[leaf_ids] = light[leaf_ids]
    cells = (p + [1.0, 0.22, 1.0]) * [42.0, 60.0, 42.0]
    cells = cells.clip(1, 81)
    density = np.zeros((84, 84, 84), "f")
    np.add.at(density, tuple(cells[leaf_ids].astype("i").T), 1.0)
    density = gaussian_filter(density, (2.3, 1.5, 2.3))
    # Light is occluded by the leaves above and by nearby interlocking boughs.
    roof = np.cumsum(density[:, ::-1, :], axis=1)[:, ::-1, :]
    roof /= max(0.002, float(np.percentile(roof, 99.85)))
    shade = map_coordinates(roof, cells.T, order=1)
    ao = 0.39 + 0.64 * np.exp(-2.68 * shade)
    ao[woody] *= 0.94
    if tag.startswith("grass"):
        ao = 0.54 + 0.57 * np.clip(p[:, 1], 0, 1)
    return p.astype("f"), normal.astype("f"), ao.astype("f"), idx, uv, leaf


def atlas_baker():
    import ctypes as ct

    so = CACHE / "canopy-raster.so"
    command = [
        "c++",
        "-std=c++17",
        "-O3",
        "-fPIC",
        "-shared",
        str(Path(__file__).with_name("canopy_bake.cpp")),
        "-o",
        str(so),
    ]
    subprocess.run(command, check=True)
    fn = ct.CDLL(str(so)).raster
    fn.argtypes = [
        ct.c_void_p,
        ct.c_void_p,
        ct.c_int,
        ct.c_int,
        ct.c_void_p,
        ct.c_int,
        ct.c_int,
        ct.c_void_p,
        ct.c_int,
        ct.c_int,
        ct.c_float,
    ]
    fn.restype = None
    return fn


def crop_bake(fn, mesh, tex, w=448, h=512):
    import cv2

    p, n, ao, idx, uv, leaf = mesh
    order = np.argsort(leaf, kind="stable")
    corners = idx[order].ravel()
    raw = np.ascontiguousarray(np.c_[p[corners], n[corners], uv[order].reshape(-1, 2), ao[corners]], "f")
    wood = int(np.sum(~leaf))
    images = []
    for azimuth in np.arange(8) * np.pi / 4.0:
        rgba = np.zeros((h * 2, w * 2, 4), "u1")
        no = np.zeros((h * 2, w * 2, 3), "u1")
        fn(
            rgba.ctypes.data,
            no.ctypes.data,
            w * 2,
            h * 2,
            raw.ctypes.data,
            len(leaf),
            wood,
            tex.ctypes.data,
            tex.shape[1],
            tex.shape[0],
            azimuth,
        )
        rgba = cv2.resize(rgba, (w, h), interpolation=cv2.INTER_AREA)
        no = cv2.resize(no, (w // 2, h // 2), interpolation=cv2.INTER_AREA)
        alpha = rgba[:, :, 3:4].astype("f") / 255
        rgb = np.clip(rgba[:, :, :3] / np.maximum(0.05, alpha), 0, 255).astype("u1")
        alpha2 = cv2.resize(alpha, (w // 2, h // 2), interpolation=cv2.INTER_AREA)
        no = np.clip(no / np.maximum(0.05, alpha2[:, :, None]), 0, 255).astype("u1")
        no[alpha2 < 0.04] = [128, 197, 185]
        images.append((np.dstack((rgb, rgba[:, :, 3])), no))
    return [np.hstack(col) for col in zip(*images)]


def as_webp(a, quality):
    import io

    from PIL import Image

    out = io.BytesIO()
    Image.fromarray(a).save(out, format="WEBP", quality=quality, method=4)
    return np.frombuffer(out.getvalue(), dtype="u1")


def bake_atlas():
    fn = atlas_baker()
    rows = []
    broad = []
    for tag, items in list(OBJECTS.items())[:3]:
        tex = texture(tag)
        for name in items:
            print("Baking canopy", name, flush=True)
            mesh = source_mesh(tag, name)
            rows.append(crop_bake(fn, mesh, tex))
            if tag != "fir_tree_01":
                broad.append((compact(mesh, 42700, 8300, 419), tex))
    for i in range(5, 8):
        proto, tex = broad[i % 2]
        rows.append(crop_bake(fn, thicket(proto, i), tex))
    diff, normal = [np.vstack(a) for a in zip(*rows)]
    return {"krLeafAtlas": as_webp(diff, 89), "krLeafShape": as_webp(normal, 80)}


def wood_mesh(mesh, budget):
    """Cluster stem vertices, preserving fork topology and bark continuity."""
    pos, norm, ao, idx, _, leaf = mesh
    ids, tri = np.unique(idx[~leaf].ravel(), return_inverse=True)
    tri = tri.reshape(-1, 3)
    if not len(ids):
        return np.empty((0, 9), "f"), np.empty((0, 3), "i")
    pts = pos[ids]
    # Never weld separate branches that happen to cross the same grid
    # cell. The source contains thousands of disconnected fine twigs.
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components

    edges = coo_matrix(
        (np.ones(tri.size, "u1"), (tri.ravel(), tri[:, [1, 2, 0]].ravel())), (len(ids), len(ids))
    )
    _, branches = connected_components(edges, directed=False)
    a, b, c = pts[tri].transpose(1, 0, 2)
    area = np.linalg.norm(np.cross(b - a, c - a), axis=1)
    surface = np.bincount(branches[tri[:, 0]], area)
    keep = np.zeros(len(surface), bool)
    keep[surface.argsort()[::-1][: max(18, budget // 31)]] = True
    tri = tri[keep[branches[tri[:, 0]]]]
    # Retain more detail across a stem than along it.
    q = pts * [1.0, 0.61, 1.0]
    lo, hi = 0.0009, 0.024
    for _ in range(9):
        step = (lo + hi) / 2
        key = (np.rint(q / step).astype("int64") @ [1, 8192, 8192**2]) + branches.astype("int64") * 8192**3
        _, lookup = np.unique(key, return_inverse=True)
        faces = lookup[tri]
        a, b, c = faces.T
        faces = faces[(a != b) & (b != c) & (a != c)]
        if len(faces) > budget:
            lo = step
        else:
            hi = step
    totals = np.bincount(lookup)

    def mean(values):
        return np.column_stack([np.bincount(lookup, weights=x) / totals for x in values.T])

    v = mean(pts)
    n = normalize(mean(norm[ids]))
    u = 0.5 + np.arctan2(v[:, 2], v[:, 0]) / (2 * np.pi)
    rgb = mean(ao[ids, None])[:, 0]
    used, retained = np.unique(faces.ravel(), return_inverse=True)
    return np.c_[v, n, u, v[:, 1], rgb][used], retained.reshape(-1, 3)


def islands(mesh):
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components

    pos, _, ao, idx, _, leaf = mesh
    faces = idx[leaf]
    size = len(pos)
    edges = coo_matrix(
        (np.ones(faces.size, "u1"), (faces.ravel(), faces[:, [1, 2, 0]].ravel())), (size, size)
    )
    _, labels = connected_components(edges, directed=False)
    col = labels[faces[:, 0]]
    _, key = np.unique(col, return_inverse=True)
    key = key.ravel()
    a, b, c = pos[faces].transpose(1, 0, 2)
    area = np.linalg.norm(np.cross(b - a, c - a), axis=1)
    centre = (a + b + c) / 3.0
    weights = np.bincount(key, weights=area)
    centres = np.column_stack(
        [np.bincount(key, weights=v * area) / np.maximum(weights, 1e-10) for v in centre.T]
    )
    cover = np.bincount(key, weights=ao[faces[:, 0]]) / np.maximum(1, np.bincount(key))
    return key, weights, centres, cover


def leaves_mesh(mesh, clusters, budget, rng, max_width=4.1):
    """Select whole leaf islands only. No disconnected half leaves or UV cuts."""
    pos, norm, ao, index, tex, leaf = mesh
    faces = index[leaf]
    uv = tex[leaf]
    key, weights, centres, cover = clusters
    target = budget / max(1, len(faces))
    factor = np.ones(len(weights))
    if target < 0.985:
        # Large, outer leaves carry most of the silhouette; retain them first.
        importance = np.clip((weights / np.maximum(1.0e-8, np.median(weights))) ** 0.4, 0.16, 3.4) * (
            0.56 + 0.69 * cover
        )
        priority = rng.random(len(weights)) / importance
        threshold = np.partition(priority[key], budget - 1)[budget - 1]
        accept = priority <= threshold
        chosen = accept[key]
        factor = np.minimum(max_width, (np.maximum(0.01, np.minimum(1.0, threshold * importance))) ** -0.445)
        faces = faces[chosen]
        uv = uv[chosen]
        key = key[chosen]
    # Deduplicate leaf corners, retaining every UV island seam.
    packed = np.rint(uv.reshape(-1, 2) * 16383).astype("int64")
    keys = faces.ravel().astype("int64") * 16384**2 + packed @ [1, 16384]
    _, ix, lookup = np.unique(keys, return_index=True, return_inverse=True)
    at = faces.ravel()[ix]
    k = key[ix // 3]
    xyz = centres[k] + (pos[at] - centres[k]) * factor[k, None]
    return np.c_[xyz, norm[at], uv.reshape(-1, 2)[ix], ao[at]], lookup.reshape(-1, 3)


def sprays():
    """A branch comprises a rachis, side stems and actual scanned leaf masks."""
    import cv2

    leaf = texture("island_tree_02")
    _, labels, stats, _ = cv2.connectedComponentsWithStats((leaf[:, :, 3] > 138).astype("u1"))
    samples = []
    for k, (x, y, w, h, count) in enumerate(stats):
        if k and 24500 < count < 49000:
            sample = leaf[y : y + h, x : x + w].copy()
            sample[:, :, 3][labels[y : y + h, x : x + w] != k] = 0
            samples.append(sample)
    rng = np.random.default_rng(7753)
    size = 384
    out = np.zeros((size * 4, size * 4, 4), "u1")
    for i in range(16):
        tile = np.zeros((size, size, 4), "u1")
        bend = rng.uniform(-0.105, 0.105)

        def stem(t, bend=bend):
            return np.array([0.5 + bend * np.sin(2.3 * t), 0.967 - 0.78 * t])

        limbs = []
        for t in np.linspace(0.02, 0.94, 13):
            cv2.line(
                tile,
                tuple(np.rint(stem(t) * size).astype(int)),
                tuple(np.rint(stem(t + 0.07) * size).astype(int)),
                (99, 93, 51, 255),
                max(1, int(5 - 3 * t)),
                cv2.LINE_AA,
            )
        for row, t in enumerate(np.linspace(0.13, 0.91, 7)):
            for sign in (-1, 1):
                t1 = t + rng.uniform(-0.046, 0.046)
                origin = stem(t1)
                delta = np.array([sign * (0.106 + 0.091 * np.sin(np.pi * t1)), rng.uniform(-0.12, -0.024)])
                cv2.line(
                    tile,
                    tuple(np.rint(origin * size).astype(int)),
                    tuple(np.rint((origin + delta) * size).astype(int)),
                    (105, 100, 49, 255),
                    2,
                    cv2.LINE_AA,
                )
                steps = (0.41, 0.95) if row < 6 else (0.62,)
                for j, step in enumerate(steps):
                    az = sign * (rng.uniform(0.22, 0.94) if not j else rng.uniform(1.05, 1.88))
                    length = rng.uniform(0.129, 0.228) * (1.0 - 0.21 * t1)
                    limbs.append((origin + delta * step, az, length, step))
        limbs.append((stem(0.985), 0.1, 0.143, 1.0))
        for start, a, h, edge in limbs:
            sample = samples[rng.integers(len(samples))]
            width = h * rng.uniform(0.43, 0.81)
            X = width * np.array([np.cos(a), np.sin(a)])
            Y = h * np.array([np.sin(a), -np.cos(a)])
            dest = np.array([start - X * 0.5, start + X * 0.5, start - X * 0.5 + Y], "f") * size
            sh, sw = sample.shape[:2]
            transform = cv2.getAffineTransform(np.array([[0, sh], [sw, sh], [0, 0]], "f"), dest)
            pix = cv2.warpAffine(sample, transform, (size, size))
            sel = pix[:, :, 3] > 90
            tint = rng.uniform(0.81, 1.16) * (0.83 + 0.16 * edge)
            tile[sel, :3] = np.clip(pix[sel, :3] * [1.03, 1.1, 1.21] * tint, 0, 255)
            tile[sel, 3] = 255
        r, c = divmod(i, 4)
        out[r * size : (r + 1) * size, c * size : (c + 1) * size] = tile
    return out


def boughs(mesh, count, rng):
    """Leaf clusters grow from real branch tips, with irregular curvature and roll."""
    from scipy.spatial import cKDTree

    pos, norm, ao, index, _, mask = mesh
    leaves = index[mask]
    a, b, c = pos[leaves].transpose(1, 0, 2)
    area = np.linalg.norm(np.cross(b - a, c - a), axis=1) * 0.5
    # Weight the exposed tips without emptying the inner crown.
    weights = area * (0.42 + 0.58 * ao[leaves[:, 0]])
    weights = weights.astype("d") / weights.sum(dtype="d")
    chosen = rng.choice(len(leaves), min(len(leaves), count), p=weights, replace=False)
    n = len(chosen)
    cent = (a[chosen] + b[chosen] + c[chosen]) / 3
    up = norm[leaves[chosen, 0]]
    limbs = pos[np.unique(index[~mask])]
    _, i = cKDTree(limbs).query(cent)
    forward = normalize(cent - limbs[i] + rng.normal(0, 0.004, (n, 3)))
    side = normalize(np.cross(up, forward) + rng.normal(0, 0.18, (n, 3)))
    geo = normalize(np.cross(forward, side))
    geo[np.sum(geo * up, axis=1) < 0] *= -1
    normal = normalize(0.42 * geo + 0.69 * up)
    span = np.sqrt(np.clip(area.sum(), 1.75, 4.0) / (n * 0.245))
    width = span * rng.uniform(0.77, 1.12, (n, 1))
    axis = forward * width * rng.uniform(0.84, 1.23, (n, 1))
    skew = side * width
    p = []
    normals = []
    uv = []
    tile = rng.integers(0, 4, (n, 2))
    for t in (0.0, 0.5, 1.0):
        for s in (-0.5, 0.5):
            p.append(cent + (t - 0.54) * axis + s * skew + geo * (0.18 - (t - 0.48) ** 2) * width * 0.32)
            normals.append(normalize(normal + 0.43 * s * side + forward * (t - 0.52) * 0.52))
            uv.append((tile + [0.5 + s * 0.988, 0.006 + 0.988 * t]) * 0.25)
    p = np.stack(p, axis=1).reshape(-1, 3)
    normal = np.stack(normals, axis=1).reshape(-1, 3)
    uv = np.stack(uv, axis=1).reshape(-1, 2)
    ambient = ao[leaves[chosen, 0]] * rng.uniform(0.88, 1.21, n)
    faces = np.arange(n)[:, None, None] * 6 + np.array([[0, 1, 2], [1, 3, 2], [2, 3, 4], [3, 5, 4]])[None]
    return np.c_[p, normal, uv, np.repeat(ambient, 6)], faces.reshape(-1, 3)


def twigs(stem, stemfaces, boughs):
    """Close visible gaps between retained wooden forks and outermost sprays."""
    from scipy.spatial import cKDTree

    base = (boughs[0::6, :3] + boughs[1::6, :3]) * 0.5
    dist, key = cKDTree(stem[:, :3]).query(base)
    keep = np.flatnonzero(dist > 0.031)
    if not len(keep):
        return stem, stemfaces
    root = stem[key[keep], :3]
    tip = base[keep]
    vector = normalize(tip - root)
    side = normalize(np.cross(vector, [0.278, 0.615, 0.738]))
    across = np.cross(vector, side)
    radius = np.clip(dist[keep] * 0.011, 0.00065, 0.0016)[:, None]
    n = normalize(side * 0.7 + across * 0.7)
    groups = []
    for point in (
        root - side * radius,
        root + side * radius,
        root - across * radius,
        root + across * radius,
        tip,
    ):
        groups.append(np.c_[point, n, point[:, 0], point[:, 1], np.full(len(keep), 0.815)])
    vertices = np.stack(groups, axis=1).reshape(-1, 9)
    faces = len(stem) + np.arange(len(keep))[:, None, None] * 5 + np.array([[0, 1, 4], [2, 3, 4]])[None]
    return np.vstack((stem, vertices)), np.vstack((stemfaces, faces.reshape(-1, 3)))


def compact(mesh, budget, trunk, seed, sprays_count=0):
    rng = np.random.default_rng(seed)
    stem, stemfaces = wood_mesh(mesh, trunk)
    if sprays_count:
        leaves, faces = boughs(mesh, sprays_count, rng)
        stem, stemfaces = twigs(stem, stemfaces, leaves)
    else:
        leaves, faces = leaves_mesh(mesh, islands(mesh), budget, rng)
    return np.vstack((stem, leaves)), np.vstack((stemfaces, faces + len(stem))), len(stemfaces)


def thicket(source, seed):
    """Regrowth stems from the same broadleaf geometry, branching low and wide."""
    v, idx, split = source
    rng = np.random.default_rng(seed)
    parts = []
    for i in range(3):
        t = i * 2.094 + seed * 0.054
        yaw = np.array([[np.cos(t), 0, -np.sin(t)], [0, 1, 0], [np.sin(t), 0, np.cos(t)]])
        p = v[:, :3].copy()
        p[:, 1] = np.maximum(-0.031, (p[:, 1] - 0.35) / 0.65)
        p[:, ::2] *= 0.69
        p[:, 0] += 0.162 * p[:, 1]
        p[:, 1] *= 1.0 if i == 0 else rng.uniform(0.69, 0.87)
        keep = p[idx, 1].max(1) > -0.03
        parts.append(
            (
                p @ yaw,
                v[:, 3:6] @ yaw,
                v[:, 8],
                idx[keep] + len(v) * i,
                v[idx[keep], 6:8],
                np.flatnonzero(keep) >= split,
            )
        )
    p, n, ao, index, uv, mask = (np.concatenate(group) for group in zip(*parts))
    p[:, ::2] /= np.ptp(p[:, ::2], axis=0).mean()
    return p.astype("f"), n.astype("f"), ao.astype("f"), index, uv, mask


def pack_meshes():
    from PIL import Image

    bark = LIB / "tree_small_02" / "textures" / "tree_small_02_branch_diff_1k.png"
    trunk = np.asarray(Image.open(bark).convert("RGB")).astype("f")
    rgb = {
        "krLeafSprays": as_webp(sprays(), 92),
        "krTrunkSkin": as_webp(np.clip(trunk * [0.82, 0.85, 0.86], 0, 255).astype("u1"), 90),
    }
    meshes = []
    prototypes = []
    # Hero mesh and a second, shorter branch budget beyond the first few rows.
    params = [
        (58900, 12600, 6620, 2010),
        (49300, 11300, 6120, 1760),
        (40000, 7200, 5800, 950),
        (22000, 6700, 4680, 900),
        (7600, 6000, 4000, 880),
    ]
    for group, (tag, names) in enumerate(OBJECTS.items()):
        if group >= 2:
            rgb[f"krBranch{group}"] = as_webp(texture(tag), 91)
        for name in names:
            source = source_mesh(tag, name)
            row = len(meshes)
            if row < 5:
                a, b, c, d = params[row]
                high = compact(source, a, b, 392 + row, 7500 if row < 2 else 0)
                medium = compact(source, c, d, 392 + row, 1680 if row < 2 else 0)
                if row < 2:
                    prototypes.append(compact(source, 42700, 8300, 419))
            elif row < 8:
                source = thicket(prototypes[row % 2], row)
                high = compact(source, 7410, 1050, 449 + row, 1500)
                medium = compact(source, 1240, 290, 449 + row, 324)
            else:
                high = compact(source, 1000, 0, 899 + row)
                medium = None
            meshes.append((high, medium))
    shrub = source_mesh("shrub_03", "shrub_03_b_LOD1")
    meshes.append((compact(shrub, 1620, 0, 319), None))
    desc = []
    points = []
    faces = []
    for row, levels in enumerate(meshes):
        for level, item in enumerate(levels):
            if not item:
                continue
            attrs, tri, wood = item
            scale = np.array([20000] * 3 + [127] * 3 + [16383] * 2 + [250])
            buf = np.rint(attrs * scale)
            if not np.isfinite(buf).all() or np.abs(buf).max() > 32767:
                raise ValueError((row, level, buf.shape, buf.min(), buf.max()))
            points.append(buf.astype("<i2"))
            faces.append(tri.astype("<u4"))
            desc.append((row, level, len(buf), len(tri), wood))
            print("Forest geometry", desc[-1], flush=True)
    return dict(
        krTreeMeshes=np.asarray(desc, dtype="<u4").ravel(),
        krTreeVertices=np.vstack(points).ravel(),
        krTreeFaces=np.vstack(faces).ravel(),
        **rgb,
    )


def fingerprint():
    import hashlib

    digest = hashlib.sha256()
    paths = [Path(__file__), Path(__file__).with_name("canopy_bake.cpp")]
    for tag in OBJECTS:
        paths.append(LIB / tag / (tag + ".blend"))
        paths.extend(sorted((LIB / tag / "textures").glob("*_diff_1k.*")))
        paths.extend(sorted((LIB / tag / "textures").glob("*_alpha_1k.*")))
    for path in paths:
        digest.update(path.name.encode())
        with path.open("rb") as f:
            for chunk in iter(lambda fp=f: fp.read(1024 * 1024), b""):
                digest.update(chunk)
    return np.frombuffer(digest.digest(), dtype="u1")


def load_photo(rebuild=False):
    from tempfile import NamedTemporaryFile

    stamp = fingerprint()
    out = CACHE / "pack.npz"
    if not rebuild and out.exists():
        with np.load(out, allow_pickle=False) as data:
            if np.array_equal(data["digest"], stamp):
                return {k: data[k] for k in data.files if k != "digest"}
    CACHE.mkdir(parents=True, exist_ok=True)
    blender("--extract")
    assets = {**pack_meshes(), **bake_atlas()}
    with NamedTemporaryFile(dir=CACHE, suffix=".npz", delete=False) as f:
        np.savez(f, digest=stamp, **assets)
    Path(f.name).replace(out)
    return assets


if __name__ == "__main__":
    if "--extract" in sys.argv:
        extract()
    else:
        load_photo(rebuild="--rebuild" in sys.argv)
