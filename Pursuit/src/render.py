from pathlib import Path
import bpy,sys,time,os
D=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(D/'src'))
from film import setupgpu
from timeline import cuts
shot=sys.argv[sys.argv.index('--')+1]
s=bpy.context.scene
setupgpu()
from hd import hd
hd(s,shot)
out=D/'frames'/shot;out.mkdir(exist_ok=True)
assert s.name.endswith(shot.upper())
assert (s.frame_start,s.frame_end)==cuts[shot][1:]
assert s.render.resolution_percentage==100
assert s.render.resolution_x==1920 and s.render.resolution_y==804
frames=list(range(s.frame_start,s.frame_end+1))
if os.getenv('ONLY'):
 frames=[i for i in frames if i in map(int,os.getenv('ONLY').split(','))]
for i in frames:
 if (D/'logs/pause').exists():break
 path=out/f'{i:04}.exr'
 if path.exists() and path.stat().st_size>50000:continue
 tmp=out/f'.{i:04}.part.exr'
 s.frame_set(i);s.render.filepath=str(tmp)
 ts=time.monotonic()
 bpy.ops.render.render(write_still=True)
 assert tmp.stat().st_size>50000
 tmp.replace(path)
 print('FRAME',shot,i,'sec',round(time.monotonic()-ts,2),time.strftime('%Y-%m-%d %H:%M:%S'),flush=True)
