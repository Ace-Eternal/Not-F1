"""反解导出层级与外倾变换，对原始三角面按顶点、接缝和绕序复核。"""
import csv
from collections import defaultdict
import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation
from parts import GLB, ROOT, json

model=GLB(ROOT/'W17.glb')
doc=model.j
spec=json.loads((ROOT/'checks/axes.json').read_text())
groups={}
chunks=defaultdict(list)


def visit(i,world,owner=None):
    node=doc['nodes'][i]
    local=np.eye(4)
    assert 'scale' not in node and 'matrix' not in node
    local[:3,:3]=Rotation.from_quat(node.get('rotation',[0,0,0,1])).as_matrix()
    local[:3,3]=node.get('translation',[0,0,0])
    world=world@local
    if 'mesh' not in node:
        owner=node['name']
        groups[owner]=world
    k=node.get('extras',{}).get('source_index')
    if k is not None:
        for prim in doc['meshes'][node['mesh']]['primitives']:
            idx=model.access(prim['indices']).ravel()
            attrs=prim['attributes']
            pos=model.access(attrs['POSITION'])[idx]@world[:3,:3].T+world[:3,3]
            normal=model.access(attrs['NORMAL'])[idx]@world[:3,:3].T
            tex=model.access(attrs['TEXCOORD_1' if k in (2,4,18,21) else 'TEXCOORD_0'])[idx]
            if owner.startswith('Carrier'):
                # 由空载接地高度还原到原始轮圈中心，并反解左右两侧微小外倾偏差。
                rim=spec['rims'][owner[-2:]]
                local_rot=Rotation.from_rotvec([0,0,rim['angle']]).as_matrix()
                rot=groups[owner][:3,:3]@local_rot.T
                pos=(pos-groups[owner][:3,3])@rot+rim['center']
                normal=normal@rot
            else:
                pos[:,1]-=spec['lift']
                if owner=='Column':pos-=groups['Column'][:3,3]
            chunks[k].append(np.c_[pos,tex,normal].reshape(-1,3,8))
    for child in node.get('children',[]):visit(child,world,owner)


for i in doc['scenes'][doc['scene']]['nodes']:visit(i,np.eye(4))
with (ROOT/'work/ownership.csv').open(encoding='utf-8') as f:rows=list(csv.reader(f))
with (ROOT/'checks/parts.csv').open('w',encoding='utf-8-sig',newline='') as out:
    csvout=csv.writer(out)
    csvout.writerow(['网格','区域','材质','源面数','归属','零件','中立轴心X米','Y米','Z米','局部运动轴','状态'])
    for k,j,mat,count,group,label in rows:
        pivot=groups[group][:3,3]
        axis='X' if group=='AeroLink' else spec['hinges'][group]['axis'] if group in spec['hinges'] else (
            'Y' if group.startswith(('King','Paddle')) else 'X' if group.startswith(('Carrier','Spin')) else 'Z' if group in ('LCD','Rack') else '')
        csvout.writerow([k,j,mat,count,group,label,*np.round(pivot,8),axis,'重建' if label.startswith('Rebuilt') else '保留'])
assert set(chunks)=={int(row[0]) for row in rows if not row[5].startswith('Rebuilt')}
report={}
for k,arrays in sorted(chunks.items()):
    d=np.load(ROOT/f'work/{k:02}.npz')
    areas=[int(row[1]) for row in rows if int(row[0])==k and not row[5].startswith('Rebuilt')]
    faces=d['tri'][np.isin(d['index'],areas)]
    ref=np.c_[d['pos'],d['uv']*[1,-1]+[0,1],d['norm']][faces]
    actual=np.vstack(arrays)
    assert len(ref)==len(actual),(k,len(ref),len(actual))
    # 循环轮换保留三角面朝向，查找时也使用法线消除同点不同面的歧义。
    def compare(x,y):
        weights=np.array([1,1,1,1,1,.0001,.0001,.0001])
        index=cKDTree((y*weights).reshape(len(y),-1))
        nearest=np.full(len(x),np.inf)
        error=np.zeros((len(x),3))
        for j in range(3):
            current=np.roll(x,j,axis=1)
            dist,ids=index.query((current*weights).reshape(len(x),-1))
            use=dist<nearest
            delta=current[use]-y[ids[use]]
            nearest[use]=dist[use]
            error[use]=np.stack([np.linalg.norm(delta[:,:,a:b],axis=2).max(1) for a,b in [(0,3),(3,5),(5,8)]],1)
            if j==0 and nearest.max()<2e-6:break
        return error.max(0)
    pos,uv,norm=np.maximum(compare(ref,actual),compare(actual,ref))
    report[k]=dict(faces=len(actual),position_m=pos,uv=uv,normal_delta=norm)
    print(f'{k:02}',len(actual),f'position={pos:.2e} UV={uv:.2e} normal={norm:.2e}',flush=True)

triangles=sum(len(f) for _,f,_ in model.primitives())
out=dict(meshes=len(doc['meshes']),triangles=triangles,source_regions=len(rows),
         preserved=sum(d['faces'] for d in report.values()),groups=report)
(ROOT/'checks/geometry.json').write_text(json.dumps(out,indent=2))
print('W17',triangles,'triangles',out['preserved'],'original',len(rows),'regions')
for k,v in report.items():
    assert v['position_m']<1e-6 and v['uv']<5e-6 and v['normal_delta']<.002,(k,v)
