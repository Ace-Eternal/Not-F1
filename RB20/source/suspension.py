# RB20 09 | 18 inch racing wheels, slicks, uprights, cooling and suspension.
# Extend the sidewall stencil around the radiused shoulder of this tyre.
TYRE_SHOULDER_STENCIL=True
part("../../W11/source/tyre_profile.py")
def wheel(s,front):
    z=FZ if front else RZ
    x=FX if front else RX
    w=.155 if front else .2025
    suf=('F' if front else 'R')+side(s)
    center=(s*x,RAD,z)
    section('09  •  Wheels and hubs  |  '+suf)
    group('King'+suf,center,'RB20')
    # Approximate static negative camber, in radians. The steering and
    # the tyre contact shader use the same axle orientation in WebGL.
    if front:groups['King'+suf].rotation_euler.y=-s*.039
    group('Spin'+suf,center,'King'+suf)
    def ax(d,y=0,l=0):return (s*(x+d),RAD+y,z+l)
    def at(d,r,a):return ax(d,r*cos(a),r*sin(a))
    def barrel(name,mat,profile,n=None,uv=None):
        n=n or steps(80,48,24)
        def sectionPoint(u,v):
            i=v*(len(profile)-1)
            j=min(len(profile)-2,int(i))
            return at(lerp(profile[j][0],profile[j+1][0],i-j),lerp(profile[j][1],profile[j+1][1],i-j),tau*u)
        # A rising radius on the outboard face has its normal along the axle.
        return grid(name+' '+suf,mat,n,len(profile)-1,sectionPoint,uv,flip=s>0)
    with attach('Spin'+suf):
        racing_slick(s,front,w,suf,at,barrel)
        barrel('Forged magnesium • barrel','Enamel',[(w-.009,.238),(w-.024,.224),(-w+.033,.22),(-w+.014,.229),(-w+.017,.239)])
        barrel('Inside flange','Graphite',[(-w+.021,.239),(-w+.014,.235),(-w+.013,.227),(-w+.018,.217)])
        barrel('Rim • lip','Graphite',[(w-.024,.216),(w-.013,.224),(w-.009,.228),(w-.006,.237),(w-.012,.241)])
        barrel('Rim • scarlet witness ring','Signal',[(w-.01,.219),(w-.005,.221),(w-.005,.226),(w-.009,.227)])
        barrel('Aero cover • concave face','Markings',[(w-.065,.049),(w-.058,.064),(w-.036,.078),
            (w-.019,.096),(w-.014,.12),(w-.01,.158),(w-.008,.194),(w-.008,.222)],steps(112,76,36),
            lambda p,u,v:tile('Cover',.5-s*(p[2]-z)/.454,.5+(p[1]-RAD)/.454))
        barrel('Aero cover • hub return','Satin',[(w-.065,.049),(w-.047,.062),(w-.036,.067)])
        if DETAIL:
            # The seats follow the dish of the cover, aligned with the cover UV.
            for j in range(3):
                a=-s*(pi*.5+.14+j*tau/3)
                def port(u,v):
                    rr,dd=[(.0159,.0134),(.0155,.0107),(.0144,.0094),(.0132,.0095),(.0124,.0113),(.0121,.0129)][round(v*5)]
                    y=.1379*cos(a)+rr*cos(u*tau)
                    z0=.1379*sin(a)+rr*sin(u*tau)
                    return ax(w-dd+.104*(hypot(y,z0)-.1379),y,z0)
                grid('Cover • access collar','Graphite',steps(32,14,8),5,port,flip=s>0)
                if FINE:
                    for k in range(2):
                        angle=a+(k*2-1)*.031
                        rod('Recess • keeper','Satin',at(w-.012,.138,angle),at(w-.0109,.138,angle),.0029,8)
            for j in range(6):
                a=-s*(pi*.5+j*pi/3)
                rod('Cover • countersunk insert','Titanium',at(w-.011,.1623,a),at(w-.009,.1623,a),.0032,steps(12,8,6))
                rod('Cover • drive socket','Shadow',at(w-.0091,.1623,a),at(w-.0088,.1623,a),.00187,6)
            barrel('Cover • machined outer edge','Steel',[(w-.008,.213),(w-.0075,.2136),(w-.008,.2145)],steps(160,88,48))
        if DETAIL:
            for j in range(12):
                a=tau*j/12
                pipe('Forged • tapered spoke','Graphite',[at(w-.084,.054,a),at(w-.072,.117,a+.12),at(w-.049,.221,a+.158)],[.014,.009,.016],8,flat=.68,ref=(0,-sin(a),cos(a)))
            for j in range(3):
                d=w-.055-j*.011
                barrel('Rim • radial fin','Graphite',[(d,.221),(d+.002,.209),(d+.006,.221)],steps(56,32,18))
        barrel('Cover • lock indication','Lime',[(w-.036,.054),(w-.032,.057),(w-.033,.061),(w-.039,.063)])
        barrel('Cover • lock groove','Graphite',[(w-.051,.048),(w-.043,.05),(w-.045,.053)])
        barrel('Wheel bell','Graphite',[(w-.062,.034),(w-.038,.051),(w-.036,.059),(w-.042,.063),(w-.053,.068),(w-.081,.073)],steps(56,32,18))
        lock='Graphite' if s<0 else 'Steel'
        barrel('Spline nut • safety clip',lock,[(w-.018,.02),(w-.009,.026),(w-.008,.042),(w-.018,.048),(w-.037,.049),(w-.041,.055)],steps(48,32,16))
        barrel('Stub axle • hollow end','Steel',[(w-.074,.013),(w-.005,.013),(w+.0004,.016),(w-.003,.021),(w-.016,.022)],steps(36,24,12))
        disk('Hub bore','Shadow',ax(w-.039),.017,axis=0,n=16,sign=s)
        if DETAIL:
            for j in range(14):
                a=j*tau/14
                rod('Wheel nut • tooth',lock,at(w-.023,.037,a),at(w-.006,.038,a),.0075,steps(8,6,4))
                if FINE:oval('Dowel','Satin',at(w-.008,.027,a),(.003,.004,.004),8)
        if DETAIL:
            barrel('Centre lock • turned ring','Titanium',[(w-.009,.0218),(w-.0078,.0227),(w-.0078,.0244),(w-.01,.0252)],steps(72,36,16))
            barrel('Centre lock • chamfer','Steel',[(w-.0088,.0403),(w-.0077,.0414),(w-.009,.043)],steps(72,36,16))
            if FINE:
                for j in range(14):
                    a=tau*(j+.5)/14
                    rod('Lock • drive recess','Shadow',at(w-.011,.034,a),at(w-.0074,.034,a),.00253,6)
                for j in range(5):
                    d=w-.006-j*.00216
                    barrel('Axle • thread','Graphite',[(d,.0131),(d-.0005,.01216),(d-.0013,.01325)],32)
    # Uprights and calipers steer but do not spin with the wheel.
    with attach('King'+suf):
        section('10  •  Brake assemblies  |  '+suf)
        b=w-.121
        barrel('Disc shroud','Satin',[(b-.007,.114),(b+.014,.139),(b+.012,.149),(-w+.024,.149),(-w+.011,.145),(-w+.003,.104),(-w+.014,.05)],steps(64,40,20))
        # The carbon disc, floating bobbins and cooling channels rotate
        # with the hub inside the fixed duct, caliper and shroud.
        with attach('Spin'+suf):
            barrel('Ventilated disc','Brake',[(b,.051),(b+.01,.073),(b+.01,.138),(b+.008,.141),(b-.019,.141),(b-.021,.13),(b-.021,.064)],steps(60,36,22))
            if DETAIL:
                for j in range(28 if FINE else 14):
                    a=j*tau/(28 if FINE else 14)
                    rod('Brake duct • vent','Shadow',at(b+.011,.106,a),at(b+.011,.128,a+.045),.0045,6)
                for j in range(8):
                    a=j*pi/4
                    oval('Disc • bobbin','Titanium',at(b+.011,.079,a),(.003,.005,.005),8)
        for j in (1,2):
            block('Carbon caliper','Graphite',ax(b,.054*(j-1.5),.112),(.067,.061,.041),.01)
        rod('Upright','Graphite',ax(-w-.018,-.098,-.016),ax(-w-.026,.147,.011),.037,steps(14,10,6))
        if front:
            # Blade wrapping the inner leading quadrant of the tyre. This
            # element turns with the upright and never rotates with the rim.
            def eyebrow(u,v):
                a=lerp(-.983,.311,u)
                r=.383+.008*sin(pi*u)-.036*(1-v)
                d=-w-.039+.023*u+.066*v**4
                return at(d,r,a)
            grid('Wake deflector • eyebrow','Carbon',steps(55,33,18),steps(17,11,6),eyebrow,planeUV(0),aim=(0,1,-1))
            grid('Wake deflector • inner face','Markings',steps(49,33,18),steps(16,11,5),
                lambda u,v:at(-w-.039+.023*u,.258+.125*v+.008*sin(u*pi),lerp(-.983,.311,u)),
                panel('Rock',-s,z-.355,z+.130,.477,.766),aim=(-s,0,-.3))
            grid('Deflector • inner return','Carbon',steps(37,24,12),4,
                lambda u,v:at(-w-.039+.023*u+.010*v,.258-.009*v,lerp(-.983,.311,u)),planeUV(0),aim=(0,-1,0))
            pipe('Eyebrow • blade radius','Satin',[eyebrow(i/38,1) for i in range(39)],.003,7)
            for a in [-.81,-.25,.12]:
                rod('Deflector • brace','Carbon',at(-w-.019,.145,a),at(-w-.039+.023*(a+.983)/1.294,.267,a),.015,8,flat=.39,ref=(1,0,0))
            # The lower curved wake vane and two stays can be seen between
            # the inboard face of the tyre and the lower wishbone.
            def vane(u,v,face):
                a=lerp(-1.631,-1.955,u)
                x0=-w-.116+.017*u-.004*sin(pi*u)
                radius=.282+.012*v-.011*u
                t=.5+.5*sin(pi*(v-.5))
                r=radius+.013*face*sin(pi*v)
                return at(x0-.054*t*(1-.186*(2*u-1)**6),r,a+.032*v)
            for face in (1,-1):
                grid('Brake • turning vane '+suf,'Carbon',steps(32,19,11),steps(12,7,4),
                     lambda u,v:vane(u,v,face),planeUV(2),aim=(0,0,-face))
            pipe('Brake • vane radius','Carbon',[vane(u/28,0,1) for u in range(29)],.003,7)
            for q in (.26,.766):
                pt=vane(q,.314,-1)
                rod('Brake • vane stay','Carbon',pt,ax(-w-.021,pt[1]-RAD+.008,pt[2]-z+.051),.0042,9,flat=.65)
        # Offset brake scoop and sculpted inner fence.
        shroud=[(z-.138,.255),(z-.137,.401),(z-.095,.535),(z-.062,.559),(z+.015,.552),(z+.084,.428),(z+.141,.212),(z+.064,.183),(z-.073,.21)]
        slab('Brake carbon fence','Carbon',shroud,s*(x-w-.016),.008,chamfer=.003)
        block('Brake scoop','Carbon',ax(-w-.035,.059,-.074),(.053,.086,.128),.018)
        block('Brake scoop opening','Shadow',ax(-w-.035,.059,-.138),(.039,.071,.007),.003)
        if DETAIL:
            for i in range(4):
                rod('Scoop grille','Graphite',ax(-w-.056,.027+i*.02,-.143),ax(-w-.015,.027+i*.02,-.143),.0016,6)
        for j in range(3 if DETAIL else 1):
            pipe('Brake • winglet','Carbon',path([ax(-w-.009,-.037+j*.027,.029),ax(-w-.049,-.051+j*.029,.081),ax(-w-.068,-.061+j*.03,.136)]),.024,steps(10,8,5),flat=.159)
    # Flex the outboard ends in the game to follow steering and body roll.
    section('11  •  Suspension  |  '+suf)
    group('Link'+suf,under='RB20')
    with attach('Link'+suf):
        if front:
            rods=[
                ((.139,.459,-1.905),(.663,.499,-1.913),.039,.245),
                ((.193,.342,-1.382),(.663,.499,-1.913),.041,.27),
                ((.112,.335,-2.02),(.666,.315,-1.945),.038,.278),
                ((.185,.216,-1.356),(.666,.319,-1.934),.039,.251),
                ((.122,.248,-1.746),(.656,.497,-1.904),.021,.588),
                ((.113,.362,-2.024),(.655,.338,-2.014),.031,.404)]
        else:
            rods=[
                ((.184,.451,1.207),(.559,.495,1.699),.038,.29),
                ((.112,.374,1.841),(.559,.495,1.699),.041,.34),
                ((.195,.207,1.226),(.555,.237,1.689),.043,.26),
                ((.083,.226,2.035),(.555,.237,1.689),.041,.26),
                ((.162,.483,1.461),(.56,.228,1.659),.023,.57),
                ((.096,.277,1.971),(.561,.337,1.798),.033,.33)]
        for i,(a,b,r,ratio) in enumerate(rods):
            A=V((a[0]*s,*a[1:]));B=V((b[0]*s,*b[1:]))
            rod(['Upper forward arm','Upper rear arm','Lower forward arm','Lower rear arm','Pullrod' if front else 'Pushrod','Track rod'][i],
                'Carbon',A,B,[r,r*.8],steps(16,10,6),flat=ratio)
            if DETAIL:
                rod('Rose joint','Titanium',A.lerp(B,.936),B,.011,10)
                oval('Ball joint','Graphite',B,(.017,.017,.019),steps(14,10,6))
                oval('Suspension boot','Satin',A,(.027,.014,.035),steps(14,10,6))
                if FINE:
                    rod('Threaded locknut','Steel',A.lerp(B,.936),A.lerp(B,.951),.0123,6)
        if not front:
            rod('Driveshaft','Graphite',(.11*s,.36,z),(.618*s,.36,z),.021,14)
            for j in range(4):
                rod('CV joint boot','Rubber',((.5+j*.013)*s,.36,z),((.511+j*.013)*s,.36,z),.037-j*.003,12)
        if DETAIL:
            pipe('Hydraulic line','Satin',path([(s*.14,.4,z),(s*.35,.344,z-.011),(s*.534,.315,z-.023),(s*(x-w-.04),.343,z+.015)]),.0052,7)
for front in [True,False]:
    for s in sides:wheel(s,front)
