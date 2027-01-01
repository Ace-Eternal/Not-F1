# 2026-12-26 Codex。局部时间轴的几何单元与集成检查。
from blocking import *
import numpy as np
from scipy.spatial.transform import Rotation
from itertools import combinations
def project(points,views):
    view=views.reshape(-1,9)
    m=Rotation.from_quat(view[:,[4,5,6,3]]).as_matrix()
    delta=(points-view[:,None,0:3])@m
    d=-delta[...,2:]
    px=delta[...,:2]*view[:,None,7:8]*(1920/36)/np.maximum(.001,d)
    px[...,0]+=960;px[...,1]=402-px[...,1]
    return np.concatenate((px,d),axis=-1)
def footprints():
    g=json.loads((R/'Hall/checks/geometry.json').read_text())
    return [(g[catalog[k]['key']]['span'][0],g[catalog[k]['key']]['span'][2],-g[catalog[k]['key']]['shift'][2] if k!=2 else 0) for k in ids]
def gaptest(pose,start,end,mult=1,pairs=None):
    sz=footprints()
    t=np.arange(start,end+1/(fps*mult),1/(fps*mult))
    ixs=list(range(12)) if pairs is None else pairs
    pts=np.array([[pose(i,u) for u in t] for i in ixs])
    ds,dx=np.gradient(pts,axis=1).transpose(2,0,1)
    yaw=np.arctan2(dx,ds)
    a=np.stack([np.cos(yaw),np.sin(yaw)],-1)
    b=np.stack([-np.sin(yaw),np.cos(yaw)],-1)
    vec=np.stack([a,b],axis=2)
    centre=pts.copy()
    for j,i in enumerate(ixs):centre[j]+=a[j]*sz[i][2]
    axes=vec.copy()
    for j,i in enumerate(ixs):axes[j]*=np.array([sz[i][1],sz[i][0]])[None,:,None]/2
    worst=1e9;bad={}
    for i,j in combinations(range(len(ixs)),2):
        z=np.concatenate((vec[i],vec[j]),axis=1)
        w=np.concatenate((axes[i],axes[j]),axis=1)
        p=np.abs(np.sum((centre[i]-centre[j])[:,None,:]*z,axis=-1))
        r=np.abs(z@w.swapaxes(1,2)).sum(axis=2)
        offset=np.max(p-r,axis=1)
        m=np.argmin(offset)
        worst=min(worst,offset[m])
        if offset[m]<0:bad[str((ixs[i],ixs[j]))]=(round(float(offset[m]),3),round(t[m],4))
    print('间距',pose.__name__,round(worst,4),'外接框重叠',bad,flush=True)
    return bad
def motion(tag):
    x=np.load(D/(tag+'-motion.npz'))
    c=x['views'][2:-2];q=c[:,3:7]
    angles=np.degrees(2*np.arccos(np.abs(np.sum(q[1:]*q[:-1],-1)).clip(0,1)))
    car=x['cars'][:,2:-2];r=x['radius']
    travel=car[:,:,5:9]
    err=np.abs(np.diff(travel,axis=1)+np.diff(car[:,:,9:13],axis=1)*r[:,None,:]).max()
    print(tag,len(c),'帧，相邻姿态最大夹角',round(float(np.max(angles)),3),'最大轮程误差 m',float(err),'轮数',r.size)
    assert err<.00025 and np.isfinite(car).all() and np.isfinite(c).all()
    if tag=='start':
        assert r.shape==(12,4) and angles.max()<6 and len(c)==1104
        end=np.array([slot(i) for i in range(12)])
        assert np.max(abs(car[:,13*fps:18*fps,1:3]-end[:,None,:]))<1e-5
        assert np.max(abs(np.diff(travel[:,13*fps:18*fps],axis=1)))<1.e-6
        assert np.min(car[:,-1,3])>50 and np.min(np.diff(car[:,:,1],axis=1))>=-1.e-6
    if tag in ['fly','lineup']:
        assert r.shape==(12,4) and angles.max()<9
        if tag=='fly':
            print('通过秒数',list(np.round(47+np.argmin(abs(car[:,:,1]-132),axis=1)/fps,3).astype(float)))
            assert np.max(np.linalg.norm(np.diff(c[:,:3],axis=0),axis=-1))<1.45
        if tag=='lineup':
            assert np.max(abs(car[:,-1,1:3]-np.array([slot(i) for i in range(12)])))<1e-5
            assert np.max(np.abs(np.diff(travel[:,-28:],axis=1)))<.00001
if __name__=='__main__':
    print('轨迹回归测试')
    for fun,n in [(rise,13.5),(lineup,14),(launch,23)]:assert not gaptest(fun,0,n,3)
    for file in sorted(D.glob('*-motion.npz')):motion(file.name.split('-motion')[0])

