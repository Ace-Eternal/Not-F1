from pathlib import Path
import bpy,sys
D=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(D/'src'))
from hd import hd
from timeline import cuts
for name in sys.argv[sys.argv.index('--')+1:]:
 path=D/'shots'/(name+'.blend')
 bpy.ops.wm.open_mainfile(filepath=str(path))
 s=bpy.context.scene
 bpy.context.preferences.filepaths.save_version=0
 hd(s,name)
 if name=='aerial':
  lens=s.camera.data
  for f in range(s.frame_start-1,s.frame_end+2):
   z=(f-s.frame_start)/(s.frame_end-s.frame_start);t=max(0,min(1,z))
   v=.72*z+.28*t*t*(3-2*t)
   lens.lens=28.95-3.2*v;lens.keyframe_insert(data_path='lens',frame=f)
 if name in ['grid','pass']:
  from mathutils import Vector
  w=bpy.data.objects['W11']
  def step(u):
   t=max(0,min(1,u));return t*t*(3-2*t)
  poses=[]
  for f in range(s.frame_start-1,s.frame_end+2):
   s.frame_set(f);p=w.location.copy()
   progress=(p.y+111.008+4.22)/203
   p.x-=.63*step((progress-.56)/.3);poses.append((f,p))
  for f,p in poses:
   w.location=p;w.keyframe_insert(data_path='location',frame=f)
  s.frame_set((s.frame_start+s.frame_end)//2)
 bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
