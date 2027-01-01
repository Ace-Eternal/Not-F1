from pathlib import Path
import sys,io,json
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
from assetio import GLB,islands
if __name__=='__main__':
 g=GLB(next((ROOT/'original/source').rglob('*.glb')))
 (ROOT/'work/model.json').write_text(json.dumps(g.j,indent=2))
 print(g.j['asset'],len(g.j['nodes']),str(g.j['nodes'])[:440])
 for i,m in enumerate(g.j['materials']):print(i,m['name'],m.get('alphaMode',''))
 for i,im in enumerate(g.j['images']):
    raw=g.buffer(im['bufferView']);img=Image.open(io.BytesIO(raw))
    print(i,im.get('name'),img.size)
    (ROOT/'original/maps').mkdir(exist_ok=True)
    (ROOT/'original/maps'/('%02d.'%i+img.format.lower())).write_bytes(raw)
 for i,f,a in g.primitives():
    p=a['POSITION']; print(i,len(f),np.round(p.min(0),3),np.round(p.max(0),3))
