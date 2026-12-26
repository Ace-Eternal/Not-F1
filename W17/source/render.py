from pathlib import Path
import bpy as b,sys,os
root=Path(__file__).resolve().parents[1]
s=b.context.scene
p=b.context.preferences.addons['cycles'].preferences
try:
 p.compute_device_type=os.getenv('CYCLES_BACKEND','OPTIX' if sys.platform=='win32' else 'METAL');p.refresh_devices()
 for d in p.devices:d.use=d.type==p.compute_device_type
 if any(d.use for d in p.devices):s.cycles.device='GPU'
except:pass
s.cycles.samples=int(os.getenv('SPP','64'))
s.render.resolution_percentage=100
dest=root/os.getenv('DEST','previews')
dest.mkdir(exist_ok=True,parents=True)
# 保留曝光和镜头，将长条灯整体平移，检查漆面高光是否跟随光源。
if os.getenv('CARD_SHIFT'):
 for key in ('Horizon • roof','Silk • left side','Contour • opposite rim'):
    s.objects[key].location.y-=float(os.environ['CARD_SHIFT'])
for entry in sys.argv[sys.argv.index('--')+1:]:
 name,w=entry.split(':');cam=s.camera=s.objects['HelmetDetail' if name=='Helmet' else name]
 for o in s.objects:
    if o.type=='MESH' and o.parent:
        if o.parent.name=='CarrierFL' or o.users_collection[0].name.startswith('11B') and o.parent.name=='KingFL':
            o.hide_render=name=='Service'
 obj=s.objects['W17'];obj['Service']=1.0 if name=='Brake' else 0.
 for key in ('Steer','Aero','Roll','Brake','Throttle','Upshift','Downshift'):
    obj[key]=float(os.getenv(key.upper(),'0'))
 obj.update_tag();b.context.view_layer.update()
 s.render.resolution_x=int(w);s.render.resolution_y=round(int(w)/cam['ratio'])
 s.render.filepath=str(dest/(os.getenv('PREFIX','')+name+'.png'))
 b.ops.render.render(write_still=True)
