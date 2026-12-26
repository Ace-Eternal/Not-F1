"""Render a list of named cameras from a saved project. W / H stored per camera."""
import bpy,os,sys,time
from pathlib import Path
s=bpy.context.scene
if os.getenv('CPU','0')!='1':
    try:
        prefs=bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type='METAL';prefs.refresh_devices()
        for d in prefs.devices:d.use=d.type=='METAL'
        if any(d.use for d in prefs.devices):s.cycles.device='GPU'
    except Exception:
        s.cycles.device='CPU'
s.cycles.max_bounces=6;s.cycles.diffuse_bounces=3;s.cycles.glossy_bounces=4
s.cycles.samples=int(os.getenv('SPP','64'))
s.cycles.use_denoising=True
s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_threshold=float(os.getenv('THRESHOLD','.028'))
s.cycles.adaptive_min_samples=int(os.getenv('MINSPP','6'))
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.compression=22
s.render.use_persistent_data=True
out=Path(bpy.data.filepath).resolve().parent/os.getenv('OUT','previews');out.mkdir(exist_ok=True,parents=True)
for which in sys.argv[sys.argv.index('--')+1:]:
    key,_,size=which.partition(':')
    w=int(size or os.getenv('SIZE','2160'))
    cam=next(c for c in s.objects if c.type=='CAMERA' and c.data.name==key)
    s.camera=cam
    s.render.resolution_x=w;s.render.resolution_y=round(w/cam['Aspect ratio'])
    s.render.filepath=str(out/(key.replace(' ','-')+'.png'))
    start=time.monotonic()
    bpy.ops.render.render(write_still=True)
    print('Rendered',cam.name,w,'in',round(time.monotonic()-start,1),flush=True)
