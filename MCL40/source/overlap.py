"""2026-12-26 · Codex。用三角形重心至另一层的真实距离区分 LOD、背面与独立表皮。"""
import numpy as np
from mathutils.bvhtree import BVHTree
from pathlib import Path
import json
base=Path(__file__).resolve().parents[1]
results=[]
for k,groups in [(0,range(6)),(11,(4,5)),(12,(5,6,30,31,47,49)),(15,[1]),(17,[0])]:
    d=np.load(base/f'work/{k:02}.npz')
    t=d['tri'];p=d['pos'];i=d['index'];u=d['uv'][t];n=d['norm'][t].mean(1)
    for j in groups:
        sel=i==j
        b=(u[:,:,1].mean(1)>1)
        for prior in (True,False):
            a=np.flatnonzero(sel&(b==prior))
            c=np.flatnonzero(sel&(b!=prior))
            other=BVHTree.FromPolygons(p.tolist(),t[c].tolist(),all_triangles=True)
            m=[other.find_nearest(pt) for pt in p[t[a]].mean(1)]
            dirs=np.array([x[1] for x in m])
            dist=1000*np.array([x[3] for x in m])
            normal=(dirs*n[a]).sum(1)
            data=dict(k=k,component=j,uv_above_1=prior,n=len(a),within_um=[int((dist<r).sum()) for r in (.001,.01,.05,.2,1,3)],
                      aligned=int(((dist<.2)&(normal>0)).sum()),mm_quantiles=np.percentile(dist,[50,90,99,100]).round(4).tolist())
            print('%02d.%03d %s'%(k,j,'+' if prior else '-'),data['n'],data['within_um'],data['aligned'],data['mm_quantiles'])
            results.append(data)
(base/'checks/overlap.json').write_text(json.dumps(dict(threshold_um=[1,10,50,200,1000,3000],layers=results),indent=2))

# 2026-12-27 · 俯视高光出现窄条时，发现 UV 跨多个平铺区的简化层。
# 00 号材质最后 920 面独占一段顶点号。逐组比较表面积、边界、法向和最近点。
d=np.load(base/'work/00.npz')
p,t,n,i=d['pos'],d['tri'],d['norm'],d['index']
split=23019
assert len(t)==23939 and t[:split].max()<t[split:].min()
areas=np.linalg.norm(np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]),axis=1)*.5
report=dict(author='Codex',date='2026-12-27',primitive=0,keep_before=split,groups={})
for group,start in [(0,21993),(1,19677),(5,19347),(23,20822),(24,21980)]:
    ids=np.flatnonzero(i==group)
    high=ids[(ids>=start)&(ids<split)]
    low=ids[ids>=split]
    tree=BVHTree.FromPolygons(p.tolist(),t[high].tolist(),all_triangles=True)
    verts=np.unique(t[low])
    dverts=np.array([tree.find_nearest(x)[3] for x in p[verts]])*1000
    hits=[tree.find_nearest(x) for x in p[t[low]].mean(1)]
    dc=np.array([h[3] for h in hits])*1000
    align=np.sum(np.array([h[1] for h in hits])*n[t[low]].mean(1),axis=1)
    def bounds(faces):
        v=p[t[faces]].reshape(-1,3)
        return np.r_[v.min(0),v.max(0)]
    item=dict(high_faces=len(high),low_faces=len(low),high_start=start,low_start=int(low.min()),
              lower_area_ratio=float(areas[low].sum()/areas[high].sum()),
              bbox_delta_mm=float(np.max(np.abs(bounds(high)-bounds(low)))*1000),
              max_vertex_distance_mm=float(np.max(dverts)),vertices=len(verts),
              same_position_5um=int((dverts<.005).sum()),
              centroid_distance_mm=np.percentile(dc,[50,90,99,100]).tolist(),
              nearest_normal_agreement=int((align>.5).sum()))
    # 前支柱的双面壁很薄，最近三角形有机会落在对壁，另查同向侧的距离。
    directed=[]
    for center,normal in zip(p[t[low]].mean(1),n[t[low]].mean(1)):
        distances=[h[3] for h in tree.find_nearest_range(center,.006) if np.dot(h[1],normal)>.45]
        directed.append(min(distances,default=1.)*1000.)
    item['oriented_within_6mm']=int(np.sum(np.asarray(directed)<6))
    report['groups'][group]=item
    print('简化层',group,len(high),len(low),item['oriented_within_6mm'],round(item['bbox_delta_mm'],3))
    assert .87<item['lower_area_ratio']<=1.01 and item['bbox_delta_mm']<4.1
    assert dverts.max()<1.35 and dc.max()<3.6
    assert item['oriented_within_6mm']>=.98*len(low)
assert sum(r['low_faces'] for r in report['groups'].values())==len(t)-split
(base/'checks/skin-layers.json').write_text(json.dumps(report,indent=2),encoding='utf8')
