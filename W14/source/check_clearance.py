"""Codex · 2026-12-26。Blender 保存后评估真实驱动。轮胎与固定件为完整几何，无包围盒替代。"""
import bpy as b
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Matrix
from pathlib import Path
from math import radians
import json,os
root=Path(__file__).resolve().parents[1]
scene=b.context.scene
car=scene.objects['W14']
nodes=scene.objects
dg=b.context.evaluated_depsgraph_get()
src={o['source_index']:o for o in nodes if 'source_index' in o and 'source_island' not in o}
stops={o['source_island']:o for o in nodes if o.get('source_index')==99 and 'source_island' in o}
assert set(stops)=={5,6,7}
def pose(**values):
    for k in ('Steer','DRS','Roll','Service','Upshift','Downshift','Brake'):
        car[k]=float(values.get(k,0))
    car.update_tag()
    b.context.view_layer.update()
def meshes(name):
    return [obj for obj in nodes[name].children_recursive if obj.type=='MESH']
def mesh(o):
    o=o.evaluated_get(dg)
    data=o.data
    m=np.asarray(o.matrix_world)
    pts=np.empty((len(data.vertices),3),'f')
    data.vertices.foreach_get('co',pts.ravel())
    p=pts@m[:3,:3].T+m[:3,3]
    triangles=np.empty((len(data.loop_triangles),3),'i')
    data.loop_triangles.foreach_get('vertices',triangles.ravel())
    return p,triangles
def tree(obs):
    vertices,faces=[],[]
    offset=0
    for o in obs:
        p,f=mesh(o)
        vertices.append(p)
        faces.append(f+offset)
        offset+=len(p)
    p=np.concatenate(vertices)
    return BVHTree.FromPolygons(p.tolist(),np.concatenate(faces).tolist(),all_triangles=True),p
def checkhits(a,targets):
    return {name:len(h) for name,other in targets.items() if (h:=a.overlap(other))}
def parttrees(obs):return {o.name:tree([o])[0] for o in obs}
pose()
fixed=[o for o in nodes if o.parent and o.parent.name in ('Chassis','Harness') and o.type=='MESH']+list(stops.values())
fixedtrees=parttrees(fixed)
print('fixed parts',len(fixed),flush=True)
visor=tree([o for o in meshes('Helmet') if 'Visor' in o.name])[0]
helmet=tree(meshes('Helmet'))[0]
head={'shell':checkhits(helmet,fixedtrees),'visor':checkhits(visor,fixedtrees)}
print('Helmet',head,flush=True)
records=[]
treads={tag:[o for o in meshes('Carrier'+tag) if 'tread' in o.name or 'sidewall' in o.name or 'mould rib' in o.name] for tag in ('FL','FR','RL','RR')}
support={}
for tag in treads:
    assert len(treads[tag])==7
    # 挡流板随主销而转，和轮胎只有相对滚转；用各自的转向节子组单独检查。
    side=[o for o in meshes('King'+tag) if o.parent.name in ('King'+tag,'Axle'+tag)]
    support[tag]=checkhits(tree(treads[tag])[0],parttrees(side))
print('Knuckles',support,flush=True)
step=int(os.getenv('DEGREE_STEP','1'))
for command in list(range(-18,19,step)):
    pose(Steer=command)
    for tag in (treads if command==0 else ('FL','FR')):
        tyre,points=tree(treads[tag])
        hits=checkhits(tyre,fixedtrees)
        if hits:print('TYRE',tag,command,hits,flush=True)
        records.append(dict(tag=tag,angle=command,road_mm=float(1000*points[:,2].min()),collisions=hits))
print('Tyres',len(records),'max pavement residual (mm)',max(abs(d['road_mm']) for d in records),flush=True)
hands=[]
for command in range(-18,19,step):
    pose(Steer=command)
    for side in 'LR':
        hand=tree(meshes('Hand'+side))[0]
        sleeve=[o for o in meshes('Sleeve'+side) if 'flared' in o.name]
        cuff=tree(sleeve)[0]
        gauntlet=tree([o for o in meshes('Sleeve'+side) if 'Nomex' in o.name])[0]
        wrist=len(cuff.overlap(hand))
        fabric=len(cuff.overlap(gauntlet))
        exterior=checkhits(hand,fixedtrees)
        hits=len(hand.overlap(visor))
        belts=tree([src[idx] for idx in (43,44,172)])[0]
        if cuff.overlap(belts) or gauntlet.overlap(belts):exterior['Harness']=len(cuff.overlap(belts))+len(gauntlet.overlap(belts))
        if exterior or not wrist or not fabric or hits:
            print('GRIP',side,command,wrist,fabric,exterior,hits,flush=True)
        hands.append(dict(tag=side,angle=command,wrist=wrist,cuff=fabric,surround=exterior,visor=hits))
print('Wrist',len(hands),'min overlaps',min(r['wrist'] for r in hands),min(r['cuff'] for r in hands),flush=True)
# 游戏以 Y 向上。映射回 Blender 后，偏航绕 Z、自转侧倾绕负 Y。增加两个方向的极限值。
pilot=nodes['Helmet']
basis=pilot.matrix_basis.copy()
look=[]
for command in range(-18,19,step):
    pose(Steer=command)
    gloved=tree(meshes('HandL')+meshes('HandR'))[0]
    for roll in (-.075,-.0375,0.,.0375,.075):
        yaw=-.38*radians(command)
        pilot.matrix_basis=basis@Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(-roll,4,'Y')
        b.context.view_layer.update()
        skull=tree(meshes('Helmet'))[0]
        glass=tree([o for o in meshes('Helmet') if 'Visor' in o.name])[0]
        hits=checkhits(skull,fixedtrees)
        if hits:print('HELMET',command,roll,hits,flush=True)
        look.append(dict(steer=command,yaw=yaw,roll=roll,collisions=hits,
                         hands=len(skull.overlap(gloved)),visor=len(glass.overlap(gloved))))
pilot.matrix_basis=basis
pose()
print('Helmet motion',len(look),'poses',flush=True)
service=[]
centres={tag:nodes['Spin'+tag].matrix_world.translation.copy() for tag in treads}
for sample in range(11):
    pose(Service=sample/10)
    for tag in treads:
        arbor=nodes['Spin'+tag].matrix_world.translation
        hub=nodes['Carrier'+tag].matrix_world.translation
        assert (arbor-centres[tag]).length<2e-6
        assert abs((arbor-hub).length-sample*.071)<2e-6
        tyre=tree(treads[tag])[0]
        hits=checkhits(tyre,fixedtrees)
        if hits:print('SERVICE',tag,sample,hits,flush=True)
        service.append(dict(tag=tag,travel=(arbor-hub).length,collisions=hits))
print('Tyre service',len(service),'poses',flush=True)
pose()
# 在靠近关闭点加密采样。限位块与底座保持相接，活动片和贴花均应可完整通过。
surfaces={k:tree([src[k]])[0] for k in (95,99,102)}
for area,o in stops.items():
    block=tree([o])[0]
    assert block.overlap(surfaces[99]),area
    surfaces['99.'+str(area)]=block
contacts=[]
angles=sorted({i/10 for i in range(301)}|{.001,.005,.01,.02,.05})
for degree in angles:
    pose(DRS=degree/30)
    for k in (97,98):
        wing=tree([src[k]])[0]
        for j,m in surfaces.items():
            pairs=wing.overlap(m)
            if not pairs:continue
            row=dict(angle=degree,mesh=k,against=j,overlaps=len(pairs))
            contacts.append(row)
            print('DRS',row,flush=True)
pose()
print('DRS',len(angles),'poses',len(contacts),'intersections')
out=dict(fixed=len(fixed),turning=records,knuckles=support,wing_steps=len(angles),contacts=contacts,
         head=head,wrist=hands,look=look,service=service)
(root/'checks/clearance.json').write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding='utf-8')
if step==1:
    assert all(not rec['collisions'] and abs(rec['road_mm'])<.1 for rec in records)
    assert not any(support.values())
    assert not head['visor'] and not head['shell']
    assert all(not row['collisions'] and not row['hands'] and not row['visor'] for row in look)
    assert all(not row['collisions'] for row in service)
    assert all(row['wrist'] and row['cuff'] and not row['surround'] and not row['visor'] for row in hands)
    assert not contacts,contacts[:5]
