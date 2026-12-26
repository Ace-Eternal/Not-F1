"""Bake bilateral cosine-weighted visibility using Embree. Run bake.cjs first."""
from pathlib import Path
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
import numpy as np
import sys,json,base64
work=Path(sys.argv[1])
rays=int(sys.argv[2]) if len(sys.argv)>2 else 192
scene=EmbreeScene()
verts=np.fromfile(work/'vertices','<f4').reshape(-1,6)
face=np.fromfile(work/'faces','<u4').reshape(-1,3)
mesh=TriangleMesh(scene,verts[:,:3].copy(),face.astype('i4'))
assert np.isfinite(verts).all() and face.max()<len(verts)
meta=json.loads((work/'meta.json').read_text())
ambient=[]
offset=0
# Double sided bodywork. Test both hemispheres; paint and trim use the
# exposed side. Use the distance to each hit to retain soft sky bounce.
for frame,name,n in meta:
    a=offset;offset+=n
    if frame not in ('Crimson / woven carbon','Seat / cowl','Helmet','Servo flap') and not frame.startswith(('Spin','Upright','Extractor')):continue
    p,nrm=verts[a:offset,:3],verts[a:offset,3:]
    values=np.zeros(n,dtype='f')
    for faceSign in (1,-1):
        normal=nrm*faceSign
        t=np.where((np.abs(normal[:,1])>.83)[:,None],[1.,0.,0.],[0.,1.,0.])
        bitan=np.cross(t,normal).astype('f')
        bitan/=np.maximum(np.linalg.norm(bitan,axis=1,keepdims=True),1e-6)
        tan=np.cross(normal,bitan)
        hit=np.zeros(n,dtype='f')
        origin=np.ascontiguousarray(p+.0012*normal)
        for i in range(rays):
            phi=i*2.39996322973
            r=np.sqrt((i+.5)/rays)
            ray=(np.float32(r*np.cos(phi))*tan+np.float32(r*np.sin(phi))*bitan+
                 np.float32(np.sqrt(1-r*r))*normal)
            dist=scene.run(origin,ray,query='DISTANCE')
            hit+=np.maximum(0,1-dist/.55)**2
        values=np.maximum(values,1-hit/rays)
    weights=(255*(.115+.885*values**1.37)).round().clip(1,255).astype('u1')
    ambient.append([frame,name,n,base64.b64encode(weights.tobytes()).decode('ascii')])
    if n>5000:print(frame,name,n,np.percentile(weights,[10,50,90]),flush=True)
assert offset==len(verts)
(work/'occlusion.json').write_text(json.dumps(ambient,separators=(',',':')))
print(len(verts),'vertices',len(face),'faces')
