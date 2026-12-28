"""Check the serialized instances, including those culled in interactive viewports."""

from alignment import *
from scipy.spatial.transform import Rotation
import shapely, json

report = json.loads(Path("checks/verification.json").read_text())
data = np.load("work/exported.npz")
r = np.load("work/pavement.npz")
road = r["v"][:, 14:110]
path = np.vstack((road[:, 0, :2], road[::-1, -1, :2]))
shape = shapely.Polygon(path)
assert shape.is_valid
shapely.prepare(shape)
edge = cKDTree(path)
surface = road.reshape(-1, 3)
kdt = cKDTree(surface[:, :2])
affected = []
count = 0
candidates = 0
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
    for i in np.flatnonzero((dist < extent + 0.19) | shapely.contains_xy(shape, *T[:, :2].T)):
        candidates += 1
        p = v @ R[i].T + T[i]
        lower = p[(p[:, 2] < 9) & (p[:, 2] > -11)]
        q = lower[shapely.contains_xy(shape, *lower[:, :2].T)]
        if not len(q):
            continue
        dz = q[:, 2] - surface[kdt.query(q[:, :2])[1], 2]
        bad = (dz > 0) & (dz < 4)
        if bad.any():
            affected.append([key, int(i), T[i].tolist(), int(bad.sum()), float(dz[bad].min())])
print("total", count, "candidates", candidates, "intersecting", len(affected), affected[:3])
assert count == report["instance_count"]
report["clearance_test"] = dict(
    instances=count,
    candidates=candidates,
    hits=len(affected),
    examples=affected[:12],
    scope="plant mesh vertices over paved interior, from surface to 4 m height. Not a continuous triangle contact test.",
)
Path("checks/verification.json").write_text(json.dumps(report, indent=2))
