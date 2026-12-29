"""Independently decode the installed wire format and validate every LOD."""
import base64
import gzip
import io
import json
import struct
from hashlib import sha256
import numpy as np
from PIL import Image
from install import ROOT,DATA,digest

dest=ROOT/'RB14/checks/game'
work=ROOT/'RB14/work/game'
dest.mkdir(exist_ok=True,parents=True)


def bank(key):
    wire=(ROOT/'Garage/data'/(key+'.js')).read_bytes()
    marker=b'window.__vdCarData("'+key.encode()+b'","'
    assert wire.count(marker)==1 and wire.endswith(b'");\n')
    blob=base64.b64decode(wire.split(marker,1)[1][:-4],validate=True)
    raw=gzip.decompress(blob)
    n=struct.unpack_from('<I',raw)[0]
    table=json.loads(raw[4:n+4])
    assert table['key']==key and table['format']==1
    return table,memoryview(raw)[(7+n)&~3:]


def verify(key,glb):
    data,body=bank(key)
    common,shared=bank(DATA[0])
    assert common['signature']==data['signature']
    original=ROOT/'RB14'/glb
    assert data['source']==digest(original)
    with original.open('rb') as file:
        n=struct.unpack_from('<I',file.read(20),12)[0]
        src=json.loads(file.read(n))
    triangles=sum(src['accessors'][p['indices']]['count']//3 for o in src['nodes']
                  if 'mesh' in o for p in src['meshes'][o['mesh']]['primitives'])
    def get(ref):
        split,at,size=ref
        store=[shared,body][split]
        assert at%4==0 and size>0 and 0<=at<=len(store)-size
        return store[at:at+size]
    maps=[]
    stats=json.loads((work/key/'maps.json').read_text())
    for j,r in enumerate(data['maps']):
        item=get(r)
        im=Image.open(io.BytesIO(item))
        im.load()
        w,h=im.size
        assert im.format=='WEBP' and [w,h]==stats[j]['game']
        assert max(w,h)<=6144 and sufficient_resolution(stats[j],w)
        maps.append(dict(index=j,name=stats[j]['name'],w=w,h=h,shared=r[0]==0,sha256=sha256(item).hexdigest()))
        mappedImages.add(tuple(r) if not r[0] else (key,*r))
    assert len(maps)==data['count']
    groups=data['groups']
    assert groups['RB14'][0] is None and not any(g.startswith('FrontFlap') for g in groups)
    for g in ('Rack','PaddleL','PaddleR','ClutchL','ClutchR','Helmet',
              'DRSPaddleR','HandL','HandR','SuitTorso','SleeveL','SleeveR','AnkleL','AnkleR'):
        assert g in groups,g
    assert groups['RearFlap'][0]=='Chassis'
    np.testing.assert_allclose(groups['RearFlap'][1],[0,.9598,2.239],atol=1e-5)
    assert len(data['links'])==27 and data['links']==json.loads((ROOT/'RB14/source/links.json').read_text())
    for node,(a,b,tip) in data['links'].items():
        assert groups[node][0]=='Chassis' and tip in groups and np.linalg.norm(np.subtract(a,b))>.075
    for wheel in ('FL','FR','RL','RR'):
        x=.8475 if wheel[0]=='F' else .7975
        z=-1.775 if wheel[0]=='F' else 1.775
        np.testing.assert_allclose(groups['King'+wheel][1],[x if wheel[1]=='R' else -x,.335,z],atol=1e-6)
        assert groups['Spin'+wheel][0]=='King'+wheel and groups['Carrier'+wheel][0]=='Spin'+wheel
    counts=np.zeros(3,'i8')
    vertices=0
    labels=[]
    materials=[]
    wheelFaces=0
    for node,mid,tag,n,lo,size,streams,levels in data['parts']:
        assert node in groups and len(levels)==3 and len(streams)==4
        assert all(np.isfinite(lo)) and min(size)>0
        assert [len(get(r)) for r in streams]==[6*n,4*n,6*n,n]
        vertices+=n
        m=data['materials'][mid]
        materials.append(m['name'])
        labels.append(tag)
        if m.get('extras',{}).get('rb14Palette'):
            uv=np.frombuffer(get(streams[1]),'<u2')[:n]
            palette=np.rint(lo[3]+uv/65535*size[3]).astype('i4')
            assert palette.min()>=0 and palette.max()<len(data['materials'])
        else:
            palette=None
        for level,r in enumerate(levels):
            faces=np.frombuffer(get(r),'<u4' if n>65535 else '<u2').reshape(-1,3)
            assert len(faces)>0 and faces.max()<n
            if palette is not None:
                f=palette[faces]
                assert np.all(f[:,0]==f[:,1]) and np.all(f[:,1]==f[:,2])
            counts[level]+=len(faces)
        if node.startswith('Carrier'):wheelFaces+=len(faces)
        if m['name']=='Sidewall':
            side=Image.open(io.BytesIO(get(data['maps'][data['images'][m['pbrMetallicRoughness']['baseColorTexture']['index']]])))
            sample=np.asarray(side.convert('RGB').resize((512,512)))
            bright=sample[(sample[:,:,0]>180)&(sample[:,:,1]>157)]
            assert len(bright)>6000
            ink=np.median(bright,axis=0)
            if key=='rb14_03':assert ink[2]>200,ink
            else:assert ink[2]<120,ink
    assert counts.tolist()==data['triangles'] and counts[-1]==triangles
    assert data['vertexCount']==vertices
    assert labels.count('LED')==15 and labels.count('LCD')==1 and labels.count('Shroud')>=1
    assert labels.count('Mirror L')==labels.count('Mirror R')==1
    assert materials.count('Sidewall')==materials.count('Slick')==4
    assert 'RB14 helmet' in materials and 'Glove1' in materials and 'Rain' in materials
    assert any(m.startswith('Disruptobull') for m in materials)==(key=='rb14_03')
    if key=='rb14_03':assert not set(materials).intersection({'Racing blue','Race transfers','Race number'})
    return dict(triangles=counts.tolist(),glbTriangles=triangles,vertices=vertices,carrierFaces=wheelFaces,
                logoRGB=ink.tolist(),imageTable=maps,activeMaterials=sorted(set(materials)))


def sufficient_resolution(stats,w):
    return w>=min(4096,stats['original'][0]) if stats['name'] in ('Disruptobull','Race4','Race25') else True


if __name__=='__main__':
    mappedImages=set()
    report=json.loads((work/'packing.json').read_text())
    for key,entry in [(DATA[0],report['bundle']),*report['models'].items()]:
        assert entry['sha256']==digest(ROOT/'Garage/data'/(key+'.js'))
    for car,key in (('RB14','rb14_33'),('RB14D','rb14_03')):
        checks=verify(key,car+'.glb')
        report['models'][key]['verified']=checks
        print(key,checks['triangles'],'ink',checks['logoRGB'])
    images={v['sha256']:round(v['w']*v['h']*4*4/3) for m in report['models'].values() for v in m['verified']['imageTable']}
    assert len(images)==len(mappedImages) and sum(images.values())==report['jointTextureBytes']
    report['uniqueTextures']=len(images)
    print(len(images),'unique WEBP maps, all triangle indices and joints validated.')
    (dest/'data.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
