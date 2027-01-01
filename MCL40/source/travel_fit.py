"""2026-12-26 · Codex。实测各运动部件与端板、邻接固定翼的空间余量。"""
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector, Matrix
import json,itertools
from pathlib import Path
from functools import lru_cache
base=Path(__file__).resolve().parents[1]
cfg=json.loads((base/'checks/axes.json').read_text())
def tree(f):
    return BVHTree.FromPolygons(f.reshape(-1,3).tolist(),np.arange(f.size//3).reshape(-1,3).tolist(),all_triangles=True)
@lru_cache(None)
def chunk(k):
    return dict(np.load(base/f'work/{k:02}.npz'))
@lru_cache(None)
def region(k,j):
    d=chunk(k)
    t=d['pos'][d['tri'][d['index']==j]].astype(float)*1e3
    if k==3 and j==0:t=t[(t[:,:,1].max(1)>700)&(t[:,:,2].max(1)>1.7e3)]
    return t
def rotation(hinge,t,p):
    h=cfg['hinges'][hinge]
    c=np.array(h['center'])*1e3-[0,cfg['lift']*1e3,0]
    m=np.array(Matrix.Rotation(np.radians(t*h['degrees']),3,Vector(h['axis'])))
    return (p-c)@m.T+c
def select(name,mesh,neighbors,axis,variants):
    other=np.vstack([region(*p) for p in neighbors])
    fixed=[tree(rotation(axis,t,other) if axis else other) for t in np.linspace(0,1,14)]
    me=region(*mesh)
    results=[]
    for score,params,mod in sorted(variants,key=lambda m:m[0]):
        p=mod(me.copy(),*params)
        if axis:
            b=tree(p)
            hits=[len(b.overlap(a)) for a in fixed]
        else:
            hits=[]
            for t in np.linspace(0,1,14):
                b=tree(rotation('FrontFlapR' if name=='tip' else 'RearFlap',t,p))
                hits.append(len(b.overlap(fixed[0])))
        results.append((max(hits),round(score,2),params,hits[0],hits[-1]))
        if len([r for r in results if not r[0]])>=3:break
    print(name,sorted(results)[:3])
def fairing(q,w,l):
    q[:,:,0]*=w
    q[:,:,2]-=l
    return q
def hub(q,w):
    q[:,:,0]=523+(q[:,:,0]-523)*w
    return q
select('central',(2,3),[(3,20),(3,22)],'FrontFlapR',[(8*(1-w)+abs(l),(w,l),fairing) for w in (1,.91,.75,.5,.33,.21,.09,.052) for l in (0,1,2,3,5,7,10,-2,-5)])
select('tip',(2,6),[(3,53),(3,64)],None,[(abs(x)+abs(z),(x,z),lambda q,x,z:q+np.array([x,0,z])) for x in range(0,-14,-1) for z in range(0,-16,-1)])
select('hub',(2,2),[(3,0)],None,[(1-w,(w,),hub) for w in (1,.91,.75,.62,.57,.55,.52,.5,.48,.42,.36)])
for j in (15,32):
    select('cap%d'%j,(2,j),[(3,0)],None,[(abs(x)+abs(y),(x,y),lambda q,x,y:q+np.array([x,y,0])) for x in range(0,-13,-1) for y in (0,1,2,3,4,5)])
