"""2026-12-26 · Codex。对照原 UV 逐片拟合漆面贴花厚度和紧固件法线，所有坐标为原件米制。"""
from pathlib import Path
from functools import lru_cache
import json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
base=Path(__file__).resolve().parents[1]
@lru_cache(None)
def data(k):return dict(np.load(base/f'work/{k:02d}.npz'))
@lru_cache(None)
def body(k):
    d=data(k)
    tri=d['tri']
    if k==0:
        # 贴花与紧固件只贴到实际参与装配的外壳，不使用原始缓存末尾的展示简模。
        tri=tri[:json.loads((base/'checks/skin-layers.json').read_text())['keep_before']]
    if k==1:tri=tri[d['index']<46]
    if k==2:tri=tri[np.isin(d['index'],(3,34))]
    return BVHTree.FromPolygons(d['pos'].tolist(),tri.tolist(),all_triangles=True)
def near(v):
    hits=[body(k).find_nearest(v) for k in (0,1,3)]
    return min(hits,key=lambda h:h[3])
def collect_hardware():
    catalog={}
    # 01.046–095 是带印刷同心圆的光学标记，上海正赛周末的图像也能辨认。保留贴纸。
    for k in (2,):
        d=data(k)
        for label in np.unique(d['index']):
            j=int(label)
            if not 53<=j<=270 or j in {155,156,164,165,166,168,169}:continue
            t=d['tri'][d['index']==j]
            p=d['pos'][np.unique(t)]
            n=Vector(d['norm'][np.unique(t)].mean(0))
            if len(t)>22 or n.length<.60:continue
            n.normalize()
            center=Vector((p.min(0)+p.max(0))*.5)
            radii=np.linalg.norm(p-np.asarray(center),axis=1)
            r=float(np.percentile(radii,86))
            if not .0023<r<.0098 or np.ptp(p@np.asarray(n))>.003:continue
            # 比较两个法向方向的顶点投影，以最近的承力面为准。
            hits=[]
            for m in [0,1,2,3]:
                for direction in [n,-n]:
                    hit,axis,_,_=body(m).ray_cast(center+direction*.004,-direction,.008)
                    if hit is not None and abs(axis.dot(n))>.48:
                        if (center-hit).length>.00015 and axis.dot(center-hit)<0:axis.negate()
                        elif (center-hit).length<=.00015 and axis.dot(n)<0:axis.negate()
                        hits.append(((center-hit).length,hit,axis,m))
            if not hits:continue
            dist,hit,axis,m=min(hits,key=lambda v:v[0])
            if dist>.0038:continue
            catalog[f'{k}.{j}']=dict(center=list(hit),normal=list(axis),radius=r,base=m,offset_mm=round(float(dist*1000),3))
    (base/'checks/fasteners.json').write_text(json.dumps(catalog,indent=2))
    print('Moulded discs',len(catalog),'aligned to parent skin')
def align_film():
    stats={}
    arrays={}
    for k in (1,4,15):
        d=data(k)
        after=d['pos'].copy()
        for label in np.unique(d['index']):
            j=int(label)
            if k==1 and not 46<=j<=95:continue
            if k==15 and j!=0:continue
            if k==4 and j in (1,17,27,33,40,71,72):continue
            t=d['tri'][d['index']==j]
            a,inv=np.unique(t,return_inverse=True)
            tri=inv.reshape(-1,3)
            p=d['pos'][a].copy()
            n=d['norm'][a]
            hits=[near(q) for q in p]
            raw=np.array([h[3] for h in hits])
            surf=np.array([list(h[0]) for h in hits])
            delta=p-surf
            signed=(delta*n).sum(1)
            allowed=(raw<(.008 if k==15 else .0028))&(signed>.000175)&(raw>.00032)&(signed>.56*raw)
            shift=delta*np.where(allowed,1.-.000219/np.maximum(raw,1.e-7),0.)[:,None]
            best=0.
            if allowed.any():
                # 考察三角重心和边中点，防止曲面在顶点之间穿入底漆。
                interior=np.array([[1/3,1/3,1/3],[.5,.5,0],[.5,0,.5],[0,.5,.5]])
                tests=np.einsum('ij,kjl->kil',interior,p[tri]).reshape(-1,3)
                v=np.einsum('ij,kjl->kil',interior,shift[tri]).reshape(-1,3)
                initial=np.array([near(q)[3] for q in tests])
                for factor in (1.,.86,.62,.4,.22):
                    distances=np.array([near(q)[3] for q in tests-factor*v])
                    if (distances<np.minimum(initial*.827,.000148)).any():continue
                    # 原边缘有时在遮罩外轻触基材。禁止产生新的相交面。
                    def crossing(points):
                        obj=BVHTree.FromPolygons(points.tolist(),tri.tolist(),all_triangles=True)
                        return set(i for k2 in (0,1,3) for i,_ in obj.overlap(body(k2)))
                    if crossing(p-factor*shift)-crossing(p):continue
                    best=factor
                    break
            adjusted=p-best*shift
            after[a]=adjusted
            final=[near(pt)[3] for pt in adjusted]
            stats[f'{k}.{j}']=dict(gain=best,moved=int(allowed.sum()) if best else 0,
                vertices=len(a),raw_mm=round(1000*float(np.median(raw)),3),final_mm=round(1000*float(np.median(final)),3))
        arrays[f'k{k}']=after
    np.savez(base/'work/film.npz',**arrays)
    (base/'checks/film.json').write_text(json.dumps(stats,indent=2))
    print('Decal surfaces',sum(v['gain']>0 for v in stats.values()),'/',len(stats), 'islands')
collect_hardware()
align_film()
