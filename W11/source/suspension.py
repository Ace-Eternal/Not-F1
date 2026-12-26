# W11 09 | 13 inch racing wheels, slicks, uprights, cooling and suspension.
part("tyre_profile.py")
def wheel(s,front):
    z=FZ if front else RZ
    x=FX if front else RX
    w=.1525 if front else .2025
    suf=('F' if front else 'R')+side(s)
    center=(s*x,RAD,z)
    section('09  •  Wheels and hubs  |  '+suf)
    group('King'+suf,center,'W11')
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
        barrel('Rim • inner barrel','Enamel',[(w-.009,.179),(w-.039,.166),(-w+.033,.162),(-w+.014,.172),(-w+.017,.185)])
        barrel('Rim • centre bevel','Graphite',[(w-.024,.156),(w-.013,.16),(w-.009,.168),(w-.006,.181),(w-.012,.184)])
        barrel('PETRONAS rim band','Teal',[(w-.011,.16 if front else .15),(w-.005,.161 if front else .151),(w-.004,.1735),(w-.008,.1745)])
        barrel('Inside flange','Graphite',[(-w+.021,.182),(-w+.014,.181),(-w+.013,.168),(-w+.018,.157)])
        for j in range(10):
            angle=tau*j/10
            for sign in (sides if DETAIL else [1]):
                coords=[at(w-.042,.052,angle+sign*.091),at(w-.036,.086,angle+sign*.077),at(w-.029,.137,angle+sign*.105),at(w-.021,.164,angle+sign*.15)]
                pipe('Forged • split spoke','Enamel',coords,[.012,.01,.009,.012] if DETAIL else [.017,.015,.015,.019],steps(9,7,5),flat=.594,ref=(0,-sin(angle),cos(angle)))
                if FINE:
                    pipe('Spoke • machined edge','Graphite',[V(p)+V((s*.009,0,0)) for p in coords],.0014,5)
            if DETAIL:
                rod('Spoke root','Graphite',at(w-.044,.047,angle),at(w-.042,.065,angle),.008,8)
                oval('Drive peg','Steel',at(w-.032,.061,angle),(.002,.003,.003),8)
        # A phase-marked valve stem and the shallow serrations on the rear drum.
        if DETAIL:
            rod('Valve stem','Graphite',at(w-.017,.168,-1.33),at(w-.015,.142,-1.33),.0047,7)
            rod('Valve cap','Satin',at(w-.014,.141,-1.33),at(w-.014,.135,-1.33),.006,7)
            barrel('Rim • machined lip','Steel',[(w-.0061,.1745),(w-.0055,.1753),(w-.0062,.1761)],steps(160,88,40))
            for j in range(10):
                a=tau*(j+.5)/10
                rod('Rim • countersunk insert','Titanium',at(w-.021,.158,a),at(w-.015,.158,a),.00284,10)
                rod('Rim • hex recess','Shadow',at(w-.0151,.158,a),at(w-.0147,.158,a),.00152,6)
            if FINE:
                for k in range(5):
                    a=-1.33
                    rod('Valve • knurling','Steel',at(w-.015,.1425+k*.0016,a),at(w-.015,.143+k*.0016,a),.00496,12)
            if not front:
                for j in range(3):
                    d=w-.031-.008*j
                    barrel('Heat fin','Graphite',[(d,.162),(d+.002,.156),(d+.006,.162)],steps(56,32,18))
        barrel('Wheel bell','Graphite',[(w-.062,.034),(w-.038,.051),(w-.036,.059),(w-.042,.063),(w-.053,.068),(w-.081,.073)],steps(56,32,18))
        lock='Blue' if s<0 else 'Ruby'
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
        b=w-.095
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
        # Offset brake scoop and sculpted inner fence.
        shroud=[(z-.138,.255),(z-.137,.401),(z-.095,.535),(z-.062,.559),(z+.015,.552),(z+.084,.428),(z+.141,.212),(z+.064,.183),(z-.073,.21)]
        slab('Brake carbon fence','Carbon',shroud,s*(x-w-.016),.008,chamfer=.003)
        block('Brake scoop','Carbon',ax(-w-.046,.049,-.085),(.079,.106,.141),.019)
        block('Brake scoop opening','Shadow',ax(-w-.046,.049,-.155),(.061,.082,.01),.004)
        if DETAIL:
            for i in range(4):
                rod('Scoop grille','Graphite',ax(-w-.076,.017+i*.02,-.162),ax(-w-.016,.017+i*.02,-.162),.0016,6)
        for j in range(3 if DETAIL else 1):
            pipe('Brake • winglet','Carbon',path([ax(-w-.009,-.037+j*.027,.029),ax(-w-.049,-.051+j*.029,.081),ax(-w-.068,-.061+j*.03,.136)]),.024,steps(10,8,5),flat=.159)
    # Flex the outboard ends in the game to follow steering and body roll.
    section('11  •  Suspension  |  '+suf)
    group('Link'+suf,under='W11')
    with attach('Link'+suf):
        if front:
            rods=[
                ((.109,.536,-2.012),(.662,.484,-2.009),.044,.255),
                ((.181,.508,-1.554),(.662,.484,-2.009),.037,.32),
                ((.094,.349,-2.136),(.679,.247,-2.039),.045,.26),
                ((.195,.273,-1.524),(.679,.247,-2.039),.046,.29),
                ((.182,.567,-1.671),(.663,.231,-1.982),.019,.63),
                ((.113,.438,-2.061),(.653,.381,-2.124),.025,.43)]
        else:
            rods=[
                ((.234,.421,1.337),(.559,.456,1.719),.047,.27),
                ((.128,.428,1.943),(.559,.456,1.719),.04,.34),
                ((.239,.19,1.41),(.559,.225,1.728),.045,.26),
                ((.099,.20,2.109),(.559,.225,1.728),.048,.26),
                ((.16,.14,1.623),(.565,.459,1.687),.02,.53),
                ((.122,.327,1.981),(.561,.342,1.803),.039,.33)]
        for i,(a,b,r,ratio) in enumerate(rods):
            A=V((a[0]*s,*a[1:]));B=V((b[0]*s,*b[1:]))
            rod(['Upper forward arm','Upper rear arm','Lower forward arm','Lower rear arm','Pushrod' if front else 'Pullrod','Track rod'][i],
                'Carbon',A,B,[r,r*.8],steps(16,10,6),flat=ratio)
            if DETAIL:
                rod('Rose joint','Titanium',A.lerp(B,.936),B,.011,10)
                oval('Ball joint','Graphite',B,(.017,.017,.019),steps(14,10,6))
                oval('Suspension boot','Satin',A,(.034,.019,.048),steps(14,10,6))
                if FINE:
                    rod('Threaded locknut','Steel',A.lerp(B,.936),A.lerp(B,.951),.0123,6)
        if not front:
            rod('Driveshaft','Graphite',(.11*s,.333,z),(.618*s,.335,z),.021,14)
            for j in range(4):
                rod('CV joint boot','Rubber',((.5+j*.013)*s,.335,z),((.511+j*.013)*s,.335,z),.037-j*.003,12)
        if DETAIL:
            pipe('Hydraulic line','Satin',path([(s*.14,.4,z),(s*.35,.344,z-.011),(s*.534,.315,z-.023),(s*(x-w-.04),.343,z+.015)]),.0052,7)
for front in [True,False]:
    for s in sides:wheel(s,front)
