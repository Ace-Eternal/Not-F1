"""关闭自动脚本后重载工程，验证方向、行程、转向、接缝和外部资源。"""
import json
import math
from pathlib import Path

import bpy as b
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

s=b.context.scene
o=s.objects
r=o['MAC26']
base=Path(__file__).resolve().parents[1]
props='Steer Roll Aero Brake Throttle Upshift Downshift Service'.split()
assert r.parent is None and all(k in r for k in props)
assert all(i.packed_file for i in b.data.images if i.source=='FILE' and i.users>0)
data=dict(meshes=sum(x.type=='MESH' for x in o),cameras=[x.name for x in o if x.type=='CAMERA'],
          packed=[i.name for i in b.data.images if i.source=='FILE' and i.packed_file],
          properties=props,steering=[],aero=[],wheels={},fingers=[])
assert len(data['packed'])>=32 and len(data['cameras'])>=24

def pose(**options):
    for key,value in options.items():
        r[key]=float(value)
    r.update_tag()
    b.context.view_layer.update()

def xyz(name):
    return o[name].matrix_world.translation.copy()

def child(group,part):
    return next(n for n in o[group].children if part in n.name)

def close(a,b,acc=1.e-5):
    assert abs(a-b)<acc,(a,b)

def coords(obj):
    evaluated=obj.evaluated_get(b.context.evaluated_depsgraph_get())
    points=np.empty((len(evaluated.data.vertices),3),'f')
    evaluated.data.vertices.foreach_get('co',points.ravel())
    return points

def contact(a,g):
    # 局部顶点按当前姿态变换后，检查手套和袖口有无断开的空隙。
    def tree(x):
        raw=coords(x)
        m=np.asarray(x.matrix_world)
        points=raw@m[:3,:3].T+m[:3,3]
        return BVHTree.FromPolygons(points.tolist(),[p.vertices[:] for p in x.data.polygons])
    hand=tree(g)
    # 指端袖口比手腕宽。检查袖口圆心是否在手套封闭曲面内，不能只数三角面交线。
    rim=coords(a)[-45:-1]
    centre=a.matrix_world@Vector(rim.mean(0))
    hit,normal,_,distance=hand.find_nearest(centre)
    inside=(hit-centre).dot(normal)>0
    return [len(tree(a).overlap(hand)),float(distance if inside else -distance)]

def wrist(side):
    return contact(child('Sleeve'+side,'flared'),child('Hand'+side,'Racing glove'))

pose(**dict.fromkeys(props,0.))
# 肩带应完整覆盖胸前，测量外层表面到赛车服的距离，避免藏入椭球。
chest=child('SuitTorso','Suit • torso')
body=BVHTree.FromPolygons(coords(chest).tolist(),[p.vertices[:] for p in chest.data.polygons])
data['harness']=[]
for web in o['SuitTorso'].children:
    if not web.name.startswith('Harness • shoulder web'):continue
    values=[]
    for p in coords(web):
        hit,normal,_,distance=body.find_nearest(p)
        values.append(distance if (Vector(p)-hit).dot(normal)>0 else -distance)
    data['harness'].append([min(values),max(values)])
    assert .002<min(values)<.008 and max(values)<.012,(web.name,min(values),max(values))
assert len(data['harness'])==2
for tag in ('FL','FR','RL','RR'):
    tire=child('Carrier'+tag,'tread')
    road=min((tire.matrix_world@v.co).z for v in tire.data.vertices)
    close(road,0)
    close((xyz('Carrier'+tag)-xyz('Camber'+tag)).length,0)
    assert child('Camber'+tag,'machined bridge') and child('Spin'+tag,'helical thread')
    data['wheels'][tag]=dict(ground_m=road,neutral=list(xyz('Carrier'+tag)))
for deg in range(-18,19):
    pose(Steer=deg,Roll=5*deg,Upshift=abs(deg)/18,Downshift=1-abs(deg)/18)
    angle=math.radians(deg)
    rack=1.4*math.atan(6.57*angle)
    close(o['Rack'].rotation_euler.y,rack)
    result={'degrees':deg,'rack':rack}
    for sign,side in ((-1,'L'),(1,'R')):
        steer=-math.atan(math.tan(angle)/(1-sign*.772688*math.tan(angle)/3.400071))
        close(o['KingF'+side].rotation_euler.z,steer)
        close(o['SpinF'+side].rotation_euler.x,-5*angle)
        close((xyz('Hand'+side)-xyz('Rack')).length,0)
        shift=r['Upshift' if sign>0 else 'Downshift']
        close(o['Paddle'+side].rotation_euler.y,sign*.23*shift)
        glove=child('Hand'+side,'Racing glove')
        close(glove.data.shape_keys.key_blocks['Index • lever'].value,shift)
        result[side]=[steer,wrist(side)]
        assert result[side][1][1]>.008,result
    data['steering'].append(result)
    if deg%9==0:print('STEER',result,flush=True)
pose(Steer=0,Roll=0,Upshift=0,Downshift=0)
planes=['FrontFlapL','FrontFlapR','RearFlap']
anchors={}
for name in planes:
    parts=[p for p in o[name].children if p.get('source_index') in (1,3,4)]
    anchors[name]=min((p.matrix_local@v.co for p in parts for v in p.data.vertices),key=lambda q:q.y)
    assert all(p.parent==o[name] for p in parts)
    if name=='RearFlap':
        # 04.008 和 04.015 共用一套材质和铰链，按两个来源的面数检查。
        assert sum(len(p.data.polygons) for p in parts if p.get('source_index')==4)==76+60
assert all(p.parent==o['Chassis'] for p in o if p.get('source_index')==2)
base_button=o['AeroButton'].location.y
for step in range(21):
    t=step/20
    pose(Aero=t,Throttle=t,Brake=1-t,Upshift=t,Downshift=t)
    for side in 'LR':
        close(o['FrontFlap'+side].rotation_axis_angle[0],t*.138754)
    close(o['RearFlap'].rotation_euler.x,t*.18326)
    z=[(o[name].matrix_world@anchors[name]).z for name in planes]
    data['aero'].append([t,*z])
    close(o['PedalR'].rotation_euler.x,-.079*t)
    close(o['AnkleL'].rotation_euler.x,-.178*(1-t))
    close(o['PedalL'].rotation_euler.x,-.089*(1-t))
    close(o['AnkleR'].rotation_euler.x,-.16*t)
    close(o['AeroButton'].location.y-base_button,.00123*max(0,(t-.72)/.28))
    hand=child('HandR','Racing glove')
    close(hand.data.shape_keys.key_blocks['Thumb • switch'].value,t)
    p=coords(hand)
    button=np.asarray(o['AeroButton'].location)-[0,.00237,0]
    d=np.linalg.norm(p-button,axis=1).min()
    data['fingers'].append([t,float(d)])
assert d<.003,d
assert np.all(np.diff(np.asarray(data['aero'])[:,1:],axis=0)<0),data['aero']
print('AERO',data['aero'][0],data['aero'][-1],flush=True)
pose(**dict.fromkeys(props,0.))
fixed={t:child('Camber'+t,'machined bridge').matrix_world.copy() for t in data['wheels']}
for step in range(11):
    pose(Service=step/10,Roll=36*step)
    for tag in data['wheels']:
        close((xyz('Carrier'+tag)-xyz('Camber'+tag)).length,.067*step)
        assert child('Camber'+tag,'machined bridge').matrix_world==fixed[tag]
        close((xyz('Spin'+tag)-xyz('Camber'+tag)).length,0)
data['service_m']=.67
pose(**dict.fromkeys(props,0.))
drivers=[(target.name,a) for target in [*o,*b.data.shape_keys]+[m.node_tree for m in b.data.materials if m.node_tree] if target.animation_data for a in target.animation_data.drivers]
invalid=[(name,a.data_path) for name,a in drivers if not a.driver.is_valid]
assert not invalid,invalid[:4]
data.update(invalid_drivers=invalid,drivers=len(drivers))
(base/'checks/blend.json').write_text(json.dumps(data,indent=1,ensure_ascii=False),encoding='utf8')
print('MAC26_CHECK',data['meshes'],len(data['packed']),len(data['cameras']),len(drivers),len(data['steering']),len(data['aero']))
