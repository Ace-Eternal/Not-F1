"""Codex 2026-12-26 · 接头接触面核对。"""
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector,Matrix
from collections import Counter
def obj(i):
    d=np.load('work/%02d.npz'%i)
    return d['v']*[1,-1,-1]+[0,0,.046],d['t'],d['c']
p,t,c=obj(3)
for front in (True,False):
    if front:
        center=Vector((0,-2.189,.227))
        a,b,d=obj(2)
        b=b[np.isin(d,[28,33])]
        sel=(p[t][:,:,1].min(1)<-1.91)
    else:
        center=Vector((0,2.521,.966))
        a,b,d=obj(3)
        active=[24,28,30,118,133,137,235,236,237]
        b=b[np.isin(d,active)]
        sel=(p[t][:,:,1].max(1)>2.15)&~np.isin(c,active)
    fix=BVHTree.FromPolygons(p,t[sel])
    for state in [0.,.5,1.]:
        rot=Matrix.Rotation(state*(-.15 if front else -.25),3,'X')
        x=[center+rot@(Vector(pt)-center) for pt in a]
        pairs=fix.overlap(BVHTree.FromPolygons(x,b))
        print(front,state,Counter(int(c[sel][i]) for i,j in pairs))
        if state==0:
            for k in sorted(set(int(c[sel][i]) for i,j in pairs)):
                ix=t[c==k]
                pts=p[np.unique(ix)]*1000
                contact=p[np.unique([t[sel][i] for i,j in pairs if c[sel][i]==k])]*1000
                print(k,np.rint(pts.min(0)),np.rint(pts.max(0)),np.rint(contact.mean(0)))
