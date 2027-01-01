"""Minimum profile clearance from sampled triangular sections at half-span."""
from pathlib import Path
import json,numpy as np
base=Path(__file__).resolve().parents[1]
d=np.load(base/'work/body.npz')
def section(ids):
    tri=d['pos'][d['faces'][np.isin(d['island'],ids)]]
    lines=[]
    for t in tri:
        hits=[]
        for a,b in zip(t,np.roll(t,1,axis=0)):
            if (a[0]-.224)*(b[0]-.224)<0:
                hits.append(a[1:]+(b-a)[1:]*(.224-a[0])/(b[0]-a[0]))
        if len(hits)==2:lines.append(hits)
    return np.array(lines,dtype=float)
def point_segment(points,lines):
    u,v=lines[:,0],lines[:,1]
    d=v-u;r=points[:,None]-u
    s=np.clip((r*d).sum(-1)/np.maximum(1e-16,(d*d).sum(-1)),0,1)
    return np.linalg.norm(r-d*s[...,None],axis=-1).min()
A=section([132,262]);B=section([294,246,174,292]);A[:,:,0]+=.0028;h=np.array([.9598,2.239])
out=[]
for r in np.linspace(0,.625,26):
    c,s=np.cos(r),np.sin(r)
    a=(A-h)@np.array([[c,s],[-s,c]])+h
    gap=min(point_segment(a.reshape(-1,2),B),point_segment(B.reshape(-1,2),a))
    out.append([round(float(r),4),round(float(gap*1000),3)])
print(out)
(base/'checks/drs.json').write_text(json.dumps(out))
