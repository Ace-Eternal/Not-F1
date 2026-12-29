"""Reopen the packed car with automatic scripts disabled, stress all drivers and tyre axes."""
from pathlib import Path
import bpy as b,json,math
rootdir=Path(__file__).resolve().parents[1]
s=b.context.scene
car=Path(b.data.filepath).stem
root=s.objects['RB14']
ims=[im for im in b.data.images if im.source=='FILE']
assert all(im.packed_file and min(im.size)>0 for im in ims)
assert not b.data.libraries
assert not any('FrontFlap' in o.name for o in s.objects)
assert s.objects['RearFlap'].parent==s.objects['Chassis']
assert all(s.objects[x] for x in ['Rack','Helmet','Pilot','SeatFrame','LinkDRS','HandL','HandR','SleeveL','SleeveR','Mirror L','Mirror R','LCD'])
assert len([o for o in s.objects if o.name.startswith('Link') and o.type=='EMPTY'])>=27
assert not any('Cinturato' in o.name for o in s.objects)
assert len([o for o in s.objects if o.name.startswith('P Zero • tread')])==4
assert any(o.get('source_index')==58 for o in s.objects)==(car=='RB14')
assert any(o.get('source_index')==59 for o in s.objects)
assert all(o in s.objects for o in ['Closed','DRS','Crown','Garage','Launch','Port','Starboard','Wake','Spielberg','Silverstone'])
checks=[]
for a in (-18,0,18):
    for k,v in dict(Steer=a,Aero=float(a>=0),Brake=float(a<0),Roll=137.,Service=float(a<0),Throttle=float(a>0),RPM=12400.,Upshift=float(a>0),Downshift=float(a<0),Clutch=.6).items():
        root[k]=v
    root.update_tag()
    s.frame_set(a+20)
    b.context.view_layer.update()
    invalid=[]
    for obj in list(b.data.objects)+list(b.data.shape_keys)+[m.node_tree for m in b.data.materials if m.node_tree]:
        if obj.animation_data:
            invalid.extend([obj.name+'.'+d.data_path for d in obj.animation_data.drivers if not d.driver.is_valid])
    assert not invalid,invalid[:10]
    assert abs(s.objects['RearFlap'].rotation_euler.x-.625*(a>=0))<1e-5
    for corner in ['FL','FR','RL','RR']:
        spin=s.objects['Spin'+corner];king=s.objects['King'+corner];carrier=s.objects['Carrier'+corner]
        assert spin.parent==king and carrier.parent==spin
        assert abs(spin.rotation_euler.x+math.radians(137))<1e-4
        assert abs(abs(carrier.location.x)-.68*(a<0))<1e-4
        assert abs(king.location.z-.335)<1e-4
        assert abs(abs(king.location.y)-1.775)<1e-4
    checks.append(dict(input=a,front=[s.objects['KingF'+side].rotation_euler.z for side in 'LR'],wheel=s.objects['Rack'].rotation_euler.y,flap=s.objects['RearFlap'].rotation_euler.x,helmet=s.objects['Helmet'].rotation_euler.z,errors=invalid))
assert checks[0]['wheel']*checks[2]['wheel']<0
assert checks[0]['helmet']*checks[2]['helmet']<0
result=dict(name=car,blender=b.app.version_string,objects=len(s.objects),meshes=sum(o.type=='MESH' for o in s.objects),cameras=[o.name for o in s.objects if o.type=='CAMERA'],images={im.name:list(im.size) for im in ims},controls=checks)
(rootdir/'checks'/(car+'-native.json')).write_text(json.dumps(result,indent=2))
print('VERIFIED',car,len(ims),checks)
