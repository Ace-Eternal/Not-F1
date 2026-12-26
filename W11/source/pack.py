"""Pack Blender's three GLBs for this game's offline WebGL2 renderer.
Batch by pivot and PBR material, atlas constant finishes, quantize buffers.
The source GLB stays full resolution, with its named, editable parts intact.
"""
import base64, io, json, os, struct, sys
from pathlib import Path
from collections import defaultdict
import hashlib, shutil, subprocess, tempfile
import numpy as np
import arms,glove
from rotor import stays_on_axle
from PIL import Image
SRC=Path(__file__).resolve().parent
ROOT=SRC.parent
GAME=ROOT.parent/'index.html'
CACHE=Path(sys.argv[1])
def b64(b):return base64.b64encode(b).decode('ascii')
def sRGB(c):return round(255*(12.92*c if c<.0031308 else 1.055*(c**(1/2.4))-.055))
def vec3(v):return [round(float(a),6) for a in v]
def image(name):
    im=Image.open(ROOT/'textures'/(name+'.png')).convert('RGB')
    # The portable master keeps the original PNGs. Use WebP for the inline copy.
    if name=='Nose':im=im.resize((1024,4096),Image.Resampling.LANCZOS)
    buf=io.BytesIO()
    im.save(buf,format='WEBP',quality=96 if name in ('Markings','Body_L','Body_R','Nose','Slick','Slick_R','Slick_N','Sidewall','Sidewall_R','Sidewall_N') else 89,lossless=name.endswith('_MR') or name in ('Carbon','Carbon_R','Carbon_N'),method=5)
    return 'data:image/webp;base64,'+b64(buf.getvalue())
def accessibility(batches,groups,lod):
    positions=[];normals=[];faces=[];category=[];radius=[];base=0
    for (name,mat),items in batches.items():
        pivot=np.zeros(3,'f');ancestors=set();current=name
        while current:
            ancestors.add(current)
            current,offset=groups[current];pivot+=offset
        person=bool(ancestors & {'Pilot','Gloves'})
        spinning=name.startswith('Spin')
        kind=1 if person else 2 if spinning else 0
        size=.063 if 'Rack' in ancestors else .102 if person else .086 if spinning else .145
        for v,n,uv,tri in items:
            positions.append(v+pivot);normals.append(n)
            faces.append(tri.reshape(-1,3)+base)
            category.append(np.full(len(v),kind,'u1'))
            radius.append(np.full(len(v),size,'f'))
            base+=len(v)
    buffers=dict(zip(('v','n','idx','kind','radius'),map(np.concatenate,[positions,normals,faces,category,radius])))
    source=SRC/'visibility.py'
    digest=hashlib.sha256(source.read_bytes())
    for values in buffers.values():digest.update(values.tobytes())
    cache=CACHE/('light-'+str(lod)+'-'+digest.hexdigest()[:20]+'.bin')
    if not cache.exists() or cache.stat().st_size!=base:
        blender=os.environ.get('BLENDER') or shutil.which('blender') or '/Applications/Blender.app/Contents/MacOS/Blender'
        with tempfile.TemporaryDirectory() as work:
            np.savez(Path(work)/'input.npz',**buffers)
            subprocess.run([blender,'-b','--factory-startup','--python-exit-code','2','--python',str(source),'--',work],check=True)
            cache.write_bytes((Path(work)/'light.bin').read_bytes())
    samples=cache.read_bytes()
    assert len(samples)==base
    return samples
def uv_detail(uv,indices,quantized,lower,extent):
    """Keep original float UVs on the small folds lost to batch rounding.
    A carbon sheet may span tens of repeats while the edge radius is only
    a few millimetres. Restore only the affected triangle vertices, including
    any neighbour that would flip when one of its corners is restored.
    """
    faces=indices.reshape(-1,3)
    def area(coords):
        corners=coords[faces].astype('float64')
        a=corners[:,1]-corners[:,0];b=corners[:,2]-corners[:,0]
        return a[:,0]*b[:,1]-a[:,1]*b[:,0]
    original=uv.astype('<f4')
    decoded=(np.array(lower)+quantized*(np.array(extent)/65535.)).astype('<f4')
    reference=area(original)
    selected=np.zeros(len(uv),dtype=bool)
    while True:
        mask=np.abs(area(decoded)-reference)>.2*np.abs(reference)
        if not mask.any():break
        ids=np.unique(faces[mask])
        assert not selected[ids].all()
        selected[ids]=True
        decoded[ids]=original[ids]
    ids=np.flatnonzero(selected)
    if not len(ids):return None
    assert len(uv)<2**24
    return b64(np.column_stack((ids,original[ids])).astype('<f4').tobytes())

def meshes(file,lod,*,precision=False,fixed_dash=False,fine_normals=(),preserve_uv=()):
    data=file.read_bytes()
    assert data[:4]==b'glTF' and len(data)==struct.unpack_from('<I',data,8)[0]
    offset=20+struct.unpack_from('<I',data,12)[0]
    g=json.loads(data[20:offset])
    raw=memoryview(data)[offset+8:]
    def access(index):
        a=g['accessors'][index];v=g['bufferViews'][a['bufferView']]
        assert 'byteStride' not in v
        width={'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]
        arr=np.frombuffer(raw,dtype={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']],count=a['count']*width,offset=v.get('byteOffset',0)+a.get('byteOffset',0))
        return arr.reshape((-1,width))
    groups={};mats={};plain=[];batches=defaultdict(list)
    for m in g['materials']:
        p=m['pbrMetallicRoughness']
        cc=m.get('extensions',{}).get('KHR_materials_clearcoat',{}).get('clearcoatFactor',0)
        color=[sRGB(c) for c in p.get('baseColorFactor',[1]*3)[:3]]
        name=m['name']
        mats[name]=[color,round(p.get('metallicFactor',1),3),round(p.get('roughnessFactor',1),3),round(cc,3)]
        if 'baseColorTexture' not in p and name not in fine_normals and name not in ('Silver','Nickel','Rain','Glass','Visor','Brake'):
            plain.append(name)
    plain.sort()
    on_axle=defaultdict(set)
    def visit(idx,parent):
        n=g['nodes'][idx]
        assert not any(k in n for k in ('scale','matrix'))
        if 'rotation' in n:
            # The display car serialises this fixed camber on the upright.
            # Its live steering angle is applied around the vertical axis.
            assert (precision or 'FrontWing' in fine_normals) and n['name'] in ('KingFL','KingFR'),n['name']
            camber=(.039 if 'FrontWing' in fine_normals else .07)*(1 if n['name']=='KingFR' else -1)
            assert np.allclose(n['rotation'],[0,0,np.sin(camber/2),np.cos(camber/2)],atol=1e-6)

        if 'mesh' in n:
            assert 'translation' not in n
            for pr in g['meshes'][n['mesh']]['primitives']:
                a=pr['attributes']
                key=g['materials'][pr['material']]['name']
                vertex=access(a['POSITION']);normal=access(a['NORMAL'])
                count=vertex.shape[0]
                tex=access(a['TEXCOORD_0']) if 'TEXCOORD_0' in a else np.zeros((count,2),'f')
                if parent=='LCD' and fixed_dash:
                    tex=(tex-tex.min(axis=0))/np.maximum(np.ptp(tex,axis=0),1.e-9)
                elif parent=='LCD':tex=np.column_stack((.5+vertex[:,0]/.124,1-(vertex[:,1]+.006)/.064))
                if parent.startswith('Rev'):
                    key='Lamp'+str(int(parent[3:])//5)
                elif key in plain:
                    tex=np.broadcast_to([(.5+plain.index(key))/len(plain),.5],(count,2))
                    key='Palette'
                indices=access(pr['indices']).ravel().astype('uint32')
                assert indices.max()<count and len(indices)%3==0
                assert np.isfinite(vertex).all() and np.isfinite(normal).all() and np.isfinite(tex).all()
                if parent.startswith('Spin') and stays_on_axle(n['name']):
                    on_axle[parent,key].add(len(batches[parent,key]))
                batches[parent,key].append((vertex,normal,tex,indices))
        else:
            parentKey=n['name']
            groups[parentKey]=[parent,vec3(n.get('translation',[0,0,0]))]
            for i in n.get('children',[]):visit(i,parentKey)
    for idx in g['scenes'][g.get('scene',0)]['nodes']:visit(idx,None)
    light=accessibility(batches,groups,lod);start=0
    # Sample occlusion with all parts in their original order. Only then
    # separate the rotating brake and stub axle from the detachable rim.
    packed_batches=defaultdict(list)
    for (parent,mat),items in batches.items():
        keep=on_axle[parent,mat]
        if keep:
            rotor='Rotor'+parent[4:]
            groups[rotor]=groups[parent]
        for j,part in enumerate(items):
            end=start+len(part[0])
            packed_batches[rotor if j in keep else parent,mat].append((*part,light[start:end]))
            start=end
    assert start==len(light)
    output=[];triangles=0
    for (parent,mat),items in packed_batches.items():
        vertices,normals,uvs,idx,access_light=zip(*items)
        base=np.cumsum([0]+[len(v) for v in vertices[:-1]])
        indices=np.concatenate([ar+int(offset) for ar,offset in zip(idx,base)])
        triangles+=len(indices)//3
        points=np.concatenate(vertices)
        normals=np.concatenate(normals)
        uv=np.concatenate(uvs)
        # Quantize in the local bounds of the batch, to retain small fasteners.
        vals=np.column_stack([points,uv])
        lower=np.min(vals,axis=0);extent=np.max(vals,axis=0)-lower
        q=np.round((vals-lower)/np.maximum(extent,1.e-10)*65535).astype('<u2')
        # Preserve curved highlights on the low-roughness chrome skin.
        precise=mat in fine_normals or precision and mat in ('Body_L','Body_R','Nose','Deck_L','Deck_R','Markings','Silver','Nickel')
        packed=np.ascontiguousarray(q.T).tobytes()+np.rint(normals*(32767 if precise else 127)).astype('<i2' if precise else 'i1').tobytes()
        packed+=b''.join(access_light)
        packed+=bytes((-len(packed))%4)
        packed+=indices.astype('<u4' if len(points)>65535 else '<u2').tobytes()
        batch=[parent,mat,len(points),vec3(lower),vec3(extent),b64(packed)]
        if parent in ('HandL','HandR'):
            batch.append([b64(target) for target in glove.targets(points,normals,1 if parent=='HandR' else -1)])
        if mat in preserve_uv:
            detail=uv_detail(uv,indices,q[:,3:],batch[3][3:],batch[4][3:])
            if detail:
                if len(batch)==6:batch.append(None)
                batch.append(detail)
        output.append(batch)
    encoded=sum(len(b[5]) for b in output)
    encoded+=sum(len(row) for b in output if len(b)>6 for row in (b[6] or []))
    encoded+=sum(len(b[7]) for b in output if len(b)>7)
    print(file.name,'triangles',triangles,'batches',len(output),'characters',encoded,flush=True)
    return groups,mats,plain,output
def swap(html,start,end,contents):
    if start not in html:raise ValueError(start)
    left,rest=html.split(start,1)
    return left+start+'\n'+contents+'\n'+end+rest.split(end,1)[1]
if __name__=='__main__':
    asset={'lod':[],'arms':arms.payload()}
    for lod in [0,1,2]:
        groups,mats,plain,models=meshes((ROOT/'W11.glb') if lod==2 else CACHE/f'W11-{lod}.glb',lod)
        if lod:
            assert plain==asset['plain'] and groups==asset['groups']
        asset.update(groups=groups,materials=mats,plain=plain)
        asset['lod'].append(models)
    asset['textures']={p.stem:image(p.stem) for p in sorted((ROOT/'textures').glob('*.png'))}
    html=GAME.read_text()
    html=swap(html,'<!-- W11:asset -->','<!-- /W11:asset -->','<script id="w11-data" type="application/json">'+json.dumps(asset,separators=(',',':'))+'</script>')
    html=swap(html,'// W11:renderer','// /W11:renderer',(SRC/'w11.js').read_text().rstrip())
    print('Offline index',len(html.encode()),'bytes')
    GAME.write_text(html)
