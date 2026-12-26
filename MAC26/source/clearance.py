"""在重载的 Blender 工程上逐度扫描轮胎与固定件、活动翼型及安全弧。"""
import bpy as b,json,numpy as np
from functools import lru_cache
from mathutils.kdtree import KDTree
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from pathlib import Path
s=b.context.scene
root=s.objects['MAC26']
dest=Path(__file__).resolve().parents[1]/'checks/clearance.json'
def pose(key,value):
    root[key]=float(value);root.update_tag();b.context.view_layer.update()
def box(o):
    corners=[o.matrix_world@V(c) for c in o.bound_box]
    return [(min(c),max(c)) for c in zip(*corners)]
def near(obj,center,gap):
    return all(lo-gap<q<hi+gap for (lo,hi),q in zip(box(obj),center))
def tree(o):
    m=o.matrix_world
    return BVHTree.FromPolygons([m@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
pose('Steer',0);pose('Aero',0)
fixed={o:tree(o) for o in s.objects if o.type=='MESH' and o.parent and o.parent.name=='Chassis'}
data={'steering_degrees':list(range(-18,19)),'tyres':{},'cover':{},'helmet':{},'wing_contacts':{},'count':{}}
def report(field,moving,other,pairs,value):
    if not pairs:return
    name=moving.name+' / '+other.name
    data[field].setdefault(name,[]).append([value,len(pairs)])
for t in ('FL','FR','RL','RR'):
    king=s.objects['King'+t];center=s.objects['Camber'+t].matrix_world.translation
    candidates=[o for o in fixed if near(o,center,.505)]
    stationary=[o for o in s.objects['Fairing'+t].children if o.type=='MESH']+[o for o in king.children if o.type=='MESH']
    tyres=[o for o in s.objects['Carrier'+t].children if 'tread' in o.name or 'sidewall' in o.name or 'mould rib' in o.name]
    data['count'][t]=[len(tyres),len(candidates),len(stationary)]
    for deg in data['steering_degrees'] if t[0]=='F' else [0]:
        pose('Steer',deg)
        for tire in tyres:
            test=tree(tire)
            for other in candidates:report('tyres',tire,other,test.overlap(fixed[other]),deg)
            if not deg:
                for other in stationary:report('cover',tire,other,test.overlap(tree(other)),deg)
    pose('Steer',0)
    print(t, data['count'][t],list(data['tyres']),flush=True)
for o in s.objects['Helmet'].children:
    if o.type=='MESH' and o.name.startswith(('Helmet • shell','Visor • iridium','Visor • brow','Helmet crown')):
        test=tree(o)
        for other in fixed:report('helmet',o,other,test.overlap(fixed[other]),0)
# 只按物体统计会把几个翼架合在一起。以原始三角面重心回查固定端的区域号。
data['joint_regions']={}
@lru_cache(None)
def lookup(k):
    src=np.load(dest.parents[1]/'work'/f'{k:02d}.npz')
    centers=src['pos'][src['tri']].mean(axis=1)
    lookup=KDTree(len(centers))
    for c,i in zip(centers,src['index']):
        lookup.insert((c[0],-c[2],c[1]+.04),int(i))
    lookup.balance()
    return lookup
@lru_cache(None)
def joint(obj,j):
    k=obj['source_index']
    pos=obj.matrix_world@obj.data.polygons[j].center
    _,region,dist=lookup(k).find(pos)
    assert dist<.00001,(k,dist)
    return f'{k:02d}.{region:03d}'
for group in ('FrontFlapL','FrontFlapR','RearFlap'):
    target=s.objects[group]
    # 记录主翼与固定表面的交叉，接合缝及连杆单独解释。
    planes=[o for o in target.children if o.type=='MESH' and o.get('source_index') in (1,3,4)]
    nearby=[o for o in fixed if near(o,target.matrix_world.translation,.65) and o.get('source_index') in (1,2,3,4,6,8)]
    for step in range(21):
        pose('Aero',step/20)
        for o in planes:
            test=tree(o)
            for other in nearby:
                pairs=test.overlap(fixed[other])
                report('wing_contacts',o,other,pairs,step)
                for region in {joint(other,j) for i,j in pairs}:
                    key=group+' / '+region
                    samples=data['joint_regions'].setdefault(key,[0]*21)
                    samples[step]+=sum(joint(other,j)==region for i,j in pairs)
pose('Aero',0)
dest.write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf8')
print('Checking',dest)
for k in ('tyres','cover','helmet','wing_contacts'):
    print(k,{key:[v[0],v[-1]] for key,v in data[k].items()})
print('Joint regions: ',{k:[v[0],max(v),v[-1]] for k,v in data['joint_regions'].items()})
if data['tyres'] or data['cover'] or data['helmet']:raise RuntimeError('查看 clearance.json，修正无意相交。')
