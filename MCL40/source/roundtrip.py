"""2026-12-26 · Codex。用全新 Blender 数据库回读 GLB，与当前重开的原生场景作逐件对照。"""
from pathlib import Path
import math,json,os,struct
import bpy
import numpy as np
from mathutils import Vector,Matrix
from mathutils.kdtree import KDTree
root=Path(__file__).resolve().parents[1]
axes=json.loads((root/'checks/axes.json').read_text(encoding='utf8'))
filename=root/os.getenv('GLB','MCL40.glb')
with filename.open('rb') as stream:
    head=stream.read(20)
    assert head[:4]==b'glTF'
    document=json.loads(stream.read(struct.unpack_from('<I',head,12)[0]))
assert all('uri' not in x for kind in ('buffers','images') for x in document[kind])
def inspection():
    deps=bpy.context.evaluated_depsgraph_get()
    results={}
    vehicle=bpy.context.scene.objects['MCL40']
    for node in [vehicle,*vehicle.children_recursive]:
        obj=node.evaluated_get(deps)
        mat=np.asarray(obj.matrix_world)
        stats=dict(type=node.type,parent=node.parent.name if node.parent else None,mat=mat)
        if node.type=='MESH':
            data=obj.data
            pts=np.empty((len(data.vertices),3),'f')
            data.vertices.foreach_get('co',pts.ravel())
            stats['points']=np.asarray(pts@mat[:3,:3].T+mat[:3,3],dtype='f')
            stats['triangles']=len(data.loop_triangles)
            stats['material']=node.material_slots[0].material.name
            assert np.isfinite(stats['points']).all(),node.name
        results[node.name]=stats
    return results
def pack_check():
    images=[x for x in bpy.data.images if x.source=='FILE' and x.users]
    return dict(images=len(images),unpacked=[x.name for x in images if not x.packed_file],invalid=[x.name for x in images if not min(x.size)])
def motion_names():
    return [obj.name for obj in bpy.context.scene.objects['MCL40'].children_recursive if obj.type=='EMPTY']
def pose_native(keys):
    car=bpy.context.scene.objects['MCL40']
    for k,v in keys.items():car[k]=float(v)
    car.update_tag()
    bpy.context.view_layer.update()
def sample(keys):
    return {k:np.asarray(bpy.context.scene.objects[k].matrix_world).copy() for k in keys}
def poses():
    records=[]
    for i,vals in enumerate([(0,0,0,0,0),(-18,97,1,0,1),(18,232,.375,0,.25),(0,360,1,1,1),(0,0,0,0,0)]):
        steer,roll,wing,service,value=vals
        record=dict(Steer=steer,Roll=roll,Aero=wing,Service=service,Upshift=value,Downshift=value,
                    Clutch=value,Throttle=value,Brake=value)
        records.append(record)
    return records
def drivers():
    status=[]
    for group in [bpy.data.objects,bpy.data.shape_keys,[m.node_tree for m in bpy.data.materials if m.node_tree]]:
        for item in group:
            if not item.animation_data:continue
            for curve in item.animation_data.drivers:
                status.append((item.name+' '+curve.data_path,curve.driver.is_valid and curve.is_valid))
    return {'total':len(status),'invalid':[name for name,ok in status if not ok]}
assert 'Credits' in bpy.data.texts
native_pack=pack_check()
native=inspection()
keys=motion_names()
targets=[]
for setting in poses():
    pose_native(setting)
    targets.append(sample(keys))
driver_status=drivers()
print('Native',native_pack,driver_status,'parts',len(native),flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(filename),merge_vertices=False,import_shading='NORMALS')
bpy.context.view_layer.update()
loaded_pack=pack_check()
actual=inspection()
def distance(a,b):
    kd=KDTree(len(b))
    for i,v in enumerate(b):kd.insert(v,i)
    kd.balance()
    return max((kd.find(x)[2] for x in a),default=0.)
ids=set(native)&set(actual)
changed={}
material_changes={}
err={}
transforms={}
cloud=[]
for name in sorted(ids):
    a,b=native[name],actual[name]
    if a['type']!=b['type'] or a['parent']!=b['parent'] or a.get('triangles')!=b.get('triangles'):
        changed[name]=[[q['type'],q['parent'],q.get('triangles')] for q in (a,b)]
    transforms[name]=float(abs(a['mat']-b['mat']).max())
    if a['type']!='MESH' or b['type']!='MESH':continue
    if a['material']!=b['material']:material_changes[name]=[a['material'],b['material']]
    x,y=a['points'],b['points']
    err[name]=max(distance(x,y),distance(y,x))
    cloud.append(y)
joined=np.concatenate(cloud)
glb=np.c_[joined[:,0],joined[:,2],-joined[:,1]]
print('Reloaded',loaded_pack,'nodes',len(actual),'largest symmetric deviation (m)',max(err.values()),flush=True)
rot=Matrix.Rotation
def pose_loaded(settings,baseline):
    o=bpy.context.scene.objects
    for key,base in baseline.items():o[key].matrix_basis=base
    steer=math.radians(settings['Steer'])
    def turn(key,angle,axis):
        o[key].matrix_basis=baseline[key]@rot(angle,4,axis)
    for k in ('Rack','Column'):turn(k,1.4*math.atan(6.57*steer),'Y')
    for k,h in axes['hinges'].items():
        node=o[k]
        x,y,z=list(node['axis_GLTF'])
        turn(k,math.radians(node['travel_deg']*settings['Aero']),Vector((x,-z,y)))
    for sign,side in [(-1,'L'),(1,'R')]:
        alpha=math.atan(math.tan(steer)/(1.-sign*axes['front']['x']*math.tan(steer)/axes['wheelbase']))
        key='KingF'+side
        offset=Vector((sign*axes['kingpin_inset'],axes['kingpin_trail'],0.))
        q=rot(-alpha,4,'Z')
        o[key].matrix_basis=Matrix.Translation(baseline[key].translation-offset)@q@Matrix.Translation(offset)
        for stem in ('F','R'):
            tag=stem+side
            turn('Spin'+tag,math.radians(-settings['Roll']),'X')
            o['Carrier'+tag].location.x=sign*axes['service']*settings['Service']
        turn('Paddle'+side,-sign*.04*settings['Upshift' if sign>0 else 'Downshift'],'Z')
        turn('Clutch'+side,-sign*.14*settings['Clutch'],'Z')
        turn('Pedal'+side,(-.079 if sign>0 else -.089)*settings['Throttle' if sign>0 else 'Brake'],'X')
    bpy.context.view_layer.update()
    for k in keys:
        joint=o[k]
        if 'track_target' not in joint and 'suspension_target' not in joint:continue
        target=o[joint.get('track_target',joint.get('suspension_target'))]
        ray=target.matrix_world.translation-joint.matrix_world.translation
        original=joint.matrix_world
        axis=original.to_3x3()@Vector((0,-1 if 'track_target' in joint else 1,0))
        transform=axis.rotation_difference(ray).to_matrix().to_4x4()@original
        transform.translation=original.translation
        joint.matrix_world=transform
        if 'suspension_target' in joint:joint.scale.y=ray.length/joint['suspension_length']
    bpy.context.view_layer.update()
def motion_test():
    o=bpy.context.scene.objects
    baseline={k:o[k].matrix_basis.copy() for k in keys}
    result=[]
    for setting,goal in zip(poses(),targets):
        pose_loaded(setting,baseline)
        actual_pose=sample(keys)
        errors={}
        for k,m in actual_pose.items():
            if 'track_target' in o[k]:
                # 推杆为回转对称件，沿轴转角未定义，比较销轴位置与推杆轴向。
                errors[k]=float(abs(goal[k][:,3]-m[:,3]).max())
                errors[k]=max(errors[k],float(abs(goal[k][:,1]-m[:,1]).max()))
            else:errors[k]=float(abs(goal[k]-m).max())
        result.append(dict(setting=setting,peak=max(errors.values()),worst=max(errors,key=errors.get),
                           over_limit={k:v for k,v in errors.items() if v>4e-5}))
    return result
missing=sorted(set(native)-set(actual))
extra=sorted(set(actual)-set(native))
test=motion_test() if not missing else []
report={'native':native_pack,'native_drivers':driver_status,'loaded':loaded_pack,'objects':len(actual),
        'meshes':len(err),'triangles':sum(v.get('triangles',0) for v in actual.values()),
        'groups':len(keys),'gltf_bounds_m':[glb.min(0).tolist(),glb.max(0).tolist()],
        'missing':missing,'extra':extra,'hierarchy_or_topology_changed':changed,'materials_changed':material_changes,
        'max_surface_distance_um':max(err.values())*1.e6,'worst_surface':max(err,key=err.get),
        'matrix_error':max(transforms.values()),'motion':test,
        'deviations_um':{k:v*1.e6 for k,v in err.items() if v>3.e-6}}
(root/'checks'/os.getenv('REPORT','roundtrip.json')).write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
print('Structure',len(missing),len(extra),len(changed),len(material_changes),'motion',[(r['worst'],r['peak']) for r in test],flush=True)
assert not missing and not extra and not changed and not material_changes
assert not driver_status['invalid'] and driver_status['total']>35
assert not native_pack['unpacked'] and not native_pack['invalid'] and not loaded_pack['invalid']
assert max(err.values())<3.e-6 and max(transforms.values())<1.e-5
assert all(not result['over_limit'] for result in test)
print('Native / GLB round trip passed.',flush=True)
