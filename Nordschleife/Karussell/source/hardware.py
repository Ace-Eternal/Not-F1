from studio import *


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


def zinc_sheet():
    """Layer galvanizing, rain tracks, old paint, rolled troughs and edge seams."""
    m, t, bs = shader("Karussell / weathered hot-dip zinc", (0.325, 0.337, 0.35), 0.48, 0.67)
    station, h, _ = channels(t, uvmap(t, "Rolled"))
    reflectance, white, amber = channels(t, tint(t))
    position = world(t)
    grain = noise(t, position, 155, 2.0, 0.69)
    zinc = noise(t, position, 46, 3.4)
    weather = noise(t, position, 0.47, 4.5)
    # Tight, gravity-aligned streaks. Projected metric position avoids stretching
    # the texture around the two small radii of the infield barrier.
    vec = make(t, "ShaderNodeVectorMath")
    vec.operation = "MULTIPLY"
    plug(t, position, vec.inputs[0])
    vec.inputs[1].default_value = (1, 1, 0.104)
    runs = noise(t, vec.outputs[0], 14, 2.7)
    add = lambda a, b: op(t, "ADD", a, b)
    sub = lambda a, b: op(t, "SUBTRACT", a, b)
    mul = lambda a, b: op(t, "MULTIPLY", a, b)
    absolute = lambda a: op(t, "ABSOLUTE", a, 0)
    phase = op(t, "FRACT", add(0.5, mul(0.25, station)), 0)
    dist = mul(4, sub(phase, 0.5))
    lap = remap(t, absolute(sub(dist, 0.049)), 0.002, 0.013, 1, 0)
    overlap = remap(t, dist, -0.066, 0.048, 0.0, 1)
    overlap = mul(overlap, remap(t, dist, 0.045, 0.051, 1, 0))
    valley = remap(t, absolute(sub(h, 0.5)), 0.032, 0.116, 1, 0)
    hem = remap(t, absolute(sub(h, 0.5)), 0.404, 0.49, 0, 1)
    grime = mul(remap(t, runs, 0.46, 0.77, 0, 0.77), remap(t, h, 0, 1, 1, 0.15))
    oxide = add(mul(0.47, hem), add(mul(0.21, valley), grime))
    worn = add(mul(zinc, 0.61), add(mul(grain, 0.39), mul(oxide, 0.29)))
    enamel = mul(add(white, amber), remap(t, worn, 0.565, 0.768, 1, 0.06))
    coat = mix(t, (0.705, 0.708, 0.615), (0.915, 0.358, 0.012), amber)
    base = mult(t, (0.91, 0.945, 1.00), reflectance)
    base = mix(t, base, coat, enamel)
    base = mult(t, base, remap(t, zinc, 0.2, 0.78, 0.73, 1.05))
    base = mult(t, base, remap(t, weather, 0.22, 0.72, 0.76, 1.02))
    base = mult(t, base, remap(t, grain, 0.15, 0.84, 0.81, 1.13))
    base = mult(t, base, (0.66, 0.53, 0.398), oxide)
    base = mult(t, base, (0.44, 0.43, 0.4), valley)
    base = mult(t, base, (0.19, 0.172, 0.154), lap)
    plug(t, base, bs.inputs["Base Color"])
    plug(t, mul(sub(1, enamel), remap(t, oxide, 0, 1, 0.72, 0.33)), bs.inputs["Metallic"])
    rough = add(remap(t, zinc, 0.23, 0.71, 0.345, 0.486), add(mul(0.2, oxide), mul(0.24, enamel)))
    plug(t, rough, bs.inputs["Roughness"])
    frost = bump(t, grain, 0.25, 0.0008)
    plug(t, bump(t, overlap, 0.68, 0.004, frost), bs.inputs["Normal"])
    tidy(t)
    return m


def face_paint(label, s, course):
    # 2020 aerial imagery guides the worn, intermittent white paint and amber
    # return. The parameter follows the rail, not the pavement centreline.
    u = (s[1:] + s[:-1]) * 0.5
    shade = (0.424 - course * 0.018) * (0.94 + 0.075 * np.sin(np.floor(u / 4) * 35.77 + course * 1.8))
    white = np.zeros_like(u)
    amber = np.zeros_like(u)
    if label == "Outside":
        for lo, hi in [(196, 204), (232, 236), (260, 264), (292, 300), (324, 328)]:
            white[(u >= lo) & (u < hi)] = 0.78
        white[(u >= 368) & (u < 384)] = 0.92
        scuff = ((u >= 239) & (u < 251)) | ((u >= 304) & (u < 317))
        shade[scuff] *= 1 - 0.23 * (0.52 + 0.48 * np.sin(u[scuff] * 3.25 + course * 2.7))
    elif label == "Inside A":
        amber[s[-1] - u < 4.0] = 0.96
    return np.column_stack((shade, white, amber))


def pressing(label, s, course):
    # Local dents recede away from the driving face. The cap and the bottom
    # hem stay on the measured line and the service opening is left clear.
    if label != "Outside":
        return np.zeros_like(s)
    x = s - (223.36, 301.73, 357.23)[course]
    return 0.009 * np.exp(-(x**2) / 0.27) + 0.005 * np.exp(-((x + 23.46) ** 2) / 0.58)


def bolts(name, col, m, P, N, T, scale=1.0):
    """Mechanical fasteners and separate recessed backing washers."""
    steps = 10
    a = np.arange(steps)[:, None] * 2 * np.pi / steps
    radial = T[:, None] * np.cos(a) + UP * np.sin(a)
    washer = simple("Zinc / pressure ring • " + name, (0.102, 0.111, 0.115), 0.675, 0.63)
    rings = [(0.028, -0.002), (0.028, 0.003), (0.022, 0.004), (0.021, 0.011), (0.017, 0.017), (0.0003, 0.019)]

    v = np.concatenate([P[:, None] + radial * r * scale - N[:, None] * d * scale for r, d in rings], axis=1)
    quads = np.array(
        [
            [j + i, j + (i + 1) % steps, j + steps + (i + 1) % steps, j + i + steps]
            for j in range(0, (len(rings) - 1) * steps, steps)
            for i in range(steps)
        ]
    )
    if np.dot(np.cross(T[0], UP), N[0]) > 0:
        quads = quads[:, ::-1]
    faces = (quads[None] + np.arange(len(v))[:, None, None] * v.shape[1]).reshape(-1, 4)
    ids = np.tile(np.arange(len(quads)) < 2 * steps, len(v)).astype("i")
    return geo(name, col, v, faces, [m, washer], ids, smooth=True)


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
        u = a[None, :, 0] + pressing(label, s, i)[:, None] * np.sin(-a[None, :, 1] * np.pi / 0.314)
        v = p[:, None] + n[:, None] * u[:, :, None] + (a[:, 1, None] - 0.339 * i) * UP
        uv = np.stack(np.broadcast_arrays(s[:, None], 1 + a[:, 1] / 0.314), axis=2)
        f = lattice(*v.shape[:2])
        if sign < 0:
            f = f[:, ::-1]
        ob = geo(
            label + " • beam " + str(i + 1),
            col,
            v,
            f,
            [mat],
            smooth=False,
            uv={"Rolled": uv},
            color=np.repeat(face_paint(label, s, i), len(a) - 1, axis=0),
        )
        ob["profile"] = "Three courses of paired flutes. Section, bolt and mounting details approximated."
    # Galvanised channel with fasteners. Keep all repeated hardware in batched meshes.
    s, p, t, n = frame(path, 2.0)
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
    relief = np.concatenate([pressing(label, s, i) for i in range(3)])[:, None]
    bolts(label + " • coach bolts", col, fastener, q + n3 * (0.042 + relief), n3, t3)
    # Four smaller bolts secure each sheet overlap across the two flutes.
    splice = np.tile(np.arange(len(p)) % 2 == 0, 3)
    P = []
    N = []
    T = []
    for y in [-0.037, 0.037]:
        for z in [-0.078, -0.228]:
            P.append(
                q[splice] + t3[splice] * y + n3[splice] * (-0.032 + 0.73 * relief[splice]) + UP * (z + 0.154)
            )
            N.append(n3[splice])
            T.append(t3[splice])
    bolts(label + " • seam rivets", col, fastener, np.vstack(P), np.vstack(N), np.vstack(T), 0.78)
    # Stack ends at the service opening, joining the three rail levels
    select = [-1] if label == "Inside A" else [0] if label == "Inside B" else []
    if select:
        i = select
        boxes(
            label + " • closed return",
            col,
            simple("Safety / amber cap", (0.81, 0.30, 0.01), 0.61, 0.1) if label == "Inside A" else post,
            p[i] + n[i] * 0.025 - UP * 0.50,
            t[i] * 0.065,
            -n[i] * sign * 0.12,
            UP * 0.995,
        )


def chainlink():
    m, t, b = shader("Zinc mesh • diamond weave", (0.071, 0.082, 0.079), 0.51, 0.53)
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


def infield_fittings(col, p, t, n, post):
    # The two reinforced bays follow the same surveyed fence and leave the
    # existing Armco ends and every drivable cross section untouched.
    gate = simple("Zinc / gate frames", (0.215, 0.24, 0.243), 0.465, 0.55)
    cabinet = simple("Equipment / powder coating", (0.41, 0.438, 0.427), 0.59, 0.164)
    foundation = simple("Equipment / precast base", (0.227, 0.222, 0.213), 0.9)
    rubber = simple("Equipment / louvre interior", (0.029, 0.032, 0.028), 0.62)
    terminal = simple("Equipment / handle", (0.144, 0.15, 0.16), 0.49, 0.7)

    def place(i, x, y, z=0):
        return p[i] + x * n[i] + y * UP + z * t[i]

    def bar(name, mat, a, b, r):
        tubes(name, col, mat, a[None], b[None], r, 10)

    def panel(name, mat, i, x, y, z, w, h, d):
        boxes(name, col, mat, place(i, x, y, z)[None], (t[i] * w)[None], (-n[i] * d)[None], (UP * h)[None])

    for i in (61, 87):
        a, b = place(i, -0.065, 0.10), place(i + 1, -0.065, 0.10)
        c, d = place(i, -0.065, 2.33), place(i + 1, -0.065, 2.33)
        for j, (left, right, radius) in enumerate(
            (
                (a, b, 0.032),
                (a, c, 0.034),
                (b, d, 0.034),
                (c, d, 0.032),
                (a, d, 0.025),
                (a + UP, b + UP, 0.021),
            )
        ):
            bar(f"Gate {i} / frame {j}", gate, left, right, radius)
        for h in (0.28, 1.89):
            panel(f"Gate {i} / hinge", post, i, -0.046, h, 0, 0.187, 0.079, 0.099)
            bar(f"Gate {i} / pin", terminal, place(i, -0.08, h - 0.074), place(i, -0.08, h + 0.074), 0.038)
        panel(f"Gate {i} / latch", post, i + 1, -0.081, 1.1, -0.054, 0.19, 0.12, 0.072)
        panel(f"Gate {i} / lever", terminal, i + 1, -0.102, 1.19, -0.145, 0.049, 0.245, 0.05)
    i = 63
    panel("Equipment / foot", foundation, i, -0.65, 0.035, 0, 0.83, 0.29, 0.67)
    panel("Equipment / enclosure", cabinet, i, -0.65, 0.613, 0, 0.71, 0.89, 0.433)
    panel("Equipment / top", cabinet, i, -0.65, 1.08, 0, 0.765, 0.058, 0.505)
    panel("Equipment / gasket", rubber, i, -0.871, 0.618, 0, 0.653, 0.815, 0.014)
    panel("Equipment / door", cabinet, i, -0.88, 0.619, 0, 0.646, 0.807, 0.039)
    panel("Equipment / grip", terminal, i, -0.913, 0.639, 0.244, 0.026, 0.132, 0.022)
    for j in range(5):
        panel("Equipment / louvre", rubber, i, -0.906, 0.369 + 0.031 * j, -0.12, 0.25, 0.013, 0.017)
    for z in [-0.16, 0.16]:
        bar("Equipment / conduit", post, place(i, -0.54, -0.09, z), place(i, -0.54, 0.23, z), 0.018)


def fence(path, col, post):
    # Surveyed mesh fence along the infield. Linear interpolation from post to post.
    _, p, t, n = frame(path, 2.45)
    infield_fittings(col, p, t, n, post)
    # path follows the entry into the pocket and then the exit. Spectators are to the left.
    A = p - UP * 0.13
    B = p + UP * 2.42
    C = B + n * 0.49 + UP * 0.45
    tubes("Catch fence • galvanised standards", col, post, A, B, 0.042)
    tubes("Catch fence • foot collars", col, post, p + UP * 0.036, p + UP * 0.223, 0.064)
    tubes("Catch fence • arm collars", col, post, B - UP * 0.086, B, 0.052)
    tubes("Catch fence • mid cable", col, post, (p + UP * 1.17)[:-1], (p + UP * 1.17)[1:], 0.009, 6)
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
    m = zinc_sheet()
    p = simple("Steel • posts", (0.184, 0.199, 0.193), 0.56, 0.75)
    b = simple("Stainless fixing", (0.31, 0.32, 0.327), 0.35, 0.84)
    rails = np.load(work / "rails.npz")
    for name, key, sign in [("Outside", "outer", 1), ("Inside A", "entry", -1), ("Inside B", "exit", -1)]:
        plate(rails[key], name, collection(name, col), m, p, b, sign)
    fence(
        rails["wire"],
        collection("Public enclosure", col),
        simple("Dark galvanized supports", (0.11, 0.14, 0.128), 0.56, 0.72),
    )
    log("steelwork ready")
