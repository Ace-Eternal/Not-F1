"""从已校验 GLB 读取材质和连通区域，保留跨 UV 接缝的原始角点。"""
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
file=ROOT.parent/'Garage/models/cadillac_mac26.glb'
if hashlib.sha256(file.read_bytes()).hexdigest()!='cdfd23ddf1d2c0466a776ba4a90729cce5c67f46048418d8ad5a44385d909263':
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
def stamp_layout(which,center,rotation,sign):
    # 15 号网格每片胎侧有两个反向半周。分别恢复每一圈的半径和 V，不重新绘制胎标。
    a=np.load(ROOT/'work/15.npz')
    ids=np.unique(a['tri'][a['index']==which])
    x,y,z=((a['pos'][ids]-center)@rotation).T
    outer=np.mean(x)*sign>0
    direction=-sign if outer else sign
    theta=np.arctan2(z,y)
    rad=np.hypot(y,z)
    u,v=a['uv'][ids].T
    v=v-1
    bands=[]
    for flip,mask in [(1,v<.3),(-1,v>.3)]:
        residual=theta[mask]-np.pi*u[mask]*direction*flip
        phase=np.mean(np.exp(1j*residual))
        assert abs(phase)>.998
        selected=np.flatnonzero(mask)
        order=selected[np.argsort(rad[mask])]
        rings=np.split(order,1+np.flatnonzero(np.diff(rad[order])>.001))
        bands.append(dict(angle=float(np.angle(phase)),radii=[float(rad[g].mean()) for g in rings],
                          rows=[float(v[g].mean()) for g in rings]))
    return ('outer' if outer else 'inner'),dict(source=which,direction=direction,bands=bands)

def calibration():
    """轮辋圆拟合、镜面法线及共边翼片划分，全部使用本车缓存。"""
    def section(k,j):
        a=np.load(ROOT/f'work/{k:02d}.npz')
        return a['pos'][np.unique(a['tri'][a['index']==j])].astype(float)
    result={'wheels':{},'mirrors':{},'grips':{},'lift':.04}
    for sign,tag in [(-1,'L'),(1,'R')]:
        for front in (True,False):
            name=('F' if front else 'R')+tag
            k={'FL':0,'FR':1,'RL':2,'RR':3}[name]
            rim=section(12,k)
            tread=section(14,{'FL':0,'FR':3,'RL':1,'RR':2}[name])
            # 胎冠的最小主轴即轮轴，用外圈左右两道胎唇拟合圆心。
            axis=np.linalg.svd(tread-tread.mean(0),full_matrices=False)[2][-1]
            axis*=np.sign(axis[0])
            angle=np.arctan2(axis[1],axis[0])
            co,si=np.cos(angle),np.sin(angle)
            rot=np.array([[co,-si,0],[si,co,0],[0,0,1]])
            v=rim@rot
            approx=(v.max(0)+v.min(0))/2
            lip=v[np.linalg.norm(v[:,1:]-approx[1:],axis=1)>.2475]
            y,z=lip[:,1:].T
            cy,cz,c=np.linalg.lstsq(np.c_[2*y,2*z,np.ones_like(y)],y*y+z*z,rcond=None)[0]
            radius=np.sqrt(c+cy*cy+cz*cz)
            err=np.linalg.norm(lip[:,1:]-[cy,cz],axis=1)-radius
            center=rot@np.array([approx[0],cy,cz])
            walls={'FL':(0,2),'FR':(5,6),'RL':(1,3),'RR':(4,7)}[name]
            sidewall=np.vstack([section(15,j) for j in walls])
            width=np.ptp((sidewall-center)@rot[:,0])
            result['wheels'][name]=dict(center=center.tolist(),angle=float(angle),width=float(width),
                radius=float(radius),lip_vertices=len(lip),rms_m=float(np.sqrt(np.mean(err**2))),
                stamps=dict(stamp_layout(j,center,rot,sign) for j in walls))
            assert abs(cz-(-1.604 if front else 1.796))<.0005 and len(lip)>50
        mirror=section(5 if sign<0 else 10,0)
        normal=np.linalg.svd(mirror-mirror.mean(0),full_matrices=False)[2][-1]
        normal*=np.sign(normal[2])
        result['mirrors'][tag]={'center':((mirror.min(0)+mirror.max(0))/2).tolist(),'normal':normal.tolist()}
        grip=section(19,int(sign>0))
        grip=grip[(abs(grip[:,1]-.619)<.031)&(abs(grip[:,0])>.105)]
        result['grips'][tag]=((grip.min(0)+grip.max(0))/2).tolist()
    # 01.000 在空间焊接后与车鼻相连。按原始顶点索引共边分开上下表面和封边。
    a=np.load(ROOT/'work/01.npz');mask=a['index']==0;q=a['tri'][mask]
    edges=np.vstack([q[:,(0,1)],q[:,(1,2)],q[:,(2,0)]])
    edges.sort(axis=1)
    ix=np.unique(edges,axis=0,return_inverse=True)[1]
    adj=csr_matrix((np.ones(len(ix)),(np.arange(len(ix))%len(q),ix)))
    _,label=connected_components(adj@adj.T,directed=False)
    part=np.zeros(len(mask),np.int8)
    for sign,ids in [(-1,(4,5,6,7,8,32)),(1,(9,10,11,12,13,31))]:
        select=np.flatnonzero(mask)[np.isin(label,ids)]
        assert len(select)==432 and (a['pos'][q[np.isin(label,ids)],0]*sign>.10).all()
        part[select]=sign
    np.save(ROOT/'work/front.npy',part)
    # 取两片前翼的前缘截面。沿后掠方向拟合旋转轴，后翼沿左右轴转动。
    blade=a['pos'][np.unique(a['tri'][part==1])]
    rows=[]
    for x in np.linspace(.15,.535,15):
        u=a['pos'][a['tri'][part==1]];v=np.roll(u,-1,axis=1)
        i=(u[:,:,0]<x)&(v[:,:,0]>=x);p0,p1=u[i],v[i]
        pts=p0+(p1-p0)*((x-p0[:,0])/(p1-p0)[:,0])[:,None]
        rows.append(pts[np.argmin(pts[:,2])])
    rows=np.array(rows)
    axis=np.linalg.svd(rows-rows.mean(0),full_matrices=False)[2][0]
    axis*=np.sign(axis[0])
    result['fore']={'axis':axis.tolist(),'pivot':(rows.mean(0)+[0,0,.004]).tolist(),
                    'max_residual_m':float(np.max(np.linalg.norm(np.cross(rows-rows.mean(0),axis),axis=1)))}
    result['aft']={'axis':[1,0,0],'pivot':[0,.826,2.172]}
    result['wheelbase']=sum(w['center'][2]*(.5 if tag[0]=='R' else -.5) for tag,w in result['wheels'].items())
    (ROOT/'checks/calibration.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    print('MAC-26',result['wheelbase'],result['fore'])
if __name__=='__main__':
    (ROOT/'work').mkdir(exist_ok=True)
    (ROOT/'checks').mkdir(exist_ok=True)
    cache()
    calibration()
