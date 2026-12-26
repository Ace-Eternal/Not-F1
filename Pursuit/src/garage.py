exec((D/'src/drive.py').read_text())
rng=random.Random(27)
charcoal=paint('Graphite • satin',(.032,.039,.044),.38,.45)
rail=paint('Steel • rolled',(.144,.16,.18),.29,.72)
rubber=paint('Vulcanized black',(.011,.013,.016),.6)
panel=paint('Aluminium • box panel',(.058,.072,.097),.42,.43)
amber=paint('Signal yellow',(.91,.42,.023),.31,.19)
blue=paint('Petrol',(.004,.048,.069),.28,.35)
chalk=paint('Enamel',(.68,.72,.74),.46,.06)
scarlet=paint('Poppy',(.53,.028,.006),.33,.27)
milk=paint('Diffuser • cool white',(.74,.87,1),.2,0,5.8)
led=paint('Pilot • amber',(1,.21,.011),.18,0,5)
def slab(name,shade,rough,grain):
 mat=paint(name,shade,rough,.07)
 t=mat.node_tree;bs=t.nodes.get('Principled BSDF')
 uv=t.nodes.new('ShaderNodeTexCoord');noise=t.nodes.new('ShaderNodeTexNoise');bump=t.nodes.new('ShaderNodeBump')
 noise.inputs['Scale'].default_value=grain;noise.inputs['Detail'].default_value=4.5;bump.inputs['Strength'].default_value=.41;bump.inputs['Distance'].default_value=.007
 t.links.new(uv.outputs['Object'],noise.inputs[0]);t.links.new(noise.outputs[0],bump.inputs['Height']);t.links.new(bump.outputs[0],bs.inputs['Normal'])
 ramp=t.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(*[v*.56 for v in shade],1);ramp.color_ramp.elements[1].color=(*[v*1.45 for v in shade],1)
 t.links.new(noise.outputs[0],ramp.inputs[0]);t.links.new(ramp.outputs[0],bs.inputs[0])
 return mat
concrete=slab('Pit apron • mineral',(.094,.099,.112),.52,128)
epoxy=slab('Smoked epoxy',(.053,.065,.08),.267,37)
cube('Service apron',(0,5,-.071),(66,43,.132),concrete)
cube('Pit floor',(0,-1,-.065),(6.8,8,.128),epoxy)
cube('Box rear',(0,-5,2.37),(36,.15,5),charcoal)
cube('Roof',(0,-1,4.28),(36,8.55,.27),charcoal)
for side in [-1,1]:
 x=3.17*side
 cube('Divider',(x,-1.1,2.11),(.18,8.21,4.22),blue)
 cube('Steel gate surround',(x,3.03,2.14),(.49,.58,4.28),panel,.017)
 cube('Rub strip',(x,3.329,.43),(.49,.035,.87),rubber)
 cube('Marker',(x,3.363,.82),(.49,.014,.075),amber)
 cube('Track',(x*.91,3.09,2.04),(.11,.144,4.08),rail,.011)
 for i in range(9):
  cube('Partition',(3.07*side,-4.49+.84*i,2.39),(.08,.828,3.32),charcoal if i%3 else panel,.008)
 cube('Stripe',(3.02*side,-1,1.29),(.042,7.9,.081),scarlet)
 cube('Stripe',(3.02*side,-1,1.36),(.043,7.9,.012),chalk)
 cube('Box line',(side*1.47,2.3,-.0011),(.059,14,.002),chalk)
 cube('Guide stripe',(side*1.57,2.3,-.0011),(.029,14,.002),amber)
 cube('Shut bay',(side*7.22,2.92,2),(7.63,.11,4.01),charcoal)
 for i in range(29):
  cube('Joint',(side*7.22,3.005,.14*i+.052),(7.63,.063,.016),rail,.003)
 for i in range(3):
  cube('Rolling stock',(side*2.53,-3.44+1.32*i,.477),(.76,1.29,.96),scarlet if i==1 else charcoal,.034)
  cube('Steel top',(side*2.53,-3.44+1.32*i,.978),(.79,1.31,.054),rail,.016)
  for j in range(6):
   cube('Pull',(side*2.123,-3.44+1.32*i,.22+.121*j),(.032,1.11,.027),rail,.005)
  cube('Lamp strip',(side*1.67,-3.4+2.1*i,3.65),(.21,1.86,.045),milk)
  cube('Lamp case',(side*1.67,-3.4+2.1*i,3.72),(.259,1.94,.095),rail,.014)
  cube('Tall luminaire',(side*2.91,-3.18+2.37*i,2.22),(.06,.041,1.56),milk)
 for i in range(4):cube('Bay seam',(x+side*(i+.2)*1.8,9.4,-.004),( .016,12.5,.002),rubber)
 for j in range(4):
  cube('Apron seam',(side*4,4.7+j*2.16,-.004),(8,.018,.002),rubber)
for i in range(11):cube('Steel cabinet',(-2.66+.53*i,-4.42,1.357),(.517,.6,2.71),blue,.009)
for i in range(6):
 cube('Overhead',(0,-4.4+i*1.35,3.93),(6.41,.081,.23),rail)
for i in range(7):
 cube('Grate',(0,3.21+i*.033,-.0025),(6.14,.023,.004),rail)
for x in [-1,1]:
 cube('Status',(2.757*x,3.22,2.4),(.06,.043,.68),led)
cube('Rear trim',(0,-3.99,2.6),(6,.06,.029),milk)
def numeral(text,p,size):
 c=bpy.data.curves.new('Gate number','FONT');c.body=text;c.size=size;c.align_x='CENTER';c.align_y='CENTER'
 c.font=bpy.data.fonts.load('/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf');c.font.pack()
 o=obj('Identification / '+text,c);c.materials.append(chalk);put(o,p,(pi/2,0,pi));return o
numeral('12',(-2.11,-4.098,1.62),1.65)
numeral('VALE   DOURADO',(1.04,-4.099,1.96),.46)
for i in range(6):
 cube('Rear chevron',(-.1+.22*i,-4.092,1.46),(.111,.025,.41),scarlet).rotation_euler.y=-.37
door=obj('Door / vertical travel')
for i in range(34):
 a=cube('Extrusion',(0,3.025,.112*i+.089),(5.89,.061,.109),panel,.006);a.parent=door
 a=cube('Rebate',(0,3.059,.112*i+.057),(5.88,.006,.012),charcoal,.002);a.parent=door
cube('Seal',(0,3.025,.018),(5.92,.093,.052),rubber,.006).parent=door
cube('High visibility trim',(0,3.064,.118),(5.87,.012,.047),amber).parent=door
for side in [-1,1]:
 area('Service bank',(side*1.66,-.51,3.56),(0,0,.56),.46,5.3,119,(.665,.818,1))
area('Warm morning',(-3.44,8.5,2.47),(0,1,0),1,1,5.8,(1,.64,.32),typ='SUN').data.angle=.046
area('Dawn / skylight',(-.26,6.5,3.47),(0,0,.6),5.82,2.1,471,(.64,.76,1))
area('Side rim',(2.75,-1.14,2.65),(0,0,.65),2,.52,227,(1,.68,.39))
area('Apron bounce',(-4.5,6.5,3.3),(0,5,.33),6.19,3.22,325,(1,.88,.71))
# Sparse drifting illuminated motes, with a fixed seeded distribution across the cut
dust=obj('Air • thermal drift');mote=paint('Suspended dust',(.71,.48,.251),.7,0,.446)
mesh=bpy.data.meshes.new('Motes');verts=[];faces=[]
for i in range(380):
 center=V((rng.uniform(-2.9,2.9),rng.uniform(.8,5.4),rng.uniform(.04,2.5)))
 r=rng.uniform(.00045,.0024);j=len(verts)
 verts.extend([center+V(t)*r for t in [(1,0,0),(0,1,0),(-.74,-.46,0),(0,0,1.13)]])
 faces.extend([(j,j+1,j+2),(j,j+1,j+3),(j,j+2,j+3),(j+1,j+2,j+3)])
mesh.from_pydata(verts,[],faces);mesh.materials.append(mote);obj('Air / motes',mesh).parent=dust
s.render.motion_blur_shutter=.342
for f,u in frames():
 t=(f-73)/24;z=.48*u+.52*sm(u)
 put(door,(0,0,.065+3.44*step(t,-.15,2.21)),None,f)
 put(dust,(.077*t,.024*t,.029*t),None,f)
 dist=2.17*max(0,t-1.28)**2
 put(root,(0,dist-.791,0),None,f)
 animate_car(model,rig,root,f,u,dist,pitch=.007*step(t,1.28,1.67))
 if shot=='shutter':
  aim((-.31-1.48*z,7.35-.86*z,.088+.44*z),(-.025,dist+.23,.347+.144*z),48-6*z,4.5,f,.65-.65*z,(0,dist+1.28,.385))
 else:
  blend=step(u,-.04,1)
  aim((-1.79-1.01*sin(blend*pi)+.32*blend,dist+6.29-5.12*blend,.528-.11*blend),(-.03-.951*blend,dist+.23+.979*blend,.491-.156*blend),42+1*blend,4.45,f,2.8*blend,(-.981,dist+1.209,.355))
