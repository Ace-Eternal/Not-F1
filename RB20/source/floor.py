"""Twin tunnels, forward fences, floor edge wing, diffuser and rear crash box."""
section('04  •  Ground effect floor')
# z / outer edge / edge elevation / highest point under the tunnel.
floorRows=[(-1.427,.154,.079,.064),(-1.36,.29,.121,.102),(-1.274,.477,.182,.146),
    (-1.197,.538,.247,.189),(-1.088,.578,.294,.246),(-.967,.627,.308,.253),
    (-.802,.697,.257,.207),(-.526,.785,.187,.133),(-.223,.79,.109,.088),(.089,.789,.068,.054),
    (.407,.788,.054,.049),(.63,.779,.061,.055),(.903,.754,.082,.087),(1.134,.716,.078,.132),
    (1.235,.662,.063,.149),(1.281,.549,.056,.166),(1.448,.538,.061,.207),
    (1.749,.531,.069,.263),(1.964,.525,.076,.309),(2.101,.51,.094,.347)]
def floorPoint(s,z,u,thick=0):
    w,e,h=sample(floorRows,z)
    a=ease(u/.31);b=ease((u-.77)/.23)
    y=lerp(lerp(.053,h,a),e,b)+.008*sin(u*pi)
    y+=.018*ease((u-.912)/.088)*ease((1.375-z)/.22)
    return (s*lerp(.108,w,u),y+thick,z)
for s in sides:
    for thickness in [0,.014]:
        longitudinal('Venturi • roof' if thickness else 'Venturi • underside','Carbon',floorRows,steps(33,20,9),
            lambda z,t:floorPoint(s,z,t,thickness),planeUV(1), (0,1 if thickness else -1,0),steps(4,2,1))
    for t in (0,1):
        longitudinal('Floor • sandwich edge','Carbon',floorRows,2,
            lambda z,v:floorPoint(s,z,t,v*.014),planeUV(0),(s if t else -s,0,0))
    for end in [-1.427,2.101]:
        grid('Tunnel • trailing seam','Carbon',32,2,lambda u,v:floorPoint(s,end,u,.014*v),planeUV(2),aim=(0,0,end))
    # Four inlet vanes on each side, with a radiused forward edge.
    for j in range(4):
        a=.17+.256*j
        def fence(u,v):
            z=lerp(-1.28+.026*j,-.416+.053*j,u)
            w,cap,h=sample(floorRows,z)
            t=a+.044*sin(pi*u)+.043*u
            x,y,z=floorPoint(s,z,t)
            return (x+s*(.018*(1-v)*sin(pi*u)+.014*(1-u)**4),lerp(.043+.009*j/4+.034*(1-u)**7,y+.003,v),z)
        grid('Floor • inlet strake','Carbon',steps(33,22,11),7,fence,planeUV(0),aim=(s,0,0))
        pipe('Fence • leading radius','Satin',[fence(0,i/13) for i in range(14)],.0049,7)
        pipe('Fence • lower seal','Graphite',[fence(i/27,0) for i in range(28)],.0037,7)
    edge=[(-1.192,.531,.23,.099),(-1.14,.557,.297,.061),(-1.018,.610,.321,.059),
          (-.858,.678,.302,.055),(-.66,.768,.234,.053),(-.442,.802,.149,.049),
          (-.245,.8,.089,.048),(-.075,.795,.064,.044)]
    def outer(z,v):
        x,y,b=sample(edge,z)
        # Keep the printed wall outboard of the curved tunnel roof.
        # The panel rolls in at the flange and flares near the lower edge.
        roof=sample(floorRows,z)[0]
        return (s*(max(x,roof)+.0135-.009*sin(pi*v)+.015*(1-v)**3),lerp(b,y,v),z)
    longitudinal('Outer wall • wing fence','Markings',edge,steps(24,14,9),outer,
                 panel('FloorFence'+side(s),s,-1.192,-.075,.033,.033+524*1.117/1936),(s,0,0),steps(9,5,3))
    pipe('Outer wall • rolled flange','Carbon',[outer(lerp(-1.19,-.078,i/52),1) for i in range(53)],.012,steps(12,8,5),flat=.36)
    blade=[(-.941,.684,.27),(-.656,.792,.223),(-.391,.821,.178),(-.18,.823,.125),
           (.095,.822,.103),(.365,.825,.091),(.689,.812,.086),(.969,.79,.096),(1.204,.755,.108),(1.281,.703,.057)]
    def wingEdge(z,t):
        x,y=sample(blade,z)
        return (s*(x-.047*(1-t)),y+.017*sin(t*pi)-.019*t,z+.019*t)
    longitudinal('Floor edge • detached foil','Carbon',blade,steps(12,8,4),wingEdge,planeUV(1),(0,1,0))
    for j in range(8):
        z=-.327+.157*j
        rod('Edge wing • swan-neck bracket','Graphite',floorPoint(s,z,.95,.009),wingEdge(z,.663),.009,7,flat=.296,ref=(0,0,1))
    for j in range(6):
        z=-.157+j*.085
        rail=[wingEdge(z,.416),wingEdge(z+.02,.879),(s*.837,.075,z+.045),(s*.84,.055,z+.071)]
        pipe('Edge wing • scrolled cutback','Carbon',path(rail),.017,steps(10,8,5),flat=.158)
    for j in range(4):
        t=(.14,.59,.82,.99)[j]
        def fin(u,v):
            z=lerp(1.184+j*.051,2.096-.022*j,u)
            x,y,_=floorPoint(s,z,t)
            return (x+s*(.038*v-.023)*u,lerp(.047+.052*u**3,y+.004,v),z)
        grid('Diffuser • vertical guide','Carbon',steps(29,17,8),7,fin,planeUV(0),aim=(s,0,0))
        pipe('Diffuser • wear strip','Satin',[fin(i/26,0) for i in range(27)],.004,6)
    for j in range(2):
        grid('Diffuser • curled lip','Carbon',steps(42,25,12),7,
             lambda u,v:V(floorPoint(s,2.088,u,.014))+V((0,.018*j+.025*v,.05*v-.018*j)),planeUV(1),aim=(0,1,0))
    if DETAIL:
        for j in range(4):
            z=1.036+j*.045
            pipe('Floor cut • slot','Enamel',[(s*(.667+.011*i),.105-.006*i,z+.004*i) for i in range(6)],.0023,5)
block('Reference plane • sandwich','Carbon',(0,.056,.328),(.226,.022,3.57),.01)
block('Skid plank','Plank',(0,.039,.304),(.222,.011,3.49),.004)
for z in [-1.283,-.912,-.573,.011,.47,1.21,1.614,1.884]:
    for s in sides:
        disk('Plank • titanium puck','Titanium',(s*.063,.033,z),.023,1,n=16,sign=-1)
        disk('Skid • retention bolt','Graphite',(s*.063,.0328,z),.007,1,n=6,sign=-1)
section('05  •  Transmission, crash structure and exhaust')
block('Transmission case','Graphite',(0,.276,1.504),(.244,.356,.588),.046)
for i in range(6):
    block('Transmission • stiffener','Satin',(0,.281,1.48+i*.047),(.255,.359,.019),.007)
crash=[(1.612,.126,.14,.412),(1.828,.098,.149,.368),(2.084,.066,.18,.327),(2.216,.055,.209,.317)]
for s in sides:
    longitudinal('Rear impact box','Carbon',crash,12,lambda z,t:(s*sample(crash,z)[0],lerp(*sample(crash,z)[1:],t),z),planeUV(0),(s,0,0))
    for i in [1,2]:
        longitudinal('Rear impact box • cap','Carbon',crash,3,lambda z,t:(s*t*sample(crash,z)[0],sample(crash,z)[i],z),planeUV(1),(0,i-1.5,0))
block('Rain light • housing','Satin',(0,.257,2.215),(.116,.123,.027),.009)
for y in range(5):
    for x in range(3):
        block('Rain light • LED','Rain',((x-1)*.031,.219+y*.019,2.229),(.025,.013,.006),.002)
def exhaust(z,r,t):
    return (r*cos(t*tau),.429+.081*(z-1.39)+r*sin(t*tau),z)
for z0,z1,r,mat in [(1.36,1.63,.068,'Titanium'),(1.63,1.734,.067,'Inconel'),(1.734,1.808,.067,'Cobalt'),
                     (1.808,1.883,.067,'Titanium'),(1.883,1.92,.068,'Inconel'),(1.92,1.51,.062,'Duct')]:
    grid('Exhaust • heat tint',mat,steps(52,32,16),3,lambda u,v:exhaust(lerp(z0,z1,v),r,u),aim=(-1 if z1>z0 else 1,0,0))
for z in [1.64,1.806,1.92]:
    pipe('Exhaust • weld','Steel',[exhaust(z,.066,i/44) for i in range(44)],.0029,6,closed=True)
for s in sides:
    a=(s*.137,.343,1.456);b=(s*.085,.412,1.812)
    rod('Wastegate • bypass','Titanium',a,b,.021,steps(24,13,8))
    disk('Wastegate • throat','Shadow',(b[0],b[1],b[2]+.003),.018,2,n=16)
