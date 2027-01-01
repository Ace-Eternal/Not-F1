"""2026-12-26 · Codex。装配金属、歧管焊道与冷却芯的 glTF 金属度、法线和色彩图。"""
from pathlib import Path
import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
T=ROOT/'textures'

def save(key,a,step=1.):
    arr=(np.rint(np.clip(a,0,255)/step)*step).clip(0,255).astype('uint8')
    Image.fromarray(arr).save(T/(key+'.png'),compress_level=8)

def tangent(key,h,dx,dy):
    a=(np.roll(h,1,1)-np.roll(h,-1,1))/(2*dx)
    b=(np.roll(h,-1,0)-np.roll(h,1,0))/(2*dy)
    n=np.stack((a,b,np.ones_like(b)),axis=-1)
    n/=np.linalg.norm(n,axis=-1,keepdims=True)
    save(key+'_N',127.5*(n+1))

def orm(key,rough,metal):
    save(key+'_MR',255*np.stack((np.ones_like(rough),rough,metal),axis=-1))

def assembled():
    # 源贴图保留污痕、压字和密封件的暗部。只在剥开的内部件上压缩铸件的亮度。
    x=np.asarray(Image.open(T/'Source12.png').convert('RGB').resize((1024,1024),Image.Resampling.LANCZOS),dtype=np.float32)/255
    light=x.mean(2)
    k=np.clip((light-.27)/.29,0,1)
    gold=np.clip((x[:,:,0]-x[:,:,2]-.047)*4.5,0,1)
    # 紫色套环保留色相并加深，以便与新增阳极环衔接。
    sleeve=(x[:,:,0]>.305)&(x[:,:,1]<x[:,:,0]*.46)&(x[:,:,2]>.37)
    x[sleeve]=.25*x[sleeve]+[.207,.213,.236]
    r=.49-.097*k-.043*gold+.062*(.8-light)
    metal=.12+.607*k+.097*gold
    metal[sleeve]=.705
    tone=(.91-.248*k)[...,None]
    save('Casting',x*tone*np.array([255,252,249],np.float32),2.)
    orm('Casting',np.round(r*42)/42,np.round(metal*32)/32)

def header():
    # 焊接位置取自原图 12 号图集的 y 坐标。原路径各缸长度不同，共用同一条色带。
    w,h=256,1024
    f=np.float32
    x=np.arange(w,dtype=f)[None,:]*(2*np.pi/w)
    v=1498+(np.arange(h,dtype=f)[:,None]+.5)*(544/h)
    d=v+.57*np.sin(x*3+.21)+.31*np.cos(x*2+.003*v)+.18*np.cos(x*7-.021*v)
    edge=np.stack([d-p for p in [1637.,1737.,1892.]])
    weld=np.min(np.abs(edge),axis=0)
    warm=.14*np.cos(x+v*.097)+.23*np.sin(3*x+v*.022)+.132*np.cos(7*x+.041*v)
    straw=.315+.151*np.sin(.039*v)+.16*np.sin(2*x+.018*v)+.167*np.cos(x-.051*v)
    frost=(.73+.29*warm)*np.exp(-((weld-4.42+1.91*warm)/(4.78+1.87*warm))**2)
    inner=np.exp(-((weld-2.37)/2.22)**2)
    bead=np.exp(-(weld/.866)**2)
    tint=(.69+.21*warm)*np.exp(-((weld-11+3*warm)/7.72)**2)
    swirl=np.clip(.1+np.cos(.071*v+2.3*np.sin(x))*.13+warm*.165,0,.365)
    ripple=np.cos(57*x-weld*3.2)+.39*np.cos(58*x-weld)
    roll=.72*np.sin(v*3.74+.3*np.sin(2*x))+.91*np.cos(v*2.1+.167*np.sin(5*x))
    bright=166+19*warm+9*straw+1.8*roll+bead*(24+17*ripple)
    red=bright-52*frost+6*tint-156*swirl
    green=bright-14-15*straw-40*frost-13*inner-22*tint-102*swirl
    blue=bright-29-38*straw+7*frost-3*inner-46*tint-12*swirl
    save('Primaries',np.stack([red,green,blue],2))
    tangent('Primaries',bead*(.33+.122*ripple)+.003*roll+.009*np.cos(73*x+v*.017),169/w,544/h)
    orm('Primaries',.352+.019*warm-.054*bead+.033*frost+.013*roll,.827+.037*straw-.07*inner)

def cooler():
    # 平面交错翅片和压槽宽度以毫米在真实芯面展开。粗格栅另做几何。
    v,u=np.mgrid[0:256,0:256].astype(np.float32)/256
    x,y=u*16,v*4
    row=np.floor(y)
    q=2*np.pi*(x+.5*row)
    p=2*np.pi*y
    channel=np.power((1+np.cos(p))*.5,30)
    foil=np.power((1+np.cos(q+.21*np.sin(p)))*.5,5)*(1-channel)
    fold=.10*np.cos(q*.5)*np.sin(p)
    value=42+68*foil+97*channel-14*fold
    save('Louvres',np.stack([value*.957,value*.981,value*1.014],-1))
    tangent('Louvres',.27*foil+.48*channel+fold,.125,.125)
    orm('Louvres',.513-.099*foil-.172*channel,.58+.205*foil+.273*channel)

def secondary():
    # 中段热色从汇流处的暗钢、琥珀色过渡到出口侧的蓝灰和积热钛色。
    v,u=np.mgrid[:1024,:256].astype('f')
    angle=(u+.5)*(2*np.pi/256)
    axial=902+(v+.5)*(900/1024)
    shade=.7*np.sin(2*angle+.016*axial)+.3*np.cos(8*angle+axial*.034)
    heat=axial+4*shade
    profile=np.array([[898,57,54,54],[1090,90,76,65],[1195,114,103,101],
            [1306,106,93,91],[1395,123,105,83],[1465,141,119,94],
            [1570,109,87,82],[1630,83,77,101],[1685,77,84,105],
            [1724,91,96,103],[1767,128,109,91],[1791,63,57,56],[1805,62,56,57]])
    surface=np.stack([np.interp(heat,profile[:,0],q) for q in profile.T[1:]],axis=-1)
    ring=np.cos(2.67*axial+.17*np.sin(5*angle))
    delta=np.min(np.stack([np.abs(axial-z) for z in (1195.,1365.,1571.5,1695.5)]),axis=0)
    arc=np.exp(-(delta/1.13)**2)
    ripple=np.cos(angle*61.0+delta*3.801)
    stain=np.exp(-((delta-3.13)/2.79)**2)
    noise=np.random.default_rng(137).normal(0,1,delta.shape)
    grain=5.61*shade+1.9*noise+1.12*ring
    surface+=grain[:,:,None]+(arc*(33+12*ripple))[:,:,None]
    surface-=stain[:,:,None]*[21,14,-2]
    save('Secondary',surface)
    tangent('Secondary',.003*ring+.015*noise+(.39+.24*ripple)*arc,1.12,.88)
    orm('Secondary',.362+.029*shade-.077*arc+.019*noise,.792+.015*ring)

if __name__=='__main__':
    assembled()
    header()
    cooler()
    secondary()
    print('Casting / Primaries / Louvres / Secondary · 11 PBR maps')
