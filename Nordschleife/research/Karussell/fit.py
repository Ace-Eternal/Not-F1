import numpy as np
from scipy.spatial import cKDTree
x,y,z,c,id,intensity,time=np.load('points.npy').T
dx=x-73.2;dy=y-74.6
r=np.hypot(dx,dy);theta=np.degrees(np.arctan2(-dy,dx))%360
def plane(m,u,v):
 U,V,Z=u[m],v[m],z[m]
 A=np.column_stack((U,V,np.ones(len(U))))
 ok=np.ones(len(U),bool)
 for _ in range(4):
  b=np.linalg.lstsq(A[ok],Z[ok],rcond=None)[0]
  e=Z-A@b;ok=np.abs(e)<max(.06,3*1.4826*np.median(abs(e)))
 return np.degrees(np.arctan(b[0])),np.percentile(abs(e),[50,90])
def scan(ri,ro):
 for a in range(135,321,10):
  s=(theta-a)*np.pi/180*31
  m=(abs(s)<1.5)&(r>ri)&(r<ro)&(c==2)
  if m.sum()>15:
   b,e=plane(m,r,s)
   print(a,m.sum(),round(b,1),np.round(e,3),np.unique(id[m],return_counts=True)[0][:6])
if __name__=='__main__':scan(29.5,31.8)
