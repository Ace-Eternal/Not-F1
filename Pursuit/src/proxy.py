import bpy,sys,time,os
from pathlib import Path
D=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(D/'src'))
from timeline import cuts,track,group
from film import setupgpu
folder=D/'proxy'
for name in sys.argv[sys.argv.index('--')+1:]:
 if name not in cuts:continue
 model,a,b=cuts[name]
 if all((folder/f'{i:04}.jpg').is_file() for i in range(a,b+1)):continue
 bpy.ops.wm.open_mainfile(filepath=str(D/'shots'/(name+'.blend')))
 setupgpu();s=bpy.context.scene
 from localset import localset
 localset(s,name)
 assert s.frame_start==a and s.frame_end==b
 s.render.resolution_percentage=100;s.render.resolution_x=768;s.render.resolution_y=322
 s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=98
 s.render.use_simplify=True;s.cycles.texture_limit_render='1024' if name in track else '2048'
 s.render.use_persistent_data=True
 s.cycles.samples=4 if name in track else 6
 if name=='signature':s.cycles.samples=12
 s.cycles.adaptive_min_samples=2;s.cycles.adaptive_threshold=.16
 s.cycles.max_bounces=3 if name not in track else 2;s.cycles.glossy_bounces=2;s.cycles.diffuse_bounces=1
 s.cycles.use_denoising=True
 s.cycles.transparent_max_bounces=12
 s.cycles.denoising_prefilter='FAST'
 s.render.filepath=str(folder)+'/'
 s.render.use_overwrite=False
 s.view_settings.exposure={'silver':-.18,'forest':-.29,'ignition':-.12,'shutter':-.36,'escape':-.4,'hub':-.29,'aerial':.17,'grid':.21,'das':-.21,'drs':-.25,'apex':-.25,'titanium':-.2,'velocity':-.2,'bull':-.26,'pass':.06}.get(name,-.11)
 print('START',name,time.strftime('%H:%M:%S'),flush=True)
 bpy.ops.render.render(animation=True)
 print('DONE',name,time.strftime('%H:%M:%S'),flush=True)
