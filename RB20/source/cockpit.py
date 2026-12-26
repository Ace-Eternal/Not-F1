# RB20 12 | Halo fairings, head protection, wing mirrors and cockpit hardware.
def wrapped_glove(grip,detail,s):
    """Round each finger around its own moving frame, keeping the cloth
    continuous through a bend and on the return under the thumb."""
    import numpy as np
    pts,faces,paths=grip.sculpt(detail)
    layout,back=grip.pattern(detail)
    tex=grip.unwrap(detail,s).copy()
    if s<0:tex=tex[:,::-1]
    free=~back
    for k,line in enumerate(paths):
        # Match each cut to its own arc in the shared handmade pattern.
        delta=np.diff(line,axis=0)
        lengths=np.linalg.norm(delta,axis=1)
        scale=9.1 if k==4 else 7.5*147/lengths.sum()
        start=1276 if k==4 else 46
        arc,angle,_=grip.rolled(pts,line,[-1,0,0] if k==4 else [0,1,0])
        chart=free&(np.abs(layout[:,:,0]-(start+arc[faces]*scale))<.0001).all(axis=1)
        theta=angle[faces]
        seam=(np.ptp(theta,axis=1)>np.pi)[:,None]
        theta=np.where(seam&(theta<0),theta+2*np.pi,theta)
        chart&=(np.abs(layout[:,:,1]-(1422-101*np.minimum(3.47,theta)))<.0001).all(axis=1)
        free&=~chart
        vertices=faces[chart]
        # The nearest point on a segment stops at its endpoint. Extend
        # across the knuckle on the bisector so no rows of fabric pile up.
        knots=np.r_[0.,lengths.cumsum()]
        tangent=grip.unit(delta)
        tangent=grip.unit(np.vstack((tangent[0],tangent[:-1]+tangent[1:],tangent[-1])))
        knot=np.argmin(np.abs(arc[:,None]-knots[None,:]),axis=1)
        gap=((pts-line[knot])*tangent[knot]).sum(axis=1)
        distance=np.where(np.abs(arc-knots[knot])<1e-7,arc+gap,arc)
        # Ease the return into unprinted suede, leaving the patches and
        # embroidery on the back of the glove at the artwork's exact scale.
        x=start+distance[vertices]*scale
        limit=1268 if k==4 else 4
        w=96 if k==4 else 159
        mask=x<limit+w
        x[mask]=limit+w*w/(2*w+limit-x[mask])
        theta=theta[chart]
        high=theta>3.18
        theta[high]=3.49-.31**2/(theta[high]-2.87)
        tex[chart,:,0]=x/2048
        tex[chart,:,1]=1-(1422-theta*101)/2048
    return np.ascontiguousarray(tex[:,::-1] if s<0 else tex,dtype=np.float32)

section('12  •  Halo and mirrors')
# Join both halves before parallel transport so there is no radial seam
# in the driver's most conspicuous reflection at the centre of the hoop.
cage_half=[(.189,.676,-.323),(.207,.756,-.397),(.219,.805,-.565),
           (.207,.832,-.733),(.166,.855,-.832),(.084,.859,-.882),(0,.859,-.896)]
cage=path(cage_half+[(-x,y,z) for x,y,z in cage_half[-2::-1]],steps(11,8,3))
radius=[.023+.02*ease(1-min(i,len(cage)-1-i)/(len(cage)*.21)) for i in range(len(cage))]
pipe('Halo • titanium crown','Navy',cage,radius,steps(32,24,10),flat=.91)
pipe('Halo • anti-glare liner','Carbon',[p-V((0,.016,0)) for p in cage],.0201,steps(22,16,7),flat=.62)
for s in sides:
    tag=side(s)
    # Sculpted mounting fairing around the rear foot of the hoop.
    # The heel flares into the shoulder of the survival cell. Both ends
    # roll inwards, following the coaxial collar around the titanium hoop.
    heel=[(-.573,.211,.605,.208,.635),(-.543,.264,.604,.202,.742),
          (-.481,.292,.609,.203,.776),(-.418,.296,.617,.210,.768),
          (-.356,.294,.623,.202,.753),(-.293,.279,.638,.19,.736),
          (-.246,.254,.648,.168,.724),(-.208,.222,.658,.14,.692)]
    def foot(z,v):
        a,y,b,h=sample(heel,z)
        t=1-(1-v)**1.24
        return (s*(lerp(a,b,t)+.018*sin(t*pi)-.014*sin(2*t*pi)),lerp(y,h,t),z)
    longitudinal('ROKT • rear halo mounting '+tag,'Markings',heel,steps(18,12,6),foot,
                 panel('Inter',s,-.674,-.194,.6,.782),(s,.5,0))
    def heelTop(z,v):
        x,y,_=foot(z,1)
        return lerp(x,s*.151,v),y+.01*sin(v*pi)-.025*v**2,z
    longitudinal('Halo • heel cap','Navy',heel,steps(10,6,3),heelTop,None,(0,1,0))
    longitudinal('Halo • inner return','Leather',heel,4,
                 lambda z,v:V(heelTop(z,1)).lerp(V((s*.174,.585,z)),v),None,(-s,0,0))
    for end in [heel[0][0],heel[-1][0]]:
        grid('Halo • heel wrap','Navy',6,4,lambda u,v:V(foot(end,v)).lerp(V((s*.151,.611+.020*v,end)),u),aim=(0,0,1 if end>-.4 else -1))
    pipe('Foot • lower rolled edge','Navy',[foot(-.548+.307*i/30,.123) for i in range(31)],.004,7)
    if DETAIL:
        rail=path([(s*.227,.805,-.514),(s*.239,.839,-.661),(s*.213,.857,-.772),(s*.169,.875,-.845),(s*.091,.88,-.898),(s*.01,.881,-.908)])
        pipe('Halo • upper aerofoil','Navy',rail,.012,10,flat=.22)
        pipe('Halo • second aerofoil','Graphite',[p+V((s*.003,-.007,-.001)) for p in rail],.008,9,flat=.216)
        for k in [1,7,13,19]:
            if k<len(rail):
                p=rail[k]
                rod('Halo • aerofoil bridge','Navy',p,p+V((-.013*s,-.023,.008)),.0023,6)
    # Small lettering follows the tube on both sides of the cockpit.
    def haloPrint(u,v):
        t=2.25+1.27*(u if s>0 else 1-u)
        pt=cat(cage_half,t)
        a=(v-.5)*1.32
        return (s*(pt.x+.0249*cos(a)),pt.y+.0225*sin(a),pt.z-.008*cos(a))
    grid('Sui • crown label','Markings',16,6,haloPrint,lambda p,u,v:tile('Sui',u,v),aim=(s,0,-.3))
    # Aerodynamic mirrors and metalised glass; a planar texture is bound in-game.
    cx=s*.589
    rail=[(s*.221,.548,-.818),(s*.286,.595,-.834),(s*.316,.622,-.847),(s*.422,.649,-.868),(s*.594,.65,-.872)]
    oval('Mirror • nacelle','Navy',(s*.255,.571,-.825),(.022,.015,.034),steps(20,14,8))
    pipe('Mirror • hinge','Navy',path(rail),.024,steps(16,10,6),flat=.31)
    pipe('Mirror • brace','Satin',path([(s*.581,.656,-.862),(s*.579,.625,-.765),(s*.553,.579,-.648)]),.0094,10)
    rot=Matrix.Rotation(-s*.174,3,'Y')
    block('Mirror • carbon back','Carbon',(cx,.677,-.872),(.193,.059,.08),.019,rot)
    block('Mirror • upper shell','Navy',(cx,.688,-.881),(.196,.047,.082),.016,rot)
    block('Mirror • underside','Carbon',(cx,.668,-.892),(.188,.03,.059),.013,rot)
    block('Mirror • seal','Rubber',(cx-s*.005,.677,-.842),(.183,.057,.017),.008,rot)
    def mirror(u,v):
        a=2*u-1;b=2*v-1
        return V((cx-s*.006,.677,-.831))+rot@V((.084*a*(1-.039*b**6),.024*b*(1-.14*a**8),.003-.003*a*a-.002*b*b))
    group('Mirror'+tag,under='Chassis')
    with attach('Mirror'+tag):
        grid('Convex mirror '+tag,'Glass',steps(18,12,6),steps(9,6,4),mirror,lambda p,u,v:(u,v),aim=(0,0,1))
    grid('Mirror • sponsor','Markings',4,2,
         lambda u,v:V((cx,.712,-.883))+rot@V(((.5-u)*.149,0,(v-.5)*.047)),
         lambda p,u,v:tile('Mirror',u,v),aim=(0,1,0))
    grid('Mirror • Rauch roundel','Markings',6,4,
         lambda u,v:V((cx,.689,-.9222))+rot@V(((.5-u)*.132,(v-.5)*.029,0)),
         lambda p,u,v:tile('Mirror',u,v),aim=(0,0,-1))
    if DETAIL:
        oval('Mirror • lower fairing','Navy',(s*.554,.604,-.672),(.019,.014,.035),16)
        rod('Mirror • pivot pin','Graphite',(s*.571,.642,-.877),(s*.571,.665,-.877),.008,10)
        # Separate lettering on the cockpit shoulders.
        grid('Cockpit • inboard Mobil '+tag,'Markings',10,5,
             lambda u,v:(s*(.248+.038*v),.626+.014*u,-.879+.172*u),lambda p,u,v:tile('Sill',u if s<0 else 1-u,v),aim=(0,1,0))
        grid('Halo • safety legend '+tag,'Markings',16,5,
             lambda u,v:(s*(.063+.087*u),.879+.003*cos(pi*v),-.903+.051*u+.028*v),
             lambda p,u,v:tile('HaloWord',u if s<0 else 1-u,v),aim=(0,1,-.4))
        grid('Halo • centre shield','Markings',10,6,
             lambda u,v:(s*.038*u,.882-.005*u**2,-.929+.038*v+.004*u),
             lambda p,u,v:tile('PitTag',.5-s*.499*u,v),aim=(0,1,-.36))
# The pylon blends into a narrow shoe on the scuttle. A shallow hollow
# either side leaves an edge-on section in the driver's binocular field.
mast=[(.612,-1.078,.032,.064),(.627,-1.078,.025,.058),
      (.631,-1.079,.020,.055),(.637,-1.08,.016,.047),
      (.655,-1.081,.011,.033),(.684,-1.077,.0087,.024),
      (.741,-1.039,.0084,.025),(.796,-.987,.0087,.026),
      (.823,-.965,.01,.028),(.841,-.939,.016,.035),
      (.852,-.919,.024,.035),(.861,-.917,.029,.031)]
def fairing(u,v,pad=0):
    f=v*(len(mast)-1)
    i=min(len(mast)-2,int(f))
    y=lerp(mast[i][0],mast[i+1][0],f-i)
    z,w,r=sample(mast,y);a=u*tau
    return (cos(a)*(w+pad)*(1.-.243*sin(a)),y,z+(r+pad)*sin(a))
grid('Halo • forward mounting','Navy',steps(42,28,12),steps(64,44,18),fairing,aim=(-1,0,0))
if DETAIL:
    # A dark, non-reflective return toward the steering wheel.
    grid('Halo • matte trailing edge','Carbon',steps(10,6,3),steps(34,22,9),
        lambda u,v:fairing(.25+(u-.5)*.32*sin(v*pi)**.34,.334+.57*v,.00048),
        lambda p,u,v:(u*.38,v*2.8),aim=(0,-.22,1))
    for sideSign in sides:
        pipe('Pylon • mounting seam','Graphite',
             [fairing(.25+sideSign*j/68,.116,.0002) for j in range(35)],.00061,5)
        # Slotted outlet and pressure pick-ups on the shoulders of the nose.
        z=-1.472
        x=sideSign*.053
        y=fore(sideSign,z,asin((abs(x)/cross(z)[0])**(1/cross(z)[3])))[1]
        block('Scuttle • ram inlet','Enamel',(x,y+.001,z),(.0113,.0058,.018),.002)
        rod('Scuttle • upper lip','Navy',(x-.0068,y+.004,z+.007),(x+.0068,y+.004,z+.007),.00146,7)
        # Carbon instrument shield inside the windbreak.
        vane=[(-.992,.614),(-.992,.629),(-.976,.642),(-.959,.644),(-.954,.626),(-.962,.593)]
        grid('Scuttle • carbon shield','Carbon',steps(36,20,10),10,
            lambda u,v:(sideSign*(.007+.138*u),
                cat(vane,v*5).y+.008*sin(pi*u)-.021*ease((u-.84)/.16),
                cat(vane,v*5).x-.021*(u-.58)**2),
            lambda p,u,v:(u*1.89,v*1.23),aim=(0,1,.5))
        for i in range(3):
            z=-.967
            x=(.019+.042*i)*sideSign
            block('Scuttle • deflector','Graphite' if i==0 else 'Satin',
                  (x,.646+.004*(i==1),z),(.041,.007,.017),.002,
                  Matrix.Rotation(-sideSign*.24,3,'Z'))
        disk('Instrument shield • captive screw','Titanium',(sideSign*.119,.645,-.965),.00297,axis=1,n=8)
oval('Halo central fairing','Navy',(0,.861,-.932),(.052,.02,.058),steps(32,22,14))
grid('Halo • TAG Heuer','Markings',12,9,lambda u,v:((.5-u)*.057,.862+.021*sqrt(1-((.5-u)*.057/.052)**2-((-.033+v*.048)/.058)**2),-.965+v*.048),
     lambda p,u,v:tile('TAG',u,v),aim=(0,1,-.35))
section('13  •  Cockpit • tub, padding and harness')
block('Seat • lower','Leather',(0,.168,-.644),(.331,.063,.538),.029)
block('Seat • back','Carbon',(0,.445,-.355),(.286,.387,.054),.021,Matrix.Rotation(.316,3,'X'))
oval('Cervical cushion','Leather',(0,.654,-.351),(.182,.065,.068),steps(30,18,10))
for s in sides:
    rail=[(s*.220,.616,-.797),(s*.232,.626,-.696),(s*.223,.631,-.52),(s*.174,.688,-.394),(s*.068,.695,-.358)]
    pipe('Head surround • leather','Microfibre',path(rail),.026,steps(28,21,8),flat=1.45,uv=lambda p,u,v:(u*3.7,v*1.3))
    if DETAIL:
        for j in range(2):
            pipe('Side bolster • stitched return','Graphite',[p+V((-s*(.016+j*.003),.035-.003*j,.001)) for p in path(rail)],.00083,6)
        for i in range(36):
            t=i/36*3.1
            rod('Side bolster • stitch','Graphite',cat(rail,t)+V((-s*.012,.039,0)),cat(rail,t+.045)+V((-s*.012,.039,0)),.00087,4)
        block('Cockpit • carbon cover','Carbon',(s*.237,.597,-.761),(.048,.034,.272),.012)
        for z in [-.858,-.796,-.702]:
            rod('Cockpit • captive stud','Graphite',(s*.236,.614,z),(s*.236,.618,z),.007,10)
            disk('Cockpit • Allen key','Enamel',(s*.236,.6184,z),.0034,axis=1,n=6)
    oval('Head surround • front cushion','Leather',rail[0],(.026,.037,.029),steps(24,16,8))
    pipe('Head surround • seam','Satin',[p+V((0,.036,0)) for p in path(rail)],.0017,6)
    block('Seat • bolster','Leather',(s*.143,.225,-.606),(.044,.099,.351),.016)
    shoulder=path([(s*.071,.639,-.403),(s*.057,.601,-.482),(s*.042,.504,-.576),(s*.026,.387,-.594),(s*.017,.321,-.624)])
    pipe('Shoulder belt','Satin',shoulder,.026,steps(14,9,6),flat=.12,ref=(0,1,0))
    for j in sides:
        pipe('Harness • stitching','White',[p+V((j*.021,.003,.003)) for p in shoulder],.00091,5)
    block('Harness • latch','Aluminium',(s*.042,.51,-.579),(.05,.026,.014),.004)
    rod('Lap belt','Enamel',(s*.131,.294,-.652),(s*.021,.322,-.647),.026,10,flat=.16)
    for i in range(4):
        block('Cockpit switch','Satin',(s*.202,.49,-.88+.037*i),(.014,.036,.028),.004)
        oval('Safety toggle','Ruby' if i==0 else 'Steel',(s*.194,.494,-.883+.037*i),(.006,.006,.008),10)
disk('Harness buckle','Steel',(0,.323,-.647),.036,axis=1)
disk('Quick release','Ruby',(0,.332,-.647),.029,axis=1)
rod('Steering shaft','Graphite',(0,.528,-1.086),(0,.574,-.889),.026,16)
rod('Quick release • spline','Titanium',(0,.564,-.929),(0,.575,-.879),.038,16)
# Wheel centre just below the cockpit rim. The screen remains in the wheel frame.
section('14  •  Steering wheel and displays')
WC=V((0,.573,-.855))
group('Rack',WC,'Chassis')
group('LCD',WC,'Rack')
def xy(x,y,d=0):return WC+V((x,y,d))
with attach('Rack'):
    shape=[(-.125,.064),(-.094,.081),(-.065,.086),(.065,.086),(.094,.081),(.125,.058),(.129,.029),
           (.108,.009),(.102,-.034),(.112,-.067),(.081,-.084),(.045,-.089),(-.045,-.089),(-.081,-.084),(-.112,-.067),(-.102,-.034),(-.108,.009),(-.129,.029)]
    slab('Multifunction wheel • chassis','Carbon',[(x,y+WC.y) for x,y in shape],WC.z,.028,2,chamfer=.005)
    block('Dash • bezel','Satin',xy(0,.025,.015),(.139,.079,.014),.006)
    with attach('LCD'):
        quad('Dash • steering display','Markings',xy(-.062,.058-.064,.023),xy(.062,-.006,.023),xy(.062,.058,.023),xy(-.062,.058,.023),lambda p,u,v:tile('LCD',u,v))
    for i in range(15):
        group('Rev%02d'%i,WC,'Rack')
        with attach('Rev%02d'%i):
            oval('Shift LED','Teal' if i<5 else 'Rain' if i<10 else 'Blue',xy((i-7)*.0085,.074,.017),(.0031,.0031,.0026),steps(10,8,6))
    for j,kind in enumerate(['Mode','Menu','SOC']):
        x=(j-1)*.05;y=-.047-.012*(j==1)
        c=xy(x,y,.016)
        disk(kind+' • range','Markings',c,.0233,axis=2,uv=lambda p,u,v:tile(kind,.5+(p[0]-x)/.047,.5+(p[1]-c.y)/.047))
        rod(kind+' • selector',('Teal','Ruby','Amber')[j],c,xy(x,y,.032),.0108,14)
        block(kind+' • index','White',xy(x,y+.004,.032),(.002,.011,.0015))
        if FINE:
            for i in range(14):
                a=tau*i/14
                rod('Rotary • knurl',('Teal','Ruby','Amber')[j],xy(x+.0107*cos(a),y+.0107*sin(a),.021),xy(x+.0107*cos(a),y+.0107*sin(a),.031),.00082,5)
    for s in sides:
        rail=[xy(s*x,y,d) for x,y,d in [(.102,.067,0),(.136,.053,.002),(.147,.018,.01),(.142,-.045,.011),(.12,-.066,.004),(.092,-.061,.002)]]
        pipe('Wheel • grip','Microfibre',path(rail),.017,steps(16,10,6),flat=1.02,uv=lambda p,u,v:(u*1.78,v))
        for j in range(2):
            key='Paddle'+side(s) if not j else 'Rack'
            if not j:group(key,xy(s*.081,.026,-.031),'Rack')
            with attach(key):
                block('Gear paddle' if not j else 'Clutch paddle','Carbon',xy(s*.106,.023-.07*j,-.04),(.073,.022,.008),.003,Matrix.Rotation(s*.127,3,'Y'))
            rod('Paddle hinge','Steel',xy(s*.081,.026-.069*j,-.039),xy(s*.081,.028-.069*j,-.009),.0045,8)
        for i,(dx,y) in enumerate([(.086,.057),(.085,.031),(.085,.005),(.086,-.021),(.081,-.048),(.105,.046)]):
            x=s*dx;k=i+(6 if s>0 else 0)
            c=xy(x,y,.026)
            # Keep DRS on the inboard thumb reach. Model the crown and the
            # fixed bezel separately so the driver can actually depress it.
            push=k==11
            key={6:11,11:6}.get(k,k)
            rod('Control bezel','Satin',xy(x,y,.014),xy(x,y,.0227) if push else c,.0096,16)
            if push:
                group('DRSButton',c,'Rack')
            with attach('DRSButton' if push else 'Rack'):
                if push:rod('Control • DRS crown','Blue',xy(x,y,.020),c,.00831,20)
                disk('Control '+str(k),'Markings',c+V((0,0,.0002)),.0082,axis=2,
                     uv=lambda p,u,v:tile('Key'+str(key),.5+(p.x-x)/.0164,.5+(p.y-c.y)/.0164),n=steps(20,12,8))
        if DETAIL:
            for i in range(3):
                c=xy(s*.111,.017-i*.017,.017)
                rod('Thumbwheel','Graphite',c,c+V((s*.015,0,0)),.0065,12)
                for j in range(3):
                    rod('Thumbwheel ridge','Satin',c+V((s*.004*j,0,0)),c+V((s*(.004*j+.001),0,0)),.0074,10)
            for y in [-.072,.071]:
                disk('Countersunk screw','Aluminium',xy(s*.072,y,.015),.0024,2,n=6)
    quad('Serial plate','Markings',xy(-.026,-.024,.015),xy(.026,-.024,.015),xy(.026,-.011,.015),xy(-.026,-.011,.015),lambda p,u,v:tile('Plaque',u,v))

# RB20 15 | Optional fictional driver. Kept in its own collection for launch photos.
section('15  •  Driver  |  optional')
group('Pilot',under='Chassis')
group('SuitTorso',under='Pilot')
group('Helmet',(0,.743,-.536),'Pilot')
group('Gloves',WC,'Rack')
with attach('SuitTorso'):
    # Reclined shoulders, HANS collar, shoulder harness and belt tabs.
    oval('Suit • torso','Nomex',(0,.419,-.533),(.135,.216,.098),steps(28,18,9),Matrix.Rotation(.57,3,'X'))
    oval('Neck seal','Leather',(0,.64,-.497),(.084,.088,.081),steps(18,12,8))
    for s in sides:
        oval('HANS • collar','Carbon',(s*.097,.613,-.485),(.037,.033,.103),steps(18,12,8))
        pipe('Harness • webbing','Enamel',path([(s*.071,.643,-.403),(s*.055,.606,-.48),(s*.041,.55,-.552),(s*.035,.456,-.574),(s*.017,.324,-.621)]),.024,flat=.17)
        # Shoulder, elbow and cuff. The local frame of each forearm
        # follows the same two-link mechanism in Blender and the game.
        group('Sleeve'+side(s),under='Pilot')
        def dressed(pts,tag,v0,v1,nu,nv,owner,wrinkles=True):
            # Each cross-section supplies centre, two radii and the outward
            # dorsal direction. UVs cross the back of the hand exactly once.
            def point(t,angle,pad=0):
                k=t*(len(pts)-1)
                j=min(len(pts)-2,int(k));p=k-j
                x,y,z=cat([a[:3] for a in pts],k)
                w,r,angleBack=cat([a[3:] for a in pts],k)
                ca,sa=cos(angle),sin(angle)
                a=lerp(v0,v1,t)
                crease=(exp(-((a-.305)*14)**2)+.52*exp(-((a-.676)*24)**2))*(
                         .0022*sin(a*197+2*sa)+.0019*sin(a*94-2.6*sa+ca))
                # Compressed fabric bunches near the wrist, with smaller folds
                # across the base of each finger. The seams follow the cloth.
                crease+=.00152*sin(a*117-2*sa+2*ca)*exp(-((a-.581)*20)**2)
                crease+=.00102*sin(a*179+4*sa+1.2*ca)*exp(-((a-.427)*18)**2)
                cord=.0009*cos(6*angle+t*1.7)*sin(pi*t)
                cord+=.00127*exp(-((sa*s-.49)*2.7)**2)*cos(t*22.2-2.1*sa*s)*sin(pi*t)
                cord+=.00072*cos(12*angle-1.7*t+1.2*sa)*sin(pi*t)
                bulge=crease+.0011*sin(angle*3-9*a)*sin(pi*t) if wrinkles else cord
                depth=(r+pad+bulge)*ca
                return V((s*x+(w+pad+bulge)*sa,y+cos(angleBack)*depth,z+sin(angleBack)*depth))
            def weave(p,u,v):return ((u+(0 if s<0 else 1))*.5,lerp(v0,v1,v))
            with attach(owner):
                grid(tag,'Nomex1',nu,nv,lambda u,v:point(v,(u-.5)*tau),weave,aim=(0,.73,.68))
            return point
        # Inclined shoulders, bent elbow, then the forearm. The final rings
        # overlap the glove binding, which turns rigidly with the steering rim.
        sleeveSpec=[(.122,.557,-.409,.061,.053,2.21),
                    (.138,.527,-.468,.061,.056,2.16),
                    (.146,.457,-.507,.056,.052,2.32),
                    (.15,.404,-.548,.052,.046,1.9),
                    (.152,.376,-.585,.052,.048,.25),
                    (.152,.382,-.620,.051,.046,.38),
                    (.15,.406,-.644,.053,.047,.694),
                    (.148,.437,-.671,.052,.047,.799),
                    (.146,.456,-.693,.048,.045,.785)]
        dressed(sleeveSpec,'Driver • Nomex suit and elbow',0,.323,
                steps(38,24,12),steps(59,37,17),'Sleeve'+side(s))
        gloveSpec=[(.147,.439,-.676,.054,.049,.794),
                   (.146,.445,-.682,.055,.05,.784),
                   (.146,.452,-.690,.055,.049,.78),
                   (.145,.465,-.702,.054,.048,.773),
                   (.145,.482,-.721,.052,.044,.738),
                   (.144,.501,-.740,.049,.042,.724),
                   (.143,.517,-.759,.045,.0375,.697),
                   (.143,.533,-.777,.040,.035,.629),
                   (.143,.539,-.786,.0415,.0358,.595),
                   (.143,.542,-.793,.041,.034,.55),
                   (.143,.545,-.799,.037,.032,.532)]
        cuff=dressed(gloveSpec,'Driver • flared gauntlet and wrist print',.3,.713,
                     steps(44,31,14),steps(58,43,15),'Sleeve'+side(s))
        with attach('Sleeve'+side(s)):
            for t,mat,r in [(.007,'Satin',.0028),(.042,'Teal',.0017),(.89,'Leather',.0024),(.986,'Satin',.0018)]:
                pipe('Glove • rolled binding',mat,[cuff(t,i*tau/steps(42,28,14),.0004) for i in range(steps(42,28,14))],
                     r,steps(8,6,4),closed=True)
            if DETAIL:
                for k in (-1,1):
                    pipe('Glove • overlock seam','White',[cuff(t/24,k*1.065,.0004) for t in range(1,22)],.00092,5)
        group('Index'+side(s),xy(s*.156,.028,.007),'Gloves')
        group('Thumb'+side(s),xy(s*.131,-.003,.043),'Gloves')
        group('Hand'+side(s),WC,'Gloves')
        with attach('Hand'+side(s)):
            import importlib.util
            if s<0:
                glove_spec=importlib.util.spec_from_file_location('grip',ROOT.parent/'W11/source/glove.py')
                grip=importlib.util.module_from_spec(glove_spec)
                glove_spec.loader.exec_module(grip)
            points,quads,_=grip.sculpt(LOD)
            xyzn=[xy(s*x*.001,y*.001,z*.001) for x,y,z in points]
            glove=mesh('Racing glove '+side(s),'Glove1',xyzn,quads.tolist(),None,True,s<0)
            layer=glove.data.uv_layers.new(name='Grip')
            layer.uv.foreach_set('vector',wrapped_glove(grip,LOD,s).ravel())
# With the hips reclined the knees rise just behind the bottom of the rim.
# Keep the foot hinges independent from the sternum mesh hidden at eye level.
for s in sides:
    keys=[(.058,.254,-.551,.056,.057),(.058,.252,-.64,.056,.052),
          (.060,.266,-.719,.057,.059),(.062,.286,-.795,.059,.058),
          (.063,.311,-.884,.06,.058),(.065,.369,-.954,.057,.057),
          (.066,.403,-1.012,.052,.052),(.064,.403,-1.064,.047,.048),
          (.062,.372,-1.187,.049,.051),(.062,.352,-1.3,.04,.041),
          (.061,.347,-1.367,.031,.031)]
    def leg(t,a,add=0):
        j=t*(len(keys)-1)
        x,y,z=cat([k[:3] for k in keys],j)
        w,h,_=cat([(*k[3:],0) for k in keys],j)
        fold=.0024*sin(t*128+sin(a*3)*1.4)*exp(-((t-.399)*7)**2)+.0013*sin(t*93+sin(4*a)*2.5)
        return V((s*(x+(w+fold+add)*sin(a)),y+(h+fold+add)*cos(a),z))
    with attach('Pilot'):
        grid('Suit • quilted knee and shin','Nomex1',steps(35,23,10),steps(63,48,12),
            lambda u,t:leg(t,(u-.5)*tau),lambda p,u,t:((u+(0 if s<0 else 1))*.5,.015+t*.252),aim=(0,1,0))
        for a,material,width in [(1.03,'Graphite',.0059),(1.19,'Teal',.0023),(-.93,'Satin',.0017)]:
            pipe('Suit • trouser braid',material,[leg(i/39,a,.001) for i in range(40)],width,steps(8,6,4))
        if DETAIL:
            for j in range(7):
                pipe('Suit • kneecap pleats','Nomex',[leg(.421+.023*j+.016*cos(a/10),a/10,.0005) for a in range(-9,10)],.0019,6)
    ankle='Ankle'+side(s)
    group(ankle,(s*.061,.347,-1.367),'Pilot')
    with attach(ankle):
        oval('Boot • toe box','Leather',(s*.061,.371,-1.399),(.043,.079,.066),steps(23,15,8))
        oval('Boot • grip sole','Satin',(s*.061,.383,-1.45),(.043,.086,.019),steps(18,13,7))
        oval('Boot • padded cuff','Nomex',(s*.061,.347,-1.358),(.043,.039,.028),steps(18,13,7))
    hinge=V((s*.061,.305,-1.492))
    pedal='Pedal'+side(s)
    group(pedal,hinge,'Chassis')
    with attach(pedal):
        block('Pedal • tread','Aluminium',(s*.061,.404,-1.473),(.081,.124,.012),.004)
        rod('Pedal • lever','Titanium',hinge,(s*.061,.412,-1.481),.009)
        if DETAIL:
            for k in range(10):
                block('Pedal • grip','Rubber',(s*.061,.357+k*.0106,-1.4658),(.068,.0038,.0026),.00082)
    if DETAIL:
        with attach('Chassis'):
            rod('Pedal • pivot pin','Titanium',hinge+V((-.023,0,0)),hinge+V((.023,0,0)),.0068)
            for v in [-1,1]:
                block('Pedal • clevis','Aluminium',hinge+V((v*.014,-.009,0)),(.0047,.035,.018),.0026)
            block('Footwell • heel stop','Rubber',(s*.061,.284,-1.378),(.103,.012,.165),.004)

# Chin bar clearance above the rotating wheel.
groups['Helmet'].location+=V(convert((0,.006,.019)))
with attach('Helmet'):
    shell=[(.605,.071,.114,-.555),(.622,.105,.139,-.556),(.665,.117,.151,-.553),
           (.722,.122,.147,-.544),(.762,.121,.139,-.536),(.797,.115,.131,-.533),
           (.836,.091,.106,-.532),(.858,.052,.06,-.53),(.867,.002,.002,-.53)]
    def helmet(a,y,offset=0):
        x,z,cz=sample(shell,y)
        return ((x+offset)*sin(a),y,cz-(z+offset)*cos(a))
    for lo,hi,mat in [(.605,.622,'Leather'),(.622,.647,'Violet'),(.647,.657,'Teal'),(.657,.804,'White'),(.804,.851,'Violet'),(.851,.867,'White')]:
        grid('Helmet • shell',mat,steps(56,32,16),max(2,round((hi-lo)*steps(153,99,47))),lambda u,v:helmet(u*tau,lerp(lo,hi,v)),aim=(0,0,1))
    grid('Helmet crown','Violet',steps(40,20,10),6,lambda u,v:helmet(u*tau,.857+.009*v,.001),aim=(0,1,0))
    def shieldPoint(u,v,d):
        a=lerp(-1.41,1.41,u)
        return helmet(a,lerp(.693+.047*(a/1.41)**4,.797-.011*(a/1.41)**2,v),d)
    grid('Visor rubber','Enamel',steps(38,22,10),8,lambda u,v:shieldPoint(u,v,.004),aim=(0,0,-1))
    grid('Visor • iridium','Visor',steps(40,24,12),10,lambda u,v:shieldPoint(.016+.968*u,.055+.93*v,.005),aim=(0,0,-1))
    grid('Visor band','Markings',steps(30,18,10),4,lambda u,v:shieldPoint(.157+.686*u,.714+.285*v,.006),
         lambda p,u,v:tile('Visor',1-u,v),aim=(0,0,-1))
    for s in sides:
        oval('Visor pivot','Graphite',(s*.123,.754,-.568),(.008,.019,.019),steps(18,12,6))
        disk('Pivot screw','Aluminium',(s*.132,.754,-.568),.006,axis=0,n=8,sign=s)
        for j in range(3):
            pts=[helmet(s*(1.31+t*.015),.655+.031*j+.043*sin(t*pi/114),.002) for t in range(120)]
            pipe('Helmet • side ribbon',['Violet','Teal','Enamel'][j],pts[::steps(2,4,9)],.009,steps(6,5,4),flat=.82)
        for j in range(3):
            oval('Helmet chin vent','Enamel',helmet(s*(.15+j*.115),.676,.002),(.005,.008,.004),10)
    grid('Helmet • spoiler','Enamel',12,4,lambda u,v:((u-.5)*.193,.766+.022*v,.028*sin(u*pi)-.438+.017*v),aim=(0,1,0))
section('12  •  Halo and mirrors')
for s in sides:
    def raceSocial(u,v):
        pt=cat(cage_half,1.44+.83*(u if s>0 else 1-u))
        a=(v-.5)*.704
        return (s*(pt.x+.0254*cos(a)),pt.y+.022*sin(a),pt.z-.002)
    grid('Halo • team handle','Markings',18,6,raceSocial,lambda p,u,v:tile('Social',u,v),aim=(s,0,0))
    # Fasteners along the upper sidepod seam.
    for z in [-.667,-.549,-.346,-.282,-.108,.117,.278,.409]:
        a=V(pod(s,z,.317))
        rod('Skin • panel screw','Titanium',a,a+V((s*.0016,.0017,0)),.0035,9)
        if FINE:rod('Skin • torx socket','Satin',a+V((s*.0016,.0017,0)),a+V((s*.0019,.002,0)),.0015,6)
    pipe('Sidepod • character line','Navy',[pod(s,lerp(-.756,.992,i/78),.312) for i in range(79)],.0011,5)
    # Wing mirrors rest on a pair of hollow aerofoil section brackets.
    for z in [-.897,-.86]:
        rod('Mirror • post','Navy',(s*.441,.591,z+.042),(s*.44,.679,z),.011,9,flat=.46,ref=(1,0,0))
    for j in [0,1]:
        q=(s*(.118+j*.023),.721,-.194)
        oval('Airbox • cooler inlet','Shadow',q,(.012,.026,.026),12)

section('13  •  Cockpit • tub, padding and harness')
if DETAIL:
    # Small labels on the scuttle and the side padding.
    for s in sides:
        grid('Head surround • label','Markings',6,3,
            lambda u,v:(s*.228+(.5-v)*.018,.662+.006*u,-.742+u*.107),
            lambda p,u,v:tile('Safety',u if s<0 else 1-u,v),aim=(0,1,0))
        for j in range(5):
            rod('Halo • bottom bolt','Steel',(s*.252,.603,-.565-.037*j),(s*.252,.617,-.565-.037*j),.0038,7)
    grid('Steering module • barcode','Markings',3,2,
        lambda u,v:((u-.5)*.087,.404+.027*v,-.953),
        lambda p,u,v:tile('Barcode',u,v),aim=(0,0,1))
    with attach('Rack'):
        for s in sides:
            # Vertical warning LED strips beside the shift lights.
            for j in range(3):
                x=s*(.075+.005*j)
                rod('Wheel • alarm bezel','Graphite',xy(x,.073,.011),xy(x,.073,.017),.0036,9)
                disk('Wheel • marshal flag',['Amber','Blue','White'][j],xy(x,.073,.0171),.00285,2,n=9)
            for i in range(3):
                x=s*.107;y=.018-.017*i
                rod('Thumbwheel • rubber band',['Amber','Blue','Ruby'][i],xy(x,y,.017),xy(x+s*.003,y,.017),.0071,10)
        grid('Steering • lower script','Markings',5,3,
            lambda u,v:xy((u-.5)*.055,-.086+v*.009,.0145),
            lambda p,u,v:tile('Serial',u,v),aim=(0,0,1))
