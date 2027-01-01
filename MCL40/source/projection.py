"""2026-12-26 · Codex。核实优化器、Blender 实际成像平面与图中读点用同一个坐标系。"""
from pathlib import Path
import json
import sys

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

base=Path(__file__).resolve().parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(base/'source'))
from match_photo import LANDMARKS

registration=json.loads((base/'checks/photo-registration.json').read_text())
model=json.loads((base/'checks/axes.json').read_text())
scene=bpy.context.scene
car=scene.objects['MCL40']
# 网页与摄影共用位姿。按原生相机回读，禁止把局部拍摄的额外偏移留在网页端。
def space(p):
    return Vector((p[0],-p[2],p[1]))


cameras=json.loads((base/'checks/cameras.json').read_text(encoding='utf8'))
assert len(cameras)==58 and set(cameras)=={obj.name for obj in scene.objects if obj.type=='CAMERA'}
alignment={}
for name,cfg in cameras.items():
    lens=scene.objects[name]
    location=space(cfg['eye'])
    aim=space(cfg['aim'])
    look=(aim-location).normalized()
    rotation=lens.matrix_world.to_quaternion()
    axis=rotation@Vector((0.,0.,-1.))
    origin=(lens.matrix_world.translation-location).length
    aim_error=(axis-look).length
    mm_error=abs(lens.data.lens-cfg['mm'])
    assert origin<5e-6 and aim_error<5e-6 and mm_error<1e-4,(name,origin,aim_error,mm_error)
    assert abs(lens['ratio']-cfg['ratio'])<1e-6
    assert abs(lens.data.shift_x-cfg.get('shift_x',0.))<1e-6
    assert abs(lens.data.shift_y-cfg.get('shift_y',0.))<1e-6
    if 'ortho' in cfg:
        assert lens.data.type=='ORTHO' and abs(lens.data.ortho_scale-cfg['ortho'])<1e-6
        assert (rotation@Vector((0.,1.,0.))-space(cfg['up'])).length<1e-5
    alignment[name]=dict(distance_m=origin,look_delta=aim_error,focal_delta_mm=mm_error)
camera_report=dict(date='2026-12-27',by='Codex',cameras=alignment)
(base/'checks/cinema').mkdir(exist_ok=True)
(base/'checks/cinema/camera-alignment.json').write_text(json.dumps(camera_report,indent=2),encoding='utf8')
print('相机回读',len(alignment),'最大方向差',max(c['look_delta'] for c in alignment.values()),flush=True)

results={}
for camera,config in registration.items():
    rear=camera=='PhotoRear'
    cam=scene.objects[camera]
    width=2100 if rear else 2688
    height=round(width/cam['ratio'])
    scene.camera=cam
    scene.render.resolution_x=width
    scene.render.resolution_y=height
    scene.render.resolution_percentage=100
    car['PitLift']=1. if rear else 0.
    car.update_tag()
    bpy.context.view_layer.update()
    shift=scene.objects['Chassis'].matrix_world.translation.z-model['ride']
    observed=[]
    actual=[]
    points={}
    for key,(u,v,confidence) in config['anchors'].items():
        x,y,z=LANDMARKS[key]
        if key[:2] not in ('RL','RR','FL','FR'):
            y+=shift
        pos=world_to_camera_view(scene,cam,Vector((x,-z,y)))
        assert pos.z>0 and 0<pos.x<1 and 0<pos.y<1
        predicted=np.array([pos.x*config['width'],(1-pos.y)*config['height']])
        observed.append([u,v])
        actual.append(predicted)
        points[key]=[u,v,*predicted.round(3).tolist()]
    difference=np.array(actual)-observed
    spread=np.linalg.norm(difference,axis=1)
    check=np.array([config['chosen']['diff'][k] for k in points])
    result=results[camera]=dict(pixels=[width,height],width=config['width'],height=config['height'],
            drop_mm=round(shift*1000,3),count=len(points),rms=float(np.sqrt(np.mean(spread**2))),
            alignment_px=float(np.linalg.norm(check-difference,axis=1).max()),points=points)
    print(camera,len(points),result['rms'],result['alignment_px'],flush=True)
(base/'checks/projection.json').write_text(json.dumps(results,indent=2),encoding='utf8')
assert sum(r['count'] for r in results.values())==57
assert max(r['alignment_px'] for r in results.values())<.22
print('已核对三个实拍机位与摄影测量坐标。')
