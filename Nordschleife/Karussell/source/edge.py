"""Small road edge details on the actual fitted coordinates."""

from studio import *


def seams(where):
    r = np.load(work / "pavement.npz")
    v = r["v"]
    S = r["s"]
    seq = np.arange(208.6, 339.1, 1.04)

    # Thin joints where individual precast drainage stones abut
    def strip(p, i):
        a = []
        for s in p:
            k = np.searchsorted(S, s)
            f = (s - S[k - 1]) / (S[k] - S[k - 1])
            a.append((1 - f) * v[k - 1, i] + f * v[k, i])
        return np.asarray(a)

    points = strip((seq[:, None] + [-0.0065, 0.0065]).ravel(), slice(5, 12))
    points[:, :, 2] += 0.0011
    f = lattice(len(points), points.shape[1]).reshape(len(points) - 1, -1, 4)[::2].reshape(-1, 4)
    mat = simple("Hairline mortar seam", (0.036, 0.03, 0.022), 0.86)
    geo("Inner drainage course • stone joints", where, points, f, [mat], smooth=False)
    # Dark tar seal on the return adjacent to the painted line
    m = (S >= 207) & (S < 340.1)
    a = v[m, 11] * 0.8 + v[m, 10] * 0.2
    b = v[m, 11] * 0.36 + v[m, 10] * 0.64
    arr = np.stack((b, a), axis=1)
    arr[:, :, 2] += 0.0012
    geo("Toe • narrow seal", where, arr, lattice(len(a), 2), [mat], smooth=False)
    # Sparse fragments are confined to the outer verge and the base of the gutter.
    rng = np.random.default_rng(539)
    i = rng.integers(0, len(S) - 1, 2900)
    i = i[(S[i] > 157) & (S[i] < 385)]
    j = rng.choice([6, 8, 10, 14, 116, 118, 120], len(i))
    u = rng.uniform(0, 1, len(i))[:, None]
    w = rng.uniform(0, 1, len(i))[:, None]
    P = (1 - u) * v[i, j] + u * v[i + 1, j]
    Q = (1 - u) * v[i, j + 1] + u * v[i + 1, j + 1]
    centre = P * (1 - w) + Q * w
    radius = (0.002 + 0.014 * rng.random(len(i)) ** 3)[:, None]
    angle = rng.random((len(i), 1)) * 6.28
    size = rng.uniform(0.3, 0.84, (len(i), 1))
    U = np.c_[np.cos(angle), np.sin(angle), np.zeros(len(i))] * radius
    V = U[:, [1, 0, 2]] * [1, -1, 1] * size
    Z = np.array([0.0, 0.0, 1.0]) * radius
    verts = np.stack(
        [centre + U, centre + V, centre - U, centre - V, centre + Z * 0.63, centre - Z * 0.43], axis=1
    )
    faces = (
        np.arange(len(centre))[:, None, None] * 6
        + np.array([[1, 0, 4], [2, 1, 4], [3, 2, 4], [0, 3, 4], [0, 1, 5], [1, 2, 5], [2, 3, 5], [3, 0, 5]])
    ).reshape(-1, 3)
    mats = [
        simple("Granules " + str(j), col, 0.84)
        for j, col in enumerate(
            [(0.034, 0.027, 0.018), (0.141, 0.114, 0.078), (0.017, 0.017, 0.019), (0.244, 0.196, 0.141)]
        )
    ]
    geo("Kerb-side gravel", where, verts, faces, mats, np.repeat(rng.integers(0, 4, len(i)), 8), False)
