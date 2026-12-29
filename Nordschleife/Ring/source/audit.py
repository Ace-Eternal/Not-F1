"""Check sealed survey geometry, wheel-height agreement and acquisition limits.

Interior and shoulder samples are independent of their respective local
height fits. They are *not* a second flight or a survey of positional truth.
"""
import argparse,json,os
from pathlib import Path
import numpy as np
from scipy.ndimage import label
from route import origin,ka0,ka1,ka,km,root,work,step,q0,guide_fn,unit,track_length as L
from sectors import sections
from strips import strip

def summary(a):
    if not len(a):return {'count':0}
    values=np.percentile(abs(a),[50,90,95,99,100])
    return dict(count=len(a),bias_mm=float(a.mean()*1000),**dict(zip(('median_mm','p90_mm','p95_mm','p99_mm','max_mm'),(values*1000).tolist())))

def interpolate(road,points):
    # Project the withheld returns into the actual mesh instead of assuming
    # that interpolating an OSM offset gives the final 3D road elevation.
    q,d,z=points[:,:3].T
    xy=guide_fn(q)+d[:,None]*unit(guide_fn(q,1))[:,::-1]*[1,-1]
    u=(road['q']-road['q'][0])%L;u[-1]=L
    raw=(q-road['q'][0])%L
    t=np.interp(raw,u,np.arange(len(u)))
    v=road['v']
    off=road['d']
    radial=(v[:,-1,:2]-v[:,0,:2])/(off[:,-1]-off[:,0])[:,None]
    mid=v[:,0,:2]-radial*off[:,0,None]
    for _ in range(6):
        t=t%(len(u)-1)
        i=np.int32(t);j=i+1;f=(t-i)[:,None]
        base=mid[i]+f*(mid[j]-mid[i])
        right=radial[i]+f*(radial[j]-radial[i])
        normal=right[:,::-1]*[-1,1]
        h=((xy-base)*right).sum(1)/(right*right).sum(1)
        error=((xy-base)*normal).sum(1)
        tangent=mid[j]-mid[i]+h[:,None]*(radial[j]-radial[i])
        t+=np.clip(error/np.maximum(.001,(tangent*normal).sum(1)),-1.,1.)
    if len(points) and np.max(abs(error))>.01:
        raise ValueError('return projection failed')
    a=np.zeros_like(i)
    b=np.full_like(i,off.shape[1]-1)
    def column(x,c):return x[i,c]*(1-f[:,0])+x[j,c]*f[:,0]
    for _ in range(7):
        m=(a+b)//2
        high=column(off,m)>h
        b=np.where(high,m,b)
        a=np.where(high,a,m)
    low=column(off,a);high=column(off,b)
    w=np.clip((h-low)/np.maximum(.00001,high-low),0.,1.)
    val=column(v[:,:,2],a)*(1.-w)+column(v[:,:,2],b)*w
    s=road['s'][i]*(1.-f[:,0])+road['s'][j]*f[:,0]
    return val-z,s,(h>=column(off,0))&(h<=column(off,off.shape[1]-1))

def check(roadfile,crossfile,edgefile):
    road=dict(np.load(roadfile))
    cross=dict(np.load(crossfile));edges=np.load(edgefile)
    s=road['s'];q=road['q'];d=road['d'];v=road['v'];ks=road['ks']
    ca=road['center'];metric=road['metric'];left=road['left'];right=road['right']
    assert s[0]==0 and s[-1]==L and np.all(np.diff(s)>0)
    assert np.all(np.diff(d,axis=1)>0)
    assert not np.any(~np.isfinite(v))
    assert np.array_equal(v[0],v[-1])
    assert np.array_equal(v[ks>=0],ka['v']) and np.array_equal(ks[ks>=0],ka['s'])
    faces=road['style'][(ks[:-1]>=0)&(ks[1:]>=0)]
    assert np.array_equal(faces[...,3],km['material'])
    assert np.array_equal(faces[...,:3],np.uint8(np.clip(km['tint']*110,0,255)))
    # Require both triangles in every rendered quad to face up in the
    # horizontal projection, including the shortest slab-joint intervals.
    def cross2(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
    a,b,c,e=v[:-1,:-1,:2],v[:-1,1:,:2],v[1:,:-1,:2],v[1:,1:,:2]
    faces=np.stack([cross2(b-a,c-a),cross2(c-e,b-e)])
    folds=int((faces<=0).sum())
    assert folds==0,folds
    def z_at(h):
        return np.array([np.interp(t,y,z) for t,y,z in zip(h,d,v[:,:,2])])
    middle=(left+right)/2
    x=np.arange(0,L,1.)
    def station(vals):return np.interp(x,s,vals)
    height=station(ca[:,2])+origin[2]
    width=station(right-left)
    level=(np.roll(height,-5)-np.roll(height,5))/10.
    grade=np.degrees(np.arctan2(z_at(middle+1)-z_at(middle-1),2))
    slope=station(grade)
    def bowl(key):
        j=road[key];a=(s>j[0]+3)&(s<j[-1]-4)
        h=(road['ci']+road['co'])/2
        z=np.degrees(np.arctan2(z_at(h+.8)-z_at(h-.8),1.6))
        return dict(joint_lines=len(j),intervals=len(j)-1,start_m=float(j[0]),end_m=float(j[-1]),
                    max_1p6m_banking_deg=float(abs(z[a]).max()),median_1p6m_banking_deg=float(np.median(abs(z[a]))))
    test=cross['test']
    # Omit the reused sector and the transitions into it from independent
    # assessment. The pre-existing pavement had its own withholding protocol.
    def subset(points):
        u=points[:,0];return points[(u<ka0-70)|(u>ka1+70)]
    test=subset(test)
    err,at,inside=interpolate(road,test)
    deck=cross['deck'][(np.rint(test[:,0]/step).astype(int))%len(q0)]
    lip=subset(cross['side_test'])
    out,pos,keep=interpolate(road,lip)
    stripe_id=(np.floor(lip[:,0]/step).astype(int))%len(q0)
    paint=np.where(lip[:,1]>0,edges['kerbR'][stripe_id],edges['kerbL'][stripe_id])
    names=sections(road)
    med=[50,90,95,99]
    per_sector=[]
    for st,en in zip(names,names[1:]+[{'s':L}]):
        slc=(x>=st['s'])&(x<en['s'])
        samples=inside&(at>=st['s'])&(at<en['s'])
        per_sector.append({'name':st['name'],'begin_m':st['s'],'end_m':en['s'],'width_p05_p50_p95_m':np.percentile(width[slc],[5,50,95]).tolist(),'high_m':float(max(height[slc])),'low_m':float(min(height[slc])),'check':summary(err[samples])})
    obs,cnt=np.unique(np.floor(at[inside]/10).astype(int),return_counts=True)
    c=cross['support'][:,3:-3]
    original=(q0>=ka0)&(q0<=ka1)
    active=(~original)&~cross['deck']
    supported=np.median(c,axis=1)>4.
    gaps,count=label(active&~supported)
    blocks=sorted([float(v*step) for v in np.bincount(gaps)[1:]],reverse=True)
    ref=road['center'][0]+origin
    report={
      'file':roadfile.name,'LAZ_tiles':len(list(strip.glob('lpolpg*rp.npz'))),
      'orthophoto_strips':len(list(strip.glob('dop*rp*.npz'))),'orthophoto_coverage':float(np.mean(edges['coverage'])),
      'timing_m':L,'reference_3d_m':float(metric[-1]),'timing_factor':float(L/metric[-1]),
      't13_xyz_utm32':ref.tolist(),'height_range_m':[float(min(height)),float(max(height))],
      'height_difference_m':float(np.ptp(height)),'grade_10m_percent':[float(level.min()*100),float(level.max()*100)],
      'width_p0_p05_p50_p95_p100_m':np.percentile(width,[0,5,50,95,100]).tolist(),
      'stations':len(s),'vertices':int(v.size/3),'quads':int(np.prod(road['style'].shape[:2])),
      'karussell_exact_vertices':int(ka['v'].size/3),'karussell_exact_faces':int(km['material'].size),
      'karussell':bowl('joints'),'kleines_karussell':bowl('littleJoints'),
      'kerb_m':[float(np.diff(s)[np.any(road['style'][:,j,3]==2,axis=1)].sum()) for j in [slice(0,12),slice(111,None)]],
      'closure_error_m':float(np.linalg.norm(v[0]-v[-1],axis=1).max()),'folded_triangles':folds,
      'training_support_ratio_nonbridge_nonKarussell':float(np.mean(supported[active])),
      'sparse_intervals_m':blocks[:12],'assessed_10m_bins':len(obs),
      'check_pavement':summary(err[inside]),'check_bridge_cls2_only':summary(err[inside&deck]),
      'check_unpainted_margin':summary(out[keep&~paint]),'check_painted_kerbs':summary(out[keep&paint]),'sectors':per_sector,
    }
    for name,mask,y,loc in [('paved',inside,err,at),('kerb',keep&paint,out,pos)]:
        if mask.sum():
            j=np.argsort(abs(y)*mask)[-9:]
            print(name,'largest (m, cm)',np.round(np.stack([loc[j],y[j]*100],1),1).tolist(),flush=True)
    print('grade',report['grade_10m_percent'],'at',np.argmin(level),np.argmax(level),'bank',slope.min(),slope.max())
    print('pavement, curb',report['check_pavement'],report['check_painted_kerbs'])
    return report

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--road',type=Path,default=work/'ribbon.npz')
    cli.add_argument('--cross',type=Path,default=work/'crossfalls.npz')
    cli.add_argument('--edges',type=Path,default=work/'edges.npz')
    cli.add_argument('--out',type=Path,default=root/'checks/survey.json')
    a=cli.parse_args()
    report=check(a.road,a.cross,a.edges)
    a.out.parent.mkdir(exist_ok=True,parents=True)
    a.out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
