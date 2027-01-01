"""2026-12-27 · Codex。把摄影机、灯光、布景、机构与仪表编排写回独立的 Blender 副本。"""
import bpy,sys,os
from pathlib import Path
SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
from film import ROOT,Stage,make_cam,pose,camera,values,motion_controls,FILM,VERTICAL,FPS
from film_controls import _cue,COUNTS,TELEMETRY,LCD_CLIPS

OUT=ROOT/'media/source'
OUT.mkdir(exist_ok=True,parents=True)
name=os.environ.get('CUT','Launch')
vertical=name=='Vertical'
timeline=VERTICAL if vertical else FILM
scene=bpy.context.scene
car=scene.objects['A526']
# 保留主工程中的实际模型和材质，只在当前内存副本移除多余摄影棚。
for scene0 in list(bpy.data.scenes):
    if scene0!=scene:bpy.data.scenes.remove(scene0)
scene.name='A526   •   '+name+'   /   24 fps'
scene.frame_start=1
scene.frame_end=sum(c.count for c in timeline)
scene.frame_set(1)
scene.render.resolution_x,scene.render.resolution_y=(2160,3840) if vertical else (3840,2160)
scene.render.resolution_percentage=100
scene.render.use_persistent_data=True
scene.render.filepath='//frames/'+name+'/'
scene.render.fps=FPS;scene.render.fps_base=1
scene.render.use_motion_blur=True
scene.render.motion_blur_shutter=.411
scene.render.filter_size=1.52
scene.render.engine='CYCLES'
scene.cycles.samples=26
scene.cycles.adaptive_min_samples=6
scene.cycles.adaptive_threshold=.026
scene.cycles.use_animated_seed=False
scene.cycles.seed=526
scene.cycles.device='CPU'
scene.cycles.use_denoising=True
scene.render.image_settings.file_format='PNG'
scene.timeline_markers.clear()
starts={};key=1
for cut in timeline:
    starts[cut.name]=key
    key+=cut.count
stage=Stage(scene)
stage.old_floor.hide_render=True
stage.old_floor.hide_viewport=True
rest={k:float(car[k]) for k in ['Steer','Roll','Aero','Service','Display','Clutch','Downshift','Upshift','Brake']}
visibility={}
first=None

def key(obj,attrs,f):
    for attr in attrs:
        obj.keyframe_insert(data_path=attr,frame=f)

def visible_periods(obj,periods):
    # 单个视效事件共享一条布尔动作，避免重复存放数千条同形曲线。
    events={1:False}
    for lo,hi in periods:
        events[lo]=True
        if hi<scene.frame_end:events[hi+1]=False
    signature=tuple(sorted(events.items()))
    if signature not in visibility:
        for f,show in signature:
            obj.hide_render=not show;obj.hide_viewport=not show
            key(obj,('hide_render','hide_viewport'),f)
        data=obj.animation_data
        data.action.name='Visibility   •   '+str(len(visibility)+1).zfill(2)
        visibility[signature]=(data.action,data.action_slot)
    else:
        action,slot=visibility[signature]
        a=obj.animation_data_create()
        a.action=action
        a.action_slot=slot
    obj.hide_render=obj.hide_viewport=not events[1]

def disabled_during(obj,events):
    spans=[];start=1
    for a,b in sorted(events):
        if start<a:spans.append((start,a-1))
        start=b+1
    if start<=scene.frame_end:spans.append((start,scene.frame_end))
    visible_periods(obj,spans)

def during(c):
    return starts[c.name],starts[c.name]+c.count-1

def lighting(cut,camera_ob):
    a,b=during(cut)
    stage.setup(cut)
    print('Timeline',a,b,cut.name,flush=True)
    # 镜头两端各留一帧给运动模糊求值；车与主光源在实际剪切点切换。
    last=None
    for i in range(-1,cut.count+1):
        f=a+i;t=values(cut,i)
        last=pose(camera_ob,camera(cut.name,t),last)
        key(camera_ob,('location','rotation_quaternion'),f)
        key(camera_ob.data,('lens','dof.focus_distance','shift_y'),f)
        if not 0<=i<cut.count:continue
        stage.pose(t)
        if i%3==0 or i==cut.count-1:
            for ob in stage.standard:key(ob.data,('energy',),f)
            for label,ob in stage.emitters.items():
                if label in ('slider','return'):
                    key(ob,('location','rotation_euler'),f)
                if label in ('slider','return','rim','wash left','wash right'):
                    key(ob.data,('energy',),f)
        if i in (0,cut.count-1):
            key(stage.world.inputs[1],('default_value',),f)
            try:key(scene,('view_settings.exposure',),f)
            except (TypeError,RuntimeError):pass
        state=motion_controls(cut,i)
        for param,default in rest.items():
            if i not in (0,cut.count-1) and param not in state:continue
            car[param]=float(state.get(param,default))
            car.keyframe_insert(data_path='["'+param+'"]',frame=f)
    members=stage.created
    stage.created=[]
    sub=bpy.data.collections.new(f'{a:04d}   •   {cut.name}')
    stage.set.children.link(sub)
    for ob in members:
        sub.objects.link(ob)
        stage.set.objects.unlink(ob)
        # 移动条形灯本身已有位姿关键帧，保留其独立动作。
        if ob.animation_data and ob.animation_data.action:
            for f,show in [(1,False),(a,True),(b+1,False)]:
                ob.hide_render=not show;ob.hide_viewport=not show
                key(ob,('hide_render','hide_viewport'),f)
        else:
            visible_periods(ob,[(a,b)])
    stage.emitters={}

def isolate():
    wheel=set(scene.objects['Rack'].children_recursive)
    rotor=[during(c) for c in timeline if c.setup=='Service']
    paddles=[during(c) for c in timeline if c.setup=='Paddles']
    for obj in list(car.children_recursive):
        if obj.type!='MESH':continue
        ref=obj.users_collection[0].name
        spans=[]
        if obj not in wheel or obj.name.startswith('Column  /  rotating shaft'):spans+=paddles
        if ref.startswith(('10 ','11B ')) and ref.endswith(' FL'):spans+=rotor
        if spans:disabled_during(obj,spans)
    for ob in list(scene.objects):
        if ob.type=='LIGHT' and 'Insert' in ob:
            matches=[during(c) for c in timeline if c.setup in ob['Insert'].split()]
            if matches:visible_periods(ob,matches)
            else:ob.hide_render=True

def screens():
    # 文件序列用项目相对路径，每帧只解码面板上实际需要的图片。
    lcd=scene.objects['Telemetry'].data.materials[0].node_tree
    surface=lcd.nodes.get('Principled BSDF')
    color=surface.inputs['Base Color'].links[0].from_node.outputs[0]
    display_shots=[c.name for c in timeline if c.name in LCD_CLIPS]
    for idx,shot in enumerate(display_shots):
        a=starts[shot];b=a+COUNTS[shot]-1
        src,offset=LCD_CLIPS[shot]
        path=TELEMETRY/(src+'_000.png')
        im=bpy.data.images.load(str(path),check_existing=False)
        im.source='SEQUENCE'
        im.filepath='//telemetry/'+path.name
        n=lcd.nodes.new('ShaderNodeTexImage')
        n.image=im;n.location=(-1040,-108-505*idx);n.label=shot+'   /   24 fps'
        n.image_user.frame_start=a;n.image_user.frame_duration=COUNTS[shot]
        # Blender 的序列位置从 1 开始，贴图文件编号从 000 开始。
        n.image_user.frame_offset=offset-1;n.image_user.use_auto_refresh=True
        mix=lcd.nodes.new('ShaderNodeMixRGB')
        mix.location=(-574+272*idx,-72-216*idx)
        lcd.links.new(color,mix.inputs[1]);lcd.links.new(n.outputs[0],mix.inputs[2])
        for f,value in ((1,0),(a-1,0),(a,1),(b,1),(b+1,0),(scene.frame_end,0)):
            mix.inputs[0].default_value=value
            key(mix.inputs[0],('default_value',),f)
        color=mix.outputs[0]
    for p in ('Base Color','Emission Color'):lcd.links.new(color,surface.inputs[p])
    neutral=bpy.data.materials['LED off'].node_tree.nodes.get('Principled BSDF')
    for j in range(15):
        mesh=scene.objects[f'Shift {j+1:02}'].data
        ident=('Shift green','Shift red','Shift blue')[j//5]
        bright=bpy.data.materials[ident].copy()
        bright.name='Film  /  Shift '+str(j+1).zfill(2)
        mesh.materials[0]=bright
        material=bright.node_tree.nodes.get('Principled BSDF')
        col=material.inputs['Base Color'];emit=material.inputs['Emission Strength']
        base=tuple(col.default_value);w=emit.default_value
        cue={1:13}
        for shot in [c.name for c in timeline if c.name in COUNTS]:
            for i in range(COUNTS[shot]):cue[starts[shot]+i]=_cue(shot,i)['leds']
        endshot=display_shots[-1]
        cue[starts[endshot]+COUNTS[endshot]]=13
        last=None
        for f,n in sorted(cue.items()):
            value=n>j
            if value!=last:
                for socket in (col,emit):
                    if last is not None:key(socket,('default_value',),f-1)
                col.default_value=base if value else neutral.inputs['Base Color'].default_value
                emit.default_value=w if value else 0
                for socket in (col,emit):key(socket,('default_value',),f)
                last=value

def soundtrack():
    wav=ROOT/'work/film/sound'/(name+'Mix.wav')
    if not wav.exists():wav=OUT/'production'/wav.name
    if not wav.exists():return
    seq=scene.sequence_editor_create()
    strips=seq.strips if hasattr(seq,'strips') else seq.sequences
    strip=strips.new_sound('A526   /   Sound',str(wav),1,1)
    if hasattr(strip.sound,'pack'):
        strip.sound.pack()
    else:
        bpy.ops.file.pack_all()
    scene.render.use_sequencer=False

for c in timeline:
    cam=make_cam(stage,c.name)
    scene.timeline_markers.new(c.name,frame=starts[c.name]).camera=cam
    if first is None:first=cam
    lighting(c,cam)
isolate()
soundtrack()
screens()
scene.camera=first
scene.frame_set(1)
scene.camera=first
bpy.context.view_layer.update()
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            view=area.spaces.active
            view.camera=first;view.use_local_camera=False
            view.region_3d.view_perspective='CAMERA'
            view.region_3d.view_camera_zoom=1.
            view.overlay.show_overlays=False
            view.shading.type='MATERIAL'
doc=bpy.data.texts.new('A526   /   影片使用说明')
doc.write('2026-12-27 · Codex\n'
          '24 fps。时间线的相机标记负责剪切，可在任意帧按小键盘 0 查看。\n'
          '车身沿用发布版模型。动作由 A526 的自定义属性、贴图序列和摄影灯关键帧控制。\n'
          '请保留本文件旁的 telemetry 目录。成片片尾标识与渐变在编码时添加。\n')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/('A526-'+name+'.blend')),relative_remap=False,compress=True)
print('SAVED',name,scene.frame_end,'frames',len(timeline),'cameras',flush=True)
