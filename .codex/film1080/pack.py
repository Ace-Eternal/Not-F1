# 2026-12-26 Codex。以原装网格、贴图和场景轴点整理赛道用车组，保留方向、外倾和轮轴。
import sys,bpy as b,bmesh
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from data import *
from mathutils import Vector as V,Matrix
sides=['FL','FR','RL','RR']
def newobj(label,data=None):
    o=b.data.objects.new(label,data)
    b.context.scene.collection.objects.link(o)
    return o
def collect(n):
    b.ops.wm.open_mainfile(filepath=str(library(n)),use_scripts=False,load_ui=False)
    s=b.context.scene
    rt=s.objects[rootname(n)]
    cache={};groups={};locations={'Body':Matrix.Identity(4)}
    for side in sides:
        w=s.objects['Spin'+side]
        locations[side]=Matrix.LocRotScale(w.matrix_world.translation,w.matrix_world.to_quaternion(),None)
    for sub in ['Helmet','Rack','Pilot','Gloves','Extractor -1','Extractor 1','Servo flap','UNOwheel']:
        ob=s.objects.get(sub)
        if ob and ob.type!='CAMERA' and ob in rt.children_recursive:
            locations[sub]=Matrix.Translation(ob.matrix_world.translation)
    # 取求值后的表面，避免合并对象时丢失倒角、玻璃厚度及贴花法线。
    deps=b.context.evaluated_depsgraph_get()
    orig=list(s.objects)
    for ob in rt.children_recursive:
        if ob.type!='MESH' or ob.hide_render or (ob.parent==rt and len(ob.data.polygons)==2):continue
        o=ob.evaluated_get(deps)
        a=ob
        while a!=rt and a:
            k=a.name
            if k in locations:break
            if k.startswith(('Spin','Rotor')) and k[-2:] in sides:
                k=k[-2:];break
            a=a.parent
        if a==rt or not a:k='Body'
        me=b.data.meshes.new_from_object(o,preserve_all_data_layers=True,depsgraph=deps)
        if not len(me.polygons):continue
        if me.uv_layers and not any(uv.name=='UVMap' for uv in me.uv_layers):me.uv_layers.active.name='UVMap'
        for j,m in enumerate(o.material_slots):
            if m.link=='OBJECT':me.materials[j]=m.material
        groups.setdefault(k,[]).append((me,o.matrix_world.copy()))
    # 先创建临时物件，使原来材质在清理原装配关系时持续有效。
    objects={k:[] for k in groups}
    for k,parts in groups.items():
        inv=locations[k].inverted()
        for me,m in parts:
            me.transform(inv@m)
            objects[k].append(newobj('Bake',me))
    b.data.batch_remove(ids=orig)
    b.context.view_layer.update()
    return objects,locations
def lotus():
    b.ops.wm.read_factory_settings(use_empty=True)
    b.ops.import_scene.gltf(filepath=str(library('E20')),import_pack_images=True)
    s=b.context.scene
    x,h,z=json.loads((R/'Hall/checks/geometry.json').read_text())['e20']['shift']
    corr=Matrix.Translation((-x,z,h))@Matrix.Rotation(pi,4,'Z')
    objs={'Body':[]};locs={'Body':Matrix.Identity(4)}
    # 低模轮组原本焊在一组网格里，按胎面精确求轮心，再分别保留四轮的网格和 UV。
    tread=s.objects['Object_52']
    pts=[corr@tread.matrix_world@v.co for v in tread.data.vertices]
    def side(pt):return ('F' if pt.y>0 else 'R')+('L' if pt.x<0 else 'R')
    for k in sides:
        xyz=list(zip(*[p for p in pts if side(p)==k]))
        center=V(tuple((min(row)+max(row))*.5 for row in xyz))
        locs[k]=Matrix.Translation(center)
        objs[k]=[]
    orig=list(s.objects)
    for ob in orig:
        if ob.type!='MESH':continue
        m=ob.active_material;label=m.name.lower()
        if 'blur' in label:continue
        turn=ob.name in ['Object_50','Object_52','Object_58','Object_60']
        bs=next((a for a in m.node_tree.nodes if a.type=='BSDF_PRINCIPLED'),None)
        if bs:
            if 'wccarbody' in label:
                bs.inputs['Coat Weight'].default_value=.53
                bs.inputs['Coat Roughness'].default_value=.15
                bs.inputs['Roughness'].default_value=.32
            if 'tread' in label or 'tyre' in label:
                bs.inputs['Roughness'].default_value=.57
                bs.inputs['Metallic'].default_value=0
        for k in (sides if turn else ['Body']):
            me=ob.data.copy()
            me.transform(corr@ob.matrix_world)
            if turn:
                bm=bmesh.new();bm.from_mesh(me)
                bmesh.ops.delete(bm,geom=[v for v in bm.verts if side(v.co)!=k],context='VERTS')
                bm.to_mesh(me);bm.free()
                me.transform(locs[k].inverted())
            objs[k].append(newobj('Bake',me))
    b.data.batch_remove(ids=orig);b.context.view_layer.update()
    return objs,locs
def bake(n):
    groups,locs=lotus() if n=='E20' else collect(n)
    root=newobj('Base')
    pieces={}
    for k,parts in groups.items():
        active=max(parts,key=lambda o:len(o.data.polygons))
        if len(parts)>1:
            with b.context.temp_override(active_object=active,selected_editable_objects=parts,selected_objects=parts):
                assert b.ops.object.join()=={'FINISHED'}
        active.name=k;active.parent=root;active.matrix_world=locs[k]
        pieces[k]=active
        if k in sides:
            active.rotation_mode='XYZ'
            active['radius']=float(active.location.z)
            active.cycles.motion_steps=3
        active.data.name=n+' '+k
    for k in sides:assert len(pieces[k].data.polygons)>1000
    b.context.view_layer.update()
    for ob in b.context.scene.objects:ob.name=n+' / '+ob.name
    rig=list(b.context.scene.objects)
    print('MODEL',n,len(rig),[(o.name,len(o.data.polygons),tuple(round(v,4) for v in o.location)) for o in rig if o.type=='MESH'],flush=True)
    assert len(rig)==len(pieces)+1
    b.context.preferences.filepaths.save_version=0
    b.data.libraries.write(str(D/'models'/(n+'.blend')),set(rig),fake_user=True,compress=False)
for n in args() or names:bake(n)

