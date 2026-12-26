from parts import *
from scipy.spatial import cKDTree
g=GLB(ROOT/'work/full.glb')
assert hashlib.sha256((ROOT/'work/full.glb').read_bytes()).hexdigest()=='16eee6365ce3d77d4e69e5c60a596cbb39b2517461842df9e1fbc3e529f9c71d'
stats={}
for mi in [1,3,6,7,10,12,22]:
 def data(model):
  return np.vstack([np.c_[a['POSITION'],a['TEXCOORD_0']] for i,f,a in model.primitives() if i==mi])
 l,h=data(source),data(g)
 d=cKDTree(h).query(l)[0];print(mi,l.shape,h.shape,d.max())
 assert d.max()<.00003
 name=g.j['materials'][mi]['name'].split('.')[0]
 im=g.col(mi);im.save(ROOT/f'textures/{name}_{mi:02d}.png',compress_level=4)
 stats[name]={'max_position_uv_difference':float(d.max()),'original':source.col(mi).size,'full':im.size}
(ROOT/'checks/maps.json').write_text(json.dumps(stats,indent=2))
