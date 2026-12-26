"""用相邻表面的切线修复倒角尖点。"""
from pathlib import Path
import numpy as np
import json,struct,sys
path=Path(sys.argv[1]);buf=bytearray(path.read_bytes())
size,=struct.unpack_from('<I',buf,12)
doc=json.loads(buf[20:20+size])
def view(idx):
    a=doc['accessors'][idx];b=doc['bufferViews'][a['bufferView']]
    n={'VEC4':4,'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]
    t=np.dtype({5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']])
    return np.ndarray((a['count'],n),dtype=t,buffer=buf,offset=28+size+b.get('byteOffset',0)+a.get('byteOffset',0),strides=(b.get('byteStride',n*t.itemsize),t.itemsize))
# Blender 的自定义法线在尖锐面和极短边处量化。按位置、UV 和法线
# 三者查回对应源顶点，将原作者的归一化方向写回 GLB 浮点缓冲。
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation
root=path.resolve().parent
cal=json.loads((root/'checks/calibration.json').read_text(encoding='utf-8'))
restored=0
def restore(i,parent):
    global restored
    node=doc['nodes'][i]
    matrix=np.eye(4)
    matrix[:3,:3]=Rotation.from_quat(node.get('rotation',[0,0,0,1])).as_matrix()
    matrix[:3,3]=node.get('translation',[0,0,0])
    if node['name'] in cal['stop_seats']:
        fit=cal['stop_seats'][node['name']]
        assert np.allclose(matrix[:3,3],cal['origins'][node['name']])
        matrix[:3,3]-=fit['translation']
    elif node['name']=='Harness':
        # 收拢座椅束带的仿射变换位于网格之外，不写入局部顶点法线。
        assert np.allclose(node['scale'],cal['seat_fit']['scale'])
        assert np.allclose(node['translation'],cal['seat_fit']['translation'])
        matrix=np.eye(4)
    else:
        assert 'matrix' not in node and 'scale' not in node
    matrix=parent@matrix
    k=node.get('extras',{}).get('source_index')
    if k is not None:
        with np.load(root/f'work/{k:02d}.npz') as data:
            xyz=data['pos'].astype('d')*cal['scale']+cal['offset']
            uv0=data['uv']*[1,-1]+[0,1]
            norm=data['norm'].astype('d')@matrix[:3,:3]
            norm/=np.linalg.norm(norm,axis=1,keepdims=True)
            tree=cKDTree(np.c_[xyz,uv0,norm*.0001])
        for prim in doc['meshes'][node['mesh']]['primitives']:
            attrs=prim['attributes']
            local=view(attrs['POSITION'])@matrix[:3,:3].T+matrix[:3,3]
            uv=view(attrs['TEXCOORD_0'])
            n=view(attrs['NORMAL'])
            err,match=tree.query(np.c_[local,uv,n*.0001])
            assert err.max()<2e-6,(k,err.max())
            n[:]=norm[match]
            restored+=len(n)
            if 'TANGENT' in attrs:
                t=view(attrs['TANGENT'])[:,:3]
                t-=n*np.sum(t*n,axis=1,keepdims=True)
                length=np.linalg.norm(t,axis=1,keepdims=True)
                t/=np.where(length>.001,length,1)
    for child in node.get('children',[]):restore(child,matrix)
for i in doc['scenes'][doc['scene']]['nodes']:restore(i,np.eye(4))
print(path,'VTX normals restored:',restored)
repairs=0
for mesh in doc['meshes']:
    for p in mesh['primitives']:
        attr=p['attributes']
        if 'TANGENT' not in attr:continue
        tan=view(attr['TANGENT'])
        singular=np.nonzero(np.linalg.norm(tan[:,:3],axis=1)<.001)[0]
        if not len(singular):continue
        normals=view(attr['NORMAL'])
        indices=view(p['indices']).reshape(-1,3)
        for k in singular:
            n=normals[k];neighbors=np.unique(indices[(indices==k).any(axis=1)])
            projected=[]
            for j in neighbors:
                vec=tan[j,:3];v=vec-(vec@n)*n
                projected.append((float(np.linalg.norm(v)),int(j),v))
            length,j,v=max(projected,key=lambda x:x[0])
            if length<.01:
                v=np.cross(n,np.eye(3)[np.argmin(abs(n))]);length=np.linalg.norm(v)
            tan[k,:3]=v/length
            tan[k,3]=1 if tan[j,3]>=0 else -1
            repairs+=1
if repairs or restored:path.write_bytes(buf)
print(path,'fillet tangent frames completed:',repairs)
