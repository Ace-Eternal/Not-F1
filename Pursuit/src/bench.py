import bpy,time
s=bpy.context.scene
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL';p.refresh_devices()
for d in p.devices:d.use=d.type=='METAL'
s.render.engine='CYCLES';s.cycles.device='GPU';s.cycles.samples=128;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.078;s.cycles.adaptive_min_samples=4;s.cycles.use_denoising=True;s.cycles.max_bounces=4;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=3
s.render.use_persistent_data=True
s.render.image_settings.file_format='JPEG';s.render.resolution_x=3840;s.render.resolution_y=1608
for size in (25,100):
 s.render.resolution_percentage=size;s.render.filepath='/tmp/pursuit-bench%d.jpg'%size
 start=time.monotonic()
 bpy.ops.render.render(write_still=True)
 print('TIME',size,time.monotonic()-start,flush=True)
