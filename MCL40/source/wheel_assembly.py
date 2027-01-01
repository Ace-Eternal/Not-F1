"""2026-12-26 · Codex。对实际装配求值，读取每个 Blender 驱动后的矩阵和几何。

blender -b --factory-startup --disable-autoexec MCL40.blend --python-exit-code 1 -P source/wheel_assembly.py
结果写入 checks/wheels-assembly-文件名.json，场景不写回磁盘。
"""
from collections import Counter
from math import atan, cos, radians, sin, tan
from pathlib import Path
import json

import bpy
import numpy as np
from mathutils import Matrix
from mathutils.bvhtree import BVHTree


BASE_DIR=Path(__file__).resolve().parents[1]
CFG=json.loads((BASE_DIR/'checks/axes.json').read_text(encoding='utf8'))
SCENE=bpy.context.scene
CAR=SCENE.objects['MCL40']
TAGS=('FL','FR','RL','RR')


def set_pose(steer,roll,service,aero,pit=0.):
    for key,value in zip(('Steer','Roll','Service','Aero'),(steer,roll,service,aero)):
        assert CFG['controls'][key][0] <= value <= CFG['controls'][key][1]
        CAR[key]=float(value)
    if 'PitLift' in CAR:
        CAR['PitLift']=float(pit)
    CAR.update_tag()
    bpy.context.view_layer.update()


def poses():
    # 37 个转向角穿插不等分的正负滚动角，另测整百圈端点和拆装过程。
    yield 0,0,0,0
    for k in range(1,19):
        for side in (-1,1):
            yield side*k,side*((k*137.51)%360),0,k%2
    for i,angle in enumerate((7,32,71,103,190,272,353,-36000,36000)):
        yield 0,angle,0,i%2
    for i,value in enumerate((.0075,.025,.05,.09,.125,.1625,.2,.275,.4,.6,.8,1)):
        yield (-18 if i%2 else 18),-13.2*i,value,i%2
    yield 0,0,1,0


def oriented(tag,steer,roll,service):
    # 从公开装配参数独立计算左右前轮 Ackermann 轨迹，核对转向节、外倾、滚转和滑移四级。
    sign=-1 if tag[1]=='L' else 1
    front=tag[0]=='F'
    axle=CFG['front' if front else 'rear']
    x,y,z=sign*axle['x'],-axle['z'],axle['y']
    t=tan(radians(steer))
    yaw=atan(t/(1-x*t/CFG['wheelbase'])) if front else 0.
    dx=sign*CFG['kingpin_inset']
    dy=CFG['kingpin_trail']
    hub=(x+dx*(cos(yaw)-1)+dy*sin(yaw),y+dy*(cos(yaw)-1)-dx*sin(yaw),z)
    king=Matrix.Translation(hub) @ Matrix.Rotation(-yaw,4,'Z')
    tilt=king @ Matrix.Rotation(-sign*axle['camber'],4,'Y')
    spin=tilt @ Matrix.Rotation(-radians(roll),4,'X')
    carrier=spin @ Matrix.Translation((sign*service*CFG['service'],0,0))
    return np.array([king,tilt,spin,carrier],dtype='d')


def geometry(obj):
    # 求值后的三角片包括实际倒角。每个刚性零件在其自身局部系缓存一次。
    mesh=obj.data
    v=np.empty((len(mesh.vertices),3),'f')
    f=np.empty((len(mesh.loop_triangles),3),'i')
    mesh.vertices.foreach_get('co',v.ravel())
    mesh.loop_triangles.foreach_get('vertices',f.ravel())
    assert np.isfinite(v).all() and len(f)>0,obj.name
    return v,f


def transform(vertices,matrix):
    return vertices @ matrix[:3,:3].T+matrix[:3,3]


def bvh(p,faces,names):
    return BVHTree.FromPolygons(p.tolist(),faces,all_triangles=True),names


class Rigid:
    """单一刚性装配。每次由求值后的父层矩阵移动，保持原片索引到对象名的映射。"""
    def __init__(self,ref,objects,graph):
        verts,faces,labels,offset=[],[],[],0
        inverse=ref.evaluated_get(graph).matrix_world.inverted()
        for obj in objects:
            evaluated=obj.evaluated_get(graph)
            v,f=geometry(evaluated)
            verts.append(transform(v,np.array(inverse @ evaluated.matrix_world)))
            faces.extend((f+offset).tolist())
            labels.extend([obj.name]*len(f))
            offset+=len(v)
        self.points=np.concatenate(verts)
        self.faces=faces
        self.labels=labels

    def snapshot(self,matrix):
        pts=transform(self.points,matrix)
        return pts,bvh(pts,self.faces,self.labels)


class Neighbours:
    """用同一场景中的车身、所有悬挂臂和翼片作邻域，排除轮组自身及影棚。"""
    def __init__(self,objects,graph,centre):
        self.items=[]
        self.centre=centre
        for obj in objects:
            src=obj.evaluated_get(graph)
            corners=transform(np.array(src.bound_box),np.array(src.matrix_world))
            if not self.near(corners):
                continue
            deforms=bool(src.data.shape_keys) or any(m.type in (
                'ARMATURE','HOOK','CURVE','LATTICE','SIMPLE_DEFORM','NODES') for m in obj.modifiers)
            self.items.append((obj,None if deforms else geometry(src)))

    def near(self,p):
        # 车内侧取 620 mm，车外涵盖整个 670 mm 服务行程。前后各放宽到 620 mm。
        sign=np.sign(self.centre[0])
        delta=p-self.centre
        delta[...,0]*=sign
        return np.all(delta.max(axis=-2)>-.62,axis=-1) & np.all(
            delta.min(axis=-2)<(.62+CFG['service'],.62,.62),axis=-1)

    def snapshot(self,graph):
        vs,fs,names,off=[],[],[],0
        for obj,cached in self.items:
            current=obj.evaluated_get(graph)
            v,f=cached if cached is not None else geometry(current)
            p=transform(v,np.array(current.matrix_world))
            if len(f)>1200:
                f=f[self.near(p[f])]
                if not len(f):
                    continue
                keys,index=np.unique(f.ravel(),return_inverse=True)
                p,f=p[keys],index.reshape(-1,3)
            vs.append(p)
            fs.extend((f+off).tolist())
            names.extend([obj.name]*len(f))
            off+=len(p)
        return bvh(np.concatenate(vs),fs,names)


def collisions(hits,label,pose,first,second):
    a,x=first
    b,y=second
    faces=a.overlap(b)
    if faces:
        for pair,count in Counter(f'{x[i]} / {y[j]}' for i,j in faces).items():
            event=hits.setdefault(label,{}).setdefault(pair,dict(poses=[],pairs=0))
            event['poses'].append(pose)
            event['pairs']+=count


class Corner:
    def __init__(self,tag,chassis,graph):
        self.tag=tag
        self.order=[SCENE.objects[part+tag] for part in ('King','Camber','Spin','Carrier')]
        king,tilt,spin,carrier=self.order
        assert carrier.parent==spin and spin.parent==tilt and tilt.parent==king

        def parts(node):
            return [m for m in node.children if m.type=='MESH']
        tyre=[m for m in parts(carrier) if m.name.startswith(('Tyre','P Zero'))]
        self.tyre=Rigid(carrier,tyre,graph)
        self.rim=Rigid(carrier,[m for m in parts(carrier) if m not in tyre],graph)
        self.drive=Rigid(spin,parts(spin),graph)
        passengers=set(spin.children_recursive)
        static=[o for o in king.children_recursive if o.type=='MESH' and o not in passengers]
        self.fixed=Rigid(king,static,graph)
        self.body=Neighbours(chassis,graph,np.array(king.matrix_world.translation))
        self.report=dict(name=tag,contacts={},stationary_mounts={},max_translation_error_m=0.,
                         max_orientation_error=0.,min_ground_m=1.,max_ground_m=-1.,
                         sampled_clearance_m=None,checked_poses=0,
                         triangles={k:len(getattr(self,k).faces) for k in ('tyre','rim','drive','fixed')})

    def check(self,pose_id,pose,graph):
        steer,roll,service,aero,pit=pose
        report=self.report
        report['checked_poses']+=1
        actual=np.array([o.evaluated_get(graph).matrix_world for o in self.order],dtype='d')
        expected=oriented(self.tag,steer,roll,service)
        delta=abs(actual-expected)
        report['max_translation_error_m']=max(report['max_translation_error_m'],float(delta[:,:3,3].max()))
        report['max_orientation_error']=max(report['max_orientation_error'],float(delta[:,:3,:3].max()))
        if self.tag[0]=='F':
            for stem in ('Tie','Lower'):
                node=SCENE.objects.get(stem+self.tag)
                if node is None:
                    continue
                link=node.evaluated_get(graph)
                joint=SCENE.objects[link['suspension_target']].evaluated_get(graph)
                matrix=np.array(link.matrix_world)
                endpoint=matrix[:3,3]+matrix[:3,1]*link['suspension_length']
                error=float(np.linalg.norm(endpoint-np.array(joint.matrix_world.translation)))
                scale=float(np.linalg.norm(matrix[:3,1]))
                record=report.setdefault('links',{}).setdefault(stem,dict(error_m=0.,min_scale=1.,max_scale=1.))
                record['error_m']=max(record['error_m'],error)
                record['min_scale']=min(record['min_scale'],scale)
                record['max_scale']=max(record['max_scale'],scale)
        if pose_id==0:
            report['neutral_m']=actual[0,:3,3].tolist()
        tyre_points,tyre=self.tyre.snapshot(actual[3])
        _,rim=self.rim.snapshot(actual[3])
        _,drive=self.drive.snapshot(actual[2])
        _,fixed=self.fixed.snapshot(actual[0])
        body=self.body.snapshot(graph)
        hits=report['contacts']
        for name,pair in [('tyre',tyre),('rim',rim),('drive',drive)]:
            collisions(hits,name+'_body',pose_id,pair,body)
            collisions(hits,name+'_fixed',pose_id,pair,fixed)
        collisions(hits,'rim_drive',pose_id,rim,drive)
        collisions(hits,'tyre_drive',pose_id,tyre,drive)
        # 固定件与叉臂连接处允许配合，单独列出供悬挂模块审查。
        collisions(report['stationary_mounts'],'fixed_body',pose_id,fixed,body)
        if service==0.:
            h=float(tyre_points[:,2].min())
            report['min_ground_m']=min(report['min_ground_m'],h)
            report['max_ground_m']=max(report['max_ground_m'],h)
            # 间距按子样本估计，碰撞检查使用全部三角片。明确区分这两个口径。
            tree,names=body
            radius=report['sampled_clearance_m'] or .21
            for pt in tyre_points[::29]:
                _,_,idx,distance=tree.find_nearest(pt,radius)
                if idx is not None and distance<radius:
                    radius=distance
                    report.update(sampled_clearance_m=float(radius),nearest_pose=pose_id,nearest_body=names[idx])


def front_mounts(tag,node,graph,shaped):
    # 实体罩与钳体分开求值。先检查封闭性，再沿口内和口外射线做正反两组验证。
    import bmesh
    from math import tau
    from mathutils import Vector
    hood=SCENE.objects['Shroud • disc caliper duct '+tag]
    assert hood.parent==node
    sign=-1 if tag=='FL' else 1
    def tree(parts):
        return Rigid(node,parts,graph).snapshot(np.eye(4))[1]
    cover=tree([hood])
    assert hood['vent_mouths']==2
    bm=bmesh.new()
    bm.from_mesh(hood.data)
    bm.faces.ensure_lookup_table()
    bvh=BVHTree.FromBMesh(bm)
    metrics=dict(mouths=2,closed_edges=len(bm.edges),
                 nonmanifold=sum(not e.is_manifold or not e.is_contiguous for e in bm.edges),
                 euler=len(bm.verts)-len(bm.edges)+len(bm.faces),
                 self_crossings=sum(i<j and not set(bm.faces[i].verts).intersection(bm.faces[j].verts) for i,j in bvh.overlap(bvh)),
                 volume_mm3=bm.calc_volume(signed=True)*1e9,open_rays=0,blocked=0,control_rays=0,missed=0)
    bm.free()
    assert metrics['nonmanifold']==metrics['self_crossings']==0 and metrics['euler']==-2 and metrics['volume_mm3']>0
    for x,y in [(-69.,35.),(-14.,30.)]:
        for radius in (0.,6.,16.):
            for k in range(1 if radius==0 else 16):
                phi=tau*k/16.
                a=-2.53+(y+radius*sin(phi))/190.
                start=Vector((sign*(x+radius*cos(phi))*.001,-.202*sin(a),.202*cos(a)))
                inward=Vector((0.,sin(a),-cos(a)))
                ray=cover[0].ray_cast(start,inward,.021)
                full=shaped[0].ray_cast(start,inward,.021)
                if radius<=6.:
                    metrics['open_rays']+=1
                    metrics['blocked']+=int(ray[0] is not None or full[0] is not None)
                else:
                    metrics['control_rays']+=1
                    metrics['missed']+=int(ray[0] is None)
    assert metrics['blocked']==metrics['missed']==0,metrics
    duct=[o for o in node.parent.children if o.name.startswith('Upright and cooling')]
    if duct:
        hose=[o for o in node.children if o.name.startswith(('Upright • line','Caliper • hydraulic','Caliper • crimp'))]
        housing=tree(duct)
        metrics['to_housing']=len(shaped[0].overlap(housing[0]))
        metrics['hose_to_housing']=len(tree(hose)[0].overlap(housing[0]))
        assert metrics['to_housing']==metrics['hose_to_housing']==0,metrics
    return metrics


def rear_mounts(tag,node,graph):
    # 直接检查实网格。盘罩、衬布和钳体分层，逐个窗口从车轴向外取九个样点。
    covers=[o for o in node.children if o.name.startswith('Shroud • rear ')]
    fixed=[o for o in node.children if o.name.startswith(('Caliper •','Upright •'))]
    frame=SCENE.objects['Shroud • rear window frame '+tag]
    cloth=SCENE.objects['Shroud • rear porous lining '+tag]
    bank=SCENE.objects['Caliper • pin bank '+tag]
    assert frame in covers and cloth in covers and bank in fixed
    def local(objects):
        return Rigid(node,objects,graph).snapshot(np.eye(4))[1]
    hits={}
    collisions(hits,'window_to_caliper',0,local(covers),local(fixed))
    # 整车还包含原件的内侧风道，单独检查终端接头及所有后罩与内侧导管的关系。
    duct=[o for o in node.parent.children if o.name.startswith('Upright and cooling')]
    if duct:
        added=[o for o in fixed if o.name.startswith(('Caliper • pin','Caliper • hydraulic',
               'Caliper • crimp','Upright • ')) and 'bearing' not in o.name and 'seal' not in o.name]
        collisions(hits,'duct_to_parts',0,local(duct),local(added+covers))
    assert not hits,hits
    brass=local([p for p in fixed if p.name.startswith(('Caliper • bridge','Caliper • milled body'))])[0]
    pin_tree=local([bank])[0]
    v,f=geometry(bank)
    count=bank['pins']
    assert count==97 and len(v)%count==0
    contacts=pin_tree.overlap(brass)
    attached={int(f[i][0]//(len(v)//count)) for i,_ in contacts}
    assert len(attached)==count,(tag,count,sorted(set(range(count))-attached))
    shell=local([frame])[0]
    textile=local([cloth])[0]
    count=frame['windows']
    assert count==8
    dx=.0364 if tag=='RL' else -.0364
    vis=[]
    for j in range(count):
        for offset in (-.009,0.,.009):
            for da in (-.18,0.,.18):
                a=-3.197+(j+.5)*5.205/count+da
                start=(dx+offset,-.14*sin(a),.14*cos(a))
                v=(0.,-sin(a),cos(a))
                assert shell.ray_cast(start,v,.013)[0] is None,(j,da,offset)
                pos,normal,index,distance=textile.ray_cast(start,v,.013)
                assert pos is not None and .005<distance<.007,(tag,j,da,offset,distance)
                vis.append(distance*1000.)
    return dict(shroud_meshes=len(covers),windows=count,liner_rays=len(vis),pins=len(attached),
                intersections=len(hits),radius_mm=[140.+min(vis),140.+max(vis)])


def ventilation(tag,graph):
    # 从实网格重算每条圆孔轴向投影和对边距离，分别取内端、腰部及外端。
    obj=SCENE.objects['Rotor • open galleries '+tag]
    n=obj['cooling_sides']
    cells=obj['cooling_cells']
    body=obj.data
    loops=np.empty(len(body.loops),'i')
    body.loops.foreach_get('vertex_index',loops)
    vertices=np.empty((len(body.vertices),3),'f')
    body.vertices.foreach_get('co',vertices.ravel())
    wall=vertices[loops.reshape(cells,n,3,4)[:,:,1,:2]].astype('d')*1000.
    centres=wall.mean(axis=1)
    radial=centres[:,0,1:].copy()
    radial/=np.linalg.norm(radial,axis=1)[:,None]
    tangent=np.c_[-radial[:,1],radial[:,0]]
    lateral=np.einsum('iabc,ic->iab',wall[:,:,:,1:],tangent)
    path=np.stack((wall[:,:,:,0],lateral),axis=3)
    chord=path[:,:,0]-path[:,:,1]
    axial=float(np.linalg.norm(chord,axis=2).max())
    limits=[]
    for k in (0.,.5,1.):
        p=(1.-k)*path[:,:,0]+k*path[:,:,1]
        midpoints=.5*(p+np.roll(p,1,axis=1))
        span=np.linalg.norm(midpoints-np.roll(midpoints,n//2,axis=1),axis=2)
        limits.append([float(span.min()),float(span.max())])
    record=dict(open_cells=cells,rows=obj['cooling_rows'],contour=n,
                projected_offset_mm=axial,across_flats_mm=limits)
    assert obj.parent.name=='Spin'+tag and all(a>=2.5 for a,_ in limits), record
    assert axial<.002 and cells>0 and all(p.area>1.e-12 for p in body.polygons), record
    node=SCENE.objects['Camber'+tag]
    shield=[o for o in node.children if o.name.startswith('Shroud • disc ')]
    if tag.startswith('F'):
        assert shield and all(o.type=='MESH' for o in shield)
        fixed,bands=Rigid(node,shield,graph).snapshot(np.eye(4))
        caliper=[o for o in node.children if o.name.startswith(('Caliper','Upright'))]
        unused,clamp=Rigid(node,caliper,graph).snapshot(np.eye(4))
        hits={}
        collisions(hits,'jacket_to_caliper',0,bands,clamp)
        assert not hits,hits
        record.update(jacket=len(shield),caliper_crossings=len(hits),front=front_mounts(tag,node,graph,bands))
    else:
        assert not shield
        record.update(rear=rear_mounts(tag,node,graph))
    print('VENT',tag,record,flush=True)
    return record


def verify():
    set_pose(0,0,0,0)
    graph=bpy.context.evaluated_depsgraph_get()
    vent={tag:ventilation(tag,graph) for tag in TAGS}
    wheels={o for tag in TAGS for o in SCENE.objects['King'+tag].children_recursive}
    chassis=[o for o in CAR.children_recursive if o.type=='MESH' and o not in wheels]
    corners=[Corner(tag,chassis,graph) for tag in TAGS]
    values=[(*pose,0.) for pose in poses()]
    if 'PitLift' in CAR:
        values.extend((angle,angle*11.7,0.,0.,1.) for angle in range(-18,19,3))
        values.extend((0,31.,v,0.,p) for v in (0.,.075,.3,1.) for p in (.5,1.))
    for i,pose in enumerate(values):
        set_pose(*pose)
        for corner in corners:
            corner.check(i,pose,graph)
        if i%10==0:
            print('MCL40 • pose',i+1,'/',len(values),flush=True)
    report={c.tag:c.report for c in corners}
    model=Path(bpy.data.filepath).stem or 'scene'
    output=dict(author='Codex',date='2026-12-27',file=model,ventilation=vent,blender=bpy.app.version_string,
                autoexec=bool(bpy.context.preferences.filepaths.use_scripts_auto_execute),
                properties=['Steer_deg','Roll_deg','Service','Aero','PitLift'],poses=values,corners=report)
    path=BASE_DIR/f'checks/wheels-assembly-{model}.json'
    path.write_text(json.dumps(output,indent=2,ensure_ascii=False),encoding='utf8')
    for tag,c in report.items():
        print(tag,'position',c['max_translation_error_m'],'orientation',c['max_orientation_error'],
              'ground',c['min_ground_m'],c['max_ground_m'],'clearance',c['sampled_clearance_m'],
              'contacts',list(c['contacts']),flush=True)
    for tag,c in report.items():
        assert c['max_translation_error_m']<5.e-6 and c['max_orientation_error']<5.e-5,tag
        assert c['min_ground_m']>-.00001 and c['max_ground_m']<.00036,tag
        if tag[0]=='F':
            assert len(c.get('links',{}))==2,tag
            for key,link in c['links'].items():
                assert link['error_m']<5.e-6 and .93<link['min_scale'] and link['max_scale']<1.07,(tag,key,link)
        assert not c['contacts'],(tag,list(c['contacts']))


def save_rotor_axes(folder):
    # 从整车十二边孔的实际内外缘读取基准，供独立微距工程比对。
    folder.mkdir(exist_ok=True,parents=True)
    obj=bpy.context.scene.objects
    disc=obj['Rotor • open galleries FL']
    assert disc['cooling_sides']==12 and disc['cooling_cells']==860
    mesh=disc.data
    verts=np.empty((len(mesh.vertices),3),'f')
    mesh.vertices.foreach_get('co',verts.ravel())
    faces=np.empty((860,12,3,4),'i')
    mesh.loops.foreach_get('vertex_index',faces.ravel())
    mouths=verts[faces[:,:,1,3]].astype(float)
    throats=verts[faces[:,:,1,2]].astype(float)
    assert np.min(np.linalg.norm(mouths[:,:,1:],axis=2))>.16699
    assert np.max(np.linalg.norm(throats[:,:,1:],axis=2))<.08201
    axis=mouths.mean(1)-throats.mean(1)
    axis/=np.linalg.norm(axis,axis=1,keepdims=True)
    a=mouths.mean(1)
    offset=a-(a*axis).sum(1,keepdims=True)*axis
    x=obj['Rotor']
    data={'near':mouths,'far':throats,'axis':axis,'offset':offset,
          'lens':np.array([x.data.lens,x.data.sensor_width,x.data.dof.focus_distance,x.data.dof.aperture_fstop,x['ratio']])}
    for name in ['Rotor','Shield','Brake','CamberFL','SpinFL','Shroud • disc jacket FL','Caliper • milled body FL']:
        data[name]=np.array(obj[name].matrix_world)
    np.savez_compressed(folder/'rotor-reference.npz',**data)
    print('SOURCE', len(mouths),'holes ×',len(mouths[0]),'sides',data['lens'])


def inspect_rotor_detail(folder):
    # 重新打开单独保存的制动台架，实测贯孔并核对静止件、闭合性和机位。
    from mathutils import Vector
    import hashlib
    baseline=np.load(folder/'rotor-reference.npz')
    s=bpy.context.scene
    o=s.objects
    dg=bpy.context.evaluated_depsgraph_get()
    report={'date':'2026-12-27','author':'Codex','input':Path(bpy.data.filepath).name}
    disc=o['Rotor • open galleries FL']
    assert disc.parent.name=='SpinFL' and disc['cooling_cells']==860
    assert disc['cooling_sides']==48 and disc['cooling_rows']==5
    assert disc['visual_diameter_mm']==334 and disc['visual_thickness_mm']==32
    assert s.get('MCL40_BrakeDetail') and s.camera.name=='Rotor'
    assert s.render.resolution_x==3840 and s.render.resolution_y==2233
    assert s.cycles.device=='CPU' and not s.cycles.denoising_use_gpu
    assert not s.render.use_border
    assert not bpy.data.libraries
    assert all(x.users>0 for x in bpy.data.meshes)
    assert all(x.users>0 for x in bpy.data.materials)
    assert not bpy.data.actions
    assert len(bpy.data.cameras)==3
    report['images']=[]
    for im in bpy.data.images:
        if im.source!='FILE':
            continue
        assert im.packed_file and im.filepath.startswith('//') and '..' not in im.filepath
        assert ':/' not in im.filepath and im.users>0
        assert bpy.path.basename(im.filepath)==im.name and im.filepath.endswith('.png')
        assert im.packed_files[0].filepath.endswith(im.name)
        assert im.size[0]>0 and im.size[1]>0
        report['images'].append([im.name,im.packed_file.size,im.filepath])
    report['paths']=list(bpy.utils.blend_paths(absolute=False,packed=True))
    print('PATHS',report['paths'],flush=True)
    assert all(':' not in p and '..' not in p for p in report['paths'])
    assert len(report['images'])>0 and bpy.data.texts.get('Credits')
    assert not any('D:/' in t.as_string() or 'C:/Users/' in t.as_string() for t in bpy.data.texts)
    meshes=[v for v in o if v.type=='MESH' and v.name.startswith('Rotor •')]
    assert len(meshes)==5, [v.name for v in meshes]

    def topology(ob):
        mesh=ob.data
        p=np.empty((len(mesh.vertices),3),'f')
        mesh.vertices.foreach_get('co',p.ravel())
        f=np.empty((len(mesh.polygons),4),'i')
        mesh.loops.foreach_get('vertex_index',f.ravel())
        return p.astype(float)*1000.,f

    def manifold():
        # 只在相接的分件边界按 0.1 微米配对，检查两相邻面是否恰好逆向使用同一条边。
        points,faces=[],[]
        n=0
        for mesh in meshes:
            p,f=topology(mesh)
            points.append(p)
            faces.append(f+n)
            n+=len(p)
        pos,unify=np.unique(np.concatenate(points).round(4),axis=0,return_inverse=True)
        seq=unify.ravel()[np.concatenate(faces)].astype('int64')
        a=seq.ravel()
        z=np.roll(seq,-1,axis=1).ravel()
        assert (a!=z).all()
        edges=np.sort((a<<32)|z)
        reverse=np.sort((z<<32)|a)
        non_paired=int(np.sum(edges!=reverse))
        repetitions=int((np.diff(edges)==0).sum())
        characteristic=len(pos)-len(edges)//2+len(seq)
        print('MESH',len(pos),len(seq),repetitions,non_paired,characteristic,flush=True)
        assert not non_paired and not repetitions
        assert characteristic==-1720
        signed_volume=0.
        min_area=1.e5
        folded=0
        for i in range(0,len(seq),32000):
            q=pos[seq[i:i+32000]]
            a,b,c,d=q.transpose(1,0,2)
            t0=np.cross(b-a,c-a)
            t1=np.cross(c-a,d-a)
            signed_volume+=float(((t0+t1)*a).sum()/6.)
            folded+=int(((t0*t1).sum(1)<=0.).sum())
            min_area=min(min_area,float(np.linalg.norm(t0,axis=1).min()/2.),
                         float(np.linalg.norm(t1,axis=1).min()/2.))
        print('VOLUME',signed_volume,'mm3 minimum triangle',min_area,'mm2 folded',folded,flush=True)
        assert min_area>1.e-7 and folded==0
        assert 1.55e6<signed_volume<1.8e6
        return dict(welded_vertices=len(pos),faces=len(seq),directed_repeats=repetitions,
                    orientation_mismatch=non_paired,euler=characteristic,genus=1-characteristic//2,
                    min_area_mm2=min_area,signed_volume_mm3=signed_volume,folded=folded)

    def holes():
        p,f=topology(disc)
        rings=p[:860*10*48].reshape(860,10,48,3)
        centers=baseline['offset']*1000.
        axis=baseline['axis']
        axis[:,0]=0.
        axis/=np.linalg.norm(axis,axis=1,keepdims=True)
        # 沿源孔轴把精修后的所有孔壁投影到法平面，检查孔轴漂移与真实最小内切径。
        q=rings-centers[:,None,None,:]
        ref=axis[:,None,None,:]
        down=(q*ref).sum(3,keepdims=True)
        r=q-down*ref
        drift=np.linalg.norm(r.mean(2),axis=2)
        radii=np.linalg.norm(r,axis=3)
        rim=np.linalg.norm(rings[:,:,:,1:],axis=3)
        d_min=2.*np.linalg.norm(.5*(r+np.roll(r,-1,axis=2)),axis=3).min()
        print('RADIUS',radii.min((0,2)).round(6),'DRIFT',drift.max(),'DIAMETER',d_min,flush=True)
        assert abs(rim[:,0]-167.).max()<.00005 and abs(rim[:,-1]-82.).max()<.00005
        assert abs(radii[:,4:6,:]-1.381).max()<.00025
        assert abs(radii[:,0]-1.481).max()<.00025 and abs(radii[:,-1]-1.451).max()<.00025
        assert drift.max()<.00025 and d_min>2.5
        assert (np.diff(down,axis=1)<0.).all()
        # 沿每个孔的中心以及 2.50 mm 内接圆周 12 个方向实测穿孔，不接受仅有凹口的假孔。
        tree=BVHTree.FromObject(disc,dg)
        ray_hits=[]
        count=0
        angles=np.linspace(0,2*np.pi,12,endpoint=False)
        for j,(x,normal) in enumerate(zip(centers,axis)):
            t=np.array([0.,normal[2],-normal[1]])
            off=np.array([1.,0.,0.])
            origin=x+81.8*normal
            offsets=[np.zeros(3)]+[1.25*(off*np.cos(a)+t*np.sin(a)) for a in angles]
            for k,delta in enumerate(offsets):
                hit=tree.ray_cast(Vector((origin+delta)*.001),Vector(normal),.0854)
                count+=1
                if hit[0] is not None:
                    ray_hits.append((j,k,float(hit[-1])))
        print('OPEN',count,'rays',len(ray_hits),'hits',ray_hits[:4],flush=True)
        assert not ray_hits
        return dict(holes=len(r),sides=r.shape[2],rings=r.shape[1],rays=count,blocked=len(ray_hits),
                    min_inscribed_diameter_mm=float(d_min),max_shift_mm=float(drift.max()),
                    ring_radii_mm=radii.mean((0,2)).round(6).tolist())

    def assembly():
        layers=bpy.context.view_layer.layer_collection
        cal=layers.children[s['CaliperCollection']]
        cap=layers.children[s['ShieldCollection']]
        assert cal.exclude and cap.exclude
        assert 'Shroud • disc jacket FL' not in bpy.context.view_layer.objects
        assert 'Rotor • open galleries FL' in bpy.context.view_layer.objects
        cal.exclude=False
        cap.exclude=False
        bpy.context.view_layer.update()
        assert 'Shroud • disc jacket FL' in bpy.context.view_layer.objects
        assert 'Caliper • milled body FL' in bpy.context.view_layer.objects
        for k in ['Rotor','Shield','Brake','CamberFL','SpinFL','Shroud • disc jacket FL','Caliper • milled body FL']:
            assert np.abs(np.array(o[k].matrix_world)-baseline[k]).max()<2.e-6,k
        c=s.camera
        assert np.allclose(baseline['lens'],[c.data.lens,c.data.sensor_width,c.data.dof.focus_distance,
                                              c.data.dof.aperture_fstop,c['ratio']])
        drivers=[]
        for ob in o:
            if not ob.animation_data:
                continue
            for fc in ob.animation_data.drivers:
                drivers.append([ob.name,fc.data_path,fc.driver.expression])
                assert fc.driver.is_valid
        assert len(drivers)==1 and drivers[0][0]=='SpinFL'
        tested=[]
        for deg in [-117.,0.,34.,177.,360.]:
            root=o['MCL40']
            root['Roll']=deg
            root.update_tag()
            bpy.context.view_layer.update()
            assert abs(o['SpinFL'].rotation_euler.x+np.deg2rad(deg))<3e-6
            for k in ['Shroud • disc jacket FL','Caliper • milled body FL']:
                assert np.max(abs(np.array(o[k].matrix_world)-baseline[k]))<2e-6
            assert np.max(abs(np.array(disc.matrix_world)-np.array(o['SpinFL'].matrix_world)))<2.e-6
            tested.append(deg)
        print('ROLL',drivers,tested,flush=True)
        return dict(drivers=drivers,angles=tested,shield_parts=len(cap.collection.objects),
                    stationary_parts=len(cal.collection.objects),cameras=[o.name for o in s.objects if o.type=='CAMERA'],
                    objects=len(o),mesh_data=len(bpy.data.meshes),lens=baseline['lens'].tolist())

    report['assembly']=assembly()
    report['bores']=holes()
    report['closed']=manifold()
    report['pass']=True
    with Path(bpy.data.filepath).open('rb') as stream:
        report['file_sha256']=hashlib.file_digest(stream,'sha256').hexdigest()
    (folder/'rotor-detail.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    print('PASS',report['input'],flush=True)


directory=BASE_DIR/'checks/cinema'
if SCENE.get('MCL40_BrakeDetail'):
    inspect_rotor_detail(directory)
else:
    previous=[CAR.get(k,0.) for k in ('Steer','Roll','Service','Aero','PitLift')]
    try:
        verify()
    finally:
        set_pose(*previous)
    if 'Rotor' in SCENE.objects and SCENE.objects['Rotor • open galleries FL']['cooling_cells']==860:
        save_rotor_axes(directory)
