from studio import *
from finish import steel


def unit(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True).clip(0.000001)


def frame(path, spacing=0.25):
    st = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path[:, :2], axis=0), axis=1))]
    s = np.linspace(0, st[-1], round(st[-1] / spacing) + 1)
    P = np.stack([np.interp(s, st, a) for a in path.T], axis=1)
    T = unit(np.gradient(P[:, :2], axis=0))
    N = T[:, ::-1] * [1, -1]
    zero = np.zeros(len(T))
    return s, P, np.c_[T, zero], np.c_[N, zero]


def batch(name, col, m, v, f, smooth=False):
    count = len(v)
    n = v.shape[1]
    idx = (np.array(f)[None] + np.arange(count)[:, None, None] * n).reshape(-1, len(f[0]))
    return geo(name, col, v, idx, [m], smooth=smooth)


UP = np.array([0.0, 0.0, 1.0])


def boxes(name, col, m, centres, U, V, W):
    a = np.array([[i, j, k] for k in [-0.5, 0.5] for j in [-0.5, 0.5] for i in [-0.5, 0.5]])
    v = centres[:, None, :] + sum(
        np.expand_dims(delta, -2) * a[:, j, None] for j, delta in enumerate([U, V, W])
    )
    return batch(
        name, col, m, v, [[0, 2, 3, 1], [4, 5, 7, 6], [0, 1, 5, 4], [1, 3, 7, 5], [3, 2, 6, 7], [2, 0, 4, 6]]
    )


def tubes(name, col, m, P, Q, r, n=8):
    W = unit(Q - P)
    A = np.where(abs(W[:, 2:3]) > 0.9, np.array([1, 0, 0]), UP)
    U = unit(np.cross(A, W))
    V = np.cross(W, U)
    phase = np.arange(n)[:, None] * 2 * np.pi / n
    radial = U[:, None] * np.cos(phase) + V[:, None] * np.sin(phase)
    v = np.concatenate([a[:, None, :] + radial * r for a in (P, Q)], axis=1)
    return batch(name, col, m, v, [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)], True)


def bolts(name, col, m, P, N, T):
    a = np.arange(8)[:, None] * 2 * np.pi / 8
    radial = T[:, None] * np.cos(a) + UP * np.sin(a)
    v = np.concatenate(
        [
            P[:, None] + radial * r - N[:, None] * d
            for r, d in [(0.024, 0), (0.023, 0.009), (0.015, 0.017), (0.001, 0.02)]
        ],
        axis=1,
    )
    return batch(
        name,
        col,
        m,
        v,
        [[j + i, j + (i + 1) % 8, j + 8 + (i + 1) % 8, j + i + 8] for j in (0, 8, 16) for i in range(8)],
        True,
    )


def plate(path, label, col, mat, post, fastener, sign):
    s, p, t, n = frame(path)
    n *= sign
    # Rolled steel W-profile. The coordinates are in m, relative to the measured upper edge.
    a = np.array(
        [
            [0.052, -0.314],
            [0.033, -0.314],
            [0.020, -0.301],
            [-0.029, -0.25],
            [-0.033, -0.237],
            [-0.033, -0.215],
            [-0.028, -0.206],
            [0.036, -0.17],
            [0.042, -0.163],
            [0.042, -0.145],
            [0.036, -0.138],
            [-0.028, -0.097],
            [-0.033, -0.088],
            [-0.033, -0.063],
            [-0.029, -0.054],
            [0.029, -0.008],
            [0.04, 0],
            [0.061, 0],
            [0.061, -0.005],
        ]
    )
    for i in range(3):
        v = p[:, None] + n[:, None] * a[None, :, 0, None] + (a[:, 1, None] - 0.339 * i) * UP
        uv = np.stack(np.broadcast_arrays(s[:, None] * 0.32, (a[:, 1] - 0.339 * i) * 6), axis=2)
        f = lattice(*v.shape[:2])
        if sign < 0:
            f = f[:, ::-1]
        ob = geo(label + " • beam " + str(i + 1), col, v, f, [mat], smooth=False, uv={"Rolled": uv})
        ob["profile"] = "Three courses of paired flutes. Section, bolt and mounting details approximated."
    # Galvanised channel with fasteners. Keep all repeated hardware in batched meshes.
    _, p, t, n = frame(path, 2.0)
    n *= sign
    foot = p + n * 0.162 - UP * 0.652
    boxes(label + " • support webs", col, post, foot, t * 0.016, -n * sign * 0.153, UP * 1.29)
    for i in [-1, 1]:
        boxes(
            label + " • post flanges " + str(i),
            col,
            post,
            foot + i * 0.071 * n,
            t * 0.105,
            -n * sign * 0.008,
            UP * 1.29,
        )
    q = np.vstack([p - UP * (0.154 + 0.339 * i) for i in range(3)])
    n3 = np.tile(n, (3, 1))
    t3 = np.tile(t, (3, 1))
    boxes(label + " • blocks", col, post, q + n3 * 0.065, t3 * 0.18, -n3 * sign * 0.044, UP * 0.14)
    bolts(label + " • coach bolts", col, fastener, q + n3 * 0.043, n3, t3)
    # Eight small bolt heads at sheet overlaps.
    P = []
    N = []
    T = []
    for y in [-0.037, 0.037]:
        for z in [-0.078, -0.228]:
            P.append(q[::2] + t3[::2] * y + n3[::2] * (-0.032) + UP * (z + 0.154))
            N.append(n3[::2])
            T.append(t3[::2])
    bolts(label + " • seam rivets", col, fastener, np.vstack(P), np.vstack(N), np.vstack(T))
    # Stack ends at the service opening, joining the three rail levels
    select = [-1] if label == "Inside A" else [0] if label == "Inside B" else []
    if select:
        i = select
        boxes(
            label + " • closed return",
            col,
            post,
            p[i] + n[i] * 0.025 - UP * 0.50,
            t[i] * 0.065,
            -n[i] * sign * 0.12,
            UP * 0.995,
        )


def chainlink():
    m, t, b = shader("Zinc mesh • diamond weave", (0.11, 0.125, 0.118), 0.51, 0.53)
    a, c, _ = channels(t, uvmap(t, "Fence"))
    masks = []
    for mode in ["ADD", "SUBTRACT"]:
        f = op(t, "MULTIPLY", op(t, mode, a, c), 10.0)
        n = make(t, "ShaderNodeMath")
        n.operation = "FRACT"
        plug(t, f, n.inputs[0])
        masks.append(remap(t, n.outputs[0], 0.026, 0.05, 1, 0))
    plug(t, op(t, "MAXIMUM", *masks), b.inputs["Alpha"])
    tidy(t)
    return m


def fence(path, col, post):
    # Surveyed mesh fence along the infield. Linear interpolation from post to post.
    _, p, t, n = frame(path, 2.45)
    # path follows the entry into the pocket and then the exit. Spectators are to the left.
    A = p - UP * 0.13
    B = p + UP * 2.42
    C = B + n * 0.49 + UP * 0.45
    tubes("Catch fence • galvanised standards", col, post, A, B, 0.042)
    tubes("Catch fence • angled arms", col, post, B, C, 0.038)
    for i, q in enumerate((p + UP * 0.13, B, C)):
        tubes(
            "Catch fence • tension cable " + str(i + 1),
            col,
            post,
            q[:-1],
            q[1:],
            0.014 if i != 1 else 0.024,
            6,
        )
    tubes("Catch fence • diagonal bracing", col, post, A[:-1:5], B[1::5], 0.028)
    st = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    uv = np.stack(np.broadcast_arrays(st[:, None], [-0.13, 2.42, 3.08]), axis=2)
    geo(
        "Catch fence • woven net",
        col,
        np.stack((A, B, C), axis=1),
        lattice(len(p), 3),
        [chainlink()],
        smooth=False,
        uv={"Fence": uv},
    )


def build(col):
    m = steel()
    p = simple("Steel • posts", (0.265, 0.284, 0.289), 0.56, 0.75)
    b = simple("Stainless fixing", (0.38, 0.398, 0.409), 0.35, 0.84)
    rails = np.load(work / "rails.npz")
    for name, key, sign in [("Outside", "outer", 1), ("Inside A", "entry", -1), ("Inside B", "exit", -1)]:
        plate(rails[key], name, collection(name, col), m, p, b, sign)
    fence(
        rails["wire"],
        collection("Public enclosure", col),
        simple("Dark galvanized supports", (0.11, 0.14, 0.128), 0.56, 0.72),
    )
    log("steelwork ready")
