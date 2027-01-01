"""Codex 2026-12-26 · 交付件独立重新导入与转轴回归。"""
import bpy,sys,json,math,numpy as np
from mathutils import Vector,Matrix
from pathlib import Path
root=Path(__file__).resolve().parents[1]
glb='glb' in sys.argv
if glb:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(root/'AMR26.glb'))
objects=bpy.data.objects
car=objects['AMR26']
if glb:
    # glTF 导入的空节点默认由四元数驱动；写入欧拉角前先切换实际求值模式。
    for ob in car.children_recursive:
        if ob.type=='EMPTY':ob.rotation_mode='XYZ'
s=bpy.context.scene
all_mesh=[o for o in car.children_recursive if o.type=='MESH']
def update():
    car.update_tag()
    bpy.context.view_layer.update()
def axis(o):
    return np.array(o.matrix_world.translation)
def move(steer,roll,aero):
    if glb:
        objects['steering_wheel'].rotation_euler.y=steer*2.16/17
        for c in ['fl','fr','rl','rr']:
            if c[0]=='f':
                objects['steer_'+c].rotation_euler.z=math.radians(steer*(1+(.0034 if c=='fl' else -.0034)*steer))
            objects['wheel_'+c].rotation_euler.x=math.radians(roll)
        for name,mult in [('front_flap',-.15),('drs_flap',-.25)]:
            objects[name].rotation_euler.x=mult*aero
        for o in all_mesh:
            if not o.data.shape_keys:continue
            for k in o.data.shape_keys.key_blocks[1:]:
                k.value={'Travel':aero,'Left':max(0,steer/17),'Right':max(0,-steer/17)}[k.name]
    else:
        car['Steer']=float(steer)
        car['Roll']=float(roll)
        car['Aero']=float(aero)
    update()
def coords(o):
    m=np.array(o.matrix_world)
    a=np.empty(len(o.data.vertices)*3,dtype='f')
    o.data.vertices.foreach_get('co',a)
    return a.reshape(-1,3)@m[:3,:3].T+m[:3,3]
def evaluated_positions(pose):
    # 取依赖图的求值结果。仅看形变键权重不足以发现 GLB 丢失顶点增量。
    deps=bpy.context.evaluated_depsgraph_get()
    groups={}
    for ob in all_mesh:
        evaluated=ob.evaluated_get(deps)
        points=coords(evaluated)
        used=np.empty(len(evaluated.data.loops),dtype=np.int32)
        evaluated.data.loops.foreach_get('vertex_index',used)
        parent=ob.parent
        while parent and parent.name not in expected:parent=parent.parent
        name=parent.name if parent else 'fixed'
        groups.setdefault(name,[]).append(points[np.unique(used)])
    target=root/'work'/('glb' if glb else 'blend')
    np.savez(str(target)+f'-pose{pose}.npz',**{name:np.vstack(rows).astype('f') for name,rows in groups.items()})
def part(parent,material):
    return next(o for o in objects[parent].children_recursive if o.type=='MESH' and material in o.data.materials[0].name)
move(0,0,0)
expected=['steering_wheel','suspension','front_flap','drs_flap','body','steer_fl','steer_fr','front_linkage','rear_linkage']+[k+c for k in ['upright_','wheel_'] for c in ['fl','fr','rl','rr']]
pivots={name:axis(objects[name]).round(7).tolist() for name in expected}
for name in ('front_flap','drs_flap'):
    assert part(name,'force_india_decals').parent.name==name
assert len([o for o in objects['steering_wheel'].children_recursive if o.name.startswith('LED_')])>=15
assert 'LCD_14' in [o.name for o in objects['steering_wheel'].children_recursive]
assert not any(o.name in ('driver','helmet') for o in objects)
for o in all_mesh:
    assert np.isfinite(coords(o)).all()
    assert o.data.materials
tri=sum(len(o.data.loop_triangles) for o in all_mesh)
verts=np.concatenate([coords(o) for o in all_mesh])
bounds=[v.round(6).tolist() for v in (verts.min(0),verts.max(0),np.ptp(verts,axis=0))]
assert abs(bounds[2][1]-5.429)<.01 and -.002<bounds[0][2]<.002
wheelbase=axis(objects['wheel_rl'])[1]-axis(objects['wheel_fl'])[1]
assert abs(wheelbase-3.399)<.001
poses=[]
for steer,roll,aero in [(-17,0,0),(-8.5,90,.25),(0,180,.5),(8.5,270,.75),(17,360,1)]:
    move(steer,roll,aero)
    fl=objects['wheel_fl']
    if abs(steer)>1:assert abs(axis(fl)[1]+1.479064)>.01
    assert abs(objects['front_flap'].rotation_euler.x+aero*.15)<.00001
    assert abs(objects['drs_flap'].rotation_euler.x+aero*.25)<.00001
    assert abs(objects['steering_wheel'].rotation_euler.y-steer*2.16/17)<.00001
    assert abs(objects['steer_fl'].rotation_euler.z-math.radians(steer*(1+.0034*steer)))<.00001
    travel={}
    for o in all_mesh:
        if not o.data.shape_keys:continue
        ks={k.name:round(k.value,5) for k in o.data.shape_keys.key_blocks[1:]}
        if 'Travel' in ks:assert abs(ks['Travel']-aero)<.0001
        if 'Right' in ks:assert abs(ks['Right']-max(-steer/17,0))<.0001
        travel[o.parent.name]=ks
    assert len(travel)==3
    for c in ['fl','fr','rl','rr']:
        wh=objects['wheel_'+c]
        assert abs(wh.rotation_euler.x-math.radians(roll))<.00001
        assert abs(objects['upright_'+c].rotation_euler.x)<.0001
    for name in ['front_flap','drs_flap','steering_wheel','steer_fl','steer_fr']:
        assert np.linalg.norm(axis(objects[name])-pivots[name])<.000001
    evaluated_positions(len(poses))
    poses.append(dict(steer=steer,roll=roll,aero=aero,FL=axis(fl).round(6).tolist(),links=travel))
move(0,0,0)
radii={}
for c in ['fl','fr','rl','rr']:
    tread=part('wheel_'+c,'tread_medium')
    w=objects['wheel_'+c]
    m=np.array(w.matrix_world.inverted())
    p=coords(tread)@m[:3,:3].T+m[:3,3]
    radii[c]=round(float(np.linalg.norm(p[:,1:],axis=1).max()),6)
    assert .35<radii[c]<.36
if not glb:
    assert all(im.packed_file for im in bpy.data.images if im.users and im.source=='FILE' and im.type=='IMAGE')
    assert all(fc.driver.is_valid for data in [*objects,*bpy.data.shape_keys] if data.animation_data for fc in data.animation_data.drivers)
    for service in (1.,0.):
        car['Service']=service
        update()
        for corner in ('fl','fr','rl','rr'):
            for piece in objects['wheel_'+corner].children:
                hidden=service==1. and corner[0]=='f' and piece['wheel_role']=='rim_tyre'
                assert piece.hide_render==hidden and piece.hide_viewport==hidden, piece.name
    print('PASS Service enabled and restored | all four spindle cores and rotors retained')
    def lamp(name):
        nd=next(n for n in bpy.data.materials[name].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        return nd.inputs['Emission Strength'].default_value
    lcd=bpy.data.materials['LCD_14'].node_tree
    for rpm,aero,rain in [(3500.,0.,0.),(8764.,0.,1.),(8765.,1.,0.),(12500.,1.,1.),(11838.,0.,.68)]:
        car['RPM'],car['Aero'],car['Rain']=rpm,aero,rain
        update()
        status=[lamp('LED_%02d'%n)>1 for n in range(1,16)]
        assert status==[rpm>=8500+265*n for n in range(1,16)]
        assert abs(lamp('Rain • ruby')-rain*4.5)<1e-4
        screen={node.inputs[2].links[0].from_node.image.name:node.inputs[0].default_value for node in lcd.nodes if node.type=='MIX_RGB'}
        assert screen['lcd_open.png']==float(aero>=.999) and screen['lcd_pit.png']==float(rpm<5000)
        print('PASS',int(rpm),'RPM',sum(status),'LEDs',round(lamp('Rain • ruby'),3),'rain',screen)
    assert all(fc.driver.is_valid for m in bpy.data.materials if m.node_tree and m.node_tree.animation_data for fc in m.node_tree.animation_data.drivers)
out=dict(triangles=tri,objects=len(all_mesh),bbox=bounds,wheelbase=wheelbase,pivots=pivots,poses=poses,radii=radii)
file=root/'checks'/('glb.json' if glb else 'blend.json')
file.write_text(json.dumps(out,indent=2,default=float),encoding='utf8')
print('PASS',file.name,tri,bounds,wheelbase,radii,flush=True)
