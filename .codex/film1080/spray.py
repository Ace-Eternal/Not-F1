# 2026-12-26 Codex。在已求解的液面外沿补飞散水滴，前后轮以同一个世界坐标的积水为基准。
import numpy as np
from race import *
from liquid import flip

def fade(x,a=0,b=1):
    u=np.clip((x-a)/(b-a),0.,1.)
    return u*u*(3-2*u)

def state(frame):
    t=frame/fps
    age=film_time(t)
    return age,1+960*age,velocity*age-.493

def liquid_mesh(frame,rear=False,front_y=None,dense=False):
    # 略去平稳水面以下的三角形。把水槽边界埋入柏油，避免截面在广角下形成垂直边。
    age,k0,front=state(frame)
    if front_y is not None:
        front=front_y
        k0=1+(front+.493)*960/velocity
    k=round(k0-(3.60/velocity*960 if rear else 0))
    if k<11 or k>130:return None
    if dense and not rear:
        # 升格部分从独立 FLIP 解读取真实液面。切换点在入水前和高速水雾掠过时。
        index=round(1+2880*age)
        assert 1<=index<=175,(frame,index)
        v,n,tri=flip('poolDetail',index,504)
    else:v,n,tri=flip('poolC',min(k,126),504)
    x,y,z=v.T
    wheel=front-3.60*rear
    use=(z>.0108)&(y<wheel+.45)&(y>max(-.04,wheel-3.96))
    tri=tri[use[tri].any(axis=1)]
    mask=np.zeros(len(v),bool);mask[tri]=True
    tri=np.cumsum(mask,dtype=np.int32)[tri]-1
    v=v[mask].copy()
    if len(v)==0:return None
    x,y,z=v.T
    near_edge=fade(x,-.35,-.26)*fade(x,1.23,.90)*fade(y,4.49,4.19)*fade(y,-.025,.065)
    strength=fade(wheel-y,-.41,-.17)*fade(wheel-y,3.94,3.12)*fade(k,130,115)
    if not rear:
        strength*=1.-.96*fade(wheel-y,3.11,3.60)*fade(x,.68,.26)
    # 水片离开挤压区后摊薄并分散。边缘向外延展，避免把有限流体域的回弹带到后轮前。
    spread=fade(wheel-y,1.56,3.18)
    edge=fade(x,.57,1.05)
    strength*=1.-spread*(.52+.24*edge)
    x[:]+=.165*edge*spread
    # 薄水层与纹理中的水洼相连。前轴排走部分积水，后轴的水冠更矮更宽。
    z[:]=-.004+(z-.011+(z-.0217)*(-.24 if rear else .035))*near_edge*strength
    if rear:
        x[:]=x*1.073-.0475
        y[:]+=.025*np.sin(y*12.15+x*19.42)
    return v,tri

def puddle():
    nx,ny=212,451
    xx,yy=np.meshgrid(np.linspace(-1.36,1.82,nx),np.linspace(-.36,6.4,ny))
    x=xx.ravel();y=yy.ravel()
    k=np.arange(len(x)).reshape(ny,nx)[:-1,:-1].ravel()
    tri=np.vstack((np.stack((k,k+1,k+nx),1),np.stack((k+1,k+nx+1,k+nx),1))).astype('i4')
    start=.16+.146*np.sin(x*8.11)+.048*np.cos(x*17.3)+.022*np.cos(x*32.03)+.30*x*x
    end=5.16+.35*np.sin(x*4.87)+.101*np.cos(x*15.3)-.38*x*x
    wet=fade(y-start,-.16,.21)*fade(end-y,-.47,.42)*fade(x+.91-.18*np.sin(y*4.33)-.081*np.sin(y*8.73),-.26,.33)*fade(1.25-x+.13*np.sin(y*5.61)+.17*np.cos(y*1.56),-.28,.24)
    z=-.006+.0104*wet+.00011*np.sin(x*36.21+y*17.6)+.00014*np.sin(y*24.-x*37.3)
    return np.stack((x,y,z),1).astype('f4'),tri

def wake(v,front):
    # 轮下短时露出柏油，向轮迹边缘堆起细浪，随后只剩向两侧扩散的阻尼波。
    x,y,z=v.T
    level=np.zeros_like(x)
    for axle in (0,1):
        dt=np.maximum(0.,(front-axle*3.6-y)/velocity)
        lat=np.abs(x+.0475*axle)
        width=.144+.042*axle
        flat=fade(lat,width+.037,width-.034)
        pulse=fade(dt,0,.0045)*np.exp(-dt*8.22)
        groove=-.00791*flat*np.exp(-dt*3.17)*fade(dt,0,.0041)
        edge=lat-width-1.57*dt
        peak=.00371*np.exp(-np.square(edge/.047))
        wave=.00171*np.sin(81.*edge+.67*np.sin(14.8*y))*np.exp(-np.abs(edge)*5.9)
        level+=groove+pulse*(peak+wave)
    out=v.copy()
    out[:,2]+=level*fade(z,-.002,.003)
    return out

def emission(seed,rear,sign,amount=1.,long=0.):
    # 体积流量随水深起伏。初始速度按小股水流分组，保留水片破碎的纹理。
    rng=np.random.default_rng(seed)
    m=round(350*amount)
    each=67
    j=np.arange(m*each)//each
    first=rng.uniform(.154,5.52,m)
    rand=rng.random(m)
    pattern=rng.uniform(0,1,m)
    r=rng.random(m*each)
    d=first[j]+rng.normal(0,.021,m*each)
    # 水被撞向外侧和后上方。按粒径、空气阻力分别求轨迹。
    sheet=(rand[j]<.59)
    side=sign*np.where(sheet,11.2+14.53*pattern[j],2.8+7.89*pattern[j])
    side=side*rng.normal(1,.128,len(j))
    vforward=np.where(sheet,4.23+4.33*np.sin(first[j]*13.74),-3.72+7.17*pattern[j])+rng.normal(0,2.4,len(j))
    vz=np.where(sheet,3.5+2.43*np.sin(8.9*d)+2.69*pattern[j],5.36+8.02*rand[j]**3)
    vz=np.maximum(1.15,vz*rng.normal(1,.216,len(j)))
    if rear:vz*=.87
    radius=.00024+.00248*r**3.61+.00097*(r>.992)
    air=4.35+.0146/radius+rng.uniform(0,5,len(j))
    posx=sign*(.148+(rear*.048)+rng.uniform(-.008,.026,len(j)))-.0475*rear
    posy=d+np.where(sheet,.028,-.104)+rng.normal(0,.025,len(j))
    amp=fade(d,.136,.36)*(.26+.74*fade(d,5.51,4.14))*(.84 if rear else 1.)
    # 轮胎转过积水后会继续携出少量水，尾雾随行程逐渐衰减。
    extra=round(9900*amount) if long else 0
    if extra:
        dist=rng.uniform(4.7,long+4.7,extra)
        amp=np.r_[amp, .58*fade(dist,4.7,5.2)*np.exp(-(dist-4.7)/8.25)]
        radius=np.r_[radius,rng.uniform(.00041,.00205,extra)]
        d=np.r_[d,dist]
        air=np.r_[air,rng.uniform(9.,23.,extra)]
        posx=np.r_[posx,sign*rng.uniform(.01,.18,extra)-.0475*rear]
        posy=np.r_[posy,dist-rng.uniform(.12,.34,extra)]
        vz=np.r_[vz,rng.uniform(1.4,6.5,extra)]
        vforward=np.r_[vforward,rng.uniform(-12.,3.2,extra)]
        side=np.r_[side,sign*rng.uniform(.5,6.52,extra)]
    return np.stack((d+.493+3.60*rear,posx,posy,side,vforward,vz,radius,air,amp),1).astype('f4')

def init_spray(high=True):
    return np.concatenate([emission(37351+i*91+13*sign,i,sign,
                (1 if sign>0 else .28)*(1 if high else .17),28 if i else 12) for i in [0,1] for sign in [1,-1]])

def droplets(t,src,blur=0.):
    live=t-src[:,0]/velocity
    valid=(live>0)&(live<.382)&(src[:,8]>.052)
    tt=live[valid]
    _,x,y,vx,vy,vz,r,d,amp=src[valid].T
    # 解析积分线性阻力和重力；对升格时钟取曝光包络，减少近景闪点。
    p=-np.expm1(-d*tt)/d
    g=9.81/d
    z=.017+(vz+g)*p-g*tt
    c=np.stack((x+vx*p,y+vy*p,z),1)
    r=r*(.78+.56*amp)*fade(tt,.382,.146)*fade(z,.0,.028)*fade(tt,.001,.007)
    keep=(r>.00032)&(c[:,2]>0)&(c[:,0]>-1.33)
    c=c[keep];r=r[keep]
    dv=np.stack((vx,vy,vz+g),1)*np.exp(-d*tt)[:,None]
    dv[:,2]-=g
    return c,r,dv[keep]

def icosphere():
    g=(1+np.sqrt(5))/2
    v=np.array([(-1,g,0),(1,g,0),(-1,-g,0),(1,-g,0),(0,-1,g),(0,1,g),(0,-1,-g),(0,1,-g),
                (g,0,-1),(g,0,1),(-g,0,-1),(-g,0,1)],np.float32)
    tri=np.array([[0,11,5],[0,5,1],[0,1,7],[0,7,10],[0,10,11],[1,5,9],[5,11,4],[11,10,2],[10,7,6],[7,1,8],
             [3,9,4],[3,4,2],[3,2,6],[3,6,8],[3,8,9],[4,9,5],[2,4,11],[6,2,10],[8,6,7],[9,8,1]],np.int32)
    return v/np.linalg.norm(v[0]),tri
blob,triangles=icosphere()
def shapes(c,r,speed,shutter_s,models=None):
    if not len(c):return None
    # 先在同一个坐标系内用水滴速度给出快门内的拉伸，最后一次性转换到赛道切平面。
    magnitude=np.linalg.norm(speed,axis=1)
    axis=speed/np.maximum(.0001,magnitude[:,None])
    stretch=np.minimum(.0036,r*.47+magnitude*shutter_s*.27)
    if models is None:
        groups=[(slice(None),blob,triangles)]
    else:
        # 微小水点也保持圆润。特写中最大几粒投影可达十余个像素，单独使用更细的球面。
        large=r>.0017
        groups=[(~large,*models[0]),(large,*models[1])]
    verts=[];faces=[];offset=0
    for select,unit,tri in groups:
        points=c[select]
        if not len(points):continue
        heading=axis[select]
        delta=(heading@unit.T)*stretch[select,None]
        v=points[:,None,:]+unit[None,:,:]*r[select,None,None]+delta[:,:,None]*heading[:,None,:]
        ids=offset+np.arange(len(points),dtype='i4')*len(unit)
        verts.append(v.reshape(-1,3))
        faces.append((tri[None,:,:]+ids[:,None,None]).reshape(-1,3))
        offset+=v.shape[0]*v.shape[1]
    if len(verts)==1:return verts[0],faces[0]
    return np.concatenate(verts),np.concatenate(faces)

