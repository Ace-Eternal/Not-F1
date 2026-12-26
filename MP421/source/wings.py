# A swept mainplane, full-width flap and two high outer winglets. Heights
# change by about 135 mm from the centreline to the outer saddle.
def sponsorBoard(name,profile,s,x,w,uv,chamfer):
    obj=slab(name,'Markings',profile,s*x,w,uv=uv,chamfer=chamfer)
    obj.data.materials.append(mats['Silver'])
    for poly in obj.data.polygons:
        if poly.normal.x*s<.9:poly.material_index=1

section('06  •  W-section front wing')
def aero(name,point,upper='Silver',lower='Carbon',uv=None,span=64,chord=16,thickness=.017):
    m=steps(span,int(span*.66),max(10,int(span*.36)))
    n=steps(chord,max(7,chord*2//3),max(5,chord//3))
    def skin(u,v,f):
        # Rounded leading edge and fine trailing edge, with a finite cusp.
        v=(1-cos(v*pi))*.5
        h=thickness*(.008+.992*sqrt(v)*(1-v)*(2.52-.52*v))
        return V(point(u,v))+V((0,h*f,0))
    grid(name+' • upper',upper,m,n,lambda u,v:skin(u,v,.55),
         (lambda p,u,v:uv(p,u,(1-cos(v*pi))/2)) if uv else None,aim=(0,1,0))
    grid(name+' • pressure face',lower,m,n,lambda u,v:skin(u,v,-.45),aim=(0,-1,0))
    for u in (0,1):
        grid(name+' • closeout','Satin',n,1,lambda v,q:skin(u,v,q-.45),aim=((1 if u else -1),0,0))
part('front_wing.py')
W=SPAN
for s in sides:
    # Streamlined arch, radiused from the bottom flange to the nose.
    def pylon(u,v):
        x=.067+.077*sqrt(max(0,1-v*v))+.003*u
        z=-2.596+.075*u+.006*v
        root=plane(.5+x/(2*W),(z+2.683-.038*(x/W)**2)/(.331-.036*(x/W)**2))
        y=lerp(root.y+.006,.241+.023*u,v)
        return V((s*x,y,z))
    for delta in (-1,1):
        grid('Nose • pylon web','WingMirror' if delta>0 else 'Silver',steps(28,16,7),steps(36,24,11),
          lambda u,v:pylon(u,v)+V((s*delta*.0037,0,0)),aim=(s*delta,0,0))
    for u in (0,1):
        pipe('Nose support • radius','Silver',[pylon(u,sin(pi*i/64)) for i in range(33)],.0057,12)
    pipe('Nose support • flange','Steel',[pylon(i/20,0) for i in range(21)],.0102,12,flat=.43)
    for u in (.23,.73):
        p=pylon(u,.205)
        oval('Pylon • fastener seat','Satin',p+V((s*.0052,0,0)),(.003,.007,.009))
        rivet(p+V((s*.007,0,0)),0,s,.0059)
    make_fence(s)
    # Outboard spoon, polished trim and the separate upper dive plane.
    def shoe(u,v):
        x=W+.119*u-.017*v*u
        y=.166+.014*v+.011*sin(pi*u)+.019*v*v+.012*u-.014*sin(tau*u)
        return V((s*x,y,-2.65+.026*u+.354*v))
    aero('Front • outwash curl',shoe,'Nickel','Carbon',span=32,chord=25,thickness=.006)
    pipe('Endplate • lower bead','Silver',[shoe(i/30,0) for i in range(31)],.002,7)
    def fin(u,v):
        z=-2.64+.035*u+.172*v
        y=.284-.017*u+.003*sin(pi*v)+.012*v+.018*max(0.,1.-u/.234)**2
        x=lerp(wall(z,y)+.008,W+.13-.012*v,u)
        return V((s*x,y,z))
    solid_foil('Endplate • dive plane '+side(s),fin,'Silver','Nickel',s,34,32,.008)
    # A short triangular underwing strake in the throat of the tunnel.
    def fin_pt(x,v,h):return mainplane(x*s,v)+V((0,h,0))
    a,b,c,d=fin_pt(.423,.084,-.001),fin_pt(.472,.084,-.001),fin_pt(.451,.20,-.052),fin_pt(.449,.61,-.003)
    mesh('Mainplane • tapered strake','Carbon',[a,b,c,d],[(0,1,2),(0,2,3),(1,3,2),(0,3,1)],
         [(0,1),(1,1),(.56,0),(.52,.48)],False,flip=s<0)
section('07  •  Fixed rear wing and beam')
# The front and back of the upper wing carry separate correctly oriented
# artwork. All four spans terminate at the two slotted fences.
def rear(u,v,slot=False):
    x=(u-.5)*.992;k=(x/.496)**2
    return (x,.807+.024*k+.058*v+.041*v*v+( .088+.014*v if slot else 0),
              1.615+.011*k+.225*v+(.201-.015*v if slot else 0))
aero('Rear • mainplane',rear,'Signal','Signal',span=80,chord=24,thickness=.029)
pipe('Rear • carbon lip','Enamel',[rear(i/84,0) for i in range(85)],.010,10)
pipe('Rear • slit','Enamel',[V(rear(i/84,.70))+V((0,.018,-.008)) for i in range(85)],.009,10)
for s in sides:
    # The upper fences carry long vertical end trims in front view.
    rod('Rear • endplate flange','Enamel',(s*.49,.49,1.61),(s*.49,.871,1.609),.009,9)
    pipe('Rear • slot keeper','Silver',[(s*.339,.836,1.594),(s*.339,.918,1.74),(s*.339,1.015,1.914)],.0076,10)
    pipe('Rear • keeper gasket','Enamel',[(s*.346,.836,1.592),(s*.346,.918,1.739),(s*.346,1.015,1.913)],.0025,7)
for s in sides:
    grid('Rear • inside reinforcement','Carbon',32,18,lambda u,v:(s*.488,.509+.302*v,1.471+.51*u),planeUV(0),aim=(-s,0,0))
def rearFlap(u,v):
    x,y,z=rear(u,v,True)
    return V((x,y-.002,z-.063*v))
def bladeSkin(u,v,d):
    p=rearFlap(u,v)
    return p+V((0,d*(.003+.007*sin(pi*v)),d*(-.003-.008*sin(pi*v))))
for face,key in [(1,'Wing'),(-1,'WingBack')]:
    grid('Rear wing • '+key,'Markings',steps(96,54,28),steps(24,14,8),
        lambda u,v:bladeSkin(u,v,face),lambda p,u,v:tile(key,1-u if face>0 else u,v),aim=(0,face,-face))
for v in (0,1):
    grid('Rear • lip','Signal',48,3,lambda u,q:bladeSkin(u,v,2*q-1),aim=(0,v*2-1,0))
pipe('Rear • Gurney','Carbon',[rearFlap(i/72,1) for i in range(73)],.0046,8)
def beam(u,v):
    x=(u-.5)*.984
    return (x,.352+.041*v+.018*sin(abs(x)*10)-.011*cos(6*pi*u),1.762+.19*v+.018*cos(5*x))
aero('Rear • lower beam',beam,span=91,chord=20,thickness=.029)
aero('Rear • cascade',lambda u,v:((u-.5)*.838,.499+.041*(2*u-1)**2+.028*v,1.323+.118*v),'Silver','Silver',span=64,chord=14,thickness=.014)
for s in sides:
    # Three horizontal vents open at the leading edge, terminating in round ends.
    prof=[(1.425,.998),(1.44,1.022),(1.716,1.022),(1.741,1.01),(1.787,.984),(1.813,.976),
         (2.026,.976),(2.03,.966),(2.03,.368),(2.014,.354),(1.712,.354),(1.701,.452),
         (1.664,.568),(1.598,.65),(1.523,.696),(1.446,.732),(1.421,.765)]
    for j in range(3):
        y=.885+.046*j
        prof.extend([(1.421,y),(1.586,y+.008),(1.608,y+.017),(1.586,y+.019),(1.421,y+.016)])
    sponsorBoard('Rear • endplate '+side(s),prof,s,.497,.009,uv=panel('Rear'+side(s),s,1.42,2.03,.354,1.022),chamfer=.0018)
    for z,y in [(1.527,.825),(1.825,.94),(1.963,.931),(1.909,.427),(1.811,.404)]:
        rivet((s*.502,y,z),0,s,.0058)
    rod('Fence • trailing edge','Signal',(s*.497,.368,2.03),(s*.497,.974,2.03),.0038,7)
    for x in (.362,.456):
        rod('Rear • slot bridge','Graphite',(s*x,.86,1.79),(s*x,.94,1.907),.005,7,flat=.43,ref=(1,0,0))
    rod('Beam • mounting stay','Carbon',(s*.068,.311,1.761),(s*.385,.387,1.89),.021,9,flat=.34)
# Endplate and flap meet the beam at y=.354. Scale only the upper span to
# the 2006 0.8 m height above the reference plane, leaving the beam intact.
for obj in current.objects:
    if obj.type!='MESH' or obj.name.startswith(('Rear • lower','Rear • cascade','Beam •')):continue
    for vert in obj.data.vertices:
        vert.co.z=.354+(vert.co.z-.354)*.761
