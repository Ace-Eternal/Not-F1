"""Centimetre-scale details. Geometry shared between Cycles and the WebGL renderer.

Returns east/north/up, metres. The existing measured ribbon is never altered.
"""

import numpy as np
from pathlib import Path


def generate(root):
    rng = np.random.default_rng(61355)
    road = dict(np.load(Path(root) / "work" / "pavement.npz"))
    S, V = road["s"], road["v"]

    # A point may be between both a pair of stations and a pair of cross-section
    # vertices. This also preserves the original camber at the block boundaries.
    def at(s, row):
        a, b = np.broadcast_arrays(np.asarray(s), np.asarray(row))
        k = np.clip(np.searchsorted(S, a) - 1, 0, len(S) - 2)
        f = ((a - S[k]) / (S[k + 1] - S[k]))[..., None]
        q = np.floor(b).astype("i").clip(0, V.shape[1] - 2)
        w = (b - q)[..., None]
        return ((1 - w) * V[k, q] + w * V[k, q + 1]) * (1 - f) + (
            (1 - w) * V[k + 1, q] + w * V[k + 1, q + 1]
        ) * f

    # The horizontal and vertical shape of the drainage run is surveyed.
    # Face bevels, chamfered ends and mortar widths below the LiDAR resolution are estimates.
    st = np.linspace(207.15, 339.89, 5200)
    path = at(st, 7.0)
    ar = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    intervals = np.arange(0.0, ar[-1], 1.0)
    if ar[-1] - intervals[-1] < 0.44:
        intervals = intervals[:-1]
    intervals = np.r_[intervals, ar[-1]]
    n = len(intervals) - 1
    l, r = intervals[:-1, None], intervals[1:, None]
    t = np.array([0, 0.005, 0.014, 0.13, 0.31, 0.5, 0.68, 0.87, 0.986, 0.995, 1])
    gap = rng.uniform(0.003, 0.006, (n, 1))
    u = np.interp(l + gap + (r - l - 2 * gap) * t, ar, st)
    cols = np.array([5.005, 5.034, 5.143, 5.6, 6, 6.7, 7, 7.55, 8, 8.6, 9.0, 9.48, 9.88, 10.08, 10.25, 10.34])
    v = at(u[:, :, None], cols)
    # Each block follows the slope and sinks below the substrate at its margins.
    height = np.array(
        [
            -0.003,
            0.0028,
            0.0078,
            0.008,
            0.008,
            0.007,
            0.0065,
            0.006,
            0.005,
            0.005,
            0.005,
            0.005,
            0.005,
            0.004,
            0.002,
            -0.0025,
        ]
    )
    end = np.array([-0.010, -0.0032, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, -0.0032, -0.01])
    z = height[None, None, :] + end[None, :, None] + rng.uniform(-0.00075, 0.00075, (n, 1, 1))
    v[:, :, :, 2] += z + rng.normal(0, 0.00032, z.shape)
    uv = np.stack(np.broadcast_arrays(u[:, :, None], -cols[None, None, :] * 0.079), axis=-1)
    i = np.arange(v[:, :, :, 0].size).reshape(v.shape[:3])[:, :-1, :-1]
    c = len(cols)
    faces = np.stack((i, i + 1, i + 1 + c, i + c), axis=3)
    # Weathering per block, a darker damp band at the bottom.
    dye = rng.uniform(0.83, 1.15, (n, 1, 1, 1)) * np.array([0.96, 0.925, 0.844])[None, None, None, :]
    along = np.r_[0.58, 0.92, np.ones(len(t) - 5), 0.91, 0.55]
    across = np.array([0.61, 0.86, 0.98, 1.0, 1.0, 1.0, 1.0, 0.98, 0.95, 0.89, 0.75, 0.63, 0.52, 0.43, 0.33])
    dye = dye * along[None, :, None, None] * across[None, None, :, None]
    dye *= rng.uniform(0.96, 1.04, (n, len(t) - 1, len(cols) - 1, 1))
    # Loose gravel in the trough and marbles on the unused asphalt above the bowl.
    count = 5800
    fraction = rng.random(count)
    base = rng.uniform(12, 512, count)
    clusters = rng.choice(np.r_[rng.uniform(204, 344, 31), rng.uniform(37, 482, 14)], size=count)
    s = np.clip(np.where(fraction < 0.55, clusters + rng.normal(0, 1.37, count), base), 10.6, 515.0)
    roll = rng.random(count)
    gutter = roll < 0.39
    tyre = (roll > 0.52) & (s > 201) & (s < 349)
    upper = 94 + 13.5 * (1 - rng.random(count) ** 2)
    row = np.where(
        gutter, 10.6 + 1.3 * rng.random(count), np.where(tyre, upper, 111.5 + 9.9 * rng.random(count))
    )
    centres = at(s, row)
    axis = at(s + 0.013, row) - at(s - 0.013, row)
    axis /= np.linalg.norm(axis, axis=1)[:, None]
    lateral = at(s, row + 0.2) - at(s, row - 0.2)
    lateral /= np.linalg.norm(lateral, axis=1)[:, None]
    Z = np.cross(lateral, axis)
    Z /= np.linalg.norm(Z, axis=1)[:, None]
    angle = rng.uniform(-np.pi, np.pi, (count, 1))
    angle[tyre] *= 0.25
    size = (0.002 + 0.014 * rng.random((count, 1)) ** 2.34) * np.where(tyre[:, None], 1.67, 1.0)
    U = (np.cos(angle) * axis + np.sin(angle) * lateral) * size
    w = 1.0 - 0.7 * tyre[:, None]
    B = (-np.sin(angle) * axis + np.cos(angle) * lateral) * size * rng.uniform(0.38, 0.96, (count, 1)) * w
    H = Z * size * rng.uniform(0.25, 0.76, (count, 1)) * w
    pts = np.stack(
        [
            U,
            0.41 * U + 0.9 * B,
            -0.77 * U + 0.65 * B,
            -U - 0.5 * B,
            0.25 * U - B,
            0.16 * U + 0.06 * B + H,
            -H,
        ],
        axis=1,
    )
    # Top polygon and bottom facets, buried half way into the asphalt.
    vert = centres[:, None, :] + pts
    idx = np.arange(count)[:, None, None] * 7
    faces2 = idx + np.array([(j, (j + 1) % 5, 5) for j in range(5)] + [((j + 1) % 5, j, 6) for j in range(5)])
    grey = rng.uniform(0.04, 0.31, (count, 1))
    col = np.where(
        tyre[:, None], rng.uniform(0.007, 0.018, (count, 1)) * [0.99, 1.0, 1.04], grey * [1.0, 0.91, 0.74]
    )
    return dict(
        blocks=v.reshape(-1, 3).astype("f"),
        blockFaces=faces.reshape(-1, 4).astype("uint32"),
        blockUV=uv.reshape(-1, 2).astype("f"),
        blockTint=dye.reshape(-1, 3).astype("f"),
        gravel=vert.reshape(-1, 3).astype("f"),
        gravelFaces=faces2[:, :, ::-1].reshape(-1, 3).astype("uint32"),
        gravelTint=col.astype("f"),
        courseCount=n,
    )


if __name__ == "__main__":
    q = generate(Path(__file__).resolve().parents[1])
    print("Blocks", q["courseCount"], "granules", len(q["gravelTint"]))
    for vs, fs in [("blocks", "blockFaces"), ("gravel", "gravelFaces")]:
        v = q[vs][q[fs]]
        n = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
        print(vs, len(v), float(np.linalg.norm(n, axis=1).min()), (n[:, 2] > 0).mean())
