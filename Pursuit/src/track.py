exec((D/'src/drive.py').read_text())
circuit=D.parent/'Circuit/ValeDourado.blend'
with bpy.data.libraries.load(str(circuit),link=True,relative=True) as (source,dest):
 dest.collections=[x for x in source.collections if x.startswith('03  •  Vale Dourado')]
 dest.worlds=[x for x in source.worlds if x.startswith('Vale /')]
s.collection.children.link(dest.collections[0]);s.world=dest.worlds[0]
sun=area('Sun / first light',(-.236,.917,.323),(0,0,0),1,1,6.3,(1,.72,.425),typ='SUN')
sun.data.angle=radians(1.06)
s.cycles.transparent_max_bounces=22;s.cycles.adaptive_threshold=.095;s.cycles.max_bounces=3;s.cycles.glossy_bounces=2
s.render.motion_blur_shutter=.38
surface=np.load(D/'assets/surface.npy').astype('float64')
def pos(st):
 a=st*len(surface)/3134.008;j=math.floor(a);v=a-j
 return (surface[j%len(surface)]*(1-v)+surface[(j+1)%len(surface)]*v)
def road(st,offset=0):
 l,c,r=map(V,pos(st));x=(r-l).normalized();y=V(pos(st+1.52)[1]-pos(st-1.52)[1]).normalized();z=x.cross(y).normalized();x=y.cross(z).normalized()
 p=c+offset*x
 return p,Matrix((x,y,z)).transposed().to_quaternion()
def curvature(st):
 a,_=road(st-3);b,q=road(st);c,_=road(st+3)
 return (c+a-2*b).dot(q@V((1,0,0)))/9
# A retimed stretch of the film; positions, wheel rotation, camera, wing and spray share the clock.
run={'forest':(1203,41),'shoulder':(701,24),'kerb':(730,14),'pursuit':(766,45),'pan':(1200,38),'das':(2982,48),'drs':(3030,50),'apex':(1051,33),'titanium':(1084,23),'velocity':(2926,97),'aerial':(3023,71),'grid':(3094,66),'pass':(3160,62)}
start,length=run[shot]
if shot=='das':
 driver();exec((D/'src/instruments.py').read_text())
key=area('Sky break',(-4,2,6),(0,0,0),7,3,970,(.768,.85,1))
rim=area('Dawn edge',(4,-1,3),(0,0,0),6,1.35,1150,(1,.717,.429))
if shot in ['forest','shoulder','kerb','pursuit','pan','titanium','apex']:
 s.world=s.world.copy();s.world.node_tree.nodes.get('Background').inputs[1].default_value=1.64
else:key.data.energy=260;rim.data.energy=314
if model=='f97':
 exec((D/'src/links.py').read_text());rods=link_rig(rig)
if shot in group:exec((D/'src/field.py').read_text())
if shot=='titanium':exec((D/'src/sparks.py').read_text())
for f,u in frames():
 v=.72*u+.28*sm(u)
 d=length*(u if shot not in ['velocity','drs'] else u*(.926+.074*u))
 st=start+d
 offset={'forest':.6,'shoulder':-2.2-2.75*u,'kerb':-4.91-.66*sin(u*pi),'pursuit':-3.4+3.6*u,'pan':1.5,'apex':1.7+2.95*sin(pi*u*.69),'titanium':4.14-2.7*u,'velocity':-.82+1.15*v}.get(shot,0)
 p,q=road(st,offset)
 curve=curvature(st)
 jitter=.0022*sin(.84*f)+.0017*cos(.58*f)
 to=lambda xyz:p+q@V(xyz)
 for light,xyz in [(key,(-3.8,2.7,5.8)),(rim,(3.35,-2.7,3.75))]:
  put(light,to(xyz),q@(-V(xyz)).to_track_quat('-Z','Y'),f)
 if shot in group:field_frame(f,u,d,st)
 else:
  put(root,p,q,f)
  acceleration=curve*(23 if model=='veloce' else 38)**2
  roll=-acceleration*(.0033 if model=='veloce' else .00042)
  heave=.002*cos(.65*f)
  pitch=.0013*sin(.45*f)
  if shot=='kerb':
   roll+=.017*step(u,.06,.4)*(1-step(u,.69,1))
   heave+=.016*sin(u*pi)**2;pitch+=.004*sin(6.28*u)
  if shot=='titanium':
   heave-=.023*sin(u*pi)**2;pitch+=.005*sin(u*pi)
   spark_frame(f,u,d,st,offset)
  if shot=='apex':pitch-=.008*(1-sm(u))
  if shot=='velocity':pitch+=.003
  animate_car(model,rig,root,f,u,d,curve,roll,pitch,heave)
  if model=='f97':pose_links(rig,rods,f)
 if shot=='forest':
  aim(to((-3.37-2.15*v,7.35-5.24*v,.83-.33*v+jitter)),to((0,.87-.69*v,.46)),38-7*v,4,f,-2+4*v)
 if shot=='shoulder':
  aim(to((.58-.176*v,-.42+.58*v,1.46-.197*v+jitter)),to((-.047,.77,.72)),25,5.6,f,-4.1+4*v,1.19-.501*v)
 if shot=='kerb':
  aim(to((-.452,.74+.22*v,.788-.126*v+jitter)),to((-.676,1.86,.36)),27,4.5,f,-5+2*v)
 if shot=='pursuit':
  # Long lens set close to the outside barrier, with the car crossing the sight line.
  cp=road(start+length+9.6,5.75)[0]+V((0,0,.52))
  aim(cp,to((0,.82,.46)),215-145*v,4.5,f,-1.8)
 if shot=='pan':
  aim(to((-6.8,2.7-4.75*v,.856+.34*v+jitter)),to((0,.24,.483)),41,3.2,f,1.5-v)
 if shot=='das':
  aim(to((.024-.03*v,.52,.739+jitter)),to((0,.94,.664)),18,4.2,f,.4*sin(f*.32),.326-.021*step(u,.23,.75))
 if shot=='drs':
  aim(to((-.69-1.18*v,-3.49-4.57*v,1.37+.26*v+jitter)),to((0,-2.279+1.43*v,.917-.489*v)),36,5,f,2-2*v)
 if shot=='apex':
  aim(to((-4.48+2.71*v,7.98-1.34*v,.51+.36*v+jitter)),to((0,.89,.43)),47-5*v,5,f,3.4-4*v)
 if shot=='titanium':
  aim(to((-2.29-1.51*v,-6.1-1.15*v,.26+jitter)),to((0,-1.44,.403)),45,4.8,f,-2.1)
 if shot=='velocity':
  aim(to((-1.6+1.55*v,-4.08-5.88*v,1.64-.92*v+jitter)),to((0,-1.73+2.13*v,.675-.13*v)),32+11*v,5.6,f,1.1-1.1*v)
