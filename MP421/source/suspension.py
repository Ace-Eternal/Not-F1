# MP421 09 | 13 inch racing wheels, block-pattern tyres, uprights, cooling and suspension.
part("tyre.py")
def wheel(s,front):
    z=FZ if front else RZ
    x=FX if front else RX
    w=.173 if front else .168
    suf=('F' if front else 'R')+side(s)
    center=(s*x,RAD,z)
    section('09  •  Wheels and hubs  |  '+suf)
    group('King'+suf,center,'MP421')
    if front:
        # Approximate static negative camber measured from the oblique edges.
        groups['King'+suf].rotation_euler.y=-s*.070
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
        grooved_tyre(s,front,w,suf,at,barrel)
        barrel('Enkei • forged magnesium','Enamel',[(w-.009,.183),(w-.006,.177),(w-.011,.164),(w-.021,.16),(-w+.019,.16),(-w+.008,.175),(-w+.012,.182)])
        barrel('Bead • inner flange','Graphite',[(-w+.009,.182),(-w+.006,.174),(-w+.014,.169),(-w+.017,.153)])
        barrel('Bead • turned lip','Steel',[(w-.009,.166),(w-.005,.171),(w-.005,.174),(w-.009,.18)])
        barrel('Enkei • rim lettering','Markings',[(w-.011,.151),(w-.006,.161),(w-.005,.17)],steps(128,76,42),
               lambda p,u,v:tile('Enkei',.5-s*(p[2]-z)/.349,.5+(p[1]-RAD)/.349))
        barrel('Hub • bell','Enamel',[(w-.046,.029),(w-.036,.045),(w-.031,.059),(w-.04,.073),(w-.055,.076),(w-.07,.063),(w-.066,.038)])
        for j in range(10):
            a=j*tau/10
            def spoke(u,v):
                r=.052+.112*u;h=.009+.014*abs(u*2-1)**2.55
                b=a+(.004*sin(u*pi)+h*sp(cos(v*tau),.53))/r
                return at(w-.047+.027*u+.014*sp(sin(v*tau),.49),r,b)
            grid('Enkei • swept spoke','Graphite',steps(16,10,5),steps(16,10,6),spoke,aim=(0,sin(a),-cos(a)))
            if DETAIL:
                rod('Spoke • relief','Graphite',at(w-.033,.081,a+.043),at(w-.015,.153,a+.024),.00165,6)
                oval('Hub • web aperture','Duct',at(w-.028,.06,a+pi/10),(.004,.007,.007),10)
        rod('Tyre valve','Steel',at(w-.033,.152,.309),at(w-.01,.138,.309),.0041,8)
        rod('Valve cap','Satin',at(w-.012,.14,.309),at(w-.006,.135,.309),.0051,8)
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
        b=w-.114
        barrel('Disc shroud','Satin',[(b-.025,.148),(-w+.024,.149),(-w+.011,.145),(-w+.003,.104),(-w+.014,.05)],steps(64,40,20))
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
        rod('Upright','Graphite',ax(-w-.018,-.098,-.016),ax(-w-.026,.125,.011),.037,steps(14,10,6))
        # Flared circular brake snorkel and tapered passage to the hub.
        # The intake is inboard of the turned sidewall at full lock.
        def snorkel(u,v):
            c=cat([(-w-.046,.002,-.207,.045),(-w-.047,.001,-.201,.047),(-w-.049,.001,-.166,.046),
                   (-w-.053,.001,-.126,.043),(-w-.055,.008,-.083,.052),(-w-.036,.017,-.036,.067)],v*5)
            return V(ax(c[0]+c[3]*cos(u*tau),c[1]+c[3]*sin(u*tau)+(.070*(1-v) if front else 0),c[2]))
        grid('Brake scoop • bell','Carbon',steps(50,32,19),steps(19,12,6),snorkel,planeUV(0),aim=(-s,0,0))
        pipe('Brake scoop • lip','Graphite',[snorkel(k/48,0) for k in range(48)],.0028,8,closed=True)
        grid('Brake scoop • bore','Blackout',steps(50,32,19),5,lambda u,v:snorkel(u,0).lerp(V(ax(-w-.049,.041 if front else .001,-.113)),v),aim=(0,0,-1))
        vane=[(z-.129,.198),(z-.132,.356),(z-.09,.422),(z-.027,.453),(z+.049,.435),(z+.129,.355),(z+.159,.205),(z+.063,.171),(z-.081,.182)]
        slab('Brake carbon fence','Carbon',vane,s*(x-w-.017),.007,chamfer=.002)
        if front:
            rod('Hub • outer transport pin','Steel',ax(w+.001),ax(w+.019),.0052,12)
            rod('Hub • cap','Ruby',ax(w+.018),ax(w+.026),.0096,16)
    # Flex the outboard ends in the game to follow steering and body roll.
    section('11  •  Suspension  |  '+suf)
    group('Link'+suf,under='MP421')
    with attach('Link'+suf):
        if front:
            rods=[
                ((.137,.454,-1.721),(.543,.433,-1.693),.042,.263),
                ((.151,.4,-1.166),(.543,.447,-1.693),.044,.252),
                ((.102,.297,-1.845),(.548,.248,-1.69),.035,.26),
                ((.174,.205,-1.201),(.548,.248,-1.69),.037,.28),
                ((.145,.574,-1.533),(.534,.317,-1.667),.014,.53),
                ((.126,.456,-1.806),(.533,.442,-1.79),.018,.41)]
        else:
            rods=[
                ((.165,.389,1.083),(.511,.431,1.469),.034,.278),
                ((.099,.395,1.713),(.511,.431,1.469),.034,.29),
                ((.145,.177,1.034),(.508,.204,1.474),.036,.26),
                ((.066,.247,1.827),(.508,.204,1.474),.036,.25),
                ((.098,.478,1.412),(.508,.208,1.448),.021,.54),
                ((.076,.299,1.805),(.517,.332,1.595),.027,.348)]
        for i,(a,b,r,ratio) in enumerate(rods):
            A=V((a[0]*s,*a[1:]));B=V((b[0]*s,*b[1:]))
            rod(['Upper forward arm','Upper rear arm','Lower forward arm','Lower rear arm','Pushrod','Track rod'][i],
                'Carbon',A,B,[r,r*.8],steps(16,10,6),flat=ratio)
            if front and i<2:
                # Wishbone chord fairings thicken at the inboard pivot.
                def foil(u,v):
                    p=A.lerp(B,u)
                    return p+V((0,.0125*sp(sin(tau*v),.74),(.045+.033*(1-u)**2)*cos(tau*v)))
                grid('Front suspension • aerofoil','Carbon',steps(23,14,8),steps(22,12,7),foil,planeUV(1),aim=(0,0,-1))
            if front and i==1:
                # A carbon fillet joins the forward and aft arms at the
                # outer pickup. Its inner edge is swept concave in plan.
                def gusset(u,v):
                    tip=B+V((0,-.002,0))
                    leading=V((s*.213,.452,-1.658))
                    trailing=V((s*.323,.426,-1.379))
                    return leading.lerp(trailing,v).lerp(tip,u)+V((s*.024*sin(v*pi)*(1-u),.004*sin(u*pi),.021*sin(v*pi)*(1-u)))
                grid('Front suspension • gusset','Carbon',steps(32,18,7),steps(22,13,7),gusset,planeUV(1),aim=(0,1,0))
                pipe('Wishbone • radius','Satin',[gusset(0,i/23) for i in range(24)],.0032,8)
            if i==4 and front:
                rod('Pushrod • brushed centre','Silver',A.lerp(B,.06),A.lerp(B,.94),.0144,12,flat=.73)
                for e in (.12,.18,.83,.88):
                    rod('Pushrod • adjustment band','Steel',A.lerp(B,e),A.lerp(B,e+.012),.012,10)
            if DETAIL:
                rod('Rose joint','Titanium',A.lerp(B,.936),B,.011,10)
                oval('Ball joint','Graphite',B,(.017,.017,.019),steps(14,10,6))
                oval('Suspension boot','Satin',A,(.034,.019,.048),steps(14,10,6))
                if FINE:
                    rod('Threaded locknut','Steel',A.lerp(B,.936),A.lerp(B,.951),.0123,6)
        if not front:
            rod('Driveshaft','Graphite',(.11*s,.33,z),(.533*s,.33,z),.021,14)
            for j in range(4):
                rod('CV joint boot','Rubber',((.5+j*.013)*s,.33,z),((.511+j*.013)*s,.33,z),.037-j*.003,12)
        if DETAIL:
            pipe('Hydraulic line','Satin',path([(s*.14,.4,z),(s*.35,.344,z-.011),(s*.534,.315,z-.023),(s*(x-w-.04),.343,z+.015)]),.0052,7)
for front in [True,False]:
    for s in sides:wheel(s,front)
