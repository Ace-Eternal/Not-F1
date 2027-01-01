# 2026-12-26 Codex，仅用于低负载的构图排练，代理车复用主角车网格。正式镜头加载完整车列。
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from road import *
from signals import gantry
os.environ['W14_DEVICE']='CPU'
def double(rig):
    twin={key:item.copy() for key,item in rig.items()}
    for k,ob in twin.items():
        if k!='Base':ob.parent=twin['Base']
        b.context.scene.collection.objects.link(ob)
    return twin
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;env(s,('08 ','09 ','11 '))
cam=configure(s,'draft',4,'512',3)
s.render.resolution_percentage=34
s.cycles.device='CPU';s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.use_denoising=True
s.cycles.denoising_use_gpu=False
s.render.use_motion_blur=False
s.cycles.samples=4;s.cycles.adaptive_min_samples=4
gantry()
cars=[vehicle('UNO-X01'),vehicle('SF26')]
for i in range(2,12):cars.append(double(cars[1]))
frames=list(map(int,args()))
for f in frames:
    t=f/fps
    for i,rig in enumerate(cars):
        y,x=launch(i,t)
        p=at(y,x)
        xform(rig['Base'],p,road(y)[1].copy(),f)
    gridcam(cam,t,f,startcam)
capture(s,'stage',frames,'draft')

