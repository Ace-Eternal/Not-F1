"""2026-12-26 · Codex。在新建或重载场景内以 Cycles 拍摄选定机位。"""
import os,sys,bpy,time
from pathlib import Path
s=bpy.context.scene
master=s
folder=Path(__file__).resolve().parents[1]
out=folder/os.getenv('OUT','previews')
out.mkdir(exist_ok=True,parents=True)
s.cycles.device='CPU'
if os.environ.get('GPU','0')=='1':
    cfg=bpy.context.preferences.addons['cycles'].preferences
    cfg.compute_device_type='OPTIX'
    cfg.refresh_devices()
    for dev in cfg.devices:dev.use=dev.type=='OPTIX'
    if any(dev.use for dev in cfg.devices):s.cycles.device='GPU'
s.cycles.samples=int(os.getenv('SPP','32'))
s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_min_samples=min(s.cycles.samples,int(os.getenv('MINSPP','4')))
s.cycles.adaptive_threshold=float(os.getenv('THRESHOLD','.022'))
s.cycles.use_denoising=True
s.render.use_persistent_data=True
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.render.resolution_percentage=100
shots=os.getenv('SHOTS','Hero').split(',')
source_dir=folder/'source'
sys.path.insert(0,str(source_dir))
from presentation import compose
for shot in shots:
    key,_,size=shot.partition(':')
    s=next((x for x in bpy.data.scenes if x.get('A526 plate')==key),master)
    if s!=master:
        s.cycles.device=master.cycles.device
        s.cycles.samples=master.cycles.samples
        s.cycles.adaptive_min_samples=master.cycles.adaptive_min_samples
        s.cycles.adaptive_threshold=master.cycles.adaptive_threshold
        s.render.use_persistent_data=False
    if os.getenv('A526_DENOISE') and s.cycles.device=='GPU':
        s.cycles.denoiser=os.environ['A526_DENOISE']
        # 高像素静帧允许在主存中完成整幅降噪，GPU 只保留追踪当前分区所需的缓冲区。
        if hasattr(s.cycles,'denoising_use_gpu'):
            s.cycles.denoising_use_gpu=os.getenv('A526_CPU_DENOISE')!='1'
        if hasattr(s.cycles,'denoising_input_passes'):s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
        if hasattr(s.cycles,'denoising_prefilter'):s.cycles.denoising_prefilter='ACCURATE'
    if os.getenv('A526_TILE') and hasattr(s.cycles,'use_auto_tile'):
        s.cycles.use_auto_tile=True
        s.cycles.tile_size=int(os.environ['A526_TILE'])
    width=int(size or os.getenv('WIDTH','2160'))
    cam=next(o for o in s.objects if o.type=='CAMERA' and o.data.name==key)
    s.camera=cam
    s.render.resolution_x=width
    s.render.resolution_y=round(width/cam['Aspect ratio'])
    if s==master:compose(s,key)
    s.render.filepath=str(out/(key+'.png'))
    t0=time.monotonic()
    print('Start',key,width,s.cycles.device,s.cycles.samples,flush=True)
    bpy.ops.render.render(write_still=True,scene=s.name)
    print('Done',key,width,round(time.monotonic()-t0,1),flush=True)
if s==master:compose(master,'Hero')
