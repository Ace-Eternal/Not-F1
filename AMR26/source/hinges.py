"""Codex 2026-12-26 · 前翼活动面上的附件与机体固定件之间的初始接触分区。"""
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector,Matrix
from collections import Counter
with np.load('work/03.npz') as d:
    pts=d['v']*[1,-1,-1]+[0,0,.046]
    tri=d['t']
    zone=d['c']
moving=np.isin(zone,[63,116,191])
fixed=(pts[tri].mean(1)[:,1]<-1.89)&~np.isin(zone,[63,116,191,25,71,120,146,196,232])
bvh=BVHTree.FromPolygons(pts,tri[fixed])
center=Vector((0,-2.189,.227))
for f in (0,.25,.5,.75,1):
    R=Matrix.Rotation(-.15*f,3,'X')
    co=[center+R@(Vector(v)-center) for v in pts]
    hits=bvh.overlap(BVHTree.FromPolygons(co,tri[moving]))
    print('fraction',f,'fixed, moving',Counter((int(zone[fixed][a]),int(zone[moving][b])) for a,b in hits))
    if f==0:
        seen=set()
        for i,j in hits:
            for tag in (zone[fixed][i],zone[moving][j]):
                if tag in seen:continue
                seen.add(tag)
                p=pts[np.unique(tri[zone==tag])]*1000
                print('island',tag,len(p),p.min(0).round(2),p.max(0).round(2))
arm=tri[zone==141]
link=BVHTree.FromPolygons(pts,arm)
for slot in [1,2,3,7,8]:
    with np.load('work/%02d.npz'%slot) as d:
        skin=d['v']*[1,-1,-1]+[0,0,.046]
        polygons,section=d['t'],d['c']
    select=(skin[polygons][:,:,1].min(1)<-2.36)&(abs(skin[polygons][:,:,0]).min(1)<.055)
    if slot==3:select&=section!=141
    if not np.any(select):continue
    target=BVHTree.FromPolygons(skin,polygons[select])
    reports=link.overlap(target)
    print('material',slot,'contact',Counter(int(section[select][b]) for a,b in reports))
    for k in set(section[select][b] for a,b in reports):
        ids=np.unique([arm[a] for a,b in reports if section[select][b]==k])
        print(k,np.unique(np.round(pts[ids,1:]*1000,1),axis=0)[:15])
    dists=[]
    for i in np.unique(arm):
        point,normal,index,dist=target.find_nearest(pts[i])
        if dist is not None:dists.append((round(dist*1000,3),int(section[select][index]),int(i),*np.round(pts[i,1:]*1000,1)))
    print(sorted(dists)[:4])
