"""Sweep the Three.js exterior helmet transform against the Blender cockpit."""
import bpy as b, numpy as np, json, math
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
from collections import Counter
base=Path(__file__).resolve().parents[1]
o=b.context.scene.objects
def geometry(items):
    verts=[];faces=[];names=[]
    for m in items:
        if m.type!='MESH':continue
        d=m.data;v=np.empty((len(d.vertices),3),'f');f=np.empty((len(d.loop_triangles),3),'i')
        d.vertices.foreach_get('co',v.ravel());d.loop_triangles.foreach_get('vertices',f.ravel())
        mtx=np.array(m.matrix_world)
        faces.extend((f+len(verts)).tolist());names.extend([m.name]*len(f))
        verts.extend((v@mtx[:3,:3].T+mtx[:3,3]).tolist())
    return np.array(verts),faces,names
def tree(meshes):
    v,f,n=geometry(meshes)
    return BVHTree.FromPolygons(v.tolist(),f,all_triangles=True),n
tub=tree([m for m in o['Chassis'].children if m.get('source_index') in [0,22,27,28,32] or m.name.startswith('Headrest')])
halo=tree([m for m in o['Chassis'].children if m.name.startswith('Halo')])
head,faces,names=geometry(o['Helmet'].children)
pivot=np.array(o['Helmet'].matrix_world.translation)
C=Matrix(((1,0,0),(0,0,-1),(0,1,0)))
max_yaw=math.pi/10*.38;max_roll=.075
rows=[];hits=Counter();min_gap=1000.
for yaw in np.linspace(-max_yaw,max_yaw,13):
    for roll in np.linspace(-max_roll,max_roll,9):
        mat=C@Matrix.Rotation(yaw,3,'Y')@Matrix.Rotation(roll,3,'Z')@C.transposed()
        v=(head-pivot)@np.array(mat).T+pivot
        h=BVHTree.FromPolygons(v.tolist(),faces,all_triangles=True)
        overlap=h.overlap(tub[0]);halo_cross=h.overlap(halo[0])
        for i,j in overlap:hits[(names[i],tub[1][j])]+=1
        # Sample surface-to-arch distances. BVH overlap above uses all triangles.
        dist=1000*min(halo[0].find_nearest(pt)[3] for pt in v[::12])
        min_gap=min(min_gap,dist)
        rows.append([round(float(yaw),7),round(float(roll),7),len(halo_cross),len(overlap),round(dist,5)])
print('helmet',len(rows),'positions','minimum sampled halo distance mm',min_gap,'contacts',hits.most_common(12))
ok=not hits and all(row[2]==0 for row in rows)
doc=dict(axes='game local XYZ, yaw then roll matrix Ry @ Rz',columns=['yaw_rad','roll_rad','halo_intersections','cell_or_padding_intersections','sampled_halo_gap_mm'],rows=rows,
  minimum_sampled_halo_gap_mm=min_gap,passed=ok)
(base/('checks/helmet.json' if ok else 'work/helmet-failed.json')).write_text(json.dumps(doc,indent=1))
assert ok
