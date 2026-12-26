# Titanium skid shower in world space. Horizontal speed decays exponentially from the
# release speed. Gravity changes the normal component; particles bounce and cool.
rng=random.Random(120)
sparks=[]
for i in range(11):
 hot=paint('Incandescence %02d'%i,(1,.084+.39*i/10,.005+.084*i/10),.48,.01,48+i*22)
 sparks.append(hot)
seeds=[]
for i in range(156):
 birth=rng.triangular(.035,.79,.33);ox=rng.uniform(-.14,.14);oy=rng.uniform(-1.45,-.8)
 speed=rng.uniform(1.3,4.5);vx=rng.uniform(-5.1,4.15);vy=rng.uniform(.15,.69)*46
 size=rng.uniform(.0031,.0062);life=rng.uniform(.077,.21)
 o=cube('Titanium / %03d'%i,(0,0,-10),(size,size*2,size),sparks[rng.randrange(11)])
 o.visible_shadow=False
 seeds.append((o,birth,ox,oy,speed,vx,vy,size,life))
def spark_frame(f,u,dist,st,offset):
 for o,birth,ox,oy,speed,vx,vy,size,life in seeds:
  age=(u-birth)*length/46;live=age>=0 and age<=life
  t=max(0,min(life,age))
  forward=vy*(1-math.exp(-7*t))/7
  lat=ox+4.14-2.7*birth+vx*t
  rp,rot=road(start+length*birth+oy+forward,lat)
  h=.019+(speed*t-4.905*t*t)
  put(o,rp+rot@V((0,0,h)),rot,f)
  growth=min(1,max(.001,1.35-1.33*t/life)) if live else .0001
  o.scale=(growth,growth*3.23,growth);k(o,'scale',f)
