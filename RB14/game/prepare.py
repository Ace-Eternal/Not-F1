"""Build joint-local render batches from the two authoring GLBs.

The standard and launch cars keep their own UVs, textures, geometry and
occlusion. Exact matching streams are deduplicated later by pack.cjs.
"""
from __future__ import annotations
import argparse
from collections import defaultdict
from hashlib import sha256
from io import BytesIO
import json
import math
from pathlib import Path
import struct
import numpy as np
from PIL import Image
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh

ROOT = Path(__file__).resolve().parents[1]
CARS = {'rb14_33':'RB14.glb', 'rb14_03':'RB14D.glb'}
CACHE = ROOT/'work/game/cache'


def planes(data: bytes):
    magic, version, length, size, tag = struct.unpack_from('<4sIII4s',data)
    assert magic == b'glTF' and version == 2 and len(data) == length and tag == b'JSON'
    doc = json.loads(data[20:20+size])
    binary = memoryview(data)[28+size:]
    def segment(i):
        v = doc['bufferViews'][i]
        assert not v.get('buffer',0) and not v.get('byteStride')
        off = v.get('byteOffset',0)
        return binary[off:off+v['byteLength']]
    def attr(i):
        a = doc['accessors'][i]
        dt = {5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        m = {'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
        return np.frombuffer(segment(a['bufferView']),dt,count=m*a['count'],
                             offset=a.get('byteOffset',0)).reshape(-1,m)
    return doc,segment,attr


def geometry(doc, attr):
    groups, origin, batches, mirrors = {}, {}, {}, {}
    def visit(i, owner=None):
        obj = doc['nodes'][i]
        name = obj['name']
        if any(k in obj for k in ('matrix','scale','rotation')):
            raise ValueError(f'Unbaked transformation on {name}')
        shift = obj.get('translation',[0,0,0])
        if 'mesh' not in obj:
            assert name not in groups
            groups[name] = [owner,shift]
            origin[name] = origin.get(owner,np.zeros(3))+shift
            for child in obj.get('children',[]):
                visit(child,name)
            return
        assert owner in groups and not obj.get('children')
        for p in doc['meshes'][obj['mesh']]['primitives']:
            assert p.get('mode',4)==4
            a=p['attributes']
            pos=attr(a['POSITION'])+np.asarray(shift,dtype='f')
            normal=attr(a['NORMAL'])
            uv=attr(a['TEXCOORD_0']) if 'TEXCOORD_0' in a else np.zeros((len(pos),2),'f')
            mid=p['material']
            material=doc['materials'][mid]['name']
            tag=''
            if name in ('Mirror L','Mirror R'):
                tag=name
                lo=pos.min(0)
                span=np.maximum(np.ptp(pos,axis=0),1e-6)
                uv=(pos[:,:2]-lo[:2])/span[:2]
                mirrors[tag]=(lo+.5*span+origin[owner]).tolist()
            elif material=='Telemetry':
                tag='LCD'
            elif owner.startswith('Rev'):
                tag='LED'
            elif owner=='KingFL' and any(t in name.lower() for t in ('fairing','shroud','drum','cover')):
                tag='Shroud'
            bucket=batches.setdefault((owner,mid,tag),[[],[],0])
            bucket[0].append(np.column_stack((pos,normal,uv)).astype('<f4'))
            bucket[1].append(attr(p['indices']).ravel().astype('<i4')+bucket[2])
            bucket[2]+=len(pos)
    for i in doc['scenes'][doc['scene']]['nodes']:
        visit(i)
    groups_needed=['RB14','RearFlap','Chassis']+[p+s for s in ('FL','FR','RL','RR') for p in ('King','Spin','Carrier')]
    assert all(n in groups for n in groups_needed)
    assert set(mirrors)=={'Mirror L','Mirror R'}
    assert not any(name.startswith('FrontFlap') for name in groups)
    return batches, groups, origin, mirrors


def bake(pos, normal, faces, rays):
    """Open-hemisphere visibility as an 8-bit vertex attribute, as in RB22."""
    key=sha256(f'rb14ao-v2-{rays}'.encode())
    for arr in (pos,normal,faces):
        key.update(arr)
    cache=CACHE/key.hexdigest()
    if cache.is_file() and cache.stat().st_size == len(pos):
        return np.fromfile(cache,dtype='u1')
    scene=EmbreeScene()
    mesh=TriangleMesh(scene,pos,faces)
    light=np.zeros(len(pos),'f')
    for start in range(0,len(pos),40000):
        v=pos[start:start+40000]
        n=normal[start:start+40000]
        visible=light[start:start+len(v)]
        for side in (1,-1):
            n1=n*side
            b=np.cross(np.where((abs(n1[:,1])>.86)[:,None],[1,0,0],[0,1,0]),n1).astype('f')
            b/=np.maximum(np.linalg.norm(b,axis=1,keepdims=True),1e-6)
            t=np.cross(n1,b)
            emitter=np.ascontiguousarray(v+.0016*n1)
            blocked=np.zeros(len(v),'f')
            for j in range(rays):
                phi=j*2.39996323
                r=math.sqrt((j+.5)/rays)
                ray=math.cos(phi)*r*b+math.sin(phi)*r*t+math.sqrt(1-r*r)*n1
                blocked+=np.maximum(0,1-scene.run(emitter,ray,query='DISTANCE')/.54)**2
            np.maximum(visible,1-blocked/rays,out=visible)
    out=np.rint(255*(.15+.85*light**1.43)).clip(1,255).astype('u1')
    out.tofile(cache)
    return out


def textures(doc,segment,out):
    """Retain high resolution on the lettering and driver-facing panels."""
    sources=[t['source'] for t in doc['textures']]
    roles=defaultdict(set)
    for m in doc['materials']:
        p=m['pbrMetallicRoughness']
        for field,texture in [('base',p.get('baseColorTexture')),('nr',m.get('normalTexture')),
                              ('mr',p.get('metallicRoughnessTexture')),('glow',m.get('emissiveTexture'))]:
            if texture:
                roles[sources[texture['index']]].add((field,m['name']))
    stats=[]
    for j,img in enumerate(doc['images']):
        data=segment(img['bufferView'])
        im=Image.open(BytesIO(data))
        original=im.size
        names=[name for _,name in roles[j]]
        color=any(role in ('base','glow') for role,_ in roles[j])
        paint=any(n.startswith(('Racing blue','Disruptobull','Race transfers','Race number')) for n in names)
        is_mask=any(m['name'] in names and m.get('alphaMode') in ('MASK','BLEND') for m in doc['materials'])
        sidewall='Sidewall' in names
        # Keep decal alpha exact. The sparse launch artwork compresses well
        # without chroma subsampling, as do yellow and blue tyre transfers.
        lossless=color and (paint or is_mask or sidewall or 'Telemetry' in names)
        limit=4096 if paint else 2048 if color or sidewall else 1024
        if paint and im.width>=8192 and im.width>=2*im.height:
            # The 2:1 side pair has twice the UV span of a single 4K sheet.
            # A 6K game image retains the small white stencil discontinuities.
            limit=6144
        if 'Tub' in names or ('Sidewall' in names and not color):
            limit=1024
        if 'Slick' in names:
            limit=2048
        options=dict(quality=95 if color else 91,method=4,lossless=lossless,exact=True)
        cache=CACHE/sha256(data.tobytes()+repr((limit,options)).encode()).hexdigest()
        if not cache.is_file():
            im.thumbnail((limit,limit),Image.Resampling.LANCZOS)
            encoded=BytesIO()
            im.save(encoded,'WEBP',**options)
            cache.write_bytes(encoded.getvalue())
        compressed=cache.read_bytes()
        (out/f'{j}.webp').write_bytes(compressed)
        info=Image.open(BytesIO(compressed))
        stats.append(dict(index=j,name=img.get('name',''),roles=sorted(roles[j]),original=original,
                          game=info.size,lossless=lossless,bytes=len(compressed),
                          mipBytes=round(info.width*info.height*4*4/3)))
    return sources,stats


def prepare(key,path,out,rays):
    out.mkdir(exist_ok=True,parents=True)
    raw=path.read_bytes()
    doc,segment,attr=planes(raw)
    batches,groups,origin,mirrors=geometry(doc,attr)
    vertices=[]
    normals=[]
    occluders=[]
    rows=[]
    total=0
    for j,((node,mat,tag),(vs,fs,count)) in enumerate(batches.items()):
        v=np.vstack(vs)
        f=np.concatenate(fs)
        assert np.isfinite(v).all() and f.min()>=0 and f.max()<count and len(f)%3==0
        v.tofile(out/f'{j}.v')
        f.tofile(out/f'{j}.f')
        vertices.append(v[:,:3]+origin[node])
        normals.append(v[:,3:6])
        if doc['materials'][mat].get('alphaMode') not in ('MASK','BLEND'):
            occluders.append(f+total)
        rows.append((node,mat,tag,count))
        total+=count
    pos=np.vstack(vertices).astype('<f4')
    normal=np.vstack(normals).astype('<f4')
    faces=np.concatenate(occluders).reshape(-1,3).astype('<i4')
    print(key,len(pos),'vertices',len(rows),'batches, baking',rays,'rays per side',flush=True)
    ao=bake(pos,normal,faces,rays)
    ao.tofile(out/'ao')
    sources,stats=textures(doc,segment,out)
    links=json.loads((ROOT/'source/links.json').read_text())
    olinks={name:spec for name,spec in links.items() if name in groups}
    bounds=[pos.min(0).tolist(),pos.max(0).tolist()]
    meta=dict(key=key,source=sha256(raw).hexdigest(),groups=groups,materials=doc['materials'],
              images=sources,parts=rows,links=olinks,mirrors=mirrors,bounds=bounds,
              count=len(doc['images']),rays=rays)
    (out/'parts.json').write_text(json.dumps(meta,separators=(',',':')))
    (out/'maps.json').write_text(json.dumps(stats,indent=2))
    print(key,'bounds',np.round(bounds,5).tolist(),len(olinks),'links,',
          round(sum(t['mipBytes'] for t in stats)/2**20,1),'MiB RGBA8 with mips',flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',type=Path,default=ROOT)
    p.add_argument('--out',type=Path,default=ROOT/'work/game')
    p.add_argument('--rays',type=int,default=64)
    p.add_argument('--car',choices=list(CARS))
    a=p.parse_args()
    CACHE.mkdir(exist_ok=True,parents=True)
    if a.rays<1:
        raise ValueError('At least one visibility sample is required.')
    for k,filename in CARS.items():
        if not a.car or k==a.car:
            prepare(k,a.input/filename,a.out/k,a.rays)
