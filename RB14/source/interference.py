"""Evaluate nonadjacent mechanical surfaces after actual driver transforms."""
import bpy as b,json
from mathutils.bvhtree import BVHTree
from pathlib import Path
s=b.context.scene
root=s.objects['RB14']
def surface(parts):
    pts=[];polys=[];ids=[]
    for part in parts:
        m=part.data
        k=len(pts);M=part.matrix_world
        pts.extend(M@v.co for v in m.vertices)
        for tri in m.loop_triangles:
            polys.append(tuple(k+v for v in tri.vertices))
            ids.append(part.name)
    return BVHTree.FromPolygons(pts,polys,all_triangles=True),ids
def overlap(a,b):
    aa,na=a;bb,nb=b;found={}
    for i,j in aa.overlap(bb):
        k=na[i]+' / '+nb[j]; found[k]=found.get(k,0)+1
    return found
body=surface([o for o in s.objects['Chassis'].children if o.type=='MESH' and o.get('source_index',-1) in [0,1,247,248,254,255,258,259,275,276,262,294,174,292]])
report={}
for steer in [-18,-12,0,12,18]:
    root['Steer']=float(steer);root.update_tag();b.context.view_layer.update()
    for side in 'LR':
        rim=s.objects['CarrierF'+side]
        tire=surface([o for o in rim.children if o.type=='MESH' and o.active_material.name in ['Sidewall','Slick']])
        report[str(steer)+side]=overlap(tire,body)
for i in [0,.25,.5,.75,1.]:
    root['Aero']=float(i);root.update_tag();b.context.view_layer.update()
    flap=surface([o for o in s.objects['RearFlap'].children if o.type=='MESH' and o.get('source_index',-1) in [132,262]])
    report['flap'+str(i)]=overlap(flap,body)
path=Path(__file__).resolve().parents[1]/'checks'/(Path(b.data.filepath).stem+'-clearance.json')
path.write_text(json.dumps(report,indent=2))
print('CLEARANCE',report)
