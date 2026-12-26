"""Compare each exported corner, including its winding, normal and seam UV.
The packed source array has already been basis-converted by parts.py.
"""
import sys,io,json
from collections import defaultdict,Counter
from scipy.spatial.transform import Rotation
from scipy.spatial import cKDTree
from parts import *
survey=json.loads((ROOT/'checks/survey.json').read_text())
out=GLB(ROOT/'SF26.glb');doc=out.j
order=np.load(ROOT/'work/corner_order.npz')
pieces=defaultdict(list);face_ids=defaultdict(list)
def walk(i,m):
    o=doc['nodes'][i]
    assert 'scale' not in o and 'matrix' not in o
    w=np.eye(4);w[:3,:3]=Rotation.from_quat(o.get('rotation',[0,0,0,1])).as_matrix()
    w[:3,3]=o.get('translation',[0,0,0]);w=m@w
    k=o.get('extras',{}).get('source_index')
    if k is not None:
        for prim in doc['meshes'][o['mesh']]['primitives']:
            attr=prim['attributes'];idx=out.access(prim['indices']).ravel()
            pos=out.access(attr['POSITION'])[idx]@w[:3,:3].T+w[:3,3]
            norm=out.access(attr['NORMAL'])[idx]@w[:3,:3].T
            uv=out.access(attr.get('TEXCOORD_1',attr['TEXCOORD_0']))[idx]
            pieces[k].append(np.c_[pos,uv,norm])
            face_ids[k].extend(order[o['name']][:,0])
    for c in o.get('children',[]):walk(c,w)
for i in doc['scenes'][doc['scene']]['nodes']:walk(i,np.eye(4))
assert set(pieces)==set(range(33))-{3,4,6,9,10,11}
source_exceptions={0:[29,30,45,46,136,152,153,154,155],1:[1,3,6,8,12,13,23,24,34,58]}
def expected(k,d):
    pos=d['pos'].astype(float)+survey['hull_translation']
    tri,comp=d['tri'],d['index']
    keep=~np.isin(comp,source_exceptions.get(k,[]))
    if k==1:keep&=~((comp==0)&(pos[tri,2].max(1)>2.30))
    if k==0:
        ids=np.unique(tri[np.isin(comp,[93,94,95,96])]);x=pos[ids,0]
        pos[ids,0]+=np.sign(x)*.00382*np.clip((.584-abs(x))/.0105,0,1)
    if k==5:
        keep[:]=False
        for tag,fit in survey['corners'].items():
            s=-1 if tag[1]=='L' else 1;front=tag[0]=='F'
            a=np.radians(2.00454 if front else 0)
            c=np.array([s*(.800125 if front else .763569),.35709*np.cos(a)+.033*np.sin(a) if front else .35792,
               -1.521979 if front else 2.010998])
            v=d['pos'].astype(float);ismine=(np.sign(v[:,0])==s)&((v[:,2]<0)==front)
            pair=v-fit['source_centre']
            R=Rotation.from_euler('z',s*a).as_matrix()
            r=np.linalg.norm((pair@R)[:,1:],axis=1)
            delta=np.mean([b['centre_YZ_from_tread'] for b in fit['flanges']],0)
            pos[ismine]=pair[ismine]+c-np.r_[0,delta]@R.T
            keep|=ismine[tri[:,0]]&((np.isin(comp,[0,1,6,7])&(r[tri].min(1)<.210))|np.isin(comp,[2,3,4,5])|((comp>=15)&(comp<50)&~np.isin(comp,[29,30,41]))|(comp>=54))
    idx=tri[keep].ravel()
    return np.c_[pos[idx],d['uv'][idx]*[1,-1]+[0,1],d['norm'][idx]],keep
def canonical(indices):
    r=indices.reshape(-1,3)
    r=np.take_along_axis(r,(np.argmin(r,1)[:,None]+np.arange(3))%3,axis=1)
    return Counter(map(tuple,r))
def corners(a,b):
    # Vertex positions and seam coordinates in one lookup. Interior, repeated
    # vertices are treated as equivalent. Compare oriented FACE multisets too.
    ref=a[:,:5];test=b[:,:5]
    assert len(ref)==len(test),(len(ref),len(test))
    tree=cKDTree(ref)
    d,j=tree.query(test)
    da,ia=tree.query(ref)
    dp=np.linalg.norm(ref[j,:3]-test[:,:3],axis=1)
    du=np.max(abs(ref[j,3:]-test[:,3:]),axis=1)
    back=cKDTree(test).query(ref)[0]
    A,B=canonical(ia),canonical(j)
    # Quantised sub-micron duplicates can have identical positions but distinct
    # nearest matches. Re-query mismatches as complete oriented triangles.
    diff=sum((A-B).values());extra=sum((B-A).values())
    terr=0.
    if diff or extra:
        def faceDist(v,w):
            V=v.reshape(-1,3,5);W=w.reshape(-1,3,5)
            pool=np.vstack([np.roll(V,k,axis=1) for k in range(3)])
            return cKDTree(pool.reshape(-1,15)).query(W.reshape(-1,15))[0].max()
        terr=max(faceDist(test,ref),faceDist(ref,test))
    return dict(max_position_m=float(dp.max()),max_uv=float(du.max()),reverse_position_uv=float(back.max()),
       different_point_indices=int(diff),
       max_ordered_triangle_error=float(terr),oriented_faces_match=bool(terr<1.8e-5 and max(d.max(),back.max())<1.1e-5))
audit={};passed=True
for k in sorted(pieces):
    d=np.load(ROOT/'work'/('%02d.npz'%k));q=np.vstack(pieces[k])
    ref,keep=expected(k,d)
    test=corners(ref,q)
    # Match every corner to the exact input triangle ID. Do not let nearest
    # points at a fold exchange normals, even if the positions and UVs agree.
    ids=np.array(face_ids[k])
    assert np.array_equal(np.sort(ids),np.flatnonzero(keep))
    ordered=q.reshape(-1,3,8)[np.argsort(ids)].reshape(-1,8)
    assert np.max(abs(ordered[:,:3]-ref[:,:3]))<1e-6
    assert np.max(abs(ordered[:,3:5]-ref[:,3:5]))<1e-7
    a=ordered[:,5:];b=ref[:,5:]
    a=a/np.linalg.norm(a,axis=1,keepdims=True);b=b/np.linalg.norm(b,axis=1,keepdims=True)
    angles=np.degrees(np.arctan2(np.linalg.norm(np.cross(a,b),axis=1),(a*b).sum(1)))
    exact=float(angles.max())
    assert exact<.00002,(k,exact)
    test.update(corners_by_source_triangle=len(ordered),max_normal_deg=exact,p99_normal_deg=float(np.percentile(angles,99)))
    if not test['oriented_faces_match'] or test['max_position_m']>1.e-6 or test['max_normal_deg']>.1 or test['different_point_indices']!=0:passed=False
    print(k,len(q)//3,*(f'{test[v]:.5g}' for v in ['max_position_m','max_uv','max_normal_deg','p99_normal_deg','different_point_indices','max_ordered_triangle_error']),test['oriented_faces_match'],flush=True)
    audit[k]=dict(source_faces=len(d['tri']),kept=len(q)//3,retired=int(sum(~keep)),**test)
textures={}
for k in [2,19,20,22,23,1,5,18,21,26]:
    name=source.j['materials'][k]['name'].split('.')[0]+'_%02d'%k
    m=next(a for a in doc['materials'] if a['name']==name)
    png=Image.open(ROOT/'textures'/(name+'.png'))
    embedded=out.image(m['pbrMetallicRoughness']['baseColorTexture']['index'])
    assert png.convert('RGBA').tobytes()==embedded.convert('RGBA').tobytes(),name
    if k in [2,19,20,23]:assert m['alphaMode']=='BLEND'
    textures[name]=dict(dimensions=png.size,rgba_match=True,alpha=m.get('alphaMode','OPAQUE'))
report=dict(triangles=sum(len(f) for _,f,_ in out.primitives()),meshes=len(doc['meshes']),materials=len(doc['materials']),images=len(doc['images']),
    source_faces=sum(len(f) for _,f,_ in source.primitives()),retained=sum(x['kept'] for x in audit.values()),
    originally_edited={'0':'Replaced four heat shrouds and five bridge/seal details, relieved the hidden faces of four tip seals up to 3.82 mm',
       '1':'Rebuilt ten mechanical adjusters and terminal exhaust segment','5':'Kept spokes and dished face on fitted axes. New barrel, valve tip, spindle and centre lock.',
       '3,4,6':'Rebuilt brakes, sidewalls and belt','9,10,11':'Replaced baked energy bars with full LCD'},
    results=audit,texture_pixels=textures,passed=passed)
(ROOT/'checks/geometry.json').write_text(json.dumps(report,indent=2,ensure_ascii=False))
assert passed
