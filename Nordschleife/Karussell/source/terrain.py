from ground import *
from scipy.spatial import Delaunay
import cv2, shapely

g = np.load("work/ground.npz")
H = g["H"]
top = g["trees"]
road = np.load("work/pavement.npz")
v = road["v"]
ring = np.vstack([v[:, 0], v[-1, 1:-1], v[::-1, -1], v[0, -2:0:-1]])
poly = shapely.Polygon(ring[:, :2])
assert poly.is_valid
shapely.prepare(poly)
edge = cKDTree(ring[:, :2])
rng = np.random.default_rng(5317)


def site():
    # Fine spacing in the clearing and near the road perimeter. A shared XYZ boundary
    # keeps the measured ribbon watertight without a second surface under the road.
    groups = []
    for step, near, far in [(0.26, 0, 3), (0.47, 3, 18), (1.0, 18, 48), (1.8, 48, 1e4)]:
        grid = np.arange(-139.6, 179.5, step)
        xy = np.stack(np.meshgrid(grid, grid), axis=-1).reshape(-1, 2)
        xy += rng.uniform(-0.19, 0.19, xy.shape) * step
        d = edge.query(xy, distance_upper_bound=far + 0.1, workers=4)[0]
        xy = xy[(d >= max(0.21, near + 0.23 * step)) & (d < far - 0.13 * step)]
        xy = xy[~shapely.contains_xy(poly, *xy.T)]
        groups.append(np.c_[xy, heightmap(H, xy)])
    frame = np.array([[-139, -139], [179, -139], [179, 179], [-139, 179]])
    allp = np.vstack([ring, *groups, np.c_[frame, heightmap(H, frame)]])
    tri = Delaunay(allp[:, :2])
    f = tri.simplices
    u = allp[f, :2].mean(axis=1)
    f = f[~shapely.contains_xy(poly, *u.T)]
    E = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    pairs = {tuple(sorted(q)) for q in E[(E < len(ring)).all(axis=1)]}
    missing = sum(tuple(sorted([i, (i + 1) % len(ring)])) not in pairs for i in range(len(ring)))
    print("terrain", allp.shape, f.shape, "unmatched edge segments", missing, flush=True)
    assert missing == 0
    np.savez("work/terrain.npz", v=allp, f=f)


site()
# Forest cover. Use local maxima from the two laser swaths for the canopy,
# supplemental shorter stems only beneath measured high returns.
cover = gaussian_filter(maximum_filter(np.clip(top, 0, 42), 3), 1.6)
canopy = gaussian_filter(np.clip((cover - 3.5) / 7, 0, 1), 3.4)


# Bare spectator apron, service road and the worn emergency access strip.
def field():
    im = np.zeros((3200, 3200), np.uint8)

    def px(v):
        return np.rint((frompx(v) + 140) * 10).astype("i")

    def fillpath(points, value, width):
        cv2.polylines(im, [px(points)], False, value, width, cv2.LINE_AA)

    fillpath(
        [
            [400, 628],
            [424, 580],
            [470, 537],
            [530, 509],
            [577, 482],
            [650, 424],
            [709, 379],
            [784, 323],
            [861, 269],
            [941, 208],
            [1035, 129],
            [1100, 79],
            [1230, 4],
            [1320, -80],
        ],
        242,
        28,
    )
    fillpath([[892, 242], [947, 215], [1016, 170], [1178, 140], [1310, 130]], 193, 31)
    fillpath(
        [
            [1240, 1120],
            [896, 1154],
            [866, 1106],
            [964, 946],
            [1002, 885],
            [1060, 764],
            [1135, 693],
            [1324, 578],
        ],
        200,
        26,
    )
    cv2.fillPoly(
        im,
        [
            px(
                [
                    [417, 645],
                    [431, 598],
                    [461, 567],
                    [505, 546],
                    [558, 506],
                    [584, 492],
                    [633, 459],
                    [581, 544],
                    [547, 593],
                    [508, 628],
                    [446, 656],
                ]
            )
        ],
        221,
    )
    fillpath([[375, 681], [354, 646], [377, 579], [409, 535]], 85, 25)
    fillpath([[382, 683], [408, 694], [457, 701], [538, 667], [589, 599]], 115, 12)
    return gaussian_filter(im.astype("f") / 255, 5)


dirt = field()


def planted(xy):
    return (~shapely.contains_xy(poly, *xy.T)) & (xy.min(axis=1) > -137) & (xy.max(axis=1) < 177)


def at_grid(m):
    return (np.argwhere(m)[:, ::-1] + 0.5) * 0.5 - 140


def noise(side):
    return cv2.resize(rng.normal(0, 1, (side, side)).astype("f"), (3200, 3200), interpolation=cv2.INTER_CUBIC)


def land_mask():
    c = cv2.resize(canopy, (3200, 3200), interpolation=cv2.INTER_CUBIC)
    j = noise(720) * 0.055 + noise(250) * 0.1 + noise(45) * 0.06
    # channels forest soil, exposed sand, moisture
    a = np.dstack(
        [
            np.clip(c + 0.11 * j, 0, 1),
            np.clip(dirt + j * (dirt + 0.075), 0, 1),
            np.clip(0.54 + 0.62 * j + 0.07 * noise(140) + 0.045 * noise(19), 0, 1),
        ]
    )
    cv2.imwrite("work/land.png", np.uint8(a[::-1, :, ::-1] * 255))


land_mask()
pop = {}


def plants(key, xy, width, height, yaw=None):
    if yaw is None:
        yaw = rng.uniform(-np.pi, np.pi, len(xy))
    pop[key] = np.column_stack([xy, heightmap(H, xy), width, height, yaw])


pks = at_grid((cover > 4) & (cover == maximum_filter(cover, 9)))
pks = pks[planted(pks)]
d = edge.query(pks)[0]
pks = pks[d > 1.2]
h = heightmap(maximum_filter(top, 5), pks)
d = edge.query(pks)[0]
# DOP shows balanced conifers / broadleaves, with spruces dominant to the southeast.
loc = gaussian_filter(rng.normal(size=(16, 16)), 0.6)
prob = np.clip(
    0.47 - 0.25 * np.tanh((pks[:, 1] + pks[:, 0] * 0.17) / 27) + 0.32 * heightmap(loc, pks), 0.06, 0.96
)
pine = rng.random(len(h)) < prob
width = np.clip(
    np.minimum(np.where(pine, 0.31, 0.405) * h * rng.uniform(0.81, 1.19, len(h)), d * 1.67 + 3), 1, 14
)
for key, m in [("spruce", pine), ("beech", ~pine)]:
    plants(key, pks[m], width[m], h[m])
# Secondary canopy maxima in gaps.
xy = rng.uniform(-129, 168, (4300, 2))
xy = xy[planted(xy) & (heightmap(cover, xy) > 8) & (cKDTree(pks).query(xy)[0] > 4) & (edge.query(xy)[0] > 2)]
xy = xy[[not any(j < i for j in lst) for i, lst in enumerate(cKDTree(xy).query_ball_tree(cKDTree(xy), 3.2))]]
h = heightmap(cover, xy) * rng.uniform(0.62, 0.95, len(xy))
plants("secondary", xy, h * rng.uniform(0.29, 0.48, len(h)), h)
# Isolated tree and scrub on the spectator island, plus short understorey.
q = np.load("work/low.npy")
q = q[(q[:, 6] > 0.57) & (q[:, 6] < 3.6)]
rails = np.vstack([k[:, :2] for k in np.load("work/rails.npz").values()])
rail = cKDTree(rails)
xy = q[rng.choice(len(q), 35000), :2]
xy = xy[planted(xy) & (rail.query(xy)[0] > 1) & (edge.query(xy)[0] > 0.75) & (heightmap(dirt, xy) < 0.22)]
xy = xy[edge.query(xy)[0] < 37]
_, ind = np.unique((xy / 1.85).round().astype(int), axis=0, return_index=True)
xy = xy[ind]
h = rng.uniform(0.65, 3.3, len(xy))
plants("scrub", xy, h * rng.uniform(0.75, 1.55, len(h)), h)
xy = rng.uniform(-100, 165, (130000, 2))
dis = edge.query(xy, distance_upper_bound=15)[0]
xy = xy[
    (dis < 14) & (dis > 0.15) & (heightmap(canopy, xy) > 0.24) & (heightmap(dirt, xy) < 0.4) & planted(xy)
]
xy = xy[rng.random(len(xy)) < 0.21]
plants("ferns", xy, rng.uniform(0.36, 1.15, len(xy)), rng.uniform(0.28, 0.73, len(xy)))
for key, pp in pop.items():
    print(key, pp.shape)
np.savez("work/pop.npz", **pop)
