from pathlib import Path
import bpy as b,os,time,sys
D=Path(__file__).resolve().parent
root=D.parents[1]
exec((root/'W14/source/device.py').read_text(encoding='utf8'))
s=b.context.scene
r=s.render
r.resolution_percentage=100;r.resolution_x=1920;r.resolution_y=804;r.use_persistent_data=True
r.engine='CYCLES';s.cycles.max_bounces=5;s.cycles.glossy_bounces=3;s.cycles.diffuse_bounces=2;s.cycles.use_denoising=True;s.cycles.denoiser='OPTIX'
r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.compression=15
for name,sp in [('Hero',12),('Hero',32),('Hero',64),('Rim',32),('Carbon',32)]:
 t=time.monotonic();s.cycles.samples=sp;s.camera=s.objects[name]
 r.filepath=str(D/'tests'/('ben'+name+str(sp)+'.png'))
 b.ops.render.render(write_still=True)
 print('REND',name,sp,time.monotonic()-t,flush=True)
