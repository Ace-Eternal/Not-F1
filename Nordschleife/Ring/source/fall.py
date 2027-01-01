"""Robust survey profile fits in transverse coordinates.

The DGM supplies a prior for outlier rejection. Individual graded returns
and deck-height returns are fitted to local tangent planes. Near the end
of each kilometre tile the search still crosses the original tile edge.
"""
from pathlib import Path
import os,sys
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d, median_filter, map_coordinates
from scipy.interpolate import PchipInterpolator
from route import origin,work,root,ka,ka0,ka1,guide,guide_fn,track_length,q0,step,perframe,stories,smooth,raster,to_q
from strips import strip
import time

# Positions across the road relative to the two longitudinal paint stripes.
knots=np.linspace(0.,1.,37)
def interp(q,source):
    u=np.asarray(q)/step
    lo=np.floor(u).astype(int)
    f=u-lo
    return source[lo%len(source)]*(1-f)+source[(lo+1)%len(source)]*f

def base_profile(l,r):
    t,n=perframe(guide)
    d=l[:,None]+(r-l)[:,None]*knots
    xy=guide[:,None,:]+d[:,:,None]*n[:,None,:]
    h=raster(xy)
    # Keep the deck separate from the gullies and traversing roads in DGM1.
    valid=np.isfinite(h).all(axis=1)
    deck=np.zeros(len(q0),bool)
    for item in stories:
        if item['bridge']:
            a,b=to_q([item['begin'],item['end']])
            deck|=(q0>a-8)&(q0<b+8)
    valid&=~deck
    if not np.all(valid):
        h[~valid]=PchipInterpolator(q0[valid],h[valid],axis=0)(q0[~valid])
    # Do not let a vertical retaining wall leak into the fallback surface.
    avg=np.median(h[:,9:-9],axis=1)
    bank=np.median(h[:,23:28]-h[:,9:14],axis=1)/14
    box=np.arange(h.shape[1])-len(knots)//2
    slope=avg[:,None]+np.clip(bank[:,None],-.066,.066)*box[None]
    clean=(np.abs(h-slope)<.30)|((q0>=16940)&(q0<=17050))[:,None]
    h=np.where(clean,h,slope)
    h=gaussian_filter1d(smooth(h,1.45),.86,axis=1,mode='nearest')
    return h,deck

def retained(l,r,base,deck,hold=True):
    samples=[];valid=[]
    for src in sorted(strip.glob('lpolpg*rp.npz')):
        with np.load(src) as data:
            u=data['q'];d=data['d']
            idx=np.int32(np.round(u/step))%len(q0)
            left=interp(u,l);span=interp(u,r)-left
            rel=(d-left)/span
            keep=(rel>0)&(rel<1)
            cap=deck[idx]
            cl=data['cls']
            keep&=(cl==2)|(cap&(cl==20))
            q,dd,z,c=u[keep],d[keep],data['z'][keep],cl[keep]
            guess=map_coordinates(base,np.array([q/step,rel[keep]*36]),order=1,mode='nearest')
            # Tolerance only for finding the upper level over a crossing.
            little=(q>16942.)&(q<17043.)
            near=np.abs(z-guess)<np.where(cap[keep],1.95,np.where(little,.72,.375))
            # Reliable ground observations outside the known decks.
            inside=(c==2)&(rel[keep]>.065)&(rel[keep]<.935)
            test=np.random.default_rng(12183+int(src.stem.split('_')[2])*10000+int(src.stem.split('_')[3])).integers(0,13,len(q))==0
            pts=np.column_stack((q,dd,z))
            if hold:valid.append(pts[test&near&inside])
            samples.append(pts[near&(~test if hold else True)])
    if not samples:return np.zeros((0,3),'f'),np.zeros((0,3),'f')
    train=np.vstack(samples)
    train=train[np.argsort(train[:,0],kind='stable')]
    # Extend by an adjacent kilometre fragment on either side of q=0.
    prior=train[train[:,0]>track_length-10].copy();prior[:,0]-=track_length
    post=train[train[:,0]<10].copy();post[:,0]+=track_length
    return np.vstack([prior,train,post]),np.vstack(valid) if valid else np.empty((0,3))

def fit(l,r,hold=True):
    start=time.monotonic()
    h,deck=base_profile(l,r)
    pts,test=retained(l,r,h,deck,hold)
    print('Training / evaluation observations',len(pts),len(test),flush=True)
    # Local metric least squares with reweighting after the first residual.
    dense=h.copy()
    support=np.zeros_like(h)
    if len(pts):
        for i in range(0,len(q0),112):
            t=slice(i,min(i+112,len(q0)))
            x=q0[t]
            j,k=np.searchsorted(pts[:,0],[x[0]-6,x[-1]+6])
            if k-j<38:continue
            p=pts[j:k].astype('d')
            little=x[0]<17080 and x[-1]>16920
            us,vs=(.61,.218) if little else (.84,.318)
            scaling=np.array([1/us,1/vs])
            tree=cKDTree(p[:,:2]*scaling)
            dx=l[t,None]+knots*(r-l)[t,None]
            centers=np.stack(np.broadcast_arrays(x[:,None],dx),axis=2).reshape(-1,2)
            radius,idx=tree.query(centers*scaling,k=min(92,len(p)),workers=3)
            near=p[idx]
            du,dv=np.moveaxis(near[:,:,:2]-centers[:,None,:],2,0)
            z=near[:,:,2]-h[t].reshape(-1,1)
            weight=np.exp(-.5*np.minimum(radius,20)**2)
            # The lateral quadratic estimates the crown without flattening
            # the turn banking. A small penalty prevents edge extrapolation.
            X=np.stack((np.ones_like(du),du,dv,dv*dv),axis=-1)
            penalty=np.diag([1e-6,1e-4,.0017,.035])
            def solve(w):
                XT=X.transpose(0,2,1)*w[:,None,:]
                return np.linalg.solve(XT@X+penalty,XT@z[:,:,None])
            first=solve(weight)
            residual=(X@first)[:,:,0]-z
            w=weight/(1.+(residual/.051)**2)
            correction=solve(w)[:,0,0]
            n=w.sum(axis=1)
            support[t]=n.reshape(h[t].shape)
            blend=np.clip((n-1.75)/4.,0.,1.)
            dense[t]+=np.clip(correction*blend,-2.,2.).reshape(h[t].shape)
            if i%4480==0:print(round(i*step),round(time.monotonic()-start,1),'s elapsed',flush=True)
    # Discard short isolated spikes. The surface still follows broad crowns,
    # depressions and changes in slope in the actual survey.
    mid=median_filter(dense,(7,1),mode="wrap")
    dense=mid+np.clip(dense-mid,-.016,.016)
    narrow=(q0>16941)&(q0<17043)
    blend=smooth(narrow.astype(float),4)[:,None]
    h1=gaussian_filter1d(smooth(dense,1.31),.8,axis=1,mode='nearest')
    h2=gaussian_filter1d(smooth(dense,.62),.41,axis=1,mode='nearest')
    result=blend*h2+(1-blend)*h1
    return result,support,test,deck
