"""Export the saved, editable Blender surface, including its recessed expansion joints."""
from pathlib import Path
import bpy
import numpy as np

root = Path(__file__).resolve().parents[1]
scene=bpy.context.scene
assert scene.unit_settings.scale_length==1 and scene.unit_settings.system=='METRIC'
def vertices(obj):
    assert np.allclose(obj.matrix_world,np.eye(4))
    v=np.empty((len(obj.data.vertices),3),'f')
    obj.data.vertices.foreach_get('co',v.ravel())
    return v[:, [0,2,1]] * np.array([1,1,-1],'f')
road=next(o for o in scene.objects if o.name.startswith('Karussell  /'))
terrain=next(o for o in scene.objects if o.name.startswith('Surface  /  Eifel'))
n,m=road['shape']
surface=vertices(road).reshape(n,m,3)
mat=np.empty(len(road.data.polygons),'i')
road.data.polygons.foreach_get('material_index',mat)
mat=mat.reshape(n-1,m-1)
colors=np.empty((len(road.data.loops),4),'f')
road.data.color_attributes['Tint'].data.foreach_get('color',colors.ravel())
color=colors[::4,:3].reshape(n-1,m-1,3)
land=vertices(terrain)
tri=np.empty((len(terrain.data.polygons),3),'i')
terrain.data.loops.foreach_get('vertex_index',tri.ravel())
def field(name):
    a=np.empty((n,m),'f')
    road.data.attributes[name].data.foreach_get('value',a.ravel())
    return a
s=field('Station m')[:,0]
d=field('Offset m')
assert np.all(np.diff(s)>0) and np.all(np.diff(d,axis=1)>0)
assert (s[0],s[-1])==(10.,516.) and np.isfinite(surface).all()
assert np.allclose(land[:n],surface[:,0])
np.savez(root/'work'/'extracted.npz',road=surface,s=s,d=d,material=mat.astype('u1'),tint=color,land=land,landIndex=tri.astype('uint32'))
print('Exposed',surface.shape,mat.shape,tri.shape,len(np.unique(color.reshape(-1,3),axis=0)))
