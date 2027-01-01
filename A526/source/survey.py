"""Codex · 2026-12-26。沿用 R26 的 GLB 读取与连通区检查，增加源节点的世界变换。"""
import csv
import hashlib
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "source/assets/FW48.glb"
DATA = ROOT / "work/parts"


class GLB:
    def __init__(self, path):
        raw = path.read_bytes()
        length = int.from_bytes(raw[12:16], 'little')
        self.j = json.loads(raw[20:20+length])
        self.bin = raw[length+28:]

    def buffer(self, k):
        b = self.j['bufferViews'][k]
        start = b.get('byteOffset', 0)
        return self.bin[start:start+b['byteLength']]

    def access(self, k):
        a = self.j['accessors'][k]
        dt = np.dtype({5126:'<f4', 5125:'<u4', 5123:'<u2', 5121:'u1'}[a['componentType']])
        num = {'VEC2':2, 'VEC3':3, 'VEC4':4, 'SCALAR':1}[a['type']]
        b = self.j['bufferViews'][a['bufferView']]
        return np.ndarray((a['count'], num), dtype=dt, buffer=self.buffer(a['bufferView']),
                          offset=a.get('byteOffset', 0), strides=(b.get('byteStride', num*dt.itemsize), dt.itemsize))

    def image(self, texture):
        idx = self.j['textures'][texture]['source']
        return Image.open(io.BytesIO(self.buffer(self.j['images'][idx]['bufferView'])))

    def primitives(self):
        def walk(k, world, parent):
            n = self.j['nodes'][k]
            if 'matrix' in n:
                local = np.array(n['matrix']).reshape(4, 4).T
            else:
                local = np.eye(4)
                local[:3, :3] = Rotation.from_quat(n.get('rotation', [0,0,0,1])).as_matrix() * n.get('scale', [1,1,1])
                local[:3, 3] = n.get('translation', [0,0,0])
            w = world @ local
            if 'mesh' in n:
                for p in self.j['meshes'][n['mesh']]['primitives']:
                    a = {t:self.access(v) for t,v in p['attributes'].items()}
                    xyz = a['POSITION'] @ w[:3,:3].T + w[:3,3]
                    f = self.access(p['indices']).reshape(-1,3).astype('int32')
                    normal = a['NORMAL'] @ np.linalg.inv(w[:3,:3])
                    normal /= np.maximum(np.linalg.norm(normal,axis=1,keepdims=True), 1e-12)
                    if np.linalg.det(w[:3,:3]) < 0:
                        f = f[:,::-1].copy()
                    yield n['mesh'], parent, p['material'], xyz, f, normal, a.get('TEXCOORD_0')
            for child in n.get('children', []):
                yield from walk(child, w, n.get('name',''))
        for k in self.j['scenes'][self.j.get('scene',0)]['nodes']:
            yield from walk(k, np.eye(4), '')


def islands(pos, tri):
    _, ids = np.unique(np.round(pos, 6), axis=0, return_inverse=True)
    f = ids[tri]
    n = ids.max()+1
    rows = f.flatten()
    cols = f[:,[1,2,0]].flatten()
    _, labels = connected_components(csr_matrix((np.ones(len(rows)), (rows,cols)), shape=(n,n)), directed=False)
    _, b = np.unique(labels[f[:,0]], return_inverse=True)
    return sorted(np.split(np.argsort(b),np.cumsum(np.bincount(b))[:-1]), key=lambda g:-len(g))


def survey(compare=False):
    DATA.mkdir(parents=True,exist_ok=True)
    assert hashlib.sha256(BASE.read_bytes()).hexdigest() == 'f4b76a2b49ad4c7d46a11ac6f39c2687eeab5590b0da717935af312130ccc446'
    glb = GLB(BASE)
    groups = sorted(glb.primitives())
    if compare:
        vf = GLB(ROOT.parent / 'VF26/original/Sketchfab/source/fia_f1_2026_car.glb')
        p0,p1 = (np.vstack([xyz[f].mean(1) for _,_,_,xyz,f,_,_ in s]) for s in (groups, vf.primitives()))
        print('FW48 / VF26',len(p0),len(p1),max(cKDTree(a).query(b)[0].max() for a,b in ((p0,p1),(p1,p0))))
    def mm(p):
        return [round(v*1000) for v in (*p.min(0), *p.max(0))]
    with (ROOT/'checks/parts.csv').open('w',newline='',encoding='utf8') as a, (ROOT/'work/islands.csv').open('w',newline='',encoding='utf8') as b:
        ca,cb = csv.writer(a),csv.writer(b)
        for i,name,mt,xyz,f,norm,uv in groups:
            # 原件朝 +Z，绕垂直轴翻向项目的 -Z 车头。
            xyz *= [-1,1,-1]
            norm *= [-1,1,-1]
            groups0 = islands(xyz,f)
            ca.writerow([i,name,mt,len(f),len(groups0),*mm(xyz)])
            index = np.empty(len(f),dtype='int32')
            for j,ii in enumerate(groups0):
                index[ii] = j
                cb.writerow([i,j,len(ii),*mm(xyz[f[ii]].reshape(-1,3))])
            np.savez(DATA / f'{i:03d}.npz', xyz=xyz.astype('f'), faces=f, norm=norm.astype('f'),
                     uv=(uv*[1,-1]+[0,1]).astype('f') if uv is not None else [], index=index)
    for i,m in enumerate(glb.j['materials']):
        tx=m.get('pbrMetallicRoughness',{}).get('baseColorTexture')
        if tx and i in (0,2,3,4,5,6,13,19,22,29,30):
            im=glb.image(tx['index'])
            print(i,m['name'],im.size)
            im.save(DATA/f'mat{i}.png')


if __name__=='__main__':
    import sys
    survey('--compare' in sys.argv)
