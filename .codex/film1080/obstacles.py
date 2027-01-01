# 2026-12-26 Codex。向围墙做几何探测，排查连续机位是否穿过横梁、围网、树木。
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from road import *
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;env(s)
b.context.view_layer.update()
deps=b.context.evaluated_depsgraph_get()
def cast(a,b):
    v=V(b)-V(a)
    hit,p,n,_,obj,m=s.ray_cast(deps,V(a),v.normalized(),distance=v.length)
    if hit:return (obj.name,tuple(round(q,3) for q in p),round((V(a)-p).length,3))
for y in [100,125,130,132,133,135,140,145,147,150,155,160,165,170,175,180]:
    print('pit',y,cast((5,y,.17),(14,y,.17)),flush=True)
for cam,time in [(flycam,13.5),(lineupcam,14)]:
    markers={}
    for f in range(int(time*fps)):
        t=f/fps
        l,d,mm,r=cam(t)
        e=at(*l);a=at(*d)
        hit=cast(e,a)
        if hit:
            obj=hit[0]
            if obj not in markers:markers[obj]=[f,f]
            markers[obj][1]=f
    print('OCCLUSION',cam.__name__,markers,flush=True)
for s0 in [-30,-12.5,-4,-1,0,1,4,8,12]:
    print('beam',s0,cast((0,s0,.7),(0,s0,11)),flush=True)
for x in (-1.312,0,1.312):print('lights',x,cast((x,-8,4.528),(x,5,4.528)),cast((x,5,4.528),(x,-8,4.528)))

