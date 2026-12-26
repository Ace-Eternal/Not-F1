"""Build the side-plate reflection scene from the exported front wing.

Only the two polished inboard fences use this map. The regular environment
capture excludes the car, so by itself it cannot reflect adjacent lettering.
Bounds and geometric coordinates are in the sprung chassis frame. UVs are the
same glTF UVs sampled by the directly visible printed face.
"""
from pathlib import Path
import base64,json,struct
import numpy as np

WIDTH=1024
LEAF=4
SURFACES={'Markings':1,'Signal':2,'Ruby':3,'Satin':4,'Titanium':5,'Enamel':6,
          'Silver':7,'Nickel':8,'Carbon':9,'Nose':10,'WingMirror':11}
PARTS=('Front • Emirates cascade','Front • intermediate flap','Flap • gap adjuster',
       'Flap • lower flange','Flap • carbon fold','Flap • gap separator',
       'Front • dished nickel mainplane','Mainplane • composite leading edge',
       'Side fence • middle seal','Side fence • root seal','Side fence • flange seal',
       'Mainplane • seat seal',
       # Keep rays at oblique angles from passing through the nose and
       # finding the paint on the opposite wing.
       'Long keel • nose and forward tub','Nose support • radius','Nose • pylon web',
       'Flap • inboard socket','Socket • hem')


def octahedral(normals):
    # Untextured faces use the two UV components for the smooth glTF
    # normal. Split vertices at the leading radius remain independent.
    unit=normals/np.maximum(np.abs(normals).sum(-1,keepdims=True),1.e-10)
    xy=unit[...,:2]
    folded=(1.-np.abs(xy[...,::-1]))*np.where(xy<0.,-1.,1.)
    return np.where(unit[...,2:]<0.,folded,xy)


def source_triangles(path):
    with Path(path).open('rb') as file:
        head=file.read(20)
        assert head[:4]==b'glTF'
        doc=json.loads(file.read(struct.unpack_from('<I',head,12)[0]))
        size,kind=struct.unpack('<I4s',file.read(8))
        assert kind==b'BIN\x00'
        # A view into just the binary chunk. Each part has its own UV seams.
        blob=np.memmap(path,mode='r',offset=file.tell(),dtype='u1',shape=size)
        def get(index):
            a=doc['accessors'][index]
            view=doc['bufferViews'][a['bufferView']]
            assert 'byteStride' not in view
            width={'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]
            dtype={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]
            return np.frombuffer(blob,dtype,count=a['count']*width,
                offset=view.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,width)
        nodes=doc['nodes']
        chassis=next(n for n in nodes if n['name']=='Chassis')
        for idx in chassis['children']:
            obj=nodes[idx]
            if not obj['name'].startswith(PARTS):
                continue
            assert not {'rotation','scale','matrix','translation'}.intersection(obj)
            for p in doc['meshes'][obj['mesh']]['primitives']:
                a=p['attributes']
                tri=get(p['indices']).reshape(-1,3)
                v=get(a['POSITION'])[tri]
                mat=doc['materials'][p['material']]['name']
                uv=(get(a['TEXCOORD_0'])[tri] if mat in ('Markings','Carbon','Nose')
                    else octahedral(get(a['NORMAL'])[tri]))
                # One RGBA texel per corner: xyz & U. A fourth texel stores
                # the three V coordinates and the material discriminator.
                batch=np.empty((len(tri),4,4),dtype='<f4')
                batch[:,:3,:3]=v
                batch[:,:3,3]=uv[:,:,0]
                batch[:,3,:3]=uv[:,:,1]
                batch[:,3,3]=SURFACES[mat]
                yield batch

def reflection_tree(path):
    payload=np.concatenate(list(source_triangles(path)))
    xyz=payload[:,:3,:3]
    painted=xyz[payload[:,3,3]==1]
    assert painted.size and painted[:,:,0].min()<-.49 and painted[:,:,0].max()>.49
    assert np.isfinite(payload).all()
    lo,hi=xyz.min(1),xyz.max(1)
    mid=(lo+hi)*.5
    order=np.arange(len(xyz))
    tree=[]
    def split(start,end):
        idx=order[start:end]
        # Each branch carries its escape index for a flat GPU traversal.
        # Four triangles or fewer in a leaf, sorted by centroid.
        n=len(tree)
        tree.append(None)
        lower=lo[idx].min(0)-.000001
        upper=hi[idx].max(0)+.000001
        leaf=0
        if end-start<=LEAF:
            leaf=start*LEAF+(end-start)
        else:
            axis=np.argmax(upper-lower)
            half=(start+end)//2
            order[start:end]=idx[np.argpartition(mid[idx,axis],half-start)]
            split(start,half)
            split(half,end)
        tree[n]=[(*lower,len(tree)),(*upper,leaf)]
    split(0,len(xyz))
    nodes=np.asarray(tree,dtype='<f4').reshape(-1,4)
    packed=np.vstack((nodes,payload[order].reshape(-1,4)))
    packed=np.pad(packed,((0,-len(packed)%WIDTH),(0,0)))
    print('Wing reflections',len(tree),'nodes,',len(payload),'triangles')
    return {'width':WIDTH,'height':len(packed)//WIDTH,'count':len(tree),
            'triangles':len(payload),'surfaces':list(SURFACES),'values':base64.b64encode(packed.tobytes()).decode('ascii')}
