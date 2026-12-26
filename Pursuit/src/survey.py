from pathlib import Path
import bpy,numpy as np
D=Path(__file__).resolve().parents[1]
s=bpy.context.scene
road=next(o for o in s.objects if o.name.startswith('Race surface'))
mesh=road.data
pts=np.empty((len(mesh.vertices),3),'f')
mesh.vertices.foreach_get('co',pts.ravel())
print(pts.shape)
np.save(D/'assets/surface.npy',pts.reshape(-1,4,3)[:3918,:3])
for c in s.collection.children[2].children:print(c.name,len(c.objects),len(c.all_objects),c.hide_render)
for o in s.objects:
 if 'kerb' in o.name.lower() or 'zebra' in o.name.lower():print('kerb',o.name,o.dimensions[:],o.type)
