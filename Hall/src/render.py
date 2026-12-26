import bpy as b,os,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from setup import *
s=b.context.scene
try:
    prefs=b.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type='METAL';prefs.refresh_devices()
    for d in prefs.devices:d.use=d.type=='METAL'
    s.cycles.device='GPU' if any(d.use for d in prefs.devices) and not os.getenv('CPU') else 'CPU'
except Exception:s.cycles.device='CPU'
print('CYCLES',s.cycles.device,flush=True)
s.cycles.samples=int(os.getenv('SPP','12'))
s.cycles.adaptive_min_samples=int(os.getenv('MINSPP','5'))
s.cycles.adaptive_threshold=float(os.getenv('THRESHOLD','.03'))
s.cycles.max_bounces=int(os.getenv('DEPTH','6'))
out=Path(os.getenv('OUT',work))
out.mkdir(exist_ok=True,parents=True)
for arg in sys.argv[sys.argv.index('--')+1:]:
    key,_,width=arg.partition(':')
    cam=next(o for o in s.objects if o.type=='CAMERA' and o.data.name==key)
    s.camera=cam
    w=int(width or '1440')
    s.render.resolution_x=w;s.render.resolution_y=round(w*9/16)
    s.render.filepath=str(out/(key+'.png'))
    start=time.time()
    b.ops.render.render(write_still=True)
    print('PLATE',key,w,round(time.time()-start,2),flush=True)
