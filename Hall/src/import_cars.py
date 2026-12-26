"""Prepare a Blender library. Each exhibited car has one neutral root with the nose pointing towards -Y."""
import bpy as b
from pathlib import Path
import os,sys,json,math
from mathutils import Matrix,Vector
H=Path(__file__).resolve().parents[1]
work=Path(os.environ.get('HALL_WORK',H/'work'))
work.mkdir(exist_ok=True,parents=True)
cars=json.loads((H/'src/collection.json').read_text())
bounds=json.loads((H/'checks/geometry.json').read_text())
b.ops.wm.read_factory_settings(use_empty=True)
b.context.preferences.filepaths.save_version=0
for c in cars:
    key=c['key']
    if os.getenv('ONLY') and key not in os.getenv('ONLY').split(','):continue
    print('Reading',key,flush=True)
    b.ops.wm.read_factory_settings(use_empty=True)
    s=b.context.scene
    if key=='x01':
        with b.data.libraries.load(str(H.parent/'X01/UNO-X01.blend'),link=False) as (src,dst):
            dst.objects=[n for n in src.objects if n not in ['Cyclorama','Graphite studio floor']]
        for o in dst.objects:
            if o.type in {'EMPTY','MESH'}:s.collection.objects.link(o)
    else:
        b.ops.import_scene.gltf(filepath=str(H.parent/c['file']),import_pack_images=True)
    group=b.data.collections.new('CAR · '+key)
    s.collection.children.link(group)
    strip=set()
    for o in s.objects:
        if o.name in ('Pilot','Gloves') or o.type=='MESH' and o.active_material and 'blur' in o.active_material.name.lower():
            strip.add(o);strip.update(o.children_recursive)
    if strip:b.data.batch_remove(ids=strip)
    base=b.data.objects.new('Axle plane · '+key,None)
    base.empty_display_type='CIRCLE';base.empty_display_size=.14
    for o in list(s.objects):
        if o.parent is None:o.parent=base
        for col in list(o.users_collection):col.objects.unlink(o)
        group.objects.link(o)
        if o.type=='EMPTY':o.empty_display_size=.035
    group.objects.link(base)
    x,height,z=bounds[key]['shift']
    base.scale=(c.get('scale',1),)*3
    base.rotation_euler.z=0 if c['file'].startswith('Garage/') else math.pi
    base.location=(x,-z,height)
    b.context.view_layer.update()
    mesh=[o for o in s.objects if o.type=='MESH']
    pts=[o.matrix_world@Vector(p) for o in mesh for p in o.bound_box]
    print('MEASURED',key,len(mesh),tuple((round(min(a),4),round(max(a),4)) for a in zip(*pts)),flush=True)
    for mat in b.data.materials:
        if not mat.node_tree:continue
        bs=next((n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if not bs:continue
        nm=mat.name.lower()
        if c['file'].startswith('Garage/'):
            def inp(k,value):
                if not bs.inputs[k].is_linked:bs.inputs[k].default_value=value
            if any(w in nm for w in ('paints','_paint','wccarbody','body','_decals','numbers','stickers','_number_')):
                inp('Coat Weight',.39 if key not in ('rb22','sf26') else .5)
                inp('Coat Roughness',.21)
                if bs.inputs['Roughness'].default_value>.48:inp('Roughness',.34)
            if 'carbon' in nm:inp('Coat Weight',.12);inp('Coat Roughness',.35)
            if 'mirror' in nm:inp('Roughness',.085);inp('Metallic',.91)
    for im in b.data.images:
        if im.source=='FILE' and not im.packed_file:im.pack()
    b.ops.outliner.orphans_purge(do_recursive=True)
    b.ops.wm.save_as_mainfile(filepath=str(work/(key+'.blend')),compress=False)
