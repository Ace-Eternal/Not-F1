from parts import *
from scipy.spatial import cKDTree
g=GLB(ROOT/'work/full.glb')
assert hashlib.sha256((ROOT/'work/full.glb').read_bytes()).hexdigest()=='53ac923f13fc53571b7086c7941da335ce85703751fda14ed75605abb3c923b9'
stats={}
for mi in [2, 3, 6, 7, 11, 13, 14, 22]:
 def data(model):
  return np.vstack([np.c_[a['POSITION'],a['TEXCOORD_0']] for i,f,a in model.primitives() if i==mi])
 if 'baseColorTexture' not in source.j['materials'][mi]['pbrMetallicRoughness']:continue
 if source.j['materials'][mi]['name'].split('.')[0]!=g.j['materials'][mi]['name'].split('.')[0]:print('name mismatch',mi);continue
 l,h=data(source),data(g)
 d=cKDTree(h).query(l)[0];print(mi,l.shape,h.shape,d.max())
 assert d.max()<.00003
 name=g.j['materials'][mi]['name'].split('.')[0]
 im=g.col(mi);im.save(ROOT/f'textures/{name}_{mi:02d}.png',compress_level=4)
 stats[name]={'max_position_uv_difference':float(d.max()),'original':source.col(mi).size,'full':im.size}
(ROOT/'checks/maps.json').write_text(json.dumps(stats,indent=2))
