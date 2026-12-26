"""Run in Blender background mode against the saved, packed file."""
import bpy
from math import radians, degrees, atan, isclose
from mathutils import Vector

scene=bpy.context.scene
items=bpy.data.objects
car=items['W11']
def close(x,y):assert isclose(x,y,abs_tol=0.000005),(x,y)
images=[i for i in bpy.data.images if i.type=='IMAGE']
assert len(images)==27 and all(i.packed_file and i.size[0]>0 for i in images)
print('Packed textures',len(images),'meshes',sum(o.type=='MESH' for o in items))
assert scene.camera and items['Studio sweep'].hide_get()
for tag in ['FL','FR','RL','RR']:
    rotating=items['Spin'+tag]
    fixed=items['King'+tag]
    assert rotating.parent==fixed
    assert any(o.name.startswith('Ventilated disc') for o in rotating.children)
    assert any(o.name.startswith('Carbon caliper') for o in fixed.children)
    assert any(o.name.startswith('Disc shroud') for o in fixed.children)
for n,(steer,pull,roll,flap) in enumerate([
        (0,0,0,0),(17,1,107,.8),(-31,.5,-90,1),(31,0,720,.24),(0,1,0,0)]):
    for prop,v in [('Steer',steer),('Roll',roll),('Flap',flap),('Rack pull',pull)]:
        car[prop]=float(v)
    car['Throttle']=pull;car['Brake']=flap
    car['Upshift']=pull;car['Downshift']=flap
    car.update_tag()
    scene.frame_set(1+n)
    bpy.context.view_layer.update()
    for name,axis,want in [('AnkleL',0,-.178*flap),('AnkleR',0,-.16*pull),
                          ('PedalL',0,-.061*flap),('PedalR',0,-.079*pull),
                          ('PaddleL',2,.23*flap),('PaddleR',2,-.23*pull),
                          ('IndexL',2,-.15*flap),('IndexR',2,.15*pull),
                          ('ThumbL',1,-.069*pull),('ThumbR',1,-.085*flap)]:
        close(items[name].rotation_euler[axis],want)
    close(items['DRS'].rotation_euler.x,.686*flap)
    close(items['DRSButton'].location.y,-.026+.00123*max(0,(flap-.72)/.28))
    pin=items['DRS'].matrix_world@Vector((0,.076,-.048))
    rod=items['Ram'].matrix_world@Vector((0,-.092,0))
    close((pin-rod).length,0)
    close(items['Rack'].location.y,.855-.027*pull)
    close(items['Rack'].location.z,.573+.004*pull)
    rotation=1.4*atan(6.57*radians(steer))
    close(items['Rack'].rotation_euler.y,rotation)
    for s,t in [(-1,'L'),(1,'R')]:
        angle=items['KingF'+t].rotation_euler.z
        if steer:assert angle*steer<0
        else:close(angle,-s*.0052*(1-pull))
        for a in ['F','R']:close(items['Spin'+a+t].rotation_euler.x,-radians(roll))
        hand=items['Hand'+t].children[0]
        sk=hand.data.shape_keys.key_blocks
        shift=pull if s>0 else flap
        close(sk['Index • lever'].value,shift)
        close(sk['Index • arc'].value,4*shift*(1-shift))
        if s>0:
            close(sk['Thumb • switch'].value,flap)
            close(sk['Thumb • arc'].value,4*flap*(1-flap))
        else:
            close(sk['Thumb • brace'].value,pull)
        for obj in items['Sleeve'+t].children:
            sk=obj.data.shape_keys.key_blocks
            target=degrees(rotation)*s/8
            expected=0
            for layer in [0,1]:
                for slot in range(-15,16):
                    if not layer and not slot:continue
                    weight=max(0,1-abs(target-slot))*(pull if layer else 1-pull)
                    key='Elbow %+04d°'%(slot*8)+(' • DAS' if layer else '')
                    close(sk[key].value,weight)
                    expected+=weight
            close(sum(k.value for k in sk[1:]),expected)
    print('OK',steer,pull,roll,flap,'ram error (mm)',round(1000*(rod-pin).length,5))
