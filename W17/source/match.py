from parts import *
from scipy.spatial import cKDTree
g=GLB(ROOT/'work/full.glb')
assert hashlib.sha256((ROOT/'work/full.glb').read_bytes()).hexdigest()=='1d274f08d532e60826a7de5a93ccef7ddabe0b3377cca243679adb46e841a8d8'
stats={}
for mi in [8, 9, 1, 6, 3, 11, 13, 14, 20]:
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
