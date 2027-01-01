"""Metric texture fields for both renders. Keep the surveyed mesh independent of the finishes."""

from pathlib import Path
import json, cv2, numpy as np, rasterio
from rasterio.windows import from_bounds
from scipy.ndimage import gaussian_filter, gaussian_filter1d, maximum_filter
from scipy.spatial import cKDTree
from alignment import pos, project
from daylight import EAST, NORTH, UP

W = Path("work")
rng = np.random.default_rng(428302)
road = dict(np.load(W / "pavement.npz"))
S, D, V, J = [road[k] for k in ("s", "d", "v", "joints")]
clip = lambda a: np.clip(a, 0, 1)


def store(name, arr):
    # Smallest y at the lower left. Textures are data, never colour managed.
    data = np.uint8(clip(arr[::-1]) * 255 + 0.5)
    assert cv2.imwrite(str(W / name), data[:, :, ::-1])
    print(name, data.shape, data.mean((0, 1)).round(2), flush=True)


def smooth(a, b, x):
    t = clip((x - a) / (b - a))
    return t * t * (3.0 - 2.0 * t)


def noise(size, cellx, celly=None):
    h, w = size
    v = rng.standard_normal((max(2, int(h / (celly or cellx))), max(2, int(w / cellx))), dtype="f")
    return cv2.resize(v, (w, h), interpolation=cv2.INTER_CUBIC)


def aerial():
    parts = []
    for name, lo, hi in [("north", 5582000, 5582106), ("south", 5581786, 5582000)]:
        with rasterio.open(W / f"{name}.jp2") as src:
            assert np.allclose(src.res, [0.2, 0.2])
            window = from_bounds(356644, lo, 356964, hi, src.transform)
            parts.append(src.read(window=window, indexes=(1, 2, 3)).transpose(1, 2, 0))
    return np.vstack(parts).astype("f")


def aerial_at(rgb, xy):
    # sample at cell centres, in the same local ETRS89 frame as the LiDAR
    ij = ((xy - [-139.2, 180.6]) * [5, -5] - 0.5).astype("f")
    return cv2.remap(rgb, ij, None, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def mineral():
    # A 2.048 metre physical tile. Random near-Voronoi grains are cut through the
    # binder at different levels. Small pits and grit continue across the tile joins.
    from scipy.ndimage import gaussian_filter as blur

    n = 2048

    def fb(scale):
        raw = blur(rng.standard_normal((n, n), dtype="f"), scale, mode="wrap")
        return raw / max(1.0e-5, raw.std())

    def field(size=14):
        grains = round((n / size) ** 2)
        seeds = rng.random((grains, 2)) * n
        tree = cKDTree(seeds, boxsize=n)
        axes = np.zeros((n, n, 2), "f")
        q = np.zeros((n, n), "i")
        u, v = np.indices((n, n), dtype="f")
        u += 0.54 * fb(2.1) + 0.14 * fb(0.35)
        v += 0.54 * fb(1.8) + 0.14 * fb(0.4)
        for i in range(0, n, 128):
            a = np.s_[i : i + 128]
            dist, idx = tree.query(np.stack([u[a], v[a]], 2), 2, workers=4)
            axes[a] = dist
            q[a] = idx[:, :, 0]
        stone = rng.random(grains, dtype="f")
        azimuth = rng.random(grains, dtype="f") * 6.283
        dr = rng.uniform(0.27, 0.91, grains).astype("f")
        gap = axes[:, :, 1] - axes[:, :, 0]
        # A mix of exposed stone and cement. The majority of the relief is <0.7 mm.
        patch = smooth(0.18, 2.05, gap) * smooth(size * dr[q] + 1.3, size * dr[q] - 0.65, axes[:, :, 0])
        patch *= smooth(0.13, 0.29, stone[q])
        anis = (u - seeds[q, 0]).astype("f") * np.cos(azimuth[q]) + (v - seeds[q, 1]).astype("f") * np.sin(
            azimuth[q]
        )
        anis = np.clip(anis, -size, size) / size
        return patch, stone[q], anis

    patch, l, a = field(12.5)
    fine = fb(0.57)
    sub = fb(1.85)
    large = fb(10)
    holes = smooth(-1.97, -3.02, sub + 0.2 * fine)
    coarse = clip(
        0.48
        + patch * ((l - 0.54) * 0.8 + 0.075 * a)
        + 0.048 * large
        + 0.066 * fine
        + 0.029 * sub
        - 0.31 * holes
    )
    imperfection = clip(0.51 + 0.16 * sub + 0.082 * fine + 0.1 * large - 0.16 * holes)
    cement = clip(0.53 + 0.058 * large + 0.051 * sub + 0.029 * fine - 0.21 * holes + 0.1 * (coarse - 0.5))
    store("mineral.png", np.dstack((coarse, cement, imperfection)))
    relief = patch * (0.39 + 0.21 * a + 0.2 * l) + 0.09 * sub + 0.094 * fine - 0.5 * holes
    dn, dt = [(np.roll(relief, 1, axis=k) - np.roll(relief, -1, axis=k)) * 0.5 for k in (0, 1)]
    # Tangent slopes and scalar roughness. Decode unit Z after filtering.
    store(
        "mineralNR.png",
        np.dstack(
            (0.5 + dt * 0.64, 0.5 + dn * 0.64, clip(0.77 - 0.19 * patch + 0.048 * fine + 0.065 * holes))
        ),
    )


def kerbs(rgb):
    # Red paint is detected by chroma. A locally demodulated phase remains usable
    # across the tree shadows. Short transitions are snapped to the existing rows.
    s = np.arange(10, 516, 0.05)
    result = {}
    for key, side, windows in [("left", -1, [(10, 190.8)]), ("right", 1, [(86.6, 186.0), (357.6, 496.2)])]:
        off = np.interp(s, S, road[key])
        xy = pos(s[:, None], off[:, None] + side * np.linspace(0.21, 0.78, 9))
        col = aerial_at(rgb, xy)
        r, g, b = col.transpose(2, 0, 1)
        sat = np.median((r - 0.56 * g - 0.44 * b) / (r + g + b + 24.0), axis=1)
        red = np.zeros(len(s), bool)
        cov = np.zeros(len(s), bool)
        for a, z in windows:
            mask = (s >= a) & (s <= z)
            r0 = sat[mask]
            high = r0 - gaussian_filter1d(r0, 36)
            angle = np.pi * s[mask] / 2.0
            band = high * np.exp(-1j * angle)
            v = gaussian_filter1d(band.real, 73) + 1j * gaussian_filter1d(band.imag, 73)
            phase = np.unwrap(np.angle(v))
            good = np.flatnonzero(abs(v) > 0.0022)
            if len(good) > 1:
                phase = np.interp(np.arange(len(v)), good, phase[good])
            red[mask] = np.cos(angle + phase) > -0.02
            cov |= mask
        u = (S[:-1] + S[1:]) * 0.5
        result[key + "_paint"] = np.interp(u, s, cov) > 0.5
        result[key + "_red"] = np.interp(u, s, red) > 0.5
        print(key, "painted bands", sum(np.diff((red & cov).astype("i")) > 0), flush=True)
    return result


def reflection():
    # Estimate the gain offset of the two overlapping flight strips on the
    # same patches. An intensity is a material indicator, not RGB reflectance.
    from section import split

    p, _ = split()
    s, d = project(p[:, :2])
    inner, outer = [np.interp(s, S, road[k]) for k in ("ci", "co")]
    valid = (d > inner + 0.16) & (d < outer - 0.16)
    src = np.unique(p[valid & (s > J[0]) & (s < J[-1]), 4])
    count = []
    raw = []
    for a, b in zip(J, J[1:]):
        mask = valid & (s >= a + 0.13) & (s < b - 0.13)
        count.append(int(mask.sum()))
        raw.append([float(np.median(p[mask & (p[:, 4] == k), 5])) for k in src])
    raw = np.asarray(raw)
    offsets = np.median(raw - np.median(raw, axis=1)[:, None], axis=0)
    median = np.median(raw - offsets, axis=1)
    assert np.isfinite(median).all() and min(count) > 20
    value = p[:, 5].copy()
    for name, offset in zip(src, offsets):
        value[p[:, 4] == name] -= offset
    report = {
        "unit": "Raw LAS intensity, not a calibrated albedo",
        "swaths": src.astype(int).tolist(),
        "offsets": offsets.tolist(),
        "plates": [
            dict(
                plate=n + 1,
                start_m=float(J[n]),
                end_m=float(J[n + 1]),
                points=count[n],
                raw_medians=raw[n].tolist(),
                normalized_median=float(m),
            )
            for n, m in enumerate(median)
        ],
    }
    Path("checks/slabs.json").write_text(json.dumps(report, indent=2) + "\n")
    print("LAS plate signature", np.round(median), flush=True)
    return median, s, d, value


def lane():
    median, s, d, ir = reflection()
    # 16 samples/m. Smooth each cross-track band independently of its neighbours.
    h, w = 320, 8096
    t = (np.arange(w, dtype="f")[None, :] + 0.5) / 16 + 10
    x = (np.arange(h, dtype="f")[:, None] + 0.5) / 16 - 8
    i = np.floor((s - 10) * 16).astype(int)
    k = np.floor((d + 8) * 16).astype(int)
    mask = (i >= 0) & (i < w) & (k >= 0) & (k < h)

    def raster(values):
        g = np.zeros((h, w), "f")
        np.add.at(g, (k[mask], i[mask]), values)
        return gaussian_filter(g, (2.35, 5.6))

    illum = raster(ir[mask]) / np.maximum(raster(1.0), 0.0001)
    residual = illum - gaussian_filter(illum, (1.55, 40))
    measured = np.clip(residual, -75, 75) / 75.0
    wobble = noise((h, w), 8, 5)
    streak = noise((h, w), 96, 4)
    macro = noise((h, w), 49, 26)
    l, r, ci, co = [np.interp(t, S, road[a]).astype("f") for a in ("left", "right", "ci", "co")]
    edge = np.minimum(x - l, r - x)
    curve = smooth(201, 208, t) * smooth(349, 341, t)
    lateral = (x - ci) / (co - ci)
    channel = np.minimum(abs(x - ci), abs(x - co))
    shoulder = smooth(0.245, 0.012, channel) * curve
    val = 0.49 + 0.087 * measured + 0.048 * wobble + 0.08 * macro + 0.047 * streak
    # Faint paver overlaps and spray from tyres just outside the white line.
    paver = smooth(0.13, 0.01, abs(x - 0.43 * l - 0.57 * r + 0.016 * wobble))
    val -= 0.039 * paver + 0.032 * shoulder
    fines = 0.65 * smooth(0.8, -0.8, edge + 0.09 * wobble) + 0.21 * shoulder
    fines = clip(fines + 0.115 * wobble + 0.07 * streak + 0.055 * macro - 0.08)
    erosion = clip(0.4 + 0.15 * wobble + 0.115 * macro + 0.090 * streak + 0.13 * smooth(0.36, 0.0, abs(edge)))
    store("lane.png", np.dstack((val, fines, erosion)))
    return median


def land(rgb):
    # Separate bare ground and dried turf on the infield from forest and asphalt.
    # No aerial pixels or baked-in car/tree silhouettes are projected onto the road.
    data = cv2.imread("work/land.png")[::-1, :, ::-1].astype("f") / 255
    forest, soil, dry = data.transpose(2, 0, 1)
    n = len(forest)
    axis = (np.arange(n, dtype="f") + 0.5) * 320 / n - 140
    raw = cv2.resize(rgb[::-1], (n, n), interpolation=cv2.INTER_CUBIC)
    # raster starts 0.8 m east and 0.6 m north of the cropped terrain texture
    raw = np.roll(raw, (6, 8), (0, 1))
    R, G, B = raw.transpose(2, 0, 1)
    green = gaussian_filter(G - 0.5 * (R + B), 4.0)
    lum = gaussian_filter((G + R + B) / 3, 3.7)
    openfloor = smooth(6.0, 18.0, green) * smooth(68, 108, lum)
    clearing = smooth(55, 38, np.hypot(axis[:, None], axis[None, :])) * (1.0 - forest)
    trample = smooth(14.0, 3.0, green) * smooth(76, 119, lum)
    dirt = smooth(135, 177, lum) * smooth(9.0, 1.0, green)
    grain = noise((n, n), 3.5)
    macro = noise((n, n), 37.0)
    dark = clip((1.0 - dry) * 0.32 + openfloor * 0.58 + macro * 0.045 + grain * 0.035)
    # DOP grass indices locate the worn access loop. Keep occasional green
    # islands and old wheel ruts, without burning the tree's shadow into the map.
    newsoil = clip(
        soil * (1 - clearing * 0.73) + clearing * (dirt * 0.88 + 0.38 * trample + 0.08 * macro) + 0.04 * grain
    )
    newsoil = clip(newsoil + 0.074 * trample * clearing)
    # Service tyre ruts visible around the isolated tree on the infield.
    # These are not trackside driving instructions or a second drivable route.
    from scipy.interpolate import CubicSpline

    service = np.asarray(
        [
            [55, 52],
            [42, 40],
            [32, 32],
            [21, 26.2],
            [14, 21],
            [9, 15],
            [7.4, 10.8],
            [9.7, 8.7],
            [13.8, 8.7],
            [20, 12.7],
            [25.5, 17.8],
            [30.5, 23.8],
            [34.5, 30.4],
            [39, 36],
            [47, 44],
            [58, 54],
        ],
        float,
    )
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(service, axis=0), axis=1))]
    centre = CubicSpline(arc, service)
    s = np.arange(0, arc[-1], 0.055)
    tangent = centre(s, 1)
    normal = tangent[:, ::-1] * [1, -1] / np.linalg.norm(tangent, axis=1)[:, None]
    tracks = np.zeros((n, n), "f")
    for shoulder in [-1, 1]:
        path = centre(s) + normal * (shoulder * 0.792 + 0.047 * np.sin(s * 0.98))[:, None]
        cv2.polylines(tracks, [np.rint((path + 140) * 10 - 0.5).astype("i")], False, 1.0, 3)
    tracks = gaussian_filter(tracks, 1.22)
    street = np.zeros_like(tracks)
    cv2.polylines(street, [np.rint((centre(s) + 140) * 10 - 0.5).astype("i")], False, 1.0, 38)
    street = gaussian_filter(street, 4.7)
    newsoil = clip(newsoil * (1.0 - 0.12 * clearing) + street * 0.28 + tracks * 0.28)
    # The tree base stays grassy, just as in the 2023 aerial.
    base = smooth(4.5, 1.4, np.hypot(axis[None, :] - 20.25, axis[:, None] - 21.25))
    newsoil = clip(newsoil - 0.62 * base)
    newsoil *= 1.0 - 0.76 * openfloor * clearing
    tone = clip(
        dry * (0.68 - 0.43 * clearing) + dark * (0.32 + 0.43 * clearing) + 0.038 * grain + 0.023 * macro
    )
    tone = clip(tone + 0.27 * base - 0.16 * tracks)
    store("meadow.png", np.dstack((forest, newsoil, tone)))
    del (
        data,
        soil,
        dry,
        dark,
        green,
        lum,
        openfloor,
        raw,
        newsoil,
        clearing,
        trample,
        dirt,
        macro,
        grain,
        tone,
    )
    # Canopy sky view / far shadow map. Ray height is evaluated in local metres.
    g = np.load(W / "ground.npz")
    trees = np.clip(g["trees"], 0, 44)
    high = gaussian_filter(maximum_filter(trees, 3), 0.82)
    h = cv2.resize(g["H"], (1024, 1024), interpolation=cv2.INTER_LINEAR)
    peak = h + cv2.resize(high, (1024, 1024), interpolation=cv2.INTER_LINEAR)
    sky = np.zeros_like(h)
    y, x = np.indices(h.shape, dtype="f")
    for az in np.arange(16) * np.pi / 8:
        dx, dy = float(np.cos(az) * 3.2), float(np.sin(az) * 3.2)
        maxSlope = np.zeros_like(h)
        for length in (1.5, 3.0, 5.0, 8.0, 11.0, 16.0, 21.0, 27.0, 35.0, 47.0):
            top = cv2.remap(
                peak,
                x + dx * length,
                y + dy * length,
                None,
                cv2.INTER_LINEAR,
                borderMode=cv2.BORDER_REPLICATE,
            )
            maxSlope = np.maximum(maxSlope, (top - h - 0.35) / length)
        sky += 1.0 / (1.0 + maxSlope**2)
    sky = gaussian_filter(sky / 16, 1.65)
    cover = np.zeros_like(h)
    for dist in np.arange(0.5, 47, 0.75):
        test = cv2.remap(
            peak,
            x + float(EAST * 3.2 * dist),
            y + float(NORTH * 3.2 * dist),
            None,
            cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_REPLICATE,
        )
        cover = np.maximum(cover, test - h - UP * dist - 0.45)
    sh = gaussian_filter(smooth(0.5, 5, cover), 1.6)
    # Dim diffuse skylight in proximity to foundations, line posts, and tree roots.
    rails = np.load("work/rails.npz")
    contact = np.zeros((2048, 2048), "f")
    for name in rails:
        pt = np.rint((rails[name][:, :2] + 140) * 6.4 - 0.5).astype("i")
        cv2.polylines(contact, [pt], False, 1.0 if name != "wire" else 0.46, 3)
    for typ in ("spruce", "beech", "secondary", "edge", "scrub"):
        for px, py, z, wid, ht, yaw in np.load(W / "plants.npz")[typ]:
            cv2.circle(
                contact,
                (int((px + 140) * 6.4), int((py + 140) * 6.4)),
                int(max(1, min(11, wid * 1.28))),
                0.8,
                -1,
            )
    ao = 0.62 * gaussian_filter(contact, 1.3) + 0.38 * gaussian_filter(contact, 4.6)
    store("canopy.png", np.dstack((sky, sh, cv2.resize(ao, h.shape, interpolation=cv2.INTER_AREA))))


if __name__ == "__main__":
    import sys

    if not sys.argv[1:] or "tile" in sys.argv:
        mineral()
    if not sys.argv[1:] or "site" in sys.argv:
        rng = np.random.default_rng(87412)
        rgb = aerial()
        signals = kerbs(rgb)
        med = lane()
        np.savez(W / "finish.npz", slabs=med, **signals)
        land(rgb)
