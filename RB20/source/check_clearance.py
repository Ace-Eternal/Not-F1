"""Exhaustive pose sweep on the packed RB20. Angles refer to road wheels.
Run via Blender --background RB20/RB20.blend --python-exit-code 2 --python ...
Checks modelled surfaces, not the compression of the cushions under the driver.
"""
import bpy
from mathutils.bvhtree import BVHTree

objects=bpy.data.objects
dg=bpy.context.evaluated_depsgraph_get()
car=objects['RB20']

def parts(group):
    return [item for item in objects[group].children_recursive if item.type=='MESH']

def matching(*prefixes):
    return [item for item in objects if item.type=='MESH' and item.name.startswith(prefixes)]

def surface(items):
    assert items
    points=[];faces=[]
    for original in items:
        obj=original.evaluated_get(dg)
        data=obj.data
        world=obj.matrix_world
        first=len(points)
        faces.extend([[first+i for i in face.vertices] for face in data.polygons])
        points.extend([world@v.co for v in data.vertices])
    return BVHTree.FromPolygons(points,faces)

for field in ('Steer','Brake','Throttle','Upshift','Downshift','Flap'):
    car[field]=0.
car.update_tag()
bpy.context.view_layer.update()
for side in 'LR':
    tyre=surface([o for o in parts('SpinF'+side) if o.name.startswith(('P Zero','Tyre'))])
    for key in ['Deflector','Wake deflector','Eyebrow','Brake carbon fence','Brake scoop']:
        obs=[o for o in parts('KingF'+side) if o.name.startswith(key)]
        assert obs and not tyre.overlap(surface(obs)),(side,key)
    print('Tyre clearance OK',side)
for ix in range(21):
    f=ix/20
    car['Flap']=f
    car.update_tag()
    bpy.context.view_layer.update()
    wing=surface(matching('DRS • BYBIT','DRS • ORACLE'))
    for key in ['Rear • spoon','Rear • Mobil','DRS • actuator fairing']:
        assert not wing.overlap(surface(matching(key))),(key,f)
print('Flap clearance OK, 21 steps')
stationary={
   'knees and shins':matching('Suit • quilted knee','Suit • kneecap'),
   'helmet':parts('Helmet'),
   'rim':matching('Tub • inward sill','Tub • inside'),
   'padding':matching('Head surround','Cockpit • carbon'),
   'seat':matching('Seat •'),
   'belts':matching('Harness','Quick release','Lap belt','Shoulder belt'),
   'switches':matching('Cockpit switch','Safety toggle'),
}
fixed={name:surface(group) for name,group in stationary.items()}
assert not fixed['rim'].overlap(fixed['knees and shins'])
left=parts('SleeveL')
right=parts('SleeveR')
gloves=parts('Gloves')
samples=0
for angle in range(-31,32):
    car['Steer']=float(angle)
    car.update_tag()
    bpy.context.view_layer.update()
    sleeves=[surface(left),surface(right)]
    assert not sleeves[0].overlap(sleeves[1]),('crossed sleeves',angle)
    for label,body in zip(['hands','left sleeve','right sleeve'],[surface(gloves),*sleeves]):
        for name,target in fixed.items():
            hits=body.overlap(target)
            assert not hits,(label,name,angle,len(hits))
    samples+=1
print('Arm sweep passed',samples,'samples',flush=True)
assert samples==63
