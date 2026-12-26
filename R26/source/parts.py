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
for name,digest in [('R26-source.glb','f57c0c95f0d0a683dcfc7ab05730ca1c6aa3c648df3e9d14c472b107ad2d926b'),('DaveLove-R26.glb','86e5f1d13dfb6f7c931cf41cb476abe461b151139b1e3f38fc3aedfb28940d99')]:
    if hashlib.sha256((ASSETS/name).read_bytes()).hexdigest()!=digest:
        raise ValueError('Changed source mesh. Check component mapping before continuing: '+name)
source=GLB(ASSETS/'R26-source.glb')
sf=GLB(ASSETS/'DaveLove-R26.glb')
def islands(pos,tri,precision=6):
    _,ids=np.unique(np.round(pos,precision),axis=0,return_inverse=True)
    f=ids[tri];n=ids.max()+1
    rows=f.flatten();cols=f[:,[1,2,0]].flatten()
    _,label=connected_components(csr_matrix((np.ones(len(rows)),(rows,cols)),shape=(n,n)),directed=False)
    a=label[f[:,0]]
    _,b=np.unique(a,return_inverse=True)
    return sorted(np.split(np.argsort(b),np.cumsum(np.bincount(b))[:-1]),key=lambda g:-len(g))
def examine():
    (ROOT/'work').mkdir(exist_ok=True)
    from scipy.spatial import cKDTree
    attrs={i:a['POSITION'] for i,f,a in sf.primitives()}
    with open(ROOT/'work/islands','w') as out:
        for i,f,a in source.primitives():
            pos=a['POSITION']*[-1,1,-1]
            parts=islands(pos,f)
            err=cKDTree(attrs[i]).query(a['POSITION'])[0]
            if err.max()>1e-5:raise ValueError('Vertex mismatch on material %d'%i)
            print(i,source.j['materials'][i]['name'],len(parts),len(f),np.round(np.percentile(err,[95,100]),6),list(a))
            for j,k in enumerate(parts):
                q=pos[f[k]].reshape(-1,3)
                mi=q.min(0);ma=q.max(0)
                if ma[0]<-.001:continue
                print(f'{i:2d}.{j:03d} {len(k):6d}', ' '.join('%5d-%5d'%(round(x*1000),round(y*1000)) for x,y in zip(mi,ma)),file=out)
if __name__=='__main__':examine()
def cache():
    output=ROOT/'work'/'parts';output.mkdir(exist_ok=True,parents=True)
    # Full source and the Sketchfab export have matching vertex positions.
    # Retain the source's unquantized vertex coordinates and 4K decals.
    mats={}
    for i,f,a in source.primitives():
        pos=a['POSITION']*[-1,1,-1]
        index=np.zeros(len(f),dtype='int32')
        for j,ii in enumerate(islands(pos,f)):index[ii]=j
        if i==6:
            ids=np.nonzero(index==0)[0]
            for k in islands(np.arange(len(pos))[:,None].astype(float),f[ids]):
                q=pos[f[ids[k]]].reshape(-1,3)
                if q[:,1].max()>-1.205 or q[:,2].max()>.55 and np.ptp(q[:,0])>.115:
                    index[ids[k]]=502
        if i==7:
            ids=np.nonzero(index==0)[0]
            for k in islands(np.arange(len(pos))[:,None].astype(float),f[ids]):
                q=pos[f[ids[k]]].reshape(-1,3)
                if q[:,2].max()>.695 and q[:,1].min()>-.05 and q[:,1].max()<.89:
                    if q[:,2].max()>.711 or np.max(abs(q[:,0]))<.06:
                        index[ids[k]]=501
                if len(k)==641 and q[:,2].min()>.704 and q[:,1].min()>-.27:
                    index[ids[k]]=503
        np.savez(output/('%02d.npz'%i),xyz=pos.astype('f'),faces=f.astype('int32'),norm=(a['NORMAL']*[-1,1,-1]).astype('f'),uv=a['TEXCOORD_0']*[1,-1]+[0,1],index=index)
        m=source.j['materials'][i];name=m['name'].split('.')[0]+'_'+str(i)
        if i in (12,13):continue
        albedo=source.col(i)
        # Material colors are assigned analytically on the painted shell.
        col='DL_'+name;normal=m.get('normalTexture')
        if i not in (5,14,28,22):albedo=albedo.convert('RGB')
        albedo.save(ROOT/'textures'/(col+'.png'),compress_level=5)
        if normal:
            im=source.image(normal['index']).convert('RGB')
            if im.getextrema()[0][1]-im.getextrema()[0][0]>5:
                im.save(ROOT/'textures'/(col+'_N.png'),compress_level=5)
        mats[i]=col
    (output/'materials.json').write_text(json.dumps(mats))
if __name__=='__main__':cache()
