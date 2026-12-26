"""Run in Blender background mode against the saved, packed file."""
import bpy
from math import radians, degrees, atan, isclose
from mathutils import Vector

scene=bpy.context.scene
items=bpy.data.objects
car=items['MP421']
assert 'Rack pull' not in car and 'Flap' not in car and 'DRS' not in items
def close(x,y):assert isclose(x,y,abs_tol=0.000005),(x,y)
images=[i for i in bpy.data.images if i.type=='IMAGE']
assert len(images)==36 and all(i.packed_file and i.size[0]>0 for i in images)
print('Packed textures',len(images),'meshes',sum(o.type=='MESH' for o in items))
assert scene.camera and items['Studio sweep'].hide_get()
for tag in ['FL','FR','RL','RR']:
    rotating=items['Spin'+tag]
    fixed=items['King'+tag]
    assert rotating.parent==fixed
    assert any(o.name.startswith('Ventilated disc') for o in rotating.children)
    assert any(o.name.startswith('Carbon caliper') for o in fixed.children)
    assert any(o.name.startswith('Disc shroud') for o in fixed.children)
for n,(steer,pull,roll,brake) in enumerate([
        (0,0,0,0),(17,1,107,.8),(-31,.5,-90,1),(31,0,720,.24),(0,1,0,0)]):
    for prop,v in [('Steer',steer),('Roll',roll)]:
        car[prop]=float(v)
    car['Throttle']=pull;car['Brake']=brake
    car['Upshift']=pull;car['Downshift']=brake
    car.update_tag()
    scene.frame_set(1+n)
    bpy.context.view_layer.update()
    for name,axis,want in [('AnkleL',0,-.178*brake),('AnkleR',0,-.16*pull),
                          ('PedalL',0,-.061*brake),('PedalR',0,-.079*pull),
                          ('PaddleL',2,.23*brake),('PaddleR',2,-.23*pull),
                          ('IndexL',2,-.15*brake),('IndexR',2,.15*pull),
                          ('ThumbL',1,0),('ThumbR',1,0)]:
        close(items[name].rotation_euler[axis],want)
    close(items['Rack'].location.y,.855)
    close(items['Rack'].location.z,.573)
    rotation=1.4*atan(6.57*radians(steer))
    close(items['Rack'].rotation_euler.y,rotation)
    for s,t in [(-1,'L'),(1,'R')]:
        angle=items['KingF'+t].rotation_euler.z
        if steer:assert angle*steer<0
        else:close(angle,-s*.0035)
        for a in ['F','R']:close(items['Spin'+a+t].rotation_euler.x,-radians(roll))
        hand=items['Hand'+t].children[0]
        sk=hand.data.shape_keys.key_blocks
        shift=pull if s>0 else brake
        close(sk['Index • lever'].value,shift)
        close(sk['Index • arc'].value,4*shift*(1-shift))
        for obj in items['Sleeve'+t].children:
            sk=obj.data.shape_keys.key_blocks
            target=degrees(rotation)*s/8
            expected=0
            for layer in [0]:
                for slot in range(-15,16):
                    if not layer and not slot:continue
                    weight=max(0,1-abs(target-slot))
                    key='Elbow %+04d°'%(slot*8)+(' • DAS' if layer else '')
                    close(sk[key].value,weight)
                    expected+=weight
            close(sum(k.value for k in sk[1:]),expected)
    print('OK',steer,pull,roll,brake)
for sk in bpy.data.shape_keys:
    if sk.animation_data:assert all(d.driver.is_valid for d in sk.animation_data.drivers),sk.name
