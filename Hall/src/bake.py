"""Cosine-weighted near-field ambient visibility and a separate contact sheet for each car."""
from setup import cars,work,H
import numpy as np,sys,os,time
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
from PIL import Image,ImageFilter
def visibility(scene,p,n,count,bias,limit,sided=False):
    seed=np.where((np.abs(n[:,1])>.86)[:,None],[1,0,0],[0,1,0]).astype('f')
    bitan=np.cross(seed,n)
    bitan/=np.maximum(np.linalg.norm(bitan,axis=1,keepdims=True),1e-8)
    tan=np.cross(n,bitan)
    vis=np.zeros(len(n),'f')
    for sign in ((1,-1) if sided else (1,)):
        o=np.ascontiguousarray(p+n*(sign*bias))
        blocked=np.zeros(len(n),'f')
        for i in range(count):
            phi=(i+.5)*2.39996322973
            r=np.sqrt((i+.5)/count)
            d=np.float32(r*np.cos(phi))*tan+np.float32(r*np.sin(phi))*bitan+np.float32(sign*np.sqrt(1-r*r))*n
            dist=scene.run(o,np.ascontiguousarray(d),query='DISTANCE')
            blocked+=np.maximum(0,1-dist/limit)**2
        vis=np.maximum(vis,1-blocked/count)
    return vis
def bake(key):
    start=time.monotonic()
    p=work/key
    scene=EmbreeScene()
    verts=np.fromfile(p/'vertices','<f4').reshape(-1,6);faces=np.fromfile(p/'faces','<i4').reshape(-1,3)
    v=verts[:,:3].copy();n=verts[:,3:].copy()
    mesh=TriangleMesh(scene,v,faces)
    n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-7)
    if not os.getenv('GROUND_ONLY'):
        # One-sided normals at tyre contact and sealed bodywork. Thin surfaces use the brighter hemisphere.
        a=visibility(scene,v,n,int(os.getenv('VRAYS',64)),.0016,.62,True)
        a*=.55+.45*np.minimum(1,np.maximum(0,v[:,1]*9)**.7)
        ao=np.clip(np.rint(255*(.10+.90*a**1.4)),16,255).astype('u1')
        ao.tofile(p/'ao')
        print(key,'AO',len(v),np.percentile(ao,[5,50,95]),round(time.monotonic()-start),flush=True)
    # A narrow, soft contact band under each slick is combined with broad light from the suspended soft boxes.
    w,h=384,768
    grid=np.mgrid[0:h,0:w].astype('f')+.5
    v=np.column_stack([(grid[1].ravel()/w-.5)*3.8,np.zeros(w*h,'f'),(grid[0].ravel()/h-.5)*7.6])
    n=np.zeros_like(v);n[:,1]=1
    oc=1-visibility(scene,v,n,int(os.getenv('SRAYS',128)),.0012,3.8)
    sheet=Image.fromarray((np.minimum(1.,1.56*oc**.83)*255).reshape(h,w).astype('u1')).filter(ImageFilter.GaussianBlur(1.55))
    sheet.save(H/'assets'/(key+'-shadow.png'))
    print(key,'contact',round(time.monotonic()-start),flush=True)
for c in cars:
    if len(sys.argv)<2 or c['key'] in sys.argv[1:]:bake(c['key'])
