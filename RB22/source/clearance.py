from mathutils.bvhtree import BVHTree
import json
def test():
    output={}
    def tree(o):
        m=o.matrix_world
        return BVHTree.FromPolygons([m@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
    for tag in ('L','R'):
        king=groups['KingF'+tag];hub=king.matrix_world.translation
        candidates=[]
        for ob in list(scene.objects):
            if ob.parent!=groups['Chassis'] or ob.type!='MESH':continue
            corners=[ob.matrix_world@V(c) for c in ob.bound_box]
            if all(min(a)-.419<b<max(a)+.419 for a,b in zip(zip(*corners),hub)):
                candidates.append((ob.name,tree(ob)))
        tyres=[o for o in groups['CarrierF'+tag].children if 'tread' in o.name or 'sidewall' in o.name]
        for deg in range(-18,19):
            root['Steer']=float(deg);root.update_tag();bpy.context.view_layer.update()
            for tire in tyres:
                tr=tree(tire)
                for label,part in candidates:
                    if tr.overlap(part):output.setdefault(tire.name+' / '+label,[]).append(deg)
    root['Steer']=0.;root.update_tag();bpy.context.view_layer.update()
    fixed=[o for o in groups['Chassis'].children if o.type=='MESH' and o.get('source_index') in (4,5,17,2)]
    for o in groups['Helmet'].children:
        if o.type=='MESH' and o.name.startswith(('Helmet • shell','Visor • iridium')):
            tr=tree(o)
            for obj in fixed:
                if tr.overlap(tree(obj)):output.setdefault(o.name+' / '+obj.name,[]).append(0)
    print('Clearance',output)
    (ROOT/'checks/clearance.json').write_text(json.dumps(output,indent=1))
test()
