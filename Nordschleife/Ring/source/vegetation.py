"""Infer crown positions from the 1 m canopy-height model in native metric coordinates."""

import cv2
import numpy as np
from scipy.spatial import cKDTree

from ring_survey import LOW, NX, NY, WORK, log, path_distance, sample


def sat(x):
    return np.clip(x, 0, 1)


def meadow(survey, terrain):
    v, d = terrain["v"], terrain["distance"]
    xy = v[:, :2]
    canopy = survey.cover(xy)
    enclosed = np.zeros(len(v), "f")
    # Secondary samples retain the natural feathering between meadow and wood.
    for offset in ((0, 0), (2, 0.7), (-0.7, 2), (-2, -0.7), (0.7, -2)):
        enclosed += sat((survey.cover(xy + offset) - 0.85) / 5.5) * 0.2
    forest = sat(0.24 * sat((canopy - 1) / 4) + enclosed * 1.11)
    rgb = survey.rgb(xy)
    missing = np.max(rgb, axis=1) < 8
    rgb[missing] = [87, 103, 72]
    r, g, b = rgb.T
    # Ratios suppress the orthophoto's own sun direction.
    bright = sat((g - 48) / 108)
    green = (g - r * 0.54 - b * 0.46) / np.maximum(34, g)
    hard = sat((0.074 - green) / 0.055) * sat((g - 55) / 48) * (1 - forest)
    if survey.buildings is not None:
        hard = np.maximum(hard, sat(sample(survey.buildings, xy) * 2.1))
    dry = sat(0.49 + (r - g) * 0.016 + (g - 108) * 0.004)
    tone = np.c_[73 + 26 * dry, 88 + 7 * dry, 48 + 9 * dry]
    tone *= np.clip(0.79 + 0.37 * bright, 0.7, 1.11)[:, None]
    tone = tone * (1 - forest[:, None]) + forest[:, None] * [51, 66, 43]
    stone = np.clip((r + g + b) * 0.21, 49, 120)
    tone = tone * (1 - hard[:, None]) + hard[:, None] * stone[:, None] * [1.03, 1.0, 0.925]
    turf = (1.0 - hard) ** 2 * (1.0 - 0.82 * forest) * (0.57 + 0.43 * sat((green + 0.04) * 5))
    # Boundary colour and slope are continuous with the road's outer strip.
    transition = sat((d - 0.20) / 1.87)
    transition = transition * transition * (3 - 2 * transition)
    paint = np.c_[transition, forest, hard, turf]
    terrain["paint"] = np.rint(paint * 255).clip(0, 255).astype("u1")
    terrain["tint"] = np.rint(tone).clip(0, 255).astype("u1")


def heights(terrain, xy):
    """Exact barycentric height on each exported triangle, including coarse hills."""
    v = terrain["v"]
    f = terrain["f"]
    centres = v[f, :2].mean(axis=1)
    lookup = cKDTree(centres)
    z = np.full(len(xy), np.nan, "f")
    for num in (9, 48, 320):
        rest = np.flatnonzero(~np.isfinite(z))
        if not len(rest):
            break
        for k in range(0, len(rest), max(64, 95000 // num)):
            which = rest[k : k + max(64, 95000 // num)]
            target = xy[which].astype("d")
            tri = f[lookup.query(target, k=num, workers=2)[1]]
            a = v[tri[:, :, 0]].astype("d")
            b = v[tri[:, :, 1]] - a
            c = v[tri[:, :, 2]] - a
            delta = target[:, None] - a[:, :, :2]
            den = b[:, :, 0] * c[:, :, 1] - c[:, :, 0] * b[:, :, 1]
            u = (delta[:, :, 0] * c[:, :, 1] - c[:, :, 0] * delta[:, :, 1]) / den
            w = (b[:, :, 0] * delta[:, :, 1] - delta[:, :, 0] * b[:, :, 1]) / den
            fits = (u >= -1.0e-6) & (w >= -1.0e-6) & (u + w <= 1.000001)
            rows = np.nonzero(fits.any(axis=1))[0]
            at = (rows, np.argmax(fits[rows], axis=1))
            z[which[rows]] = a[at][:, 2] + u[at] * b[at][:, 2] + w[at] * c[at][:, 2]
    return z


def maxima(survey, distance):
    """Find peak trees and interstitial stems in neighbouring 1 km blocks."""
    rng = np.random.default_rng(32356)
    parts = []
    for x0 in range(0, NX, 1000):
        for y0 in range(0, NY, 1000):
            block = distance[y0 // 2 : (y0 + 1000) // 2, x0 // 2 : (x0 + 1000) // 2]
            if block.min() > 850:
                continue
            x, y = max(0, x0 - 12), max(0, y0 - 12)
            H = survey.top[y : y0 + 1012, x : x0 + 1012].astype("f") * 0.2
            filtered = cv2.GaussianBlur(H, (9, 9), 1.01)
            rough = cv2.boxFilter(H * H, -1, (7, 7)) - cv2.boxFilter(H, -1, (7, 7)) ** 2
            ground = H[y0 - y : y0 - y + 1000, x0 - x : x0 - x + 1000]
            peak = filtered == cv2.dilate(filtered, np.ones((5, 5), "u1"))
            peak &= (H > 4.8) & (filtered > 3.25) & (rough > 0.38)
            candidates = np.argwhere(peak[y0 - y : y0 - y + 1000, x0 - x : x0 - x + 1000])
            if len(candidates):
                yy, xx = candidates.T
                d = block[yy // 2, xx // 2]
                rate = np.select(
                    [d < 102, d < 174, d < 260, d < 440, d < 670, d < 820],
                    [1.0, 0.87, 0.63, 0.31, 0.107, 0.057],
                    default=0.0,
                )
                take = rng.random(len(d)) < rate
                px = LOW + [x0, y0] + 0.5 + candidates[take, ::-1]
                parts.append(np.c_[px, np.zeros(len(px))])
            # Fill canopy gaps and create an understory only near the road.
            for mode, meters, reach in ((1, 5.1, 87), (2, 2.02, 33), (3, 1.83, 16)):
                if block.min() > reach:
                    continue
                gy, gx = np.where(block < reach)
                count = int(len(gy) * 4 / (meters * meters))
                ids = rng.integers(0, len(gy), count)
                pts = np.c_[gx[ids], gy[ids]] * 2 + rng.random((count, 2)) * 2
                xx, yy = np.floor(pts).astype("i").T
                z = ground[yy, xx]
                nearby = filtered[yy + y0 - y, xx + x0 - x]
                # An isolated strip of low returns on an open cut slope
                # usually belongs to the catch fence, not a row of bushes.
                vicinity = cv2.boxFilter((H > 5.0).astype("f"), -1, (19, 19))[yy + y0 - y, xx + x0 - x]
                if mode == 1:
                    take = (z > 8) & (nearby > 7)
                elif mode == 2:
                    take = (
                        ((z > 0.75) & (z < 6.8) & (nearby > 1.08))
                        | ((nearby > 1.3) & (rng.random(count) < 0.42))
                    ) & ((vicinity > 0.083) | (nearby > 2.72))
                else:
                    take = (nearby > 0.47) & (vicinity > 0.105) & (rng.random(count) < 0.57)
                p = pts[take] + [x0, y0] + LOW
                parts.append(np.c_[p, np.full(len(p), mode)])
    return np.vstack(parts)


def woodland(survey, terrain, margin, road):
    rng = np.random.default_rng(142733)
    distance = path_distance(road[:, 61, :2])
    root = maxima(survey, distance)
    p = np.round(root[:, :2] * 8) / 8
    kind = root[:, 2]
    if survey.buildings is not None:
        free = sample(survey.buildings, p) < 0.03
        p, kind = p[free], kind[free]
    # Never put a crown root inside the ribbon, including the tight return.
    rough = margin.index.query(p, workers=3)[0]
    allowed = np.ones(len(p), bool)
    close = rough < 24
    allowed[close] = ~margin.contains(p[close])
    p, kind = p[allowed], kind[allowed]
    # Reject a second stem within the same local crown. Fine and coarse
    # models share the one root; no density changes at sector boundaries.
    selected = np.ones(len(p), bool)
    for k, spacing in enumerate((3.0, 2.95, 1.32, 0.92)):
        idx = np.flatnonzero(kind == k)
        if len(idx):
            pairs = cKDTree(p[idx]).query_pairs(spacing, output_type="ndarray")
            selected[idx[pairs[:, 1]]] = False
    idx = np.flatnonzero(kind == 1)
    selected[idx] &= cKDTree(p[(kind == 0) & selected]).query(p[idx], distance_upper_bound=3.21)[0] > 3.21
    p, kind = p[selected], kind[selected]
    top = survey.cover(p)
    high = kind <= 1
    bush = kind == 2
    fern = kind == 3
    raw = survey.rgb(p)
    raw[np.max(raw, axis=1) < 12] = [77, 91, 70]
    r, g, b = raw.T
    # Exclude bright artificial roofs or parked equipment even when they
    # do not appear in the LoD2 footprint set.
    artificial = (np.minimum(r, b) > 0.97 * g) & (g > 112)
    idx = np.arange(10) * np.pi / 5
    rays = np.c_[np.cos(idx), np.sin(idx)]
    radius = np.clip(top * 0.16, 1.9, 4.1)
    samples = np.column_stack([survey.cover(p + radius[:, None] * direction) for direction in rays])
    upper = np.mean(np.clip(samples / np.maximum(3, top[:, None]), 0, 1), axis=1)
    shade = np.mean(sat((samples - 1.15) / 9.0), axis=1)
    pine = np.where(
        kind == 1,
        rng.random(len(p)) < 0.39,
        rng.random(len(p)) < sat(0.22 + 0.028 * (top - 10) + 0.52 * (0.51 - upper)),
    )
    pine &= high
    heights_m = top.copy()
    heights_m[kind == 1] *= rng.uniform(0.57, 0.91, np.sum(kind == 1))
    heights_m[bush] = np.clip(
        np.where(top[bush] < 4, top[bush], rng.uniform(0.81, 2.47, bush.sum())), 0.71, 3.55
    )
    heights_m[fern] = rng.uniform(0.215, 0.525, np.sum(fern))
    factor = rng.uniform(0.87, 1.19, len(p))
    width = factor * heights_m * np.where(pine, 0.327, 0.473)
    width[bush] = heights_m[bush] * factor[bush] * 1.21
    width[fern] = heights_m[fern] * factor[fern] * 1.52
    width = np.minimum(width, 17.8)
    lo, hi, t, d = margin.near(p)
    gap = np.maximum(0.0, margin.gap[lo] * (1 - t) + margin.gap[hi] * t)
    if margin.rail_index is not None:
        posts = margin.rail_index.query(p, workers=3)[0]
    else:
        posts = d
    # The actual maximum XZ radius of the shared prototypes is bounded
    # independently of the width of the biggest crown.
    freedom = sat((np.minimum(d, posts) - 0.94 * width - 0.81) / (1.39 + 0.18 * width))
    width = np.minimum(width, np.maximum(0.0, np.minimum(d - 0.29, posts - 0.255)) * 1.11)
    okay = (~artificial) & (
        width > np.where(high, np.maximum(1.36, heights_m * 0.145), np.where(bush, 0.56, 0.24))
    )
    okay &= d > np.where(high, 2.08, np.where(bush, 0.72, 0.31))
    # The mown lane-side safety strip contains only low turf. Tall stems
    # there are generally a railing, a fence upright or an access signal.
    okay &= d > np.minimum(9.0, gap) + np.where(fern, 0.10, 0.32)
    okay &= ~bush | (width > 0.66 * heights_m)
    okay &= ~high | (width > np.where(pine, 0.196, 0.255) * heights_m)
    okay &= heights_m > 0.15
    z = heights(terrain, p[okay])
    valid = np.isfinite(z)
    keep = np.flatnonzero(okay)[valid]
    if (~valid).sum() > 3:
        raise ValueError(f"{(~valid).sum()} plants are not supported by terrain triangles")
    n = len(keep)
    x, north = p[keep].T
    role = kind[keep].astype("i")
    ids = np.select([fern[keep], bush[keep], pine[keep]], [16, 12, 8], default=0)
    ids += np.floor(rng.random(n) * np.where(fern[keep], 4, 3)).astype("i")
    azimuth = rng.uniform(-np.pi, np.pi, n)
    rows = np.c_[
        x * 8, z[valid] * 100, -north * 8, width[keep] * 500, heights_m[keep] * 500, azimuth * 10000, ids
    ]
    if not np.isfinite(rows).all() or abs(rows).max() > 32767:
        raise ValueError("Tree table outside coordinate range")
    vec = sat(samples[keep] / np.maximum(2, top[keep, None])) @ rays / len(rays)
    crowns = np.c_[
        (0.59 * upper[keep] + 0.41 * shade[keep]) * 255, 128 + vec * [370, -370], freedom[keep] * 255
    ]
    # Relative ratios avoid multiplying the orthophoto's own shadows twice.
    confidence = sat((g[keep] - 38) / 45.0)
    tint = np.c_[
        (r[keep] / np.maximum(g[keep], 1) - 0.866) * 8,
        (b[keep] / np.maximum(g[keep], 1) - 0.867) * 7.4,
        (g[keep] - 81) / 39.0,
    ]
    tint = 128 + np.clip(tint, -1, 1) * (confidence * 120)[:, None]
    groups = np.floor(x / 48) + 208 * np.floor(-north / 48)
    order = np.argsort(groups, kind="stable")
    log("Growth", n, "instances", np.bincount(role).tolist())
    return {
        "trees": np.rint(rows[order]).astype("<i2"),
        "crowns": np.rint(crowns[order]).clip(0, 255).astype("u1"),
        "chroma": np.rint(tint[order]).clip(0, 255).astype("u1"),
        "offset": d[keep][order].astype("f"),
    }


if __name__ == "__main__":
    from landscape import Margin
    from ring_survey import LAND, WORK, Survey, save_arrays

    with np.load(WORK / "provisional.npz") as r:
        road = {"v": r["v"]}
    grid = Survey(preview=True)
    with np.load(LAND / "draft.npz") as source:
        terrain = dict(source)
    meadow(grid, terrain)
    save_arrays(LAND / "draft-green.npz", **terrain)
    trees = woodland(grid, terrain, Margin(road), road["v"])
    save_arrays(LAND / "draft-forest.npz", **trees)


def mask_services(points, ribbon):
    """The service aprons at T13 and the public entrance are sealed surfaces."""
    v = ribbon["v"]
    station = ribbon.get("q", ribbon["s"])
    # The T13 grandstand extends behind the paved apron. Its triangulated
    # roof is part of the venue layer, not a crown observation.
    use = (station < 98) | (station > 20742)
    seed = v[use, 61, :2]
    index = cKDTree(seed).query(points, distance_upper_bound=45.0, workers=2)[1]
    near = index < len(seed)
    blocked = np.zeros(len(points), bool)
    if np.any(near):
        i = index[near]
        q = station[use][i]
        q = np.where(q > 20742, q - 20832, q)
        side = v[use, -1, :2] - v[use, 0, :2]
        side /= np.linalg.norm(side, axis=1)[:, None]
        x = np.sum((points[near] - seed[i]) * side[i], axis=1)
        blocked[near] = (q >= -74) & (q <= 89) & (x > 15.7) & (x < 41.5)
    aprons = WORK / "structures/aprons.npz"
    if aprons.is_file():
        import shapely

        excluded = blocked.copy()
        with np.load(aprons) as areas:
            for polygon in areas.values():
                shape = shapely.Polygon(polygon[:, :2]).buffer(0.29)
                shapely.prepare(shape)
                ix = np.flatnonzero(
                    (points[:, 0] >= shape.bounds[0])
                    & (points[:, 0] <= shape.bounds[2])
                    & (points[:, 1] >= shape.bounds[1])
                    & (points[:, 1] <= shape.bounds[3])
                )
                excluded[ix] |= shapely.contains_xy(shape, points[ix, 0], points[ix, 1])
        return excluded
    which = (station < 120) | (station > 20620) | ((station > 19100) & (station < 19430))
    axis = v[which, 61, :2]
    j = cKDTree(axis).query(points, distance_upper_bound=32.0, workers=2)[1]
    near = j < len(axis)
    raw = j[near]
    s = station[which][raw]
    s = np.where(s > 20600, s - 20832, s)
    right = v[which, -1, :2] - v[which, 0, :2]
    right /= np.linalg.norm(right, axis=1)[:, None]
    lateral = np.sum((points[near] - axis[raw]) * right[raw], axis=1)
    covered = (-190 <= s) & (s <= 93) & (lateral >= 3.5) & (lateral <= 21.5)
    covered |= (-99 <= s) & (s <= 51) & (lateral >= -27) & (lateral <= -4.8)
    covered |= (19133 <= s) & (s <= 19386) & (lateral >= 4.8) & (lateral <= 20.5)
    result = np.zeros(len(points), bool)
    result[near] = covered
    return result | blocked


def lawn(terrain, ribbon):
    """Common slope-oriented patches for real-time grass and Blender."""
    v = terrain["v"]
    f = terrain["f"]
    d = terrain["distance"]
    paint = terrain["paint"]
    muted = mask_services(v[:, :2], ribbon)
    paint[muted, 3] = 0
    paint[muted, 2] = 255
    selected = np.flatnonzero((d[f].mean(1) < 12) & (paint[f, 3].mean(1) > 36))
    faces = f[selected]
    a, b, c = v[faces].transpose((1, 0, 2)).astype("d")
    normal = np.cross(b - a, c - a)
    area = normal[:, 2] * 0.5
    gradient = -normal[:, :2] / np.maximum(normal[:, 2:3], 1.0e-9)
    centre = (a + b + c) / 3
    distance = d[faces].mean(1)
    # The Karussell clearing retains its original denser, hand-cleared plots.
    delta = centre[:, :2] - [1783.2, 1925.4]
    local = (delta[:, 0] > -54) & (delta[:, 0] < 164) & (delta[:, 1] > -54) & (delta[:, 1] < 158)
    fertility = paint[faces, 3].mean(1) / 255.0
    count = area * fertility * (1.68 * sat((10 - distance) / 5) + 5.87 * sat((3.0 - distance) / 2.5))
    count[local | (np.linalg.norm(gradient, axis=1) > 0.87)] = 0
    rng = np.random.default_rng(8474639)
    i = np.repeat(np.arange(len(count)), np.floor(count + rng.random(len(count))).astype("i"))
    uv = rng.random((len(i), 2))
    flip = np.sum(uv, axis=1) > 1.0
    uv[flip] = 1.0 - uv[flip]
    point = a[i] + (b[i] - a[i]) * uv[:, :1] + (c[i] - a[i]) * uv[:, 1:]
    xy = np.rint(point[:, :2] * 8) / 8
    z = point[:, 2] + np.sum(gradient[i] * (xy - point[:, :2]), axis=1)
    valid = ~mask_services(xy, ribbon)
    # Reject offsets that would allow the widest clumps into the concrete.
    qd = np.sum(d[faces[i]] * np.c_[1 - uv.sum(1), uv], axis=1)
    valid &= qd > 0.094
    x, north = xy.T
    scale = sat((qd - 0.13) / 1.4)
    tall = (rng.random(len(i)) < (0.086 + 0.091 * scale)) & (qd > 0.7)
    w = (0.255 + 0.245 * scale) * rng.uniform(0.78, 1.29, len(i))
    h = (0.055 + 0.063 * scale) * rng.uniform(0.51, 1.26, len(i)) * np.where(tall, 1.61, 1)
    yaw = rng.uniform(-np.pi, np.pi, len(i))
    code = np.where(tall, 21, 20)
    rows = np.c_[x * 8, z * 100, -north * 8, w * 500, h * 500, yaw * 10000, code][valid]
    shade = paint[faces[i], 1].mean(1)
    turf = np.c_[128 + gradient[i] * [150, -150], 128 + (z - np.rint(z * 100) * 0.01) * 2e4, shade][valid]
    assert abs(rows).max() < 32767
    order = np.argsort(np.floor(rows[:, 0] / 80) + 1024 * np.floor(rows[:, 2] / 80), kind="stable")
    log("Grass patches", len(order))
    return {
        "lawn": np.rint(rows[order]).astype("<i2"),
        "turf": np.rint(turf[order]).clip(0, 255).astype("u1"),
    }
