"""2026-12-27 · Codex。检验影片工程的实体动作、相机、装配切换以及交付文件。"""
from collections import namedtuple
from pathlib import Path
import hashlib
import json
import os
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'checks/cinema'
CUTS = [0,96,180,264,348,420,504,588,684,744,816,888,984,1152]
CIRCUIT = [0,60,120,180,240]
TRACK_SIZE = (3840,2160)
DISPLAY = [0,60,120,156,192]
# 切点按成片从零计数。仪表连续运镜的四个段落分别对应出弯、直道、制动、入弯。
Program = namedtuple('Program','cuts directory video sound prefix size')
STUDIO = Program(CUTS,'frames','MCL40.mp4','MCL40-Foley.wav','',(3840,1600))
TRACK = Program(CIRCUIT,'track','MCL40-Circuit.mp4','MCL40-Circuit.wav','circuit-',TRACK_SIZE)
DASH = Program(DISPLAY,'instruments/sequence','MCL40-Instruments.mp4','MCL40-Instruments.wav','display-',TRACK_SIZE)

def write(name,data):
    OUT.mkdir(exist_ok=True,parents=True)
    file = OUT/(name+'.json')
    file.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')

def digest(path):
    with path.open('rb') as data:
        return hashlib.file_digest(data,'sha256').hexdigest()

def world_positions(subjects,source):
    clouds=[]
    for obj in subjects:
        ev=obj.evaluated_get(source)
        p=np.empty((len(ev.data.vertices),3),'f')
        ev.data.vertices.foreach_get('co',p.ravel())
        m=np.asarray(ev.matrix_world,dtype='f')
        clouds.append(p@m[:3,:3].T+m[:3,3])
    return np.vstack(clouds)


def composition(cam,cloud,source,ratio):
    proj=cam.calc_matrix_camera(source,x=3840,y=round(3840/ratio))
    matrix=np.asarray(proj@cam.matrix_world.inverted(),dtype='f')
    vals=cloud@matrix[:,:3].T+matrix[:,3]
    ndc=vals[:,:2]/vals[:,3,None]
    box=np.r_[ndc.min(0),ndc.max(0)]*.5+.5
    margin=round(100*float(min(box[0],box[1],1.-box[2],1.-box[3])),3)
    return box,margin,float(vals[:,3].min())


def rain_response(scene):
    # 从工程实际重开后关灯、半亮与全亮。保留原值，回读灯珠、镜头散射和场景反光的联动。
    import bpy
    o=scene.objects
    car=o['MCL40']
    effect=scene.compositor_effects['Afterglow • optics']
    assert scene.render.use_compositing and effect.enable_for_render
    group=effect.node_group
    aov=scene.view_layers[0].aovs['Signal • source']
    assert aov.is_valid and aov.type=='COLOR'
    for node in group.nodes:
        if node.type=='BLUR':
            assert node.inputs['Image'].links[0].from_socket.name==aov.name
    blends=[n.inputs[0] for n in group.nodes if n.type=='MIX']
    assert len(blends)==2
    emitters=[o[tag+' • red emitters'] for tag in ('RIS','Plate L','Plate R')]
    counts=[len(p.vertex_groups) for p in emitters]
    assert counts==[13,15,15]
    sources=[p.data.materials[0].node_tree for p in emitters]
    for tree in sources:
        assert any(n.type=='OUTPUT_AOV' and n.aov_name==aov.name for n in tree.nodes)
    lifts=[tree.nodes['Principled BSDF'].inputs['Emission Strength'] for tree in sources]
    assert 'Red signal' not in o
    spill=o['Rain • inner spill'].data
    result=dict(cells=counts,channel=aov.name,samples=[])
    original=car['Rain']
    assert original==1.
    for level in (0.,.5,1.):
        car['Rain']=level
        car.update_tag()
        bpy.context.view_layer.update()
        values=[n.default_value for n in lifts+blends]
        result['samples'].append(dict(rain=level,emission=values[:3],scatter=values[3:],spill_w=spill.energy))
    assert car['Rain']==original
    low,mid,high=result['samples']
    assert np.allclose(low['emission'],.115) and np.allclose(low['scatter'],0.)
    assert low['spill_w']==0.
    assert high['emission'][0]>high['emission'][1]==high['emission'][2]>0.
    for key in ('emission','scatter','spill_w'):
        assert np.all(np.asarray(high[key])>0.)
        assert np.allclose(np.add(low[key],high[key])*.5,mid[key])
    return result


def native_circuit(scene):
    # 重新打开两份有实际相机、车轮和声轨的工程。从快门首尾的世界变换反算轮速。
    import bpy
    import math
    name=scene['circuit_motion']
    night=name=='Afterglow'
    offset=120 if night else 0
    o=scene.objects
    car=o['MCL40']
    cam=scene.camera
    moving=o['Circuit • '+name+' moving scenery']
    hubs=[o['Spin'+axle] for axle in ('FL','FR','RL','RR')]
    marks=sorted(m.frame for m in scene.timeline_markers)
    assert name in ('Apex','Afterglow') and marks==[1,61]
    assert scene.frame_start==1 and scene.frame_end==120 and scene.render.fps==24
    assert scene.render.use_motion_blur and not scene.render.use_sequencer
    assert (scene.render.resolution_x,scene.render.resolution_y)==TRACK_SIZE
    assert all(im.packed_file for im in bpy.data.images if im.source=='FILE' and im.users)
    strip,=[track for track in scene.sequence_editor.strips if track.type=='SOUND']
    assert strip.frame_final_start==1 and strip.frame_final_duration==120 and not strip.mute
    assert strip.frame_offset_start==offset and strip.sound.packed_file
    sound=hashlib.sha256(strip.sound.packed_file.data).hexdigest()
    assert sound==digest(ROOT/'renders/film/MCL40-Circuit.wav')
    scene.frame_set(1)
    subjects=[p for p in car.children_recursive if p.type=='MESH' and not p.hide_render]
    layers=('McLaren • livery film','Norris • lettering','LN1','HaloClub','HaloWork','HaloCat','Shanghai')
    labels={p:p.parent.matrix_world.inverted()@p.matrix_world for p in subjects
            if any(m and m.name.startswith(layers) for m in p.data.materials)}
    assert len(labels)>=30
    radius=76.
    v0,acc,rpm=(18.,.58,7020.) if night else (43.4,.8,10100.)
    centers=[p.matrix_world.translation.copy() for p in hubs]
    scale=np.ones(4) if night else np.array([math.hypot(p.x+radius,p.y+1.59245)/radius for p in centers])
    report=dict(date='2026-12-27',by='Codex',scene=name,file_sha256=digest(Path(bpy.data.filepath)),
                embedded_audio_sha256=sound,sound_offset=offset,decals=len(labels),motion=[],composition={},
                samples=scene.cycles.samples,denoise=scene.cycles.denoiser,axle_factor=scale.tolist())
    report.update(quality=scene.cycles.denoising_quality,prefilter=scene.cycles.denoising_prefilter,
                  denoise_gpu=scene.cycles.denoiser=='OPTIX' or scene.cycles.denoising_use_gpu,
                  threshold=scene.cycles.adaptive_threshold,persistent=scene.render.use_persistent_data,
                  tiles=scene.cycles.use_auto_tile,tile_size=scene.cycles.tile_size)
    if night:
        report['rain_response']=rain_response(scene)
    source=bpy.context.evaluated_depsgraph_get()
    for local in range(120):
        f=local+1
        number=offset+local
        t=local/24
        scene.frame_set(f)
        exposure=scene.render.motion_blur_shutter
        expected=24./(62 if night else (84 if f<=60 else 172))
        assert abs(exposure-expected)<1e-5
        distance=-moving.location.y if night else -moving.rotation_euler.z*radius
        assert abs(distance-t*(v0+.5*acc*t))<.0002,(number,distance)
        assert abs(car['RPM']-rpm*(1+acc*t/v0))<.02
        assert cam.data.dof.focus_distance>.18 and cam.data.lens>10
        if not night:
            assert abs(o['Morning'].matrix_world.to_3x3()[2][2]-.665)<.005
        if number//60!=1 and local%60 in (0,15,30,45,59):
            points=world_positions(subjects,source)
            box,margin,z=composition(cam,points,source,16/9)
            assert margin>1. and z>cam.data.clip_start,(number,margin)
            report['composition'][number]=dict(bbox=box.round(6).tolist(),margin_pct=margin)
        positions,angles=[],[]
        drift=0.
        for sub in (f-.5*exposure,f+.5*exposure):
            base=math.floor(sub)
            scene.frame_set(base,subframe=sub-base)
            positions.append(cam.matrix_world.translation.copy())
            angles.append([p.rotation_euler.x for p in hubs])
            for part,basis in labels.items():
                error=part.parent.matrix_world.inverted()@part.matrix_world-basis
                drift=max(drift,*(abs(v) for row in error for v in row))
        speeds=(np.array(angles[0])-angles[1])*.354*24/exposure
        difference=float(np.abs(speeds-scale*(v0+acc*t)).max())
        travel=(positions[0]-positions[1]).length*1000.
        # 百米行程的欧拉角保留为浮点数。容限用于识别自动缓动与跳帧。
        assert drift<.00002 and difference<.04 and travel<80.,(number,drift,difference,travel)
        report['motion'].append(dict(frame=number,distance=distance,rim_metres_per_s=speeds.round(5).tolist(),
                                     error=difference,camera_mm=travel,decal_drift=drift,shutter_ms=exposure*1000./24))
    report['max_speed_error']=max(r['error'] for r in report['motion'])
    report['max_decal_drift']=max(r['decal_drift'] for r in report['motion'])
    report['max_camera_travel_mm']=max(r['camera_mm'] for r in report['motion'])
    write('circuit-'+name,report)
    print('PASS',name,len(report['motion']),'frames • wheel speeds',report['max_speed_error'],
          'decal drift',report['max_decal_drift'],'camera mm',report['max_camera_travel_mm'],flush=True)


def socket_projection(scene,cam,proj,pivots):
    # 铰点在销轴内部。另取朝向相机的六角孔，校对近景的端面视差。
    from mathutils import Vector
    front=cam.name=='AeroFrontLink'
    names=('Front • upper pivot L','Front • lower pivot L') if front else ('Rear • actuator shaft','Rear • hinge pin')
    eye=cam.matrix_world.translation
    def pixel(world):
        q=proj@world.to_4d()
        assert q.w>0
        return [round(960*(1+q.x/q.w),5),round(540*(1-q.y/q.w),5)]
    def distance(mesh):
        middle=sum((v.co for v in mesh.data.vertices),Vector())/len(mesh.data.vertices)
        return (eye-mesh.matrix_world@middle).length_squared
    row={}
    for kind,name,pivot in zip(('fixed','tip'),names,pivots):
        sockets=[scene.objects[name+' • socket'+end] for end in ('','.001')]
        obj=min(sockets,key=distance)
        faces=[p for p in obj.data.polygons if len(p.vertices)==6]
        assert len(faces)==2
        outer=min(faces,key=lambda p:(eye-obj.matrix_world@p.center).length_squared)
        corners=[pixel(obj.matrix_world@obj.data.vertices[k].co) for k in outer.vertices]
        surface=pixel(obj.matrix_world@outer.center)
        axis=np.round(np.array(pivot)*[1920,1080],5).tolist()
        assert all(0<x<1920 and 0<y<1080 for x,y in corners)
        row[kind]=dict(mesh=obj.name,socket=surface,pivot=axis,corners=corners)
    return row


def native_wings(scene):
    # 重开后读取实际动画。机位的两个极限帧必须使用相同的投影矩阵、焦距和曝光。
    import math
    import bpy
    from mathutils import Vector
    o=scene.objects
    car=o['MCL40']
    photos=json.loads(scene['MCL40_Aero'])
    markers=sorted((m.frame,m.camera.name)for m in scene.timeline_markers if m.camera)
    assert scene.frame_start==1 and scene.frame_end==2000
    assert scene.render.fps==100 and scene.render.fps_base==1
    assert (scene.render.resolution_x,scene.render.resolution_y)==(3840,2160)
    assert not scene.render.use_motion_blur and not bpy.data.libraries
    assert [k for k,cam in markers]==[1,501,1001,1501] and len(photos)==8
    assert scene['Demo_ms']==190 and len(bpy.data.texts['Credits'].as_string())>100
    active=[p for p in bpy.data.images if p.source=='FILE' and p.users]
    assert all(p.packed_file for p in active)
    fields=['FrontFlapL','FrontFlapR','RearFlap']
    for key in fields:
        c,=o[key].animation_data.drivers
        assert c.driver.is_valid and c.driver.is_simple_expression and not c.keyframe_points
    data=dict(date='2026-12-27',author='Codex',file_sha256=digest(Path(bpy.data.filepath)),
              packed_images=len(active),frames=scene.frame_end,markers=markers,
              fps=scene.render.fps,step_ms=1,wing_ms=scene['Demo_ms'],poses={},ramps=0)
    deps=bpy.context.evaluated_depsgraph_get()
    deltas=[]
    rod_min=np.full(3,np.inf)
    rod_max=np.zeros(3)
    pose_names={v[1]:k for k,v in photos.items()}
    tracks={}
    sockets={}
    reverse={}
    def point(point_world,clip):
        xy=clip@point_world.to_4d()
        assert xy.w>0
        return [round(float(.5+.5*xy.x/xy.w),6),round(float(.5-.5*xy.y/xy.w),6)]
    for f in range(1,scene.frame_end+1):
        scene.frame_set(f)
        view,u=divmod(f-1,500)
        cam=scene.camera
        assert cam.name==markers[view][1]
        t=max(0.,min(1.,(u-35)/190.,(455-u)/190.))
        expected=t*t*(3.-2.*t)
        assert abs(car['Aero']-expected)<.000003
        if 35<=u<=225 or 265<=u<=455:
            data['ramps']+=1
        rod=[]
        for key,amount in zip(fields,(9.5,9.5,27.)):
            flap=o[key]
            deltas.append(abs(flap.rotation_axis_angle[0]-math.radians(amount*expected)))
            ram=o[key.replace('Flap','Ram')]
            piston=o[key.replace('Flap','Rod')]
            length=(ram.matrix_world.translation-piston.matrix_world.translation).length
            assert ram['length_m']+piston['length_m']-length>.004
            assert length-max(ram['length_m'],piston['length_m'])>.004
            rod.append(1000*length)
        rod_min=np.minimum(rod_min,rod)
        rod_max=np.maximum(rod_max,rod)
        # 采集实际机构在当前图像坐标中的轨迹。返回时按相反顺序对同一销轴做独立检查。
        if view in (1,3) and (35<=u<=225 or 265<=u<=455):
            anchor,moving=('FrontRamL','FrontRodL') if view==1 else ('RearRam','RearRod')
            projection=cam.calc_matrix_camera(deps,x=3840,y=2160)@cam.matrix_world.inverted()
            fixed,tip=[point(o[k].matrix_world.translation,projection) for k in (anchor,moving)]
            length=round(rod[0 if view==1 else 2],5)
            # 25 fps 影片取每四帧的中间时刻。静止段共用起止两幅原片。
            if u<=225 and (u==35 or u%4==1):
                sockets.setdefault(cam.name,{})[f]=socket_projection(scene,cam,projection,(fixed,tip))
            track=tracks.setdefault(cam.name,dict(fixed=fixed,tip=[],length_mm=[]))
            assert fixed==track['fixed'] and all(.02<d<.98 for d in tip)
            if u<=225:
                track['tip'].append(tip)
                track['length_mm'].append(length)
            else:
                i=455-u
                distances=reverse.setdefault(cam.name,[])
                distances.append(max(abs(track['tip'][i][k]-tip[k])*size for k,size in enumerate((3840,2160))))
                assert abs(track['length_mm'][i]-length)<.0005
        if f not in pose_names:
            continue
        title=pose_names[f]
        assert photos[title][0]==cam.name and car['Aero']==float(title.endswith('Straight'))
        projection=cam.calc_matrix_camera(deps,x=3840,y=2160)@cam.matrix_world.inverted()
        info=dict(frame=f,camera=cam.name,axis_length_mm=rod,control=car['Aero'],
                  world=[list(r) for r in cam.matrix_world],projection=[list(r)for r in projection],
                  lens_mm=cam.data.lens,aperture=cam.data.dof.aperture_fstop,
                  focus_m=cam.data.dof.focus_distance,exposure=scene.view_settings.exposure)
        if 'Link' in title:
            names=('FrontRamL','FrontRodL') if view==1 else ('RearRam','RearRod')
            points=[point(o[k].matrix_world.translation,projection) for k in names]
            info['links_xy']=points
            assert all(.02<d<.98 for pt in points for d in pt),points
        data['poses'][title]=info
    for _,cam in markers:
        a,b=[data['poses'][cam+mode]for mode in ('Corner','Straight')]
        for k in ('world','projection','lens_mm','aperture','focus_m','exposure'):
            assert a[k]==b[k],(cam,k)
    assert data['ramps']==1528 and len(deltas)==6000 and max(deltas)<.000002
    data.update(min_mm=rod_min.tolist(),max_mm=rod_max.tolist(),
                max_error_rad=max(deltas),hinge_reads=len(deltas),passed=True)
    assert set(tracks)=={'AeroFrontLink','AeroRearLink'}
    for camera,track in tracks.items():
        assert len(track['tip'])==len(track['length_mm'])==len(reverse[camera])==191
        assert max(reverse[camera])<.01
        for i,mode in ((0,'Corner'),(-1,'Straight')):
            assert [track['fixed'],track['tip'][i]]==data['poses'][camera+mode]['links_xy']
        sign=1 if camera=='AeroFrontLink' else -1
        assert np.min(np.diff(track['length_mm'])*sign)>0
    write('delivery-wing-paths',dict(date='2026-12-27',author='Codex',source=data['file_sha256'],
        step_ms=1,passes=2,size=[3840,2160],tracks=tracks,
        return_max_px={k:max(v) for k,v in reverse.items()},passed=True))
    assert len(sockets)==2 and all(len(v)==49 for v in sockets.values())
    write('delivery-socket-projection',dict(by='Codex',date='2026-12-27',source=data['file_sha256'],
        size=[1920,1080],unit='px',cameras=sockets,passed=True))
    write('delivery-wing-study',data)
    print('AERO',data['ramps'],'active samples',len(deltas),'rotations',max(deltas),'radians',flush=True)


def native_section(scene):
    # 在重开的原生工程里测量剖视路径、旋转净空、循环接缝和相机边界。
    import bpy
    import csv
    from math import radians, sin, cos, tau
    from mathutils import Matrix, Vector
    from mathutils.bvhtree import BVHTree
    objects=scene.objects
    scene.frame_set(1)
    deps=bpy.context.evaluated_depsgraph_get()
    cam=objects[scene['MCL40_Section']]
    assert scene.camera==cam and scene.render.use_motion_blur
    assert scene.frame_start==1 and scene.frame_end==360 and scene.render.fps==30 and scene.render.fps_base==1
    assert (scene.render.resolution_x,scene.render.resolution_y)==(3840,2160)
    assert not bpy.data.libraries and all(im.packed_file for im in bpy.data.images if im.source=='FILE' and im.users)
    mounting=objects['CamberFL']
    spin=objects['SpinFL']
    car=objects['MCL40']
    parts={k:objects['Cut • '+k]for k in ('A','B','Inner','Outer','Caliper')}
    counts={k:len(v.children)for k,v in parts.items()}
    assert counts==dict(A=28,B=19,Inner=8,Outer=10,Caliper=49)
    spinning=[x for x in spin.children if x.type=='MESH']
    fixed=[x for x in objects if x.type=='MESH' and x.parent and x.parent!=spin]
    assert len(spinning)==78 and len(fixed)==117
    assert all(not x.hide_render and x.visible_get() for x in spinning+fixed)
    assert all(np.max(np.abs(np.asarray(x.matrix_local)-np.eye(4)))<1.e-6 for x in spinning+fixed)
    # 旋转的 78 件在其自身坐标中只建树一次，其他 117 件随每一帧变换到轮轴系。
    rotor=[(x.name,BVHTree.FromObject(x,deps))for x in spinning]
    windings=world_positions(spinning,deps)
    get=lambda m:np.asarray(m,dtype='f')
    def placed(pose,p):
        a=get(pose)
        return p@a[:3,:3].T+a[:3,3]
    spinning_local=placed(spin.matrix_world.inverted(),windings)
    base_inverse=mounting.matrix_world.inverted()
    static={}
    faces=[]
    offset=0
    for handle in (mounting,*parts.values()):
        group=[x for x in fixed if x.parent==handle]
        pts=placed(handle.matrix_world.inverted(),world_positions(group,deps))
        static[handle]=pts
        for x in group:
            # 坐标和三角面都取倒角修饰器求值后的几何。
            mesh=x.evaluated_get(deps).data
            mesh.calc_loop_triangles()
            faces.extend(tuple(i+offset for i in tri.vertices)for tri in mesh.loop_triangles)
            offset+=len(mesh.vertices)
    assert offset==sum(len(x)for x in static.values())
    report=dict(date='2026-12-28',by='Codex',source=digest(Path(bpy.data.filepath)),duration=12.0,groups=counts,
                rolling=len(rotor),stationary=len(fixed),bvh=0,frames=[],intersections=[],composition={},readouts=[])
    def expected(i):
        t=min(i,360-i)
        def ease(a,b):
            w=min(1.,max(0.,(t-a)/(b-a)))
            return 6*w**5-15*w**4+10*w**3
        a=.13*ease(36,68)
        x=ease(68,99)
        y=ease(99,124)
        z=ease(124,139)
        c=.14*ease(139,157)
        return {'A':(.330*x,-sin(-.704)*a,cos(-.704)*a),'B':(-.345*x,-sin(1.89)*a,cos(1.89)*a),
                'Inner':(.310*y,-.007*z,-.110*z),'Outer':(-.269*y,-.007*z,-.110*z),
                'Caliper':(0.,-sin(-2.53)*c,cos(-2.53)*c)}
    first={}
    margins=[]
    for i in range(361):
        scene.frame_set(i+1)
        poses=expected(i)
        # 分解向量使用外倾坐标。全部五组只平移，卡钳归位后也不随盘转动。
        err=max(float(np.max(np.abs(get(base_inverse@parts[k].matrix_world)-get(Matrix.Translation(Vector(p))))))for k,p in poses.items())
        spin_angle=i+.70*sin(tau*i/360)*180/np.pi
        assert abs(car['Roll']-spin_angle)<.00008
        err=max(err,float(np.max(np.abs(get(base_inverse@spin.matrix_world)-get(Matrix.Rotation(-radians(spin_angle),4,'X'))))))
        assert err<2.e-6,(i,err)
        check=[spin,cam,*parts.values()]
        if i==0:first={x.name:get(x.matrix_world).copy()for x in check}
        if i==360:
            report['closure_error']=max(float(np.max(np.abs(get(x.matrix_world)-first[x.name])))for x in check)
            assert report['closure_error']<.000001
            break
        clouds=[placed(p.matrix_world,pts)for p,pts in static.items()]
        still=np.vstack(clouds)
        tree=BVHTree.FromPolygons(placed(spin.matrix_world.inverted(),still).tolist(),faces,all_triangles=True)
        for name,part in rotor:
            contact=tree.overlap(part)
            report['bvh']+=1
            if contact:report['intersections'].append([i+1,name,len(contact)])
        cloud=np.vstack([still,placed(spin.matrix_world,spinning_local)])
        box,margin,near=composition(cam,cloud,deps,16/9)
        margins.append(margin)
        assert near>cam.data.clip_start and margin>2.,(i,box,margin)
        d=[round(float(v.location.length*1000),4)for v in parts.values()]
        report['readouts'].append([i+1,round(i/30,6),round(float(car['Roll']),5),*d])
        report['frames'].append(dict(frame=i+1,error=err,margin=margin,box=box.round(6).tolist()))
        if i%60==0:print('SECTION FRAME',i+1,margin,err,len(report['intersections']),flush=True)
    assert not report['intersections'],report['intersections'][:12]
    assert report['bvh']==28080
    report['margin']=min(margins)
    for name,(lens,frame)in json.loads(scene['SectionPlates']).items():
        scene.frame_set(frame)
        subjects=list(parts['Caliper'].children) if name.startswith('Pad')else spinning+fixed
        box,margin,near=composition(objects[lens],world_positions(subjects,deps),deps,16/9)
        assert margin>3. and near>objects[lens].data.clip_start
        report['composition'][name]=dict(frame=frame,lens=lens,margin=margin,box=box.round(6).tolist())
    table=ROOT/'renders/brake/MCL40-Section.csv'
    table.parent.mkdir(exist_ok=True,parents=True)
    with table.open('w',encoding='utf-8',newline='')as fd:
        labels=['Frame','Time_s','Roll_deg','Shield_A_mm','Shield_B_mm','Inner_mm','Outer_mm','Caliper_mm']
        writer=csv.writer(fd)
        writer.writerow(labels)
        writer.writerows(report['readouts'])
    report.update(table=table.relative_to(ROOT).as_posix(),table_sha=digest(table),passed=True)
    write('section-native',report)
    print('SECTION OK',report['bvh'],report['margin'],report['closure_error'],flush=True)


def native():
    import bpy
    from math import degrees
    scene = bpy.context.scene
    if scene.get('MCL40_Section'):
        return native_section(scene)
    if scene.get('MCL40_Aero'):
        return native_wings(scene)
    if scene.get("circuit_motion"):
        return native_circuit(scene)
    o = scene.objects
    rack = set(o['Rack'].children_recursive)
    car = o['MCL40']
    subjects = [p for p in car.children_recursive if p.type=='MESH']
    source = bpy.context.evaluated_depsgraph_get()
    markers = sorted(v.frame-1 for v in scene.timeline_markers)
    assert scene.render.fps==24 and scene.frame_start==1 and scene.frame_end==1152
    assert markers == CUTS[:-1] and scene.camera.name=='Film • CinemaScope'
    assert all(im.packed_file for im in bpy.data.images if im.source=='FILE' and im.users)
    report = dict(date='2026-12-27',by='Codex',cuts=markers,frames=1152,poses={},composition={})
    strip, = [track for track in scene.sequence_editor.strips if track.type=='SOUND']
    assert strip.frame_final_start==1 and strip.frame_final_duration==1152 and not strip.mute
    assert strip.sound.packed_file and scene.render.use_motion_blur
    report['embedded_audio_sha256']=hashlib.sha256(strip.sound.packed_file.data).hexdigest()
    assert report['embedded_audio_sha256']==digest(ROOT/'renders/film/MCL40-Foley.wav')
    assert (scene.render.resolution_x,scene.render.resolution_y)==(3840,1600)
    report['file_sha256']=digest(Path(bpy.data.filepath))
    report['samples']=scene.cycles.samples
    report['denoise']=scene.cycles.denoiser
    report.update(quality=scene.cycles.denoising_quality,prefilter=scene.cycles.denoising_prefilter,
                  denoise_gpu=scene.cycles.denoiser=='OPTIX' or scene.cycles.denoising_use_gpu,
                  threshold=scene.cycles.adaptive_threshold,persistent=scene.render.use_persistent_data,
                  tiles=scene.cycles.use_auto_tile,tile_size=scene.cycles.tile_size)
    errors=[]
    def pose(f):
        scene.frame_set(f+1)
        bpy.context.view_layer.update()
    def actuator(f):
        pose(f)
        front = [round(degrees(o['FrontFlap'+t].rotation_axis_angle[0]),4) for t in 'LR']
        back = round(degrees(o['RearFlap'].rotation_axis_angle[0]),4)
        shift = [round(o['Paddle'+t].rotation_euler.z,5) for t in 'LR']
        wheels = [round(o['Carrier'+t].location.x,5) for t in ('FL','FR','RL','RR')]
        levels = [m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value
                  for m in bpy.data.materials if m.name.startswith('SW • Rev ')]
        assert len(levels)==15
        visible = {p for p in subjects if not p.hide_render}
        if 588<=f<744:
            assert visible == {p for p in rack if p.type=='MESH'}, f
        elif 420<=f<504:
            assert not visible.intersection(o['CoolerL'].children_recursive),f
            assert visible.intersection(o['ManifoldL'].children_recursive),f
        elif 348<=f<420:
            assert not visible.intersection(o['CarrierFL'].children_recursive),f
            assert not any(p.name.startswith('Shroud • disc ') for p in o['CamberFL'].children if p in visible)
            assert o['Caliper • milled body FL'] in visible and o['Rotor • open galleries FL'] in visible
        else:
            assert len(visible)==len(subjects), (f,len(visible),len(subjects))
            assert o['Shroud • disc caliper duct FL'] in visible
            assert o['Caliper • pin bank RL'] in visible and o['Shroud • rear window frame RR'] in visible
        info = dict(front=front,rear=back,wheels=wheels,paddles=shift,
                    diodes=sum(v>1 for v in levels),rain=round(car['Rain'],4),
                    visible_meshes=len(visible))
        report['poses'][str(f)] = info
        return info
    origin = actuator(0)
    assert origin['diodes']==0 and origin['rear']==0. and not any(origin['wheels'])
    assert actuator(201)['front'][0]<actuator(216)['front'][0]<actuator(224)['front'][0]
    assert actuator(232)['front']==[9.5,9.5]
    assert actuator(288)['wheels']!=origin['wheels']
    pulled = actuator(336)['wheels']
    assert pulled[0]<-.4 and pulled[0]==pulled[2]==-pulled[1]==-pulled[3],pulled
    for f in (353,471,524,590,701,911):
        actuator(f)
    assert actuator(607)['diodes']==0 and 0<actuator(624)['diodes']<15
    assert actuator(648)['diodes']==15 and actuator(661)['diodes']==0
    assert actuator(697)['paddles'][1]<-.035 and actuator(703)['paddles']==[0,0]
    assert actuator(720)['paddles'][0]>.035 and actuator(726)['paddles']==[0,0]
    assert actuator(754)['rear']==0. and actuator(801)['rear']==27.
    assert actuator(822)['rain']<.2 and actuator(851)['rain']==1.
    assert actuator(1151)['rain']==0.
    def positions():
        return world_positions(subjects,source)
    def framing(key,cam,cloud,ratio=2.4):
        assert np.hypot(cam.location.x,cam.location.y-.302)<10.28,key
        box,margin,depth=composition(cam,cloud,source,ratio)
        report['composition'][key]=dict(bbox=box.round(6).tolist(),margin_pct=margin)
        print(key,'margin',margin,flush=True)
        if margin<1. or depth<.01:
            errors.append(key)
    pose(1065)
    whole=positions()
    for name in ['Vertical','Obsidian','Profile']:
        framing(name,o[name],whole,o[name]['ratio'])
    for f in [0,41,95,264,297,322,345,888,932,983,984,1031,1075,1110,1151]:
        pose(f)
        framing(str(f),scene.camera,positions() if 264<=f<348 else whole)
    # 按实际渲染帧遍历轨迹，检查切点收快门、焦距、透视连续性与非预期的跨镜跳变。
    report['motion']=[]
    for start,end in zip(CUTS,CUTS[1:]):
        previous=None
        distances,angles,stop,focus=[],[],[],[]
        for f in range(start,end):
            pose(f)
            cam=scene.camera
            pos,q=cam.location.copy(),cam.rotation_quaternion.normalized()
            if previous:
                distances.append((pos-previous[0]).length)
                angles.append(degrees(2*np.arccos(min(1.,abs(q.dot(previous[1]))))))
            previous=(pos,q)
            focus.append(cam.data.dof.focus_distance)
            stop.append(scene.render.motion_blur_shutter)
            assert cam.data.dof.use_dof and 20<cam.data.lens<100 and focus[-1]>.05
        info=dict(start=start,end=end-1,max_shift_m=max(distances),max_angle_deg=max(angles),
                  min_focus_m=min(focus),max_focus_m=max(focus),shutter=[stop[0],max(stop),stop[-1]])
        report['motion'].append(info)
        print('分镜',start,end-1,'位移上限',round(max(distances),4),'转角',round(max(angles),4),flush=True)
        if max(distances)>.095 or max(angles)>2.5 or min(distances)<1e-7:
            errors.append(['轨迹',start])
        if max(stop[0],stop[-1])>1e-6 or min(stop[1:-1])<.375:
            errors.append(['切点快门',start])
    report['errors']=errors
    write(os.getenv('FILM_REPORT','animation'),report)
    assert not errors, errors
    print('PASS • film / motion / framing',flush=True)



def report_info(file):
    return dict(path=file.relative_to(ROOT).as_posix(),sha256=digest(file),bytes=file.stat().st_size)


def frames(item=STUDIO):
    # 仅制作期间需要无损序列。归档解压后的成片验证可独立运行。
    from PIL import Image
    folder=ROOT/'work/cinema'/item.directory
    count=item.cuts[-1]
    files=[folder/f'{f:04d}.png' for f in range(count)]
    size=item.size
    missing=[p.name for p in files if not p.is_file()]
    assert not missing, missing[:16]
    data={'date':'2026-12-27','by':'Codex','frames':[]}
    for f,p in enumerate(files):
        with Image.open(p) as im:
            assert im.size==size and im.mode=='RGB' and im.format=='PNG',p
            im.verify()
        data['frames'].append(report_info(p))
        if (f+1)%144==0:
            print('PNG',f+1,'/',len(files),flush=True)
    data['bytes']=sum(row['bytes'] for row in data['frames'])
    data['unique_files']=len({row['sha256'] for row in data['frames']})
    # 主片最后两秒有收黑。收光前的帧、仪表和跟拍全段必须各不相同。
    n=1104 if item is STUDIO else count
    assert len({row['sha256'] for row in data['frames'][:n]})==n
    write(item.prefix+'frames',data)
    print('序列通过',len(files),'帧',data['bytes'],'字节',flush=True)


def prints():
    from PIL import Image
    plates=sorted((ROOT/'renders/plates').glob('*.png'))
    circuit=sorted((ROOT/'renders/circuit').glob('*.png'))
    thumbs=sorted((ROOT/'renders/thumbs').glob('*.jpg'))
    base=[ROOT/'renders'/(k+'.png') for k in
          ['Side','Front','Rear','Top','Driver','WheelFront','WheelBack']]
    proofs=[OUT/(k+'Proof.png') for k in ['Halo','Club']]
    compared=[ROOT/'renders/comparison'/(k+'.png') for k in ['PhotoQ','PhotoFP1','PhotoRear']]
    poster=ROOT/'renders/film/Poster.jpg'
    road=ROOT/'renders/film/Circuit.jpg'
    power=ROOT/'renders/film/Instruments.jpg'
    assert (len(plates),len(circuit),len(thumbs))==(28,2,30)
    assert {p.stem for p in plates+circuit}=={p.stem for p in thumbs}
    records={}
    for p in plates+circuit+base+proofs+compared+thumbs+[poster,road,power]:
        info=report_info(p)
        with Image.open(p) as im:
            im.verify()
        with Image.open(p) as im:
            im.load()
            w,h=im.size
            assert im.mode in ('RGB','RGBA')
            if p in plates+circuit:
                assert (p.stem=='Pedals' and w>=3200) or max(w,h)>=3840,p
            if p in circuit:
                assert (w,h)==(4096,2304)
            if p.stem=='Vertical' and p.suffix=='.png':
                assert (w,h)==(2160,3840)
            if p==poster:
                assert (w,h)==(2160,900)
            if p in (road,power):
                assert (w,h)==(2160,1215)
            if p in thumbs:
                original=records[p.stem+'.png']['size']
                assert abs(original[0]*h/(original[1]*w)-1)<.005 and w>=960
            im.thumbnail((224,224),Image.Resampling.LANCZOS)
            a=np.asarray(im.convert('RGB'),dtype='f')
            y=a@[.2126,.7152,.0722]
            assert np.std(y)>6, p
            info.update(size=[w,h],mean=round(float(y.mean()),3),contrast=round(float(y.std()),3))
            records[p.name]=info
    assert len(records)==len({p['sha256'] for p in records.values()})==75
    write('prints',{'date':'2026-12-27','by':'Codex','images':records})
    print('静帧通过',len(plates+circuit),'幅追加摄影、',len(thumbs),'幅预览及',len(records)-60,'幅其他图像')


def decode(args):
    import subprocess
    return subprocess.check_output(['ffmpeg','-nostdin','-hide_banner','-loglevel','error',
                                    '-xerror','-threads','3','-filter_threads','2',*args])


def picture_quality(folder,video,cuts=CUTS,report='source-vs-film'):
    # 编码前后统一量程与采样。比较的是影片和同一 YUV 母版，不包含 RGB 转 4:2:0 的损失。
    import subprocess
    import math
    target=Path('work/cinema')/(report+'.txt')
    (ROOT/target).parent.mkdir(exist_ok=True,parents=True)
    yuv=('scale=in_range=pc:out_color_matrix=bt709:out_range=tv:'
         'flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p')
    graph=(f'[0:v]{yuv},settb=AVTB,setpts=PTS-STARTPTS[ref];'
           '[1:v]settb=AVTB,setpts=PTS-STARTPTS[test];'
           f'[test][ref]psnr=stats_file={target.as_posix()}:stats_version=2:shortest=1:repeatlast=0[v]')
    subprocess.run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-xerror',
                    '-filter_complex_threads','3','-threads','3','-framerate','24','-start_number','0',
                    '-i',str(folder/'%04d.png'),'-threads','3','-i',str(video),
                    '-filter_complex',graph,'-map','[v]','-an','-f','null','-'],cwd=ROOT,check=True)
    lines=(ROOT/target).read_text().splitlines()
    rows=[dict(t.split(':',1) for t in row.split()) for row in lines if row.startswith('n:')]
    assert [int(r['n']) for r in rows]==list(range(1,cuts[-1]+1))
    def interval(l,r):
        sub=rows[l:r]
        # ffmpeg 将统计文件中的数值保留到小数点后两位。对完全相同的暗帧记为零误差。
        def rms(key):
            psnr=np.array([float(a[key]) for a in sub])
            error=float(np.mean(10.**(-psnr*.1)))
            return round(-10*math.log10(error),3) if error>0 else None
        values=[float(a['psnr_y']) for a in sub]
        return dict(first=l,last=r-1,frames=r-l,psnr_dB=rms('psnr_avg'),
                    luma_dB=rms('psnr_y'),worst_luma_dB=min(values),worst_frame=l+int(np.argmin(values)))
    full=interval(0,cuts[-1])
    chapters=[interval(l,r) for l,r in zip(cuts,cuts[1:])]
    write(report,{'date':'2026-12-27','by':'Codex','movie':report_info(video),
                  'reference':'PNG → BT.709, TV, YUV 4:2:0, 8 bit; FFmpeg psnr',
                  'full':full,'chapters':chapters})
    print('各帧对照',full,flush=True)
    assert full['luma_dB']>38 and full['worst_luma_dB']>32,full


def loudness(item=STUDIO):
    # 以音频自身的输入电平检验，避免只读取预设目标。
    import subprocess
    measurements={}
    files=(item.sound,item.video)
    for name in files:
        path=ROOT/'renders/film'/name
        response=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-threads','2','-i',str(path),
                                 '-map','0:a:0','-vn','-filter_threads','2','-af',
                                 'loudnorm=I=-18:TP=-1.5:LRA=11:print_format=json','-f','null','-'],
                                capture_output=True,check=True).stderr.decode('utf8','replace')
        stats=json.loads(response[response.rindex('{'):response.rindex('}')+1])
        measurements[name]={k[6:]:float(v) for k,v in stats.items() if k.startswith('input_')}
        print(name,measurements[name],flush=True)
        assert float(stats['input_tp'])<=-1. and abs(float(stats['input_i'])+18.)<1.
    write(item.prefix+'audio',dict(date='2026-12-27',by='Codex',method='FFmpeg loudnorm, EBU R128, input',
                       measurements=measurements))


def compare(item=STUDIO):
    picture_quality(ROOT/'work/cinema'/item.directory,ROOT/'renders/film'/item.video,
                    item.cuts,(item.prefix or 'source-')+'vs-film')


def media(item=STUDIO):
    import subprocess
    from fractions import Fraction
    cuts=item.cuts
    size=item.size
    length=cuts[-1]/24
    wave=ROOT/'renders/film'/item.sound
    video=ROOT/'renders/film'/item.video
    record={'date':'2026-12-27','by':'Codex','picture':report_info(video),'sound':report_info(wave)}
    def probe(*args):
        data=subprocess.check_output(['ffprobe','-v','error','-of','json',*args,str(video)])
        return json.loads(data.decode('utf8'))
    doc=probe('-show_format','-show_streams','-show_chapters')
    v,=[s for s in doc['streams'] if s['codec_type']=='video']
    a,=[s for s in doc['streams'] if s['codec_type']=='audio']
    assert (v['codec_name'],v['width'],v['height'],v['pix_fmt'])==('h264',*size,'yuv420p')
    assert v['color_space']==v['color_primaries']==v['color_transfer']=='bt709'
    assert v['color_range']=='tv' and Fraction(v['avg_frame_rate'])==24
    assert int(v['nb_frames'])==cuts[-1] and a['codec_name']=='aac' and a['channels']==2
    assert int(a['sample_rate'])==48000 and float(a['duration'])==float(v['duration'])==length
    assert abs(float(doc['format']['duration'])-length)<.001
    with video.open('rb') as stream:
        head=stream.read(2**20)
    assert 0<head.find(b'moov')<head.find(b'mdat')
    record.update(video=v,audio=a,chapters=doc['chapters'],tags=doc['format']['tags'])
    assert len(doc['chapters'])==len(cuts)-1
    for chap,l,r in zip(doc['chapters'],cuts,cuts[1:]):
        assert abs(float(chap['start_time'])*24-l)<.002 and abs(float(chap['end_time'])*24-r)<.002
        assert chap['tags']['title'] in (ROOT/'film.html').read_text(encoding='utf8')
    packets=probe('-select_streams','v:0','-show_packets','-show_entries','packet=pts_time,flags')['packets']
    pts=np.array([float(p['pts_time'])*24 for p in packets])
    assert np.max(np.abs(np.sort(pts)-np.arange(cuts[-1])))<.0001
    keys=sorted(round(t) for p,t in zip(packets,pts) if 'K' in p['flags'])
    assert not set(cuts[:-1])-set(keys)
    record['keyframes']=keys
    # 全长解码，逐帧检查画面明暗、首尾、相邻帧及非剪切点的跳变。
    h=round(240*size[1]/size[0])
    pixels=decode(['-i',str(video),'-map','0:v:0','-an','-vf',
                   f'scale=240:{h}:in_color_matrix=bt709:flags=area,format=gray','-f','rawvideo','-'])
    y=np.frombuffer(pixels,'uint8').reshape(-1,h,240)
    assert len(y)==cuts[-1]
    mean=y.mean((1,2))
    d=np.abs(y[1:].astype('i2')-y[:-1]).mean((1,2))
    if item is not STUDIO:
        assert mean.min()>5 and np.all(y.std((1,2))>8)
    else:
        assert min(mean[33:1100])>4 and mean[-1]<1.5
        assert mean[95]>mean[0]+4 and mean[1070]>mean[-1]+8
    same=(np.where((d[:1100] if item is STUDIO else d)==0)[0]+1).tolist()
    assert not same, same
    record['shots']=[]
    for l,r in zip(cuts,cuts[1:]):
        section=d[l:r-1]
        # 同一镜头内检测只亮或只暗一帧的大面积突变，切点和正常单向亮度变化不参与。
        levels=y[l:r].astype('i2')
        step=np.diff(levels,axis=0)
        rises=(step[:-1]>32)&(step[1:]<-32)
        dips=(step[:-1]<-32)&(step[1:]>32)
        pulse=(rises|dips).mean((1,2))
        worst=l+int(pulse.argmax())+1
        assert pulse.max()<.12,(l,r,worst,float(pulse.max()))
        record['shots'].append(dict(start=l,end=r-1,min_y=float(mean[l:r].min()),mean_y=float(mean[l:r].mean()),
            peak_pulse_fraction=float(pulse.max()),peak_pulse_frame=worst,
            max_y=float(mean[l:r].max()),max_delta=float(section.max()),peak=l+int(section.argmax())+1,
            average_delta=float(section.mean()),first_delta=float(d[l-1]) if l>0 else None))
    del d,y,pixels
    print('影片通过画面与时间戳检查',len(packets),'帧',len(keys),'个关键帧',flush=True)
    # 不靠容器的时长估算同步，逐通道比较解码声音和母带，再按章节核相位。
    def channels(p):
        raw=decode(['-i',str(p),'-map','0:a:0','-vn','-ar','48000','-ac','2','-f','f32le','-'])
        return np.frombuffer(raw,'<f4').reshape(-1,2)
    ref,sound=channels(wave),channels(video)
    assert len(ref)==cuts[-1]*2000 and 0<=len(sound)-len(ref)<1024
    sound=sound[:len(ref)]
    assert np.isfinite(sound).all()
    def coherence(x,y):
        return float((x*y).sum(dtype='d')/np.sqrt((x*x).sum(dtype='d')*(y*y).sum(dtype='d')))
    full=[coherence(x,y) for x,y in zip(ref.T,sound.T)]
    parts=[coherence(ref[l*2000:r*2000],sound[l*2000:r*2000]) for l,r in zip(cuts,cuts[1:])]
    peak=float(np.max(np.abs(sound)))
    record['comparison']=dict(channels=full,intervals=parts,peak_dBFS=20*np.log10(peak),samples=len(sound))
    assert min(full)>.99 and min(parts)>.96 and peak<1,record['comparison']
    write(item.prefix+'movie',record)
    print('音频通过',len(sound),'样本/声道','整段相关',full,'各镜最小相关',min(parts),'峰值',20*np.log10(peak))


if __name__=='__main__':
    if 'bpy' in sys.modules:
        native()
    else:
        import argparse
        parser=argparse.ArgumentParser(description='检查交付图片、影片或中间序列')
        parser.add_argument('tests',nargs='+',choices=['prints','frames','movie','compare','loudness'])
        choices=parser.add_mutually_exclusive_group()
        choices.add_argument('--circuit',action='store_true',help='检查 16:9 赛道跟拍影片')
        choices.add_argument('--instruments',action='store_true',help='检查方向盘能量回放')
        args=parser.parse_args()
        program=TRACK if args.circuit else DASH if args.instruments else STUDIO
        for item in args.tests:
            if item=='prints':
                prints()
            else:
                {'frames':frames,'movie':media,'compare':compare,'loudness':loudness}[item](program)
