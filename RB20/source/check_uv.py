"""Check the exported RB20 colour and normal map coordinates with NumPy.

Run python3 RB20/source/check_uv.py [one or more Blender-exported GLBs].
A valid UV triangle may be mirrored. A nonzero surface area mapped to a
line cuts off the normal map and stretches a single row over the face.
"""
import json
from pathlib import Path
import struct
import sys
import numpy as np

def check(path):
    data=path.read_bytes()
    magic,version,size,n,kind=struct.unpack_from('<4sIII4s',data)
    assert (magic,version,size,kind)==(b'glTF',2,len(data),b'JSON')
    doc=json.loads(data[20:20+n])
    length,kind=struct.unpack_from('<I4s',data,20+n)
    assert kind==b'BIN\0' and length==len(data)-28-n

    def read(index):
        a=doc['accessors'][index]
        view=doc['bufferViews'][a['bufferView']]
        dtype=np.dtype({5121:'<u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']])
        width={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
        offset=28+n+view.get('byteOffset',0)+a.get('byteOffset',0)
        stride=view.get('byteStride',width*dtype.itemsize)
        return np.ndarray((a['count'],width),dtype,buffer=data,offset=offset,
                          strides=(stride,dtype.itemsize))

    total=0
    minimum=1.
    seen=set()
    failed=[]
    for mesh in doc['meshes']:
        for p in mesh['primitives']:
            mat=doc['materials'][p['material']]
            attrs=p['attributes']
            if 'baseColorTexture' not in mat.get('pbrMetallicRoughness',{}):
                continue
            assert 'TEXCOORD_0' in attrs and p.get('mode',4)==4,mesh['name']
            seen.add(mat['name'])
            idx=read(p['indices']).ravel()
            uv=read(attrs['TEXCOORD_0'])[idx].reshape(-1,3,2).astype(float)
            pos=read(attrs['POSITION'])[idx].reshape(-1,3,3).astype(float)
            assert np.isfinite(uv).all() and np.isfinite(pos).all(),mesh['name']
            e=pos[:,1]-pos[:,0]
            f=pos[:,2]-pos[:,0]
            valid=np.linalg.norm(np.cross(e,f),axis=1)>1.e-12
            a=uv[:,1]-uv[:,0]
            b=uv[:,2]-uv[:,0]
            area=np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])
            collapsed=valid & (area<1.e-13)
            if collapsed.any():
                failed.append((mesh['name'],int(collapsed.sum())))
            if valid.any():
                minimum=min(minimum,float(area[valid].min()))
            total+=int(valid.sum())
    assert len(seen)==11 and total>10000,(path,seen,total)
    print(path.name, len(seen),'textured materials,',total,'triangles,',
          sum(n for _,n in failed),'collapsed. Minimum doubled UV area',format(minimum,'.3g'))
    assert not failed,failed[:12]

if __name__=='__main__':
    files=[Path(f) for f in sys.argv[1:]] or [Path(__file__).resolve().parents[1]/'RB20.glb']
    for f in files:
        check(f)
