"""Extract pavement edges, concrete limits and crossfall from the laser return intensity and height."""

from ground import *
from scipy.ndimage import gaussian_filter1d as gf
from scipy.interpolate import PchipInterpolator
import cv2

# Along-track guesses for stripe centres interpreted from both DOP20 and intensity strips at 10 m steps.
lft = [
    -3,
    -3.48,
    -3.27,
    -2.9,
    -2.53,
    -2.65,
    -3.08,
    -3.74,
    -4.37,
    -4.67,
    -4.58,
    -4.26,
    -4.22,
    -4.54,
    -5.54,
    -5.34,
    -5.09,
    -4.54,
    -3.56,
    -2.76,
    -3.12,
    -2.62,
    -2.77,
    -2.92,
    -2.82,
    -2.82,
    -3.02,
    -2.92,
    -2.47,
    -2.47,
    -2.57,
    -2.32,
    -1.67,
    -1.62,
    -1.22,
    -1.07,
    -1.37,
    -1.67,
    -1.77,
    -1.17,
    -0.77,
    -0.67,
    -0.77,
    -1.02,
    -1.47,
    -2.02,
    -2.67,
    -2.72,
    -2.37,
    -2.32,
    -3.07,
    -5.0,
]
rgt = [
    5.3,
    4.58,
    4.7,
    5.06,
    5.34,
    5.23,
    4.63,
    4.08,
    3.63,
    3.38,
    3.63,
    3.83,
    3.73,
    3.33,
    3.04,
    3,
    3.58,
    4.13,
    4.48,
    5.08,
    5.61,
    5.8,
    6,
    6.66,
    7.39,
    7.5,
    7.89,
    8.84,
    9.3,
    9.25,
    8.65,
    8.84,
    8.94,
    8.78,
    7.95,
    7.43,
    6.93,
    6.93,
    6.55,
    6.73,
    6.99,
    7.18,
    7.13,
    6.88,
    6.53,
    5.99,
    5.53,
    5.38,
    5.51,
    5.38,
    4.53,
    2.76,
]
# Joints located from reflectance changes. Ambiguous joints interpolated at the local slab pitch.
joints = np.array(
    [
        203.88,
        207.96,
        211.70,
        215.44,
        219.48,
        223.48,
        226.96,
        230.69,
        234.28,
        238.47,
        242.28,
        246.1,
        250.05,
        253.71,
        257.45,
        261.2,
        264.75,
        268.93,
        273.06,
        276.96,
        280.91,
        284.49,
        288.35,
        292.04,
        295.35,
        299.31,
        302.95,
        306.88,
        310.91,
        314.79,
        318.46,
        321.99,
        325.54,
        329.31,
        333.00,
        336.95,
        340.71,
        344.52,
    ]
)


def interp(a, b, s):
    return PchipInterpolator(a, b)(s)


def ribbon(p):
    s, d = project(p[:, :2])
    # 10 cm by 5 cm bins are used only for identifying edges
    mask = (abs(d) < 14) & (s > 0) & (s < L)
    u = (s[mask] * 10).astype(int)
    v = ((d[mask] + 14) * 20).astype(int)

    def rast(q):
        im = np.zeros((5260, 560), np.float32)
        np.add.at(im, (u, v), q)
        return gaussian_filter(im, (5.0, 2.6))

    ir = rast(p[mask, 5]) / np.maximum(rast(1), 1.0e-5)
    return ir


def get_edges(ir, S):
    s = np.arange(5260) * 0.1 + 0.05
    d = np.arange(560) * 0.05 - 13.975

    # Find the nearest stable bright-to-dark and dark-to-bright changes in return strength.
    def refine(seed, sgn, window, stiff, clamp=0.45):
        grad = np.gradient(ir, axis=1) * sgn
        cost = grad - (d[None, :] - seed[:, None]) ** 2 * stiff
        cost[abs(d[None, :] - seed[:, None]) > window] = -1e5
        x = d[np.arange(len(s)) * 0 + np.argmax(cost, axis=1)]
        return gf(seed + np.clip(gf(x - seed, 7), -clamp, clamp), 9)

    a = interp(np.arange(1, 53) * 10, lft, s)
    b = interp(np.arange(1, 53) * 10, rgt, s)
    left = refine(a, -1, 0.68, 29) - 0.04
    right = refine(b, 1, 0.68, 29) + 0.04

    # Inner stripe is visible in DOP even where a bright resurfaced panel touches the asphalt.
    def step(a, b):
        return np.clip((s - a) / (b - a), 0, 1)

    core = step(201, 206) * step(349, 342)
    left = left * (1 - core) + (0.78 * a + 0.22 * left) * core
    edge = refine(a + 4.14, -1, 0.65, 32)
    w = gf(np.clip(edge - left, 3.79, 4.42), 12)
    edge = left + (w * core + 4.1 * (1 - core))
    beam = np.load("work/rails.npz")["outer"]
    st, off = project(beam[:, :2])
    right = np.minimum(right, np.interp(s, st, off) - 0.36)
    # Recover the two boundaries independently. On some bright repairs the paint stripe
    # also produces a return peak. Clamp to the core interval / reject ambiguous samples.
    grad = np.gradient(ir, axis=1)

    def boundary(seed, direction, reach):
        dist = d[None, :] - seed[:, None]
        score = grad * direction - 19 * dist**2
        score[abs(dist) > reach] = -1e5
        idx = np.argmax(score, axis=1)
        good = (s >= 204.82) & (s < 343.78) & (score[np.arange(len(s)), idx] > 18)
        return gf(np.interp(s, s[good], d[idx][good]), 6)

    out = boundary(edge, -1, 0.71)
    inside = boundary(out - 3.07, 1, 0.36)
    width = gf(np.clip(out - inside, 2.93, 3.24), 12)
    use = step(199, 204) * step(349, 344.4)
    co = use * out + (1 - use) * edge
    ci = co - width
    left = np.minimum(left, ci - 0.44)
    return [np.interp(S, s, x) for x in (left, right, ci, co)]


def split():
    p = clouds()
    p = p[p[:, 3] == 2]
    m = cKDTree(spine(np.arange(0, L, 0.25))).query(p[:, :2], distance_upper_bound=14)[0] < 14
    p = p[m]
    holdout = np.random.default_rng(33266).random(len(p)) < 0.12
    return p[~holdout], p[holdout]


def road_heights(s, d, p):
    """Elliptical moving least squares in metric space, with robust refitting."""
    pts = pos(s, d).reshape(-1, 2)
    T = frame(s)[1]
    tree = cKDTree(p[:, :2])
    z = []
    for k in range(0, len(pts), 6000):
        xy = pts[k : k + 6000]
        dis, idx = tree.query(xy, k=112, workers=4)
        re = p[idx, :3].astype(float)
        re[:, :, :2] -= xy[:, None]
        t = T[np.arange(k, k + len(xy)) // d.shape[1], 0]
        u = np.sum(re[:, :, :2] * t[:, None], axis=2)
        v = np.sum(re[:, :, :2] * t[:, None, ::-1] * [1, -1], axis=2)
        # suppress scanline noise without bridging the lateral breaks of slope
        w = np.exp(-0.5 * ((u / 0.60) ** 2 + (v / 0.212) ** 2))
        shape = np.stack((u, v, v * v, np.ones_like(u)), axis=2)
        zz = re[:, :, 2]

        def solve(w):
            aw = shape.transpose(0, 2, 1) * w[:, None, :]
            return np.linalg.solve(aw @ shape + np.diag([1e-8, 1e-8, 0.00065, 1e-10]), aw @ zz[:, :, None])[
                :, :, 0
            ]

        coeff = solve(w)
        e = zz - (shape * coeff[:, None, :]).sum(axis=2)
        zzfit = solve(w / (1 + (e / 0.052) ** 2))[:, -1]
        z.extend(zzfit)
    return np.reshape(z, d.shape)


if __name__ == "__main__":
    p, q = split()
    print("train", len(p), "holdout", len(q), flush=True)
    ir = ribbon(p)
    # Additional rows either side of each real slab joint model its recessed edge.
    extra = (joints[:, None] + [-0.036, -0.009, 0.009, 0.036]).ravel()
    s = np.r_[np.arange(10, 198, 0.24), np.arange(198, 350, 0.14), np.arange(350, 516, 0.24), 516]
    s = np.sort(np.r_[s[cKDTree(extra[:, None]).query(s[:, None])[0] > 0.018], extra])
    l, r, ci, co = get_edges(ir, s)
    right_offset = project(np.load("work/rails.npz")["outer"][:, :2])
    room = np.interp(s, *right_offset) - r
    print(
        "width",
        np.percentile(r - l, [0, 50, 100]),
        "concrete strip offsets",
        np.percentile(ci - l, [0, 50, 100]),
    )
    # Continuous perimeter nodes are shared with the ground triangulation.
    blocks = [
        (l - 1.08, 9, 0),
        (l - 0.23, 3, 1),
        (l - 0.076, 2, 2),
        (l + 0.076, 8, 3),
        (ci, 32, 4),
        (co, 55, 5),
        (r - 0.076, 2, 2),
        (r + 0.076, 2, 1),
        (r + 0.2, 9, 0),
        (r + np.minimum(1.08, room + 0.12), 0, 0),
    ]
    mat = []
    parts = []
    for i, (start, count, material) in enumerate(blocks[:-1]):
        end = blocks[i + 1][0]
        assert np.all(end > start)
        parts.append(np.linspace(start, end, count, endpoint=False, axis=1))
        mat.extend([material] * count)
    d = np.column_stack([*parts, blocks[-1][0]])
    xy = pos(s[:, None], d)
    heights = road_heights(s[:, None], d, p)
    # Median scatter along tiny joint rows is kept continuous by using the same local fit.
    xyz = np.dstack((xy, heights))
    np.savez("work/pavement.npz", s=s, d=d, v=xyz, left=l, right=r, ci=ci, co=co, mat=mat, joints=joints)
    np.save("work/holdout.npy", q)
    print("shape", xyz.shape, heights.min(), heights.max())
