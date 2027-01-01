"""Recover curb and verge cross-sections outside the two longitudinal lines.

Heights are expressed as a rise above a local extension of the *paved* cross
slope. This removes the steep longitudinal grade before binning points. All
calculations remain in the measured UTM metre frame. Ground returns inside
white lines are reserved for the road fit; a disjoint exterior sample is
retained to check the fitted shoulders.
"""
import numpy as np
from scipy.ndimage import gaussian_filter,map_coordinates
from route import q0,step,ka0,ka1
from fall import interp
from strips import strip

spacing=.05
offset=np.arange(0,1.36,spacing)

def planes(h,l,r,sign):
    edge=-1 if sign>0 else 0
    a=h[:,edge-2*sign]
    b=h[:,edge-6*sign]
    span=(r-l)/36.
    grade=np.clip((a-b)/(4*span),-.205,.205)
    return a-2*grade*span,grade

def select(l,r,h,deck):
    out={-1:[],1:[]}
    check=[]
    for path in sorted(strip.glob('lpolpg*rp.npz')):
        with np.load(path) as src:
            u=src['q']
            d=src['d']
            z=src['z']
            cl=src['cls']
        east,north=map(int,path.stem.split('_')[2:4])
        rng=np.random.default_rng(307+east*10000+north)
        for sign,edge in [(-1,l),(1,r)]:
            margin=sign*(d-interp(u,edge))
            near=(margin>=0)&(margin<1.38)
            j=np.int32(np.round(u[near]/step))%len(q0)
            c=cl[near]
            base,grade=planes(h,l,r,sign)
            q=u[near];w=margin[near]
            residual=z[near]-interp(q,base)-w*interp(q,grade)
            road=((c==2)|(deck[j]&(c==20)))&(residual>-.235)&(residual<.36)
            take=road&(rng.integers(13,size=len(q))==0)
            pts=np.column_stack((q,w,residual))
            out[sign].append(pts[road&~take])
            take&=(c==2)&(w>.10)&(w<.96)&((q<ka0)|(q>ka1))
            check.append(np.column_stack((q[take],d[near][take],z[near][take],w[take])))
    return {s:np.vstack(rows) if rows else np.empty((0,3)) for s,rows in out.items()},np.vstack(check) if check else np.empty((0,4))

def reconstruct(pts):
    q,w,dz=pts.T
    shape=(len(q0),len(offset))
    def filt(a):
        return gaussian_filter(a,(1.35/step,.115/spacing),mode=('wrap','nearest'))
    idx=np.int32(np.round(q/step))%shape[0],np.int32(np.round(w/spacing)).clip(0,shape[1]-1)
    def estimate(weights):
        amount=np.zeros(shape,'f')
        impulse=np.zeros_like(amount)
        np.add.at(amount,idx,weights)
        np.add.at(impulse,idx,weights*dz)
        n=filt(amount)
        return filt(impulse)/np.maximum(n,.0001),n
    mean,n=estimate(np.ones_like(dz))
    for i in range(2):
        resid=dz-mean[idx]
        robust=1./(1.+(resid/.062)**2)
        mean,n=estimate(robust)
    # Preserve the low outside edge and high ridge while avoiding local
    # spikes from dirt, raised kerbstones and unclassified drain hardware.
    return mean.clip(-.165,.245),n

def fit_shoulders(l,r,h,deck):
    patches,sample=select(l,r,h,deck)
    out={'side_test':sample}
    for sign,letter in [(-1,'L'),(1,'R')]:
        delta,support=reconstruct(patches[sign])
        out['lip'+letter]=delta
        out['count'+letter]=support
        print('Verge',letter,len(patches[sign]),'usable observations',round(float(np.mean(support[:,5:18]>.06))*100,2),'% local support',flush=True)
    return out

def emboss(z,q,d,l,r,sign,h,survey,curbs,apron,edge):
    letter='L' if sign<0 else 'R'
    cols=slice(0,13) if sign<0 else slice(110,None)
    w=(d[:,cols]-edge[:,None])*sign
    coord=np.array(np.broadcast_arrays(q[:,None]/step,np.clip(w/spacing,0,len(offset)-1)))
    residual=map_coordinates(survey['lip'+letter],coord,order=1,mode='grid-wrap')
    n=map_coordinates(survey['count'+letter],coord,order=1,mode='grid-wrap')
    base,slope=planes(h,l,r,sign)
    ref=interp(q,base)[:,None]+w*interp(q,slope)[:,None]
    def fade(a,b,x):
        t=np.clip((x-a)/(b-a),0.,1.)
        return t*t*(3.-2.*t)
    confidence=fade(.032,.145,n)
    # The fall-back inside data gaps is fitted to the median sampled lip.
    fallback=.119*fade(.015,.55,w)*curbs[:,None]-.010*fade(.55,1.1,w)
    rise=residual*confidence+fallback*(1.-confidence)
    blend=fade(.0,.21,w)*(1.-apron[:,None])
    z[:,cols]+=(ref+rise-z[:,cols])*blend
