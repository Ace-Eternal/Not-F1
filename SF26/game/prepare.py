"""Build track assets from the 44 Ferrari SF-26. Run with Python 3.12."""
from pathlib import Path
import json,sys,struct,io,numpy as np,subprocess
from PIL import Image
from scipy.spatial.transform import Rotation
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
src=Path(__file__).resolve().parent
tmp=Path(sys.argv[1]).resolve()
def prepare(key,file):
    out=tmp/key;out.mkdir(exist_ok=True,parents=True)
    raw=(src.parent/file).read_bytes()
    n=int.from_bytes(raw[12:16],'little');doc=json.loads(raw[20:20+n]);buf=memoryview(raw)[28+n:]
    def view(i):
        b=doc['bufferViews'][i];a=b.get('byteOffset',0)
        return buf[a:a+b['byteLength']]
    def attr(i):
        a=doc['accessors'][i];dt={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
        return np.frombuffer(view(a['bufferView']),dt,count=k*a['count'],offset=a.get('byteOffset',0)).reshape(-1,k)
    batches={};groups={};origins={};rotations={}
    def walk(i,owner=None):
        o=doc['nodes'][i];name=o['name'];assert not {'matrix','scale'}.intersection(o)
        if 'mesh' not in o:
            tr=o.get('translation',[0,0,0]);quat=o.get('rotation',[0,0,0,1])
            groups[name]=[owner,tr,quat]
            R=rotations.get(owner,np.eye(3));rotations[name]=R@Rotation.from_quat(quat).as_matrix()
            origins[name]=origins.get(owner,np.zeros(3))+R@tr
            for child in o.get('children',[]):walk(child,name)
            return
        assert 'translation' not in o and 'rotation' not in o
        for p in doc['meshes'][o['mesh']]['primitives']:
            a=p['attributes'];pos=attr(a['POSITION']);normal=attr(a['NORMAL'])
            uv=attr(a['TEXCOORD_0']) if 'TEXCOORD_0' in a else np.zeros((len(pos),2),'f')
            mat=p['material'];mname=doc['materials'][mat]['name']
            tag=name if name in ['Mirror L','Mirror R'] else ''
            if tag:uv=np.stack(((pos[:,0]-pos[:,0].min())/np.ptp(pos[:,0]),(pos[:,1]-pos[:,1].min())/np.ptp(pos[:,1])),axis=-1)
            if mname=='Telemetry':tag='LCD'
            b=batches.setdefault((owner,mat,tag),[[],[],0])
            b[0].append(np.hstack((pos,normal,uv)).astype('f'))
            b[1].append(attr(p['indices']).flatten().astype('i4')+b[2]);b[2]+=len(pos)
    for i in doc['scenes'][doc['scene']]['nodes']:walk(i)
    rows=[];faces=[];verts=[];normals=[];total=0
    for j,((owner,mid,tag),(vs,fs,nv)) in enumerate(batches.items()):
        v=np.vstack(vs);f=np.concatenate(fs)
        v.tofile(out/f'{j}.v');f.tofile(out/f'{j}.f')
        rows.append([owner,mid,tag,nv])
        verts.append(v[:,:3]@rotations[owner].T+origins[owner]);normals.append(v[:,3:6]@rotations[owner].T)
        if doc['materials'][mid].get('alphaMode')!='BLEND' and doc['materials'][mid]['name']!='Windscreen':
            faces.append(f+total)
        total+=nv
    print(key,total,'vertices, baking',flush=True)
    p=np.vstack(verts).astype('f');normal=np.vstack(normals).astype('f')
    s=EmbreeScene();m=TriangleMesh(s,p,np.concatenate(faces).reshape(-1,3).astype('i4'))
    light=np.empty(total,'f');nr=64
    for a in range(0,total,50000):
        pos=p[a:a+50000];N=normal[a:a+50000];L=np.zeros(len(pos),'f')
        for sign in (1,-1):
            t=N*sign;B=np.cross(np.where((abs(t[:,1])>.86)[:,None],[1,0,0],[0,1,0]),t).astype('f')
            B/=np.maximum(np.linalg.norm(B,axis=1,keepdims=True),1e-6);T=np.cross(t,B)
            origin=np.ascontiguousarray(pos+.0016*t);hit=np.zeros(len(t),'f')
            for b in range(nr):
                phi=b*2.39996323;r=((b+.5)/nr)**.5
                ray=np.float32(r*np.cos(phi))*B+np.float32(r*np.sin(phi))*T+np.float32((1-r*r)**.5)*t
                hit+=np.maximum(0,1-s.run(origin,ray,query='DISTANCE')/.54)**2
            L=np.maximum(L,1-hit/nr)
        light[a:a+len(L)]=L
    (255*(.15+.85*light**1.43)).round().clip(1,255).astype('u1').tofile(out/'ao')
    sources=[t['source'] for t in doc['textures']]
    base={sources[m['pbrMetallicRoughness']['baseColorTexture']['index']] for m in doc['materials'] if 'baseColorTexture' in m['pbrMetallicRoughness']}
    for j,img in enumerate(doc['images']):
        im=Image.open(io.BytesIO(view(img['bufferView'])))
        maxdim=4096 if j in base else 2048
        im.thumbnail((maxdim,maxdim),Image.Resampling.LANCZOS)
        protected=img.get('name','').startswith(('sf25_','numbers_','Identity','Roundel','VisorTape','Telemetry'))
        im.save(out/f'{j}.webp',quality=97 if j in base else 93,method=4,lossless=protected,exact=protected)
        if protected:
            assert Image.open(out/f'{j}.webp').convert('RGBA').tobytes()==im.convert('RGBA').tobytes()
    (src/'groups.json').write_text(json.dumps(groups,indent=1))
    (out/'parts.json').write_text(json.dumps(dict(groups=groups,arms=json.loads((tmp/'sleeves.json').read_text()),aero=json.loads((tmp/'actuators.json').read_text()),materials=doc['materials'],images=sources,parts=rows,count=len(doc['images']))))
    print(key,len(rows),'batches',flush=True)
prepare('ferrari_sf26_44','SF26.glb')
