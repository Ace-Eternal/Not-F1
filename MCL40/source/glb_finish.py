"""2026-12-26 · Codex。沿用 SF26 的切线与分裂法线校正，输出独立 GLB。"""
from pathlib import Path
import numpy as np
import json,struct,sys
base=Path(__file__).resolve().parents[1]
path=base/'work/Blender.glb'
output=base/(sys.argv[1] if len(sys.argv)>1 else 'MCL40.glb')
buf=bytearray(path.read_bytes())
size,=struct.unpack_from('<I',buf,12)
doc=json.loads(buf[20:20+size])
def view(idx):
    a=doc['accessors'][idx];b=doc['bufferViews'][a['bufferView']]
    n={'VEC4':4,'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]
    t=np.dtype({5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']])
    return np.ndarray((a['count'],n),dtype=t,buffer=buf,offset=28+size+b.get('byteOffset',0)+a.get('byteOffset',0),strides=(b.get('byteStride',n*t.itemsize),t.itemsize))
repairs=0
for mesh in doc['meshes']:
    for p in mesh['primitives']:
        attr=p['attributes']
        if 'TANGENT' not in attr:continue
        tan=view(attr['TANGENT'])
        singular=np.nonzero(np.linalg.norm(tan[:,:3],axis=1)<.001)[0]
        if not len(singular):continue
        normals=view(attr['NORMAL'])
        indices=view(p['indices']).reshape(-1,3)
        for k in singular:
            n=normals[k];neighbors=np.unique(indices[(indices==k).any(axis=1)])
            projected=[]
            for j in neighbors:
                vec=tan[j,:3];v=vec-(vec@n)*n
                projected.append((float(np.linalg.norm(v)),int(j),v))
            length,j,v=max(projected,key=lambda x:x[0])
            if length<.01:
                v=np.cross(n,np.eye(3)[np.argmin(abs(n))]);length=np.linalg.norm(v)
            tan[k,:3]=v/length
            tan[k,3]=1 if tan[j,3]>=0 else -1
            repairs+=1
# 按源角点次序恢复有效原法线。重排过的 UV 保存在网格数据层，按位置校验角点。
order=np.load(base/'work'/'corner_order.npz')
vectors=np.load(base/'work'/'vectors.npz')
singular_tangents=repairs
corners_checked=0
for o in doc['nodes']:
    if 'source_index' not in o.get('extras',{}):continue
    v=vectors[o['name']]
    for p in doc['meshes'][o['mesh']]['primitives']:
        a=p['attributes']
        pos=view(a['POSITION'])
        norm=view(a['NORMAL'])
        pts=pos
        corners=order[o['name']][:,1:].ravel()
        exported=view(p['indices']).ravel()
        assert len(corners)==len(exported) and np.max(np.abs(pts[exported]-v[corners,:3]))<1.e-6,o['name']
        corners_checked+=len(corners)
        idx=np.full(len(pts),-1,'i');idx[exported]=corners
        assert np.all(idx>=0)
        raw=v[:,5:]/np.maximum(1.e-20,np.linalg.norm(v[:,5:],axis=1,keepdims=True))
        nxt=raw[idx]
        assert np.max(abs(nxt[exported]-raw[corners]))<2.e-4,('split-normal collapse',o['name'])
        empty=np.linalg.norm(nxt,axis=1)<.5
        nxt[empty]=norm[empty]
        repairs+=np.count_nonzero(np.linalg.norm(nxt-norm,axis=1)>1.e-6)
        norm[:]=nxt
        if 'TANGENT' in a:
            t=view(a['TANGENT'])[:,:3]
            t-=norm*(t*norm).sum(1,keepdims=True)
            flat=np.linalg.norm(t,axis=1)<1.e-7
            t[flat]=np.cross(norm[flat],np.eye(3)[np.argmin(abs(norm[flat]),axis=1)])
            t/=np.linalg.norm(t,axis=1,keepdims=True)

# glTF 的织物边缘色已包含强度。Blender 导出器只保留白色 Tint 时补入真实权重。
sheen_weights={'Microfibre':.087,'Harness twill':.192,'Harness • seat webbing':.22}
for m in doc['materials']:
    sheen=m.get('extensions',{}).get('KHR_materials_sheen',{})
    if m['name'] in sheen_weights and sheen.get('sheenColorFactor')==[1.,1.,1.]:
        sheen['sheenColorFactor']=[sheen_weights[m['name']]]*3
# 原 UV 存在 Blender 工程及源索引中。独立 GLB 只携带着色器实际读取的顶点通道。
def referenced_texture_keys(block):
    for key,value in block.items():
        if not isinstance(value,dict):continue
        if key.endswith('Texture') and 'index' in value:yield key,value
        else:yield from referenced_texture_keys(value)
assert not any(doc.get(key) for key in ('animations','skins'))
used=[]
removed={}
for m in doc['meshes']:
    for primitive in m['primitives']:
        assert not primitive.get('targets')
        attr=primitive['attributes']
        textures=list(referenced_texture_keys(doc['materials'][primitive['material']]))
        channels={f"TEXCOORD_{tex.get('texCoord',0)}" for key,tex in textures}
        assert channels<=set(attr)
        for key in list(attr):
            if (key.startswith('TEXCOORD_') and key not in channels or
                    key=='TANGENT' and not any('normal' in label.lower() for label,_ in textures)):
                del attr[key]
                removed[key]=removed.get(key,0)+1
        used.extend([*attr.values(),primitive['indices']])
access_map={idx:i for i,idx in enumerate(sorted(set(used)))}
for m in doc['meshes']:
    for primitive in m['primitives']:
        primitive['indices']=access_map[primitive['indices']]
        primitive['attributes']={k:access_map[v] for k,v in primitive['attributes'].items()}
doc['accessors']=[doc['accessors'][k] for k in access_map]
references=doc['accessors']+doc['images']
assert all('sparse' not in record and 'bufferView' in record for record in references)
view_map={idx:i for i,idx in enumerate(sorted({r['bufferView'] for r in references}))}
old_length=doc['buffers'][0]['byteLength']
payload=bytearray()
for key in view_map:
    b=doc['bufferViews'][key]
    assert b['buffer']==0
    start=28+size+b.get('byteOffset',0)
    b['byteOffset']=len(payload)
    payload.extend(buf[start:start+b['byteLength']])
    payload.extend(bytes(-len(payload)%4))
for record in references:record['bufferView']=view_map[record['bufferView']]
doc['bufferViews']=[doc['bufferViews'][k] for k in view_map]
doc['buffers'][0]['byteLength']=len(payload)
doc['asset']['copyright']='Dave Love SketchFab, CC BY 4.0 • 2026 McLaren MCL40, adapted for Not-F1 by Codex'
doc['asset']['extras']={'source':'https://sketchfab.com/3d-models/96214ad5624f42a0861f77008f8d29e7','license':'https://creativecommons.org/licenses/by/4.0/'}
js=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode()
js+=b' '*(-len(js)%4)
new=buf[:12]+struct.pack('<I',len(js))+b'JSON'+js+struct.pack('<I',len(payload))+b'BIN\0'+payload
struct.pack_into('<I',new,8,len(new))
output.write_bytes(new)
report=dict(nodes=len(doc['nodes']),meshes=len(doc['meshes']),materials=len(doc['materials']),
    images=len(doc['images']),bytes=len(new),tangents=int(singular_tangents),normals=int(repairs-singular_tangents),
    corners=corners_checked,removed=removed,saved_buffer_bytes=old_length-len(payload),
    triangles=sum(doc['accessors'][p['indices']]['count']//3 for m in doc['meshes'] for p in m['primitives']))
(base/'checks/export.json').write_text(json.dumps(report,indent=2))
print(output,report)
