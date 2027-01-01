"""2026-12-26 · Codex。沿用 W17 的 MikkTSpace 极点修整。"""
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
# Blender 圆角修改器会在极小半径切角处产生共线的盖面三角形。
# 只删除无面积极点，按索引访问器独立收束，保留局部坐标、UV、节点及所有运动属性。
trimmed=0
handled=set()
for mesh in doc['meshes']:
    for p in mesh['primitives']:
        k=p['indices']
        if k in handled:continue
        handled.add(k)
        ind=view(k).reshape(-1,3)
        xyz=view(p['attributes']['POSITION']).astype(np.float64)
        a,b,c=xyz[ind[:,0]],xyz[ind[:,1]],xyz[ind[:,2]]
        nonzero=np.linalg.norm(np.cross(b-a,c-a),axis=1)>=1.e-15
        if nonzero.all():continue
        clean=ind[nonzero].copy()
        assert len(clean)>0
        ind[:len(clean)]=clean
        ind[len(clean):]=0
        item=doc['accessors'][k]
        item['count']=clean.size
        if 'min' in item:item['min']=[int(clean.min())]
        if 'max' in item:item['max']=[int(clean.max())]
        trimmed+=len(ind)-len(clean)
# Blender 将白色微纤维染色导为满强度，glTF 没有独立的光泽权重插口。
# 只对本车手握区域合并颜色与权重，避免在支持 sheen 的引擎中泛白。
sheens=0
for mat in doc['materials']:
    sheen=mat.get('extensions',{}).get('KHR_materials_sheen')
    if mat['name']=='Wheel  /  gloveside' and sheen and sheen.get('sheenColorFactor')==[1,1,1]:
        sheen['sheenColorFactor']=[.031]*3
        sheens+=1
if trimmed or sheens:
    record=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode()
    record+=b' '*(-len(record)%4)
    data=buf[:12]+struct.pack('<I4s',len(record),b'JSON')+record+buf[20+size:]
    struct.pack_into('<I',data,8,len(data))
    path.write_bytes(data)
elif repairs:path.write_bytes(buf)
print(path,'fillet tangent frames completed:',repairs)
print('removed zero area cap triangles:',trimmed)
print('applied microfibre weight:',sheens)
