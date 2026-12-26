"""2026-12-26 · Codex。拟合原型轮辋、方向盘和后翼，并固化源面归属。"""
from pathlib import Path
import csv
import json
import hashlib
import numpy as np
from PIL import Image
from parts import ROOT, source, file

SCALE = .785
OFFSET = np.array([0., -.028, 0.])
# 原限位块穿过闭合翼片。沿安装座后下方平移，保留独立刚体及其逆变换。
STOPS = {5: 'StopL', 6: 'StopC', 7: 'StopR'}
NAMES = {50:'FL',51:'FL',52:'FL',53:'FL',54:'FL',55:'FL',56:'FL',57:'FL',58:'FL',
         **{i:'FR' for i in range(59,68)},**{i:'RR' for i in range(68,75)},
         **{i:'RL' for i in range(87,94)}}
RIMS = {'FL':(54,58,55), 'FR':(63,67,64), 'RL':(88,91,89), 'RR':(69,73,70)}
def load(k):
    with np.load(ROOT/f'work/{k:02d}.npz') as data:
        return {key:data[key] for key in data.files}
def points(k):
    return load(k)['pos'].astype('d')*SCALE+OFFSET
def fit(tag):
    """胎冠重复径向截面给轴向初值，独立轮辋等深环作最小二乘圆拟合。"""
    rim, tread, lid = RIMS[tag]
    p=points(tread)
    sign=-1 if tag[1]=='L' else 1
    _,_,vectors=np.linalg.svd(p-p.mean(0),full_matrices=False)
    axis=vectors[-1]*np.sign(vectors[-1,0])*sign
    tangent=np.cross([0.,0.,sign],axis)
    tangent/=np.linalg.norm(tangent)
    basis=np.stack([axis,tangent,np.cross(axis,tangent)*sign]).T
    def rings(k):
        q=points(k)@basis
        slices=np.round(q[:,0],4)
        circles=[]
        for d in np.unique(slices):
            v=np.unique(q[slices==d,1:],axis=0)
            if len(v)<30:continue
            c=np.linalg.lstsq(np.c_[2*v,np.ones(len(v))],(v*v).sum(1),rcond=None)[0][:2]
            r=np.linalg.norm(v-c,axis=1)
            if r.std()<.00016 and np.ptp(v,axis=0).min()>.14:
                circles.append([d,*c,np.mean(r),np.std(r),len(v)])
        return np.asarray(circles)
    tr=rings(tread)
    # 后轮两侧原轮辋倾角不一致，按端面法线建立独立坐标，不能用胎面轴直接切片。
    tire_basis=basis.copy()
    rim_norm=load(rim)['norm'].astype('d')
    face=rim_norm[(rim_norm[:,0]*sign>.995)&(np.abs(rim_norm[:,2])<.001)]
    normal=np.median(face,axis=0)
    angle=np.radians(round(np.degrees(np.arctan2(normal[1],abs(normal[0]))),1))
    basis=np.array([[sign*np.cos(angle),-sign*np.sin(angle),0],[np.sin(angle),np.cos(angle),0],[0,0,1]])
    rr=rings(rim)
    assert len(tr)>3 and len(rr)>0,(tag,rr,tr)
    middle=(p@basis[:,0]).mean()
    rim_center=basis@np.r_[middle,np.median(rr[:,1:3],axis=0)]
    radial=(rim_center@tire_basis)[1:]
    ctr=np.r_[np.mean([min(p@axis),max(p@axis)]),radial]
    center=ctr@tire_basis.T
    delta=np.median(tr[:,1:3],axis=0)-radial
    return dict(center=center.tolist(),axis=axis.tolist(),camber_deg=float(np.degrees(np.arcsin(axis[1]))),
        tread_radius=float(np.linalg.norm((p@tire_basis)[:,1:]-radial,axis=1).max()),
        rim_circles=len(rr),rim_camber_deg=float(np.degrees(angle)),rim_fit_rms_mm=float(np.sqrt(np.mean(rr[:,4]**2))*1000),
        tread_center_offset_mm=(1000*delta).tolist(),cover_max=float(max(points(lid)@axis)-ctr[0]))
def classify(k,j,m):
    if k in NAMES:
        t=NAMES[k]
        if m in (23,24,2):return '转向节、轮上导流与标识','King'+t,'保留'
        if m==26:return '封闭式外罩','Carrier'+t,'保留'
        if m==22:return '制动罩与内部制动件','King'+t,'重制'
        return {25:'前轮辋',30:'后轮辋',27:'中央锁紧件',28:'胎侧',29:'胎冠',31:'内胎侧'}[m],'Carrier'+t,'重制'
    if k in (97,98):return ('活动片贴花' if k==97 else 'DRS 活动片'),'RearFlap','保留'
    if k==96:return 'DRS 连杆','Actuator','重制'
    if k in (155,156):return '换挡拨片','Paddle'+('L' if k==155 else 'R'),'保留'
    if 139<=k<=153:return '转速光导',f'Rev{LED_ORDER[k]:02d}','保留'
    if 109<=k<=161:return '方向盘、金属件、仪表及标识','Rack','保留'
    if k in (163,165):return '反光镜面','Chassis','保留'
    if 75<=k<=86:return '悬架连杆','Chassis','保留'
    if k in (175,176,177):return '固定前翼及鼻锥','Chassis','保留'
    if k==99 and j in STOPS:return 'DRS 固定限位块',STOPS[j],'保留'
    if k in (95,99,102):return '固定主翼、端板与支座','Chassis','保留'
    if k in (7,100,101):return '灯组','Chassis','保留'
    if k==94:return '排气外管','Chassis','保留'
    if k in (43,44,172):return '原车束带与锁扣','Harness','保留'
    if k in (3,4,5,6):return 'Halo 与贴花','Chassis','保留'
    if 19<=k<=49 or k in (162,173):return '驾驶舱、线束与内饰','Chassis','保留'
    if m==24:return '荧光黄 44','Chassis','保留'
    if m==2:return '车身贴花','Chassis','保留'
    return ('车身与底板' if m==1 else source.j['materials'][m]['name']),'Chassis','保留'
LED_ORDER={k:j for j,k in enumerate(sorted(range(139,154),key=lambda i:points(i)[:,0].mean()))}
def main():
    corners={tag:fit(tag) for tag in RIMS}
    wheel=points(158)
    grips=[]
    for sign in [-1,1]:
        zone=wheel[(wheel[:,0]*sign>.112)&(abs(wheel[:,1]-.558)<.022)]
        grips.append(((zone.min(0)+zone.max(0))/2).tolist())
    # 由左右把手及原车转向轴定位，打印区、拨片和手指都使用这个局部坐标。
    tube=points(162)
    rack=[0.,float((tube[:,1].min()+tube[:,1].max())*.5),float(np.mean(grips,axis=0)[2]-.006)]
    drs=points(98)
    outer=drs[np.abs(drs[:,0])>.498]
    rear=[0.,float(outer[:,1].max()-.0078),float(outer[:,2].max()-.007)]
    sensors={str(k):{'center':((points(k).min(0)+points(k).max(0))/2).tolist(),
        'normal':load(k)['norm'].mean(0).tolist()} for k in (163,165)}
    spec=dict(scale=SCALE,offset=OFFSET.tolist(),wheels=corners,mirrors=sensors,
              rack=rack,grips=grips,hinge=rear,led_order=LED_ORDER)
    spec['wheelbase']=np.mean([corners['R'+s]['center'][2]-corners['F'+s]['center'][2] for s in 'LR'])
    spec['seat_fit']={'translation':[0,-.050,.086],'scale':[.66,1.,1.]}
    origins={'Chassis':[0,0,0],'Harness':[0,-.050,.086],'RearFlap':rear,'Rack':rack,'Actuator':[0,.932,1.979]}
    for t,v in corners.items():
        for key in ('King','Carrier'):origins[key+t]=v['center']
    for k,j in LED_ORDER.items():origins[f'Rev{j:02d}']=points(k).mean(0).tolist()
    for s in (-1,1):origins['Paddle'+('L' if s<0 else 'R')]=[s*.064,.579,-.898]
    spec['stop_seats']={}
    stock=load(99)
    for island,node in STOPS.items():
        faces=stock['tri'][stock['index']==island]
        xyz=points(99)[np.unique(faces)]
        center=(xyz.min(0)+xyz.max(0))*.5
        dy=.001125 if island==6 else .00218
        shift=[0.,-dy,dy]
        origins[node]=(center+shift).tolist()
        spec['stop_seats'][node]=dict(island=island,center=center.tolist(),translation=shift)
    spec['origins']=origins
    rows=[];count=0;kept=0;used={}
    for k,mesh in enumerate(source.j['meshes']):
        m=mesh['primitives'][0]['material']
        data=load(k)
        for j in np.unique(data['index']):
            ids=np.flatnonzero(data['index']==j)
            q=data['pos'][data['tri'][ids]].reshape(-1,3)
            name,node,act=classify(k,int(j),m)
            count+=len(ids)
            if act=='保留':kept+=len(ids)
            used.setdefault(str(k),[name,node,act,m])
            rows.append([k,j,m,source.j['materials'][m]['name'],len(ids),
                *np.rint(np.r_[q.min(0),q.max(0)]*1000).astype(int),name,node,
                ' '.join(f'{v:.8f}' for v in origins[node]),act])
    assert len(used)==180 and count==350614
    with (ROOT/'checks/parts.csv').open('w',encoding='utf-8-sig',newline='') as fp:
        out=csv.writer(fp)
        out.writerow('网格 区域 材质号 材质名 面数 X小 Y小 Z小 X大 Y大 Z大 部件 父级 轴心_米 处理'.split())
        out.writerows(rows)
    spec.update(source_sha256=hashlib.sha256(file.read_bytes()).hexdigest(),parts=used,faces=count,
                retained=kept,regions=len(rows),units='缓存毫米边界，拟合轴和支点为米，游戏 Y 向上')
    (ROOT/'checks/calibration.json').write_text(json.dumps(spec,ensure_ascii=False,indent=2),encoding='utf-8')
    maps={}
    for p in sorted((ROOT/'textures').glob('*.png')):
        if p.stem.startswith('normal') or p.stem[-2:].isdigit() and p.stem[-3]=='_':
            maps[p.name]=[Image.open(p).size,hashlib.sha256(p.read_bytes()).hexdigest()]
    assert len(maps)==73
    (ROOT/'checks/maps.json').write_text(json.dumps(maps,indent=2))
    print('W14',len(rows),count,kept,round(spec['wheelbase'],7),rack,grips,rear)
    for t,v in corners.items():print(t,v)
if __name__=='__main__':main()
