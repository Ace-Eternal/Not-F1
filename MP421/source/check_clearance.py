"""Exhaustive pose sweep on the packed MP421. Angles refer to road wheels.
Run via Blender --background MP421/MP421.blend --python-exit-code 2 --python ...
Checks modelled surfaces, not the compression of the cushions under the driver.
"""
import bpy
from mathutils.bvhtree import BVHTree

objects=bpy.data.objects
dg=bpy.context.evaluated_depsgraph_get()
car=objects['MP421']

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

for field in ('Steer','Brake','Throttle','Upshift','Downshift'):
    car[field]=0.
car.update_tag()
bpy.context.view_layer.update()
for side in 'LR':
    tyre=surface([o for o in parts('SpinF'+side) if o.name.startswith(('Avon','Tyre'))])
    for key in ['Brake carbon fence','Brake scoop']:
        obs=[o for o in parts('KingF'+side) if o.name.startswith(key)]
        assert obs and not tyre.overlap(surface(obs)),(side,key)
    print('Tyre clearance OK',side)
stationary={
   'knees and shins':matching('Suit • quilted knee','Suit • kneecap'),
   'helmet':parts('Helmet'),
   'rim':matching('Coaming •','Cockpit liner','Safety cell','Chassis identity','Cabin • forward bulkhead'),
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

# Inspect the exposed face of the monocoque at the height of SIEMENS.
# A ray starting outside the car must hit paint before cabin lining.
from mathutils import Vector
for sign in (-1,1):
    for j in range(41):
        z=-1.286+j*.0135
        for k in range(8):
            y=.436+.011*k
            found,loc,norm,poly,obj,world=bpy.context.scene.ray_cast(
                dg,Vector((sign*.46,-z,y)),Vector((-sign,0,0)))
            assert found and obj.name.startswith(('Long keel','Safety cell')), (sign,z,y,obj.name if found else 'gap')
print('Monocoque • both side panels clear, 656 rays')
