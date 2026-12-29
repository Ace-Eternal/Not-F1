"""White stripe and curb interpretation from two independent surveys.
Estimates are constrained to smooth paths; ambiguous sectors are reviewed in
rectified coordinates. q is a *working* station, before the T13 registration.
"""
from pathlib import Path
import os,sys,numpy as np,cv2
from scipy.ndimage import gaussian_filter1d, gaussian_filter, median_filter, maximum_filter1d, minimum_filter1d
from scipy.interpolate import PchipInterpolator
from route import work,root,track_length,q0,ka0,ka1,ka,unit,smooth
from strips import dop,strip,sd_d
cv2.setNumThreads(3)
centers=q0+.25

def laser_intensity():
    shape=(len(q0),len(sd_d))
    value=np.zeros(shape,'f')
    weight=np.zeros(shape,'f')
    for file in sorted(strip.glob('lpolpg*rp.npz')):
        points=np.load(file)
        q,d,cls=points['q'],points['d'],points['cls']
        m=(cls==2)&(abs(d)<15)
        ids=(np.int32(q[m]*2)%len(q0),np.int32(d[m]*10+180))
        ir=points['intensity'][m].astype('f')
        np.add.at(value,ids,ir)
        np.add.at(weight,ids,1.)
    num=gaussian_filter(value,(1.45,1.12),mode=('wrap','nearest'))
    den=gaussian_filter(weight,(1.45,1.12),mode=('wrap','nearest'))
    return num/np.maximum(.01,den),den

def paired_lines(left,right):
    import ctypes,subprocess
    src=Path(__file__).with_name("edge_pair.cpp")
    lib=work/"edge_pair.so"
    if not lib.exists() or src.stat().st_mtime_ns>lib.stat().st_mtime_ns:
        tmp=lib.with_suffix(".tmp.so")
        subprocess.run([os.getenv("CXX","c++"),"-std=c++17","-fPIC","-shared","-O3",str(src),"-o",str(tmp)],check=True)
        tmp.replace(lib)
    engine=ctypes.CDLL(str(lib))
    run=engine.trace_both
    fptr=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS')
    run.argtypes=[ctypes.c_int,ctypes.c_int,fptr,fptr,fptr,np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')]
    run.restype=ctypes.c_int
    # Coarse section widths visible on the unrolled DOP. A weak prior guides
    # the path only under trees, gantries and painted access aprons. Each
    # alignment is estimated independently again at half-metre intervals.
    knots=np.array([
      [0,9.8],[98,10.0],[192,9.7],[282,8.1],[450,8.1],[620,7.6],[935,7.7],[1150,7.95],
      [1450,8.1],[1660,7.65],[2130,7.8],[2380,7.9],[3000,7.9],[3550,8.1],[3900,8.35],
      [4100,8.0],[4490,8.0],[4830,7.9],[5030,8.15],[5220,8.55],[5420,7.75],[5630,7.4],
      [6010,7.8],[6416,7.93],[6438,8.9],[6465,11.7],[6480,12.35],[6500,11.9],
      [6528,9.54],[6544,8.05],[6690,8.0],[6730,8.15],[6770,9.6],[6820,8.45],[6920,8.1],[7360,7.8],[7480,8.55],[7780,8.4],[7910,9.3],
      [8090,8.8],[8183,8.9],[8240,8.3],[8310,7.96],[8600,8.05],[8990,8.25],[9280,7.8],[9670,7.65],[10400,7.67],
      [11500,7.9],[11589,8.5],[11619,9.78],[11640,10.52],[11664,9.63],
      [11718,8.0],[11910,8.05],[11970,9.35],[11998,11.8],[12095,11.8],[12148,8.05],[12340,7.74],
      [13000,8.02],[13245,7.56],[13740,7.94],[14200,8.32],[14300,8.9],[14550,8.0],
      [14970,7.8],[15170,7.7],[15350,8.35],[15520,7.73],[16100,8.16],[16390,7.72],
      [16852,8.05],[16930,8.4],[16962,11.0],[16982,12.1],[17005,11.35],[17037,9.24],
      [17115,8.3],[17350,7.77],[17510,7.87],[17620,8.4],[17760,9.4],[17828,11.6],
      [19880,11.65],[19930,11.46],[19984,9.1],[20060,7.87],[20340,8.04],[20678,8.1],
      [20753,9.72],[20832,9.8]
    ])
    prior=np.interp(centers,*knots.T).astype('f')
    result=np.empty((2,len(left)),np.int32)
    code=run(*left.shape,np.ascontiguousarray(left,'f'),np.ascontiguousarray(right,'f'),prior,result)
    if code:raise ValueError(('edge pairing',code))
    return result

def lateral(a,distances):
    # a[:,0] is the centre, increasing to the outside.
    idx=np.int32(np.rint((distances-.05)*10)).clip(0,a.shape[1]-1)
    return a[np.arange(len(idx)),idx]

def analyse_side(pix,intens,count,side):
    sl=slice(179,29,-1) if side<0 else slice(180,330)
    rgb=np.ascontiguousarray(pix[:,sl],dtype='f')
    red,green,blue=rgb.transpose(2,0,1)
    value=.279*red+.587*green+.134*blue
    value=gaussian_filter(value,(1.15,.59),mode=('wrap','nearest'))
    limit=119
    d=np.float32(.05+.1*np.arange(limit))
    def out(img,k):return np.roll(img,-k,axis=1)
    def positive(a):return np.clip(a,0.,1.)
    # A stripe has a rising edge on its inboard side. Below a red-and-
    # white curb there may be a second bright strip further out.
    bright=value
    inner=(out(bright,-3)+out(bright,-6)+out(bright,-9))/3
    outer=(out(bright,3)+out(bright,5)+out(bright,8))/3
    noise=gaussian_filter(abs(bright-out(bright,3)),(2.,3.))
    rise=(bright-inner)/np.maximum(18.,.35*inner+noise*1.3)
    crest=(bright-.5*(inner+outer))/np.maximum(11.,.16*bright+.7*noise)
    a=positive((rise-.018)*1.08)
    c=positive(crest-.02)
    line=a*.88+c*.59
    access=positive(1.-gaussian_filter(abs(red-blue),(2.,2.3))/34.)
    neutral=out(access,-7)
    line*=.56+.44*neutral
    color=positive((red-green-8.)/28)*positive((red-blue-6.)/24.)
    masonry=gaussian_filter(color,(6.,1.65))
    line+=np.minimum(.40,out(masonry,4)*.8)
    # A change from gray asphalt to turf/gravel is evidence in shade.
    outside=positive(out(green-blue,6)/22.)
    line+=.17*outside*neutral
    line-=.27*positive(out(masonry,-5)*2.7)
    if intens is not None:
        ir=intens[:,sl];density=count[:,sl]
        low=(out(ir,-5)+out(ir,-9))*.5
        high=(out(ir,5)+out(ir,8))*.5
        gain=positive((ir-low-20.)/230)
        narrow=positive((ir-(low+high)*.50-22.)/217.)
        line+=positive(density/.58)*(.52*gain+.79*narrow)*positive(out(density,-5)/.36)
    score=line[:,:limit]-.014*(d-4.35)**2
    score[:,d<.95]=-12.
    # Hand-read control offsets only where two equally spaced pairs of
    # bright lines are present (paint and barriers) or the road broadens
    # without a stripe. Soft penalties leave sub-metre variation observable.
    control={
       -1:[
          [(6438,4.65),(6460,5.94),(6482,6.1),(6502,5.4),(6527,4.54),(6545,3.8)],
          [(8166,4.04),(8183,4.41),(8220,3.91),(8260,3.55),(8300,3.32),(8340,3.62)],
          [(8746,2.85),(8774,2.55),(8801,2.8)],
          [(12304,2.32),(12334,1.57),(12372,1.25),(12405,1.8),(12428,2.55)]],
       1:[
          [(6500,6.67),(6530,5.18),(6560,4.67)],
          [(8175,4.84),(8220,4.65),(8260,4.21),(8300,4.34),(8340,4.22)],
          [(11619,5.33),(11639,5.47),(11660,4.96)]]}
    for section in control[side]:
        a,b=section[0][0],section[-1][0]
        which=(centers>a-5)&(centers<b+5)
        pos=centers[which]
        estimation=np.interp(pos,*np.array(section).T)
        fade=np.clip(1.-np.maximum(a-pos,pos-b)/5.,0,1)
        score[which]-=fade[:,None]*.54*np.square(d-estimation[:,None])
    return score,line,color

def finish_side(side,fields,idx):
    score,line,color=fields
    x=np.arange(len(idx))
    loc=.05+.1*idx.astype('f')
    # Quadratic peak refinement to avoid a ten-centimetre staircase.
    c0,c1,c2=(line[x,idx+k] for k in (-1,0,1))
    loc+=.1*np.clip(.5*(c2-c0)/np.maximum(1.e-4,2*c1-c0-c2),-.48,.48)
    loc=smooth(median_filter(loc,5,mode='wrap'),1.65)
    confidence=smooth(line[x,idx],3.)
    return loc*side,confidence

def measure(laser=True,adjust=True):
    photo=dop()
    data=cv2.resize(photo,(photo.shape[1],len(centers)),interpolation=cv2.INTER_AREA)
    if laser:
        ir,n=laser_intensity()
    else:ir=n=None
    fields=[analyse_side(data,ir,n,side) for side in [-1,1]]
    ids=paired_lines(*(side[0] for side in fields))
    a,b=[finish_side(side,layer,idx) for side,layer,idx in zip([-1,1],fields,ids)]
    from kerbs import annotate
    return annotate(dict(q=centers,left=a[0],right=b[0],confL=a[1],confR=b[1],data=data,coverage=np.max(data[:,140:220,:],axis=(1,2))>0))
def stats(survey):
    x=survey
    ok=x['coverage']&((x['q']<ka0)|(x['q']>ka1))
    print('coverage',round(x['coverage'].mean(),4),'width',np.percentile((x['right']-x['left'])[ok],[0,1,10,25,50,75,90,99,100]).round(2))
    for k in ['L','R']:
        print('paint',k,'m',.5*np.sum(x['kerb'+k]&ok),'confidence',np.percentile(x['conf'+k][ok],[5,25,50,75,95]).round(2))
def draw(x,a,b,filename,scale=1):
    im=dop()
    ar=im[int(a*4):int(b*4),70:290,:,].transpose(1,0,2)[:,:,::-1].copy()
    lines=ar.copy()
    q=x['q']
    m=(q>=a)&(q<b)
    for key,name in [('L','left'),('R','right')]:
        pts=np.rint(np.c_[(q[m]-a)*4,x[name][m]*10+110]).astype('i')
        for (u,v),red in zip(pts,x['kerb'+key][m]):
            cv2.circle(lines,(u,v),1,(40,45,255) if red else (42,221,255),-1)
    pair=np.vstack([ar,lines])
    pair=cv2.resize(pair,None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA)
    pair=cv2.copyMakeBorder(pair,28,0,0,0,cv2.BORDER_CONSTANT,value=(25,22,19))
    for s in np.arange(a,b,20):
        cv2.putText(pair,str(round(s)),(round((s-a)*4*scale),19),cv2.FONT_HERSHEY_SIMPLEX,.44,(210,254,186),1,cv2.LINE_AA)
    cv2.imwrite(str(filename),pair)
if __name__=='__main__':
    s=measure('--aerial' not in sys.argv,True)
    stats(s)
    np.savez(work/'edges.npz',**s)
    for a in [1030,1770,7660,16770,11930]:
        draw(s,a,a+330,work/f'e{a}.jpg')
