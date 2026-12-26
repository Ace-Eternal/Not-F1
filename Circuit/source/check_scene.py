"""Validate the saved standalone scene without consulting the source meshes."""
import bpy,math,collections
from mathutils import Vector
s=bpy.context.scene
o=s.objects
deps=bpy.context.evaluated_depsgraph_get()
assert s.unit_settings.system=='METRIC' and s.unit_settings.scale_length==1.
views={v.name.split(' • ')[0]:v for v in o if v.type=='CAMERA'}
assert set(views)==set('ABCDEFGHIJKLMNOP')
pit=o['Pit lane • Box 12']
assert pit.hide_render and pit['limit_kmh']==60 and pit['box']==12
route=pit.data.splines[0]
assert not route.use_cyclic_u and route.calc_length()>381
assert min((Vector(v.co[:3])-Vector((18.48,31.76,.056))).length for v in route.points)<.26
assert s.camera==views['A'] and views['B'].parent==o['Chassis']
assert views['H'].data.type=='ORTHO'
assert (o['W11'].location-Vector((0,-22.5,0))).length<.001
assert all(o['Hand'+k].children[0].data.shape_keys for k in 'LR')
for tag in ('FL','FR','RL','RR'):
    source=o['Spin'+tag]
    spare=o['Box 12 / '+tag+' spare']
    assert abs(spare.location.z-.335)<1.e-5
    linked={v.data for v in spare.children}
    assert all(v.data in {q.data for q in source.children} for v in spare.children)
    assert not any(v.data in linked and v.name.startswith(('Ventilated disc','Brake duct','Disc • bobbin','Stub axle')) for v in source.children)
    assert sum(v.data in linked and v.name.startswith(('Tyre • sidewall','P Zero • tread')) for v in source.children)==3
assert not list(bpy.data.libraries)
pictures=[i for i in bpy.data.images if i.type=='IMAGE']
for i in pictures:
    assert i.packed_file and i.packed_file.size and min(i.size)>0,i.name
assert len(pictures)>=62
for v in o:
    if v.type!='MESH' or not v.data.polygons:continue
    for mat in v.data.materials:
        if mat is None or not mat.node_tree:continue
        if any(n.type=='TEX_IMAGE' for n in mat.node_tree.nodes):
            assert v.data.uv_layers,v.name
path=next(item for item in o if 'distance_m' in item)
curve=path.data.splines[0]
assert path.hide_render and curve.use_cyclic_u and len(curve.points)==3918
assert abs(s['course_length_m']-3134.00845)<.002
assert abs(curve.calc_length()-path['distance_m'])<.25
assert curve.points[0].co.z>0
for prefix,count in [('Terrain ',110),('Foothills / ',4),('Serra / ridge ',4)]:
    assert sum(v.type=='MESH' and v.name.startswith(prefix) for v in o)==count,prefix
assert any(v.name.startswith('Parque / ') for v in o)
assert s['triangles_without_instances_or_car']>3900000
actual=collections.Counter()
for inst in deps.object_instances:
    if inst.is_instance:actual[inst.parent.name]+=1
groups=collections.Counter()
for v in o:
    if 'population' not in v:continue
    count=v['instances']
    assert count==len(v.data.vertices)==actual[v.name],(v.name,count,actual[v.name])
    groups[v['population']]+=count
assert groups['spectators']==s['spectators']==5075
assert groups['vegetation']==sum(s[k] for k in ('verge_groups','tree_count','rock_groups','ferns','stumps','tufts','litter'))
trees=[v for v in o if v.type=='MESH' and 'bark_triangles' in v.data]
assert len(trees)==15 and s['ferns']>1000 and s['stumps']>30
for v in trees:
    mesh=v.data
    assert len(mesh.materials)==2
    assert sum(q.material_index==1 for q in mesh.polygons)==mesh['foliage_triangles']
    assert mesh['bark_triangles']+mesh['foliage_triangles']==len(mesh.polygons)
    assert mesh.materials[1].name.startswith('VD / sprays')
for tex in ('sprays','spraysN','bark','barkN','barkGum','barkPine','barkPalm','heartwood','ferns','humus','humusN','lichen','lichenN'):
    assert any(i.name=='VD / '+tex+'.webp' for i in pictures),tex
print(s['ferns'],'ferns,',s['stumps'],'stumps,',s['tufts'],'grass clumps,',s['litter'],'litter groups')
assert sum(actual.values())==sum(groups.values())
print(len(views),'views,',round(curve.calc_length(),3),'m polyline,',len(pictures),'packed images.')
print('Non-instanced circuit triangles',s['triangles_without_instances_or_car'])
print(len(actual),'instance sets,',s['tree_count'],'trees,',groups['spectators'],'spectators,',sum(actual.values()),'total instances.')
