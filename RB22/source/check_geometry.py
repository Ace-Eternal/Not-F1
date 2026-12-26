"""Verify exported triangle positions against untouched model and compare printed UVs."""
from parts import *
from scipy.spatial import cKDTree
out=GLB(ROOT/'RB22.glb')
doc=out.j
components={}
def visit(i,t):
    obj=doc['nodes'][i]
    assert 'rotation' not in obj and 'scale' not in obj and 'matrix' not in obj
    t=t+np.array(obj.get('translation',[0,0,0]))
    k=obj.get('extras',{}).get('source_index')
    if k is not None:
        for p in doc['meshes'][obj['mesh']]['primitives']:
            a=p['attributes'];idx=out.access(p['indices']).ravel()
            xyz=out.access(a['POSITION'])[idx]+t
            uv=out.access(a['TEXCOORD_0'])[idx] if k in (5,15,17) else np.zeros((len(idx),2))
            components.setdefault(k,[]).append(np.c_[xyz,uv])
    for child in obj.get('children',[]):visit(child,t)
for i in doc['scenes'][doc['scene']]['nodes']:visit(i,np.zeros(3))
audit={}
for k,data in components.items():
    q=np.vstack(data);cache=np.load(ROOT/'work'/('%02d.npz'%k))
    ids=cache['tri'].ravel()
    ref=cache['pos'][ids]+[0,.032,0];uv=cache['uv'][ids]*[1,-1]+[0,1] if k in (5,15,17) else np.zeros((len(ids),2))
    assert len(q)==len(ref) or (k==1 and len(q)==len(ref)-24)
    D=cKDTree(ref).query(q[:,:3])[0];assert D.max()<1e-6
    assert cKDTree(q[:,:3]).query(ref)[0].max()<1e-6
    def center(a):return a.reshape(-1,3,5).mean(axis=1)
    ref=np.c_[ref,uv]
    err=cKDTree(center(q)).query(center(ref))[0].max()
    assert err<1e-6,(k,err)
    def sets(v):
        uvxyz=v.reshape(-1,3,5)
        # Canonicalise vertex order on both sides by reference point id.
        order=cKDTree(ref).query(uvxyz)[1]
        return set(map(tuple,np.sort(order,axis=1)))
    assert sets(q)==sets(ref),k
    if k in (5,15,17):assert cKDTree(q).query(ref)[0].max()<1e-6
    audit[k]={'source_faces':len(ids)//3,'faces':len(q)//3,'max_position_error_m':float(D.max()),'printed_UV_checked':k in (5,15,17)}
results={'triangles':sum(len(f) for _,f,_ in out.primitives()),'meshes':len(doc['meshes']),'preserved':sum(x['faces'] for x in audit.values()),'groups':audit}
print(results['triangles'],results['preserved'],results['meshes'])
(ROOT/'checks/geometry.json').write_text(json.dumps(results,indent=2))
