"""2026-12-26 · Codex。为 03 号碳布和 01 号漆面重建公制 UV，保持三角面片及角点次序。"""
from pathlib import Path
import bpy as b
import numpy as np
from math import radians
import json,os
index=int(os.getenv('SURFACE_INDEX','3'))
assert index in (1,3)
base=Path(__file__).resolve().parents[1]
b.ops.wm.read_factory_settings(use_empty=True)
d=np.load(base/f'work/{index:02d}.npz')
p=d['pos'].astype('f')
f=d['tri'].astype('i')
m=b.data.meshes.new('Carbon layup')
m.from_pydata(p.tolist(),[],f.tolist())
m.update()
obj=b.data.objects.new('Unwrap MCL40',m)
b.context.scene.collection.objects.link(obj)
obj.select_set(True)
b.context.view_layer.objects.active=obj
m.uv_layers.new(name='Twill')
b.ops.object.mode_set(mode='EDIT')
b.ops.mesh.select_all(action='SELECT')
# 初投影识别转角，随后按实际表面展平。分缝以钣件轮廓和法线硬边为准。
b.ops.uv.smart_project(angle_limit=radians(53),island_margin=.00014,area_weight=.13,correct_aspect=False,scale_to_bounds=False)
b.ops.uv.select_all(action='SELECT')
b.ops.uv.seams_from_islands(mark_seams=True,mark_sharp=False)
b.ops.uv.unwrap(method='ANGLE_BASED',fill_holes=True,correct_aspect=False,margin=.00019)
b.ops.uv.select_all(action='SELECT')
b.ops.uv.average_islands_scale()
b.ops.object.mode_set(mode='OBJECT')
out=np.empty((len(m.loops),2),'f')
m.uv_layers[0].uv.foreach_get('vector',out.ravel())
t=out.reshape(-1,3,2)
v=p[f]
e=v[:,1:]-v[:,:1]
a=np.linalg.norm(np.cross(e[:,0],e[:,1]),axis=1)
areas=np.abs(np.linalg.det(t[:,1:]-t[:,:1]))
valid=(a>1e-10)&(areas>1e-14)
rate=np.sqrt(areas[valid]/a[valid])
scale=np.median(rate)
t/=scale
assert np.isfinite(t).all()
# 仅对原始退化或极窄三角面用主平面兜底。
unfolded=np.sqrt(areas/np.maximum(a,1.e-13))/scale
cut=(unfolded<.32)|(unfolded>2.75)
norm=np.argmax(np.abs(np.cross(e[:,0],e[:,1])),axis=1)
for ax in range(3):
    mask=(norm==ax)&cut
    t[mask]=v[mask][:,:,[i for i in range(3) if i!=ax]]
ids=np.empty(len(m.loops),'i')
m.loops.foreach_get('vertex_index',ids)
assert np.array_equal(ids,f.ravel())
np.save(base/f'work/{index:02d}-metric.npy',t)
summary=dict(triangles=len(f),raw_uv_span=np.ptp(d['uv'],axis=0).tolist(),restored=int((~cut).sum()),fallback=int(cut.sum()),
             fallback_area_ratio=float(a[cut].sum()/a.sum()),density=np.percentile(rate/scale,[1,10,50,90,99]).round(5).tolist())
(base/'checks'/('carbon.json' if index==3 else 'lacquer.json')).write_text(json.dumps(summary,indent=2))
print(summary)
