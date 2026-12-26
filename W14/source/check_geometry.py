"""Codex · 2026-12-26。GLB 反向还原到 VTX 缓存空间，比对有向三角形与印刷坐标。"""
import hashlib
import json
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation
from parts import ROOT,GLB,source

cal=json.loads((ROOT/'checks/calibration.json').read_text(encoding='utf-8'))
model=GLB(ROOT/'W14.glb')
doc=model.j
parts={}

def local(obj):
    if 'matrix' in obj:return np.array(obj['matrix']).reshape((4,4)).T
    matrix=np.eye(4)
    matrix[:3,:3]=Rotation.from_quat(obj.get('rotation',[0,0,0,1])).as_matrix()@np.diag(obj.get('scale',[1,1,1]))
    matrix[:3,3]=obj.get('translation',[0,0,0])
    return matrix

def visit(i,parent,parent_name):
    node=doc['nodes'][i]
    matrix=parent@local(node)
    if node['name'] in cal['stop_seats']:
        seat=cal['stop_seats'][node['name']]
        assert np.max(abs(matrix[:3,3]-cal['origins'][node['name']]))<2e-7
        matrix[:3,3]-=seat['translation']
    if node['name']=='Harness':
        fit=local(cal['seat_fit'])
        assert np.max(abs(fit-matrix))<1e-7
        matrix=np.linalg.inv(fit)@matrix
    k=node.get('extras',{}).get('source_index')
    if k is not None:
        island=node['extras'].get('source_island')
        if island is not None:
            assert k==99 and cal['stop_seats'][parent_name]['island']==island
        else:
            assert cal['parts'][str(k)][1]==parent_name,(k,parent_name)
        tri=[]
        for prim in doc['meshes'][node['mesh']]['primitives']:
            attrs=prim['attributes']
            idx=model.access(prim['indices']).ravel()
            v=model.access(attrs['POSITION'])@matrix[:3,:3].T+matrix[:3,3]
            n=model.access(attrs['NORMAL'])@np.linalg.inv(matrix[:3,:3])
            n/=np.linalg.norm(n,axis=1,keepdims=True)
            uv=model.access(attrs['TEXCOORD_0'])
            tri.append(np.c_[(v-cal['offset'])/cal['scale'],uv,n][idx].reshape(-1,3,8))
        assert k==99 or k not in parts
        parts[k]=np.concatenate(([parts[k]] if k in parts else [])+tri)
    for child in node.get('children',[]):visit(child,matrix,node['name'])

def compare(a,b):
    # 每个三角形仅接受循环移位。法向只作为重合面的匹配辅助，另计夹角。
    def points(t):
        p=t.copy()
        p[:,:,5:]*=1e-5
        return p.reshape(-1,24)
    tree=cKDTree(points(b))
    records=[tree.query(points(np.roll(a,i,axis=1))) for i in range(3)]
    best=np.argmin([d for d,_ in records],axis=0)
    # 不能以同一张重合面替代两张不同的原面。逐网格验证三角面一一对应。
    matched=np.choose(best,[idx for _,idx in records])
    assert len(np.unique(matched))==len(a)==len(b),('非一一映射',k)
    x=np.empty_like(a)
    y=np.empty_like(a)
    for i,(_,idx) in enumerate(records):
        m=best==i
        x[m]=np.roll(a[m],i,axis=1)
        y[m]=b[idx[m]]
    pos=np.max(np.linalg.norm(x[:,:,:3]-y[:,:,:3],axis=-1))*cal['scale']
    uv=np.max(abs(x[:,:,3:5]-y[:,:,3:5]))
    dot=np.sum(x[:,:,5:]*y[:,:,5:],axis=-1)
    deg=np.rad2deg(np.arccos(np.clip(dot,-1,1)))
    return [float(pos),float(uv),float(np.max(deg)),float(np.percentile(deg,99))]

for i in doc['scenes'][doc['scene']]['nodes']:visit(i,np.eye(4),'')
assert set(parts)=={int(k) for k,r in cal['parts'].items() if r[2]=='保留'}
groups={}
for k,q in sorted(parts.items()):
    with np.load(ROOT/f'work/{k:02d}.npz') as data:
        n=data['norm'].astype('d')
        n/=np.linalg.norm(n,axis=1,keepdims=True)
        ref=np.c_[data['pos'],data['uv']*[1,-1]+[0,1],n][data['tri']]
    delta=np.maximum(compare(ref,q),compare(q,ref))
    item=dict(source=len(ref),exported=len(q),max_position_m=delta[0],max_uv=delta[1],
              max_normal_deg=delta[2],normal_p99_deg=delta[3],material=cal['parts'][str(k)][3])
    if delta[0]>1e-6 or delta[1]>2e-6 or delta[2]>.1 or len(ref)!=len(q):print(k,item,flush=True)
    groups[k]=item
maps=json.loads((ROOT/'checks/maps.json').read_text(encoding='utf-8'))
# 同时与锁定哈希的 GLB 直接比较像素，避免只检查本地重新生成的清单。
originals={}
for i,mat in enumerate(source.j['materials']):
    if 'baseColorTexture' in mat['pbrMetallicRoughness']:
        name=mat['name'].split('.')[0].replace('/','_')+f'_{i:02d}.png'
        originals[name]=mat['pbrMetallicRoughness']['baseColorTexture']['index']
    if 'normalTexture' in mat and mat['normalTexture'].get('scale',1)>0:
        originals[f'normal{i:02d}.png']=mat['normalTexture']['index']
assert maps.keys()==originals.keys()
for name,(size,sha) in maps.items():
    path=ROOT/'textures'/name
    assert hashlib.sha256(path.read_bytes()).hexdigest()==sha,name
    with Image.open(path) as current, source.image(originals[name]) as original:
        assert list(current.size)==size and current.size==original.size,name
        assert current.convert('RGBA').tobytes()==original.convert('RGBA').tobytes(),name
results=dict(meshes=len(doc['meshes']),triangles=sum(len(f) for _,f,_ in model.primitives()),
             preserved=sum(d['exported'] for d in groups.values()),groups_checked=len(groups),bijective=True,
             source_pixels_checked=len(originals),
             textures_checked=len(maps),**{k:max(d[k] for d in groups.values()) for k in ['max_position_m','max_uv','max_normal_deg','normal_p99_deg']})
print(results)
(ROOT/'checks/geometry.json').write_text(json.dumps(dict(**results,groups=groups),indent=2),encoding='utf-8')
assert results['max_position_m']<1e-6 and results['max_uv']<2e-6
assert results['preserved']==cal['retained'] and results['max_normal_deg']<.1
