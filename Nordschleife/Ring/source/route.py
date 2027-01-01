"""Metric survey frame and the periodic Nordschleife station axis."""
from pathlib import Path
import numpy as np
import json,math
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d, map_coordinates
from pyproj import Transformer
from shapely import Point,LineString
import rasterio

root = Path(__file__).resolve().parents[1]
work = root/'work'
raw = work/'survey'
kar = root.parent/'Karussell'
origin = np.array([355000.,5580000.,480.])
ko = np.array([356783.2,5581925.4,555.])-origin
track_length=20832.
tr = Transformer.from_crs(4326,25832,always_xy=True)
geo = json.loads((root.parent/'research/line.geojson').read_text())
trace = np.array(tr.transform(*np.array(geo['geometry']['coordinates']).T)).T-origin[:2]
stories=json.loads((root/'source/manifests/segments.json').read_text())['ways']
line=LineString(trace)
length=line.length
step=.5
# The T13 transverse stripe is refined from the orthophoto in the survey pass.
start=12830.
def smooth(x,width,ds=step):
    return gaussian_filter1d(x,width/ds,axis=0,mode='wrap')
def unit(x):return x/np.maximum(1e-12,np.linalg.norm(x,axis=-1,keepdims=True))
def perframe(x):
    t=unit(np.roll(x,-1,axis=0)-np.roll(x,1,axis=0))
    return t,t[:,::-1]*[1,-1]
def station(p):return np.r_[0.,np.linalg.norm(np.diff(p,axis=0),axis=-1).cumsum()]
def spline(x,values,total):
    return CubicSpline(np.r_[x,total],np.vstack((values,values[0])) if values.ndim==2 else np.r_[values,values[0]],bc_type='periodic')
osm=CubicSpline(station(trace),trace,bc_type='periodic')
q0=np.arange(0,track_length,step)
q_osm=(start+q0/track_length*length)%length
def to_q(u):return ((np.asarray(u)-start)%length)*(track_length/length)
guide=smooth(osm(q_osm),2.5)
guide_fn=spline(q0,guide,track_length)
ka=dict(np.load(kar/'work/pavement.npz'))
km=dict(np.load(kar/'game/work/extracted.npz'))
ka['v']=km['road'].astype(float)[:,:,[0,2,1]]*[1,-1,1]+ko
kright=unit(ka['v'][:,-1,:2]-ka['v'][:,0,:2])
kcenter=ka['v'][:,0,:2]-kright*ka['d'][:,0,None]
kts=np.array([line.project(Point(p)) for p in kcenter[[0,-1]]])
ka0,ka1=to_q(kts)
def cutin(s):
    return (s>=ka0)&(s<=ka1)
def grids(spacing=1.18):
    a=np.linspace(0,ka0,int(ka0/spacing+.5),endpoint=False)
    b=np.linspace(ka1,track_length,int((track_length-ka1)/spacing+.5)+1)[1:]
    mid=ka0+(ka['s']-10.)/506.*(ka1-ka0)
    return np.r_[a,mid,b],slice(len(a),len(a)+len(mid))
def fit_ends(src,q,kblock,reference,ends,width,deriv=None):
    """Hermite offsets match external survey at both limits of the old strip."""
    for endpoint,sgn,j in [(ka0,-1,0),(ka1,1,-1)]:
        sel=(sgn*(q-endpoint)>0)&(sgn*(q-endpoint)<width)
        t=sgn*(q[sel]-endpoint)/width
        while t.ndim<src.ndim:t=t[...,None]
        delta=ends[j]-reference(endpoint)
        a=reference(endpoint+.25)
        b=reference(endpoint-.25)
        diff=0 if deriv is None else deriv[j]-(a-b)*2
        src[sel]+=(1-t)**2*((1+2*t)*delta+sgn*t*width*diff)
    src[kblock]=ends
    src[-1]=src[0]
def curve(q,kblock,basis=guide_fn):
    xy=basis(q)
    norms=unit(basis(q,1))[:,::-1]*[1,-1]
    kt=kright[:,::-1]*[-1,1]
    fit_ends(xy,q,kblock,basis,kcenter,65,kt)
    correction=unit(np.gradient(xy,q,axis=0))[:,::-1]*[1,-1]
    norms[cutin(q)]=kright
    for end in [ka0,ka1]:
        valid=(abs(q-end)<66)&~cutin(q)
        norms[valid]=correction[valid]
    norms[-1]=norms[0]
    return xy,norms
def raster(points,kind='dgm1'):
    x,y=(points+origin[:2]).reshape(-1,2).T
    idx=np.int32(x//1000)*10000+np.int32(y//1000)
    h=np.full(len(x),np.nan)
    for code in np.unique(idx):
        east,north=divmod(code,10000)
        here=idx==code
        file=next(raw.glob(f'{kind}_32_{east}_{north}_1_rp_*.tif'),None)
        if file is None:continue
        with rasterio.open(file) as r:
            data=r.read(1)
            uv=np.array([r.bounds.top-y[here]-.5,x[here]-r.bounds.left-.5])
            h[here]=map_coordinates(data,uv,order=1,mode='nearest')-origin[2]
    h[abs(h)>400]=np.nan
    return h.reshape(points.shape[:-1])
def grid_offsets(l,r,ci,co,outL=1.08,outR=1.08):
    anchors=np.column_stack((l-outL,l-.23,l-.076,l+.076,ci,co,r-.076,r+.076,r+np.minimum(.2,.66*np.asarray(outR)),r+outR))
    cols=[0,9,12,14,22,54,109,111,113,122]
    d=np.concatenate([np.linspace(u,v,b-a,axis=1,endpoint=False) for u,v,a,b in zip(anchors.T,anchors.T[1:],cols,cols[1:])]+[anchors[:,-1,None]],axis=1)
    return d
def base_heights():
    h=raster(guide)
    assert np.isfinite(h).all()
    for road in stories:
        if road['bridge']:
            a,b=to_q([road['begin'],road['end']]);h[(q0>a-5)&(q0<b+5)]=np.nan
    ok=np.isfinite(h)
    h=np.interp(q0,q0[ok],h[ok],period=track_length)
    return spline(q0,smooth(h,5),track_length)

def style_sheet(n,kblock):
    style=np.full((n-1,122,4),110,np.uint8)
    style[:,:,3]=0
    style[:,:8,3]=3;style[:,114:,3]=3
    style[:,[12,13,109,110],3]=5
    style[kblock.start:kblock.stop-1,:,:3]=np.clip(km['tint']*110,0,255).astype('u1')
    style[kblock.start:kblock.stop-1,:,3]=km['material']
    return style

def provisional():
    q,kblock=grids()
    xy,r=curve(q,kblock)
    l,rgt=np.zeros_like(q)-4.63,np.zeros_like(q)+4.63
    for arr,key in [(l,'left'),(rgt,'right')]:
        fit_ends(arr,q,kblock,lambda s:arr[0],ka[key],45)
    ci,co=l+1.3,l+4.35
    h=base_heights()
    z=h(q)
    kz=np.array([np.interp(0,d,v[:,2]) for d,v in zip(ka['d'],ka['v'])])
    fit_ends(z,q,kblock,h,kz,43)
    d=grid_offsets(l,rgt,ci,co)
    # Blend into the measured 506 m strip without a discontinuous camber.
    for arr,key in [(ci,'ci'),(co,'co'),(d,'d')]:arr[kblock]=ka[key]
    top=np.repeat(z[:,None],d.shape[1],axis=1)
    fit_ends(top,q,kblock,lambda st:np.full(123,np.interp(st,q,z)),ka['v'][:,:,2],27.)
    world=np.dstack((xy[:,None,:]+r[:,None,:]*d[:,:,None],top))
    world[kblock]=ka['v']
    style=style_sheet(len(q),kblock)
    joints=np.interp(ka['joints'],ka['s'],q[kblock])
    little=to_q(8918.)+np.linspace(-42,42,23)
    np.savez(work/'provisional.npz',s=q,q=q,v=world,d=d,left=l,right=rgt,ci=ci,co=co,joints=joints,littleJoints=little,style=style)
    print('Preliminary route',len(q),q[kblock][[0,-1]],joints[[0,-1]],'small',little[[0,-1]],'projected',length)
    print('closure, dz, width',np.abs(world[0]-world[-1]).max(),np.max(abs(np.diff(z))),np.ptp(d,axis=1).min())

if __name__=='__main__':provisional()
