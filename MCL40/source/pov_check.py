"""2026-12-26 · Codex。独立检查 POV 与空舱的接触关系；在 pov.py 后执行。
默认只打印检查结果。POV_REPORT 为相对目录内的检查结果文件名。
"""
import bmesh
import bpy
import json
import os
from collections import Counter
from pathlib import Path

import numpy as np
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
scene = bpy.context.scene
gear = bpy.data.collections['POV  •  Driving kit']
bpy.context.view_layer.update()
graph = bpy.context.evaluated_depsgraph_get()


def read_object(o, evaluate=False):
    obj = o.evaluated_get(graph) if evaluate else o
    mat = np.array(obj.matrix_world)
    data = obj.data
    p = np.empty((len(data.vertices),3),'f')
    data.vertices.foreach_get('co',p.ravel())
    pts = 1000.*(p@mat[:3,:3].T + mat[:3,3])
    data.calc_loop_triangles()
    faces = np.empty((len(data.loop_triangles),3),'i')
    data.loop_triangles.foreach_get('vertices',faces.ravel())
    return pts, faces


def tree(p, f):
    return BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)


def join(items):
    vertices, faces, names = [], [], []
    count = 0
    keys = []
    for name,(p,q) in items:
        vertices.append(p)
        faces.append(q+count)
        names.append(np.full(len(q),len(keys),'i'))
        keys.append(name)
        count += len(p)
    return tree(np.concatenate(vertices),np.concatenate(faces)), np.concatenate(names), keys


def exposed_edges(obj, points, eye, structures):
    # 只建眼位能看见的衣片，在两台相机上分别检查肘部、腿根和小腿截口。
    n = obj['section_count']
    rings = [points[:n]]
    if obj['kit_role']=='leg':
        rings.append(points[-n:])
    result = []
    tests = 0
    for end, edge in enumerate(rings):
        center = edge.mean(axis=0)
        targets = np.vstack([center,(center+edge)*.5,edge])
        for camera in ('POV','POVWheel'):
            cam = scene.objects[camera]
            view = (targets-eye[:]) @ np.array(cam.matrix_world)[:3,:3]
            half = -view[:,2]*cam.data.sensor_width/(2*cam.data.lens)
            inside = (np.abs(view[:,0])<half) & (np.abs(view[:,1])*cam['ratio']<half)
            tests += len(targets)
            visible = 0
            for target in targets[inside]:
                ray = target-eye[:]
                distance = np.linalg.norm(ray)-.3
                if not any(bvh.ray_cast(eye,ray,distance)[0] is not None for bvh in structures):
                    visible += 1
            if visible:
                result.append([obj.name,camera,end,visible])
    return tests,result


def test():
    add = {o.name: read_object(o) for o in gear.objects if o.type=='MESH'}
    detail, _, _ = join(add.items())
    allpos = np.concatenate([p for p,_ in add.values()])
    low, high = allpos.min(0),allpos.max(0)
    near = {}
    for o in scene.objects:
        if o.type!='MESH' or o.name in add or not o.parent:
            continue
        p, f = read_object(o,True)
        if not len(p):
            continue
        if (p.max(0)<low-10.).any() or (p.min(0)>high+10.).any():
            continue
        inside = ((p[f].max(axis=1)>low-9.).all(axis=1) &
                  (p[f].min(axis=1)<high+9.).all(axis=1))
        if inside.any():
            chosen, local = np.unique(f[inside],return_inverse=True)
            near[o.name]=(p[chosen],local.reshape((-1,3)))
    structure, ids, names = join(near.items())
    report = {'date':'2026-12-26','executor':'Codex','file':Path(bpy.data.filepath).name,
              'blender':bpy.app.version_string,'units':'mm','main_meshes_in_bounds':len(near),
              'added_meshes':len(add),'triangles':sum(len(f) for _,f in add.values()),
              'harness_meshes':sum(any(k in name.lower() for k in ('webbing','harness')) for name in names),
              'collisions':{},'limb_collisions':{},'hands':{},'obstructed':[],
              'contact_pair_count':0,'loose_thread_samples':{},'trim_distances':{},
              'degenerate_faces':{},'boundary_samples':0,'exposed_edges':[]}
    parts = {}
    eye = scene.objects['POV'].matrix_world.translation.copy()*1000.
    for name,(p, f) in add.items():
        obj = scene.objects[name]
        edges = p[f[:,1:]]-p[f[:,0],None,:]
        area = np.linalg.norm(np.cross(edges[:,0],edges[:,1]),axis=1)*.5
        assert np.isfinite(p).all() and np.isfinite(area).all()
        tiny = (area<1.e-9).sum()
        if tiny:
            report['degenerate_faces'][name]=int(tiny)
        if obj['kit_role'] in ('sleeve','leg'):
            n, visible = exposed_edges(obj,p,eye,(detail,structure))
            report['boundary_samples'] += n
            report['exposed_edges'].extend(visible)
        mesh = tree(p,f)
        collisions = mesh.overlap(structure)
        if collisions:
            report['collisions'][name]=dict(Counter(names[ids[j]] for _,j in collisions))
            arr = p[f[[i for i,j in collisions]]].mean(axis=1)
            print('Contact',name,report['collisions'][name],
                  np.round(arr[:,[0,2,1]].min(0),2),np.round(arr[:,[0,2,1]].max(0),2),flush=True)
        if obj['kit_role'] in ('hand','cuff','sleeve','leg','knee'):
            parts[name]=mesh
        if obj['kit_role']!='hand':
            continue
        bm=bmesh.new()
        bm.from_mesh(obj.data)
        bad = sum(not e.is_manifold for e in bm.edges)
        genus = len(bm.verts)-len(bm.edges)+len(bm.faces)
        bm.free()
        distances = {}
        for co in p.tolist():
            _,_,i,d = structure.find_nearest(co, 1.5)
            if i is not None:
                label = names[ids[i]]
                distances[label]=min(distances.get(label,100.),d)
        hits = mesh.overlap(mesh)
        bad_faces = sum(i<j and not (set(f[i]) & set(f[j])) for i,j in hits)
        report['hands'][name] = {'vertices':len(p),'triangles':len(f),'non_manifold_edges':bad,
            'Euler':genus,'self_intersections':bad_faces,'minimum_gap_mm':round(min(distances.values()),4),
            'nearby_surfaces':{k:round(v,4) for k,v in sorted(distances.items())}}
    for a, left in parts.items():
        for b, right in parts.items():
            if a>=b:
                continue
            report['contact_pair_count'] += 1
            n=len(left.overlap(right))
            if n:
                report['limb_collisions'][a+' / '+b]=n
    # 折回内层的翻边与衣片实接。其余线迹按同侧皮层抽样，单列包边与细线的外缘距离。
    for side in ('L','R'):
        garments = [mesh for name,mesh in parts.items() if scene.objects[name]['kit_side']==side]
        for name,(p,_) in add.items():
            obj = scene.objects[name]
            if name in parts or obj['kit_side']!=side or name.startswith('POV • Folded cuff hem'):
                continue
            samples = []
            for point in p[::11]:
                distance = min((d for mesh in garments
                                if (d:=mesh.find_nearest(point,2.)[3]) is not None),default=3.)
                samples.append(distance)
            report['trim_distances'][name] = {'sample_count':len(samples),
                                               'outer_edge_mm':round(max(samples),4)}
            loose = sum(v>1.85 for v in samples)
            if loose:
                report['loose_thread_samples'][name]=loose
    assert (eye-scene.objects['Driver'].matrix_world.translation*1000.).length<.01
    assert (eye-scene.objects['POVWheel'].matrix_world.translation*1000.).length<.01
    report['eye'] = [round(eye.x,4),round(eye.z,4),round(-eye.y,4)]
    points = [f'Rev{i:02d}' for i in range(15)]
    points += [f'Marshal{side}{i}' for side in ('L','R') for i in range(3)]
    points += ['Button'+key for key in ('B','Red','X','N','PLS','Cancel','Amber','C','Step10','Step1')]
    points += ['Selector'+key for key in ('L','M','R')]
    targets = [(key,scene.objects[key].matrix_world.translation.copy()*1000.) for key in points]
    for o in scene.objects['LCD'].children_recursive:
        if o.type!='MESH':
            continue
        v,_=read_object(o)
        if np.ptp(v[:,0])<55:
            continue
        lo,hi=v.min(axis=0),v.max(axis=0)
        for a in np.linspace(.025,.975,7):
            for b in np.linspace(.025,.975,5):
                targets.append(('LCD', lo+(hi-lo)*[a,.5,b]))
    for name, point in targets:
        d=np.asarray(point)-eye[:]
        if detail.ray_cast(eye, d, np.linalg.norm(d)-.1)[0] is not None:
            report['obstructed'].append(name)
    report['target_count']=len(targets)
    report['layer_idle_hidden']=gear.hide_render
    trim = report['trim_distances'].values()
    report['trim_samples'] = sum(entry['sample_count'] for entry in trim)
    report['max_trim_distance_mm'] = max(entry['outer_edge_mm'] for entry in trim)
    summary = {k:v for k,v in report.items() if k!='trim_distances'}
    print('POV test',json.dumps(summary,ensure_ascii=False),flush=True)
    dest=os.getenv('POV_REPORT')
    if dest:
        (ROOT/dest).write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
    assert not report['collisions'] and not report['limb_collisions']
    assert not report['degenerate_faces'] and not report['exposed_edges']
    assert not report['loose_thread_samples'] and report['trim_samples']>10000
    assert report['contact_pair_count']>=36
    assert report['boundary_samples']>1000 and report['harness_meshes']>0
    assert not report['obstructed'] and report['target_count']>=69
    assert len(report['hands'])==2 and report['layer_idle_hidden']
    for values in report['hands'].values():
        assert values['Euler']==2 and values['non_manifold_edges']==values['self_intersections']==0
        assert 0 < values['minimum_gap_mm'] < 1.


test()
