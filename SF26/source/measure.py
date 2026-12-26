"""Survey the four 24-station treads, mould faces and rim flanges. Distances in metres."""
from parts import *
from functools import lru_cache
@lru_cache(None)
def data(k):
    return dict(np.load(ROOT/f'work/{k:02d}.npz'))
def island(k,ids):
    d=data(k)
    return np.unique(d['pos'][d['tri'][np.isin(d['index'],ids)]].reshape(-1,3),axis=0).astype('d')
def circle(v):
    a,b,c=np.linalg.lstsq(np.c_[2*v,np.ones(len(v))],np.sum(v*v,axis=1),rcond=None)[0]
    return np.array([a,b]),np.sqrt(c+a*a+b*b)
def corner(i,sides,flanges):
    pts=island(6,i)
    s=np.sign(pts[:,0].mean())
    # The least varying principal axis is transverse. Each of the 24 tyre
    # rings has 138 distinct positions after joining the texture seam.
    axis=np.linalg.eigh(np.cov(pts.T))[1][:,0];axis*=np.sign(s*axis[0])
    up=np.cross([0,0,s],axis);up/=np.linalg.norm(up)
    rot=np.column_stack((axis,up,np.cross(axis,up)*s))
    t=pts@rot
    rings=np.split(t[t[:,0].argsort()],24)
    assert len(pts)==3312
    profile=[(g[:,0].mean(),*circle(g[:,1:])) for g in rings]
    c=np.r_[.5*(profile[0][0]+profile[-1][0]),np.mean([m for d,m,r in profile],axis=0)]
    w=island(4,sides)@rot-c
    rim=island(5,flanges)@rot-c
    # The lip has multiple loops and a few bevels. Fit each flange together.
    flange=[]
    for sign in [-1,1]:
        lip=rim[(np.linalg.norm(rim[:,1:],axis=1)>.246)&(sign*rim[:,0]>0)]
        ctr,r=circle(lip[:,1:])
        flange.append(dict(points=len(lip),radius=r,centre_YZ_from_tread=ctr.tolist(),axial_extent=float(sign*max(sign*lip[:,0]))))
    return dict(source_centre=(rot@c).tolist(),axis=axis.tolist(),negative_camber_deg=float(np.rad2deg(np.arcsin(axis[1]))),
          diameter=2*max(v[-1] for v in profile),width=np.ptp(w[:,0]),ground=pts[:,1].min(),
          flanges=flange,profile=[[d-c[0],r] for d,m,r in profile])
def wing():
    d=data(0);ids=np.flatnonzero(d['index']==1)
    tri=d['tri'][ids];p=d['pos']
    # Shared point at a tip joins both foils to the fences. Trace the indexed
    # sheets, and verify the measured upper and lower chord boundaries.
    f=tri;rows=f.ravel();cols=f[:,[1,2,0]].ravel()
    _,labels=connected_components(csr_matrix((np.ones(len(rows)),(rows,cols)),shape=(len(p),)*2),directed=False)
    _,index=np.unique(labels[f[:,0]],return_inverse=True)
    sub=sorted(np.split(np.argsort(index),np.cumsum(np.bincount(index))[:-1]),key=lambda x:-len(x))
    out=np.zeros(len(d['tri']),np.uint8)
    for k,g in enumerate(sub):
        v=p[f[g]].reshape(-1,3)
        if k in [1,2,10,11,13,14,21,22]:
            assert np.max(abs(v[:,0]))<.591
            out[ids[g]]=1+(k in [2,11,14,22])
    for n in (1,2):
        assert sum(out==n)==672
    np.save(ROOT/'work/front.npy',out)
    return out
if __name__=='__main__':
    fit={tag:corner(i,s,f) for tag,i,s,f in [('FL',0,[0,2],0),('FR',3,[5,6],1),('RL',1,[1,3],[6,8]),('RR',2,[4,7],[7,9])]}
    out=wing()
    centres=[v['source_centre'] for v in fit.values()]
    report=dict(corners=fit,origin=[0,0,0],hull_translation=[0,.0268,0],front_sheets=[int(sum(out==i)) for i in [1,2]],wheelbase=np.mean([v[2] for v in centres[2:]])-np.mean([v[2] for v in centres[:2]]))
    (ROOT/'checks/survey.json').write_text(json.dumps(report,indent=2))
    for k,v in fit.items():print(k,{a:b for a,b in v.items() if a not in ['profile']})
    print(report['wheelbase'])
