"""Check tyre clearance against bodywork through the steering display range."""
import bpy,os
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
root=Path(__file__).resolve().parents[1]
def get_tree(o):
    m=o.matrix_world
    return BVHTree.FromPolygons([m@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
for car in ('R26','R26-27'):
    bpy.ops.wm.open_mainfile(filepath=str(root/(car+'.blend')),load_ui=False,use_scripts=False)
    s=bpy.context.scene;rig=s.objects['R26'];violations={}
    bpy.context.view_layer.update()
    for side in ('L','R'):
        king=s.objects['KingF'+side];hub=king.matrix_world.translation
        parts=[o for o in s.objects if o.type=='MESH' and o.parent and o.parent.name=='Chassis']
        candidates=[]
        for ob in parts:
            corners=[ob.matrix_world@V(c) for c in ob.bound_box]
            if all(min(a)-.397<b<max(a)+.397 for a,b in zip(zip(*corners),hub)):
                candidates.append((ob.name,get_tree(ob)))
        rr=[o for o in s.objects['SpinF'+side].children if 'tread' in o.name or 'sidewall' in o.name]
        for deg in [-18,-15,-12,-9,-6,-3,0,3,6,9,12,15,18]:
            rig['Steer']=float(deg);rig.update_tag();bpy.context.view_layer.update()
            for tire in rr:
                tree=get_tree(tire)
                for label,part in candidates:
                    if tree.overlap(part):violations.setdefault((side,label),set()).add(deg)
    print(car,'front tyre / fixed body overlap:',violations)
