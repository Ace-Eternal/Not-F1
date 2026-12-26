"""Build track assets from both signed-off R26 exports. Run with Python 3.12."""
from pathlib import Path
import json,sys,struct,io,numpy as np,subprocess
from PIL import Image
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
    batches={};groups={};origins={}
    def walk(i,owner=None):
        o=doc['nodes'][i];name=o['name'];assert not {'matrix','rotation','scale'}.intersection(o)
        if 'mesh' not in o:
            tr=o.get('translation',[0,0,0]);groups[name]=[owner,tr]
            origins[name]=origins.get(owner,np.zeros(3))+tr
            for child in o.get('children',[]):walk(child,name)
            return
        assert 'translation' not in o
        for p in doc['meshes'][o['mesh']]['primitives']:
            a=p['attributes'];pos=attr(a['POSITION']);normal=attr(a['NORMAL'])
            uv=attr(a['TEXCOORD_0']) if 'TEXCOORD_0' in a else np.zeros((len(pos),2),'f')
            mat=p['material'];mname=doc['materials'][mat]['name']
            tag=name if name in ['Mirror L','Mirror R'] else ''
            if tag:uv=np.stack((.5+(pos[:,0]-pos[:,0].mean())/.20,(pos[:,1]-pos[:,1].min())/np.ptp(pos[:,1])),axis=-1)
            if mname=='LCD' or mname.startswith('Ready '):tag=mname
            b=batches.setdefault((owner,mat,tag),[[],[],0])
            b[0].append(np.hstack((pos,normal,uv)).astype('f'))
            b[1].append(attr(p['indices']).flatten().astype('i4')+b[2]);b[2]+=len(pos)
    for i in doc['scenes'][doc['scene']]['nodes']:walk(i)
    rows=[];faces=[];verts=[];total=0
    for j,((owner,mid,tag),(vs,fs,nv)) in enumerate(batches.items()):
        v=np.vstack(vs);f=np.concatenate(fs)
        v.tofile(out/f'{j}.v');f.tofile(out/f'{j}.f')
        rows.append([owner,mid,tag,nv])
        verts.append(v[:,:3]+origins[owner])
        if doc['materials'][mid].get('alphaMode')!='BLEND' and doc['materials'][mid]['name']!='Windscreen':
            faces.append(f+total)
        total+=nv
    print(key,total,'vertices, baking',flush=True)
    p=np.vstack(verts).astype('f');normal=np.vstack([np.vstack(x[0])[:,3:6] for x in batches.values()])
    s=EmbreeScene();m=TriangleMesh(s,p,np.concatenate(faces).reshape(-1,3).astype('i4'))
    light=np.empty(total,'f');nr=48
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
        maxdim=3072 if j in base and im.width>3072 and 'Slick' not in img.get('name','') else 2048 if j in base else 1024
        im.thumbnail((maxdim,maxdim),Image.Resampling.LANCZOS)
        im.save(out/f'{j}.webp',quality=94 if j in base else 88,method=4)
    (out/'parts.json').write_text(json.dumps(dict(groups=groups,materials=doc['materials'],images=sources,parts=rows,count=len(doc['images']))))
    print(key,len(rows),'batches',flush=True)
for key,file in [('audi_r26','R26.glb'),('audi_r26_27','R26-27.glb')]:prepare(key,file)
