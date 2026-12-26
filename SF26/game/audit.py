"""Read back the actual compressed bundle. Compare deformed WebGL vertices with Blender equations."""
from pathlib import Path
import json,sys,os,hashlib,gzip,base64,io
from collections import Counter
import numpy as np
from PIL import Image
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'source'))
from parts import GLB
from arms import binding,poses,STEP,COUNT
key='ferrari_sf26_44'
bundle=Path(sys.argv[1]) if len(sys.argv)>1 else base/'work'/f'{key}.js'
master=GLB(base/'SF26.glb');j=master.j
folder=base/'work'/key
blob=bundle.read_bytes()
text=blob.split(b'__vdCarData("'+key.encode()+b'","')[1].split(b'"')[0]
raw=gzip.decompress(base64.b64decode(text,validate=True))
size=int.from_bytes(raw[:4],'little')
meta=json.loads(raw[4:4+size]);offset=(size+7)&~3
def field(spec):
    start,length=spec
    assert 0<=start and start+length+offset<=len(raw) and length>0 and start%4==0
    return memoryview(raw)[offset+start:offset+start+length]
assert len(meta['maps'])==len(master.j['images'])
assert meta['groups']==json.loads((base/'game/groups.json').read_text())
data=dict(sha256=hashlib.sha256(blob).hexdigest(),textures=[],materials=len(meta['materials']),batches=len(meta['parts']))
for ref,source in zip(meta['maps'],j['images']):
    im=Image.open(io.BytesIO(field(ref)))
    name=source['name']
    original=Image.open(io.BytesIO(master.buffer(source['bufferView'])))
    lossless=name.startswith(('sf25_','numbers_','Identity','Roundel','VisorTape','Telemetry'))
    if lossless:
        assert im.size==original.size and original.convert('RGBA').tobytes()==im.convert('RGBA').tobytes(),name
    im.load()
    data['textures'].append(dict(name=name,resolution=im.size,verified_lossless=lossless))
counts=np.zeros(3,int);maxpos=0.;maxuv=0.;maxnormal=0.;nverts=0;printed=0;minimum=255;maximum=0
split=Counter();byNode=Counter()
for i,(node,mat,tag,n,low,span,values,levels,exact) in enumerate(meta['parts']):
    assert node in meta['groups']
    name=meta['materials'][mat]['name'];v=field(values)
    assert len(v)==n*17
    pos=(np.array(low)+np.frombuffer(v,'<u2',count=n*5).reshape(5,n).T*np.array(span)/65535).astype('f')
    normal=np.frombuffer(v,'<i2',count=n*3,offset=n*10).reshape(-1,3)/32767.
    ao=np.frombuffer(v,'u1',count=n,offset=n*16)
    minimum=min(minimum,int(ao.min()));maximum=max(maximum,int(ao.max()))
    assert np.isfinite(pos).all() and np.isfinite(normal).all()
    if exact:
        pos[:,3:]=np.frombuffer(field(exact),'<f4').reshape(-1,2);printed+=n
        assert levels[0]==levels[1]==levels[2]
    if name.startswith(('sf25_paints','sf25_decals','sf25_sw_decals','numbers_')):assert exact
    ref=np.fromfile(folder/f'{i}.v','<f4').reshape(-1,8)
    maxpos=max(maxpos,float(np.linalg.norm(pos[:,:3]-ref[:,:3],axis=1).max()))
    maxnormal=max(maxnormal,float(np.abs(normal-ref[:,3:6]).max()))
    if exact:maxuv=max(maxuv,float(np.abs(pos[:,3:]-ref[:,6:]).max()))
    prior=0
    for k,m in enumerate(levels):
        a=np.frombuffer(field(m),'<u4' if n>65535 else '<u2')
        assert len(a)%3==0 and a.max()<n and len(a)>=prior,(node,name,k)
        prior=len(a);counts[k]+=len(a)//3
        if k==2:assert np.array_equal(a,np.fromfile(folder/f'{i}.f','<u4'))
    nverts+=n
    kind=next((x for x in ['Carrier','Spin','King','Camber','Sleeve','Hand','Paddle','Actuator','Piston','Rev','Ankle','Pedal'] if node.startswith(x)),node)
    byNode[kind]+=len(a)//3;split[name]+=len(a)//3
assert counts.tolist()==meta['triangles'] and counts[-1]==sum(len(f) for _,f,_ in master.primitives())
assert maxpos<.0001 and maxuv==0 and maxnormal<.00004 and 0<minimum<=maximum<=255
data.update(vertices=nverts,triangles=counts.tolist(),exact_graphic_uv_vertices=printed,max_graphic_uv_error=maxuv,
  vertex_occlusion_range=[minimum,maximum],max_position_quantization_mm=maxpos*1000,max_signed_normal_component_error=maxnormal,by_assembly=byNode,by_material=split)
table=json.loads((base/'work/poses.json').read_text())
reference=poses()[0]
frames=np.asarray(meta['arms']['poses'][0]).reshape(reference.shape)
assert np.max(abs(frames-reference))<6.e-9
raw=np.array(table['rest']);side=raw[:,0];points=raw[:,1:].copy();points[:,0]*=side
bones,w=binding(points);coord=np.c_[points,np.ones(len(points))]
native=json.loads((base/'checks/clearance.json').read_text())['tests']['steering']['samples']
worst=0.;worst_angle=0.
for step,(degrees,theta,front,rear,fl,fr,values) in enumerate(table['samples']):
    measured=native[step]
    assert measured[0]==degrees
    target=np.radians(np.array(measured[1:4]))
    worst_angle=max(worst_angle,float(max(abs(target-[fl,fr,-theta]))))
    drs=step/72
    assert abs(front-meta['aero']['front']*drs)<1.e-8 and abs(rear-meta['aero']['rear']*drs)<1.e-8
    phase=COUNT-side*theta*180/np.pi/STEP
    t=np.floor(phase).astype(int);f=(phase-t)[:,None,None]
    def at(ids):return reference[t,ids]*(1-f)+reference[t+1,ids]*f
    mats=at(bones)*(1-w[:,None,None])+at(bones+1)*w[:,None,None]
    calc=np.einsum('vij,vj->vi',mats,coord)
    calc[:,0]*=side
    err=np.linalg.norm(calc-np.array(values).reshape(-1,3),axis=1)
    worst=max(worst,float(err.max()))
assert worst<1.e-6 and worst_angle<1.e-6 and len(table['samples'])==73
data.update(arm_check=dict(samples=len(table['samples']),vertices_checked_finite_per_pose=table['vertices'],
   points_compared_to_blender_per_pose=len(points),max_position_difference_mm=worst*1000,
   max_kinematic_angle_difference_rad=worst_angle,normal_range=[table['minNormal'],table['maxNormal']]))
data['passed']=True
(base/'checks/bundle.json').write_text(json.dumps(data,indent=2,ensure_ascii=False))
print('Asset OK',nverts,counts,maxpos,maxuv,data['arm_check'])
