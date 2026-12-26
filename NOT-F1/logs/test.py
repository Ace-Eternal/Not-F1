from pathlib import Path
import json,math,numpy as np,os
from mathutils import Vector as V,Matrix
D=Path(__file__).resolve().parent
exec((D/'config.py').read_text())
cam=s.camera;cam.constraints.clear();cam.data.dof.use_dof=False
cars=json.load(open(D.parent/'Hall/src/collection.json'))
roots=[s.objects['Axle plane · '+c['key']] for c in cars]
keep={cam,*roots}
for o in roots:keep.update(o.children_recursive)
b.data.batch_remove(ids=[o for o in s.objects if o not in keep])
with b.data.libraries.load(str(D.parent/'Circuit/ValeDourado.blend'),link=True) as (src,dst):
 dst.collections=[x for x in src.collections if x.startswith('03  •  Vale Dourado')]
 dst.worlds=[x for x in src.worlds if x.startswith('Vale /')]
world=dst.collections[0];s.collection.children.link(world);s.world=dst.worlds[0]
for c in b.context.view_layer.layer_collection.children[world.name].children:
 if c.name.startswith(('11 ','08 ')):c.exclude=True
light=b.data.lights.new('amber','SUN');light.energy=6.4;light.color=(1,.71,.4);light.angle=.035
sun=b.data.objects.new('sun',light);s.collection.objects.link(sun);sun.rotation_euler=V((.85,.45,-.28)).to_track_quat('-Z','Y').to_euler()
s.cycles.transparent_max_bounces=10;s.cycles.max_bounces=2;r.use_motion_blur=False
surface=np.load(D.parent/'Pursuit/assets/surface.npy')
def pos(st):
 a=st*len(surface)/3134.008;j=math.floor(a);v=a-j
 return (surface[j%len(surface)]*(1-v)+surface[(j+1)%len(surface)]*v)
def road(st,x=0):
 l,c,rr=map(V,pos(st));y=V(pos(st+1)[1]-pos(st-1)[1]).normalized();z=(rr-l).cross(y).normalized();xx=y.cross(z)
 return c+x*xx,Matrix((xx,y,z)).transposed()
def car(j,st,x):
 p,m=road(st,x);c=cars[j];o=roots[j]
 rot=m@Matrix.Rotation(math.pi if c['file'].startswith('Garage/') else 0,3,'Z')
 o.rotation_euler=rot.to_euler();o.location=p+m@delta[j]
delta=[Matrix.Rotation(math.pi-math.radians(c['turn']),3,'Z')@(o.location-V((c['r']*math.sin(math.radians(c['angle'])),c['r']*math.cos(math.radians(c['angle'])),c['z']))) for o,c in zip(roots,cars)]
print(delta,flush=True)
for idx,o in enumerate(roots):
 group=b.data.collections.new('static'+str(idx))
 for child in [o,*o.children_recursive]:
  for col in list(child.users_collection):col.objects.unlink(child)
  group.objects.link(child)
 empty=b.data.objects.new('car'+str(idx),None)
 empty.instance_type='COLLECTION';empty.instance_collection=group
 s.collection.objects.link(empty);roots[idx]=empty
 o.location=(0,0,0);o.rotation_euler=(0,0,0)
def shoot(st,eye,look,lens):
 p,m=road(st);cam.location=p+m@V(eye);cam.rotation_euler=(m@(V(look)-V(eye))).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
order=[0,3,1,7,2,5,4,9,8,6,11,10]
xs=[0,-2.8,-4.1,2.8,-4.65,4.1,4.65,0,-1.55,1.55,2.8,-2.8]
ds=[0,8,16,8,24,16,24,16,24,24,32,32]
def sm(x):x=max(0,min(1,x));return x*x*(3-2*x)
def frame(t):
 for j in range(12):car(j,-500-j*10,0)
 if t<60:
  st=16+(t-54)*26;u=sm((t-56)/3.95)
  for n,j in enumerate(order):
   d=ds[j]+(n*4.5-ds[j])*sm((t-56)/3.55)
   x=xs[j]+((2*n%4-1)*2.15-xs[j])*sm((t-57.45)/2.55)
   car(j,st-d,x)
  if t<48:shoot(st,(0,.64,1.07),(0,14,.53),19)
  elif t<52:
   v=sm((t-48)/4);shoot(st,(.23,5+v*21,.38+v*20),(0,-v*10,.53),25-5*v)
  elif t<56:
   cam.location=(0,st-16,60);cam.rotation_euler=(0,0,math.pi/2);cam.data.lens=47
  else:shoot(st-16-u*8,(-18*(1-u),-27-21*u,56-u*33),(0,1,0),30)
 elif t<68:
  y=max(0,t-65)**2*5.2
  for n,j in enumerate(order):car(j,y-5.8-n*4.5,(-1)**(n+1)*2.57)
  if t<61:shoot(-51,(-6,-15,2),(0,0,.6),42)
  elif t<65:shoot(0,(0,22-(t-61),4),(0,-11,1.9),61)
  else:shoot(0,(-5.6,16,.62),(-1.5,-5,.6),28)
 elif t<71:
  u=(t-68)/3;st=30+u*99;car(1,st,-1.8);car(2,st+3-5*u,1.6);shoot(st,(-6.3,6-10*u,1.68),(0,0,.5),21)
 elif t<73:
  st=185+(t-71)*28
  for n,j in enumerate([7,0,3]):car(j,st-n*8,2-n*2)
  shoot(st,(4,23,2.2),(0,-6,.58),80)
 elif t<76:
  st=723+14*(t-73)/3;car(5,st,-4.75);shoot(730,(-6.7,1,.18),(-4.4,-3,.45),16)
 elif t<79:
  st=1195+27*(t-76);car(7,st,1);car(0,st-9,-1);shoot(st,(5.8,11-(t-76)*6,1.5),(1,0,.5),28)
 elif t<82:
  st=1035+24*(t-79);car(8,st,-2);car(9,st-5+3*(t-79),1.6);shoot(st,(-5,-7,22),(0,0,0),33)
 elif t<85:
  st=730+21*(t-82)
  for n,j in enumerate([4,6,10]):car(j,st-n*8,1.7*math.sin(t*2-n))
  shoot(st,(4.5,-24,4),(0,-9,.5),34)
 elif t<87:
  st=65+28*(t-85);car(11,st,3.6);shoot(st,(6,7-(t-85)*6,.62),(3.6,0,.52),16)
 elif t<90:
  u=(t-87)/3;st=35+u*97;car(7,st,1);car(0,st-18+u*14,1-3.7*sm((u-.54)*2.4));shoot(st,(1,-1,1.13),(1,-10,.4),24)
 elif t<92:
  u=(t-90)/2;st=21+77*u;car(7,st,1);car(0,st-4+11*u,-2.7);shoot(st,(-6.1,6*u-2,1.2),(-1,1,.47),16)
 else:
  st=108+31*(t-92);car(0,st,-3);shoot(139,(-3,0,.35),(-3,-15,.58),65)
for i in range(47*8,93*8):
 frame(i/8)
 for o in [cam]+roots:
  for k in ['location','rotation_euler']:o.keyframe_insert(data_path=k,frame=i+1)
 cam.data.keyframe_insert(data_path='lens',frame=i+1)
s.frame_start=417;s.frame_end=422;r.filepath=str(D/'rough/v');r.use_overwrite=False
s.frame_step=int(os.environ.get('STEP','1'))
b.ops.render.render(animation=True)
