# 2026-12-26 Codex。按照真实车轮位置释放砂砾和尘雾，按镜头的三维外参和深度遮挡合成。
from blocking import *
import numpy as np,cv2
from scipy.spatial.transform import Rotation
from functools import lru_cache
@lru_cache(maxsize=1)
def positions():
    motion=np.load(D/'fly-motion.npz')
    c=motion['views'][2:-2]
    m=Rotation.from_quat(c[:,[4,5,6,3]]).as_matrix()
    return c,m,motion['cars'][:,2:-2,:]
def ramp(a,b,x):
    u=np.clip((x-a)/(b-a),0,1)
    return u*u*(3-2*u)
def noise(rng,size,scale=1):
    b=np.zeros((size,size),np.float32)
    for freq,a in [(3,.46),(6,.29),(13,.17),(26,.103),(55,.064),(95,.041)]:
        block=rng.standard_normal((freq,freq),dtype=np.float32)
        b+=cv2.resize(block,(size,size),interpolation=cv2.INTER_CUBIC)*a
    return b
@lru_cache(maxsize=1)
def atlas():
    rng=np.random.default_rng(1998)
    bank=[]
    size=144;y,x=np.mgrid[-1:1:144j,-1:1:144j].astype('float32')
    for i in range(28):
        w=noise(rng,size)
        r=x*x+y*y
        g=np.maximum(0,1.-r)**2.35
        a=np.clip(.71+.57*w,.02,1.59)*g
        bank.append(a)
    return bank
@lru_cache(maxsize=2)
def particles(grit=False):
    c,m,cars=positions()
    rng=np.random.default_rng(7863+int(grit)*101)
    data=[]
    axles=[(.836,-1.49),(.764,-2.011),(.737,-1.785),(.736,-1.7),(.734,-1.796),(.762,-1.7),(.813,-1.595),(.798,-1.7),(.795,-1.726),(.762,-1.7),(.692,-1.875),(.71,-1.48)]
    for i,car in enumerate(cars):
        for side in [-1,1]:
            x0=xs[i]+side*axles[i][0]
            outer=abs(x0)>5.5
            number=(1260 if outer else 420) if grit else (162 if outer else 68)
            spawn=rng.uniform(4.5,8,number)
            st=np.interp(spawn*fps,np.arange(len(c)),car[:,1])+axles[i][1]
            avg=np.interp(spawn*fps,np.arange(len(c)),car[:,3])
            xx=x0+rng.normal(0,.105,number)
            strength=(.38+.19*(abs(x0)>3.3)+.97*outer)*ramp(66,113,st)*(1-ramp(147,185,st))
            strength*=.52+.48*np.square(np.sin(st*.223+i*.67))
            strength*=rng.uniform(.48,1.5,number)
            vy=avg*rng.uniform(.2,.85,number)
            vx=side*rng.uniform(-.84,2.55,number)+rng.normal(0,.73,number)
            vz=rng.uniform(.42,4.45,number) if grit else rng.uniform(.35,1.78,number)
            sz=rng.uniform(.00065,.00375,number) if grit else rng.uniform(.71,1.55,number)
            shade=rng.random(number)
            data.append(np.stack((spawn,xx,st,vx,vy,vz,sz,strength,shade),axis=-1))
    arr=np.concatenate(data)
    return arr[arr[:,7]>.009]
def world(pts,age,grit):
    born,x,y,vx,vy,vz,sz,strength,shade=pts.T
    wind=(1.-np.exp(-age*3.6))/3.6
    xx=x+vx*wind+vx*age*.44
    yy=y+vy*wind
    z=.045+vz*age-4.91*age**2 if grit else .049+vz*wind+age*.235
    if not grit:
        xx+=np.sin(y*1.4+age*6.)*age*.20
        z+=np.sin(x*4+age*7)*age*.093
    return np.stack((xx,yy,z),axis=-1)
def prj(f,p):
    cams,rot,_=positions()
    u=(p-cams[f,:3])@rot[f]
    zoom=cams[f,7]*1920/36
    z=np.maximum(-u[:,2],.015)
    return np.stack([960+zoom*u[:,0]/z,402-zoom*u[:,1]/z,-u[:,2],zoom/z],axis=1)
def project(f,grit):
    pts=particles(grit)
    age=f/fps-pts[:,0]
    active=(age>=0)&(age<(.92 if grit else 1.45))
    pts=pts[active];age=age[active]
    xyz=world(pts,age,grit)
    uv=prj(f,xyz)
    # 像面速度同时考虑颗粒运动和摄影机的转动。快门按赛车主体的曝光时长积分。
    if grit:
        prev=prj(f-1,world(pts,age-1/fps,grit))
        nex=prj(f+1,world(pts,age+1/fps,grit))
        velo=(nex[:,:2]-prev[:,:2])*.5*(.51-.215*math.exp(-((f/fps-6.6)/.29)**2))
        keep=(xyz[:,2]>.01)&(uv[:,2]>.29)&(uv[:,2]<37)&(uv[:,0]>-60)&(uv[:,0]<1980)&(uv[:,1]>-60)&(uv[:,1]<864)
        return pts[keep],age[keep],uv[keep],velo[keep]
    return pts,age,uv
def veil(a,z,f,scale=1.):
    pts,age,uv=project(f,False)
    masks=atlas()
    w,h=960,402
    acc=np.zeros((h,w),np.float32)
    zref=cv2.resize(z,(w,h),interpolation=cv2.INTER_NEAREST) if z is not None else np.full((h,w),200.,np.float32)
    gain=(.13+age*1.49)*pts[:,6]
    # 粒子由轮胎花纹附近的低薄尘迹向上扩散，大半径后自然消散。
    amount=pts[:,7]*ramp(.0,.045,age)*np.exp(-2.85*age)*.186
    amount*=ramp(.19,1.12,uv[:,2])*(1-ramp(27,57,uv[:,2]))
    for i in np.flatnonzero(amount>.0008):
        x,y,d,px=uv[i]
        size=px*gain[i]*.5
        x*=.5;y*=.5
        rx=min(980,size*1.26);ry=min(430,size*.64)
        if rx<1 or x+rx<0 or x-rx>w or y+ry<0 or y-ry>h:continue
        x0=max(0,int(x-rx));x1=min(w,int(x+rx+1));y0=max(0,int(y-ry));y1=min(h,int(y+ry+1))
        if x0==x1 or y0==y1:continue
        trans=np.array([[rx/72,0,x-rx-x0],[0,ry/72,y-ry-y0]],np.float32)
        puff=cv2.warpAffine(masks[int(pts[i,8]*28)],trans,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR)
        depth=zref[y0:y1,x0:x1]
        mask=np.clip(.56+(depth-d)/max(.065,gain[i]),0,1)
        acc[y0:y1,x0:x1]+=mask*puff*amount[i]
    acc=cv2.GaussianBlur(acc,(5,5),1.04)
    alpha=1-np.exp(-cv2.resize(acc,(1920,804),interpolation=cv2.INTER_LINEAR)*scale)
    # 掠过后转向太阳，尘雾随逆光变暖。
    k=sm(f,292,342)
    hue=np.array([.61+.54*k,.449+.31*k,.268+.16*k],np.float32)
    a+=alpha[:,:,None]*(hue-a)
    return float(alpha.max()),float(alpha.mean())
def grit(a,z,f,scale=1.):
    pts,age,uv,vel=project(f,True)
    flecks=np.zeros((804,1920),np.float32);chips=np.zeros_like(flecks)
    for p,t,(x,y,d,px),v in zip(pts,age,uv,vel):
        j=int(clamp(y,0,803));k=int(clamp(x,0,1919))
        if z is not None and z[j,k]+.05<d:continue
        r=px*p[6]
        if r<.065:continue
        size=clamp(r,.32,3.15)
        speed=math.hypot(*v)
        streak=v*.5*min(1,74/(.1+speed))
        weight=scale*min(.82,p[7]*.63)*min(1,r*1.6)*min(1,(.12+5*size)/(speed+.1))
        if weight<.001:continue
        layer=flecks if p[8]>.42 else chips
        p0=tuple(np.round(((x,y)-streak)*8).astype('int32'));p1=tuple(np.round(((x,y)+streak)*8).astype('int32'))
        cv2.line(layer,p0,p1,float(weight),max(1,round(size*1.55)),cv2.LINE_8,3)
    flecks=cv2.GaussianBlur(flecks,(7,7),.69)
    chips=cv2.GaussianBlur(chips,(7,7),.88)
    a*=1.-np.minimum(.77,chips[:,:,None])
    a+=flecks[:,:,None]*np.array([1.96,1.33,.715],np.float32)
def air(a,z,f):
    # 热空气造成地平线下方的折射。固定空间相位，避免逐帧随机闪烁。
    y,x=np.ogrid[:804,:1920]
    if f<244:
        strength=1-sm(f,134,244)
        center=365.
        weight=np.exp(-((y-center)/42)**2)*strength
        phase=np.sin(x*.034+f*.42+y*.154)+.56*np.sin(x*.093-f*.47+y*.078)+.38*np.sin(x*.139+f*.58+y*.28)
        mapy=(y+weight*phase*1.93).astype('float32')
        mapx=(x+np.cos(phase)*weight*.55).astype('float32')
        a[:]=cv2.remap(a,mapx,mapy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    if z is not None and f<310:
        haze=(1-np.exp(-np.clip(z,0,375)/1870))*(1-sm(f,166,287))
        hue=np.array([.63,.515,.375],np.float32)
        a+=haze[:,:,None]*(hue-a)
def dust(a,z,f,strength=1.):
    air(a,z,f)
    stats=None
    if 225<=f<=448:
        stats=veil(a,z,f,strength)
        grit(a,z,f,strength)
    if f>=400:
        from trackmist import ripple
        stats=ripple(a,z,f,float(os.getenv('SPRAY','1.0')))
    return stats

