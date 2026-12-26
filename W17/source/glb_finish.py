"""Complete singular tangent frames on fillet tips using neighbouring surface data."""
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
if repairs:path.write_bytes(buf)
print(path,'fillet tangent frames completed:',repairs)
