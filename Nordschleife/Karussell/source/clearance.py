"""Conservative intersection test of serialized plant faces above the measured pavement, including lane paint."""

from pathlib import Path
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation
import numpy as np
import shapely, json, os

os.chdir(Path(__file__).resolve().parents[1])
report = json.loads(Path("checks/verification.json").read_text())
data = np.load("work/exported.npz")
road = data["road_surface"].astype(float)
path = np.vstack((road[:, 0, :2], road[-1, 1:, :2], road[-2::-1, -1, :2], road[0, -2:0:-1, :2]))
shape = shapely.Polygon(path)
assert shape.is_valid
shapely.prepare(shape)
edge = cKDTree(path)
surface = road.reshape(-1, 3)
kdt = cKDTree(surface[:, :2])
gap = np.linalg.norm(np.diff(np.r_[path, path[:1]], axis=0), axis=1).max()
span = sum(np.linalg.norm(np.diff(road[:, :, :2], axis=axis), axis=2).max() for axis in (0, 1))
affected = []
count = candidates = survivors = 0
for key in data.files:
    if not key.endswith(" / markers"):
        continue
    v = data[key.replace(" / markers", " / mesh")].astype(float)
    P = data[key].astype(float)
    count += len(P)
    T = P[:, :3]
    A = P[:, 6:9]
    R = Rotation.from_euler("xyz", P[:, 3:6]).as_matrix() * A[:, None, :]
    extent = np.linalg.norm(abs(R[:, :2, :]) @ np.max(abs(v), axis=0), axis=1)
    dist = edge.query(T[:, :2], workers=4)[0]
    # Any intersecting instance is either rooted inside, or reaches an edge
    # whose nearer endpoint is at most half a boundary segment farther away.
    ids = np.flatnonzero((dist <= extent + 0.5 * gap + 0.001) | shapely.contains_xy(shape, *T[:, :2].T))
    if not len(ids):
        continue
    triangles = data[key.replace(" / markers", " / triangles")]
    for i in ids:
        candidates += 1
        p = v @ R[i].T + T[i]
        # Include every possible road face touched by this instance. Use the
        # entire elevation interval, allowing false positives but not negatives.
        near = kdt.query_ball_point(T[i, :2], extent[i] + span + 0.001)
        if not near:
            continue
        z = surface[near, 2]
        below = p[:, 2] < z.min() - 0.001
        above = p[:, 2] > z.max() + 4.001
        active = triangles[~(below[triangles].all(axis=1) | above[triangles].all(axis=1))]
        if not len(active):
            continue
        survivors += len(active)
        # The convex hull includes degenerate, vertical or edge-on leaves too.
        pts = np.unique(active.ravel())
        hull = shapely.convex_hull(shapely.multipoints(p[pts, :2]))
        if not shapely.intersects(shape, hull):
            continue
        n = 0
        for j in range(0, len(active), 4096):
            xy = p[active[j : j + 4096], :2]
            geos = shapely.convex_hull(shapely.multipoints(xy))
            n += np.count_nonzero(shapely.intersects(shape, geos))
        if n:
            affected.append([key, int(i), T[i].tolist(), int(n)])
assert count == report["instance_count"]
report["clearance_test"] = dict(
    instances=count,
    candidates=candidates,
    triangle_candidates=survivors,
    hits=len(affected),
    examples=affected[:12],
    scope="Transformed plant triangles over pavement including both white lines. Conservative local 0–4 m elevation envelope, static Blender geometry.",
)
Path("checks/verification.json").write_text(json.dumps(report, indent=2))
print(report["clearance_test"])
if affected:
    raise SystemExit("Check the conservative clearance candidates.")
