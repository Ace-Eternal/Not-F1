"""2026-12-27 · Codex。基于成品 A526.blend 的单镜头、整片及竖画幅摄影。"""
import os
import csv
import subprocess
import sys
import time
from pathlib import Path
from math import radians
import bpy
from mathutils import Vector, Quaternion

SRC=Path(__file__).resolve().parent
ROOT=Path(os.environ.get('A526_ROOT',SRC.parent)).resolve()
sys.path.insert(0,str(SRC))
from choreography import FPS, FILM, VERTICAL, SPIN, SPIN4K, ORBITS, ALL, camera, controls
from film_lights import Stage, UP, convert, look
from presentation import compose
import film_controls

# 单独渲染超高清定帧，快门停在选定时刻，不从影片插值或升采样。
PLATES={
    'Midnight':('Reveal',.583,5760,3240),
    'BlueHour':('Finale',.487,5760,2880),
    '10':('Numeral',.859,4320,2880),
    'Emblem':('Monogram',.297,3960,2640),
    'Glass':('Hoop',.412,4608,2592),
    'Actuator':('Cylinder',.725,4224,2376),
    'Titanium':('Pulse',.451,4320,2880),
    'Pitlane':('Pit',.991,5120,2880),
    'Oblique':('Revolve',.402,5184,2916),
    'Console':('Panel',.727,4320,2880),
    'Signal':('Tail',.912,4320,2430),
    'Portrait':('VSignature',.454,2592,4608),
    'Axial':('VTop',.525,2592,4608),
    'Frontal':('VFace',.624,2592,4608),
    'TenPortrait':('VTen',.443,2592,4608),
    'Monocoque':('VCap',.416,2592,4608),
    'FrontCorner':('Front',.524,4608,2592),
    'FrontStraight':('Front',.524,4608,2592),
    'RearCorner':('Flap',.463,4608,2592),
    'RearStraight':('Flap',.463,4608,2592),
    'Tray':('FloorAngle',.5,4992,2808),
    'FloorPlan':('FloorPlan',.5,6240,2496)
}
WING_STATES={'FrontCorner':0.,'FrontStraight':1.,'RearCorner':0.,'RearStraight':1.}

# 原棚实拍的画幅。车底两帧使用 PLATES 中校准后的相机与专用补光。
SILK={'Hero':5760,'Side':6720,'Plan':6144,'Face':4608,'Rear':4608,'Aft':5520,
      'Pod':4608,'Shoulder':4320,'Cockpit':4608,'Panel':4320,'Pilot':4800,
      'Blade':4320,'Rim':3840,'CentreLock':3840,'Service':4140,'Diffuser':4320,
      'Aero':4320,'XMode':4320,'Section':5184,'Harness':3624,'SeatTop':2970,
      'Paddles':4000,'Dashboard':4096}

def configure(scene,film):
    # 循环使用同一份几何加速结构。单独设置 GPU 降噪和离线采样以适配共享的工作站。
    scene.render.engine='CYCLES'
    prefs=bpy.context.preferences.addons['cycles'].preferences
    backend=os.getenv('A526_DEVICE','OPTIX')
    cy=scene.cycles
    cy.device='CPU'
    if backend!='CPU':
        prefs.compute_device_type=backend
        prefs.refresh_devices()
        for dev in prefs.devices:
            dev.use=dev.type==backend
        if any(d.use for d in prefs.devices):
            cy.device='GPU'
    cy.max_bounces=5
    cy.diffuse_bounces=2
    cy.glossy_bounces=3
    cy.transmission_bounces=3
    cy.transparent_max_bounces=16
    cy.sample_clamp_indirect=4.71
    cy.use_adaptive_sampling=True
    cy.use_denoising=True
    cy.use_animated_seed=False
    cy.seed=526
    gpu=cy.device=='GPU'
    # 让紧贴金属漆面的高光平滑过渡。实时取景和离线成片可以分开指定降噪器。
    cycle_pref=os.getenv('A526_DENOISE','OPENIMAGEDENOISE')
    try:
        cy.denoiser=cycle_pref
    except TypeError:
        cy.denoiser='OPENIMAGEDENOISE'
    if hasattr(cy,'denoising_use_gpu'):cy.denoising_use_gpu=gpu and os.getenv('A526_CPU_DENOISE')!='1'
    if hasattr(cy,'denoising_input_passes'):cy.denoising_input_passes='RGB_ALBEDO_NORMAL'
    if hasattr(cy,'denoising_prefilter'):cy.denoising_prefilter='ACCURATE'
    tile=int(os.getenv('A526_TILE',0 if film else 2048))
    if hasattr(cy,'use_auto_tile'):cy.use_auto_tile=tile>0
    if tile and hasattr(cy,'tile_size'):cy.tile_size=tile
    render=scene.render
    render.fps=SPIN4K.fps if os.getenv('EDITION')=='orbit4k' else FPS
    render.fps_base=1
    render.use_persistent_data=True
    render.image_settings.file_format='PNG'
    render.image_settings.color_depth='8'
    render.image_settings.color_mode='RGB'
    render.image_settings.compression=18 if film else 23
    render.resolution_percentage=100
    render.use_motion_blur=film and os.getenv('A526_SHUTTER','1')!='0'
    render.motion_blur_shutter=.411 if film else 0.
    scene.view_settings.view_transform='Khronos PBR Neutral'
    print('Pipeline',cy.device,cy.denoiser,'motion',render.use_motion_blur,'fps',render.fps,flush=True)

def samples(s,key,film):
    # 2026-12-29 · Codex。成片和可编辑时间线保持同一套降噪、采样与快门设置。
    if not film:
        limit,minimum,threshold=80,14,.011
    elif key==SPIN4K.name:
        # 整圈连续移动时保留轮盖、胎字和肩部的小面积反光。
        limit,minimum,threshold=32,8,.021
    elif key==SPIN.name:
        limit,minimum,threshold=22,6,.026
    else:
        # 车身宽景也有引擎盖亮点与远侧镜座，按近摄密度渲染。
        limit,minimum,threshold=26,6,.026
    cy=s.cycles
    cy.samples=int(os.getenv('SPP',limit))
    cy.adaptive_min_samples=min(cy.samples,int(os.getenv('MINSPP',minimum)))
    cy.adaptive_threshold=float(os.getenv('THRESHOLD',threshold))
    s.render.filter_size=1.52 if film else 1.351

def pose(ob,frame,last=None):
    q=look(frame.eye,frame.target,frame.up or UP)
    if frame.roll:q=q@Quaternion((0,0,1),radians(frame.roll))
    if last is not None and last.dot(q)<0:q.negate()
    ob.rotation_mode='QUATERNION'
    ob.rotation_quaternion=q
    ob.location=convert(frame.eye)
    c=ob.data
    if frame.ortho:
        c.type='ORTHO'
        c.ortho_scale=frame.ortho
    c.sensor_fit='HORIZONTAL';c.sensor_width=36.
    c.lens=frame.mm
    c.shift_y=frame.shift
    c.clip_start=.004
    c.clip_end=175.
    c.dof.use_dof=frame.stop>0
    c.dof.aperture_fstop=frame.stop or 8.
    c.dof.aperture_blades=9
    c.dof.aperture_rotation=.075
    c.dof.aperture_ratio=1.
    view=(Vector(frame.target)-Vector(frame.eye)).normalized()
    focus=Vector(frame.focus if frame.focus is not None else frame.target)
    c.dof.focus_distance=max(.01,view.dot(focus-Vector(frame.eye))+frame.defocus)
    return q

def values(cut,i):
    # 环绕片用周期而非末端插值，使第 0 帧与最后一帧相隔同样的一个角步长。
    return i/cut.count if cut.name in ORBITS else max(0.,min(1.,i/(cut.count-1)))

def motion_controls(cut,i):
    # 机电部分也写入关键帧，使 Cycles 在快门打开的子帧中读取拨片、前轮和开翼量。
    # 两端的快门余量保持首末状态，LCD 的整数帧与灯珠仍由 film_controls 逐帧更新。
    state=controls(cut.name,values(cut,i))
    if cut.name in film_controls.COUNTS:
        frame=min(cut.count-1,max(0,i))
        cue=film_controls._cue(cut.name,frame)
        state.update((key,cue[key]) for key in film_controls.CONTROL_KEYS)
    return state

def animate(scene,cut,cam,car):
    last=None
    for i in range(-1,cut.count+1):
        t=values(cut,i)
        k=i+1
        last=pose(cam,camera(cut.name,t),last)
        for data,path in [(cam,'location'),(cam,'rotation_quaternion'),(cam.data,'lens'),
                          (cam.data,'dof.focus_distance'),(cam.data,'shift_y')]:
            data.keyframe_insert(data_path=path,frame=k)
        for key,v in motion_controls(cut,i).items():
            car[key]=float(v)
            car.keyframe_insert(data_path='["'+key+'"]',frame=k)
    scene.frame_start=1;scene.frame_end=cut.count
    scene.frame_set(1)

def make_cam(stage,name):
    data=bpy.data.cameras.new('Film  /  '+name)
    ob=bpy.data.objects.new('Film  /  '+name,data)
    stage.set.objects.link(ob)
    stage.scene.camera=ob
    return ob

def frame_file(root,name,i):
    return root/name/('%04d.png'%i)

def needed(cut,directory,film):
    if not film:return [0]
    spec=os.getenv('A526_TAKE','all')
    if spec=='edits':
        frames=[cut.count//2,0,cut.count-1]
    elif spec=='center':
        frames=[cut.count//2]
    elif spec=='orbit':
        frames=list(range(0,cut.count,cut.count//12))
    elif spec=='all':
        frames=range(cut.count)
    elif ':' in spec:
        ii=[int(n) if n else None for n in spec.split(':')]
        frames=list(range(cut.count))[slice(*ii)]
    else:
        frames=[int(v) for v in spec.split(',')]
    # 同一批重拍共用一个已有文件的修改时间。每帧先写临时文件，完整落盘后才替代旧帧。
    mark=os.getenv('A526_RETAKE_AFTER')
    after=(ROOT/mark).stat().st_mtime_ns if mark else None
    chosen=[]
    for i in frames:
        if not 0<=i<cut.count:continue
        file=frame_file(directory,cut.name,i)
        if not file.exists() or (after is not None and file.stat().st_mtime_ns<after):
            chosen.append(i)
    return chosen

def expose(scene,dest):
    # 两个分区共用同一镜头投影、快门时间与 Cycles 采样种子。
    # 共享显存紧张时按长边分两块渲染。每块跨越中线 60 像素，覆盖降噪器边界。
    render=scene.render
    if os.getenv('A526_BANDS')!='2':
        render.filepath=str(dest)
        bpy.ops.render.render(write_still=True)
        return
    w,h=render.resolution_x,render.resolution_y
    horizontal=w>h
    axis='x' if horizontal else 'y'
    # 1/64 能以二进制精确表达，3840 的两个分区同为 1980 像素。
    span=max(w,h)
    if span%64:raise ValueError('长边应为 64 的倍数')
    pad=span//64
    core=span//2-pad
    width=2*pad
    tiles=[dest.with_name('_'+str(i)+dest.name) for i in range(2)]
    render.use_border=True;render.use_crop_to_border=True
    try:
        for i,part in enumerate(tiles):
            # Blender 的纵向坐标从画面下沿起算，PNG 从上沿起算。
            lower=i==0 if horizontal else i==1
            setattr(render,'border_min_'+axis,0. if lower else .484375)
            setattr(render,'border_max_'+axis,.515625 if lower else 1.)
            render.filepath=str(part)
            bpy.ops.render.render(write_still=True)
    finally:
        render.use_border=False;render.use_crop_to_border=False
        setattr(render,'border_min_'+axis,0.);setattr(render,'border_max_'+axis,1.)
    # 全过程按 RGB 整数像素拼接。只在重叠区内渐变两组采样，不做缩放和帧插值。
    def region(start,size):
        return f'crop={size}:ih:{start}:0' if horizontal else f'crop=iw:{size}:0:{start}'
    loc='X' if horizontal else 'Y'
    join='hstack' if horizontal else 'vstack'
    filters=(f'[0:v]format=gbrp,split=2[lo][a];[1:v]format=gbrp,split=2[b][hi];'
             f'[lo]{region(0,core)}[left];[a]{region(core,width)}[first];'
             f'[b]{region(0,width)}[second];[hi]{region(width,core)}[right];'
             f"[first][second]blend=all_expr='A+(B-A)*({loc}+0.5)/{width}+0.5'[seam];"
             f'[left][seam][right]{join}=inputs=3,format=rgb24[plate]')
    subprocess.run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y',
                    '-filter_complex_threads','2','-i',str(tiles[0]),'-i',str(tiles[1]),
                    '-filter_complex',filters,'-map','[plate]','-frames:v','1','-c:v','png',
                    '-threads:v','2','-compression_level','2','-update','1',str(dest)],
                   creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),check=True)
    for part in tiles:part.unlink()

def shoot(scene,stage,cut,directory,film=True,plate=None):
    key=cut.name
    original=scene.camera
    if film:
        scene.render.fps=cut.fps
        w,h=(2160,3840) if cut in VERTICAL else (3840,2160)
        if key=='Orbit':w,h=2560,1440
        if os.getenv('WIDTH'):
            x=int(os.getenv('WIDTH'))
            w,h=x,2*round(h*x/w/2)
        frames=needed(cut,directory,True)
        store=directory/key
        store.mkdir(parents=True,exist_ok=True)
        if not frames and not os.getenv('A526_SAVE_MOTION'):
            print('Complete',key,flush=True);return
    else:
        _,position,w,h=PLATES[plate]
        frames=[round(position*(cut.count-1))]
        store=directory
        store.mkdir(parents=True,exist_ok=True)
        if (store/(plate+'.png')).exists():return
    compose(scene,cut.setup)
    stage.setup(cut)
    scene.render.resolution_x=w;scene.render.resolution_y=h
    samples(scene,key,film)
    cam=make_cam(stage,key)
    car=scene.objects['A526']
    neutral={p:float(car[p]) for p in ('Steer','Roll','Aero','Brake','Service','Display','Clutch','Downshift','Upshift')}
    if film:animate(scene,cut,cam,car)
    print('CUT',plate or key,len(frames),'frames',w,h,'spp',scene.cycles.samples,flush=True)
    if os.getenv('A526_SAVE_MOTION') and key in ORBITS:
        scene.render.filepath=f'//{key}/'
        scene.camera=cam
        stage.pose(0)
        scene.frame_set(1)
        scene.name=f'A526   •   {key}   /   {cut.fps} fps'
        for old in list(bpy.data.scenes):
            if old!=scene:bpy.data.scenes.remove(old)
        for screen in bpy.data.screens:
            for a in screen.areas:
                if a.type=='VIEW_3D':
                    v=a.spaces.active
                    v.camera=cam;v.use_local_camera=False
                    v.region_3d.view_perspective='CAMERA'
                    v.region_3d.view_camera_zoom=1.
                    v.overlay.show_overlays=False
        scene.cycles.device='CPU'
        previous_denoiser=scene.cycles.denoiser
        scene.cycles.denoiser='OPENIMAGEDENOISE'
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'media/source'/f'A526-{key}.blend'),compress=True,copy=True)
        scene.cycles.denoiser=previous_denoiser
        if os.getenv('A526_DEVICE','OPTIX')!='CPU':scene.cycles.device='GPU'
    for i in frames:
        t0=time.monotonic()
        if (ROOT/'work/film'/'stop-at-frame').exists():
            print('Paused',key,i,flush=True);return False
        if film:
            t=values(cut,i)
            scene.frame_set(i+1)
            dest=frame_file(directory,key,i)
        else:
            t=position
            pose(cam,camera(key,t))
            for param,v in controls(key,t).items():car[param]=float(v)
            # 同机位的两帧只改变主动翼控制量，光比、焦面和采样种子一致。
            if plate in WING_STATES:car['Aero']=WING_STATES[plate]
            car.update_tag()
            dest=store/(plate+'.png')
        stage.pose(t)
        if key in film_controls.COUNTS:
            film_controls.apply(scene,key,i,cut.count)
        bpy.context.view_layer.update()
        # 帧完全落盘后再改为正式文件名，可从现有帧继续拍摄。
        tmp=store/('_exposing_'+dest.name)
        expose(scene,tmp)
        tmp.replace(dest)
        print('EXPOSED',plate or key,i+1,cut.count,round(time.monotonic()-t0,3),flush=True)
    film_controls.reset(scene)
    scene.camera=original
    if car.animation_data and car.animation_data.action:car.animation_data.action=None
    for k,v in neutral.items():car[k]=v
    car.update_tag()
    data=cam.data
    bpy.data.objects.remove(cam,do_unlink=True)
    bpy.data.cameras.remove(data)
    return True

def photo_console(scene):
    # Console 唯一需要更换屏面和灯珠状态。保留其他场景共用的材质与屏幕。
    names={'Telemetry'}|{f'Shift {j:02}' for j in range(1,16)}
    for group in list(scene.collection.children):
        members=[ob for ob in group.objects if ob.name in names]
        if not members:continue
        layer=group.copy()
        scene.collection.children.unlink(group)
        scene.collection.children.link(layer)
        for ob in members:
            clone=ob.copy()
            clone.data=ob.data.copy()
            layer.objects.unlink(ob)
            layer.objects.link(clone)
            if ob.name=='Telemetry':
                display=ob.data.materials[0].copy()
                display.node_tree.nodes.get('Image Texture').image.pack()
                clone.data.materials[0]=display


def photo_scene(base,plate,index,cam,rig):
    # 每个场景有独立摄影机、背景与光源。四千余个车身对象跨场景共用。
    scene=base.copy()
    # 后台复制的 Scene 默认没有外部用户。固定保留每个取景，防止存盘时被当成孤立数据。
    scene.use_fake_user=True
    scene.name=f'{index:02d}   /   {plate}'
    scene['A526 plate']=plate
    scene.world=base.world.copy()
    scene.timeline_markers.clear()
    scene.frame_start=scene.frame_end=scene.frame_current=index
    scene.render.filepath='//frames/Photos/'+plate+'.png'
    scene.render.use_persistent_data=False
    scene.cycles.device='CPU'
    scene.cycles.denoiser='OPENIMAGEDENOISE'
    scene.cycles.samples=80
    scene.cycles.use_auto_tile=True
    scene.cycles.tile_size=1664
    if plate in SILK:
        scene.cycles.adaptive_threshold=.013
        scene.cycles.adaptive_min_samples=12
    for group in list(scene.collection.children):
        masked=plate=='Service' and group.name.startswith(('10 ','11B ')) and group.name.endswith(' FL')
        if group.name.startswith('9') or masked or plate=='Paddles':
            scene.collection.children.unlink(group)
    if plate=='Paddles':
        wheel=bpy.data.collections.new('Quick release   /   wheel')
        scene.collection.children.link(wheel)
        for ob in base.objects:
            if ob.type=='EMPTY' or (ob.type=='MESH' and not ob.hide_render and not ob.name.startswith('Slate   /')):
                wheel.objects.link(ob)
    if plate=='Console':photo_console(scene)
    scene.collection.children.link(rig)
    scene.camera=cam
    for ob in base.objects:
        if ob.hide_render or not (ob.type=='LIGHT' or ob.name.startswith('Slate   /')):continue
        if ob.type=='LIGHT' and ob.users_collection[0].name.startswith(('90 ','93 ')):
            lamp=ob.copy();lamp.data=ob.data.copy()
            rig.objects.link(lamp)
        if ob.name.startswith('Slate   /'):rig.objects.link(ob)
    print('PHOTO',scene.name,scene.render.resolution_x,scene.render.resolution_y,flush=True)
    return scene


def photo_library(base):
    # 使用原有 compose、Stage、controls 和拍摄时的焦距，独立保存可直接用 F12 出图的场景。
    for other in list(bpy.data.scenes):
        if other!=base:bpy.data.scenes.remove(other)
    car=base.objects['A526']
    params=('Steer','Roll','Aero','Brake','Service','Display','Clutch','Downshift','Upshift')
    rest={p:float(car[p]) for p in params}
    states=[];album=[]
    for index,(plate,w) in enumerate(SILK.items(),1):
        compose(base,plate)
        cam=next(o for o in base.objects if o.type=='CAMERA' and o.data.name==plate)
        base.render.resolution_x=w
        base.render.resolution_y=round(w/cam['Aspect ratio'])
        base.render.resolution_percentage=100
        rig=bpy.data.collections.new('96   /   '+plate)
        rig.objects.link(cam)
        album.append(photo_scene(base,plate,index,cam,rig))
        states.append({p:float(car[p]) for p in params})
    configure(base,False)
    stage=Stage(base)
    for plate,(key,t,w,h) in PLATES.items():
        cut=ALL[key]
        compose(base,cut.setup)
        stage.setup(cut)
        base.render.resolution_x=w;base.render.resolution_y=h
        samples(base,key,False)
        cam=make_cam(stage,key)
        pose(cam,camera(key,t))
        for p,v in controls(key,t).items():car[p]=float(v)
        if plate in WING_STATES:car['Aero']=WING_STATES[plate]
        stage.pose(t)
        if key in film_controls.COUNTS:
            film_controls.apply(base,key,round(t*(cut.count-1)),cut.count)
        stage.set.name='97   /   '+plate
        album.append(photo_scene(base,plate,len(album)+1,cam,stage.set))
        states.append({p:float(car[p]) for p in params})
        film_controls.reset(base)
        for p,v in rest.items():car[p]=v
        base.collection.children.unlink(stage.set)
        stage.created=[]
        stage.set=bpy.data.collections.new('97   /   Photo')
        base.collection.children.link(stage.set)
    compose(base,'Hero')
    # 每个场景自身的帧号决定活动翼、分解位置和刹车灯，切换时无需执行任何外部脚本。
    for p in params:
        if all(state[p]==rest[p] for state in states):continue
        for index,state in enumerate(states,1):
            car[p]=state[p]
            car.keyframe_insert(data_path='["'+p+'"]',frame=index)
    first=album[0]
    bpy.context.window.scene=first
    bpy.data.scenes.remove(base)
    bpy.context.window.scene=first
    first.frame_set(1)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type!='VIEW_3D':continue
            v=area.spaces.active
            v.camera=first.camera;v.use_local_camera=False
            v.region_3d.view_perspective='CAMERA'
            v.region_3d.view_camera_zoom=1.
            v.overlay.show_overlays=False
    doc=bpy.data.texts.new('A526   /   摄影说明')
    doc.write('2026-12-27 · Codex\n在右上角的场景列表中按英文文件名选择照片。用 F12 重拍。\n'
              '相机、光源与输出尺寸逐场景独立。各场景保留各自的帧号以读取车体动作。\n'
              '车身网格和材质跨场景共用，修改会同步生效。发布图机位另见 A526-Studio.blend。\n')
    bpy.context.preferences.filepaths.save_version=0
    path=ROOT/'media/source/A526-Photos.blend'
    path.parent.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,copy=True)
    print('ALBUM',len(album),flush=True)


def export_track(name):
    # 读取摄影工程的真实矩阵。方向和上向量已经包含相机横滚，输出为游戏使用的 Y 向上坐标。
    folder=ROOT/'media/source/production'
    folder.mkdir(parents=True,exist_ok=True)
    target=folder/(name+'-Track.csv')
    params=('Steer','Aero','Service','Brake','Display','Upshift','Downshift','Clutch')
    def vec(v):
        return tuple(round(c,9) for c in (v.x,v.z,-v.y))
    def track(scene,frame):
        # 静帧场景共享同一套车体动作，始终在首场景求值，避免同时分配四十五份依赖图。
        bpy.context.scene.frame_set(frame)
        cam=scene.camera
        data=cam.data
        key=scene.get('A526 plate') or cam.data.name.split('/')[-1].strip()
        world=cam.matrix_basis if name=='Photos' and cam.parent is None else cam.matrix_world
        axes=world.to_3x3().normalized()
        dof=data.dof
        car=scene.objects['A526']
        time='' if name=='Photos' else round((frame-1)*scene.render.fps_base/scene.render.fps,7)
        return [frame,time,key,scene.render.resolution_x,scene.render.resolution_y,
                data.type,round(data.lens,6) if data.type=='PERSP' else '',
                data.sensor_fit,round(data.sensor_width,6),round(data.sensor_height,6),
                round(data.ortho_scale,7) if data.type=='ORTHO' else '',
                round(data.shift_x,8),round(data.shift_y,8),
                round(dof.focus_distance,7) if dof.use_dof else '',
                round(dof.aperture_fstop,4) if dof.use_dof else '',
                *vec(world.translation),*vec(-axes.col[2]),*vec(axes.col[1]),
                *[round(float(car[p]),7) for p in params]]
    with target.open('w',encoding='utf-8-sig',newline='') as out:
        rows=csv.writer(out)
        rows.writerow(['frame','seconds','key','width','height','projection','lens_mm',
                       'sensor_fit','sensor_w_mm','sensor_h_mm','ortho_scale_m','shift_x','shift_y',
                       'focus_m','f_stop','eye_x','eye_y','eye_z','forward_x','forward_y','forward_z',
                       'up_x','up_y','up_z',*params])
        if name=='Photos':
            for scene in sorted(bpy.data.scenes,key=lambda s:s.name):
                rows.writerow(track(scene,scene.frame_start))
                print('TRACK',scene.name,flush=True)
        else:
            scene=bpy.context.scene
            for frame in range(scene.frame_start,scene.frame_end+1):
                item=track(scene,frame)
                rows.writerow(item)
                if frame%120==1:print('TRACK',frame,item[2],flush=True)
    print('SAVED',target,flush=True)


def run():
    s=bpy.context.scene
    collection=os.getenv('EDITION','master')
    if collection=='track':
        export_track(Path(bpy.data.filepath).stem.removeprefix('A526-'))
        return
    if collection=='photos':
        photo_library(s)
        return
    if collection=='campaign':
        from film_lights import press_studio
        press_studio(s)
        bpy.context.preferences.filepaths.save_version=0
        path=ROOT/'media/source/A526-Studio.blend'
        path.parent.mkdir(exist_ok=True,parents=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,copy=True)
        print('STUDIO',len(bpy.data.scenes)-1,'launch plates',flush=True)
        return
    film=collection!='stills'
    directory=ROOT/os.getenv('OUT','work/film/frames' if film else 'media/photos')
    configure(s,film)
    stage=Stage(s)
    keys=os.getenv('SHOTS','')
    if not film:
        for p in (keys.split(',') if keys else list(PLATES)):
            if shoot(s,stage,ALL[PLATES[p][0]],directory,False,p) is False:break
    else:
        cuts={'master':FILM,'vertical':VERTICAL,'orbit':[SPIN],'orbit4k':[SPIN4K]}[collection]
        if keys:cuts=[ALL[k] for k in keys.split(',')]
        for cut in cuts:
            if shoot(s,stage,cut,directory) is False:break
    print('END',collection,flush=True)

if __name__=='__main__':run()
