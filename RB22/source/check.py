"""Check the assembled signed-off Blender project including the movable assemblies."""
import bpy as b
from mathutils import Vector as V
from pathlib import Path
import math,json
s=b.context.scene;o=s.objects;r=o['RB22']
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
 data['steering'].append([d,round(o['KingFL'].rotation_euler.z,5),round(o['Rack'].rotation_euler.y,5),round(o['RearFlap'].rotation_euler.x,5),round(wrist(),5)])
 if d:
    assert wrist()>.3
    assert abs(o['KingFL'].rotation_euler.z)>.1 and abs(o['Rack'].rotation_euler.y)>.5
    assert abs(o['FrontFlapL'].rotation_euler.x)>.04 and abs(o['RearFlap'].rotation_euler.x)>.085
    assert abs(o['SpinFR'].rotation_euler.x)>.6
 assert (matrix('HandR').translation-matrix('Rack').translation).length<.00001
 assert abs(o['PaddleR'].rotation_euler.y)>.05
pose(Service=1,Steer=0,Roll=0)
assert abs(matrix('CarrierFL').translation.x-matrix('KingFL').translation.x+.67)<1e-5
invalid=[]
for target in [*o,*b.data.shape_keys]+[m.node_tree for m in b.data.materials if m.node_tree]:
 if target.animation_data:
    invalid.extend((target.name,a.data_path) for a in target.animation_data.drivers if not a.driver.is_valid)
assert not invalid,invalid[:4]
data['invalid_drivers']=invalid
Path('checks/blend.json').write_text(json.dumps(data,indent=1,ensure_ascii=False))
print('RB22_CHECK',data['meshes'],len(data['packed']),len(data['cameras']),data['steering'])
