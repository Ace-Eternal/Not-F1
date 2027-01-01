# 2026-12-26 Codex。共用实拍等效的透视、焦距及快门，保留线性高光便于后期调色。
import bpy as b,os,sys
from mathutils import Vector as V,Quaternion,Matrix
from data import *
def configure(s,quality='test',samples=48,lim='OFF',bounce=5):
    exec((R/'W14/source/device.py').read_text(encoding='utf8'),{'bpy':b})
    r=s.render
    r.engine='CYCLES'
    r.use_persistent_data=True
    r.resolution_percentage=100 if quality in ('film','proof','rush') else (50 if quality=='test' else 25)
    r.resolution_x=1920;r.resolution_y=804;r.pixel_aspect_x=r.pixel_aspect_y=1
    r.use_border=False;r.use_crop_to_border=False
    r.fps=fps;r.fps_base=1
    r.use_motion_blur=True;r.motion_blur_shutter=.48
    r.use_compositing=False;r.use_sequencer=False
    r.use_simplify=lim!='OFF'
    if lim!='OFF':s.cycles.texture_limit_render=lim
    s.cycles.samples=samples if quality in ('film','proof','rush') else (10 if quality=='test' else 4)
    s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.018 if bounce>4 else .032
    s.cycles.adaptive_min_samples=min(s.cycles.samples,12)
    s.cycles.use_denoising=True;s.cycles.denoiser='OPTIX';s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
    s.cycles.max_bounces=bounce;s.cycles.diffuse_bounces=2 if bounce>=4 else 1
    s.cycles.glossy_bounces=min(bounce-1,4);s.cycles.transmission_bounces=4;s.cycles.transparent_max_bounces=16
    s.cycles.sample_clamp_indirect=8;s.cycles.use_animated_seed=False
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=0
    if quality in ('film','rush'):
        r.image_settings.file_format='OPEN_EXR';r.image_settings.color_mode='RGB';r.image_settings.color_depth='16';r.image_settings.exr_codec='PIZ'
    else:
        r.image_settings.file_format='PNG';r.image_settings.color_depth='8';r.image_settings.color_mode='RGB';r.image_settings.compression=12
    s.frame_start=0;s.frame_end=6500
    for m in list(s.timeline_markers):s.timeline_markers.remove(m)
    cam=b.data.objects.new('Dolly',b.data.cameras.new('Anamorphic'))
    cam.data.sensor_width=36
    s.collection.objects.link(cam);s.camera=cam
    cam.data.clip_start=.018;cam.data.clip_end=3300
    cam.data.dof.use_dof=True;cam.data.dof.aperture_blades=9;cam.data.dof.aperture_ratio=1.35
    cam.rotation_mode='QUATERNION'
    return cam
def k(o,attr,f):o.keyframe_insert(data_path=attr,frame=f)
def xform(o,p,q,f):
    if o.rotation_mode!='QUATERNION':o.rotation_mode='QUATERNION'
    if o.rotation_quaternion.dot(q)<0:q.negate()
    o.location=p;o.rotation_quaternion=q
    k(o,'location',f);k(o,'rotation_quaternion',f)
def aim(cam,f,eye,target,mm,ap=7.1,focus=None,roll=0):
    ray=V(target)-V(eye)
    q=ray.to_track_quat('-Z','Y')@Quaternion((0,0,1),radians(roll))
    xform(cam,V(eye),q,f)
    d=cam.data;d.lens=mm;k(d,'lens',f)
    dist=ray.length if focus is None else focus if isinstance(focus,(float,int)) else (V(focus)-V(eye)).dot(ray.normalized())
    d.dof.focus_distance=max(.05,dist);k(d.dof,'focus_distance',f)
    d.dof.aperture_fstop=ap;k(d.dof,'aperture_fstop',f)
def hull(p,lens):
    # 取相机空间顶点的屏幕凸包，作为透明罩局部降噪的边界。
    import numpy as np
    from mathutils.geometry import convex_hull_2d
    if p[:,2].max()>=-.01:return
    xy=p[:,:2]*np.array([1.,-1.])*(lens*1920./36.)/(-p[:,2:3])+[960.,402.]
    if xy[:,0].max()<0 or xy[:,0].min()>=1920 or xy[:,1].min()>=804:return
    boundary=convex_hull_2d(xy.tolist())
    return np.round(xy[boundary],2).tolist()
def strip(s,tag,size,energy,color):
    l=b.data.lights.new(tag,type='AREA');l.energy=energy;l.shape='RECTANGLE'
    l.size,l.size_y=size;l.color=color
    ob=b.data.objects.new(tag,l);s.collection.objects.link(ob)
    return ob
def asset(n,keys=None):
    with b.data.libraries.load(str(D/'models'/(n+'.blend')),link=False) as (src,dst):
        selected=[nm for nm in src.objects if keys is None or nm.split(' / ')[-1] in keys]
        dst.objects=selected[:]
    rig={}
    for name,o in zip(selected,dst.objects):
        key=name.split(' / ')[-1]
        if keys is not None:o.parent=None
        # Blender 向无 UV 的主网格合并贴花时不会自动启用渲染 UV。
        if o.type=='MESH' and o.data.uv_layers:
            uv=o.data.uv_layers.get('UVMap') or o.data.uv_layers[0]
            uv.active=True;uv.active_render=True
        b.context.scene.collection.objects.link(o);rig[key]=o
    return rig
def vehicle(n,racer=True):
    rig=asset(n)
    if n in ['R26','R26-27','E20'] and racer:
        # 采用同库带安全带和手套的车手，按座舱深浅校准位置。
        is_e=n=='E20'
        donor='MP421' if is_e else ('W17' if n=='R26' else 'RB22')
        pilot=asset(donor,['Pilot','Helmet','Gloves'])
        shift=(V((0,.154,.713)) if is_e else V((0,.106,.789)))-pilot['Helmet'].location
        for tag,o in pilot.items():
            o.parent=rig['Base'];o.location+=shift
            if tag=='Gloves':
                o.location=V((0,.452,.55) if is_e else (0,.448,.59));o.scale*=.95
            o.name=n+' / '+tag
            rig[tag]=o
    return rig
def capture(s,tag,seq,quality,offset=0,update=None):
    first=time.perf_counter()
    folder=(D/'render' if quality=='film' else D/'tests')/tag
    folder.mkdir(exist_ok=True,parents=True)
    ext='.exr' if quality in ('film','rush') else '.png'
    for j,f in enumerate(seq):
        out=folder/(f'{offset+f:05d}'+ext)
        if quality=='film' and out.exists() and out.stat().st_size>10000:continue
        if (D/('stop_'+tag)).exists():break
        then=time.perf_counter()
        s.frame_set(f)
        if update:update(f)
        s.render.filepath=str(folder/(f'writing_{os.getpid()}'+ext))
        b.ops.render.render(write_still=True)
        for attempt in range(3):
            try:
                Path(s.render.filepath).replace(out)
                break
            except PermissionError:
                if attempt==2:raise
                time.sleep(.2)
        print('DONE',tag,f,round(time.perf_counter()-then,2),'s',round(time.perf_counter()-first,1),flush=True)

