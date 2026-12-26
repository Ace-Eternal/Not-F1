import bpy as b,collections,numpy as np
from mathutils import Vector
s=b.context.scene
print('scene',s.name,s.camera.name,s.render.engine)
print('collections',[(c.name,len(c.objects)) for c in b.data.collections])
for m in b.data.materials:
 obs=[o for o in s.objects if o.type=='MESH' and o.active_material==m]
 if not obs:continue
 print('material',m.name,len(obs),[x.name for x in sorted(obs,key=lambda o:len(o.data.polygons),reverse=True)[:4]])
print('image missing',[(i.name,i.filepath) for i in b.data.images if i.source=='FILE' and not i.packed_file])
for o in s.objects:
 if o.type=='MESH' and o.active_material.name in ['Slick','Body_L','Body_R','Nose']:
  vs=[o.matrix_world@Vector(v) for v in o.bound_box]
  print('bounds',o.name,[(round(min(c),4),round(max(c),4)) for c in zip(*vs)])
for i in b.data.images:
 if i.name.split('.')[0] not in ['Carbon_R','FrontWing_MR','Markings_MR','Sidewall_R','Slick_R','Body_L_MR','Body_L','Slick','Sidewall','Carbon']:continue
 arr=np.empty(len(i.pixels),np.float32);i.pixels.foreach_get(arr)
 print(i.name,list(i.size),np.round(np.percentile(arr.reshape(-1,4)[::128,:3],[5,35,70,95],axis=0),3).tolist())
