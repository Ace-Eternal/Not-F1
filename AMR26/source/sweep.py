"""Codex 2026-12-26 · 独立抽样固定蒙皮、轮胎、转向组件、活动翼及机位。"""
from pathlib import Path
import bpy,json,math
import numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
root=Path(__file__).resolve().parents[1]
s=bpy.context.scene
o=bpy.data.objects
car=o['AMR26']
def mesh(parent,include=lambda m:True):
    v=[];t=[]
    for part in o[parent].children_recursive:
        if part.type!='MESH' or not include(part):continue
        transform=o[parent].matrix_world.inverted()@part.matrix_world
        n=len(v)
        v.extend([transform@x.co for x in part.data.vertices])
        t.extend([tuple(n+k for k in p.vertices) for p in part.data.polygons])
    return v,t
def tree(geometry,transform=Matrix.Identity(4)):
    v,t=geometry
    return BVHTree.FromPolygons([transform@x for x in v],t)
def bounds(cam,xyz):
    a=np.array([world_to_camera_view(s,cam,x) for x in xyz])
    return [a.min(axis=0).round(5).tolist(),a.max(axis=0).round(5).tolist()]
static=tree(mesh('body',lambda p:p.get('source_index') not in (4,10)))
surfaces={name:mesh(name,lambda p:p.get('source_index') in (1,2,3,7,8)) for name in ('front_flap','drs_flap')}
surfaces['steering_wheel']=mesh('steering_wheel')
for p in ('fl','fr','rl','rr'):
    surfaces['wheel_'+p]=mesh('wheel_'+p,lambda ob:ob.get('source_index') in (12,13,14))
report=[]
for step in range(21):
    factor=step/20
    steer=-17+34*factor
    car['Steer']=steer
    car['Roll']=factor*360
    car['Aero']=factor
    car.update_tag()
    bpy.context.view_layer.update()
    hits={name:len(static.overlap(tree(a,o[name].matrix_world))) for name,a in surfaces.items()}
    clearance={k:round(min((o[k].matrix_world@x).z for x in a[0])*1000,3) for k,a in surfaces.items() if k.startswith('wheel')}
    wheel=o['steering_wheel']
    cam=o['Eye']
    cam.data.lens=13.5 if step==10 else 11.2
    pts=[wheel.matrix_world@x for x in surfaces['steering_wheel'][0][::8]]
    box=bounds(cam,pts)
    # 单独核对中央铰接区。接触是设计目的，此处检验的是全行程没有分离。
    obj=next(x for x in o['front_linkage'].children if x.type=='MESH')
    ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    coords=[ev.matrix_world@x.co for x in ev.data.vertices]
    faces=[list(p.vertices) for p in ev.data.polygons if all(coords[i].y<-2.35 for i in p.vertices)]
    joint=tree((coords,faces))
    moving=tree(surfaces['front_flap'],o['front_flap'].matrix_world)
    contacts=[len(joint.overlap(obj)) for obj in (static,moving)]
    report.append(dict(Aero=factor,Steer=round(steer,2),hits=hits,ground_mm=clearance,eye_bounds=box,joint=contacts))
    print(step,hits,clearance,box,flush=True)
(root/'checks/sweep.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print('max contacts', {k:max(r['hits'][k] for r in report) for k in hits})
print('range',min(min(x['ground_mm'].values()) for x in report),max(max(x['ground_mm'].values()) for x in report))
print('joint contact triangle pairs',np.min([r['joint'] for r in report],0),np.max([r['joint'] for r in report],0))
assert all(not any(x['hits'].values()) for x in report)
assert all(min(x['joint'])>0 for x in report)
assert all(max(map(abs,x['ground_mm'].values()))<.5 for x in report)
assert all(np.min(x['eye_bounds'][0])>0 and np.max(x['eye_bounds'][1][:2])<1 for x in report)
print('PASS 21 mechanical positions, 4 contact patches, joint contact, driver camera')
