# 2026-12-26 Codex。按真实镜头外参和深度，在较大的折射水滴之间叠加亚像素的喷雾散射。
import cv2,numpy as np
from functools import lru_cache
from scipy.spatial.transform import Rotation
from race import *
from spray import fade

@lru_cache(maxsize=2)
def view(tag):
    path=D/(tag+'-motion.npz')
    if not path.exists():path=D/(('pulse_' if tag=='water' else 'layout_')+tag+'-motion.npz')
    d=np.load(path)
    c=d['views']
    return c,Rotation.from_quat(c[:,[4,5,6,3]]).as_matrix()
@lru_cache(maxsize=1)
def surveyed():
    return np.load(R/'Pursuit/assets/surface.npy').astype(np.float64)
def norm(x):
    return x/np.linalg.norm(x,axis=1)[:,None]
def grid(y):
    surf=surveyed()
    t=y*len(surf)/3134.008
    j=np.floor(t).astype('i4')
    a=(t-j)[:,None,None]
    return surf[j]*(1.-a)+surf[j+1]*a
def relative(tag,xyz):
    x,y,z=xyz.T
    if tag=='water':st=pool+y;dx=tire_x+x
    if tag=='mirror':st=2864.21+y;dx=-4.1755-x*1.24;z=z*1.33
    l,c,r=grid(st).transpose(1,0,2)
    ahead=norm(grid(st+1.62)[:,1]-grid(st-1.62)[:,1])
    normal=norm(np.cross(r-l,ahead));along=norm(np.cross(ahead,normal))
    return c+along*dx[:,None]+normal*z[:,None]
def proj(tag,f,xyz):
    views,rotation=view(tag)
    i=f+2
    delta=(xyz-views[i,:3])@rotation[i]
    zoom=views[i,7]*1920/36.
    depth=-delta[:,2]
    mag=zoom/np.maximum(.17,depth)
    return np.stack((960+mag*delta[:,0],402-mag*delta[:,1],depth,mag),1)

@lru_cache(maxsize=2)
def seeds(tag):
    rng=np.random.default_rng(426102+int(tag=='mirror'))
    allpts=[]
    for axis in range(4 if tag=='mirror' else 2):
        rear=axis%2
        # 按胎肩脱离水面的时刻发射，水量衰减与载水里程相关。
        num=820
        idx=np.arange(num*81)//81
        mass=rng.random(num)
        grp=rng.uniform(.132,5.61,num)
        tail=rng.random(num)<.27
        grp[tail]=rng.uniform(4.87,20.36,tail.sum())
        dy=grp[idx]+rng.normal(0,.056,len(idx))
        y=dy+np.where(tail[idx],-.215,-.062)+rng.normal(0,.068,len(idx))
        power=np.where(dy>5.,np.exp(-(dy-5.)/4.98)*.53,1.)*fade(dy,.092,.32)
        side=np.where(mass[idx]<.105,-1,1)
        x=side*(rng.uniform(.105,.211,len(idx))+.043*rear)-.042*rear
        far=tail[idx]
        strength=np.where(far,.55,1.)
        scatter=.824+.336*np.sin(dy*11.67+rear)
        vx=side*(rng.uniform(1.21,2.44,num)[idx]*7.75+rng.normal(0,4.55,len(idx)))*strength*scatter
        vz=(rng.uniform(1.2,13.28,num)[idx]+rng.normal(0,1.92,len(idx)))*strength
        vy=rng.normal(1.88,4.95,len(idx))-far*6.4
        drag=rng.uniform(11.64,38.1,len(idx))
        if tag=='mirror':
            # 全速出弯时左前胎向赛道外侧排水，逆风让薄雾带向赛车侧后方。
            vx*=1.61
            vy+=6.24
            vz*=1.12
            drag*=.703
            if axis>=2:
                # 积水向路心延伸约三米。右胎在较短的湿段压出靠摄影机一侧的水雾。
                x=-1.711/1.24-x
                vx*=-.92
                power*=.8*fade(dy,4.25,2.59)
        radius=rng.uniform(.000084,.00054,len(idx))
        illum=rng.uniform(0.,1.,len(idx))
        when=(dy+.493+(3.60 if tag=='water' else 3.04)*rear)/41
        allpts.append(np.stack((when,x,y,vx,vy,vz,drag,radius,illum,power),1))
    return np.concatenate(allpts)
def instant(tag,f):
    if tag=='water':return film_time(f/fps)
    return (mirror(0,f/fps)[0]+1.55-2864.21+.493)/41
def travel(src,t):
    dt=t-src[:,0];acc=src[:,6]
    p=-np.expm1(-acc*dt)/acc
    # 薄雾受到车后低压区和沿路面剪切风的影响。
    z=.023+src[:,5]*p-(9.81/acc)*(dt-p)
    x=src[:,1]+src[:,3]*p+np.sin(src[:,2]*2.12+dt*15)*dt*.79
    y=src[:,2]+src[:,4]*p+dt*1.61
    return np.stack((x,y,z),1)
@lru_cache(maxsize=1)
def windshield():
    # 只选实际后胎从外肩挤开的水粒。让水滴在摄影机前 72 毫米的保护玻璃上相交。
    from spray import emission
    q=emission(37455,1,1,1.,28)
    views,rot=view('water')
    hits=[]
    def local(k,points):
        return (relative('water',points)-views[k+2,:3])@rot[k+2]
    for f in range(125,142):
        start=instant('water',f)
        age=start-q[:,0]/velocity
        valid=(age>-.0001)&(age<.28)&(q[:,8]>.06)&(q[:,6]>.00057)
        if not valid.any():continue
        _,x,y,vx,vy,vz,r,drag,amp=q[valid].T
        def positions(t):
            a=-np.expm1(-drag*t)/drag
            g=9.81/drag
            return np.stack((x+vx*a,y+vy*a,.017+(vz+g)*a-g*t),1)
        before=local(f,positions(age[valid]))
        after=local(f+1,positions(age[valid]+instant('water',f+1)-start))
        dz=after[:,2]-before[:,2]
        mask=(before[:,2]<-.072)&(after[:,2]>=-.072)&(dz>.001)
        if not mask.any():continue
        u=(-.072-before[mask,2])/dz[mask]
        xy=before[mask,:2]+(after[mask,:2]-before[mask,:2])*u[:,None]
        zoom=mix(views[f+2,7],views[f+3,7],u)*1920/36/.072
        xy=xy*zoom[:,None]*[1.,-1.]+[960.,402.]
        tangent=(after[mask,:2]-before[mask,:2])*[fps,-fps]
        for time,(left,top),size,speed,(dx,dy) in zip(f+u,xy,r[mask]*zoom*(.78+.56*amp[mask]),dz[mask]*fps,tangent):
            if -130<left<2050 and -150<top<954:
                hits.append((time,left,top,size,speed,dx,dy))
    return np.asarray(hits)

def glass(a,f):
    # 局部水膜先摊开再收拢。以撞击切向速度、迎面气流和重力决定每滴的延展及滑动。
    h,w=402,960
    layer=np.zeros((h,w),np.float32)
    for birth,cx,cy,r,v,tx,ty in windshield():
        t=f-birth
        expiry=17.+.415*r+.136*v
        if t<0 or t>expiry:continue
        env=sm(t,0,.84)*(1-sm(t,expiry*.36,expiry))
        spread=(.76+1.16*(1-math.exp(-1.72*t))*math.exp(-.112*t))
        scale=r*spread*(.84+.012*min(30,v))*.5
        wind=.101*t*t
        u=cx*.5+(cx-960)*wind*.00089+tx*.744*(1-math.exp(-.61*t))-.24*wind
        j=cy*.5+(cy-402)*wind*.00138+ty*.823*(1-math.exp(-.61*t))+.25*wind
        angle=atan2(ty,tx)
        aspect=1.+min(.86,math.hypot(tx,ty)*.036)*math.exp(-.125*t)
        lim=scale*aspect*1.26
        x1,x2=max(int(u-lim),0),min(int(u+lim+1),w)
        y1,y2=max(int(j-lim),0),min(int(j+lim+1),h)
        if x1>=x2 or y1>=y2:continue
        x=(np.arange(x1,x2,dtype='f4')[None,:]-u)/scale
        y=(np.arange(y1,y2,dtype='f4')[:,None]-j)/scale
        l=(x*cos(angle)+y*sin(angle))/aspect
        b=(y*cos(angle)-x*sin(angle))*math.sqrt(aspect)
        q=l*l+b*b
        edge=1.+(.093*np.sin(5.7*b+3.14*l+cx)+.062*np.cos(6.6*l-3.6*b+cy))*(.38+.62*math.exp(-.155*t))
        cap=np.maximum(0,edge-q)
        layer[y1:y2,x1:x2]+=env*np.sqrt(cap)*min(1.,r/19.)/spread
    if not layer.any():return
    # 水膜法线偏折镜头前的光线。以真实画面取样，镜头聚焦在车身，玻璃上的水珠自然失焦。
    film=cv2.GaussianBlur(layer,(0,0),1.65)
    dx=cv2.Sobel(film,cv2.CV_32F,1,0,ksize=3,scale=.125)
    dy=cv2.Sobel(film,cv2.CV_32F,0,1,ksize=3,scale=.125)
    ax=np.tanh(dx*15.)
    ay=np.tanh(dy*15.)
    y,x=np.mgrid[:h,:w].astype(np.float32)
    background=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA)
    ref=cv2.remap(background,x+ax*106,y+ay*103,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
    ref=cv2.GaussianBlur(np.minimum(ref,7.),(0,0),2.22)
    spec=np.clip(.84*ay-.58*ax,0,1)**4
    ref=ref*.86+spec[:,:,None]*1.49+.041
    alpha=(1.-np.exp(-5.4*film))*.903
    blur=3.76+3.82*sm(f,136,163)
    wet=cv2.GaussianBlur(ref*alpha[:,:,None],(0,0),blur)
    att=cv2.GaussianBlur(alpha,(0,0),blur)
    a*=1.-cv2.resize(att,(1920,804))[:,:,None]
    a+=cv2.resize(wet,(1920,804))
    return float(att.mean())

def scatter(a,z,tag,f,boost=1.):
    stats=atmosphere(a,z,tag,f,boost)
    if tag=='water' and 125<=f<=196:glass(a,f)
    return stats

def atmosphere(a,z,tag,f,boost=1.):
    # 升格镜头按新相机序列投影，粒子年龄和快门内位移依然来自同一组物理秒。
    camera,slot=tag,f
    clock=splash_clock if tag=='detail_water' else float
    if tag=='detail_water':tag='water';f=clock(slot)
    if (tag=='water' and (f<88 or f>191)) or (tag=='mirror' and (f<30 or f>67)):return
    src=seeds(tag);t=instant(tag,f)
    age=t-src[:,0]
    live=(age>.0001)&(age<.473)&(src[:,9]>.002)
    q=src[live];age=age[live]
    if not len(q):return
    xyz=travel(q,t)
    uv=proj(camera,slot,relative(tag,xyz))
    x,y,d,px=uv.T
    show=(x>=0)&(x<1920)&(y>=0)&(y<804)&(d>.215)&(d<48)&(xyz[:,2]>.006)
    if z is not None:show&=(z[y.clip(0,803).astype(int),x.clip(0,1919).astype(int)]+.008>d)
    if not np.any(show):return
    q=q[show];age=age[show];uv=uv[show]
    x,y,d,px=uv.T
    intensity=fade(age,.00041,.0058)*fade(age,.46,.177)*q[:,9]
    mag=q[:,7]*px
    # 用液滴投影面积估算透射率。近处按不透明几何裁去车体背后的粒子。
    hood=1.+4.8*sm(f,123,131) if tag=='water' else 31.62
    acc=np.zeros((402,960),np.float32)
    measure=np.pi*mag**2*intensity
    np.add.at(acc,((y*.5).astype('i4'),(x*.5).astype('i4')),measure*.25)
    tight=cv2.GaussianBlur(acc,(0,0),3.48 if tag=='water' else 1.06)
    broad=cv2.GaussianBlur(acc,(0,0),12.61 if tag=='water' else 8.74)
    optical=(tight*.55+broad*1.94) if tag=='water' else (tight*1.24+broad*.816)
    fog=1-np.exp(-.96*np.tanh(optical*hood*boost/.96))
    mask=cv2.resize(fog,(1920,804),interpolation=cv2.INTER_LINEAR)
    # 摇向逆光时，悬浮水雾掠过镜头，保留车尾与路面亮部的分离。
    energy=.73+.61*sm(f,123,138) if tag=='water' else 1.31
    tinted=np.array([.906+.146*energy,.978,1.014-.122*energy] if tag=='water' else [.864,.947,1.018],np.float32)
    a+=mask[:,:,None]*(energy*tinted-a)
    # 只把一小部分迎光水珠作为高亮点积分，按相对速度拖出细短的亮线。
    choose=(q[:,8]>.898)&(mag>(.051 if tag=='water' else .023))&(intensity>.045)
    if choose.any():
        g=q[choose]
        prev=proj(camera,slot-1,relative(tag,travel(g,instant(tag,clock(slot-1)))))
        nxt=proj(camera,slot+1,relative(tag,travel(g,instant(tag,clock(slot+1)))))
        sh=spray_shutter(f) if tag=='water' else .455
        vel=(nxt[:,:2]-prev[:,:2])*(.50*sh)
        peak=np.clip((g[:,8]-.897)/.103,0,1)**4
        lens=1. if tag=='water' else 21.4
        weights=np.minimum(3.,intensity[choose]*mag[choose]**1.44*(.23+peak*8.97)*boost*energy*lens)
        glints=np.zeros((804,1920),np.float32)
        pos=uv[choose,:2];vlen=np.linalg.norm(vel,axis=1)
        dl=vel*np.minimum(1,82/(.01+vlen))[:,None]*.5
        weights=weights/np.maximum(1.,np.minimum(82.,vlen)*.41)
        left,right=[np.rint(p*8).astype('i4') for p in (pos-dl,pos+dl)]
        for j in np.flatnonzero(weights>.018):
            cv2.line(glints,tuple(left[j]),tuple(right[j]),float(weights[j]),1,cv2.LINE_8,3)
        soft=cv2.GaussianBlur(glints,(5,5),.675)
        a+=soft[:,:,None]*tinted[None,None,:]
    return (len(q),round(float(mask.mean()),5),round(float(mask.max()),3))
