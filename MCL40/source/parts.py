"""2026-12-26 · Codex。沿用 W17 的连通分片流程，不焊接 UV 接缝。"""
from pathlib import Path
import io,json,hashlib,shutil
import numpy as np
from PIL import Image
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'original/Sketchfab/source'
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
file=ASSETS/'f1_2026_mcl40.glb'
if hashlib.sha256(file.read_bytes()).hexdigest()!='f11dbe2b17373763b21a34f5ff58f58f5f4a091bb7af23500d5ff2286b00c3c5':
    raise ValueError('Model component list must be checked before changing this source')
(ROOT/'work').mkdir(exist_ok=True)
shutil.copyfile(file,ROOT/'work/donor.glb')
source=GLB(ROOT/'work/donor.glb')
def transforms():
    # 原件节点绕 X 旋转 90°；项目 Three 坐标以负 Z 指向车头。
    assert len(source.j['nodes'])==1
    node=source.j['nodes'][0]
    assert np.allclose(node['rotation'],np.array([1,0,0,1])/np.sqrt(2))
    assert not {'translation','scale','matrix'}.intersection(node)
    return np.array([[-1.,0,0,0],[0,0,-1.,0],[0,-1.,0,0],[0,0,0,1]])
def cache():
    (ROOT/"work").mkdir(parents=True,exist_ok=True)
    (ROOT/"textures").mkdir(parents=True,exist_ok=True)
    matrices=transforms()
    assert len(source.j['meshes'])==1 and len(source.j['meshes'][0]['primitives'])==27
    info={}
    with open(ROOT/'work/islands','w') as out:
        for k,(mi,f,a) in enumerate(source.primitives()):
            M=matrices
            assert k==mi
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
                print('tex',im.size,im.mode, im.getextrema()[-1] if 'A' in im.mode else '-')
                (ROOT/f'textures/Source{mi:02}.png').write_bytes(source.buffer(source.j['images'][source.j['textures'][m['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]['bufferView']))
            if m.get('normalTexture',{}).get('scale',1)>0 and 'normalTexture' in m:
                (ROOT/f'textures/Source{mi:02}_N.png').write_bytes(source.buffer(source.j['images'][source.j['textures'][m['normalTexture']['index']]['source']]['bufferView']))
    (ROOT/'work/info.json').write_text(json.dumps(info,indent=2))
def covers():
    # 沿 01.000 上真实的 V 形槽取边界，避免在已有的 0.9–1.5 mm 槽壁上再叠一条线。
    a=np.load(ROOT/'work/01.npz')
    pos=a['pos'].astype(float)
    tri=a['tri']
    ids=np.flatnonzero(a['index']==0)
    p=pos[tri[ids]]
    x,y,z=p.mean(1).T
    n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    slope=n[:,1]/np.maximum(1.e-16,np.linalg.norm(n,axis=1))
    walls=(y>.615)&(z> -1.718)&(z< -1.14)&(abs(x)<.111)&(slope<.865)
    labels=np.zeros(len(tri),'i')
    for g in islands(pos,tri[ids[walls]],6):
        selected=ids[walls][g]
        if len(g)>100:labels[selected]=1
    ids=ids[labels[ids]==0]
    for g in islands(pos,tri[ids],6):
        sel=ids[g]
        if len(g)>500:continue
        mid=pos[tri[sel]].mean((0,1))
        labels[sel]=2 if mid[2]<-1.57 else 3 if len(g)>220 else 4
    print('Nose',np.bincount(labels))
    assert np.array_equal(np.bincount(labels)[1:],[586,190,324,162])
    np.save(ROOT/'work/skin-panels.npy',labels)
if __name__=='__main__':
    cache()
    covers()
