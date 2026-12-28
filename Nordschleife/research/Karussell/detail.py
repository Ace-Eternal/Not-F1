from fit import *
def density(m,area,grid):
 pts=np.c_[x[m],y[m]]
 tree=cKDTree(pts);dist=tree.query(grid)[0]
 print(len(pts),round(len(pts)/area,2),'nearest',np.round(np.percentile(tree.query(pts,k=2)[0][:,1],[50,95]),3),'coverage',np.round(np.percentile(dist,[50,95,99,100]),3))
def arc(a,b,lo,hi):
 m=(c==2)&(r>=lo)&(r<hi)&(theta>=a)&(theta<b)
 R,T=np.meshgrid(np.arange(lo+.025,hi,.05),np.deg2rad(np.arange(a+.05,b,.1)))
 grid=np.c_[73.2+(R*np.cos(T)).ravel(),74.6-(R*np.sin(T)).ravel()]
 density(m,np.deg2rad(b-a)*(hi**2-lo**2)/2,grid)
def section(px,py,deg):
 a=np.deg2rad(deg);X=x-px/5;Y=y-py/5
 return X*np.cos(a)+Y*np.sin(a),Y*np.cos(a)-X*np.sin(a)
