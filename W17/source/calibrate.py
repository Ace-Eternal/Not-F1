"""从 W17 缓存拟合轮轴、翼片轴和镜面，生成 Blender 和游戏共用的部件表。"""
import csv, json
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
LIFT = .044
RACK = [0, .553 + LIFT, -.585]
DATA = {k: dict(np.load(ROOT / f'work/{k:02}.npz')) for k in range(29)}


def points(k, j):
    d = DATA[k]
    return d['pos'][np.unique(d['tri'][d['index'] == j])].astype(float)


def fit_rim(i):
    # 用制动盘平面给出初值，再对轮圈的两个独立外缘拟合圆心及轴线。
    p = points(11, i)
    brake = points(12, [0, 3, 1, 2][i])
    centre = brake.mean(0)
    normal = np.linalg.svd(brake-centre)[2][-1]
    normal *= np.sign(normal[0])
    v = p-centre
    radial = np.linalg.norm(v - (v@normal)[:, None]*normal, axis=1)
    rings = []
    for sign in (-1, 1):
        d = sign*(v@normal)
        band = p[(d > d.max()-.001) & (radial > .244)]
        assert len(band) >= 50
        mid = band.mean(0)
        axes = np.linalg.svd(band-mid)[2][:2]
        u = (band-mid)@axes.T
        a, b, _ = np.linalg.lstsq(np.c_[2*u, np.ones(len(u))], (u*u).sum(1), rcond=None)[0]
        rings.append(mid + np.array([a, b])@axes)
    n = rings[1]-rings[0]
    angle = np.arctan2(n[1], n[0])
    origin = np.mean(rings, axis=0)
    assert abs(n[2]) < .0003 and abs(np.dot(normal,n)/np.linalg.norm(n)) > .99999
    return dict(center=origin.tolist(), angle=float(angle), half_span=float(np.linalg.norm(n)*.5))


def plane(k):
    p = DATA[k]['pos'].astype(float)
    c = (p.min(0)+p.max(0))*.5
    n = np.linalg.svd(p-p.mean(0))[2][-1]
    n *= np.sign(n[2])
    return dict(center=(c+[0,LIFT,0]).tolist(), normal=n.tolist())


def profile():
    rims = dict(zip(['FL','FR','RL','RR'], map(fit_rim, range(4))))
    def pair(axle):
        a,b = [rims[axle+tag] for tag in 'LR']
        x,y,z = np.mean([np.abs(m['center']) for m in (a,b)], axis=0)
        return dict(x=x,y=y,z=z*(-1 if axle=='F' else 1),
                    camber=(b['angle']-a['angle'])/2 if axle=='F' else 0.)
    front,rear = pair('F'),pair('R')
    # 右后胎的额外面由左右胎壁组成，验证全部顶点，避免把胎标重复一层。
    rr=points(14,0)
    opposite=np.vstack([points(14,2),points(13,1),points(13,3)])*[-1,1,1]
    error=max(cKDTree(a).query(b)[0].max() for a,b in [(rr,opposite),(opposite,rr)])
    assert len(rr)==len(opposite) and error < .000003
    hinges={}
    for s,j in [(-1,13),(1,14)]:
        p=points(4,j)
        # 取内外端前缘的弦线方向，两个半翼按各自后掠角转动。
        edges=[]
        for x in (.09,.55):
            q=p[np.abs(abs(p[:,0])-x)<.025]
            edges.append(q[q[:,2].argmin()])
        axis=(edges[1]-edges[0])*s
        axis/=np.linalg.norm(axis)
        origin=np.mean(edges,axis=0)+[0,LIFT,0]
        hinges['FrontFlap'+('L' if s<0 else 'R')]=dict(center=origin.tolist(),axis=axis.tolist(),degrees=8.)
    # 取成对后翼支座的半高和尾侧端面作横轴锚点，按毫米精度给出轴线。
    anchors=[]
    for j in (30,31):
        p=points(3,j)
        lo,hi=p.min(0),p.max(0)
        anchors.append(np.round([*(lo[:2]+hi[:2])*.5,hi[2]],3))
    axis=anchors[1]-anchors[0]
    axis/=np.linalg.norm(axis)
    origin=np.mean(anchors,axis=0)+[0,LIFT,0]
    assert origin[0]==0 and np.allclose(axis,[1,0,0])
    hinges['RearFlap']=dict(center=[0,float(origin[1]),float(origin[2])],axis=axis.astype(int).tolist(),degrees=16.)
    return dict(lift=LIFT, kingpin_inset=.128, kingpin_trail=.024, rack=RACK, rims=rims,front=front,rear=rear, wheelbase=rear['z']-front['z'],
                rear_right=dict(vertices=len(rr),delta_faces=1330,max_error_m=error),
                mirrors={'L':plane(7),'R':plane(10)},hinges=hinges)


def classify(k,j,p):
    x,y,z=p.min(0)
    X,Y,Z=p.max(0)
    side='L' if x+X<0 else 'R'
    tag=('F' if z+Z<0 else 'R')+side
    if k==11:
        if j<8 or 16<=j<32:
            return 'Carrier'+tag,'Forged rim' if j<4 else 'Dish and inserts'
        return 'Carrier'+tag,'Rebuilt centre lock and valve'
    if k==12:return 'Spin'+tag,'Rebuilt rotor'
    if k in (13,14):return 'Carrier'+tag,'Rebuilt slick and sidewalls' if k==14 else 'Rebuilt sidewall'
    if k==3 and j in (51,52,54,55):return 'Carrier'+tag,'Valve witness'
    if k==24:return 'LCD','Rebuilt telemetry'
    if k==28:return f'Rev{j:02}','Rebuilt shift lens'
    if k==21 and j in (2,3):return 'Rack','Clutch carbon'
    if k>=19:
        return 'Rack',{19:'Grip and controls',20:'Control labels',21:'Wheel carbon',
                       22:'Marshal lights',23:'Shift bar',25:'ERS red',26:'ERS green',27:'Status' }[k]
    if k in (7,10):return 'Chassis','Mirror '+side
    if k==5:return 'Chassis',('Centre lamp' if j==0 else 'Rear strip '+side if j in (3,4) else 'Mirror LED '+side)
    if k==6:return 'Chassis','Race number 63'
    if k==15:return 'Chassis','Belt hardware'
    if k==16:return 'Chassis','Harness'
    if k==17:return 'Chassis','Camera identifier'
    if k==18:return 'Chassis','Tub laminate' if j>=2 else 'Bulkhead laminate'
    if k==9:return 'Chassis','Halo fairing'
    if k==3 and j in (25,26):return 'AeroLink','Rear actuator fork'
    if j in {1:(42,47),4:(13,14),8:(17,18),3:(8,9,79,80,91,92)}.get(k,()):
        return 'FrontFlap'+side,'Front flap print' if k==1 else 'Front flap '+side
    if j in {1:(3,4,5,6),4:(15,),8:(3,5),3:(14,15,22,23,24,29,32,42,48,84,87)}.get(k,()):
        return 'RearFlap','Rear flap print' if k==1 else 'Rear flap'
    if (k==4 and j in (1,2,3,4,11,12,58,59,63,64,65,66)) or (k==2 and 52<=j<=59):
        return 'King'+tag,'Brake shroud '+tag
    if k==1:return 'Chassis','Sponsor film'
    if k==8:return 'Chassis',{0:'Nose and monocoque',1:'Engine cover',2:'T camera',4:'Rear mainplane',6:'Endplate L',7:'Endplate R'}.get(j,'Painted trim')
    if k==0:
        if j in (6,165):return 'Column','Column extension'
        if j==16:return 'Chassis','Plank'
        return 'Chassis','Tub hardware' if z<.15 and Z<.4 else 'Powertrain and inserts'
    if k==3 and j==0:return 'Chassis','Exhaust'
    if Z<-2.0:return 'Chassis','Front mainplane and stays'
    if z>1.85:return 'Chassis','Rear wing and stays'
    if k==4 and j in (6,7):return 'Chassis','Mirror housing '+side
    if k==2 and j==0:return 'Chassis','Underfloor and diffuser'
    if k==4 and j==0:return 'Chassis','Front wing and fairing'
    if y<.64 and (Z<-1.1 or z>1.1):return 'Chassis','Suspension '+tag
    if k==3:return 'Chassis','Panel fixing' if max(X-x,Y-y,Z-z)<.016 else 'Mounts and inserts'
    return 'Chassis','Composite trim'


if __name__=='__main__':
    spec=profile()
    (ROOT/'checks/axes.json').write_text(json.dumps(spec,indent=2))
    info=json.loads((ROOT/'work/info.json').read_text())
    rows=[]
    for k,d in DATA.items():
        for j in range(int(d['index'].max())+1):
            p=points(k,j)
            group,label=classify(k,j,p)
            rows.append([k,j,info[str(k)]['name'],int(sum(d['index']==j)),group,label])
    assert sum(r[3] for r in rows)==267690
    with (ROOT/'work/ownership.csv').open('w',newline='',encoding='utf-8') as out:
        csv.writer(out).writerows(rows)
    print(len(rows),'regions',spec['front'],spec['rear'],spec['hinges'],spec['rear_right'])
