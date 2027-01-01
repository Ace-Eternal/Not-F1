"""Codex 2026-12-26 · 用UV三角形与车高、横坐标核对拆件，不移植节点坐标。"""
from inspect_asset import *
from scipy.spatial import cKDTree
from collections import Counter
base=load('work/base.glb')[0]
j,_,get=load('Racecraft/car.glb')
for i,mat in enumerate(base['materials']):
    d=np.load('work/%02d.npz'%i)
    v,t,uv,c=[d[k] for k in ('v','t','uv','c')]
    data=[];labels=[]
    for node in j['nodes']:
        pos=np.array(node.get('translation',[0,0,0]))
        for p in j['meshes'][node['mesh']]['primitives']:
            if j['materials'][p['material']]['name']!=mat['name']:continue
            a=p['attributes'];vt=get(a['POSITION'])+pos
            tr=get(p['indices']).reshape(-1,3)
            points=np.c_[get(a['TEXCOORD_0'])[tr].mean(1)*10,vt[tr].mean(1)]
            data.append(points);labels.extend([node['name']]*len(tr))
    if not data:continue
    x,y,z=v[t].mean(1).T
    q=np.c_[uv[t].mean(1)*10,x,.046-z,np.interp(y,[-2.696,-1.92,1.479,2.732],[-2.37,-1.70,1.70,2.72])]
    dist,idx=cKDTree(np.vstack(data)).query(q)
    res=np.array(labels)[idx]
    for k in np.unique(c):
        a=Counter(res[c==k])
        if list(a)==['body']:continue
        print('%02d.%04d'%(i,k),a.most_common(),round(float(np.median(dist[c==k])),4))
    print(i,Counter(res))
