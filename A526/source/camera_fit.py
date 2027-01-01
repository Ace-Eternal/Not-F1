"""2026-12-26 · Codex。用轮心、轮廓切点及同车多角度特征拟合针孔相机，输出 Blender 的位置和方向。"""
from pathlib import Path
import json
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation

ROOT=Path(__file__).resolve().parents[1]
REF={"Profile":("launch2",8468,5645,735,2850,3,35),
     "Collection":("launch1",8544,5696,3240,2920,2140/1420,38),
     "HeadOn":("F1-1",3840,2560,1080,1280,1700/1550,35),
     "Studio":("F1-4",3840,2560,0,0,3840/1125,35),
     "Pink":("Alpine",8270,5513,0,0,8270/1125,35),
     "Nose":("F1-3",3840,2560,0,0,3840/1125,35),
     "Crown":("F1-2",3840,2560,0,0,3840/1125,55),
     "Wake":("F1-5",3840,2560,0,0,3840/1125,35),
     "Halo":("F1-6",3840,2560,0,0,3840/1125,50),
     "Ten":("launch9",8640,5760,0,0,8640/1320,35),
     "Bow":("launch8",8494,5663,0,0,8494/1020,35),
     "Airfoil":("launch10",8640,5760,0,0,8640/1200,35),
     "Gantry":("launch7",8207,5471,0,0,8207/1200,42)}
FB,RB=-1.70,1.70
R=.35763
# 光心、向右、向上、朝前，后者三向量均在工程的 Y 向上坐标中。
def camera(params):
    x,y,z,yaw,pitch,tilt,f=params
    v=Rotation.from_euler('YXZ', [yaw,pitch,tilt],degrees=True).as_matrix()
    return np.array([x,y,z]),v[:,0],v[:,1],-v[:,2],f

def project(name,params,points):
    file,w,h,px,py,scale,_=REF[name]
    c,r,u,d,f=camera(params)
    q=np.array(points)-c
    return (np.stack((q@r,-q@u),axis=-1)/np.maximum((q@d)[...,None],.005)*w*f/36+[w/2-px,h/2-py])/scale

def unproject(name,params,pixels,fixed,at):
    file,w,h,px,py,scale,_=REF[name]
    c,r,u,d,f=camera(params)
    uv=(np.array(pixels)*scale-[w/2-px,h/2-py])*36/(w*f)
    a=d+r*uv[...,0:1]-u*uv[...,1:2]
    return c+a*((at-c[fixed])/a[...,fixed:fixed+1])

def tyre(s,fr):
    z=FB if fr else RB
    x=.789 if fr else .755
    w=.161 if fr else .195
    t=np.linspace(0,np.pi*2,144)
    rings=[]
    for off,rad in [(0,R),(.72,R-.003),(.84,R-.014),(.965,R-.031),(1,R-.079)]:
        for k in (-1,1):rings.extend(np.stack([np.full_like(t,s*(x+off*w*k)),R+rad*np.cos(t),z+rad*np.sin(t)],axis=1))
    return np.array(rings)

TYRES={key:tyre(*key) for key in [(-1,True),(1,True),(-1,False),(1,False)]}
FHub=(-.909,R,FB)
RHub=(-.897,R,RB)
# 标注坐标保留在研究裁幅，渲染自动换算回无裁切的原图。
initial={
 'Profile':[-8.26, .48, .33,-90,6.6,0,35.5],
 'Collection':[0,2.08,-8.20,180,-5.9,0,38],
 'HeadOn':[0,.74,-6.88,180,3.3,0,35],
 'Studio':[-6.1,.66,-7.6,219,6.3,0,35],
 'Pink':[-5.55,1.19,-8.1,214,3.3,0,35],
}
tyre_marks={
 'Profile':[(-1,True,[252,206,536,475]),(-1,False,[1517,208,1798,475])],
 'HeadOn':[(1,True,[136,220,411,699]),(-1,True,[1142,214,1420,694])],
 'Collection':[(1,True,[106,506,355,1080]),(-1,True,[1099,505,1350,1080]),(1,False,[288,235,None,None]),(-1,False,[None,237,1179,None])],
 'Studio':[(-1,True,[445,490,552,600]),(-1,False,[748,488,833,571]),(1,True,[328,488,None,None])],
 'Pink':[(-1,True,[495,467,593,577]),(-1,False,[736,436,807,516]),(1,True,[343,455,None,None])],
}
LAND={
 'Profile':[(FHub,[380,340]),(RHub,[1663,342])],
 'HeadOn':[], 'Collection':[],
 'Studio':[(FHub,[510,546]),(RHub,[810,529])],
 'Pink':[(FHub,[558,524]),(RHub,[789,476])],
}
def fit(name,extra=(),diagnostic=False):
    start=initial[name]
    markers=LAND.get(name,[])+list(extra)
    def residual(par,report=False):
        error=[]
        for s,fr,target in tyre_marks.get(name,[]):
            q=project(name,par,TYRES[(s,fr)])
            box=[*q.min(0),*q.max(0)]
            if report: print('box',np.round(box,1),target)
            for a,b in zip(box,target):
                if b is not None:error.append((a-b)/(3.4 if name in ['Profile','HeadOn','Collection'] else 1.5))
        if markers:
            q=project(name,par,[r[0] for r in markers])
            for a,m in zip(q,markers):
                if report: print('key',np.round(a,1),m[1],np.round(a-m[1],1))
                error.extend((a-m[1])/(m[2] if len(m)>2 else 1.4))
        error.append((par[-1]-start[-1])/(.65 if name in ('Pink','Profile','Collection','Studio','Bow','Airfoil','Ten','Gantry') else 3.5))
        error.append((par[5]-start[5])/.8)
        return error
    opt=least_squares(residual,start,loss='soft_l1',f_scale=2,max_nfev=800)
    print(name,np.round(opt.x,4),'cost',round(opt.cost,2))
    if diagnostic:residual(opt.x,True)
    return opt.x

def save(cams,path):
    out={}
    for n,p in cams.items():
        c,r,u,d,f=camera(p)
        out[n]=dict(file=REF[n][0],params=list(p),position=c.tolist(),up=u.tolist(),forward=d.tolist(),lens=f,aspect=REF[n][1]/REF[n][2])
    Path(path).write_text(json.dumps(out,indent=2),encoding='utf8')

if __name__=='__main__':
    cams={name:fit(name,diagnostic=True) for name in initial}
    save(cams,ROOT/'work/fit.json')
