"""Compare a clean second build including every glTF attribute and texture."""
from pathlib import Path
import json,sys,hashlib
import numpy as np
from parts import ROOT,GLB
other=Path(sys.argv[1] if len(sys.argv)>1 else ROOT/'work/repro/SF26')
a=GLB(ROOT/'SF26.glb');b=GLB(other/'SF26.glb')
assert a.j==b.j
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
summary={}
for m in a.j['meshes']:
    for prim in m['primitives']:
        for attr,i in (prim['attributes']|{'indices':prim['indices']}).items():
            x,y=a.access(i),b.access(i)
            row=summary.setdefault(attr,{'values':0,'differ':0,'max_absolute_delta':0.})
            row['values']+=x.size;row['differ']+=int((x!=y).sum())
            delta=float(abs(x.astype(float)-y).max());row['max_absolute_delta']=max(row['max_absolute_delta'],delta)
            assert delta==0 or attr=='TANGENT' and delta<.00015,(m['name'],attr,delta)
for image in a.j['images']:
    assert a.buffer(image['bufferView'])==b.buffer(image['bufferView'])
same=['checks/inputs.json','checks/blend.json','checks/clearance.json','checks/components.json','checks/survey.json','work/actuators.json','work/sleeves.json','work/ferrari_sf26_44.js']
for path in same:assert digest(ROOT/path)==digest(other/path),path
proof=dict(attributes=summary,images_identical=len(a.j['images']),verified_identical_files=same,
   glb=[digest(r/'SF26.glb') for r in [ROOT,other]],track_asset=digest(ROOT/same[-1]),passed=True)
(ROOT/'checks/rebuild.json').write_text(json.dumps(proof,indent=2));print(summary)
