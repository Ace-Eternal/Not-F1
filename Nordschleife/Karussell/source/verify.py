"""Run on the re-opened blend. Compare vertical ray/mesh intersections with withheld LAS returns."""

from pathlib import Path
from mathutils.bvhtree import BVHTree
import bpy, numpy as np, json, csv, sys, os

os.chdir(Path(__file__).resolve().parents[1])
scene = bpy.context.scene
ob = next(o for o in bpy.data.objects if o.name.startswith("Karussell  /"))
mesh = ob.data
assert np.allclose(np.eye(4), np.asarray(ob.matrix_world))
assert scene.unit_settings.scale_length == 1 and scene.unit_settings.system == "METRIC"
assert len(scene.timeline_markers) == 12
missing = [i.name for i in bpy.data.images if i.source == "FILE" and not i.packed_file]
assert not missing, missing
assert not bpy.data.libraries
midx = np.empty(len(mesh.polygons), "i")
mesh.polygons.foreach_get("material_index", midx)
V = np.empty((len(mesh.vertices), 3), "f")
mesh.vertices.foreach_get("co", V.ravel())
F = np.empty(len(mesh.loops), "i")
mesh.loops.foreach_get("vertex_index", F)
F = F.reshape((-1, 4))
assert np.isfinite(V).all()
normals = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 0]])
assert np.all(normals[:, 2] > 0)
bvh = BVHTree.FromObject(ob, bpy.context.evaluated_depsgraph_get())


def cast(p):
    out = np.empty((len(p), 2))
    for i, (x, y) in enumerate(p[:, :2]):
        q, normal, idx, d = bvh.ray_cast((float(x), float(y), 55), (0, 0, -1), 100)
        out[i] = (q.z, int(midx[idx])) if q is not None else (np.nan, -1)
    return out.T


hold = np.load("work/holdout.npy")
z, mid = cast(hold)
abs_error = abs(z - hold[:, 2])


def summary(mask):
    e = abs_error[mask] * 1000
    return dict(
        n=len(e),
        mae_mm=float(e.mean()),
        p50_mm=float(np.median(e)),
        p95_mm=float(np.percentile(e, 95)),
        p99_mm=float(np.percentile(e, 99)),
        max_mm=float(e.max()),
    )


by = {str(i): summary(mid == i) for i in np.unique(mid[mid >= 0]).astype(int)}
by["tarmac_concrete"] = summary((mid == 0) | (mid == 1))
r = np.load("work/pavement.npz")
idx = np.argmin(abs(r["s"] - 275))
# Compare the exact same 19 annular windows and their actual XY samples, for the two pavement bands.
p = np.load("work/south-cloud.npz")["pts"]
p = p[(p[:, 3] == 2) & (abs(p[:, 0]) < 38) & (abs(p[:, 1]) < 38)]
rad = np.linalg.norm(p[:, :2], axis=1)
theta = np.degrees(np.arctan2(p[:, 1], p[:, 0])) % 360


def plane(U, V, Z):
    A = np.column_stack((U, V, np.ones(len(U))))
    ok = np.ones(len(U), bool)
    for _ in range(4):
        b = np.linalg.lstsq(A[ok], Z[ok], rcond=None)[0]
        e = Z - A @ b
        ok = np.abs(e) < max(0.06, 3 * 1.4826 * np.median(abs(e)))
    return float(np.degrees(np.arctan(b[0])))


rows = []
for az in range(135, 316, 10):
    s = (theta - az) * np.pi / 180 * 31
    row = [az]
    for lo, hi in [(29.5, 31.8), (33, 36.5)]:
        m = (abs(s) < 1.5) & (rad >= lo) & (rad < hi)
        meas = plane(rad[m], s[m], p[m, 2])
        zz, _ = cast(p[m])
        assert np.isfinite(zz).all()
        fit = plane(rad[m], s[m], zz)
        row.extend([meas, fit, fit - meas])
    rows.append(row)
with open("checks/bank.csv", "w") as f:
    w = csv.writer(f)
    w.writerow(
        "azimuth,concrete_lidar,concrete_blend,delta_concrete,asphalt_lidar,asphalt_blend,delta_asphalt".split(
            ","
        )
    )
    w.writerows(rows)
rows = np.asarray(rows)


def angles(i):
    return dict(
        median_scan=np.median(rows[:, i]),
        median_model=np.median(rows[:, i + 1]),
        median_absolute_difference=np.median(abs(rows[:, i + 2])),
        max_absolute_difference=max(abs(rows[:, i + 2])),
    )


report = dict(
    road_vertices=len(V),
    quads=len(F),
    slab_count=int(len(r["joints"]) - 1),
    station_extent_m=r["s"][[0, -1]].tolist(),
    held_out_vertical_errors=by,
    concrete=angles(1),
    asphalt=angles(4),
    images_packed=sum(bool(i.packed_file) for i in bpy.data.images),
    clearance_test="pending",
    instance_count=sum(int(o.get("Population", 0)) for o in scene.objects),
)
# Validate perimeter by matching actual mesh coordinates after serialization.
ground = next(x for x in scene.objects if x.name.startswith("Surface  /  Eifel"))
edges = V.reshape((*ob["shape"], 3))
ring = np.vstack([edges[:, 0], edges[-1, 1:-1], edges[::-1, -1], edges[0, -2:0:-1]])
gv = np.empty((len(ground.data.vertices), 3), "f")
ground.data.vertices.foreach_get("co", gv.ravel())
report["max_terrain_seam_mm"] = float(np.max(abs(gv[: len(ring)] - ring)) * 1000)
# Geometry nodes keep all placement, rotation and scale attributes on their input points.
# Export exact low-level scene transforms for the independent clearance test.
export = {"road_surface": edges[:, 12:112].copy()}
for holder in scene.objects:
    if not holder.get("Population"):
        continue
    grp = holder.modifiers[0].node_group
    proto = (
        next(n for n in grp.nodes if n.bl_idname == "GeometryNodeObjectInfo").inputs["Object"].default_value
    )
    data = holder.data
    xyz = np.empty((len(data.vertices), 3), "f")
    data.vertices.foreach_get("co", xyz.ravel())

    def attribute(k):
        a = np.empty_like(xyz)
        data.attributes[k].data.foreach_get("vector", a.ravel())
        return a

    kk = holder.name
    export[kk + " / markers"] = np.c_[xyz, attribute("orientation"), attribute("size")]
    src = np.empty((len(proto.data.vertices), 3), "f")
    proto.data.vertices.foreach_get("co", src.ravel())
    export[kk + " / mesh"] = src
    proto.data.calc_loop_triangles()
    faces = np.empty((len(proto.data.loop_triangles), 3), "i")
    proto.data.loop_triangles.foreach_get("vertices", faces.ravel())
    export[kk + " / triangles"] = faces

np.savez("work/exported.npz", **export)
Path("checks/verification.json").write_text(json.dumps(report, indent=2))
print(json.dumps(report, indent=2))
