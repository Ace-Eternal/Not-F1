# Adapted from RB22/source/parts.py. No dependency on the RB22 donor GLB.
"""Read the licensed source GLB and identify connected parts without destroying UV seams."""
from pathlib import Path
import struct,io,json,hashlib,os
import numpy as np
from PIL import Image
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
ROOT=Path(__file__).resolve().parents[1]

class GLB:
    def __init__(self,path):
        raw=path.read_bytes()
        n=int.from_bytes(raw[12:16],'little')
        self.j=json.loads(raw[20:20+n]);self.bin=raw[n+28:]
    def buffer(self,id):
        b=self.j['bufferViews'][id];start=b.get('byteOffset',0)
        return self.bin[start:start+b['byteLength']]
    def access(self,k):
        a=self.j['accessors'][k];d={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]
        t={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']]
        b=self.j['bufferViews'][a['bufferView']]
        return np.ndarray((a['count'],t),dtype=d,buffer=self.buffer(a['bufferView']),offset=a.get('byteOffset',0),strides=(b.get('byteStride',t*np.dtype(d).itemsize),np.dtype(d).itemsize))
    def primitives(self):
        for m in self.j['meshes']:
            for p in m['primitives']:
                yield p['material'],self.access(p['indices']).reshape(-1,3),{k:self.access(v) for k,v in p['attributes'].items()}
    def image(self,k):
        idx=self.j['textures'][k]['source']
        return Image.open(io.BytesIO(self.buffer(self.j['images'][idx]['bufferView'])))
    def col(self,k):
        return self.image(self.j['materials'][k]['pbrMetallicRoughness']['baseColorTexture']['index'])
def islands(pos,tri,precision=6):
    _,ids=np.unique(np.round(pos,precision),axis=0,return_inverse=True)
    f=ids[tri];n=ids.max()+1
    rows=f.flatten();cols=f[:,[1,2,0]].flatten()
    _,label=connected_components(csr_matrix((np.ones(len(rows)),(rows,cols)),shape=(n,n)),directed=False)
    a=label[f[:,0]]
    _,b=np.unique(a,return_inverse=True)
    return sorted(np.split(np.argsort(b),np.cumsum(np.bincount(b))[:-1]),key=lambda g:-len(g))
