"""Contact tests for the W11. Use Blender -b W11.blend --python-exit-code 2
--python W11/source/check_hands.py. Evaluates the saved rig after reload.
Distances are measured in the steering frame in millimetres.
"""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

objects=bpy.data.objects
graph=bpy.context.evaluated_depsgraph_get()
car=objects['W11']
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
    # A true contact point on an edge may be closer than these vertices.
    tested=[v for v in b if a.find_nearest(v,3.)[0] is not None]
    assert tested
    return min(a.find_nearest(v)[-1] for v in tested)

def points(group,m):
    for obj in meshes(group):
        item=obj.evaluated_get(graph)
        to_rack=m@item.matrix_world
        yield from (1000*(to_rack@v.co) for v in item.data.vertices)

for field in ('Steer','Rack pull','Brake','Throttle','Upshift','Downshift','Flap'):
    car[field]=0.
car.update_tag()
bpy.context.view_layer.update()
control=[o for o in meshes(rack) if o.parent.name not in ('HandL','HandR','PaddleL','PaddleR','DRSButton')]
# Every edge is shared by two faces, including the webs of all the fingers.
for side in 'LR':
    obj=meshes(objects['Hand'+side])[0]
    data=obj.data
    assert len(data.vertices)-len(data.edges)+len(data.polygons)==2
    count=[0]*len(data.edges)
    for loop in data.loops:count[loop.edge_index]+=1
    assert min(count)==max(count)==2
    assert len(data.uv_layers)==1
    assert all(0<=k<=1 for pair in data.uv_layers[0].uv for k in pair.vector)
    print(side,len(data.vertices),'vertices. Closed and UV checked.')

fixed=shape(control,rack.evaluated_get(graph).matrix_world.inverted())[0]
extremes={'L':[],'R':[]}
for frame in range(21):
    t=frame/20
    car['Upshift']=t;car['Downshift']=t
    car['Rack pull']=t;car['Flap']=t
    car.update_tag()
    bpy.context.view_layer.update()
    m=rack.evaluated_get(graph).matrix_world.inverted()
    button=objects['DRSButton']
    for side in 'LR':
        hand=objects['Hand'+side]
        paddle=objects['Paddle'+side]
        tree,faces=shape(meshes(hand),m)
        hits=[(i,j) for i,j in tree.overlap(tree) if not set(faces[i]).intersection(faces[j])]
        assert not hits,('self intersection',side,t,hits[:4])
        for label,other in [('grip, controls and bezel',fixed),('paddle',shape(meshes(paddle),m)[0]),
                            ('DRS',shape(meshes(button),m)[0])]:
            hits=tree.overlap(other)
            assert not hits,('penetration',side,label,t,len(hits))
        # The tip remains in reach of the lever while it moves.
        blade=shape(meshes(paddle),m)[0]
        pad=[v for v in points(hand,m) if v.y>23 and v.z>18 and abs(v.x)<145]
        distance=gap(blade,pad)
        assert distance<.55,(side,t,distance)
        extremes[side].append(distance)
        if side=='R' and frame==20:
            cap=shape(meshes(button),m)[0]
            clearance=gap(cap,[v for v in points(hand,m) if v.z>35 and v.y<0])
            assert clearance<.5,clearance
            print('Button contact, mm',round(clearance,3))
for s,d in extremes.items():
    print('Paddle',s,'mm',round(min(d),3),round(max(d),3))
print('Both gloves passed, 21 poses per hand.')
