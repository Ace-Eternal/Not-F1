import sys,bpy,time,os
from pathlib import Path
D=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(D/'src'))
from film import setupgpu
from timeline import cuts,track
for item in sys.argv[sys.argv.index('--')+1:]:
 name,numbers=item.split(':');A,B=cuts[name][1:]
 bpy.ops.wm.open_mainfile(filepath=str(D/'shots'/(name+'.blend')))
 s=bpy.context.scene
 setupgpu()
 if name in track:assert any(c.name.startswith('03  •  Vale Dourado') and len(c.all_objects)>1200 for c in s.collection.children),name
 s.render.resolution_percentage=int(os.getenv('SCALE',18));s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96
 s.cycles.samples=int(os.getenv('SPP',7));s.cycles.adaptive_min_samples=2;s.cycles.adaptive_threshold=.13
 for i in numbers.split(','):
  fr=int(i);assert A<=fr<=B
  s.frame_set(fr);s.render.filepath=str(D/'review'/('%s-%03d.jpg'%(name,fr)))
  bpy.ops.render.render(write_still=True)
