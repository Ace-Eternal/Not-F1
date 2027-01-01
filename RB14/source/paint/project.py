"""Measured registration of Silverstone panels; coordinates use the stock three.js car, metres."""

import numpy as np

# side view correspondences (local xyz, published pixel, confidence)
points = {
    "L": [
        (-1, 0.335, -1.775, 706, 1346, 3),
        (-1, 0.335, 1.775, 2062, 1337, 3),
        (0.85, 0.670, -1.775, 687, 1165, 1),
        (-0.899, 0.294, -2.272, 537, 1353, 1),
        (-0.848, 0.269, -2.775, 303, 1364, 0.3),
        (0, 0.117, -2.937, 265, 1404, 0.5),
        (-0.468, 0.920, 2.436, 2294, 1110, 2),
        (-0.475, 0.972, 2.261, 2232, 1085, 1),
        (0, 1.080, 0.992, 1746, 1039, 4),
        (0, 0.920, -0.674, 1100, 1100, 2),
        (0, 1.046, 0.030, 1370, 1054, 3),
        (-0.001, 0.800, 1.74, 2022, 1136, 2),
        (0, 0.711, -1.01, 978, 1184, 2),
        (-0.46, 0.785, -0.61, 1154, 1160, 0.5),
        (-0.265, 0.26, -1.135, 933, 1361, 1),
        (-0.80, 0.55, -0.67, 1090, 1271, 1),
        (-0.61, 0.18, 0.00, 1375, 1400, 1),
    ],
    "R": [
        (1, 0.335, -1.775, 1996, 646, 3),
        (1, 0.335, 1.775, 532, 660, 3),
        (-0.85, 0.670, -1.775, 2100, 454, 1),
        (0.899, 0.294, -2.272, 2189, 665, 1),
        (0.848, 0.269, -2.775, 2420, 673, 0.3),
        (0, 0.117, -2.937, 2638, 696, 0.5),
        (0.468, 0.920, 2.436, 303, 402, 2),
        (0.475, 0.972, 2.261, 380, 380, 1),
        (0, 1.080, 0.992, 961, 315, 4),
        (0, 0.920, -0.674, 1671, 380, 2),
        (0, 1.046, 0.030, 1381, 329, 3),
        (0.001, 0.800, 1.74, 661, 431, 2),
        (0, 0.711, -1.01, 1807, 474, 2),
        (0.46, 0.785, -0.61, 1575, 449, 1),
        (0.265, 0.26, -1.135, 1832, 675, 0.5),
        (0.80, 0.55, -0.67, 1588, 561, 1),
        (0.61, 0.18, 0.00, 1397, 709, 1),
    ],
}


def sidefit(tag):
    a = np.array(points[tag])
    src = np.c_[a[:, :3], np.ones(len(a))]
    dst = a[:, 3:5]
    w = a[:, 5:6]
    return np.linalg.lstsq(src * w, dst * w, rcond=None)[0]


def sideuv(v, tag, correct=True):
    mat = sidefit(tag)
    xy = v @ mat[:3] + mat[3]
    x, y, z = np.moveaxis(v, -1, 0)
    if correct:
        # Splay the upper sill into the nose, preserving each side of the seam.
        k = np.minimum(np.maximum((-0.39 - z) / 0.34, 0), 1) * np.minimum(np.maximum((y - 0.48) / 0.12, 0), 1)
        xy[..., 1] -= np.maximum(0.213 - np.abs(x), 0) * 372 * k
        ycap = np.clip((y - 0.93) * 18, 0, 1) * np.clip((0.32 - z) * 9, 0, 1)
        xy[..., 1] -= np.maximum(0.054 - np.abs(x), 0) * 188 * ycap
    return xy


if __name__ == "__main__":
    from PIL import Image
    from studio import p, render
    from survey import image, work

    for key, (x0, y0, x1, y1) in [("L", (250, 1000, 2350, 1500)), ("R", (300, 250, 2650, 800))]:
        mat = sidefit(key)
        print(key, mat)
        for x, y, z, X, Y, w in points[key]:
            print(x, y, z, np.round(np.array([x, y, z, 1]) @ mat - [X, Y], 1))
        screen = np.c_[sideuv(p, key, False) - [x0, y0], 1000 + (1 if key == "L" else -1) * p[:, 0]]
        proj = render((x1 - x0, y1 - y0), screen, withwheels=True)
        photo = image(key).crop((x0, y0, x1, y1))
        out = Image.new("RGB", (proj.width, proj.height * 2))
        out.paste(photo, (0, 0))
        out.paste(proj, (0, proj.height))
        out.save(work / f"match{key}.png")


def noseuv(v):
    """Unroll top and both cheeks from the centreline, using an optical datum at each nose station."""
    x, y, z = np.moveaxis(v, -1, 0)
    # Nearest transverse surface of the nose at the centreline; fair the ventilation slot around the pitot.
    h = np.interp(
        z,
        [
            -2.73,
            -2.68,
            -2.60,
            -2.52,
            -2.44,
            -2.36,
            -2.28,
            -2.20,
            -2.12,
            -2.04,
            -1.96,
            -1.88,
            -1.80,
            -1.76,
            -1.72,
            -1.68,
            -1.64,
            -1.60,
            -1.56,
            -1.52,
            -1.48,
            -1.44,
            -1.40,
        ],
        [
            0.242,
            0.2595,
            0.2881,
            0.3163,
            0.3454,
            0.3741,
            0.4029,
            0.4317,
            0.4606,
            0.4894,
            0.5181,
            0.5469,
            0.577,
            0.5921,
            0.612,
            0.630,
            0.646,
            0.6565,
            0.6623,
            0.6676,
            0.6717,
            0.6749,
            0.6834,
        ],
    )
    # F image nose stations: heritage badge, AM wings, Mobil 1, Citrix, Pirelli, racing number.
    s = np.interp(
        z,
        [-2.75, -2.645, -2.545, -2.077, -1.987, -1.859, -1.750, -1.54, -1.45, -1.40],
        [1563, 1497, 1435, 1205, 1154, 1096, 1058, 991, 965, 950],
    )
    s = np.where(
        z > -1.85,
        np.interp(
            z,
            [-1.85, -1.79, -1.75, -1.707, -1.669, -1.626, -1.584, -1.56, -1.52, -1.45, -1.4],
            [1093, 1077, 1060, 1035, 1017, 1006, 995, 990, 981, 968, 954],
        ),
        s,
    )
    scale = np.interp(
        z, [-2.72, -2.55, -2.30, -2.03, -1.86, -1.72, -1.54, -1.40], [807, 785, 756, 709, 676, 659, 634, 617]
    )
    mid = np.interp(z, [-2.73, -2.545, -2.1, -1.64, -1.4], [1868, 1870, 1874, 1879, 1882])
    sign = np.sign(x.mean(-1))[:, None] if x.ndim == 2 and x.shape[-1] == 3 else np.sign(x)
    # The centreline underside returns along its own edge.
    fold = np.maximum(0, h - y)
    fold = np.where((np.abs(x) < 0.005) & (fold < 0.034), 0, fold)
    tip = np.minimum(np.clip((z + 1.82) / 0.08, 0, 1), np.clip((-1.45 - z) / 0.075, 0, 1))
    fold = fold * (1.0 - tip * np.clip((0.052 - fold) / 0.031, 0, 1))
    u = mid - scale * (x + sign * fold)
    return np.stack((u, s), -1)
