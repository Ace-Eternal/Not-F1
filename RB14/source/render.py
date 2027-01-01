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
 name,w=entry.split(':');cam=s.camera=s.objects[name]
 for o in s.objects:
    if o.type=='MESH' and o.parent:
        if o.parent.name in ['CarrierFL','KingFL'] and (o.parent.name=='CarrierFL' or o.get('source_index')==4):o.hide_render=name=='Service'
 obj=s.objects['RB14'];obj['Service']=1.0 if name=='Brake' else 0.
 for key in ('Steer','Aero','Roll'):
    obj[key]=float(os.getenv(key.upper(),'0'))
 if name=='DRS':obj['Aero']=1.
 if name=='Closed':obj['Aero']=0.
 obj.update_tag();b.context.view_layer.update()
 s.render.resolution_x=int(w);s.render.resolution_y=round(int(w)/cam['ratio'])
 s.render.filepath=str(root/os.getenv('DEST','previews')/(name+'.png'))
 b.ops.render.render(write_still=True)
