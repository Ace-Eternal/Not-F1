"""Codex · 2026-12-26。禁用自动脚本重载后，核对文件、自带摄影机和运动链。"""
from pathlib import Path
from math import radians,atan,tan,isclose
from mathutils import Vector as V
import json
import sys
import bpy as b
r=Path(__file__).resolve().parents[1]
objects=b.data.objects
scene=b.context.scene
root=objects['W14']
props=('Steer','Roll','Throttle','Brake','DRS','Upshift','Downshift','Service')
assert not b.context.preferences.filepaths.use_scripts_auto_execute
assert all(root[k]==0. for k in props)
images=[im for im in b.data.images if im.source=='FILE']
missing=[im.name for im in images if not im.packed_file]
assert not missing,missing
def pose(**kw):
    for k in props:root[k]=float(kw.get(k,0))
    root.update_tag()
    b.context.view_layer.update()
def world(name):
    return objects[name].matrix_world.translation.copy()
def drivers():
    return [(o.name,d.data_path,d.driver.is_valid) for seq in (objects,b.data.shape_keys,
        [m.node_tree for m in b.data.materials if m.node_tree]) for o in seq if o.animation_data for d in o.animation_data.drivers]
wheels=json.loads((r/'checks/wheels.json').read_text(encoding='utf-8'))
frozen={o.name:o.matrix_world.copy() for o in objects if o.get('source_index') in (175,176,177)}
starts={tag:world('Carrier'+tag) for tag in wheels}
for tag,data in wheels.items():
    x,y,z=data['center']
    assert (starts[tag]-V((x,-z,y))).length<2e-6
    assert (world('Axle'+tag)-starts[tag]).length<1e-6
    assert abs(abs(objects['Axle'+tag].rotation_euler.y)-radians(data['camber_deg']))<1e-6
# 以完整外廓而非轮心检查正俯机位的取景裕量。
top=objects['Top']
assert top.data.type=='ORTHO'
for x in (-1.05,1.05):
    for z in (-3.272,2.241):
        point=top.matrix_world.inverted()@V((x,-z,.55))
        assert abs(point.x)<top.data.ortho_scale*.48 and abs(point.y)<top.data.ortho_scale/top['ratio']*.48
assert len(frozen)==3 and 'Pilot' in objects and 'Gloves' in objects
pose(Service=1,Roll=90,Brake=1,DRS=1,Throttle=.5,Downshift=1,Upshift=1)
service={}
for tag in wheels:
    axle=objects['Axle'+tag]
    motion=world('Carrier'+tag)-starts[tag]
    service[tag]=motion.length
    assert abs(motion.length-.71)<2e-6
    assert abs(objects['Spin'+tag].rotation_euler.x+radians(90))<1e-6
    assert (world('Spin'+tag)-starts[tag]).length<1e-6
    assert (world('Axle'+tag)-starts[tag]).length<1e-6
    assert any('Caliper' in o.name for o in axle.children)
    assert any('Rotor' in o.name for o in objects['Spin'+tag].children)
    assert any('tread' in o.name for o in objects['Carrier'+tag].children)
for side in 'LR':
    assert abs(abs(objects['Paddle'+side].rotation_euler.z)-.154)<1e-6
    assert objects['Pedal'+side].rotation_euler.x<-.02
    assert objects['Ankle'+side].rotation_euler.x<-.05
assert abs(objects['RearFlap'].rotation_euler.x)<1e-6
assert abs(objects['DRSButton'].location.y+.02723)<1e-6
assert all(k.value==0 for k in objects['HandR'].children[0].data.shape_keys.key_blocks if k.name.startswith('Thumb'))
assert all(o[2] for o in drivers())
end=V((0,-2.075,.932))
pose()
offset=objects['RearFlap'].matrix_world.inverted()@end
errors=[]
for angle in range(31):
    pose(Steer=(angle-15)*1.2,DRS=angle/30)
    flap=objects['RearFlap']
    assert abs(flap.rotation_euler.x-radians(angle))<1e-6
    assert all(objects[k].matrix_world==m for k,m in frozen.items())
    assert all(next(o for o in objects if o.get('source_index')==k).parent==flap for k in (97,98))
    piston=objects['Actuator'].matrix_world@V((0,-.096,0))
    actual=flap.matrix_world@offset
    errors.append((actual-piston).length)
    assert abs(objects['Rack'].rotation_euler.y-1.4*atan(6.57*radians(root['Steer'])))<1e-6
    for side in 'LR':
        tag='F'+side
        x=wheels[tag]['center'][0]
        cmd=tan(radians(root['Steer']))
        ref=-atan(cmd/(1-x*cmd/root['Wheelbase m']))
        assert abs(objects['Steer'+side].rotation_euler.z-ref)<5e-6
assert max(errors)<2e-6,max(errors)
assert abs(objects['DRSButton'].location.y+.02628)<1e-6
assert all(o[2] for o in drivers())
assert not b.app.autoexec_fail
pose()
out=dict(version=b.app.version_string,autoexec=False,images=len(images),missing=missing,
         cameras=len(b.data.cameras),collections=len(b.data.collections),drivers=len(drivers()),
         invalid=[v for v in drivers() if not v[-1]],props=props,brake_closes=True,
         service_m=service,max_actuator_error_m=max(errors),drs_steps=len(errors),
         front_wing_static=list(frozen),steering=True,neutral=True)
print(out)
if '--read-only' not in sys.argv:
    (r/'checks/blend.json').write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding='utf-8')
