section('12  •  Mirrors and scuttle')
for s in sides:
    tag=side(s);cx=s*.417
    rail=[(s*.225,.619,-.716),(s*.265,.643,-.722),(s*.311,.675,-.724),(s*.375,.699,-.724)]
    oval('Mirror • boss','Satin',rail[0],(.023,.021,.032))
    pipe('Mirror • stalk','Enamel',path(rail),.0125,steps(16,10,6),flat=.66)
    rot=Matrix.Rotation(s*.081,3,'Z')@Matrix.Rotation(-s*.182,3,'Y')
    block('Mirror • shell','Silver',(cx,.704,-.715),(.154,.055,.081),.026,rot)
    block('Mirror • seal','Rubber',(cx-s*.006,.704,-.681),(.15,.054,.012),.006,rot)
    def mirror(u,v):
        a=2*u-1;b=2*v-1
        return V((cx-s*.007,.704,-.674))+rot@V((.071*a*(1-.031*b**6),.026*b*(1-.13*a**8),.003-.002*a*a-.002*b*b))
    group('Mirror'+tag,under='Chassis')
    with attach('Mirror'+tag):
        grid('Convex mirror '+tag,'Glass',steps(28,18,8),steps(12,7,4),mirror,lambda p,u,v:(u,v),aim=(0,0,1))
    rivet((cx,.736,-.717),r=.0038)
    # Shallow scuttle deflectors flank the cockpit.
    grid('Screen • lateral lip','Silver',20,5,lambda u,v:(s*(.183+.052*u),.617+.022*v*(1-u),-.81+.187*u+.02*v),aim=(s,0,0))
# Share only the game's articulated driver/seat coordinate system. These
# parent offsets preserve the local hand, arm and ankle deformation fields.
group('Tub',under='Chassis')
groups['Tub'].location=V(convert((0,-.057,.275)))
parent='Tub'
# Dark twill on the inside of the footwell. The tunnel follows the
# changing section below the knee and ends behind the pedal levers.
for s in sides:
    quad('Footwell • side','Carbon',(s*.147,.143,-1.024),(s*.12,.314,-1.571),(s*.121,.551,-1.571),(s*.151,.538,-1.024),aim=(-s,0,0),nu=14,nv=5)
    quad('Footwell • lower shell','Carbon',(s*.148,.134,-1.026),(s*.21,.133,-.466),(0,.133,-.466),(0,.134,-1.026),aim=(0,1,0))
    quad('Footwell • ramp','Carbon',(s*.147,.146,-1.023),(s*.125,.326,-1.57),(0,.326,-1.57),(0,.146,-1.023),aim=(0,1,0))
quad('Footwell • closed end','Carbon',(-.128,.312,-1.57),(.128,.312,-1.57),(.128,.57,-1.57),(-.128,.57,-1.57),aim=(0,0,1))
block('Seat pan • moulded insert','Carbon',(0,.138,-.722),(.345,.038,.639),.018)
block('Toe board • carbon','Carbon',(0,.268,-1.214),(.271,.053,.569),.012,Matrix.Rotation(.268,3,'X'))
for s in sides:
    slab('Seat • side frame','Carbon',[(-.924,.339),(-.924,.123),(-.465,.128),(-.478,.493),(-.58,.35)],s*.22,.009,chamfer=.004)
section('13  •  Cockpit • tub, padding and harness')
block('Seat • lower','Leather',(0,.168,-.644),(.331,.063,.538),.029)
block('Seat • back','Carbon',(0,.445,-.355),(.286,.387,.054),.021,Matrix.Rotation(.316,3,'X'))
oval('Cervical cushion','Leather',(0,.624,-.351),(.17,.048,.048),steps(30,18,10))
for s in sides:
    rail=[(s*.220,.616,-.797),(s*.232,.626,-.696),(s*.223,.631,-.52),(s*.174,.65,-.394),(s*.07,.665,-.358)]
    pipe('Head surround • leather','Microfibre',path(rail),.023,steps(28,21,8),flat=1.3,uv=lambda p,u,v:(u*3.7,v*1.3))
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
section('14  •  Steering wheel • removable rim and fixed instruments')
WC=V((0,.573,-.855))
group('Rack',WC,'Tub')
def xy(x,y,d=0):return WC+V((x,y,d))
dc=V((0,.643,-1.007))
def dashPoint(x,y,z):return dc+V((x,y,z))
block('Dash • carbon frame','Carbon',dc,(.194,.061,.032),.01)
block('Dash • rubber mask','Rubber',dashPoint(0,0,.016),(.185,.056,.005),.004)
group('LCD',dc,'Tub')
with attach('LCD'):
    quad('Dash • segment display','Markings',*[dashPoint(x,y,.019) for x,y in [(-.082,-.018),(.082,-.018),(.082,.009),(-.082,.009)]],uv=lambda p,u,v:tile('LCD',u,v),aim=(0,0,1))
for i in range(15):
    group('Rev%02d'%i,dc,'Tub')
    p=dashPoint((i-7)*.011,.018,.0194)
    oval('Shift light • well','Graphite',p,(.0048,.0048,.0015),12)
    with attach('Rev%02d'%i):
        oval('Shift LED','Lime' if i<5 else 'Rain' if i<10 else 'Blue',p+V((0,0,.0014)),(.0035,.0035,.0021),steps(14,9,6))
for s in sides:
    for y in [-.018,.012]:rivet(dashPoint(s*.089,y,.019),2,1,.0027)
    for i in range(4):
        p=V((s*.181,.437,-.96+.046*i))
        block('System console','Carbon',p,(.048,.049,.047),.006)
        rod('Cockpit • breaker',('Blue','Ruby','Steel','Cobalt')[i],p+V((0,.022,0)),p+V((0,.037,0)),.008,12)
    grid('Chassis identity','Markings',10,4,lambda u,v:(s*.21,.499+v*.034,-.963+.117*(u if s>0 else 1-u)),lambda p,u,v:tile('Serial',u,v),aim=(-s,0,0))
with attach('Rack'):
    contour=[(-.13,.051),(-.125,.07),(-.104,.074),(-.069,.068),(-.052,.056),(-.038,.048),(0,.045),(.038,.048),(.052,.056),(.069,.068),(.104,.074),(.125,.07),(.13,.051),(.091,.024),(.09,-.027),(.11,-.06),(.085,-.079),(.049,-.081),(0,-.09),(-.049,-.081),(-.085,-.079),(-.11,-.06),(-.09,-.027),(-.091,.024)]
    slab('Steering • autoclaved face','Carbon',[(x,y+WC.y) for x,y in contour],WC.z,.028,2,chamfer=.004)
    block('Wheel • centre pad','Leather',xy(0,.003,.021),(.097,.084,.028),.013)
    disk('Mercedes • central boss','Markings',xy(0,.005,.0353),.031,2,lambda p,u,v:tile('Horn',.5+p.x/.062,.5+(p.y-WC.y-.005)/.062))
    quad('Electronics plate','Markings',*[xy(x,y,.015) for x,y in [(-.03,.037),(.03,.037),(.03,.046),(-.03,.046)]],uv=lambda p,u,v:tile('Badge',u,v))
    for j,(tag,x,y,col) in enumerate([('TC',-.067,.006,'Violet'),('DIFF',.067,.006,'Amber'),('REV',-.061,-.044,'Signal'),('BRK',.061,-.044,'Sun'),('MIX',-.021,-.062,'White'),('MAP',.021,-.062,'Blue')]):
        c=xy(x,y,.015)
        disk('Range • '+tag,'Markings',c,.0189,2,lambda p,u,v:tile(tag,.5+(p[0]-x)/.038,.5+(p[1]-c.y)/.038))
        rod('Selector • '+tag,'Satin',c,xy(x,y,.029),.0104,16)
        rot=Matrix.Rotation((j-2.5)*.25,3,'Z')
        block('Selector • pointer','Enamel',xy(x,y,.033),(.008,.027,.012),.002,rot)
        block('Selector • index',col,xy(x,y,.039),(.0023,.025,.0018),.0006,rot)
        if FINE:
            for k in range(12):
                a=pi*k/6
                rod('Knurl','Graphite',xy(x+.0105*sin(a),y+.0105*cos(a),.018),xy(x+.0105*sin(a),y+.0105*cos(a),.027),.00078,5)
    for s in sides:
        rail=[xy(s*x,y,d) for x,y,d in [(.102,.067,0),(.136,.053,.002),(.147,.018,.01),(.142,-.045,.011),(.12,-.066,.004),(.092,-.061,.002)]]
        pipe('Wheel • grip','Microfibre',path(rail),.017,steps(16,10,6),flat=1.02,uv=lambda p,u,v:(u*1.78,v))
        for j in range(2):
            key='Paddle'+side(s) if not j else 'Rack'
            if not j:group(key,xy(s*.081,.026,-.031),'Rack')
            with attach(key):
                block('Gear paddle' if not j else 'Clutch paddle','Carbon',xy(s*.106,.023-.07*j,-.04),(.073,.022,.008),.003,Matrix.Rotation(s*.127,3,'Y'))
            rod('Paddle hinge','Steel',xy(s*.081,.026-.069*j,-.039),xy(s*.081,.028-.069*j,-.009),.0045,8)
        for j,(dx,y) in enumerate([(.112,.056),(.092,.048),(.075,.037),(.083,.022)]):
            x=dx*s
            c=xy(x,y,.025);key=j+(4 if s>0 else 0)
            rod('Button • surround','Satin',xy(x,y,.011),xy(x,y,.022),.0098,14)
            rod('Button • crown',('Signal','Amber','Blue','Lime')[j],xy(x,y,.022),c,.0083,14)
            disk('Setting '+str(key),'Markings',c+V((0,0,.0002)),.0083,2,lambda p,u,v:tile('Key'+str(key),.5+(p.x-x)/.0166,.5+(p.y-c.y)/.0166))
        for y in [-.073,.06]:
            rivet(xy(s*.079,y,.014),2,r=.0024)
# MP4-21 15 | Optional fictional driver. Kept in its own collection for launch photos.
section('15  •  Driver  |  optional')
group('Pilot',under='Tub')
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
            layer.uv.foreach_set('vector',grip.unwrap(LOD,s).ravel())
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
    group(pedal,hinge,'Tub')
    with attach(pedal):
        block('Pedal • tread','Aluminium',(s*.061,.404,-1.473),(.081,.124,.012),.004)
        rod('Pedal • lever','Titanium',hinge,(s*.061,.412,-1.481),.009)
        if DETAIL:
            for k in range(10):
                block('Pedal • grip','Rubber',(s*.061,.357+k*.0106,-1.4658),(.068,.0038,.0026),.00082)
    if DETAIL:
        with attach('Tub'):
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
parent='Chassis'
