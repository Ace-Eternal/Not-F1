"""Small road edge details on the actual fitted coordinates."""

from studio import *


def seams(where):
    r = np.load(work / "pavement.npz")
    v = r["v"]
    S = r["s"]
    from edge_relief import generate

    details = generate(base)
    from finish import drainage

    mat = simple("Hairline mortar seam", (0.036, 0.03, 0.022), 0.86)
    stone = geo(
        "Inner drainage course • precast, chamfered units",
        where,
        details["blocks"],
        details["blockFaces"],
        [drainage()],
        smooth=True,
        uv={"Metres": details["blockUV"]},
        color=details["blockTint"],
    )
    stone["units"] = int(details["courseCount"])
    stone["detail"] = "Visual estimates of joints and chamfers on the surveyed lip"
    # A per-fragment pigment for the rubber and small chips of verge stone.
    m, t, b = shader("Rubber marbles and loose chippings", (0.083, 0.07, 0.056), 0.86)
    plug(t, tint(t), b.inputs["Base Color"])
    tidy(t)
    geo(
        "Loose chippings at channel and marbles on upper asphalt",
        where,
        details["gravel"],
        details["gravelFaces"],
        [m],
        smooth=False,
        color=np.repeat(details["gravelTint"], 10, axis=0),
    )
    # Dark tar seal on the return adjacent to the painted line
    m = (S >= 207) & (S < 340.1)
    a = v[m, 11] * 0.8 + v[m, 10] * 0.2
    b = v[m, 11] * 0.36 + v[m, 10] * 0.64
    arr = np.stack((b, a), axis=1)
    arr[:, :, 2] += 0.0012
    geo("Toe • narrow seal", where, arr, lattice(len(a), 2), [mat], smooth=False)


def sealant(where):
    """Irregular strips of joint sealant on the existing recessed profile.

    The existing contact surface and all station coordinates are preserved.
    """
    r = np.load(work / "pavement.npz")
    S = r["s"]
    V = r["v"].copy()
    J = r["joints"]
    rng = np.random.default_rng(8170)
    # Mirror only the existing physical recess along the width of each slab.
    V[:, 22:55, 2] -= (
        0.0055 * (np.min(abs(S[:, None] - J), axis=1) < 0.01)[:, None] * np.r_[0.16, np.ones(31), 0.16]
    )
    cuts = 289
    rail = np.linspace(22.015, 53.985, cuts)[None, :]
    offsets = np.arange(cuts)[None, :]

    def waviness():
        base = rng.uniform(0.0001, 0.0021, (len(J), cuts))
        for _ in range(6):
            x = rng.uniform(0, cuts, (len(J), 1))
            step = rng.uniform(1, 7, (len(J), 1))
            base += np.exp(-0.5 * ((x - offsets) / step) ** 2) * rng.uniform(0.0008, 0.0094, (len(J), 1))
        return base

    a = waviness()
    b = waviness()
    left = 0.009 + a
    right = 0.009 + b
    g = np.zeros_like(left)
    profile = np.stack(
        [
            -left,
            -0.009 - 0.38 * a,
            g - 0.008,
            g - 0.005,
            g - 0.0017,
            g + 0.0019,
            g + 0.005,
            g + 0.008,
            0.009 + 0.38 * b,
            right,
        ],
        axis=1,
    )
    st = J[:, None, None] + profile
    row = np.floor(rail).astype(int)
    p = rail - row
    i = np.searchsorted(S, st) - 1
    w = (st - S[i]) / (S[i + 1] - S[i])

    def point(idx):
        return V[idx, row] * (1 - p[..., None]) + V[idx, row + 1] * p[..., None]

    vertices = point(i) * (1 - w[..., None]) + point(i + 1) * w[..., None]
    surface = np.array(
        [0.00034, 0.00072, 0.00108, 0.00143, 0.00160, 0.00156, 0.00134, 0.00101, 0.00067, 0.00033]
    )
    grain = rng.uniform(-0.00022, 0.00032, st.shape)
    vertices[:, :, :, 2] += surface[None, :, None] + grain
    starts = np.arange(st.size).reshape(st.shape)[:, :-1, :-1]
    faces = np.stack([starts, starts + 1, starts + cuts + 1, starts + cuts], axis=-1)
    mat, t, bs = shader("Hot-poured bitumen • torn joint margins", (0.028, 0.025, 0.02), 0.63)
    p = world(t)
    chip = noise(t, p, 250, 3)
    weather = noise(t, p, 13.3, 4)
    grit = noise(t, p, 685, 2)
    color = mix(t, (0.019, 0.017, 0.016), (0.072, 0.058, 0.041), remap(t, weather, 0.34, 0.69, 0.0, 1.0))
    color = mix(t, color, (0.215, 0.18, 0.153), remap(t, chip, 0.61, 0.76, 0.0, 0.59))
    plug(t, mult(t, color, remap(t, grit, 0.22, 0.78, 0.54, 1.45)), bs.inputs["Base Color"])
    plug(t, remap(t, weather, 0.27, 0.74, 0.65, 0.86), bs.inputs["Roughness"])
    bs.inputs["Specular IOR Level"].default_value = 0.19
    plug(t, bump(t, grit, 0.41, 0.00057, bump(t, chip, 0.49, 0.00154)), bs.inputs["Normal"])
    tidy(t)
    strip = geo("Expansion joint fillets • 38 casts", where, vertices, faces.reshape(-1, 4), [mat])
    strip["detail"] = "Estimated wear and sealant. Mesh lies on the sampled groove."
