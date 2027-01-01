from pathlib import Path
from assetio import GLB
from hashlib import sha256
import json,numpy as np
root=Path(__file__).resolve().parents[1]
kit=root/'work/kit/RB14-Workshop/RB14'
report=json.loads((root/'checks/rebuild.json').read_text())
for k in ['RB14','RB14D']:
 a=GLB(root/(k+'.glb'));b=GLB(kit/(k+'.glb'))
 changed=[key for key in a.j if a.j[key]!=b.j[key]]
 print(k,'metadata',changed)
 for key in changed:
    if type(a.j[key])==list:
        dif=[(i,u,v) for i,(u,v) in enumerate(zip(a.j[key],b.j[key])) if u!=v]
        print(key,len(dif),str(dif[0])[:300] if dif else '-')
 maps=lambda g:{sha256(g.buffer(x['bufferView'])).hexdigest() for x in g.j['images']}
 print('same image hashes',maps(a)==maps(b))
 err={};stat={}
 for n,m in zip(a.j['meshes'],b.j['meshes']):
    assert n['name']==m['name']
    for u,v in zip(n['primitives'],m['primitives']):
        for key in [*u['attributes'],'indices']:
            src=u if key=='indices' else u['attributes'];dst=v if key=='indices' else v['attributes']
            l=a.access(src[key]);r=b.access(dst[key]);assert l.shape==r.shape
            diff=np.max(abs(l.astype('d')-r))
            err[key]=max(float(diff),err.get(key,0))
            if diff>0:stat[key]=stat.get(key,0)+1
 print(err,stat)
 report[k].update(maxDelta=err,differingAttributes=stat,metadataChanges=changed,sameImages=maps(a)==maps(b))
(root/'checks/rebuild.json').write_text(json.dumps(report,indent=2))
