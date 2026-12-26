"""Build a two-sided mould around the original SF steering wheel.
Multiple depth images on independent components avoid bridging the grip opening.
"""
from measure import *
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
from scipy.ndimage import distance_transform_edt,gaussian_filter
# Hand space, millimetres from Rack; sculpt() also uses this atlas.
OFFSET=np.array([-22.,-10.,-2.5])
def clearance(step):
    start=np.array([74.,-85.,-72.]);shape=np.ceil(([207,69,125]-start)/step).astype(int)
    points=np.stack(np.meshgrid(*[np.arange(n,dtype='f')*step+v for v,n in zip(start,shape)],indexing='ij'))
    x,y,z=points
    inside=np.zeros(shape,bool)
    for k,sets in [(17,[[0],[1]]),(18,[[1],[4,6],[8,12,16,17,18],[20,23,28,29,31,33,38,41,42]])]:
        d=data(k)
        for group in sets:
            tri=d['tri'][np.isin(d['index'],group)]
            surface=EmbreeScene()
            v=(d['pos']*1000-[0,640,-452]-OFFSET).astype('f')
            geom=TriangleMesh(surface,v,tri.astype('i'))
            depth=[]
            for sign in [-1,1]:
                base=np.c_[x[:,:,0].ravel(),y[:,:,0].ravel(),np.full(np.prod(shape[:2]),sign*200.)].astype('f')
                dirs=np.zeros_like(base);dirs[:,2]=-sign
                hit=surface.run(base,dirs,query='DISTANCE')
                depth.append((sign*(200-hit)).reshape(*shape[:2],1))
            lo,hi=depth
            inside|=(lo-.3<z)&(z<hi+.3)
    margin=(distance_transform_edt(~inside)-distance_transform_edt(inside))*step
    return gaussian_filter(margin,.625).astype('f')
if __name__=='__main__':
    for lv,step in enumerate([3.7225,2.29,1.5]):
        f=clearance(step);np.save(ROOT/f'work/clearance{lv}.npy',f)
        print(lv,f.shape,f.min(),f.max())
