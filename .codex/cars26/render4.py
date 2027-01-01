from pathlib import Path
import numpy as np,struct,json,io
from PIL import Image
from scipy.spatial import cKDTree
s=Path('.codex/cars26/check.py').read_text()
s=s[s.index('from embreex'):s.index('render([0,.24')].replace('[0,0,-1]','[0,0,1]').replace("'MCL40/'","car+'/'")
s=s[:s.index(' col=')]+""" col=np.full((len(mats),3),180);col[lcd]=[50,170,220]
"""+s[s.index(' z=col'):]
code=s;
for car in ['FW48','VF26','VCARB03']:
 d=Path(car);raw=next(d.glob('original/Sketchfab/source/*.glb')).read_bytes()
 n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n]);b=raw[28+n:]
 for im in g['images']:
  a=g['bufferViews'][im['bufferView']];o=a.get('byteOffset',0);Image.open(io.BytesIO(b[o:o+a['byteLength']])).load()
 print(car,len(g['images']),len(g.get('animations',[])),sum(g['accessors'][p['indices']]['count']//3 for m in g['meshes'] for p in m['primitives']))
 data=np.load('.codex/cars26/'+car+'.npz');V,F,labels,mats=[data[k] for k in ['V','F','M','mats']]
 if car=='FW48':base=V[F].mean(1)
 if car=='VF26':print('distance',cKDTree(base).query(V[F].mean(1))[0].max(),cKDTree(V[F].mean(1)).query(base)[0].max())
 lcd=next(i for i,m in enumerate(mats) if 'lcd' in m.lower())
 x,y,z=V[F[labels==lcd]].mean((0,1))
 V=V.astype('f4')
 exec(code)
 render([0,y+.36,z+.05],[0,y,z-.038],1.15,'wheel')
 render([.12,y+.68,z+.89],[0,y+.22,z-.14],1.36,'cockpit')
 render([3.6,-4.5,z+1.95],[0,-.22,z-.19],1.19,'body')

 rows=json.loads((d/'mesh.json').read_text())
 keep=np.repeat([any(w in str(row).lower() for w in ['sw_','lcd','paddle','steering','dial','clearled','kers','drs_on']) for row in rows],[row[1] for row in rows])
 if car!='VCARB03':keep |= np.repeat([row[1]==23746 for row in rows],[row[1] for row in rows])
 F=F[keep];labels=labels[keep]
 exec(code)
 render([.14,y-.42,z+.05],[0,y-.045,z-.04],1.06,'rear')

