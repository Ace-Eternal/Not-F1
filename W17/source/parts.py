"""Read the licensed source GLB and identify connected parts without destroying UV seams."""
from pathlib import Path
import struct,io,json,hashlib,os
import numpy as np
from PIL import Image
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'source/assets'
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
file=ROOT.parent/'Garage/models/mercedes_w17.glb'
if hashlib.sha256(file.read_bytes()).hexdigest()!='438224636a7894e4c7da03fd07c4ab7e57506ee4a725e90163730b693d81f3cc':
    raise ValueError('Model component list must be checked before changing this source')
source=GLB(file)
def transforms():
    result={}
    def visit(i,parent):
        n=source.j['nodes'][i]
        assert not set(n).intersection(['translation','rotation','scale']),i
        M=parent@np.asarray(n.get('matrix',np.eye(4))).reshape(4,4).T
        if 'mesh' in n:result[n['mesh']]=M
        for child in n.get('children',[]):visit(child,M)
    for i in source.j['scenes'][source.j.get('scene',0)]['nodes']:visit(i,np.diag([-1.,1.,-1.,1.]))
    return result
def cache():
    (ROOT/"work").mkdir(parents=True,exist_ok=True)
    (ROOT/"textures").mkdir(parents=True,exist_ok=True)
    matrices=transforms()
    assert all(len(m['primitives'])==1 for m in source.j['meshes'])
    info={}
    with open(ROOT/'work/islands','w') as out:
        for k,(mi,f,a) in enumerate(source.primitives()):
            M=matrices[k]
            pos=a['POSITION']@M[:3,:3].T+M[:3,3]
            norm=a['NORMAL']@np.linalg.inv(M[:3,:3])
            norm/=np.maximum(np.linalg.norm(norm,axis=1,keepdims=True),1e-10)
            if np.linalg.det(M[:3,:3])<0:f=f[:,::-1]
            pos=pos.astype('f');norm=norm.astype('f')
            m=source.j['materials'][mi]
            inds=islands(pos,f,5)
            index=np.zeros(len(f),'i')
            for j,sl in enumerate(inds):
                index[sl]=j
                v=pos[f[sl]].reshape(-1,3)
                v0,v1=v.min(0),v.max(0)
                print(f'{k:02d}.{j:03d}',len(sl),*np.rint(np.r_[v0,v1]*1000).astype(int),file=out)
            print('%02d'%k,mi,m['name'],len(f),len(inds),*(np.round(pos.min(0),3)),*(np.round(pos.max(0),3)))
            np.savez(ROOT/f'work/{k:02d}.npz',pos=pos,norm=norm,tri=f.astype('i'),uv=a.get('TEXCOORD_0',np.zeros((len(pos),2)))*[1,-1]+[0,1],uv1=a.get('TEXCOORD_1',a.get('TEXCOORD_0',np.zeros((len(pos),2))))*[1,-1]+[0,1],index=index)
            if mi in info:continue
            info[mi]=m
            if '--cache-only' in __import__('sys').argv:continue
            if 'baseColorTexture' in m['pbrMetallicRoughness']:
                im=source.col(mi)
                print('tex',im.size,im.mode)
                im.save(ROOT/('textures/'+m['name'].split('.')[0].replace('/','_')+'_%02d.png'%mi),compress_level=2)
            if m.get('normalTexture',{}).get('scale',1)>0 and 'normalTexture' in m:
                source.image(m['normalTexture']['index']).save(ROOT/('textures/normal%02d.png'%mi))
    (ROOT/'work/info.json').write_text(json.dumps(info,indent=2))
if __name__=='__main__':cache()
