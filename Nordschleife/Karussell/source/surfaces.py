from studio import *
from finish import pavement, earth


def make_site(roadcol, landcol):
    r = np.load(work / "pavement.npz")
    v = r["v"]
    s = r["s"]
    d = r["d"]
    n, m = d.shape
    j = r["joints"]
    M = [pavement(k) for k in ("blacktop", "mix", "border", "gutter", "joint", "line")]
    u = (s[:-1] + s[1:]) * 0.5
    panels = np.searchsorted(j, u) - 1
    iscon = (panels >= 0) & (panels < len(j) - 1)
    ir = [
        1.46,
        1.22,
        1.31,
        1.16,
        1.38,
        0.95,
        0.91,
        1.2,
        0.87,
        0.92,
        1.27,
        0.89,
        0.84,
        1.15,
        1.1,
        0.85,
        1.16,
        1.21,
        0.86,
        1.26,
        0.81,
        1.0,
        0.89,
        0.9,
        0.79,
        1.29,
        0.87,
        0.77,
        0.94,
        0.99,
        1.03,
        1.14,
        0.97,
        1.09,
        1.23,
        0.86,
        1.29,
    ]
    joint = np.min(abs(s[:, None] - j), axis=1)
    groove = np.min(abs(u[:, None] - j), axis=1) < 0.011
    # Recess the mortar, sharing vertices with the adjacent surveyed concrete.
    v[:, 22:55, 2] -= 0.0055 * (joint < 0.01)[:, None] * np.r_[0.16, np.ones(31), 0.16][None, :]
    ids = np.zeros((n - 1, m - 1), "i")
    color = np.ones((n - 1, m - 1, 3), "f")
    ids[iscon, 22:54] = 1
    ids[groove, 22:54] = 4
    color[iscon, 22:54] = np.array(ir)[panels[iscon], None, None]
    ids[:, 12:14] = 5
    ids[:, 109:111] = 5
    # The black ribbon at the inside toe and the resurfaced outside edge.
    color[iscon, 14:22] = (0.61, 0.60, 0.59)
    color[iscon, 107:109] = (0.67, 0.68, 0.68)
    for a, b, mark in [(0, 12, (u < 188)), (111, 122, (((u > 84) & (u < 188)) | ((u > 373) & (u < 496))))]:
        ids[:, a:b] = 3
        ids[mark, a:b] = 2
        red = ((u / 2.04).astype("i") % 2 == 0) & mark
        color[red, a:b] = (1.32, 0.067, 0.048)
        color[mark & ~red, a:b] = (1.82, 1.86, 1.90)
        color[~mark, a:b] = (0.85, 0.855, 0.87)
    # The narrow outside apron is predominantly blacktop around the bowl.
    ids[iscon, 111:] = 0
    color[iscon, 111:] = (0.8, 0.8, 0.81)
    ids[iscon, 109:111] = 0
    color[iscon, 109:111] = (0.92, 0.91, 0.92)
    ids[iscon, :8] = 3
    color[iscon, 5:10] *= 1.18
    color[iscon, 10:12] *= 0.45
    land = earth()
    M.append(land)
    ids[(u > 207) & (u < 340), :5] = 6
    # Convert quads into one continuous mesh. Selection sets and typed faces remain editable.
    S = np.broadcast_to(s[:, None], d.shape)
    uv = {
        "Ground": (v[:, :, :2] + 140) / 320,
        "Metres": np.stack([S, -d], axis=2),
        "Scuffs": np.stack([(S - 154) / 242, (d + 8) / 20], axis=2),
    }
    ob = geo(
        "Karussell  /  surveyed road • stations 10–516 m",
        roadcol,
        v,
        lattice(n, m),
        M,
        ids,
        True,
        uv,
        color.reshape(-1, 3),
    )
    for label, arr in [("Station m", S), ("Offset m", d)]:
        attr = ob.data.attributes.new(label, "FLOAT", "POINT")
        put(attr.data, "value", arr)
    attr = ob.data.attributes.new("Slab index", "INT", "FACE")
    put(attr.data, "value", np.where(ids == 1, panels[:, None] + 1, 0), "i")
    for label, lo, hi in [
        ("Concrete slabs", 22, 55),
        ("Left shoulder", 0, 14),
        ("Right shoulder", 109, 123),
        ("Upper tarmac", 54, 109),
    ]:
        grp = ob.vertex_groups.new(name=label)
        selection = np.arange(n * m).reshape(n, m)[:, lo:hi]
        if lo == 22:
            selection = selection[(s >= j[0] - 0.01) & (s <= j[-1] + 0.01)]
        grp.add(selection.ravel().tolist(), 1.0, "REPLACE")
    ob["survey"] = (
        "Measured using local planes on LAS ground returns. Joint grooves up to 5.5 mm are illustrative."
    )
    ob["shape"] = [n, m]
    ob["segment"] = "Caracciola-Karussell, Nürburgring Nordschleife"
    a = np.load(work / "terrain.npz")
    gv = a["v"]
    geo(
        "Surface  /  Eifel hills and spectator clearing",
        landcol,
        gv,
        a["f"],
        [land],
        uv={"Ground": (gv[:, :2] + 140) / 320},
    )
    log("surface built", n, m)
