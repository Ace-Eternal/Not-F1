# 2026-12-26 Codex。车队进入树林后只在原赛道低粗糙度的积水处排水。坐标和时间均为世界单位。
import cv2
import numpy as np
from race import *
from mist import grid,proj,fade,norm
from functools import lru_cache

@lru_cache(maxsize=1)
def axles():
    # 来自打包后的 FR、RR 轮轴中心，顺序与编队的 ids 一致，单位为米。
    rear=[(.8361,-1.49),(.7636,-2.011),(.7366,-1.7849),(.736,-1.7),(.734,-1.796),(.762,-1.7),(.8129,-1.5948),(.7975,-1.7),(.795,-1.726),(.762,-1.7),(.6896,-1.8751),(.7095,-1.48)]
    front=[(.8555,1.55),(.8001,1.522),(.7788,1.6153),(.791,1.7),(.7727,1.604),(.804,1.7),(.8367,1.9956),(.845,1.9),(.845,2.),(.804,1.7),(.7026,1.3729),(.724,1.68)]
    return front,rear

@lru_cache(maxsize=2)
def path(tag,i,approach=False):
    # 先求车身的行进方向。横移超车时前后轮不在同一条轨迹上。
    if tag=='start':
        # 箭形编队收油入位后，静止等待发车的区间没有水花，不必重复采样。
        t=np.arange(-.45,7.52,1/960) if approach else np.arange(18.,23.02,1/960)
        route=launch
    else:
        t=np.arange(-.45,duration[tag]+.02,1/960)
        route=routes[tag]
    y,x=np.array([route(i,k) for k in t]).T
    heading=np.arctan2(np.gradient(x),np.gradient(y))
    return t,y,x,np.cos(heading),np.sin(heading)

@lru_cache(maxsize=2)
def pools(tag='fly',approach=False):
    wet=np.load(D/'wet.npy',mmap_mode='r')
    front,rear=axles()
    rng=np.random.default_rng(55384)
    launches=[]
    for i in (range(12) if tag in ('fly','start') else cars_for[tag]):
        for isrear,axle in enumerate((front[i],rear[i])):
            width,offset=axle
            for sign in (-1,1):
                # 对每个接地点求出湿区位置、穿过时刻和积水深浅。
                if tag=='fly':
                    step=.057
                    y=np.arange(227.,525.,step)
                    x=xs[i]+width*sign
                else:
                    t,st,dx,c,s=path(tag,i,approach)
                    y=st+c*offset-s*width*sign
                    x=dx+s*offset+c*width*sign
                    step=np.gradient(y)
                j=np.rint(y*(len(wet)/3134.008)).astype(int)
                xx=(x+6.6)*512/23
                def sample(d):return wet[j,np.rint(xx+d).astype(int)]
                if tag=='fly':
                    mask=sample(0)*.56+sample(-1.8)*.22+sample(1.8)*.22
                    depth=fade(mask,.307,.171)**1.34
                    depth*=fade(y,229.,249.)
                else:
                    mask=sum(sample(d) for d in [-3,-2,-1,0,1,2,3])/7
                    depth=fade(mask,.242,.165)**1.75
                    # 只让较连续的湿斑产生可见尾流，反光的薄水膜不做额外飞溅。
                    depth*=np.convolve(depth,np.ones(13)/13,mode='same')
                    if tag=='start':
                        # 速度不足时积水只受挤压，不生成腾空的雾滴。
                        depth*=fade(step*960,16.,41.)
                hit=depth>.018
                if not np.any(hit):continue
                n=12 if isrear else 7
                lev=np.repeat(depth[hit],n)
                base=np.repeat(y[hit],n)
                qty=len(base)
                if tag=='fly':
                    y=base+rng.uniform(0,step,qty)
                    birth=(y+lag[i]-offset-leader(400/fps))/56.+400/fps
                else:
                    lam=rng.random(qty)
                    y=base+lam*np.repeat(step[hit],n)
                    birth=np.repeat(t[hit],n)+lam/960
                    x=np.repeat(x[hit],n)
                # 胎肩挤出短扇面，前胎以侧向速度为主，尾部水珠在尾流中缓慢扩散。
                shoulder=.155 if isrear else .127
                side=np.where(rng.random(qty)<(.64 if isrear else .82),sign,-sign)
                x=x+side*rng.uniform(.006,shoulder,qty)
                card=rng.random(qty)
                vx=side*(rng.uniform(1.1,10.3 if isrear else 14.8,qty)+1.42*np.sin(base*3.27))
                vy=rng.uniform(4.51,30.34,qty)
                vz=rng.uniform(1.29,7.51 if isrear else 5.28,qty)*(.66+.34*lev)
                if tag=='start':
                    speed=np.clip(np.repeat(step[hit]*960,n)/54.,.25,1.25)
                    vx*=speed;vy*=speed;vz*=speed
                drag=rng.uniform(5.7,17.42,qty)
                bursts=.74+.21*np.cos(y*3.27+i*.83)+.11*np.sin(y*8.3)
                weight=lev*bursts*rng.uniform(.45,1.43,qty)*(.79 if not isrear else 1.)
                launches.append(np.stack((birth,x,y,vx,vy,vz,drag,weight,card),1))
    src=np.concatenate(launches)
    return src[src[:,0].argsort()]
def shower(src,age):
    d=src[:,6];delta=-np.expm1(-age*d)/d
    x=src[:,1]+src[:,3]*delta+.082*np.sin(17*age+src[:,2])*(age*4)
    y=src[:,2]+delta*src[:,4]+age*2.4
    z=.031+delta*src[:,5]-9.81/d*(age-delta)
    l,c,r=grid(y).transpose(1,0,2)
    fwd=norm(grid(y+1.62)[:,1]-grid(y-1.62)[:,1]);up=norm(np.cross(r-l,fwd))
    return c+np.cross(fwd,up)*x[:,None]+up*z[:,None]
def ripple(a,z,f,boost=1.,tag='fly'):
    if tag=='fly' and (f<400 or f>647):return
    if tag=='start' and not (0<=f<314 or 920<=f<1104):return
    t=f/fps
    if tag=='start' and f<314:
        # 斜前方远景中，水滴边缘受到天光，入位时仍能辨认很浅的扇面。
        data=pools(tag,True)
        boost*=2.62
    else:data=pools(tag)
    i,j=np.searchsorted(data[:,0],[t-.356,t])
    if i>=j:return
    q=data[i:j];age=t-q[:,0]
    points=shower(q,age)
    u=proj(tag,f,points)
    x,y,d,px=u.T
    ok=(x>=0)&(x<1920)&(y>=0)&(y<804)&(d>1.2)
    if z is None and tag=='start':
        from finish import read
        _,z=read(D/'tests/depth_start'/f'{f:05d}.exr')
        assert z is not None and z.shape==(804,1920)
    if z is not None:ok&=(z[np.clip(y.astype(int),0,803),np.clip(x.astype(int),0,1919)]+.012>d)
    if not ok.any():return
    q=q[ok];age=age[ok];uv=u[ok]
    x,y,d,px=uv.T
    amt=fade(age,0,.017)*np.exp(-age*7.4)*fade(age,.356,.188)*q[:,7]*boost
    if tag!='fly':
        # 主体距离近时，水珠投影会放大。保留颗粒和漆面细节，避免雾化整片车身。
        amt*=np.minimum(1.,(185./px)**.82)*{'onboard':.63,'battle':.46,'start':.98}[tag]
    acc=np.zeros((402,960),np.float32)
    np.add.at(acc,((y*.5).astype('i4'),(x*.5).astype('i4')),amt*(px/59.)**2*.147)
    fine=cv2.GaussianBlur(acc,(0,0),1.26);soft=cv2.GaussianBlur(acc,(0,0),3.66)
    mask=.48*(1-np.exp(-1.39*(fine+soft*.93)))
    mask=cv2.resize(mask,(1920,804),interpolation=cv2.INTER_LINEAR)
    color=np.array([.34,.415,.48] if tag=='fly' else [.55,.631,.674],np.float32)
    a+=mask[:,:,None]*(color-a)
    choose=(q[:,8]>.958)&(amt>.094)
    if choose.any():
        glints=np.zeros((804,1920),np.float32)
        streaks=q[choose];elapsed=age[choose]
        past=proj(tag,f-1,shower(streaks,elapsed-1/fps))
        future=proj(tag,f+1,shower(streaks,elapsed+1/fps))
        flow=(future[:,:2]-past[:,:2])*.116
        # 长拖迹按快门曝光分散光能，避免水珠看起来像连续的火星。
        spread=np.linalg.norm(flow,axis=1)
        scale=amt[choose]*np.minimum(1.7,(px[choose]/64)**1.24)*(streaks[:,8]-.958)*10.8
        scale/=np.sqrt(1.+.47*spread)
        flow*=np.minimum(1.,6.3/(.001+spread))[:,None]
        l,r=[np.rint(p*8).astype(np.int32) for p in (uv[choose,:2]-flow,uv[choose,:2]+flow)]
        for j in np.flatnonzero(scale>.014):
            cv2.line(glints,tuple(l[j]),tuple(r[j]),float(scale[j]),1,cv2.LINE_8,3)
        a+=cv2.GaussianBlur(glints,(5,5),.69)[:,:,None]*np.array([.67,.784,.86],np.float32)
    return (len(q),float(mask.max()),float(mask.mean()))
