import bpy as b
s=b.context.scene
print([(o.name,tuple(round(i,2) for i in o.location), round(o.rotation_euler.z,2)) for o in s.objects if o.parent==None and o.type=='EMPTY'][:50],flush=True)
print(s.camera,s.view_settings.exposure,flush=True)
p=b.context.preferences.addons['cycles'].preferences
p.compute_device_type='METAL';p.refresh_devices()
for d in p.devices:d.use=d.type=='METAL'
s.cycles.device='GPU';s.render.engine='CYCLES';s.cycles.samples=2;s.cycles.max_bounces=2;s.cycles.use_denoising=True
r=s.render;r.use_persistent_data=True;r.resolution_percentage=100;r.resolution_x=640;r.resolution_y=268;r.image_settings.file_format='JPEG';r.use_simplify=True;s.cycles.texture_limit_render='1024'
r.filepath='/tmp/nft';s.frame_start=1;s.frame_end=5
b.ops.render.render(animation=True)
