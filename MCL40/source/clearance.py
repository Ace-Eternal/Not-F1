"""2026-12-26 · Codex。沿用 W17 逐件 BVH，记录实际求值三角面对、原始片号及世界位置。"""
import json,os
from pathlib import Path
from collections import defaultdict
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
scene=bpy.context.scene
objs=scene.objects
ctl=objs['MCL40']
deps=bpy.context.evaluated_depsgraph_get()
cache={}
contacts=defaultdict(dict)
test_stats={}
def pose(**settings):
    for name,value in settings.items():ctl[name]=float(value)
    ctl.update_tag()
    bpy.context.view_layer.update()
def cloud(obj,moving):
    if not moving and obj.name in cache:return cache[obj.name]
    src=obj.evaluated_get(deps)
    m=src.data
    p=np.empty((len(m.vertices),3),'f')
    m.vertices.foreach_get('co',p.ravel())
    mat=np.asarray(src.matrix_world)
    w=p@mat[:3,:3].T+mat[:3,3]
    world=np.c_[w[:,0],w[:,2],-w[:,1]]
    t=np.empty((len(m.loop_triangles),3),'i')
    m.loop_triangles.foreach_get('vertices',t.ravel())
    tree=BVHTree.FromPolygons(world.tolist(),t.tolist(),all_triangles=True)
    ids=np.zeros(len(t),dtype='i')-1
    if 'component' in m.attributes and len(t)==len(m.polygons):
        m.attributes['component'].data.foreach_get('value',ids)
    record=tree,world,t,ids,world.min(0),world.max(0)
    if not moving:cache[obj.name]=record
    return record
def overlapping(a,b):return (a[-1]>=b[-2]).all() and (b[-1]>=a[-2]).all()
def label(obj,j):
    return (f"{obj.get('source_index',0):02d}.{j:03d} " if j>=0 else '')+obj.name
def compare(test,step,obj,a,other,b):
    if not overlapping(a,b):return
    pairs=a[0].overlap(b[0])
    if not pairs:return
    detail=defaultdict(list)
    for i,j in pairs:
        key=label(obj,a[3][i])+' / '+label(other,b[3][j])
        detail[key].append(i)
    for key,hit in detail.items():
        d=contacts[test].setdefault(key,dict(steps=[],max_pairs=0))
        d['steps'].append(step)
        if d['max_pairs']<len(hit):
            p=a[1][a[2][np.unique(hit)]].mean(1)*1e3
            d.update(max_pairs=len(hit),peak=step,center_mm=np.mean(p,axis=0).round(1).tolist(),
                     span_mm=np.r_[p.min(0),p.max(0)].round(1).tolist())
def nearby(obj,lo,hi):
    xyz=np.array([obj.matrix_world@Vector(p) for p in obj.bound_box])
    coords=np.c_[xyz[:,0],xyz[:,2],-xyz[:,1]]
    return (coords.min(0)<=hi).all() and (coords.max(0)>=lo).all()
def family(name):return set(x for x in objs[name].children_recursive if x.type=='MESH') if name in objs else set()
def run_check(name,active,stationary,lo,hi,keys,frames):
    obstacles=[o for o in stationary if nearby(o,lo,hi)]
    fixed={o:cloud(o,False) for o in obstacles}
    pts=[]
    for step,values in enumerate(frames):
        pose(**dict(zip(keys,values)))
        if name=='socket':
            # 轴和手轮一起旋转。每一帧同时对两侧取求值结果，避免用零舵时的快拆位置。
            fixed={o:cloud(o,True) for o in obstacles}
        low,high=np.full(3,99.),np.full(3,-99.)
        for o in active:
            a=cloud(o,True)
            low=np.minimum(low,a[-2]);high=np.maximum(high,a[-1])
            for other,b in fixed.items():
                compare(name,step,o,a,other,b)
        pts.append(np.r_[low,high].round(6).tolist())
    test_stats[name]=dict(keys=keys,poses=frames,moving=len(active),stationary=len(fixed),bounds_m=pts)
    for k,o in contacts[name].items():
        print(name,k,o['peak'],o['max_pairs'],o['center_mm'])
    print('BVH',name,len(frames),'samples',len(contacts[name]),'contacts',flush=True)
    cache.clear()
    pose(**dict.fromkeys(keys,0.))
def run():
    pose(Steer=0,Roll=0,Aero=0,Service=0,Upshift=0,Downshift=0,Clutch=0)
    all_geometry=family('Chassis')
    pivoting=set().union(*(family(k) for k in ('FrontFlapL','FrontFlapR','RearFlap','FrontRamL','FrontRamR','RearRam')))
    fixed=all_geometry-pivoting
    detail=int(os.getenv('SAMPLES','20'))
    phases=[[round(i/detail,6)] for i in range(detail+1)]
    tests=os.getenv('TESTS','front,rear,controls,pedals').split(',')
    if 'front' in tests:
        moving=set().union(*(family('Front'+s+t) for s in ('Flap','Ram') for t in ('L','R')))
        run_check('front',moving,fixed,[-.7,.04,-2.85],[.7,.465,-2.10],['Aero'],phases)
    if 'rear' in tests:
        run_check('rear',family('RearFlap')|family('RearRam'),fixed,[-.6,.66,1.88],[.6,1.083,2.38],['Aero'],phases)
    if 'pedals' in tests:
        moving=family('PedalL')|family('PedalR')
        run_check('pedals',moving,all_geometry-moving,[-.13,.32,-1.42],[.13,.64,-1.12],
                  ['Throttle','Brake'],[[i/detail,i/detail] for i in range(detail+1)])
    if 'socket' in tests:
        run_check('socket',family('Column'),family('Rack'),[-.055,.49,-.792],[.055,.641,-.744],
                  ['Steer'],[[float(i)] for i in np.linspace(-18,18,detail+1)])
    if 'controls' in tests:
        moving=family('Rack')|family('Column')
        phases=[[float(s),*v] for s in np.linspace(-18,18,detail+1) for v in ((0,0,0),(1,1,1))]
        run_check('controls',moving,all_geometry-moving,[-.19,.316,-1.06],[.19,.79,-.49],['Steer','Upshift','Downshift','Clutch'],phases)
    report={'tests':test_stats,'intersections':contacts}
    (ROOT/'checks'/os.getenv('REPORT','clearance.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    assert not any(contacts.values()),'Moving meshes intersect. See the report.'
if __name__=='__main__':run()
