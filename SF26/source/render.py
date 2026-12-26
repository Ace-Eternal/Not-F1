from pathlib import Path
import bpy as b,sys,os
root=Path(__file__).resolve().parents[1]
s=b.context.scene
p=b.context.preferences.addons['cycles'].preferences
try:
 p.compute_device_type='METAL';p.refresh_devices()
 for d in p.devices:d.use=d.type=='METAL'
 if any(d.use for d in p.devices):s.cycles.device='GPU'
except:pass
s.cycles.samples=int(os.getenv('SPP','64'))
s.render.resolution_percentage=100
for entry in sys.argv[sys.argv.index('--')+1:]:
 name,w=entry.split(':');cam=s.camera=next(cam for cam in s.objects if cam.type=='CAMERA' and cam.data.name==name)
 for o in s.objects:
    if o.type=='MESH' and o.parent:
        if o.parent.name=='CarrierFL':o.hide_render=name in ('Service','Vent')
        if o.parent.name=='CamberFL' and o.name.startswith('Shroud'):o.hide_render=name=='Vent'
        if o.parent.name in ['Helmet','SuitTorso']:o.hide_render=name in ['Driver','Onboard']
 obj=s.objects['SF26'];obj['Service']=1.0 if name=='Brake' else 0.
 for key in ('Steer','Aero','Roll','Brake','Throttle','Upshift','Downshift'):
    obj[key]=float(os.getenv(key.upper(),'0'))
 obj.update_tag();b.context.view_layer.update()
 s.render.resolution_x=int(w);s.render.resolution_y=round(int(w)/cam['ratio'])
 s.render.filepath=str(root/os.getenv('DEST','previews')/(name+'.png'))
 b.ops.render.render(write_still=True)
