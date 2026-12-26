"""Audit the fitted front assembly on the editable model after a fresh reload."""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import isfinite

objects=bpy.data.objects
deps=bpy.context.evaluated_depsgraph_get()
def surface(items):
    points=[];faces=[]
    for item in items:
        obj=item.evaluated_get(deps)
        data=obj.data
        offset=len(points)
        points.extend(obj.matrix_world @ v.co for v in data.vertices)
        faces.extend([[offset+i for i in p.vertices] for p in data.polygons])
    assert points and faces
    return BVHTree.FromPolygons(points,faces),points

for side in ('L','R'):
    slabs=[]
    for i in range(1,5):
        names=['Front • '+n+' '+str(i)+' '+side for n in ('painted element','suction face','trailing closure')]
        foil=[objects[n] for n in names]
        assert foil[0].data.materials[0].name=='FrontWing'
        assert foil[1].data.materials[0].name=='Carbon'
        assert foil[0].data.uv_layers.active is not None
        slabs.append(surface(foil))
    for i in range(3):
        lower,upper=slabs[i],slabs[i+1]
        overlap=lower[0].overlap(upper[0])
        distances=[lower[0].find_nearest(p)[3] for p in upper[1] if .124<abs(p.x)<.931]
        closest=min(distances)*1000
        print(side,'slot',i+1,'minimum sampled skin clearance (mm)',round(closest,3),'intersections',len(overlap))
        assert isfinite(closest) and closest>.24 and not overlap
    nose=surface([objects['Nose • woven ramp '+side]])
    assert nose[0].overlap(slabs[0][0]),'The nose must land on the mainplane'
    roots=objects['Nose • woven ramp '+side].data
    paint=objects['Nose wrap • '+side].data
    coords={tuple(round(a,6) for a in v.co) for v in roots.vertices}
    common=sum(tuple(round(a,6) for a in v.co) in coords for v in paint.vertices)
    print(side,'shared yellow and carbon edge points',common)
    assert common>=80
    assert len([n for n in objects if n.name.startswith('Slot gap • bridge') and n.name.split('.')[0].endswith(' '+side)])==7
    assert objects['Front endplate • Claro '+side] and objects['Front endplate • Mobil '+side]
    for obj in [o for o in objects if o.name.startswith('Slot gap • bridge') and o.name.split('.')[0].endswith(' '+side)]:
        part=surface([obj])[0]
        gap=int(obj.name.split('bridge ')[1][0])
        assert part.overlap(slabs[gap-1][0]) and part.overlap(slabs[gap][0]),obj.name
    print('All seven bridges touch both surfaces',side)
    fixed=surface([o for o in objects if o.type=='MESH' and o.name.startswith(('Front • ','Front endplate •','Wing • scuff strip','Endplate •'))])[0]
    car=objects['RB20']
    spinning=[o for o in objects['SpinF'+side].children_recursive if o.type=='MESH' and o.name.startswith(('Tyre','P Zero'))]
    for angle in (-31,-24,-12,0,12,24,31):
        car['Steer']=float(angle);car.update_tag();bpy.context.view_layer.update()
        wheel=surface(spinning)
        assert not fixed.overlap(wheel[0]),(side,angle)
    print(side,'tyre sweep clear of front wing')
print('RB20 front wing and nose attachment passed')
