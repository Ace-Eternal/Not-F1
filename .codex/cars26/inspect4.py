import bpy,numpy as np,json
from pathlib import Path
for car in ['FW48','VF26','VCARB03']:
 d=Path(car);f=next(d.glob('original/Sketchfab/source/*.glb'))
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(f.resolve()))
 vs=[];fs=[];ms=[];rows=[];mats=[m.name for m in bpy.data.materials]
 for o in bpy.context.scene.objects:
  if o.type!='MESH':continue
  m=o.data;m.calc_loop_triangles()
  v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v)
  a=np.array(o.matrix_world);v=v.reshape(-1,3)@a[:3,:3].T+a[:3,3]
  t=np.empty(len(m.loop_triangles)*3,'i');m.loop_triangles.foreach_get('vertices',t)
  j=np.empty(len(t)//3,'i');m.loop_triangles.foreach_get('material_index',j)
  mi=np.array([mats.index(k.name) for k in m.materials])[j]
  rows.append([o.name,len(j),len(m.uv_layers),[mats[k] for k in set(mi)]])
  fs.append(t.reshape(-1,3)+sum(map(len,vs)));vs.append(v);ms.append(mi)
 V=np.vstack(vs);F=np.vstack(fs);M=np.concatenate(ms)
 assert np.isfinite(V).all() and F.min()>=0 and F.max()<len(V)
 np.savez('.codex/cars26/'+car+'.npz',V=V,F=F,M=M,mats=mats)
 (d/'mesh.json').write_text(json.dumps(rows,indent=1))
 print('TEST',car,len(rows),len(F),len(bpy.data.images),sum(not r[2] for r in rows),V.min(0),V.max(0))
 for i,n in enumerate(mats):
  if 'lcd' in n.lower():
   x=V[F[M==i].flatten()];print('LCD',n,x.min(0),x.max(0))
