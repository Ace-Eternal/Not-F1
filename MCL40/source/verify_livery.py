"""2026-12-27 · Codex。以有效油墨像素中心计算贴花覆盖，兼容 UV 跨周期和实车全图集。"""
import hashlib
import io
import json
import struct
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
dest = ROOT/'checks/cinema'
dest.mkdir(exist_ok=True, parents=True)
names = {'LN1','ShanghaiAllwyn','ShanghaiSide','ShanghaiNose','ShanghaiArrow',
         'ShanghaiWing','ShanghaiCard','HaloClub','HaloWork','HaloCat'}


def count_coverage(ink, triangles, emit=None):
    rows,cols=ink.shape
    coverage=np.zeros_like(ink, dtype='uint16')
    for index,triangle in enumerate(triangles):
        start=np.floor(triangle.min(0)).astype('i')
        stop=np.ceil(triangle.max(0)).astype('i')
        for du in range(start[0],stop[0]):
            for dv in range(start[1],stop[1]):
                t=(triangle-[du,dv])*[cols,rows]
                a=t[1:]-t[0]
                if abs(np.linalg.det(a))<1e-9:continue
                x0,y0=np.maximum(0,np.floor(t.min(0)).astype('i'))
                x1,y1=np.minimum([cols,rows],np.ceil(t.max(0)).astype('i'))
                y,x=np.where(ink[y0:y1,x0:x1])
                if not x.size:continue
                x+=x0
                y+=y0
                weights=(np.c_[x+.5,y+.5]-t[0])@np.linalg.inv(a)
                ok=(weights.min(1)>=-1e-8)&(weights.sum(1)<=1.00000001)
                coverage[y[ok],x[ok]]+=1
                if emit and ok.any():emit(index,weights[ok])
    selected=coverage[ink]
    missed=int((selected==0).sum())
    peaks=int((selected>1).sum())
    return dict(pixels=int(len(selected)),missed=missed,repeated=peaks,
                coverage_pct=round(100*float(np.mean(selected>0)),6))


def gltf(path):
    from PIL import Image
    raw=path.read_bytes()
    length,=struct.unpack_from('<I',raw,12)
    gl=json.loads(raw[20:20+length])
    offset=28+length
    def channel(idx):
        ac=gl['accessors'][idx]
        v=gl['bufferViews'][ac['bufferView']]
        dtype=np.dtype({5121:'B',5123:'<u2',5125:'<u4',5126:'<f4'}[ac['componentType']])
        width={'SCALAR':1,'VEC2':2}[ac['type']]
        return np.ndarray((ac['count'],width),dtype=dtype,buffer=raw,
            offset=offset+v.get('byteOffset',0)+ac.get('byteOffset',0),
            strides=(v.get('byteStride',dtype.itemsize*width),dtype.itemsize))
    for obj in gl['nodes']:
        if 'mesh' not in obj:continue
        for item in gl['meshes'][obj['mesh']]['primitives']:
            mat=gl['materials'][item['material']]
            if mat['name'] not in names:continue
            link=mat['pbrMetallicRoughness']['baseColorTexture']
            image=gl['images'][gl['textures'][link['index']]['source']]
            v=gl['bufferViews'][image['bufferView']]
            start=offset+v.get('byteOffset',0)
            p=Image.open(io.BytesIO(raw[start:start+v['byteLength']])).convert('RGBA')
            ink=np.array(p.getchannel('A'))>=128
            uv=channel(item['attributes']['TEXCOORD_'+str(link.get('texCoord',0))])
            t=channel(item['indices']).reshape(-1,3)
            yield obj['name'],mat['name'],ink,uv[t].astype(float)


def sightline(bpy, obj, camera_name, ink, triangles):
    from collections import Counter
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    scene=bpy.context.scene
    camera=scene.objects[camera_name]
    eye=np.asarray(camera.matrix_world.translation,dtype='d')
    def surfaces(mesh):
        m=np.array(mesh.matrix_world)
        p=np.empty((len(mesh.data.vertices),3),'f')
        mesh.data.vertices.foreach_get('co',p.ravel())
        f=np.empty((len(mesh.data.loop_triangles),3),'i')
        mesh.data.loop_triangles.foreach_get('vertices',f.ravel())
        return p@m[:3,:3].T + m[:3,3], f
    vertices,faces=surfaces(obj)
    gathering=[]
    def sample(i,w):
        tri=vertices[faces[i]]
        gathering.append(tri[0]+w@(tri[1:]-tri[0]))
    count_coverage(ink,triangles,emit=sample)
    targets=np.vstack(gathering)
    # 光线段的包围盒只用于剔除不可能相交的零件，玻璃与贴花仍使用实际三角面。
    low=np.minimum(eye,targets.min(0))-.002
    high=np.maximum(eye,targets.max(0))+.002
    graph=bpy.context.evaluated_depsgraph_get()
    points,indices,labels,base=[],[],[],0
    for raw in scene.objects:
        if raw.type!='MESH' or not raw.parent or raw.hide_render:continue
        part=raw.evaluated_get(graph)
        box=np.array([part.matrix_world@Vector(p) for p in part.bound_box])
        if np.any(box.max(0)<low) or np.any(box.min(0)>high):continue
        coords,idx=surfaces(part)
        points.append(coords)
        indices.extend((idx+base).tolist())
        labels.extend([raw.name]*len(idx))
        base+=len(coords)
    tree=BVHTree.FromPolygons(np.vstack(points).tolist(),indices,all_triangles=True)
    seen=Counter()
    loc=Vector(eye)
    for v in targets-eye:
        point,normal,i,d=tree.ray_cast(loc,Vector(v).normalized())
        seen[labels[i] if i is not None else 'miss']+=1
    proj=camera.calc_matrix_camera(graph,x=2048,y=round(2048/camera['ratio']))
    transform=np.asarray(proj@camera.matrix_world.inverted())
    clip=targets@transform[:,:3].T+transform[:,3]
    xy=clip[:,:2]/clip[:,3,None]
    margin=round(float(50*(1-np.abs(xy).max())),3)
    return dict(camera=camera_name,visible=seen[obj.name],occluded=len(targets)-seen[obj.name],
                margin_pct=margin,first_surface=dict(seen))


def native(bpy):
    for obj in bpy.context.scene.objects:
        if obj.type!='MESH' or not obj.active_material:continue
        mat=obj.active_material
        if mat.name not in names:continue
        bs=mat.node_tree.nodes['Principled BSDF']
        image=bs.inputs['Alpha'].links[0].from_node.image
        assert image.packed_file, image.name
        width,height=image.size
        px=np.empty((height,width,4),'f')
        image.pixels.foreach_get(px.ravel())
        ink=px[::-1,:,3]>=.5
        data=obj.data
        uv=np.empty((len(data.loops),2),'f')
        data.uv_layers.active.uv.foreach_get('vector',uv.ravel())
        values=uv.astype(float)
        values[:,1]=1-values[:,1]
        ids=np.empty((len(data.loop_triangles),3),'i')
        data.loop_triangles.foreach_get('loops',ids.ravel())
        yield obj.name,mat.name,ink,values[ids]


def audit(path,source,name,baseline=False):
    print('输入',path,flush=True)
    report={}
    for k,mat,ink,triangles in source:
        stats=count_coverage(ink,triangles)
        report[k]=dict(material=mat,triangles=len(triangles),**stats)
        if name=='blend' and (mat=='HaloCat' or (mat=='ShanghaiSide' and k.endswith(' R'))):
            camera='HaloProof' if mat=='HaloCat' else 'ClubProof'
            sight=sightline(sys.modules['bpy'],sys.modules['bpy'].context.scene.objects[k],camera,ink,triangles)
            report[k]['view']=sight
            print(k,'可见性',sight,flush=True)
        if mat in ('ShanghaiSide','HaloCat','HaloClub'):
            # 两个改动位置额外检查 8 像素矩形扩展，Blender 内置 NumPy 即可运行。
            bleed=ink.copy()
            for axis in (0,1):
                for _ in range(8):
                    prev=bleed.swapaxes(0,axis).copy()
                    view=bleed.swapaxes(0,axis)
                    view[:-1]|=prev[1:]
                    view[1:]|=prev[:-1]
            report[k]['bleed8']=count_coverage(bleed,triangles)
            print(k,'+8 px',report[k]['bleed8'],flush=True)
        print(k,stats,flush=True)
    data=dict(author='Codex',date='2026-12-27',filename=path.relative_to(ROOT).as_posix(),
        sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        samples=sum(t['pixels'] for t in report.values()),missed=sum(t['missed'] for t in report.values()),
        layers=report)
    (dest/('ink-'+name+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
    if not baseline:
        assert len(report)==14 and set(v['material'] for v in report.values())==names
        assert data['missed']==0, data['missed']
        assert all(t.get('bleed8',{}).get('missed',0)==0 for t in report.values())
        assert all(t.get('bleed8',{}).get('repeated',0)==0 for t in report.values())
        if name=='blend':
            views=[t['view'] for t in report.values() if 'view' in t]
            assert len(views)==2 and all(v['occluded']==0 and v['margin_pct']>1 for v in views),views
    print('层数',len(report),'有效像素',data['samples'],'未覆盖',data['missed'],flush=True)


def upper_skin(bpy):
    # 俯视反光的敏感区取左右各 41×251 条射线，只检查同向重皮，避开真实风道的反向内壁。
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    s=bpy.context.scene
    dep=bpy.context.evaluated_depsgraph_get()
    verts,faces=[],[]
    for item in ('Cooling channel and sidepod','Sidepod • intake and undercut','Coke bottle • lower return'):
        o=s.objects[item].evaluated_get(dep)
        count=len(verts)
        verts.extend(o.matrix_world@v.co for v in o.data.vertices)
        faces.extend(tuple(count+i for i in f.vertices) for f in o.data.polygons)
    bvh=BVHTree.FromPolygons(verts,faces,all_triangles=True)
    data={'triangles':len(faces)}
    for sign in [-1,1]:
        sample=doubles=0
        dmin=100
        xz=[]
        for xi in np.linspace(.445,.527,41):
            for z in np.linspace(-.325,.461,251):
                v,n,idx,_=bvh.ray_cast(Vector((sign*xi,-z,2.1)),(0.,0.,-1.))
                if not v:continue
                sample+=1
                q,m,other,_=bvh.ray_cast(v-Vector((0,0,.000001)),(0.,0.,-1.),.004)
                if q and n.dot(m)>.75 and idx!=other:
                    gap=1000*float(v.z-q.z)
                    doubles+=1
                    dmin=min(dmin,gap)
                    xz.append((round(float(xi),4),round(float(z),4)))
        data['R' if sign>0 else 'L']=dict(sample=sample,hits=doubles,least_mm=round(dmin,5) if doubles else None,where=xz[:3])
    data.update(author='Codex',date='2026-12-27',sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest())
    (dest/'skin-depth.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
    print('侧箱上表面',data['L'],data['R'],flush=True)
    assert all(data[t]['sample']==10291 and data[t]['hits']==0 for t in 'LR')


if __name__=='__main__':
    if 'bpy' in sys.modules:
        import bpy
        audit(Path(bpy.data.filepath).resolve(),native(bpy),'blend')
        upper_skin(bpy)
    else:
        path=ROOT/'MCL40.glb'
        if '--baseline' in sys.argv:
            path=ROOT/'work/web-draft/MCL40.glb'
            audit(path,gltf(path),'before',True)
        else:
            audit(path,gltf(path),'glb')
