"""2026-12-26 · Codex。复用现有 Sidewall 白字图，在定妆状态填平掉色，再制作可平铺的轮盘微表面。"""
from io import BytesIO
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter,grey_closing,minimum_filter
from PIL import Image

TEX=Path(__file__).resolve().parents[1]/'textures'

def write(name,a):
    buffer=BytesIO()
    Image.fromarray(np.rint(a).clip(0,255).astype(np.uint8)).save(buffer,format='PNG',compress_level=5)
    (TEX/(name+'.png')).write_bytes(buffer.getvalue())

def transfer():
    pix=np.array(Image.open(TEX/'Sidewall.png').convert('RGB'))
    before=np.clip((pix[:,:,0].astype('f')-34)/203,0,1)
    # 限于右下方 P ZERO 字块，保留胎体纹路、条形码及边缘抗锯齿。
    area=pix[1090:2018,1150:2015].astype('f')
    y,x=np.ogrid[-4:5,-4:5]
    ink=np.clip((area[:,:,0]-34)/201,0,1)
    closed=grey_closing(ink,footprint=x*x+y*y<=16)
    fill=np.maximum(ink,closed)[:,:,None]
    color=area*(1-fill)+np.array([237,244,253])*fill
    pix[1090:2018,1150:2015]=np.rint(color).clip(0,255)
    # 原始复合贴花抗锯齿边缘仍可能混有少量红黄，按原亮度转换为冷白。
    warm=(pix[:,:,0]>pix[:,:,2])|(pix[:,:,1]>pix[:,:,2])
    val=pix[warm].astype('f')
    y=val@np.array([.35,.50,.15])
    pix[warm]=np.rint(y[:,None]*np.array([.97,1,1.035])).clip(0,255)
    # 比较原尺寸投影后，收窄原有字脚与棋盘格。保留认证图形和码条尺寸。
    y,x=np.ogrid[:2048,:2048]
    angle=np.arctan2(x-1023.5,1023.5-y).astype('f')
    width=np.zeros_like(angle)
    width[(-1.2<angle)&(angle<-.48)]=1.32
    width[((-2.82<angle)&(angle< -1.69))|((-.08<angle)&(angle<1.108))]=1.77
    width[(angle>1.665)&(angle<2.945)]=2.42
    ink=np.clip((pix[:,:,0].astype('f')-34)/203,0,1)
    smaller=ink.copy()
    y,x=np.ogrid[-3:4,-3:4]
    for j in range(1,4):
        low=minimum_filter(ink,footprint=x*x+y*y<=j*j+.5)
        weight=np.clip(width-j+1,0,1)
        smaller=smaller*(1-weight)+low*weight
    mask=ink>smaller
    a=((ink[mask]-smaller[mask])/np.maximum(ink[mask],.001))[:,None]
    pix[mask]=np.rint(pix[mask]*(1-a)+np.array([25,26,29])*a)
    assert np.all(np.maximum(pix[:,:,0],pix[:,:,1])<=pix[:,:,2])
    write('A526_PZero',pix)
    # 将干净新胎的白墨边缘同步到旧胎的高度梯度和粗糙度，避免掠射光下留有磨损残影。
    diff=smaller-before
    rough=np.array(Image.open(TEX/'Sidewall_R.png'),dtype='f')
    write('A526_PZero_R',rough-32*diff)
    normals=np.array(Image.open(TEX/'Sidewall_N.png'),dtype='f')
    dy,dx=np.gradient(gaussian_filter(diff,.54))
    normals[:,:,0]-=61.4*dx
    normals[:,:,1]+=60.1*dy
    fix=(np.abs(dx)+np.abs(dy))>.0003
    nxy=normals[fix,:2]-127
    normals[fix,2]=127+np.sqrt(np.maximum(0,128**2-(nxy*nxy).sum(1)))
    write('A526_PZero_N',normals)

def graphite():
    seed=np.random.default_rng(52610)
    size=(512,512)
    def field(sigma):
        z=gaussian_filter(seed.normal(size=size),sigma,mode='wrap')
        return z/z.std()
    # 大面积微弱的压制斑驳与半毫米内细粒，法线、基色和粗糙度保持相关。
    grains=field(.73)
    cast=field(2.14)
    flow=field(11.3)
    spec=field(.67)
    level=42.8+4.75*grains+1.9*cast+.54*flow+1.65*spec
    write('RimGrain',np.stack((level*.97,level*1.05,level*1.145),axis=2))
    write('RimGrain_R',96+grains*8.1+cast*3.15+flow*1.7-spec*12.6)
    height=.036*grains+.028*cast+.014*flow
    x=np.roll(height,-1,axis=1)-np.roll(height,1,axis=1)
    y=np.roll(height,-1,axis=0)-np.roll(height,1,axis=0)
    vector=np.stack((-x,y,np.ones_like(x)),axis=2)
    vector/=np.linalg.norm(vector,axis=2,keepdims=True)
    write('RimGrain_N',127.5+127.5*vector)

def slick():
    # 胎冠的周向细纹来自项目原图。胎肩两侧对齐侧壁的反照率、粗糙度及法线统计量。
    src=np.array(Image.open(TEX/'Slick.png').convert('RGB'),dtype='f')
    rough=np.array(Image.open(TEX/'Slick_R.png').convert('L'),dtype='f')
    normal=np.array(Image.open(TEX/'Slick_N.png').convert('RGB'),dtype='f')
    v=np.linspace(0,1,len(rough),dtype='f')[:,None]
    q=np.minimum(1,np.minimum(v,1-v)/.133)
    fade=q*q*(3-2*q)
    side=(src-src.mean(1,keepdims=True))*.61+np.array([31,31.6,33.06],dtype='f')
    belt=src*.70+np.array([7.5,7.8,8.55],dtype='f')
    out=side+(belt-side)*fade[:,:,None]
    assert np.all(np.maximum(out[:,:,0],out[:,:,1])<=out[:,:,2])
    write('A526_Slick',out)
    edge=147.5+(rough-rough.mean(1,keepdims=True))*.23
    write('A526_Slick_R',edge+(120+(rough-112)*.68-edge)*fade)
    nx=(normal[:,:,0]-127.5)*(.55+.45*fade)
    ny=(normal[:,:,1]-127.5)*(.31+.69*fade)
    nz=np.sqrt(np.maximum(0,127.5**2-nx*nx-ny*ny))
    write('A526_Slick_N',127.5+np.stack((nx,ny,nz),axis=2))

def friction():
    # 旋转方向的碳盘热轨，周向无缝，径向分层。
    seed=np.random.default_rng(180526)
    size=(512,1024)
    base=seed.normal(size=size)
    angular=gaussian_filter(base,(.72,22),mode='wrap')
    rings=gaussian_filter(seed.normal(size=(size[0],1)),(.5,0))
    band=gaussian_filter(rings,(11,0))
    pattern=base*3+angular/angular.std()*2.4+rings*4.2+band*18
    case=np.linspace(0,1,size[0])[:,None]
    level=68+pattern+6*np.exp(-((case-.34)/.17)**2)
    write('CarbonTrack',np.stack((level*1.023,level*1.009,level*.991),axis=2))
    write('CarbonTrack_R',121-1.16*pattern)
    vector=np.stack((.01*base,.046*rings+.008*pattern,np.ones_like(base)),axis=2)
    vector/=np.linalg.norm(vector,axis=2,keepdims=True)
    write('CarbonTrack_N',127.5+127.5*vector)

if __name__=='__main__':
    transfer()
    slick()
    graphite()
    friction()
