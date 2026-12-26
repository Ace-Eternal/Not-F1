# A machined, bespoke oblique wordmark. Bévels pick up the travelling key.
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.00013,.000147,.00017,1)
chrome=paint('Palladium',(.84,.86,.92),.26,.85)
candy=paint('Crimson candy',(.67,.018,.013),.26,.42)
cream=paint('Champagne lettering',(.86,.67,.41),.32,.21,.38)
def contour(w,h,r,b=0,y=0):
 pts=[]
 for ax,ay,a in ((w-r,r,-90),(w-r,h-r,0),(r,h-r,90),(r,r,180)):
  pts.extend([(ax+b+r*cos(radians(a+i*5)),ay+y+r*sin(radians(a+i*5))) for i in range(19)])
 return pts
def runed(name,x,w,loops,mat):
 c=bpy.data.curves.new(name,'CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=.027;c.bevel_depth=.008;c.bevel_resolution=4;c.resolution_u=12
 for loop in loops:
  path=c.splines.new('POLY');path.points.add(len(loop)-1)
  for point,(u,v) in zip(path.points,loop):point.co=(x+u+.224*(v-.5),v-.355,0,1)
  path.use_cyclic_u=True
 o=obj(name,c);c.materials.append(mat)
 return x+w+.084
nine=[(.301,0),(.13,.0),(.13,.204),(.61,.204),(.662,.254),(.662,.387),(.142,.387),(0,.499),(0,.86),(.154,1),(.789,1),(.928,.862),(.928,.15),(.769,0)]
hole=[(.273,.609),(.659,.609),(.659,.789),(.273,.789)]
one=[(.199,0),(.488,0),(.488,1),(.207,1),(-.017,.789),(-.017,.633),(.199,.729)]
u=[(0,1),(.302,1),(.302,.273),(.353,.229),(.699,.229),(.743,.273),(.743,1),(1.045,1),(1.045,.153),(.878,0),(.172,0),(0,.153)]
n=[(0,0),(.29,0),(.29,.592),(.75,0),(1.04,0),(1.04,1),(.75,1),(.75,.414),(.29,1),(0,1)]
x=-3.635
x=runed('One',x,.488,[one],chrome)
for i in range(2):x=runed('Nine',x,.928,[nine,hole],chrome)
x=runed('Six',x,.928,[[(.928-u,1-v) for u,v in lst] for lst in [nine,hole]],chrome)
x+=.177
x=runed('U',x,1.045,[u],candy)
x=runed('N',x,1.04,[n],candy)
x=runed('O',x,1.085,[contour(1.085,1,.222),contour(.49,.54,.068,.2975,.23)[::-1]],candy)
font=bpy.data.curves.new('THE PURSUIT OF SPEED.','FONT');font.body='THE PURSUIT OF SPEED.';font.size=.297;font.space_character=1.67;font.align_x='CENTER';font.align_y='CENTER';font.extrude=.004
font.font=bpy.data.fonts.load('/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf');font.font.pack()
txt=obj('Campaign line',font);txt.location=(0,-.819,0);font.materials.append(cream)
area('Cool key',(-1,1,5),(0,0,0),9,3.43,294,(.81,.907,1))
area('Warm key',(1,-1.05,3),(0,0,0),8,.34,83,(1,.65,.374))
area('Soft fill',(2,.5,6),(0,0,0),11,6,154,(1,.91,.84))
strip=area('Gleam',(-4,0,2),(0,0,0),.48,4,44,(1,.96,.88))
s.cycles.adaptive_threshold=.046;s.cycles.max_bounces=2;s.cycles.use_denoising=False
s.render.motion_blur_shutter=.29
for f,u in frames():
 z=step(u,0,.61);look=-4.9+10*z
 put(strip,(look,.31,2.35),(.03,.06,-.232),f)
 aim((.062,-.054,15.43+.63*step(u,-.1,.19)+.57*u),(.062,-.054,0),39,0,f)
