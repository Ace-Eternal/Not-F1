"""Check the assembled signed-off Blender project including the movable assemblies."""
import bpy as b
from mathutils import Vector as V
from pathlib import Path
import math,json
s=b.context.scene;o=s.objects;r=o['W17']
def pose(**opts):
 for k,v in opts.items():r[k]=float(v)
 r.update_tag();b.context.view_layer.update()
def matrix(name):return o[name].matrix_world
def wrist():
    q=next(x for x in o['SleeveR'].children if x.type=='MESH' and x.data.shape_keys)
    return max(k.value for k in q.data.shape_keys.key_blocks[1:])
data=dict(meshes=sum(x.type=='MESH' for x in o),cameras=[x.name for x in o if x.type=='CAMERA'],packed=[i.name for i in b.data.images if i.source=='FILE' and i.packed_file],steering=[])
assert all(i.packed_file for i in b.data.images if i.source=='FILE' and i.users>0)
assert r.parent is None
for tag in ('FL','FR','RL','RR'):
 x=o['Carrier'+tag]
 tire=next(y for y in x.children if 'tread' in y.name)
 assert abs(min((tire.matrix_world@p.co).z for p in tire.data.vertices))<.00001
 assert (x.matrix_world.translation-o['King'+tag].matrix_world.translation).length<.000001
for d in (-18,-9,0,9,18):
 pose(Steer=d,Roll=d*5,Aero=abs(d)/18,Brake=.8,Upshift=.49)
 data['steering'].append([d,round(o['KingFL'].rotation_euler.z,5),round(o['Rack'].rotation_euler.y,5),round(o['RearFlap'].rotation_axis_angle[0],5),round(wrist(),5)])
 if d:
    assert wrist()>.3
    assert abs(o['KingFL'].rotation_euler.z)>.1 and abs(o['Rack'].rotation_euler.y)>.5
    assert abs(o['FrontFlapL'].rotation_axis_angle[0])>.04 and abs(o['RearFlap'].rotation_axis_angle[0])>.085
    assert abs(o['SpinFR'].rotation_euler.x)>.6
 assert (matrix('HandR').translation-matrix('Rack').translation).length<.00001
 assert abs(o['PaddleR'].rotation_euler.z)>.05
data['paddle_travel_mm']=[]
for i in range(11):
 f=i/10
 pose(Steer=0,Aero=f,Throttle=f,Brake=f,Downshift=f,Upshift=f,Roll=f*360,Service=f)
 assert abs(o['RearFlap'].rotation_axis_angle[0]-math.radians(16)*f)<1e-5
 assert abs(o['PaddleL'].rotation_euler.z-.23*f)<1e-5
 assert abs(o['PaddleR'].rotation_euler.z+.23*f)<1e-5
 # 拨片末端与指尖绕同一条竖轴转动，局部高度应不变。
 travel=[]
 for sign,tag in [(-1,'L'),(1,'R')]:
    paddle=o['Paddle'+tag]
    tip=V((sign*(.114-.06885),.0415+.17*.024-.03129,0))
    delta=paddle.matrix_local.to_3x3()@tip-tip
    expected=.04515*math.sin(.23*f)+tip.y*(1-math.cos(.23*f))
    assert abs(delta.z)<1e-7 and abs(-delta.y-expected)<1e-7
    travel.append(round(-delta.y*1000,5))
 assert travel[0]==travel[1]
 data['paddle_travel_mm'].append(travel)
 assert abs(o['PedalL'].rotation_euler.x+.089*f)<1e-5 and abs(o['PedalR'].rotation_euler.x+.079*f)<1e-5
 for tag in ('FL','FR','RL','RR'):
    assert abs((matrix('Carrier'+tag).translation-matrix('King'+tag).translation).length-.67*f)<1e-5
    assert (matrix('Spin'+tag).translation-matrix('King'+tag).translation).length<1e-5
    assert any(x.name.startswith('Caliper') for x in o['Incline'+tag].children)
    assert any(x.name.startswith('Rotor') for x in o['Spin'+tag].children)
 for tag in ('L','R'):
    hand=next(x for x in o['Hand'+tag].children if x.type=='MESH')
    assert abs(hand.data.shape_keys.key_blocks['Index • lever'].value-f)<1e-5
    if tag=='R':assert abs(hand.data.shape_keys.key_blocks['Thumb • switch'].value-f)<1e-5
data['full_stroke_samples']=11
pose(Service=1,Steer=0,Roll=0)
assert abs((matrix('CarrierFL').translation-matrix('KingFL').translation).length-.67)<1e-5
invalid=[]
for target in [*o,*b.data.shape_keys]+[m.node_tree for m in b.data.materials if m.node_tree]:
 if target.animation_data:
    invalid.extend((target.name,a.data_path) for a in target.animation_data.drivers if not a.driver.is_valid)
assert not invalid,invalid[:4]
data['invalid_drivers']=invalid
data['driver_count']=sum(len(target.animation_data.drivers) for target in [*o,*b.data.shape_keys]+[m.node_tree for m in b.data.materials if m.node_tree] if target.animation_data)
data['collections']=[x.name for x in b.data.collections]
assert len(data['cameras'])==28 and len(data['packed'])==36
assert all(any(col.startswith(prefix) for col in data['collections']) for prefix in ('10 ','11B ','15 '))
assert data['driver_count']>100

Path('checks/blend.json').write_text(json.dumps(data,indent=1,ensure_ascii=False),encoding='utf-8')
print('W17_CHECK',data['meshes'],len(data['packed']),len(data['cameras']),data['steering'])
