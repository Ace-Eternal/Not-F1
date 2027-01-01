"""2026-12-27 · Codex。原件对照与独立仪表演示，均不覆盖整车工程。"""
import json
import math
import os
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

rootfolder=Path(__file__).resolve().parents[1]


def compare_wheel(target_build):
    folder=rootfolder/os.environ.get('SW_DEST','checks')
    folder.mkdir(parents=True,exist_ok=True)
    lift=json.loads((rootfolder/'checks/axes.json').read_text(encoding='utf-8'))['lift']
    if target_build=='donor':
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(rootfolder/'original/Sketchfab/source/f1_2026_mcl40.glb'))
        obj=next(o for o in bpy.data.objects if o.type=='MESH')
        model=bmesh.new()
        model.from_mesh(obj.data)
        # 材质 15 还包括车身铭牌，只保留原盘背面上的 15.001。
        with np.load(rootfolder/'work/15.npz') as src:
            indices=np.flatnonzero(src['index']==1)
            source_faces=[f for f in model.faces if f.material_index==15]
            assert len(source_faces)==len(src['index'])
        badge={source_faces[i] for i in indices}
        bmesh.ops.delete(model,geom=[f for f in model.faces if f.material_index<18 and f not in badge],context='FACES')
        model.to_mesh(obj.data)
        model.free()
        obj.matrix_world=Matrix.Rotation(math.pi,4,'Z') @ obj.matrix_world
        obj.location.z+=lift
        bpy.context.view_layer.update()
        assert len(obj.data.polygons)==29414
        assert max(obj.dimensions)<.31
        print('Original wheel',obj.name,obj.dimensions[:],len(obj.data.polygons),flush=True)
    elif target_build=='module':
        bpy.context.view_layer.update()
        assert 'Rack' in bpy.data.objects and 'LCD' in bpy.data.objects
        wheel=set(bpy.data.objects['Rack'].children_recursive)
        for obj in bpy.context.scene.objects:
            if obj.type in ('LIGHT','MESH'):obj.hide_render=obj not in wheel
        print('Wheel module',sum(1 for a in wheel if a.type=='MESH'),'meshes')
    else:
        raise ValueError('CONTROL_TEST 应为 donor 或 module')
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU'
    scene.render.threads_mode='FIXED'
    scene.render.threads=int(os.environ.get('SW_THREADS',3))
    scene.cycles.samples=int(os.environ.get('SW_SAMPLES',8))
    scene.cycles.adaptive_threshold=.012
    scene.render.use_persistent_data=True
    scene.cycles.use_denoising=True
    scene.cycles.max_bounces=4
    scene.cycles.diffuse_bounces=1
    scene.cycles.glossy_bounces=2
    scene.cycles.transparent_max_bounces=12
    scene.render.film_transparent=False
    scene.world=bpy.data.worlds.new('SW Lounge')
    scene.world.use_nodes=True
    b=scene.world.node_tree.nodes.get('Background')
    b.inputs[0].default_value=(.16,.18,.23,1)
    b.inputs[1].default_value=.78
    scene.view_settings.view_transform=os.environ.get('SW_LOOK','AgX')
    scene.view_settings.look='AgX - Medium High Contrast' if scene.view_settings.view_transform=='AgX' else 'None'
    scene.view_settings.exposure=float(os.environ.get('SW_EV',0))
    scene.render.resolution_x=int(os.environ.get('SW_WIDTH',1200))
    scene.render.resolution_y=round(scene.render.resolution_x*.67)
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.use_nodes=False
    origin=Vector((0,.661,.58+lift))
    def aim(ob,offset):
        ob.location=origin+Vector(offset)
        ob.rotation_euler=(origin-ob.location).to_track_quat('-Z','Y').to_euler()
        scene.collection.objects.link(ob)
        return ob
    def light(name,offset,dims,power,col):
        data=bpy.data.lights.new(name,'AREA')
        data.energy=power
        data.shape='RECTANGLE'; data.size,data.size_y=dims
        data.color=col
        aim(bpy.data.objects.new(name,data),offset)
    light('SW Lamp • L',(-.3,-.4,.32),(.48,.18),4.,(1.,.93,.83))
    light('SW Lamp • R',(.44,-.1,.14),(.09,.28),2.3,(.7,.81,1.))
    light('SW Lamp • Back',(-.21,.38,.22),(.25,.16),3.8,(.79,.89,1.))
    light('SW Lamp • Edge',(.2,.18,-.32),(.21,.26),2.,(1.,.72,.49))
    light('SW Lamp • Top',(.02,.1,.37),(.34,.092),2.,(1.,.97,.96))
    light('SW Lamp • Fill',(-.11,-.28,-.24),(.3,.26),.95,(.86,.91,1.))
    light('SW Lamp • Strip',(.4,.51,.27),(.16,.5),3.1,(.79,.89,1.))
    frames={'face':(0,-.5,.011),'rear':(0,.6,.016),'upper':(.029,-.14,.4),'edge':(.29,.29,.1),'side':(-.4,.2,.04),'lower':(.025,.18,-.3)}
    for label in os.environ.get('SW_VIEWS','face,rear').split(','):
        cam=bpy.data.cameras.new('SW camera • '+label)
        cam.clip_start=.005;cam.clip_end=10
        cam.type='ORTHO';cam.ortho_scale=.313
        scene.camera=aim(bpy.data.objects.new(cam.name,cam),frames[label])
        variant='before' if target_build=='donor' else 'after'
        scene.render.filepath=str(folder/('controls-'+variant+'-'+label+'.png'))
        bpy.ops.render.render(write_still=True)
        print('Saved',scene.render.filepath,flush=True)


def display_parts(scene):
    # 在全新后台进程内隔离方向盘和转向柱，整车、原始网格和展厅均不重存。
    root=scene.objects['MCL40']
    rack,column=(scene.objects[k] for k in ('Rack','Column'))
    kept=set(rack.children_recursive)|set(column.children_recursive)|{root,rack,column,rack.parent}
    assert column.parent in kept and rack.parent.parent==root
    assert len(rack.children_recursive)==314
    scene.camera=None
    discarded=[o for o in bpy.data.objects if o not in kept]
    bpy.data.batch_remove(discarded)
    for o in kept:
        o.hide_viewport=o.hide_render=False
        o.hide_set(False)
    for k in ('Service','PitLift','Steer','Brake','Clutch','Throttle','Upshift','Downshift','Aero'):
        root[k]=0.
    for name,default,limit,desc in (
        ('Gear',5,(0,8),'挡位 0 对应 N'),
        ('Speed',209,(0,420),'车速，千米每小时'),
        ('Power',238,(-350,350),'电机演示功率，正数释放，负数回收，单位千瓦'),
        ('Charge',69,(0,100),'演示电量百分比')):
        root[name]=default
        root.id_properties_ui(name).update(min=limit[0],max=limit[1],description=desc)
    bpy.context.view_layer.update()
    return root


def display_panel(scene,root,folder):
    # 保留下载件原来的圆角外轮廓和厚度变化。沿屏幕坐标切分，没有在上方叠字面。
    layout=json.loads((folder/'layout.json').read_text(encoding='utf8'))
    regions=layout['fields']
    scale=layout['width'],layout['height']
    left,top,width,height=layout['panel']
    lcd,=scene.objects['LCD'].children
    data=lcd.data
    old_area=sum(p.area for p in data.polygons)
    assert len(data.polygons)==20 and not len(lcd.modifiers)
    points=np.array([v.co[:]for v in data.vertices])
    xmin,ymin,zmin=points.min(0);xmax,ymax,zmax=points.max(0)
    bm=bmesh.new()
    bm.from_mesh(data)
    for axis in (0,1):
        borders={a['box'][axis]+r*a['box'][axis+2] for a in regions for r in (0,1)}
        for pos in sorted(borders):
            if axis==0:
                pt=(xmin+(xmax-xmin)*pos/width,0,0)
                n=(1,0,0)
            else:
                pt=(0,0,zmax-(zmax-zmin)*pos/height)
                n=(0,0,1)
            bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                                   dist=2e-9,plane_co=pt,plane_no=n)
    bm.normal_update()
    assert min(f.normal.y for f in bm.faces)<-.99
    bmesh.ops.split_edges(bm,edges=list(bm.edges))
    bm.to_mesh(data)
    bm.free()
    data.update()
    assert abs(sum(p.area for p in data.polygons)-old_area)<old_area*1e-5
    coords=np.array([v.co[:] for v in data.vertices])
    xy=np.c_[(coords[:,0]-xmin)/(xmax-xmin)*width,(zmax-coords[:,2])/(zmax-zmin)*height]
    by_field=[set()for i in regions]
    areas=np.zeros(len(regions))
    uv=data.uv_layers.active
    uv.name='LCD atlas'
    boxes=np.array([q['box']for q in regions])
    for face in data.polygons:
        v=list(face.vertices)
        x,y=xy[v].mean(0)
        mask=np.where(((boxes[:,:2]<[x,y])&(boxes[:,:2]+boxes[:,2:]>[x,y])).all(1))[0]
        assert len(mask)<=1
        offset=np.array([left,top])
        if len(mask):
            j=mask[0]
            start=boxes[j,:2]
            assert (xy[v]>=start-.001).all() and (xy[v]<=start+boxes[j,2:]+.001).all()
            offset=np.array(regions[j]['at'])-start
            by_field[j].update(v)
            a=xy[v]
            areas[j]+=abs(float(a[:,0]@np.roll(a[:,1],1)-a[:,1]@np.roll(a[:,0],1)))*.5
        for loop,point in zip(face.loop_indices,xy[v]):
            u,v0=(point+offset)/scale
            uv.uv[loop].vector=(u,1.-v0)
    assert np.allclose(areas,boxes[:,2]*boxes[:,3],rtol=5e-6,atol=.1)
    assert len(set().union(*by_field))==sum(map(len,by_field))
    for spec,ids in zip(regions,by_field):
        group=lcd.vertex_groups.new(name=spec['name'])
        group.add(sorted(ids),1,'REPLACE')
        uv_shift=lcd.modifiers.new(spec['name'],'UV_WARP')
        uv_shift.uv_layer=uv.name
        uv_shift.vertex_group=group.name
        driver=uv_shift.driver_add('offset',0).driver
        for label,prop in [('v',spec['prop'])]+([('g','Gear')] if spec['name']=='Power state' else []):
            a=driver.variables.new()
            a.type='SINGLE_PROP'
            a.name=label
            a.targets[0].id=root
            a.targets[0].data_path='["'+prop+'"]'
        driver.expression='('+spec['du']+')/'+str(scale[0])
    material=lcd.active_material
    tree=material.node_tree
    image=tree.nodes['Image Texture']
    image.image=bpy.data.images.load(str(folder/'Instruments.png'),check_existing=False)
    image.image.pack()
    bsdf=tree.nodes['Principled BSDF']
    bsdf.inputs['Specular IOR Level'].default_value=.059
    bsdf.inputs['Roughness'].default_value=.39
    bsdf.inputs['Emission Strength'].default_value=1.28
    lcd['Area_mm2']=old_area*1e6
    lcd['Layout']=(folder/'layout.json').read_text(encoding='utf8')
    print('SCREEN',len(regions),'drivers',len(data.vertices),'verts',len(data.polygons),'faces; area',old_area*1e6,flush=True)
    return lcd


def display_stage(scene):
    scene.name='MCL40    /    01    •    Power and recovery'
    scene.timeline_markers.clear()
    scene.frame_start=1
    scene.frame_end=192
    r=scene.render
    r.fps,r.fps_base=24,1.
    r.engine='CYCLES'
    r.resolution_x,r.resolution_y,r.resolution_percentage=3840,2160,100
    r.pixel_aspect_x=r.pixel_aspect_y=1.
    r.image_settings.file_format='PNG'
    r.image_settings.color_mode='RGB'
    r.image_settings.compression=16
    r.use_border=False
    r.film_transparent=False
    r.use_persistent_data=True
    r.use_motion_blur=False
    scene.cycles.device='CPU'
    scene.cycles.samples=64
    scene.cycles.use_adaptive_sampling=True
    scene.cycles.adaptive_threshold=.012
    scene.cycles.adaptive_min_samples=8
    scene.cycles.max_bounces=5
    scene.cycles.diffuse_bounces=1
    scene.cycles.glossy_bounces=3
    scene.cycles.transparent_max_bounces=12
    scene.cycles.use_denoising=True
    scene.cycles.denoiser='OPENIMAGEDENOISE'
    scene.cycles.denoising_use_gpu=False
    scene.cycles.denoising_prefilter='FAST'
    scene.cycles.denoising_quality='BALANCED'
    scene.view_settings.view_transform='Khronos PBR Neutral'
    scene.view_settings.look='None'
    scene.view_settings.exposure=-.42
    scene.world=bpy.data.worlds.new('Instruments • reflected fill')
    scene.world.use_nodes=True
    bg=scene.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value=(.12,.144,.19,1)
    bg.inputs[1].default_value=.35
    group=bpy.data.collections.new('17  •  Instrument room')
    scene.collection.children.link(group)
    def place(name,data,pos):
        o=bpy.data.objects.new(name,data)
        group.objects.link(o)
        o.location=pos
        return o
    def lamp(name,pos,at,dims,w,col):
        d=bpy.data.lights.new(name,'AREA')
        d.energy=w
        d.shape='RECTANGLE'
        d.size,d.size_y=dims
        d.color=col
        ob=place(name,d,pos)
        ob.rotation_euler=(Vector(at)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
        return ob
    hub=(0,.625,.583)
    lamp('Soft box • controls',(-.34,.294,.919),hub,(.5,.172),3.9,(1.,.956,.89))
    lamp('Strip • cool',(.408,.504,.754),hub,(.086,.28),1.9,(.62,.777,1.))
    lamp('Upper rim',(-.22,.937,.827),hub,(.412,.097),3.4,(.78,.88,1.))
    lamp('Lower rim',(.2,.812,.294),hub,(.21,.216),1.62,(1.,.51,.147))
    lamp('Rocker',(-.04,.344,.31),hub,(.285,.17),.87,(.698,.815,1.))
    lamp('Grip edge',(-.415,.65,.525),hub,(.084,.302),.84,(1.,.474,.171))
    lamp('Spine',(.02,.664,.995),hub,(.316,.068),1.75,(1.,.972,.95))
    def mat(name,c,rough,metal,glow=0.):
        m=bpy.data.materials.new(name)
        m.use_nodes=True
        sh=m.node_tree.nodes['Principled BSDF']
        sh.inputs['Base Color'].default_value=(*c,1.)
        sh.inputs['Roughness'].default_value=rough
        sh.inputs['Metallic'].default_value=metal
        if glow:
            sh.inputs['Emission Color'].default_value=(*c,1.)
            sh.inputs['Emission Strength'].default_value=glow
        return m
    def bar(name,pos,size,material,bev=.001):
        bm=bmesh.new()
        bmesh.ops.create_cube(bm,size=1.)
        for v in bm.verts:
            for i,d in enumerate(size):v.co[i]*=d
        if bev>0:
            bmesh.ops.bevel(bm,geom=list(bm.edges),offset=bev,segments=3,profile=.5,affect='EDGES')
        data=bpy.data.meshes.new(name)
        bm.to_mesh(data)
        bm.free()
        obj=place(name,data,pos)
        data.materials.append(material)
        return obj
    wall=mat('Room • slate',(.019,.029,.049),.44,.43)
    steel=mat('Room • anodised',(.046,.057,.084),.32,.66)
    papaya=mat('Room • guide',(.97,.201,.008),.5,.07,.805)
    bar('Back panel',(0,1.365,.609),(2.4,.014,1.68),wall)
    for i in range(-6,7):
        x=i*.12
        bar('Black reveal',(x,1.339,.628),(.114,.025,1.52),steel,.0022)
    for side in (-1,1):
        bar('Orange spline',(.24*side+.054,1.312,.58),(.003,.003,1.48),papaya,.00065)
    lamp('Wash • upper',(.1,.988,.934),(.05,1.358,.585),(.575,.09),1.82,(.45,.67,1.))
    data=bpy.data.cameras.new('Instruments • 85 mm')
    data.clip_start=.005
    data.clip_end=7
    data.lens=85.
    data.sensor_fit='HORIZONTAL'
    data.sensor_width=36.
    data.dof.use_dof=True
    data.dof.aperture_fstop=9.5
    data.dof.aperture_blades=9
    scene.camera=place('Instruments • 85 mm',data,(0,0,0))
    return scene.camera


def display_aim(cam,eye,target):
    cam.location=eye
    direction=Vector(target)-cam.location
    cam.rotation_euler=direction.to_track_quat('-Z','Y').to_euler()
    cam.data.dof.focus_distance=(Vector((0,.61543,.6041))-cam.location).dot(direction.normalized())


def display_lamps(scene):
    # 把有色的灯罩反光与发光芯分开。熄灭态完全切断发光，保留原有分组与转速阈值。
    for i in range(15):
        led=next(o for o in scene.objects[f'Rev{i:02d}'].children if 'diode' in o.name)
        nt=led.active_material.node_tree
        bs=nt.nodes['Principled BSDF']
        base=bs.inputs['Base Color']
        emission=bs.inputs['Emission Color']
        rgb=np.array(emission.default_value[:3])
        base.default_value=(*(rgb*.060+.003),1.)
        d,=nt.animation_data.drivers
        level=[2.7,2.9,3.1][i//5]
        d.driver.expression=f'{level} if v>={9300+i*200} else 0.'
        tex=nt.nodes.new('ShaderNodeTexCoord')
        tex.location=(-1020,180)
        mul=nt.nodes.new('ShaderNodeVectorMath')
        mul.operation='MULTIPLY'
        mul.inputs[1].default_value=(1.,0.,1.)
        mul.location=(-822,180)
        dist=nt.nodes.new('ShaderNodeVectorMath')
        dist.operation='DISTANCE'
        dist.inputs[1].default_value=(.5,0.,.5)
        dist.location=(-620,180)
        ramp=nt.nodes.new('ShaderNodeValToRGB')
        ramp.location=(-420,180)
        ramp.color_ramp.interpolation='EASE'
        c=ramp.color_ramp.elements
        c[0].color=(*(rgb*1.52+.075),1.)
        c[1].position=.51
        c[1].color=(*(rgb*.18),1.)
        c.new(.31).color=(*(rgb*1.04),1.)
        nt.links.new(tex.outputs['Generated'],mul.inputs[0])
        nt.links.new(mul.outputs[0],dist.inputs[0])
        nt.links.new(dist.outputs['Value'],ramp.inputs[0])
        nt.links.new(ramp.outputs['Color'],emission)


def display_move(cam,k):
    # 连续运镜。转向时只跟随屏幕中心的小幅平移，不旋转地平线。
    def ramp(a,b):
        q=max(0.,min(1.,(k-a)/(b-a)))
        return q*q*(3.-2.*q)
    close=ramp(4.,64.)*(1.-ramp(146.,188.))
    traverse=ramp(-27.,218.)
    distance=1./((1.-close)/1.042+close/.432)
    yaw=math.radians(-13.+26.*traverse)
    elevation=math.radians(7.7-3.5*close+2.5*math.cos(k*math.pi/190))
    dx=math.sin(yaw)*math.cos(elevation)
    dy=-math.cos(yaw)*math.cos(elevation)
    dz=math.sin(elevation)
    p=bpy.context.scene.objects['LCD'].matrix_world.translation
    target=Vector((p.x*close*.9,.629-.014*close,.561+.04*close))
    display_aim(cam,target+distance*Vector((dx,dy,dz)),target)


def display_motion(scene,root,cam,folder):
    run=json.loads((folder/'run.json').read_text(encoding='utf8'))
    scene.render.use_motion_blur=True
    scene.render.motion_blur_shutter=.18
    for p in run['frames']:
        f=p['frame']
        for k,value in p.items():
            if k=='frame':continue
            root[k]=value
            root.keyframe_insert(data_path='["'+k+'"]',frame=f,group='Telemetry    /    Demonstration')
        scene.frame_set(f)
        display_move(cam,f-1)
        cam.keyframe_insert(data_path='location',frame=f)
        cam.keyframe_insert(data_path='rotation_euler',frame=f)
        cam.data.keyframe_insert(data_path='dof.focus_distance',frame=f)
    for at,title in ((1,'COR  /  Exit'),(21,'STR  /  Acceleration'),(58,'6  /  Deploy'),
                     (95,'7  /  Shift lights'),(118,'Lift'),(126,'COR  /  Harvest'),(169,'3  /  Turn in')):
        scene.timeline_markers.new(title,frame=at)
    scene.frame_set(57)
    return run


def save_instruments(scene,folder):
    root=display_parts(scene)
    display_panel(scene,root,folder)
    cam=display_stage(scene)
    display_lamps(scene)
    run=display_motion(scene,root,cam,folder)
    scene.render.filepath='//work/cinema/instruments/sequence/'
    scene['Demonstration']='2026 • 24 fps • illustrative controls'
    scene['Motion']=json.dumps(run,ensure_ascii=False)
    scene.frame_set(57)
    scene.sync_mode='AUDIO_SYNC'
    sound=rootfolder/'renders/film/MCL40-Instruments.wav'
    strip=scene.sequence_editor_create().strips.new_sound('MCL40 • Power and recovery',str(sound),1,1)
    assert strip.frame_final_duration==192
    for o in scene.objects:o.select_set(False)
    root.select_set(True)
    bpy.context.view_layer.objects.active=root
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                a=area.spaces.active
                a.clip_start=.002
                a.overlay.show_overlays=False
                a.region_3d.view_perspective='CAMERA'
                a.shading.color_type='TEXTURE'
                a.shading.light='FLAT'
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version=0
    old=bpy.data.texts.get('00 • MCL40 使用说明')
    if old:bpy.data.texts.remove(old)
    assert 'Credits' in bpy.data.texts
    bpy.data.texts['Credits'].write('\nMCL40 Instruments • steering wheel isolation, surface shading, time-varying LCD, keyframes and mechanical effects by Codex · 2026-12-27.\n')
    bpy.data.texts.new('01 • 仪表与能量回放').write(
        '2026-12-27 · Codex。MCL40 · 1 号。8 秒，24 帧每秒。打开停在升 6 挡前。\n'
        '空格回放，F12 查看灯具及材质，键盘方向键逐帧。读数与机械声是演示，未使用真实遥测或比赛录音。\n'
        '选 MCL40 根对象，自定义属性 Gear 0–8、Speed 0–420、Power ±350、Charge 0–100、RPM、Aero 与 Steer 等可调。\n'
        '手动改值在播放到下一个关键帧时会被覆盖。若要持续控制，请先复制工程，在副本中取消根对象的动画动作。\n'
        '正功率向右，负功率向左，零功率时横条消失。右侧竖列是剩余电量。1:32.608 取上海排位赛，其他读数仅示意。\n'
        '读取原盘 LCD 的圆角面，原生 UV 偏移驱动 22 个显示区。所有灯、拨片、轴和字形都由原生驱动或关键帧控制。\n'
        '原模型署名及技术资料见 CREDITS.md 与 reference/controls/README.md。\n'
    )
    for mat in bpy.data.materials:mat.use_fake_user=False
    for image in bpy.data.images:image.use_fake_user=False
    for col in list(bpy.data.collections):
        if not col.all_objects:bpy.data.collections.remove(col)
    bpy.data.orphans_purge(do_recursive=True)
    bpy.ops.file.pack_all()
    print('RIG',len(scene.objects),len(bpy.data.materials),'mats',len(bpy.data.images),'images')
    bpy.ops.wm.save_as_mainfile(filepath=str(rootfolder/'MCL40-Instruments.blend'),compress=True)


def verify_display(scene,path):
    import hashlib
    root=scene.objects['MCL40']
    lcd=scene.objects['LCD'].children[0]
    layout=json.loads(lcd['Layout'])
    keys=layout['fields']
    run=json.loads(scene['Motion'])
    dep=bpy.context.evaluated_depsgraph_get()
    assert (scene.frame_start,scene.frame_end,scene.render.fps)==(1,192,24)
    assert (scene.render.resolution_x,scene.render.resolution_y)==(3840,2160)
    assert len(keys)==len(lcd.modifiers)==22 and len(run['frames'])==192
    assert abs(sum(p.area for p in lcd.data.polygons)*1e6-lcd['Area_mm2'])<.05
    assert not bpy.data.libraries and 'Credits' in bpy.data.texts
    sound,=[t for t in scene.sequence_editor.strips if t.type=='SOUND']
    assert sound.frame_final_duration==192 and sound.frame_final_start==1 and sound.sound.packed_file
    audio=hashlib.sha256(sound.sound.packed_file.data).hexdigest()
    assert audio==hashlib.sha256((rootfolder/'renders/film/MCL40-Instruments.wav').read_bytes()).hexdigest()
    assert all(im.packed_file for im in bpy.data.images if im.source=='FILE')
    assert all(d.driver.is_simple_expression and d.driver.is_valid for d in lcd.animation_data.drivers)
    assert tuple(bpy.data.images['Instruments.png'].size)==(4096,3072)
    # 从实际求值网格读取每个窗口的角点，按显示数字逐列解码，不用驱动表达式反求预期值。
    def uv(obj):
        a=np.empty((len(obj.data.loops),2),'f')
        obj.data.uv_layers.active.uv.foreach_get('vector',a.ravel())
        return a.astype('d')
    initial=uv(lcd)
    groups=np.array([v.groups[0].group if v.groups else -1 for v in lcd.data.vertices])
    per_loop=groups[[v.vertex_index for v in lcd.data.loops]]
    counts=np.bincount(per_loop+1)
    assert len(counts)==23 and counts.min()>0
    widths={'Power':29,'Charge':29,'RPM':34,'Speed':40}
    lednodes=[]
    for i in range(15):
        d=next(o for o in scene.objects[f'Rev{i:02d}'].children if 'diode' in o.name)
        lednodes.append(d.active_material.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'])
    max_delta=0.
    def inspect(q):
        nonlocal max_delta
        body=lcd.evaluated_get(dep)
        loc=(uv(body)-initial)*[2048.,1536.]
        shift=np.bincount(per_loop+1,weights=loc[:,0])/counts
        err=max(abs(shift[0]),np.abs(loc[:,0]-shift[per_loop+1]).max(),np.abs(loc[:,1]).max())
        assert err<=.0005,err
        max_delta=max(max_delta,float(err))
        a={d['name']:float(v)for d,v in zip(keys,shift[1:])}
        for prop,pitch in widths.items():
            nums=sorted([(int(k.split()[-1]),round(v/pitch)) for k,v in a.items() if k.startswith(prop+' •')],reverse=True)
            text=''.join('0123456789 +-'[n]for _,n in nums).strip()
            expected=str(q[prop])
            if prop=='Power' and q[prop]>0:expected='+'+expected
            assert text==expected,(prop,text,expected,nums)
        assert round(a['Gear']/196)==q['Gear']
        assert round(a['Aero state']/146)==int(q['Aero']>=.5)
        status=['LIFT','PUSH','REGEN','READY'][round(a['Power state']/228)]
        want='READY' if not q['Gear'] else 'REGEN' if q['Power']<0 else 'PUSH' if q['Power']>0 else 'LIFT'
        assert status==want
        actual=-(a['Deploy']+a['Harvest'])*350/163
        assert abs(actual-q['Power'])<.001 and abs(a['Harvest']*a['Deploy'])<=.0001
        assert round(a['Battery']/58)==math.floor(.5+q['Charge']*.16)
        assert round(a['Electrical']/52)-8==math.floor(.5+q['Power']*8/350)
        lamps=[p.default_value>1 for p in lednodes]
        assert lamps==[q['RPM']>=9300+i*200 for i in range(15)],(lamps,q)
        assert all(on or abs(p.default_value)<1e-6 for on,p in zip(lamps,lednodes))
        return dict(readout=status,leds=sum(lamps),energy=round(actual,4))
    cam=scene.camera
    groupset=set(scene.objects['Rack'].children_recursive)
    # 包含屏幕、灯珠和外壳在内的实际顶点。每帧按真实物体姿态投影，检查运动两端的整盘。
    geometry=[]
    essential={lcd}|{o for o in groupset if o.type=='MESH' and o.parent.name.startswith('Rev')}
    for obj in groupset:
        if obj.type!='MESH':continue
        arr=np.empty((len(obj.data.vertices),3),'f')
        obj.data.vertices.foreach_get('co',arr.ravel())
        geometry.append((obj,arr))
    for k in ['PaddleL','PaddleR']:
        assert len(scene.objects[k].animation_data.drivers)==1
    result=[]
    for frame,expected in enumerate(run['frames'],1):
        scene.frame_set(frame)
        assert all(abs(root[key]-val)<1e-5 for key,val in expected.items() if key!='frame')
        state=inspect(expected)
        for paddle,prop in [('PaddleL','Downshift'),('PaddleR','Upshift')]:
            angle=scene.objects[paddle].rotation_euler
            assert abs(max(map(abs,angle))-.04*root[prop])<1e-6
        turn=1.4*math.atan(6.57*math.radians(root['Steer']))
        for k in ('Column','Rack'):
            assert abs(max(map(abs,scene.objects[k].rotation_euler))-abs(turn))<1e-5
        assert cam.data.dof.use_dof
        clip=np.array(cam.calc_matrix_camera(dep,x=3840,y=2160)@cam.matrix_world.inverted())
        wide=frame<=9 or frame>=186
        margins=[1.,1.]
        for o,pts in geometry:
            if not wide and o not in essential:continue
            m=clip@np.array(o.matrix_world)
            p=pts@m[:,:3].T+m[:,3]
            assert p[:,3].min()>cam.data.clip_start
            edge=float((1.-np.abs(p[:,:2]/p[:,3,None]).max())*.5)
            if o in essential:margins[0]=min(margins[0],edge)
            if wide:margins[1]=min(margins[1],edge)
        state.update(frame=frame,margin_display=round(margins[0],6),margin_whole=round(margins[1],6) if wide else None)
        result.append(state)
    a=min(x['margin_display']for x in result)
    b=min(x['margin_whole']for x in result if x['margin_whole'] is not None)
    print('RANGE',a,b,'check UV ripple px',max_delta,flush=True)
    assert a>.024 and b>.012,(a,b)
    # 临时解除播放曲线，在这个进程内验证手动输入。文件本身不再保存。
    root.animation_data_clear()
    samples=[]
    for gear,speed,rpm,power,charge,wing in [(0,0,0,0,0,0),(8,420,15000,350,100,1),(1,6,9299,-350,1,0),
      (6,204,9300,1,99,0),(7,307,12099,-9,90,1),(4,199,12100,-10,42,1),(5,209,11140,238,69,0)]:
        q=dict(Gear=gear,Speed=speed,RPM=rpm,Power=power,Charge=charge,Aero=wing)
        for name,value in q.items():root[name]=value
        root.update_tag()
        bpy.context.view_layer.update()
        samples.append(dict(q,**inspect(q)))
    info=dict(author='Codex',date='2026-12-27',file_sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
              display_areas=len(keys),embedded_audio_sha256=audio,packed_images=sum(i.source=='FILE' for i in bpy.data.images),mesh_count=len(geometry),
              minimum_display_margin=a,minimum_whole_margin=b,uv_error_max=max_delta,frames=result,manual=samples)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print('DISPLAY OK',len(result),len(samples),flush=True)


def render_display(scene,folder):
    import sys,time
    folder.mkdir(parents=True,exist_ok=True)
    w=int(os.getenv('SW_WIDTH',scene.render.resolution_x))
    scene.render.resolution_x=w
    scene.render.resolution_y=round(w*9/16)
    scene.cycles.samples=int(os.getenv('SW_SAMPLES',scene.cycles.samples))
    if scene.cycles.samples<20:
        scene.cycles.adaptive_min_samples=2
        scene.cycles.adaptive_threshold=.035
    backend=os.environ.get('CYCLES_BACKEND','CPU')
    if backend!='CPU':
        settings=bpy.context.preferences.addons['cycles'].preferences
        settings.compute_device_type=backend
        settings.refresh_devices()
        for d in settings.devices:d.use=d.type==backend
        assert any(d.use for d in settings.devices)
        scene.cycles.device='GPU'
    frames=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for block in frames:
        lo,*hi=map(int,block.split('-'))
        for f in range(lo,(hi[0] if hi else lo)+1):
            assert 1<=f<=scene.frame_end
            path=folder/f'{f-1:04}.png'
            if os.getenv('RESUME') and path.is_file():
                with path.open('rb') as stream:
                    stream.seek(-8,2)
                    if stream.read(4)==b'IEND':continue
            scene.frame_set(f)
            scene.render.filepath=str(path)
            t=time.perf_counter()
            bpy.ops.render.render(write_still=True)
            print('DISPLAY',f,w,scene.cycles.samples,scene.cycles.device,round(time.perf_counter()-t,3),flush=True)


def main():
    op=os.getenv('CONTROL_TEST','donor')
    temp=rootfolder/'work/cinema/instruments'
    if op=='instruments':
        save_instruments(bpy.context.scene,temp)
    elif op=='check_instruments':
        verify_display(bpy.context.scene,rootfolder/'checks/cinema/display-native.json')
    elif op=='render_instruments':
        render_display(bpy.context.scene,rootfolder/os.getenv('SW_DEST','work/cinema/instruments/sequence'))
    else:
        compare_wheel(op)


if __name__=='__main__':
    main()
