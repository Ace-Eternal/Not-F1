"""在重载的工程中检测实际三角面。固定件缓存不随转向更新，手部使用变形后的求值网格。"""
import json
from pathlib import Path
from collections import defaultdict
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[1]
scene=bpy.context.scene
objs=scene.objects
ctl=objs['W17']
deps=bpy.context.evaluated_depsgraph_get()
cache={}
touch={k:defaultdict(list) for k in ('tyre','tyre_upright','glove_tub','cuff_gap','helmet','wing_contacts')}
locations={}


def pose(**settings):
    for name,value in settings.items():ctl[name]=float(value)
    ctl.update_tag()
    bpy.context.view_layer.update()


def tree(obj,moving=False):
    if not moving and obj.name in cache:return cache[obj.name]
    source=obj.evaluated_get(deps)
    m=source.data
    p=np.empty((len(m.vertices),3),'f')
    m.vertices.foreach_get('co',p.ravel())
    mat=np.array(source.matrix_world)
    world=p@mat[:3,:3].T+mat[:3,3]
    tris=np.empty((len(m.loop_triangles),3),'i')
    m.loop_triangles.foreach_get('vertices',tris.ravel())
    bvh=BVHTree.FromPolygons(world.tolist(),tris.tolist(),all_triangles=True)
    if not moving:cache[obj.name]=bvh
    return bvh


def compare(section,step,obj,others):
    tr=tree(obj,True)
    for other in others:
        pairs=tr.overlap(tree(other))
        if not pairs:continue
        key=obj.name+' / '+other.name
        touch[section][key].append([step,len(pairs)])
        if section=='wing_contacts' and (key not in locations or locations[key]['pairs']<len(pairs)):
            # 记录重叠三角面的形心，便于回查接触位置。它并非穿透深度。
            centers=[obj.matrix_world@obj.data.polygons[j].center for j in {p[0] for p in pairs}]
            q=np.mean(np.array(centers),axis=0).tolist()
            locations[key]=dict(sample=step,pairs=len(pairs),moving_face_center_m=[q[0],q[2],-q[1]])
    return tr


def nearby(obj,origin,margin):
    corners=[obj.matrix_world@Vector(c) for c in obj.bound_box]
    return all(min(a)-margin<b<max(a)+margin for a,b in zip(zip(*corners),origin))


pose(Steer=0,Roll=0,Service=0,Aero=0)
fixed=[q for q in objs['Chassis'].children if q.type=='MESH']
tub=[q for q in fixed if q.get('source_index') in (2,4,8,9,18) and nearby(q,Vector((0,.38,.61)),.45)]
for obj in objs['Helmet'].children:
    if obj.name.startswith(('Visor • iridium','Helmet • shell','Helmet crown','Visor band')):
        compare('helmet',0,obj,tub)
for tag in ('FL','FR','RL','RR'):
    hub=objs['King'+tag].matrix_world.translation
    candidates=[q for q in fixed if nearby(q,hub,.434)]
    tyres=[o for o in objs['Carrier'+tag].children if 'tread' in o.name or 'sidewall' in o.name]
    assert len(tyres)==3
    for deg in range(-18,19) if tag[0]=='F' else [0]:
        pose(Steer=deg)
        for tire in tyres:compare('tyre',deg,tire,candidates)
    pose(Steer=0)
    shrouds=[q for q in objs['King'+tag].children if q.type=='MESH' and q.get('source_index') is not None]
    for tire in tyres:compare('tyre_upright',0,tire,shrouds)
    print(tag,'fixed',len(candidates),'tyre pairs',len(touch['tyre']),flush=True)

# 袖口末端和手腕必须在每个转角都有重叠，不能出现可见断口。
for side in ('L','R'):
    glove=next(q for q in objs['Hand'+side].children if q.type=='MESH')
    sleeve=next(q for q in objs['Sleeve'+side].children if 'gauntlet' in q.name)
    for deg in range(-18,19):
        pose(Steer=deg,Upshift=abs(deg)/18,Downshift=abs(deg)/18,Aero=abs(deg)/18)
        g=compare('glove_tub',deg,glove,tub)
        binding=next(q for q in objs['Sleeve'+side].children if 'inner cuff' in q.name)
        if not (g.overlap(tree(sleeve,True)) or g.overlap(tree(binding,True))):touch['cuff_gap'][side].append(deg)
    print('hand',side,'gap',touch['cuff_gap'],flush=True)

# 翼端轴承及原有支座允许接触，记录全行程接触对，另行区分主翼穿透与设计连接。
pose(Steer=0,Upshift=0,Downshift=0)
for key in ('FrontFlapL','FrontFlapR','RearFlap'):
    hub=objs[key].matrix_world.translation
    candidates=[q for q in fixed if q.get('source_index') is not None and nearby(q,hub,.61)]
    for step in range(21):
        pose(Aero=step/20)
        for o in objs[key].children:
            if o.get('source_index') is not None:compare('wing_contacts',step,o,candidates)
    print(key,len(touch['wing_contacts']),flush=True)
pose(Aero=0)
extra=[k for k,v in touch['wing_contacts'].items() if v[0][0]!=0]
report={'steer_deg':[-18,18,1],'aero_samples':21,'contact_pairs':touch,'wing_locations':locations,'new_wing_pairs':extra}
(ROOT/'checks/clearance.json').write_text(json.dumps(report,indent=1,ensure_ascii=False),encoding='utf-8')
for group,items in touch.items():print(group,{k:len(v) for k,v in items.items()})

assert not extra,extra
for section,items in touch.items():
    if section!='wing_contacts':assert not items,(section,items)
