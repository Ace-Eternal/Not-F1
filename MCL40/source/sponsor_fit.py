"""2026-12-26 · Codex。以两张实拍、同一实际侧箱曲面共同定位双圆标志。"""
import numpy as np
from pathlib import Path
from scipy.optimize import least_squares
import json
import match_photo as m
root=Path(__file__).resolve().parents[1]
reports=json.loads((root/'checks/photo-registration.json').read_text())
cams=[np.array(reports[k]['fit']) for k in ('PhotoFP1','PhotoQ')]
def projection(point):
    return np.stack([m.project(cam,np.asarray([point]))[0] for cam in cams])
body=np.load(root/'work/01.npz')
lift=m.dims['lift']-.050
# 整个侧箱只用一个实物表面。求每条横向射线首次落在原漆上的位置。
q=body['pos'][body['tri'][body['index']==4]].astype(float)+[0,lift,0]
q=q[(q[:,:,0].min(1)<-.500)&(q[:,:,1].min(1)<.558)&(q[:,:,1].max(1)>.261)&(q[:,:,2].min(1)<.45)&(q[:,:,2].max(1)>-.1)]
mat=np.concatenate((np.ones((len(q),3,1)),q[:,:,1:]),axis=2)
valid=abs(np.linalg.det(mat))>1.e-9;mat=np.linalg.inv(mat[valid]);q=q[valid]
def surface(y,z):
    b=np.einsum('i,nij->nj',[1,y,z],mat)
    hits=b.min(1)>-.000002
    if not hits.any():raise ValueError((y,z))
    return np.array([np.einsum('ij,ij->i',b[hits],q[hits,:,0]).min(),y,z])
# 读片坐标为局部裁切后宽 722、795 像素，依次为左、右、两处上缘、两处下缘、重心。
bnd1=np.array([[490,287],[610,277],[523,251],[573,245],[522,312],[570,312],[548,280]])/[722/707]+[1395,814]
bnd2=np.array([[363,232],[461,214],[401,171],[423,163],[373,249],[410,249],[408,208]])/[795/1010]+[2140,937]
obs=np.stack((bnd1*1100/3409,bnd2*1100/4220),axis=1)
uv=np.array([[-1.,0.],[1.,0.],[-.386,1.],[.386,1.],[-.386,-1.],[.386,-1.],[0.,0.]])
def fit(a):
    y,z,sy,sz,dydz,dzdy=a
    pts=np.array([projection(surface(y+sy*v+dydz*u,z+sz*u+dzdy*v)) for u,v in uv])
    return pts
def res(a):
 return np.r_[(fit(a)-obs).ravel(),(a[2]-.068)/.013,(a[3]-.112)/.015,(a[4]+.013)/.008,a[5]/.017]
guess=[.416,.158,.063,.114,-.012,0.]
s=least_squares(res,guess,bounds=([.362,.094,.04,.085,-.039,-.03],[.45,.238,.082,.135,.016,.03]),loss='soft_l1')

a=np.load(root/'work/04.npz')
t=a['tri'][a['index']==4]
atlas=a['uv'][t]*[1350,-1350]+[0,2700]
base=np.load(root/'work/film.npz')['k4'][t]
def before(x,y):
    for w,p in zip(atlas,base):
        if np.any(w.min(0)>[x,y]) or np.any(w.max(0)<[x,y]):continue
        r=np.linalg.solve(np.c_[w,[1,1,1]].T,[x,y,1])
        if np.min(r)>=-.001:return r@p+[0,lift,0]
    raise ValueError((x,y))
prior=np.stack([projection(before(1049-101.5*x,1043+62.*y)) for x,y in uv])
def rms(array):
    return np.sqrt(np.mean(np.sum((array-obs)**2,axis=2),axis=0))
report=dict(source=['China-FP1-Liauzh.jpg','China-Q-Liauzh.jpg'],normalized_width=1100,
            before=before(1049,1043).tolist(),center=surface(*s.x[:2]).tolist(),matrix=s.x.tolist(),
            rms_before=rms(prior).tolist(),rms_after=rms(fit(s.x)).tolist(),
            marks=obs.tolist(),projection=fit(s.x).tolist())
assert s.success and max(report['rms_after'])<4.
(root/'checks/sidepod-registration.json').write_text(json.dumps(report,indent=2))
print('Mastercard',report['before'],report['center'],report['rms_before'],report['rms_after'])
