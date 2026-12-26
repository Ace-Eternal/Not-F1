"""逆变换中立 GLB，以位置与 UV 联合匹配逐三角形复核原件。"""
from pathlib import Path
from collections import Counter, defaultdict
import json
import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation
from parts import ROOT,GLB
out=GLB(ROOT/'MAC26.glb');doc=out.j
cal=json.loads((ROOT/'checks/calibration.json').read_text(encoding='utf8'))
axles=json.loads((ROOT/'checks/axles.json').read_text(encoding='utf8'))
received=defaultdict(list)
def visit(i,mat,owner=''):
    obj=doc['nodes'][i];local=np.eye(4)
    assert 'scale' not in obj and 'matrix' not in obj
    if 'rotation' in obj:
        assert obj['name'] in ('CamberFL','CamberFR')
        local[:3,:3]=Rotation.from_quat(obj['rotation']).as_matrix()
    local[:3,3]=obj.get('translation',[0,0,0])
    world=mat@local
    k=obj.get('extras',{}).get('source_index')
    if k is not None:
        for p in doc['meshes'][obj['mesh']]['primitives']:
            a=p['attributes'];idx=out.access(p['indices']).ravel()
            xyz=out.access(a['POSITION'])[idx]@world[:3,:3].T+world[:3,3]
            normals=out.access(a['NORMAL'])[idx]@world[:3,:3].T
            if k==12:
                assert owner.startswith('Carrier')
                t=owner[-2:];front=t[0]=='F';sgn=1 if t[-1]=='R' else -1
                xyz+=np.array(axles[t]['center'])-[sgn*(.772688 if front else .734013),axles[t]['road_center_y'],-1.604036 if front else 1.796035]
            else:xyz[:,1]-=cal['lift']
            uv=out.access(a['TEXCOORD_0'])[idx] if k not in (1,2,6,18,20) else np.zeros((len(idx),2))
            received[k].append(np.c_[xyz,uv,normals])
    for child in obj.get('children',[]):visit(child,world,obj['name'])
for i in doc['scenes'][doc['scene']]['nodes']:visit(i,np.eye(4))
assert set(received)==set(range(29))-{13,14,15,22,24,25,26}
audit={}
for k,data in sorted(received.items()):
    q=np.vstack(data);cache=np.load(ROOT/'work'/('%02d.npz'%k))
    f=cache['tri'];has_uv=k not in (1,2,6,18,20)
    if k==12:f=f[cache['index']<8]
    used=np.unique(f);uv=cache['uv'][used]*[1,-1]+[0,1] if has_uv else np.zeros((len(used),2))
    ref=np.c_[cache['pos'][used],uv,cache['norm'][used]]
    # 重复顶点采用相同代表。UV 接缝不焊接，比较方向不变的循环排列。
    a=ref[:,:5];b=q[:,:5];tree=cKDTree(a)
    error,other=tree.query(b);errback=cKDTree(b).query(a)[0]
    assert max(error.max(),errback.max())<1e-6,(k,error.max(),errback.max())
    def faces(x):
        f=x.reshape(-1,3)
        return Counter(map(tuple,np.take_along_axis(f,(f.argmin(1)[:,None]+np.arange(3))%3,axis=1)))
    ori=tree.query(a)[1][np.searchsorted(used,f)]
    expected=faces(ori);actual=faces(other)
    assert expected==actual,(k,len(expected-actual),len(actual-expected))
    assert len(q)==len(f)*3
    # 方向盘基板原件有一组重复三角形。保留原重数，并单列重复面数量。
    pos=float(np.linalg.norm(b[:,:3]-a[other,:3],axis=1).max())
    uverr=float(np.max(abs(b[:,3:5]-a[other,3:5]))) if has_uv else None
    # 以同一坐标、UV 及法线查找法线分裂面的最近原始角点。
    scale=np.array([1,1,1,1,1,.0001,.0001,.0001])
    near=cKDTree(ref*scale).query(q*scale)[1]
    cosine=np.clip(np.sum(q[:,5:]*ref[near,5:],axis=1),-1,1)
    angles=np.degrees(np.arccos(cosine))
    audit[k]={'source_faces':len(f),'faces':len(q)//3,'unique_oriented_triangles':len(actual),'repeated_triangles':sum(actual.values())-len(actual),
        'max_position_error_m':pos,'max_uv_error':uverr,'normal_degrees_p99':float(np.percentile(angles,99)),
        'normal_degrees_max':float(np.max(angles)),'normal_outliers_over_one_degree':int((angles>1).sum())}
    print(k,len(f),len(q)//3,'position',round(pos,10),'UV',uverr,'normals',round(np.max(angles),4),flush=True)
assert max(item['normal_degrees_max'] for item in audit.values())<1
for k in (3,4,7):
    assert audit[k]['max_uv_error']<1e-6
assert 'Dave Love' in next(n for n in doc['nodes'] if n['name']=='MAC26')['extras']['Credit']
assert all('bufferView' in img for img in doc['images'])
result={'triangles':sum(len(f) for _,f,_ in out.primitives()),'meshes':len(doc['meshes']),'images':len(doc['images']),
        'preserved':sum(row['faces'] for row in audit.values()),'zero_uv_to_weave':[1,2,6,18],
        'replacements':{'12':'保留 0 至 7 区，重建锁紧机构和气门','13-15':'制动盘及轮胎','22,24-26':'实时显示与灯珠'},
        'groups':audit}
print('PASS',result['triangles'],result['preserved'],result['meshes'])
(ROOT/'checks/geometry.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf8')
