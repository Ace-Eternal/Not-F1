"""Surface, solar visibility and vegetation for the 20,832 m road.

The terrain uses the exact two outer station strings as constrained edges.
ENU is retained in the common data; only the WebGL payload uses (E, Z, -N).
"""

import json
import os
import sys
from pathlib import Path

import numpy as np
import shapely
import triangle
from scipy.spatial import cKDTree

from ring_survey import (
    LAND,
    LOW,
    NX,
    NY,
    ROOT,
    WORK,
    Survey,
    log,
    path_distance,
    save_arrays,
    stamp,
)


def smooth(lo, hi, x):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def game_xyz(points):
    return np.ascontiguousarray(points[..., [0, 2, 1]] * [1.0, 1.0, -1.0], dtype="<f4").ravel()


class Margin:
    """Project onto the actual, non-uniformly sampled pavement edge segments."""

    def __init__(self, ribbon, rails=None):
        road = ribbon["v"]
        if road.shape[1:] != (123, 3) or not np.allclose(road[0], road[-1]):
            raise ValueError("Expected a closed 123-column road.")
        self.n = len(road) - 1
        self.edge = np.vstack([road[:-1, 0], road[:-1, -1]])
        right = road[:-1, -1, :2] - road[:-1, 0, :2]
        right /= np.linalg.norm(right, axis=1)[:, None]
        self.outside = np.vstack([-right, right])
        edge = self.edge
        self.index = cKDTree(edge[:, :2])
        self.prev = np.roll(np.arange(2 * self.n).reshape(2, -1), 1, axis=1).ravel()
        self.next = np.roll(np.arange(2 * self.n).reshape(2, -1), -1, axis=1).ravel()
        rings = [shapely.Polygon(q[:, :2]) for q in np.split(edge, 2)]
        outer, inner = sorted(rings, key=lambda ring: -ring.area)
        for ring in rings:
            if not shapely.is_valid(ring):
                raise ValueError("The road margin intersects itself: " + shapely.is_valid_reason(ring))
        self.road = shapely.Polygon(outer.exterior, [inner.exterior])
        if not shapely.is_valid(self.road):
            raise ValueError("The road margins cross: " + shapely.is_valid_reason(self.road))
        shapely.prepare(self.road)
        if rails is None:
            self.rails = None
            self.gap = np.zeros(len(edge))
            self.rail_index = None
        else:
            tracks = []
            for name in ("inner", "outer"):
                x = rails[name][:-1, :2]
                z = rails[name + "Base"][:-1]
                tracks.append(np.c_[x, z])
            self.rails = np.vstack(tracks)
            if len(self.rails) != len(edge) or not np.isfinite(self.rails).all():
                raise ValueError("Rail stations do not match road.")
            self.gap = np.sum((self.rails[:, :2] - edge[:, :2]) * self.outside, axis=1)
            self.rail_index = cKDTree(self.rails[:, :2])

    def contains(self, p):
        return shapely.contains_xy(self.road, p[:, 0], p[:, 1])

    def near(self, p):
        i = self.index.query(p, workers=3)[1]
        origin = self.edge[i, :2]

        def project(j):
            v = self.edge[j, :2] - origin
            t = np.clip(np.sum((p - origin) * v, axis=1) / np.maximum(1e-10, np.sum(v * v, axis=1)), 0, 1)
            return np.sum((origin + v * t[:, None] - p) ** 2, axis=1), t

        a, b = self.prev[i], self.next[i]
        da, ta = project(a)
        db, tb = project(b)
        first = da < db
        return i, np.where(first, a, b), np.where(first, ta, tb), np.sqrt(np.minimum(da, db))

    def surface(self, p, survey):
        z = survey.height(p)
        rough = self.index.query(p, distance_upper_bound=36.0, workers=3)[0]
        active = np.isfinite(rough)
        i, j, t, d = self.near(p[active])

        def interp(arr):
            return arr[i] + (arr[j] - arr[i]) * t

        edge = self.edge
        rim = interp(edge[:, 2])
        # Blend the laser road's residual into the surrounding DGM away from
        # the road. At rails the blend starts at the surveyed post base.
        width = np.maximum(0, interp(self.gap))
        if self.rails is not None:
            rails = self.rails
            # Large gaps are genuine clearings (e.g. Karussell). Do not
            # replace their rolling terrain with extended paved crossfall.
            fit = 1.0 - smooth(5.0, 9.0, width)
            rail_z = interp(rails[:, 2])
            cross = np.clip(d / np.maximum(width, 0.04), 0, 1)
            slope = rim + cross * (rail_z - rim)
            blend = fit * smooth(0.04, 0.18, width)
            ref = blend * slope + (1.0 - blend) * rim
            support = width * blend
        else:
            ref = rim
            support = np.zeros_like(d)
        delta = np.maximum(0.0, d - support)
        raw = z[active]
        ramp = np.where(abs(raw - ref) > 2.3, 0.96, 3.5)
        # Exact linear apron wherever the car can move from edge to metal.
        influence = 1.0 - smooth(0.035, ramp, delta)
        z[active] = ref * influence + raw * (1.0 - influence)
        rough[active] = d
        return z, rough


def distributed(distance, rng):
    """Jittered 2–52 m samples with a regular frame well beyond atmospheric visibility."""
    # The input distance image has 2-m pixels. Consecutive intervals on the
    # same lattice avoid piles of vertices along an LOD ring.
    for inc, lower, upper in [
        (1, 4, 17),
        (2, 17, 49),
        (4, 49, 110),
        (7, 110, 225),
        (13, 225, 445),
        (26, 445, 20000),
    ]:
        pad = inc // 2
        block = distance[pad::inc, pad::inc]
        row, col = np.where((block >= lower) & (block < upper))
        xy = LOW + np.c_[col, row] * (2 * inc) + (2 * pad + 1)
        xy += rng.uniform(-0.36, 0.36, xy.shape) * (2 * inc)
        inside = np.all((xy > LOW + 2) & (xy < LOW + [NX - 2, NY - 2]), axis=1)
        yield xy[inside]


def triangulate(survey, ribbon, rails=None):
    rng = np.random.default_rng(532072)
    edge = Margin(ribbon, rails)
    base = edge.edge
    n = len(base)
    terrain = [base]
    distances = [np.zeros(n, "f")]
    breaks = [np.c_[np.arange(n), edge.next]]
    # The perimeter surrounds the whole survey, including the infield.
    corners = (
        LOW + np.array([[0, 0], [NX, 0], [NX, NY], [0, NY]]) + np.array([[1, 1], [-1, 1], [-1, -1], [1, -1]])
    )
    terrain.append(np.c_[corners, survey.height(corners)])
    breaks.append(n + np.array([[0, 1], [1, 2], [2, 3], [3, 0]]))
    distances.append(np.full(4, 500.0, "f"))
    if edge.rails is not None:
        # Retain individual post-base samples as vertices, even through gate
        # openings where the metal meshes may use a separate detail model.
        inside = (edge.gap > 0.045) & ~edge.contains(edge.rails[:, :2])
        d = edge.index.query(edge.rails[:, :2])[0]
        inside &= d > 0.04
        rail = edge.rails[inside]
        _, first = np.unique(np.rint(rail[:, :2] * 1e4).astype("i"), axis=0, return_index=True)
        terrain.append(rail[first])
        distances.append(d[inside][first].astype("f"))

    # Add samples normal to the measured edges. Keep metre-scale detail at
    # the verge while avoiding a concentration at the dense concrete panels.
    spacing = np.cumsum(np.linalg.norm(base - edge.edge[edge.prev], axis=1))
    for offset, pitch in ((0.47, 0.74), (1.23, 1.04), (2.44, 1.27), (3.77, 1.46)):
        keep = np.r_[True, np.diff((spacing / pitch).astype(int)) > 0]
        xy = base[keep, :2] + edge.outside[keep] * (offset + rng.uniform(-0.08, 0.08, keep.sum()))[:, None]
        if edge.rail_index is not None:
            xy = xy[edge.rail_index.query(xy, distance_upper_bound=0.17)[0] > 0.17]
        xy = xy[~edge.contains(xy)]
        z, d = edge.surface(xy, survey)
        valid = d > offset * 0.72
        terrain.append(np.c_[xy[valid], z[valid]])
        distances.append(d[valid].astype("f"))

    distance = path_distance(ribbon["v"][:, 61, :2])
    for xy in distributed(distance, rng):
        margin = edge.index.query(xy, distance_upper_bound=20, workers=3)[0]
        valid = margin > 4.26
        close = valid & (margin < 19.9)
        valid[close] &= ~edge.contains(xy[close])
        if edge.rail_index is not None:
            valid &= edge.rail_index.query(xy, distance_upper_bound=0.28)[0] > 0.28
        xy = xy[valid]
        z, d = edge.surface(xy, survey)
        missing = ~np.isfinite(d)
        d[missing] = edge.index.query(xy[missing], workers=3)[0]
        terrain.append(np.c_[xy, z])
        distances.append(d.astype("f"))
    # Reinsert the original Karussell TIN samples in the measured clearing.
    # Exclude the old road perimeter itself; it is already represented by
    # the two full-loop constraints, including the new joins.
    legacy = ROOT.parent / "Karussell" / "work" / "terrain.npz"
    with np.load(legacy) as original:
        local = original["v"] + [1783.2, 1925.4, 75.0]
    delta = edge.index.query(local[:, :2], distance_upper_bound=47.0)[0]
    mask = (delta > 0.16) & (delta < 47.0) & ~edge.contains(local[:, :2])
    if edge.rail_index is not None:
        mask &= edge.rail_index.query(local[:, :2], distance_upper_bound=0.25)[0] > 0.25
    local = local[mask]
    supplement = edge.near(local[:, :2])[-1]
    terrain.append(local)
    distances.append(supplement.astype("f"))
    vertices = np.vstack(terrain)
    distance = np.concatenate(distances)
    # Quantise before triangulating so the game and Blender see the same
    # floating point edges even several kilometres from the local origin.
    vertices = vertices.astype("f")
    keys = np.unique(vertices[:, :2], axis=0, return_index=True)[1]
    if len(keys) < len(vertices):
        keys = np.sort(keys)
        if not np.array_equal(keys[: n + 4], np.arange(n + 4)):
            raise ValueError("Duplicated road station at the terrain boundary")
        distance = distance[keys]
        vertices = vertices[keys]
    log("Constrained triangulation", len(vertices), "vertices")
    input_ = {
        "vertices": np.ascontiguousarray(vertices[:, :2], dtype=float),
        "segments": np.vstack(breaks).astype("i"),
        "holes": ribbon["v"][:1, 61, :2].copy(),
    }
    tr = triangle.triangulate(input_, "pQz")
    if not np.array_equal(tr["vertices"], input_["vertices"]):
        raise ValueError("Terrain triangulation inserted or shifted boundary vertices")
    f = tr["triangles"].astype("i")
    # Verify both seams, including the last-to-first station pair.
    expected = np.arange(n).astype("int64") * (n + 1) + edge.next
    a, b = f.ravel(), f[:, [1, 2, 0]].ravel()
    close = (a < n) & (b < n)
    a, b = a[close].astype("int64"), b[close].astype("int64")
    pairs = np.r_[a * (n + 1) + b, b * (n + 1) + a]
    assert np.isin(expected, pairs).all(), "A shared terrain edge is missing"
    # Area conservation provides an independent whole-mesh hole check.
    a, b, c = vertices[f, :2].astype("d").transpose(1, 0, 2)
    areas = ((b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1])) * 0.5
    error = abs(areas.sum() - ((NX - 2) * (NY - 2) - edge.road.area))
    if areas.min() <= 0 or error > 1.0:
        raise ValueError(f"Ground overlap: {error:.4f} square metres")
    # Sort by 64 m terrain sector to make frustum-culling cheap.
    centre = (a + b + c) / 3.0
    ids = np.floor((centre - LOW) / 64).astype("i") @ [1, 160]
    order = np.argsort(ids, kind="stable")
    cuts = np.r_[0, np.flatnonzero(np.diff(ids[order])) + 1, len(order)].astype("<u4")
    log(
        "Surface triangles",
        len(f),
        "sectors",
        len(cuts) - 1,
        "seam vertices",
        n,
        "area residual",
        round(error, 5),
    )
    return {"v": vertices, "f": f[order], "distance": distance, "cuts": cuts}


def provisional():
    g = Survey(preview=True)
    with np.load(WORK / "provisional.npz") as src:
        road = {"v": src["v"], "s": src["s"]}
    terrain = triangulate(g, road)
    save_arrays(LAND / "draft.npz", **terrain)


def preserve_clearing(new):
    """The existing Karussell roots have finer laser samples in this locality."""
    import base64
    import gzip

    path = ROOT.parent / "Karussell/game/assets/kar-trees.js"
    source = path.read_bytes()
    table, encoded = json.loads(source[source.index(b"=") + 1 :].strip().rstrip(b";"))
    raw = gzip.decompress(base64.b64decode(encoded))

    def read(key, width):
        dtype, start, size = table[key]
        return np.frombuffer(raw, dtype, count=size, offset=start).reshape(-1, width)

    roots = read("krTrees", 7)
    x = roots[:, 0] * 0.01 + 1783.2
    z = roots[:, 2] * 0.01 - 1925.4
    a = roots.copy()
    a[:, 0] = np.rint(x * 8)
    a[:, 2] = np.rint(z * 8)
    a[:, 1] += 7500
    tx = new["trees"][:, 0] * 0.125 - 1783.2
    ty = -new["trees"][:, 2] * 0.125 - 1925.4
    remain = (tx < -137) | (tx > 177) | (ty < -137) | (ty > 177)
    joined = {
        "trees": np.vstack([new["trees"][remain], a]),
        "crowns": np.vstack([new["crowns"][remain], read("krCrowns", 4)]),
        "chroma": np.vstack([new["chroma"][remain], read("krChroma", 3)]),
        "offset": np.r_[new["offset"][remain], np.zeros(len(a), "f")],
        "old": np.r_[np.zeros(remain.sum(), bool), np.ones(len(a), bool)],
    }
    trees = joined["trees"].astype("i")
    order = np.argsort(trees[:, 0] // 384 + 208 * (trees[:, 2] // 384), kind="stable")
    return {k: q[order] for k, q in joined.items()}


def old_joins(plants, margin, ribbon):
    """Exclude short shrubs where the new loop continues beyond the old cut.

    The original Karussell is a finite open strip. Its old plant clearance
    test could not detect either of the two road extensions.
    """
    raw = plants["trees"]
    ids = np.flatnonzero(plants["old"] & (raw[:, 6] >= 12) & (raw[:, 6] < 16))
    points = raw[ids][:, [0, 2]] * [0.125, -0.125]
    a, b, t, d = margin.near(points)
    width = raw[ids, 3] * 0.002
    ks = ribbon.get("ks")
    if ks is None:
        endpoint = (points[:, 0] > 1934.0) & (points[:, 1] > 1991.0)
    else:
        station = ks[a % margin.n]
        endpoint = (station < 10.25) | (station > 515.75)
    gap = margin.gap[a] * (1 - t) + margin.gap[b] * t
    need = margin.contains(points) | (d < width * 0.91 + 0.145) | (d < np.minimum(7.0, gap) + 0.25)
    if margin.rail_index is not None:
        need |= margin.rail_index.query(points)[0] < width * 0.71 + 0.25
    excluded = endpoint & need
    omit = np.zeros(len(raw), bool)
    omit[ids[excluded]] = True
    positions = points[excluded].astype("f")
    log("Retired shrubs at the old open ends", len(positions))
    return {k: q[~omit] for k, q in plants.items()}, positions


def payload(terrain, vegetation):
    arrays = {
        "terrain": game_xyz(terrain["v"]),
        "terrainFaces": terrain["f"].astype("<u4").ravel(),
        "terrainCuts": terrain["cuts"],
        "terrainPaint": terrain["paint"].ravel(),
        "terrainTint": terrain["tint"].ravel(),
        "ringTrees": vegetation["trees"].ravel(),
        "ringCrowns": vegetation["crowns"].ravel(),
        "ringChroma": vegetation["chroma"].ravel(),
        "ringSward": vegetation["lawn"].ravel(),
        "ringSlope": vegetation["turf"].ravel(),
    }
    return {k: np.ascontiguousarray(v) for k, v in arrays.items()}


def data(rebuild=False, preview=None):
    """Prepare or reuse an atomic generation. RING_ROAD and RING_RAILS are optional."""
    import fcntl

    with (LAND / ".build.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        return prepare(rebuild, preview)


def prepare(rebuild=False, preview=None):
    from ring_sun import render
    from ring_survey import complete, files, photo, read_npy, structures
    from vegetation import lawn, mask_services, meadow, woodland

    final = WORK / "ribbon.npz"
    road = Path(os.environ.get("RING_ROAD", WORK / "provisional.npz" if preview else final))
    if preview is None:
        preview = road.resolve() != final.resolve()
    rails = Path(os.environ.get("RING_RAILS", WORK / "rails.npz"))
    if preview and road.name == "provisional.npz" and not rails.exists():
        rails = WORK / "structures/provisional-rails.npz"
    if not road.is_file():
        raise FileNotFoundError(f"{road} is required. Specify an alternative with RING_ROAD.")
    complete_rgb = all(complete(x) for x in files("dop20"))
    built = all(complete(x) for x in files("geb3dlo"))
    use_rails = rails.is_file()
    if use_rails:
        with np.load(road) as r, np.load(rails) as a:
            use_rails = len(a["inner"]) == len(r["s"])
        if not preview and not use_rails:
            raise ValueError("Rebuild rails for the current ribbon before generating terrain.")
    inputs = [
        road,
        ROOT / "source/manifests/rlp.csv",
        ROOT.parent / "Karussell/work/terrain.npz",
        ROOT.parent / "Karussell/game/assets/kar-trees.js",
        *[
            ROOT / "source" / p
            for p in ("landscape.py", "vegetation.py", "ring_survey.py", "ring_sun.py", "ring_light.cpp")
        ],
    ]
    if use_rails:
        inputs.append(rails)
    if (WORK / "structures/aprons.npz").exists():
        inputs.append(WORK / "structures/aprons.npz")
    coverage = "".join("1" if complete(x) else "0" for x in files("dop20"))
    key = stamp(*inputs) + f"-{int(preview)}-{coverage}-{int(built)}"
    marker = LAND / "landscape.sha256"
    if (
        not rebuild
        and marker.exists()
        and marker.read_text() == key
        and all((LAND / k).exists() for k in ("terrain.npz", "vegetation.npz", "sunlight.png"))
    ):
        with np.load(LAND / "terrain.npz") as t, np.load(LAND / "vegetation.npz") as v:
            return payload(t, v)
    grid = Survey(preview and not (complete_rgb and built))
    if built and grid.buildings is None:
        f = LAND / "built-preview.npy"
        if not f.exists():
            read_npy(f, "u1", (NY, NX), structures)
        grid.buildings = np.load(f, mmap_mode="r")
    if preview and grid.photo is None:
        log("Using available aerial imagery:", coverage.count("1"), "of", len(coverage))
        f = LAND / "ortho-partial.npy"
        marker_rgb = LAND / "ortho-partial.coverage"
        if not f.exists() or not marker_rgb.exists() or marker_rgb.read_text() != coverage:
            read_npy(f, "u1", (NY, NX, 3), lambda out: photo(out, strict=False))
            marker_rgb.write_text(coverage)
        grid.photo = np.load(f, mmap_mode="r")
    with np.load(road) as r:
        ribbon = {"v": r["v"], "s": r["s"], "q": r["q"] if "q" in r else r["s"]}
        if "ks" in r:
            ribbon["ks"] = r["ks"]
    bars = None
    if use_rails:
        with np.load(rails) as r:
            bars = {k: r[k] for k in ("inner", "outer", "innerBase", "outerBase")}
    terrain = triangulate(grid, ribbon, bars)
    meadow(grid, terrain)
    log("Sampling the woodland")
    margin = Margin(ribbon, bars)
    plants = preserve_clearing(woodland(grid, terrain, margin, ribbon["v"]))
    plants, discard = old_joins(plants, margin, ribbon)
    coordinates = plants["trees"][:, [0, 2]] * [0.125, -0.125]
    service = mask_services(coordinates, ribbon)
    plants = {k: arr[~service] for k, arr in plants.items()}
    plants["retired"] = discard
    plants.update(lawn(terrain, ribbon))
    render(grid, ribbon["v"], growth=plants)
    save_arrays(LAND / "terrain.npz", **terrain)
    save_arrays(LAND / "vegetation.npz", **plants)
    note = {
        "source": road.name,
        "rail_bases": bool(use_rails),
        "orthophoto_tiles": coverage.count("1"),
        "orthophoto_expected": len(coverage),
        "vertices": len(terrain["v"]),
        "triangles": len(terrain["f"]),
        "trees_and_shrubs": len(plants["trees"]),
        "grass_patches": len(plants["lawn"]),
        "original_karussell": int(plants["old"].sum()),
        "retired_at_joins": len(discard),
        "seam_vertices": 2 * (len(ribbon["v"]) - 1),
        "illumination": [-3200, -2048, 6528, 5248],
    }
    (LAND / "counts.json").write_text(json.dumps(note, indent=2))
    marker.write_text(key)
    log(note)
    return payload(terrain, plants)


if __name__ == "__main__":
    if "--partial" in sys.argv:
        provisional()
    else:
        data("--rebuild" in sys.argv, True if "--preview" in sys.argv else None)
