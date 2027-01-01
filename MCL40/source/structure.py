"""2026-12-26 · Codex。骨架、原始索引与可逆 UV。沿用 SF26 原件追溯属性。"""
section('00  •  Moving assemblies')
root=groups['MCL40']
root['Author']='Dave Love SketchFab • MCL40 / Not-F1 adaptation by Codex'
root['Credit']=(ROOT/'CREDITS.md').read_text(encoding='utf8')
root['Units']='metres • +Y forward in Blender • -Z forward in glTF'
bpy.data.texts.new('Credits').write(root['Credit'])
for sign in sides:
    for ft in (True,False):
        tag=('F' if ft else 'R')+side(sign)
        center=(sign*(FX if ft else RX),wheel_y(ft),FZ if ft else RZ)
        group('King'+tag,center,'MCL40')
        tilt=group('Camber'+tag,center,'King'+tag)
        tilt.rotation_euler.y=-sign*CAMBER if ft else 0
        group('Spin'+tag,center,'Camber'+tag)
        group('Carrier'+tag,center,'Spin'+tag)
for key,hinge in MODEL['hinges'].items():
    obj=group(key,hinge['center'],'Chassis')
    obj['axis_GLTF']=hinge['axis']
    obj['travel_deg']=hinge['degrees']
group('Rack',WC,'Chassis')
group('Column',(0,WC.y,-.814),'Chassis')
for sign in sides:
    tag=side(sign)
    group('Mirror'+tag,MODEL['mirrors'][tag]['center'],'Chassis')
    group('Pedal'+tag,(sign*.063,.467-RIDE,-1.319),'Chassis')
    group('Rain'+tag,(sign*.57,.883-RIDE,2.324),'Chassis')
group('RainCentre',(0,.396-RIDE,2.295),'Chassis')
summary=[]
trees={}
@lru_cache(None)
def original(k):
    return dict(np.load(ROOT/f'work/{k:02d}.npz'))
def world_source(k,j=None):
    d=original(k);pos=d['pos'].copy();pos[:,1]+=LIFT
    tri=d['tri'] if j is None else d['tri'][np.isin(d['index'],j)]
    return pos,tri
def vertices(k,j):
    p,t=world_source(k,j)
    return p[np.unique(t)]
@lru_cache(None)
def carbon_uv():
    return np.load(ROOT/'work/03-metric.npy')
@lru_cache(None)
def finish_uv():
    return np.load(ROOT/'work/01-metric.npy')

def metric_weave(p,faces,uv,ids,k,triangle_ids):
    """保留源 UV 缝，按物理尺度统一编织，仅坍缩面回退到主轴平面。"""
    if k==3:
        return carbon_uv()[triangle_ids]*15.75
    edges=p[faces[:,1:]]-p[faces[:,0:1]]
    world=np.linalg.norm(np.cross(edges[:,0],edges[:,1]),axis=1)
    t=uv[faces]
    areas=np.abs(np.linalg.det(t[:,1:]-t[:,0:1]))
    rate=np.sqrt(areas/np.maximum(1e-13,world))
    spacing={0:16.45,22:9.65}.get(k,11.50)
    for j in np.unique(ids):
        sel=ids==j
        fallback=sel&((rate<.015)|(rate>800))
        for region in (rate<1,rate>=1):
            valid=sel&region&~fallback&(world>1e-10)
            if not valid.any():continue
            scale=spacing/np.median(rate[valid])
            vec=t[valid]*scale
            t[valid]=vec-np.floor(np.median(vec,axis=(0,1)))
            fallback|=valid&((rate*scale<.42*spacing)|(rate*scale>2.3*spacing))
        if fallback.any():
            normal=np.abs(np.cross(edges[:,0],edges[:,1])).argmax(1)
            for a in range(3):
                b=fallback&(normal==a)
                if b.any():t[b]=p[faces[b]][:,:,[v for v in range(3) if v!=a]]*spacing
    return t
vectors={}
def import_faces(k,ids,owner,name,m,pos=None,norm=None):
    normal=norm
    ids=np.asarray(ids,dtype=np.int32)
    if ids.ndim!=1:raise ValueError(name)
    d=original(k)
    if pos is None:pos=world_source(k)[0]
    if normal is None:normal=d['norm']
    a,inv=np.unique(d['tri'][ids].ravel(),return_inverse=True)
    verts=pos[a];norm=normal[a];tex=d['uv'][a];f=inv.reshape(-1,3)
    islands=d['index'][ids]
    claims[k][ids]+=1
    with attach(owner):
        obj=mesh(name,m,verts,f.tolist(),tex.tolist())
    local=np.empty((len(verts),3),'f')
    obj.data.vertices.foreach_get('co',local.ravel())
    vectors[obj.name]=np.c_[local[:,0],local[:,2],-local[:,1],tex*[1,-1]+[0,1],norm]
    obj['source_index']=int(k)
    obj['components']=','.join('%03d'%i for i in np.unique(islands))
    # 同时保留精确法线，供二次导出核验。
    obj.data.attributes.new('source_vertex','INT','POINT').data.foreach_set('value',np.asarray(a,dtype='i'))
    obj.data.attributes.new('source_normal','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.ascontiguousarray(np.c_[norm[:,0],-norm[:,2],norm[:,1]],dtype='f').ravel())
    obj.data.normals_split_custom_set_from_vertices(np.c_[norm[:,0],-norm[:,2],norm[:,1]].tolist())
    for key,v in [('source_triangle',ids),('component',islands)]:
        obj.data.attributes.new(key,'INT','FACE').data.foreach_set('value',np.asarray(v,dtype=np.int32))
    layer=obj.data.uv_layers[0];layer.name='UVMap'
    if (k in [0,3,12,22] and m in ('Carbon','Woven','Resin','Twill mist','Liner')) or m=='Microfibre' or k==1 and m.startswith('MCL40 • '):
        if k==1:t=finish_uv()[ids]*13.5
        elif m=='Microfibre':t=metric_weave(verts,f,tex,islands,k,ids)*.57
        else:t=metric_weave(verts,f,tex,islands,k,ids)
        layer.uv.foreach_set('vector',np.ascontiguousarray(t,dtype='f').ravel())
        source=obj.data.uv_layers.new(name='Source UV')
        source.uv.foreach_set('vector',np.ascontiguousarray(tex[f],dtype='f').ravel())
        obj.data.uv_layers.active_index=0;obj.data.uv_layers[0].active_render=True
    return obj

claims={i:np.zeros(len(original(i)['tri']),dtype='i') for i in range(27)}
