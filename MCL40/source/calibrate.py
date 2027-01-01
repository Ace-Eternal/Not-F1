"""2026-12-26 · Codex。复用 W17 的轮组—铰链契约，按 MCL40 原件测量。"""
import json
from pathlib import Path
from functools import lru_cache
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
DATA=json.loads((ROOT/'checks/wheels.json').read_text(encoding='utf8'))
# 两张赛道照片拟合为 49.5 与 52.4 毫米。以共同 50 毫米为工作姿态。
RIDE=.050
LIFT=DATA['lift']-RIDE
@lru_cache(None)
def part(k):
    return dict(np.load(ROOT/f'work/{k:02}.npz'))

def geometry(k,j):
    d=part(k)
    return d['pos'][d['tri'][d['index']==j]].astype(float)+[0,LIFT,0]

def cloud(k,j):
    return np.unique(geometry(k,j).reshape(-1,3),axis=0)

def mirror(j):
    p=cloud(14,j)
    n=np.linalg.svd(p-p.mean(0),full_matrices=False)[2][-1]
    n*=np.sign(n[2])
    return dict(center=((p.min(0)+p.max(0))*.5).tolist(),normal=n.tolist(),span=np.ptp(p,axis=0).tolist())

def edge_at(k,j,x):
    f=geometry(k,j)
    a=f.reshape(-1,3)
    b=f[:,[1,2,0]].reshape(-1,3)
    good=(a[:,0]<=x)&(b[:,0]>x)
    v=b[good]-a[good]
    p=a[good]+v*((x-a[good,0])/v[:,0])[:,None]
    return p[p[:,2].argmin()]

def profile():
    m={k:v for k,v in DATA.items() if k not in ('front','rear','corners')}
    for key in ['front','rear']:
        m[key]={k:v for k,v in DATA[key].items() if isinstance(v,(int,float))}
    m.update(lift=LIFT,ride=RIDE,source_lift=DATA['lift'],rack=[0,.574+LIFT,-.641],eye=[0,.819-RIDE,-.105],service=.67,
             mirrors={t:mirror(j) for j,t in enumerate('LR')},hinges={})
    # 内、外两个站位的中翼前缘。铰线稍后移至转轴筒内。
    for sign,tag,j in [(-1,'L',19),(1,'R',20)]:
        a,b=[edge_at(3,j,sign*x) for x in (.070,.532)]
        direction=(b-a)*sign
        direction/=np.linalg.norm(direction)
        m['hinges']['FrontFlap'+tag]=dict(center=((a+b)*.5+[0,-.001,.015]).tolist(),
            axis=direction.tolist(),degrees=9.5)
    # 后翼两片上层翼以同一根尾端横轴转动，主翼和端板固定。
    hubs=[cloud(2,j) for j in (1,2)]
    p=np.mean([(q.min(0)+q.max(0))*.5 for q in hubs],axis=0)
    m['hinges']['RearFlap']=dict(center=[0,float(p[1]),float(p[2])],axis=[1.,0.,0.],degrees=27.)
    m['controls']=dict(Steer=[-18.,18.],Roll=[-36000.,36000.],Aero=[0.,1.],
                       Upshift=[0.,1.],Downshift=[0.,1.],Throttle=[0.,1.],Brake=[0.,1.],Service=[0.,1.],Clutch=[0.,1.],Rain=[0.,1.],RPM=[0.,15000.])
    return m

if __name__=='__main__':
    m=profile()
    (ROOT/'checks/axes.json').write_text(json.dumps(m,indent=2),encoding='utf8')
    print(m['hinges'],m['mirrors'])
