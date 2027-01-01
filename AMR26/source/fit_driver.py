"""Codex 2026-12-26 · 仅本地测试 Racecraft 车手，无纹理，无任何车手网格写入成品。"""
from inspect_asset import *
j,_,get=load('Racecraft/car.glb')
for name in ('driver','helmet'):
    node=next(x for x in j['nodes'] if x['name']==name)
    m=j['meshes'][node['mesh']]
    for angle,idx in [(0,None),(-2.16,0),(2.16,3)]:
        v=[];t=[]
        for p in m['primitives']:
            x=get(p['attributes']['POSITION']).copy()
            t.append(get(p['indices']).reshape(-1,3).astype(int)+sum(map(len,v)))
            if idx!=None:
                targets=[get(a['POSITION']) for a in p['targets']]
                x+=targets[idx]
                if name=='driver':
                    # 末两目标是正负 90 度增量，分解为正切与向心向量。
                    plus,minus=targets[-2:]
                    tangent,radial=(plus-minus)*.5,(plus+minus)*.5
                    x+=tangent*np.sin(angle)+radial*(1-np.cos(angle))
                    weight=np.clip(np.linalg.norm(radial[:,:2],axis=1)/.085,0,1)
                    x[:,0]-=weight*.02085*np.sin(angle)
                    x[:,1]+=weight*.02085*(np.cos(angle)-1)
            x=x[:,[0,2,1]]*[1,-1,1]+[0,.2204,0]
            v.append(x)
        np.savez('work/'+name+str(idx)+'.npz',v=np.concatenate(v),t=np.concatenate(t))
