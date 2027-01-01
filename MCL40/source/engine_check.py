"""2026-12-26 · Codex。复核原件截面、重建管路和外壳间隙。"""
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import json
import os
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parents[1]
data=json.loads((root/'checks/powertrain.json').read_text())
lift=json.loads((root/'checks/axes.json').read_text())['lift']
s=bpy.context.scene
objects=s.objects
deps=bpy.context.evaluated_depsgraph_get()

@lru_cache(None)
def geometry_of(obj):
    item=obj.evaluated_get(deps)
    mesh=item.data
    v=np.empty((len(mesh.vertices),3),'f')
    mesh.vertices.foreach_get('co',v.ravel())
    m=np.array(item.matrix_world)
    world=v@m[:3,:3].T+m[:3,3]
    gltf=np.c_[world[:,0],world[:,2]-lift,-world[:,1]]*1000
    faces=np.empty((len(mesh.loop_triangles),3),'i')
    mesh.loop_triangles.foreach_get('vertices',faces.ravel())
    tree=BVHTree.FromPolygons(gltf.tolist(),faces.tolist(),all_triangles=True)
    return gltf,faces,tree

def overlaps(ob1,ob2):
    p,f,a=geometry_of(ob1)
    q,g,b=geometry_of(ob2)
    return [(i,j) for i,j in a.overlap(b) if ob1!=ob2 or (i<j and set(f[i]).isdisjoint(g[j]))]

records={}
errors=[]
outer=[x for x in objects if x.type=='MESH' and (x.get('source_index')==1 or x.name.startswith(('Cooling channel','Coke bottle','Sidepod • intake','Floor • tunnels')))]
def inspect(obj):
    hits={part.name:len(contacts) for part in outer if (contacts:=overlaps(obj,part))}
    if hits:errors.append([obj.name,hits])
    return hits

by_name=[]
for info in data['primaries']:
    obj=objects[info['name']]
    by_name.append(obj)
    p,f,tree=geometry_of(obj)
    a=p.reshape(info['rings'],info['segments'],3)
    stations=np.asarray(info['source_sections_px_mm'])
    centers=a.mean(1)
    delta=np.linalg.norm(centers[None,:,:]-stations[:,None,1:4],axis=2)
    nearest=delta.argmin(1)
    error=float(delta.min(1).max())
    rr=np.linalg.norm(a-centers[:,None,:],axis=-1).mean(1)
    radial=float(abs(rr[nearest]-stations[:,-1]).max())
    self_hits=len(overlaps(obj,obj))
    monotone=np.einsum('ijk,ik->ij',np.diff(a,axis=0),np.diff(centers,axis=0)).min()
    rec=records[obj.name]=dict(axis_distance_mm=error,radius_delta_mm=radial,split_crossings=self_hits,
        reversals=bool(monotone<0),outer=inspect(obj))
    if error>.002 or radial>.42 or self_hits or monotone<0:errors.append([obj.name,'shape',rec])
    print(obj.name,round(error,5),round(radial,4),self_hits,round(monotone,5),flush=True)
intersections={}
for a,b in combinations(by_name,2):
    hits=overlaps(a,b)
    if hits:intersections[a.name+' × '+b.name]=len(hits)
for a in objects['Powertrain'].children_recursive:
    if a.type=='MESH' and a.name.startswith(('Coolant • union','Coolant • hose','Ignition • bridge','Manifold • band','Coolant • boot')):
        records[a.name]=dict(outer=inspect(a))
# 展开贴图缝有两组顶点，将每圈第一个和末一个视作相同拓扑位置。
sections=[]
for part,segments in (('annular transition',56),('rolled outlet',112)):
    obj=objects['Exhaust • '+part]
    assert obj.parent==objects['Tailpipe']
    p,f,tree=geometry_of(obj)
    ring=p.reshape(-1,segments+1,3)
    seam=float(np.linalg.norm(ring[:,0]-ring[:,-1],axis=-1).max())
    compact=f//(segments+1)*segments+f%(segments+1)%segments
    contacts=sum(1 for i,j in overlaps(obj,obj) if set(compact[i]).isdisjoint(compact[j]))
    records[obj.name]=dict(rings=len(ring),closed_seam_mm=seam,self_contacts=contacts,outer=inspect(obj))
    sections.append(ring)
    if contacts or seam>.001:errors.append([obj.name,'seam / self',records[obj.name]])
joint_gap=float(np.linalg.norm(sections[0][-1]-sections[1][0,::2],axis=1).max())
records['outlet_joint_mm']=joint_gap
if joint_gap>.001:errors.append(['outlet_joint_mm',joint_gap])

def check_cooling():
    # 追溯 12 号原件的面序。两侧管路沿用原有重建范围，新增分片本身不丢弃三角形。
    report=data['cooling']
    expected={10:173,11:173,15:140,295:4,294:4,**{j:8 for j in range(239,246)}}
    sources={j:[] for j in expected}
    assert objects['CoolerCentre'].parent==objects['Powertrain']
    assert len(report['vanes'])==9 and report['header_bays']==3
    for name,desc in report['sources'].items():
        obj=objects[name]
        assert obj.parent.name==desc['parent']
        assert obj.active_material.name==desc['material']
        face_count=len(obj.data.polygons)
        assert face_count==desc['triangles']
        ids=np.empty(face_count,'i')
        pieces=np.empty(face_count,'i')
        obj.data.attributes['source_triangle'].data.foreach_get('value',ids)
        obj.data.attributes['component'].data.foreach_get('value',pieces)
        for j in desc['source']:sources[j].extend(ids[pieces==j].tolist())
    assert all(len(sources[j])==len(set(sources[j]))==n for j,n in expected.items())
    top=objects['Intake • cooler fins']
    back=objects['Overhead • rolled vane returns']
    core=objects['Overhead • cooler matrix']
    flank=objects['Overhead • exit fences']
    assert all(o.parent==objects['CoolerCentre'] for o in (top,back,core,flank))
    p,f,_=geometry_of(top)
    q,g,_=geometry_of(back)
    # 仅折边和顶片共用的接触坐标合并，检查每条边有且只有两个反向相邻面。
    world=np.concatenate((p,q)).astype(float)
    all_tris=np.concatenate((f,g+len(p)))
    _,weld=np.unique(np.round(world,3),axis=0,return_inverse=True)
    compact=weld.reshape(-1)[all_tris]
    edges=np.vstack([compact[:,[k,(k+1)%3]] for k in range(3)])
    counts=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)[1]
    assert (counts==2).all() and len(np.unique(edges,axis=0))==len(edges)
    local=world-world.mean(0)
    closed_volume=float(np.einsum('ij,ij->',local[all_tris[:,0]],
                         np.cross(local[all_tris[:,1]],local[all_tris[:,2]]))/6.)
    assert closed_volume>0
    matrix=geometry_of(core)[2]
    walls=geometry_of(flank)[2]
    matrix_contacts=sum(len(overlaps(o,core)) for o in (top,back))
    if matrix_contacts:errors.append(['central cooler',matrix_contacts])
    samples=np.vstack((world,world[all_tris].mean(1)))
    clearance=min(matrix.find_nearest(v)[-1] for v in samples)
    sides=[]
    for record in report['vanes']:
        n=record['vertices']
        rows=q[record['first']:record['first']+4*n].reshape(4,n,3)
        assert np.allclose(rows[0,:,1]-rows[-1,:,1],record['fold_mm'],atol=.001)
        # 每片前后缘最外侧两列，共四个端头，必须在护边内壁落座。
        for side in (-1,1):
            tips=rows[0,np.argsort(side*rows[0,:,0])[-2:]]
            sides.extend(walls.find_nearest(pt)[-1] for pt in tips)
    assert len(sides)==36 and max(sides)<.003
    assert clearance>.3
    # 用保存后再打开的网格本身定位原件的遮挡端，无需工作目录中的临时 npz。
    parts=[obj for obj in objects['Powertrain'].children_recursive if obj.get('source_index')==12]
    lines=[]
    for cfg in report['lines']:
        obj=objects[cfg['name']]
        coords,_,_=geometry_of(obj)
        stations=coords.reshape(cfg['points'],cfg['segments'],3)
        path=stations.mean(1)
        crimp=objects[cfg['name'].removesuffix('sleeve')+'swage']
        collar=geometry_of(crimp)[0].mean(0)
        j=cfg['component']
        support=next(o for o in parts if ('%03d'%j) in o['components'].split(','))
        raw,idx,_=geometry_of(support)
        sel=np.empty(len(support.data.polygons),'i')
        support.data.attributes['component'].data.foreach_get('value',sel)
        assert len(idx)==len(sel)
        target=BVHTree.FromPolygons(raw.tolist(),idx[sel==j].tolist(),all_triangles=True)
        gap=target.find_nearest(path[-1])[-1]
        entrance=float(np.linalg.norm(path[0]-collar))
        radius=np.linalg.norm(stations-path[:,None,:],axis=2)
        self_contacts=len(overlaps(obj,obj))
        limits=cfg['radius_mm']
        # 从每圈截面中心量取离散内切半径，避免几何虽未穿透却出现局部反折。
        legs=np.diff(path,axis=0)
        widths=np.linalg.norm(legs,axis=1)
        assert widths.min()>.05
        unit=legs/widths[:,None]
        bend=(widths[1:]+widths[:-1])/(2*np.maximum(np.linalg.norm(np.diff(unit,axis=0),axis=1),1.e-9))
        if (self_contacts or gap>limits or entrance>4. or bend.min()<limits
                or np.max(abs(radius-limits))>.003):
            errors.append([obj.name,self_contacts,gap,entrance,float(bend.min())])
        lines.append(dict(name=obj.name,attachment=j,core_to_skin_mm=gap,core_to_swage_mm=entrance,
                          min_bend_mm=float(bend.min()),sleeve_self_contacts=self_contacts))
    assert len(lines)==3
    # 保留原 UV 和公制布纹层，核对主图集的非均匀缩放已经下降。
    assert len(report['fabric'])==8
    for item in report['fabric']:
        obj=objects[item['name']]
        assert obj.active_material.name=='Duct • cured twill'
        assert 'Source UV' in obj.data.uv_layers
        assert item['distortion_after']<item['distortion_before']
        assert item['projected_area_ratio']<.05
    collisions={a['name']+' × '+b['name']:len(hits) for a,b in combinations(lines,2)
                if (hits:=overlaps(objects[a['name']],objects[b['name']]))}
    if collisions:errors.append(['coolant lines',collisions])
    # 新接触面必须与对应实件相接。两道独立卷边间要留空，不能靠共面遮挡。
    mates={}
    for tag in ('L','R'):
        for a,b in [('Intake • mount pad ','Intake • terminal block '),
                    ('Intake • pad seal ','Intake • plenum cover '),
                    ('Coolant • jacket ','Coolant • return seat '),
                    ('Radiator • lower hem ','Radiator • side tank '),
                    ('Overhead • bedding ','Overhead • side headers ')]:
            n=len(overlaps(objects[a+tag],objects[b+tag]))
            mates[a+tag]=n
            assert n>0,(a,b,tag)
    assert not overlaps(objects['Radiator • lower hem L'],objects['Radiator • thermal facing L'])
    guarded=[]
    for obj in objects['Powertrain'].children_recursive:
        if obj.type!='MESH':continue
        if obj.parent==objects['CoolerCentre'] or obj.name.startswith((
                'Intake • cap ','Intake • pad seal','Intake • plenum sockets','Radiator • pressed ',
                'Radiator • bright arris','Radiator • clip heads','Radiator • thermal ',
                'Radiator • lower hem','Intake • mount ','Coolant • jacket ','Coolant • swaged band ')):
            inspect(obj)
            guarded.append(obj.name)
    print('Central cooling •',len(guarded),'meshes •',len(sides),'contacts •',
          round(clearance,4),'mm sampled core gap •',matrix_contacts,'core intersections',flush=True)
    return dict(source_faces=expected,closed_edges=len(counts),volume_mm3=closed_volume,
                seated_tips=len(sides),worst_end_mm=max(sides),vanes=9,
                sampled_core_clearance_mm=float(clearance),core_contacts=matrix_contacts,
                outer_checked=guarded,lines=lines,line_contacts=collisions,fabric=report['fabric'],
                fitting_contacts=mates)

cooler=check_cooling()
print('Crossings',intersections,flush=True)
print('Faults',errors,flush=True)
report=dict(ties=data['ties'],objects=records,primary_contacts=intersections,cooling=cooler,errors=errors)
(root/'checks'/os.getenv('REPORT','engine-check.json')).write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
assert len(by_name)==6 and not errors and not intersections
assert data['ties']==[15,15]
print('PASS • six headers • left / right cooling cores')
