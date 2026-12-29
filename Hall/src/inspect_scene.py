import bpy as b
from pathlib import Path
import json,sys
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from setup import cars,H,bounds,centre
s=b.context.scene
missing=[i.name for i in b.data.images if i.source=='FILE' and not i.packed_file]
report=dict(packed=len([i for i in b.data.images if i.packed_file]),unpacked=missing,external_libraries=[v.name for v in b.data.libraries],cameras=[o.data.name for o in s.objects if o.type=='CAMERA'],models=[])
assert not missing,missing
assert not b.data.libraries
assert len(report['cameras'])==8+6*len(cars)
b.context.view_layer.update()
for c in cars:
    root=b.data.collections['CAR · '+c['key']]
    objs=[o for o in root.objects if o.type=='MESH']
    minH=999;maxH=-999
    import numpy as np
    for o in objs:
        a=np.empty(len(o.data.vertices)*3,dtype='f');o.data.vertices.foreach_get('co',a);a.shape=(-1,3)
        transform=o.matrix_world[2]
        z=a@np.array(transform[:3],dtype='f')+transform[3]
        minH=min(minH,float(z.min()));maxH=max(maxH,float(z.max()))
    error=minH-c['z']
    report['models'].append(dict(key=c['key'],parts=len(objs),floor_clearance_mm=round(error*1000,4),height=round(maxH-minH,5)))
    print('Contact',c['key'],round(1000*error,5),'mm',flush=True)
    assert abs(error)<.00045
    assert abs(maxH-minH-bounds[c['key']]['span'][1])<.001
assert len(report['models'])==len(cars)
print('PASS',report['packed'],'images',len(report['cameras']),'cameras')
(H/'checks/blender.json').write_text(json.dumps(report,indent=2))
