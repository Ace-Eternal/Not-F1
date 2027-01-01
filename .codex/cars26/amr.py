import glob,struct,json,io
import numpy as np
from PIL import Image
f=open(__import__('sys').argv[1],'rb')
magic,ver,size,n,_=struct.unpack('<5I',f.read(20))
g=json.loads(f.read(n));f.read(8);b=f.read()
assert size==f.tell() and ver==2
def view(i):
 v=g['bufferViews'][i];o=v.get('byteOffset',0);return b[o:o+v['byteLength']]
def read(i):
 a=g['accessors'][i];return np.frombuffer(view(a['bufferView']),{5126:'f4',5123:'u2',5125:'u4'}[a['componentType']],offset=a.get('byteOffset',0))
for im in g['images']:Image.open(io.BytesIO(view(im['bufferView']))).load()
vs=[];fs=[];labels=[]
for node in g['nodes']:
 for p in g['meshes'][node['mesh']]['primitives']:
  a=p['attributes'];v=read(a['POSITION']).reshape(-1,3);t=read(p['indices']).astype(int).reshape(-1,3);i=p['material']
  assert t.max()<len(v) and np.isfinite(v).all() and 'NORMAL' in a and 'TEXCOORD_0' in a
  print(i,g['materials'][i]['name'],len(t),v.min(0).round(3),v.max(0).round(3))
  v=v+np.array(node.get("translation",[0,0,0]),dtype="f4")
  fs.append(t+sum(map(len,vs)));vs.append(v);labels.extend([i]*len(t))
V=np.vstack(vs);F=np.vstack(fs);print(len(V),len(F))
print('images',len(g['images']),'steering',sum(g['accessors'][p['indices']]['count']//3 for p in g['meshes'][5]['primitives']))
if 'lod1' in __import__('sys').argv[1]:quit()
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
s=EmbreeScene();keep=np.array([node["name"] not in ["driver","helmet"] for node in g["nodes"] for p in g["meshes"][node["mesh"]]["primitives"] for _ in range(g["accessors"][p["indices"]]["count"]//3)])
F=F[keep];labels=np.array(labels)[keep];mesh=TriangleMesh(s,V,F.astype('i4'))
def render(pos,target,width,name):
 d=np.subtract(target,pos);d/=np.linalg.norm(d);u=np.cross(d,[0,1,0]);u/=np.linalg.norm(u);v=np.cross(u,d)
 y,x=np.mgrid[-220:220,-340:340];r=(d+(x[...,None]*u-y[...,None]*v)*width/680).reshape(-1,3).astype('f4')
 h=s.run(np.tile(pos,(len(r),1)).astype('f4'),r)
 a,b1,c=V[F[h]].transpose(1,0,2);n=np.cross(b1-a,c-a);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-10)
 col=np.full((45,3),180);col[7]=[40,160,130];col[31]=[60,170,220];col[10]=[240,70,60]
 z=col[np.array(labels)[h]]*(.23+.75*abs(n@[.3,-.6,-.7]))[:,None];z[h<0]=35
 Image.fromarray(z.astype('uint8').reshape(440,680,3)).save('AMR26/'+name+'.png')
render([0,.70,.31],[0,.65,.67],1.08,'wheel')
render([.22,1.55,-.18],[0,.53,.38],1.15,'cockpit')
render([3.5,2.1,4.4],[0,.45,0],1.26,'body')

