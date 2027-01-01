"""2026-12-26 · Codex。以项目同一读取器对输出模型做独立数值复验。"""
import csv,sys
from survey import ROOT,GLB,Path,hashlib,json,Image,np

folder=ROOT/(sys.argv[1] if len(sys.argv)>1 else '.')
checks=folder/'checks'
checks.mkdir(exist_ok=True)
path=folder/'A526.glb'
model=GLB(path)
doc=model.j
spec=json.loads((folder/'game/model.json').read_text(encoding='utf8'))
assert all('uri' not in im for im in doc['images']+doc['buffers'])
assert not (doc.get('cameras') or doc.get('lights'))
nodes={n['name']:n for n in doc['nodes']}
assert len(nodes)==len(doc['nodes'])
for name in ['A526','Chassis','Rack','WheelIncline','Telemetry','FrontL','FrontR','RearFlap','RearRam',
             'ClutchL','ClutchR','PaddleL','PaddleR','AeroButton','RamRod',*(f'Shift {i:02d}' for i in range(1,16))]:
    assert name in nodes,name
assert nodes['A526']['extras']['Car'].endswith('#10')
for w,ctr in spec['wheels'].items():
    for i in ['King','Incline','Carrier','Spin']:assert i+w in nodes
    assert np.allclose(nodes['King'+w]['translation'],ctr,atol=1.e-6)
    assert abs(ctr[2] - (-1.7 if w[0]=='F' else 1.7)) < 1.e-6
for name,rec in spec['hinges'].items():
    assert np.allclose(nodes[name]['translation'],rec['pivot'],atol=1.e-6),name
    assert abs(np.linalg.norm(rec['axis'])-1)<1.e-6
assert len(spec['hinges'])==4
assert all(key in spec['cameras'] for key in ['Panel','Pilot','Hero','Service','Paddles','OnboardDetail'])
for key,cam in spec['cameras'].items():
    assert cam['aspect']>0 and cam['lens']>0
    delta=np.array(cam['aim'])-cam['position']
    assert np.linalg.norm(delta)>0
    assert abs(np.dot(delta/np.linalg.norm(delta),cam['up']))<.00001,key
assert all(k in nodes for k in ['Ink  /  10    L','Ink  /  10    R'])
assert all('43    ' not in k and 'Colapinto' not in k for k in nodes)
assert not any('Photography' in n or 'Slate   /' in n for n in nodes)
triangles,vertices=0,0
lo,hi=np.full(3,np.inf),np.full(3,-np.inf)
degenerate={}
backwards={}
no_uv=[]
counts={}
tyres={}
for m,group,material,xyz,indices,normal,uv in model.primitives():
    name=doc['meshes'][m]['name']
    material=doc['materials'][material]
    mat=material['name']
    assert np.isfinite(xyz).all() and np.isfinite(normal).all()
    assert np.isfinite(uv).all() if uv is not None else True
    assert indices.min()>=0 and indices.max()<len(xyz)
    if uv is None and ('baseColorTexture' in material.get('pbrMetallicRoughness',{}) or 'normalTexture' in material):
        no_uv.append(name)
    lo=np.minimum(lo,xyz.min(0)); hi=np.maximum(hi,xyz.max(0))
    a,b,c=xyz[indices[:,0]],xyz[indices[:,1]],xyz[indices[:,2]]
    face=np.cross(b-a,c-a)
    area2=np.linalg.norm(face,axis=1)
    small=int(np.sum(area2<1.e-15))
    if small:degenerate[name]=small
    wrong=int(np.sum(np.sum(normal[indices].mean(axis=1)*face,axis=1)<-1.e-10))
    if wrong/max(len(indices),1)>.012:backwards[name]=(wrong,len(indices))
    if group.startswith('Carrier'):
        tag=group[-2:]
        tyres[tag]=min(tyres.get(tag,np.inf),float(xyz[:,1].min()))
    triangles+=len(indices)
    vertices+=len(xyz)
    counts[mat]=counts.get(mat,0)+len(indices)
textures={}
for tex in doc['textures']:
    j=tex['source']
    im=doc['images'][j]
    ref=ROOT/'textures'/(im['name']+'.png')
    img=model.image(doc['textures'].index(tex))
    img.load()
    check={'size':list(img.size),'bytes':len(model.buffer(im['bufferView']))}
    if ref.exists():
        original=Image.open(ref)
        assert img.size==original.size
        # glTF 把粗糙度封装在金属度纹理的 G 通道，其余通道不是灰阶的副本。
        if im['name'].endswith('_R'):
            diff=np.array(img.convert('RGB'))[:,:,1]!=np.array(original.convert('RGB'))[:,:,0]
            check['channel']='G'
        else:
            diff=np.any(np.array(img.convert('RGBA'))!=np.array(original.convert('RGBA')),axis=2)
        check['changedPixels']=int(diff.sum())
    textures[im['name']]=check
facts=dict(author='Codex',file=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
    bytes=path.stat().st_size,nodes=len(nodes),meshes=len(doc['meshes']),triangles=triangles,
    vertices=vertices,materials=len(doc['materials']),images=len(doc['images']),
    min=lo.round(6).tolist(),max=hi.round(6).tolist(),size=(hi-lo).round(6).tolist(),
    tyreMinY=tyres,viewCount=len(spec['cameras']),steeringLinks=sum('A526Joint' in n.get('extras',{}) for n in doc['nodes']),
    reusedParts=len(spec['parts']),hinges=len(spec['hinges']),degenerate=sum(degenerate.values()),
    texturesWithoutUV=len(no_uv),dominantNormalFlags=len(backwards))
print(json.dumps(facts,ensure_ascii=False,indent=2))
print('extremes',sorted(degenerate.items(),key=lambda p:-p[1])[:6],no_uv[:8],list(backwards.items())[:6])
print('decoded pixel differences',{k:d['changedPixels'] for k,d in textures.items() if d.get('changedPixels')})
(checks/'geometry.json').write_text(json.dumps(dict(facts=facts,textures=textures,matTriangles=counts,
    noUV=no_uv,flags=backwards,degenerate=degenerate),ensure_ascii=False,indent=2),encoding='utf8')
assert min(tyres.values())>-.002 and max(tyres.values())<.002
assert lo[1]>-.002 and hi[1]<1.35 and hi[2]>2.35 and lo[2]<-2.8
assert abs(hi[0]+lo[0])<.001 and 1.885<hi[0]-lo[0]<1.926
assert len(tyres)==4
assert not no_uv
assert not degenerate
assert all(d.get('changedPixels',0)==0 for d in textures.values())
assert all(k in textures for k in ['A526_PZero','A526_Slick','Transfers','Telemetry','Carbon'])
print('GLB check passed')
