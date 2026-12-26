"""Complete singular tangent frames on fillet tips using neighbouring surface data."""
from pathlib import Path
import numpy as np
import json,struct,sys
path=Path(sys.argv[1]);buf=bytearray(path.read_bytes())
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
# Preserve the donor's original split normals even where Blender compresses a
# custom normal at a zero-area/near-zero-area surface. Match full-precision
# local corners in the source face order, including coincident UV seams.
order=np.load(path.resolve().parent/'work'/'corner_order.npz')
vectors=np.load(path.resolve().parent/'work'/'vectors.npz')
for o in doc['nodes']:
    if 'source_index' not in o.get('extras',{}):continue
    v=vectors[o['name']]
    for p in doc['meshes'][o['mesh']]['primitives']:
        a=p['attributes']
        pos=view(a['POSITION'])
        uv=view(a.get('TEXCOORD_1',a['TEXCOORD_0']))
        norm=view(a['NORMAL'])
        pts=np.c_[pos,uv]
        corners=order[o['name']][:,1:].ravel()
        exported=view(p['indices']).ravel()
        assert len(corners)==len(exported) and np.max(np.abs(pts[exported]-v[corners,:5]))<1.e-6,o['name']
        idx=np.full(len(pts),-1,'i');idx[exported]=corners
        assert np.all(idx>=0)
        raw=v[:,5:]/np.linalg.norm(v[:,5:],axis=1,keepdims=True)
        nxt=raw[idx]
        assert np.max(abs(nxt[exported]-raw[corners]))<1.e-7,('split-normal collapse',o['name'])
        repairs+=np.count_nonzero(np.linalg.norm(nxt-norm,axis=1)>1.e-6)
        norm[:]=nxt
        if 'TANGENT' in a:
            t=view(a['TANGENT'])[:,:3]
            t-=norm*(t*norm).sum(1,keepdims=True)
            flat=np.linalg.norm(t,axis=1)<1.e-7
            t[flat]=np.cross(norm[flat],np.eye(3)[np.argmin(abs(norm[flat]),axis=1)])
            t/=np.linalg.norm(t,axis=1,keepdims=True)
if repairs:path.write_bytes(buf)
print(path,'split normals and fillet tangents completed:',repairs)
# The input 19 PNG explicitly tags the default IEC sRGB profile. glTF already
# defines base colour as sRGB. Drop the redundant iCCP from this embedded copy
# only, leaving all IDAT bytes unchanged. Keep every other buffer offset stable.
from PIL import Image,ImageCms
import io
changed=False
for img in doc['images']:
    if img['name']!='sf25_sw_decals_19':continue
    record=doc['bufferViews'][img['bufferView']]
    base=28+size+record.get('byteOffset',0);n=record['byteLength']
    field=bytes(buf[base:base+n]);i=8
    while i<len(field):
        l,k=struct.unpack_from('>I4s',field,i)
        if k==b'iCCP':
            icc=Image.open(io.BytesIO(field)).info['icc_profile']
            assert 'sRGB' in ImageCms.getProfileName(ImageCms.ImageCmsProfile(io.BytesIO(icc)))
            raw=field[:i]+field[i+l+12:]
            buf[base:base+n]=raw+bytes(n-len(raw))
            record['byteLength']=len(raw);changed=True;break
        i+=l+12
if changed:
    js=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    new=buf[:12]+struct.pack('<I',len(js))+b'JSON'+js+buf[20+size:]
    struct.pack_into('<I',new,8,len(new))
    path.write_bytes(new)
