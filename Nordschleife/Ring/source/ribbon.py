"""Assemble the open survey layers into one continuous, closed road mesh."""
import sys,json,time,math
import numpy as np
from scipy.interpolate import CubicSpline,PchipInterpolator
from scipy.ndimage import gaussian_filter1d,median_filter,map_coordinates
from route import work,raw,kar,root,ka0,ka1,kcenter,kright,ka,track_length,km,guide_fn,spline,q0,step,to_q,stories,grid_offsets,style_sheet,fit_ends,curve,station,smooth,origin
from fall import fit,interp
from edges import measure,stats
from shoulders import fit_shoulders,emboss

# Working station on the rectified image ribbon (not distance on a straight).
# The start/finish stripe runs across T13, near UTM 354171,5578201.
line_q=track_length-54.625
mini=np.array([16959.66,16963.31,16966.42,16969.80,16973.38,16976.74,16980.47,16984.04,
               16987.62,16991.03,16994.38,16997.88,17000.84,17004.57,17007.91,17011.23,
               17014.54,17019.37,17023.49])
# Independent inner and outer edges traced on the 2023 DOP20 strip. The last
# apron is two narrower casts. Full width still describes the road profile.
mini_control=np.array([
    [16923,-1.63,1.45],[16936,-2.6,.6],[16947,-3.75,-.65],[16952,-4.23,-1.25],
    [16958,-4.55,-1.79],[16960,-4.71,-1.93],[16963,-4.9,-1.97],[16968,-5.09,-1.76],
    [16972,-5.03,-1.59],[16976,-4.87,-1.38],[16980,-4.53,-1.12],
    [16984,-4.17,-.71],[16988,-3.82,-.23],[16992,-3.4,.17],[16996,-3.23,.36],
    [17000,-3.09,.50],[17004,-2.99,.61],[17008,-2.92,.69],[17013,-2.82,.69],
    [17017,-2.86,.38],[17022,-2.91,.28],[17028,-2.89,.3],[17043,-2.35,.78],[17067,-1.51,1.53]])
def add_stations(spacing=1.03,survey=None):
    stops=np.empty(0)
    if survey is not None:
        stops=np.unique(np.concatenate([survey['q'][1:][np.diff(survey[k])!=0]-.25
                                         for k in ['kerbL','kerbR','redL','redR']]))
    def span(lo,hi):
        # Align the face material boundary with the colour transitions
        # recovered from imagery. Retain full resolution between markers.
        key=stops[(stops>lo+.21)&(stops<hi-.21)]
        ends=np.r_[lo,key,hi]
        a=np.repeat(ends[:-1],count:=np.maximum(1,np.rint(np.diff(ends)/spacing).astype(int)))
        pos=np.arange(len(a))-np.repeat(np.cumsum(count)-count,count)
        return a+pos*np.repeat(np.diff(ends)/count,count)
    def interval(lo,hi,size):
        return np.linspace(lo,hi,int((hi-lo)/size+.5),endpoint=False)
    mid=ka0+(ka['s']-10.)/506.*(ka1-ka0)
    # Short rows support the recessed joints on both concrete patches.
    dense=interval(16932,17048,.251)
    near=abs(dense[:,None]-mini).min(axis=1)
    extras=(mini[:,None]+np.array([-.092,-.042,-.009,.009,.042,.092])).ravel()
    little=np.sort(np.r_[dense[near>.121],extras])
    a=span(0,ka0)
    kblock=slice(len(a),len(a)+len(mid))
    q=np.r_[a,mid,span(ka1,16932)[1:],little,span(17048,line_q),
            span(line_q,track_length),track_length]
    assert np.min(np.diff(q))>.012
    return q,kblock

def ease(a,b,v):
    x=np.clip((v-a)/(b-a),0.,1.)
    return x*x*(3-2*x)
def band(a,b,v,span):
    return ease(a-span,a,v)*ease(b+span,b,v)

def edges_and_prior(survey):
    def convert(name):
        return np.interp(q0,survey['q'],survey[name],period=track_length)
    l=convert('left')
    r=convert('right')
    # The top of the concrete wall at T13 is often stronger than the
    # narrow white stripe immediately inside it. Use the inboard paint.
    rel=(q0+800)%track_length-800
    t=band(-178,80,rel,6)
    rail=np.interp(rel,[-184,-172,-152,-132,-118,-102,-91,-82,-62,-44,-23,-7,12,23,36,53,68,82],
                   [3.9,3.36,3.78,3.62,3.51,3.44,3.22,3.37,3.67,3.59,3.51,3.63,4.01,4.09,4.06,3.76,3.45,3.69])
    r=r*(1-.88*t)+.88*rail*t
    # Enforce only the permissible range of the main carriageway; preserve
    # abrupt changes of shoulder material in the actual survey.
    mid=.5*(l+r)
    w=np.clip(r-l,6.7,15.4)
    return smooth(mid-.5*w,.8),smooth(mid+.5*w,.8)

def sample_surface(q,d,l,r,ref):
    # The support points cover the roadway proper. The shaped painted
    # shoulder extends from the measured boundary in a separate pass.
    u=q/step
    v=(d-l[:,None])/(r-l)[:,None]*36.
    arr=map_coordinates(ref,[np.broadcast_to(u[:,None],d.shape),np.clip(v,0,36)],
                        order=1,mode='grid-wrap')
    b=(ref[:,3]-ref[:,0])/3
    e=(ref[:,-1]-ref[:,-4])/4
    arr+=np.minimum(v,0.)*interp(q,b)[:,None].clip(-.048,.052)
    arr+=np.maximum(v-36.,0.)*interp(q,e)[:,None].clip(-.052,.048)
    return arr

def curb_profile(z,q,d,l,r,survey,style,baseL,baseR,h):
    mid=(q[:-1]+q[1:])*.5
    # At the entrance the GP spur has asphalt on the left and the
    # pit-lane retaining wall meets the pavement on the right.
    for sign,edge,letter in [(-1,l,'L'),(1,r,'R')]:
        shape=survey['kerb'+letter].astype(float)
        iscurb=np.interp(mid,survey['q'],shape,period=track_length)>.5
        red=survey['red'+letter]
        pigment=np.interp(mid,survey['q'],red,period=track_length)
        left=sign<0
        apron=band(-90,43,(q+300)%track_length-300,3) if left else band(-186,91,(q+300)%track_length-300,5)
        # A rounded, low rolled profile at the inside leading edge with
        # the steeper lateral fall towards the grass.
        taper=smooth(shape,1.18)
        curbs=np.interp(q,survey['q'],taper,period=track_length)*(1-apron)
        if 'lip'+letter in survey:
            emboss(z,q,d,baseL,baseR,sign,h,survey,curbs,apron,edge)
        else:
            outside=sign*(d-edge[:,None])
            z+=curbs[:,None]*(ease(.083,.37,outside)*ease(.97,.64,outside)*
                           (.058+.007*np.sin(.069*q[:,None])+.006*np.cos(.185*q[:,None])))
            z-=(1.-apron[:,None])*.017*ease(.60,1.1,outside)
        gutter=slice(2,12) if left else slice(111,120)
        turf=slice(0,2) if left else slice(120,122)
        style[:,gutter,3]=3
        style[:,turf,3]=6
        iscurb&=apron[:-1]<.25
        style[iscurb,gutter,3]=2
        white=iscurb&(pigment<.5)
        style[white,gutter,:3]=[182,181,175]
        style[iscurb&~white,gutter,:3]=[162,17,13]
        paved=apron[:-1]>.25
        for block in [gutter,turf]:
            style[paved,block,:3]=98;style[paved,block,3]=0
        # Trace the laterally extended paint flag to adjacent lip facets.
        print(letter,'curb m',round(np.diff(q)[iscurb].sum(),1), 'red m',round(np.diff(q)[iscurb&~white].sum(),1))

def small_surface(z,q,d,style,ci,co):
    u=(q[:-1]+q[1:])*.5
    on=(u>=mini[0])&(u<mini[-1])
    changed=np.searchsorted(mini,u)-1
    # Slight variations in concrete tone follow the observed slabs.
    rng=np.random.default_rng(45221)
    tones=np.int32(rng.uniform(.891,1.108,len(mini))*110.)
    gap=abs(u[:,None]-mini).min(axis=1)<.010
    for last,sel in [(54,on&(u<mini[-3])),(38,on&(u>=mini[-3]))]:
        style[sel,22:last,3]=1
        style[sel,22:last,:3]=tones[changed[sel],None,None]
        style[sel&gap,22:last,3]=4
    # The gap is physically recessed in both the visual and contact mesh.
    for j in mini:
        rows=abs(q-j)<.01
        high=38 if j>mini[-3]+.1 else 54
        z[rows,22:high+1]-=.004*np.r_[.12,np.ones(high-23),.12][None,:]
    # The edge line remains uninterrupted through the bowl.
    return on

def make(survey,h,save):
    left,right=edges_and_prior(survey)
    q,kblock=add_stations(survey=survey)
    xy,norm=curve(q,kblock)
    l,r=interp(q,left),interp(q,right)
    for a,prior,key in [(l,left,'left'),(r,right,'right')]:
        fit_ends(a,q,kblock,lambda u:interp(u,prior),ka[key],42)
    ci=l+(r-l)*.25
    co=l+(r-l)*.57
    m=band(mini_control[0,0],mini_control[-1,0],q,18)
    sx=PchipInterpolator(mini_control[:,0],mini_control[:,1:],axis=0)(np.clip(q,mini_control[0,0],mini_control[-1,0]))
    ci=ci*(1-m)+sx[:,0]*m
    co=co*(1-m)+sx[:,1]*m
    ci=np.maximum(ci,l+.38)
    ci[kblock]=ka['ci'];co[kblock]=ka['co']
    outR=1.08-.9*band(-181,85,(q+300)%track_length-300,4)
    d=grid_offsets(l,r,ci,co,1.08,outR)
    if 'paintOffsetL' in survey:
        # Keep the kerb inside the surveyed apron. The face indices are
        # shared by the contact mesh and both displays.
        for side in [-1,1]:
            label='L' if side<0 else 'R'
            color=np.interp(q,survey['q'],survey['paintOffset'+label],period=track_length)
            extent=np.clip(.68+.78*(color-.3),.48,.92)
            t=np.interp(q,survey['q'],smooth(survey['kerb'+label].astype(float),2.),period=track_length)
            if side<0:
                target=l-extent
                d[:,2]+=t*(target-d[:,2])
                d[:,1]=.5*(d[:,0]+d[:,2])
                d[:,3:9]=np.linspace(d[:,2],d[:,9],8,axis=1)[:,1:-1]
            else:
                target=r+np.minimum(outR*.9,extent)
                d[:,120]+=t*(target-d[:,120])
                d[:,121]=.5*(d[:,120]+d[:,122])
                d[:,114:120]=np.linspace(d[:,113],d[:,120],8,axis=1)[:,1:-1]
    d[kblock]=ka['d']
    z=sample_surface(q,d,l,r,h)
    style=style_sheet(len(q),kblock)
    curb_profile(z,q,d,l,r,survey,style,left,right,h)
    small_surface(z,q,d,style,ci,co)
    # Restore the previously accepted grab and the texture/curb assignments
    # verbatim at every original station. Match at fixed lateral coordinates.
    old=ka['v'][:,:,2]
    copy=z.copy()
    for idx,sgn,ks in [(kblock.start,-1,0),(kblock.stop-1,1,-1)]:
        end=q[idx]
        sel=(sgn*(q-end)>0)&(sgn*(q-end)<40.)
        da=d[sel]
        t=np.abs(q[sel,None]-end)/40.
        target=np.interp(da,ka['d'][ks],old[ks])
        start=np.interp(da,d[idx],copy[idx])
        z[sel]+=((1.-t)**2*(1.+2.*t))*(target-start)
    v=np.dstack((xy[:,None,:]+norm[:,None,:]*d[:,:,None],z))
    v[kblock]=ka['v']
    style[kblock.start:kblock.stop-1]=style_sheet(len(q),kblock)[kblock.start:kblock.stop-1]
    ks=np.full(len(q),-1.,'d')
    ks[kblock]=ka['s']
    v[-1]=v[0];d[-1]=d[0]
    # Position the start/finish datum on the transverse T13 line. Reindex
    # the geometry instead of stretching the measured x/y/z coordinates.
    a=np.searchsorted(q,line_q)
    ident=np.concatenate((np.arange(a,len(q)-1),np.arange(a+1)))
    def rotate(x):return x[ident]
    ordered_q=q[ident]
    ns=(ordered_q-line_q)%track_length;ns[-1]=track_length
    unroll=np.r_[np.arange(a,len(q)-1),np.arange(a)]
    data={k:rotate(value) for k,value in dict(v=v,d=d,left=l,right=r,ci=ci,co=co,ks=ks,q=q).items()}
    data['style']=style[unroll]
    # A survey coordinate, a measured 3D centre distance and the event's
    # official lap station are deliberately kept as three distinct quantities.
    center=(l+r)*.5
    height=np.array([np.interp(t,lat,hrow) for t,lat,hrow in zip(center,d,v[:,:,2])])
    reference=np.column_stack((xy+norm*center[:,None],height))
    ref=rotate(reference)
    metric=station(ref)
    s=metric/metric[-1]*track_length
    data.update(s=s,metric=metric,center=ref)
    data['joints']=np.interp(ka['joints'],ka['s'],s[(data['ks']>=0)])
    data['littleJoints']=np.interp((mini-line_q)%track_length,ns,s)
    data['scale']=np.array([metric[-1]/track_length])
    for name,t in data.items():
        assert np.all(np.isfinite(t)),name
    assert np.array_equal(data['v'][0],data['v'][-1])
    assert np.min(np.diff(data['d'],axis=1))>0
    assert np.min(np.diff(data['s']))>.003
    tang=v[1:,:,:2]-v[:-1,:,:2]
    travel=np.sum(tang*(norm[:-1,None,::-1]*[-1,1]),axis=-1)
    print('section count',len(q),'min step',np.diff(s).min(), 'folded',np.sum(travel<=0),'worst signed step',travel.min())
    if np.any(travel<=0):
        print('Potential folds q',np.unique(q[:-1][np.any(travel<=0,axis=1)])[:18])
    print('metric',round(metric[-1],3),'elevation',ref[:,2].min()+480,ref[:,2].max()+480,
          'K stations',data['joints'][[0,-1]],'little',data['littleJoints'][[0,-1]])
    dst=work/save
    tmp=work/(save+'.part.npz')
    np.savez(tmp,**data)
    tmp.replace(dst)
    return data

if __name__=='__main__':
    draft='--draft' in sys.argv
    will_fit='--reuse' not in sys.argv
    if will_fit:
        survey=measure(not '--aerial-only' in sys.argv,True)
        stats(survey)
        np.savez(work/'edges.npz',**survey)
        if not draft:
            assert survey['coverage'].all()
            assert len(list((work/'strips').glob('lpolpg*rp.npz')))==21
        l,r=edges_and_prior(survey)
        h,n,test,deck=fit(l,r)
        patches=fit_shoulders(l,r,h,deck)
        survey.update(patches)
        np.savez(work/'crossfalls.npz',h=h,support=n,test=test,deck=deck,**patches)
    else:
        survey=dict(np.load(work/'edges.npz'))
        cross=dict(np.load(work/'crossfalls.npz'))
        survey.update(cross)
        h=cross['h']
    make(survey,h,'aerial.npz' if draft else 'ribbon.npz')
