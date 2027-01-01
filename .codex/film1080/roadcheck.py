# 2026-12-26 Codex，实测积水区和摄影轨道相对渲染网格的位置偏差。
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from road import *
from race import *
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;env(s,('08 ','09 ','11 '))
b.context.view_layer.update()
deps=b.context.evaluated_depsgraph_get()
def cast(a,end):
    v=V(end)-V(a)
    hit,p,n,_,obj,m=s.ray_cast(deps,V(a),v.normalized(),distance=v.length)
    if hit:return (obj.name,round((V(a)-p).length,5))
for st in [897.1,898.6,899.3,900.7,901.4,902.1,902.8,903.5,904,2867.3]:
    print(st,[(x,cast(at(st,x,.10),at(st,x,-.11))) for x in [2.4,3.45,3.8,4.1,5.1]],flush=True)
for k,name in [(trackside,'battle'),(chequered,'win'),(selfie,'water')]:
    errors={}
    for f in range(duration[name]*48):
        t=f/48
        l,r,mm,roll=k(t)
        if name=='water':
            st,x=water(7,t);p,q=road(st);p=at(st,x)
            e,d=p+q@V(l),p+q@V(r)
        else:e,d=at(*l),at(*r)
        h=cast(e,d)
        if h:
            if h[0] not in errors:errors[h[0]]=[f,f]
            errors[h[0]][1]=f
    print(name,errors,flush=True)
