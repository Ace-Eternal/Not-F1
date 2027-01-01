"""Populate the verge on the actual TIN and leave clearances at the guardrail."""

from ground import *
from scipy.spatial import Delaunay
import cv2, shapely

rng = np.random.default_rng(1805)
a = np.load("work/ground.npz")
h = a["H"]
top = a["trees"]
mask = cv2.imread("work/land.png")[::-1, :, ::-1]
terrain = np.load("work/terrain.npz")["v"]
r = np.load("work/pavement.npz")
v = r["v"]
ring = np.vstack([v[:, 0], v[-1, 1:-1], v[::-1, -1], v[0, -2:0:-1]])
poly = shapely.Polygon(ring[:, :2])
shapely.prepare(poly)
border = cKDTree(ring[:, :2])
tri = Delaunay(terrain[:, :2])


def tz(xy):
    i = tri.find_simplex(xy)
    A = tri.transform[i]
    uv = np.einsum("ijk,ik->ij", A[:, :2, :], xy - A[:, 2])
    w = np.c_[uv, 1 - uv.sum(axis=1)]
    return np.sum(terrain[tri.simplices[i], 2] * w, axis=1)


def pack(xy, w, z):
    return np.c_[xy, tz(xy), w, z, rng.uniform(-np.pi, np.pi, len(xy))]


def sample(n):
    t = rng.choice(len(v), n)
    left = rng.random(n) < 0.59
    u = np.where(left, 0, -1)
    b = v[t, u, :2]
    normal = b - v[t, 55, :2]
    normal /= np.linalg.norm(normal, axis=1)[:, None]
    dis = rng.exponential(2.1, n)
    return b + dis[:, None] * normal + rng.uniform(-0.11, 0.11, b.shape)


def free(xy):
    return ~shapely.contains_xy(poly, *xy.T)


xy = np.vstack((sample(105000), rng.uniform([-55, -49], [53, 56], (144000, 2))))
xy = xy[free(xy)]
d = border.query(xy, workers=4)[0]
soil = mask[tuple(((xy[:, ::-1] + 140) * 10).astype(int).T)] / 255
take = (
    (soil[:, 0] < 0.77)
    & (soil[:, 1] < 0.35)
    & (d > 0.026)
    & (rng.random(len(xy)) < (0.46 + soil[:, 2] * 0.79))
)
p = xy[take]
b = d[take]
size = (0.04 + 0.033 * np.minimum(b, 2)) * rng.uniform(0.53, 1.15, len(p))
grass = pack(p, np.minimum(size * rng.uniform(1.65, 3, len(p)), 0.11 + 1.8 * b), size)
# Short tufts on the earth-coloured outer half of the measured shoulder.
u = rng.integers(0, 5, 9000)
t = rng.integers(0, len(v) - 1, len(u))
m = (r["s"][t] > 207) & (r["s"][t] < 340)
t = t[m]
u = u[m]
roots = (
    v[t, u]
    + (v[t + 1, u] - v[t, u]) * rng.random(len(u))[:, None]
    + (v[t, u + 1] - v[t, u]) * rng.random(len(u))[:, None]
)
grass = np.r_[
    grass,
    np.c_[
        roots,
        rng.uniform(0.055, 0.14, len(t)),
        rng.uniform(0.027, 0.074, len(t)),
        rng.uniform(-np.pi, np.pi, len(t)),
    ],
]
xy = sample(44000)
xy = xy[free(xy)]
b = border.query(xy)[0]
soil = mask[tuple(((xy[:, ::-1] + 140) * 10).astype(int).T)] / 255
xy = xy[(b > 0.14) & (soil[:, 0] < 0.92) & (soil[:, 1] < 0.28)]
a = rng.uniform(0.12, 0.36, len(xy))
weeds = pack(xy, a * 0.83, a)
plants = dict(grass=grass, weeds=weeds)
# Tree and berm clearances use the closest point on any of the three rail installations.
rails = np.vstack([q[:, :2] for k, q in np.load("work/rails.npz").items() if k != "wire"])
rail = cKDTree(rails)
for key, pp in np.load("work/pop.npz").items():
    xy = pp[:, :2]
    bd = border.query(xy)[0]
    rr = rail.query(xy)[0]
    if key == "scrub":
        keep = (rr > pp[:, 3] * 0.67 + 0.28) & (bd > pp[:, 3] * 0.72 + 0.25)
        pp = pp[keep]
    if key in ["spruce", "beech", "secondary"]:
        pp[:, 3] *= 1.08 if key == "spruce" else 1.52
        pp[:, 3] = np.minimum(pp[:, 3], 1.66 * bd + 1.7)
        pp = pp[(rr > 1.8) & (bd > 1.8)]
    pp[:, 2] = tz(pp[:, :2])
    plants[key] = pp
# Low woody vegetation is scanned as a strip, avoid forming rows of trees on the metalwork.
xx = np.load("work/low.npy")
xy = xx[(xx[:, 6] > 1.3) & (xx[:, 6] < 3.6), :2]
xy = xy[(axis := np.linalg.norm(xy, axis=1)) < 95]
d = border.query(xy)[0]
rr = rail.query(xy)[0]
xy = xy[(d > 3.2) & (rr > 3.2) & (d < 14) & free(xy) & (heightmap(maximum_filter(top, 5), xy) > 4)]
_, i = np.unique(np.floor(xy / 4.8).astype("i"), axis=0, return_index=True)
xy = xy[i]
heights = rng.uniform(3.6, 8, len(xy))
plants["edge"] = pack(xy, np.minimum(heights * 0.9, border.query(xy)[0] * 1.25), heights)
for key, q in plants.items():
    print(key, len(q))
np.savez("work/plants.npz", **plants)
