"""Codex · 2026-12-26。重载已保存的工程，在方向盘局部坐标系内以毫米核查触点。"""
from pathlib import Path
import json,os,numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

objects=bpy.data.objects
graph=bpy.context.evaluated_depsgraph_get()
car=objects['W14']
rack=objects['Rack']

def shape(items,world_to_rack):
    points=[];faces=[]
    for original in items:
        item=original.evaluated_get(graph)
        m=world_to_rack@item.matrix_world
        offset=len(points)
        points.extend(1000*(m@v.co) for v in item.data.vertices)
        faces.extend(tuple(offset+i for i in face.vertices) for face in item.data.polygons)
    return BVHTree.FromPolygons(points,faces),faces

def meshes(group):
    return [o for o in group.children_recursive if o.type=='MESH']

def gap(a,b):

    tested=[v for v in b if a.find_nearest(v,40.)[0] is not None]
    if not tested:return 999.
    return min(a.find_nearest(v)[-1] for v in tested)

def points(group,m):
    for obj in meshes(group):
        item=obj.evaluated_get(graph)
        to_rack=m@item.matrix_world
        yield from (1000*(to_rack@v.co) for v in item.data.vertices)

for field in ('Steer','Brake','Throttle','Upshift','Downshift','DRS'):
    car[field]=0.
car.update_tag()
bpy.context.view_layer.update()
control=[o for o in meshes(rack) if o.parent.name not in ('HandL','HandR','PaddleL','PaddleR','DRSButton')]

for side in 'LR':
    obj=meshes(objects['Hand'+side])[0]
    data=obj.data
    assert len(data.vertices)-len(data.edges)+len(data.polygons)==2
    count=[0]*len(data.edges)
    for loop in data.loops:count[loop.edge_index]+=1
    assert min(count)==max(count)==2
    assert len(data.uv_layers)==1
    bounds=[k for pair in data.uv_layers[0].uv for k in pair.vector]
    print('UV',min(bounds),max(bounds))
    assert min(bounds)>=0 and max(bounds)<=1
    print(side,len(data.vertices),'vertices. Closed and UV checked.')


fixed=shape(control,rack.matrix_world.inverted())[0]
hands=[]
steps=int(os.getenv('HAND_STEPS','20'))
for frame in range(steps+1):
    t=frame/steps
    car['Upshift']=t
    car['Downshift']=t
    car['DRS']=t
    car.update_tag()
    bpy.context.view_layer.update()
    m=rack.evaluated_get(graph).matrix_world.inverted()
    cap=shape(meshes(objects['DRSButton']),m)[0]
    for side in 'LR':
        hand=objects['Hand'+side]
        paddle=objects['Paddle'+side]
        tree,faces=shape(meshes(hand),m)
        verts=list(points(hand,m))
        hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(faces[i]).intersection(faces[j])]
        blade=shape(meshes(paddle),m)[0]
        stats=dict(frame=frame,side=side,self_hits=len(hits))
        for label,other in [('grip',fixed),('paddle',blade),('button',cap)]:
            pairs=tree.overlap(other)
            stats[label]=len(pairs)
            if pairs and frame in (0,steps//2,steps):
                xyz=np.array([verts[k] for i,j in pairs for k in faces[i]])[:,[0,2,1]]*[1,1,-1]
                print('CONTACT',side,t,label,len(pairs),xyz.min(0).round(2),xyz.max(0).round(2))
                targets=control if label=='grip' else meshes(paddle if label=='paddle' else objects['DRSButton'])
                print('PARTS',[(ob.name,len(pair)) for ob in targets if (pair:=tree.overlap(shape([ob],m)[0]))])
        pad=[v for v in verts if v.y>20 and v.z>33 and abs(v.x)<142]
        stats['finger_mm']=gap(blade,pad)
        if side=='R':
            stats['thumb_mm']=gap(cap,[v for v in verts if v.z>30 and v.y<-16 and v.x<114])
        hands.append(stats)
        print('POSE',stats,flush=True)
for key in ['self_hits','grip','paddle','button','finger_mm','thumb_mm']:
    values=[v[key] for v in hands if key in v]
    print(key,min(values),max(values),'end',values[-1])
(Path(__file__).resolve().parents[1]/'checks/hands.json').write_text(json.dumps(hands,indent=2),encoding='utf-8')
assert not any(row[k] for row in hands for k in ('self_hits','grip','paddle','button'))
assert max(row['finger_mm'] for row in hands)<.55 and hands[-1]['thumb_mm']<.5
