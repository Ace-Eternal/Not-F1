# W11 01 | Narrow nose with cape and S-duct, high monocoque sides, open seat.
section('01  •  Nose and survival cell')
# z, half beam, underside, crown, Lamé exponent
stations=[
 (-3.018,.004,.244,.25,1.),(-3.013,.038,.224,.265,.97),(-2.992,.077,.213,.28,.92),
 (-2.947,.101,.211,.304,.90),(-2.874,.111,.213,.322,.8),(-2.730,.107,.229,.356,.72),
 (-2.579,.101,.254,.395,.69),(-2.34,.098,.301,.453,.66),(-2.17,.103,.336,.511,.62),
 (-2.032,.116,.354,.553,.57),(-1.96,.132,.351,.57,.55),(-1.872,.156,.34,.59,.53),
 (-1.706,.183,.314,.632,.52),(-1.568,.193,.29,.644,.47),(-1.29,.207,.223,.637,.46),
 (-1.15,.222,.186,.63,.46),(-1.043,.236,.162,.62,.48),(-.973,.245,.127,.619,.48)]
@lru_cache(None)
def cross(z):return sample(stations,z)
def fore(s,z,t):
    w,b,h,e=cross(z)
    return (s*w*sp(sin(t),e),lerp(b,h,.5+.5*sp(cos(t),e)),z)
def longitudinal(name,mat,zs,segments,fn,uv,aim):
    # Keep knot density through changes of curvature.
    def skin(u,v):
        a=u*(len(zs)-1);j=min(int(a),len(zs)-2)
        return fn(lerp(zs[j][0],zs[j+1][0],a-j),v)
    return grid(name,mat,(len(zs)-1)*steps(5,3,1),segments,skin,uv,aim=aim)
for s in sides:
    key='Body_'+side(s)
    longitudinal('Nose • upper '+side(s),'Nose',stations,steps(15,10,5),lambda z,v:fore(s,z,v*.968),noseUV,(0,1,0))
    # Silver nose sides forward of the suspension. The turquoise line starts aft of the cape.
    longitudinal('Nose • side '+side(s),'Silver',stations[:9],steps(24,13,7),lambda z,v:fore(s,z,lerp(.968,pi,v)),None,(s,-.2,0))
    longitudinal('Chassis cheeks '+side(s),key,stations[8:],steps(24,13,7),lambda z,v:fore(s,z,lerp(.968,pi,v)),sideUV(s),(s,-.2,0))
    # Shoulder horns, forward canards and tyre wake fairing.
    for z,base,span,dy in [(-1.841,.147,.085,.052),(-1.475,.193,.09,.035)]:
        p=[(s*base,cross(z)[2]-.046,z+.065),(s*(base+.015),cross(z)[2]-.012,z+.014),
           (s*(base+.04),cross(z)[2]+.002,z),(s*(base+span),cross(z)[2]+.005,z+.009)]
        pipe('Nose shoulder vane','Silver',path(p),.021,flat=.137)
        if DETAIL:pipe('Teal vane trailing edge','Teal',path([(x,y,z+.018) for x,y,z in p]),.0017,6)
    # Vertical side of the lower cape and the outer foot.
    cape=[(-2.792,.108,.203),(-2.65,.135,.196),(-2.45,.155,.198),(-2.14,.187,.235),(-1.98,.25,.196),(-1.8,.285,.14),(-1.56,.236,.116),(-1.34,.19,.087)]
    def capePoint(z,v):
        w,h=sample(cape,z)
        return s*lerp(.061,w,v),h+.038*(1-v)**2+.025*ease((v-.89)/.11),z
    longitudinal('Cape • sweeping floor','Carbon',cape,steps(13,8,4),capePoint,planeUV(1),(0,1,0))
    longitudinal('Cape • inner wall','Carbon',cape,steps(7,4,2),lambda z,v:(s*(.064+.018*v),lerp(capePoint(z,0)[1],cross(z)[1]+.015,v),z),planeUV(0),(s,0,0))
    pipe('Cape rim','Enamel',path([capePoint(z,1) for z,_,_ in cape]),.0035,steps(8,6,4))
    for k in range(3):
        z=-1.79+k*.104
        slab('Turning fence','Carbon',[(z,.12),(z+.22,.105),(z+.27,.071),(z+.218,.052),(z,.063)],s*(.208-k*.032),.004)
    # Side of the survival cell around the cockpit cutout.
    well=[(-.973,.245,.127,.619,0),(-.947,.248,.117,.62,.157),(-.88,.258,.092,.632,.207),
          (-.75,.275,.072,.643,.221),(-.566,.302,.064,.651,.228),(-.403,.316,.064,.704,.211),
          (-.332,.332,.064,.716,.14),(-.291,.337,.064,.713,0)]
    def cockpitSide(z,t):
        w,b,h,gap=sample(well,z)
        return s*w*sp(sin(t),.48),lerp(b,h,.5+.5*sp(cos(t),.48)),z
    longitudinal('Cell • carbon side '+side(s),key,well,steps(25,16,9),lambda z,v:cockpitSide(z,lerp(.968,pi,v)),sideUV(s),(s,0,0))
    def lip(z,v):
        w,b,h,gap=sample(well,z)
        return cockpitSide(z,lerp(asin((gap/w)**(1/.48)),.968,v))
    longitudinal('Cell • rim '+side(s),'Silver',well,steps(12,7,4),lip,None,(0,1,0))
    # The footwell continues under the scuttle. Closing the inner wall
    # vertically at the front of the cockpit would slice through the shins.
    def wall(z,v):
        gap=sample(well,z)[3]
        y=lerp(.188,lip(z,0)[1],v)
        cut=ease((y-.513)/.095)
        w=lerp(max(gap,.161),gap,cut)
        return s*w,y,z
    longitudinal('Cell • interior','Leather',well,steps(11,9,5),wall,None,(-s,0,0))
    pipe('Cockpit rubber beading','Rubber',[lip(-.973+.682*j/48,0) for j in range(49)],.009,steps(10,7,5))
    # Steering column exhaust and pressure ports.
    for z in [-1.581,-1.552]:
        if DETAIL:oval('Pressure port','Satin',(s*.062,cross(z)[2],z),(.006,.004,.009),10)
    if DETAIL:
        for z in [-1.984,-1.673,-1.104]:
            pipe('Removable nose • hairline','Graphite',[fore(s,z,t*pi*.86/24) for t in range(25)],.00085,5)
oval('Nose tip','Silver',(0,.246,-3.015),(.015,.008,.006),14)
# Follow the compound curvature of the nose. Raised edges and two facets
# per spoke keep the silver badge readable under glancing reflections.
if DETAIL:
    def crest(x,z,d=0):
        z-=2.872
        w,b,h,e=cross(z)
        crown=.5+.5*max(0,1-(abs(x)/w)**(2/e))**(e/2)
        return V((x,lerp(b,h,crown)+d,z))
    def mark(a,r):return V((r*sin(a),r*cos(a)))
    for r,mat,width in [(.0781,'Graphite',.00165),(.0751,'Aluminium',.002),(.0727,'Satin',.00085)]:
        n=steps(72,44,24)
        pipe('Nose badge • ring',mat,[crest(*mark(tau*i/n,r),.0016) for i in range(n)],
             width,steps(8,6,4),closed=True,flat=.68)
    for i in range(3):
        a=tau*i/3
        tip=mark(a,.073)
        for s in sides:
            heel=mark(a+s*pi/3,.0117)
            def facet(u,v):
                vec=heel*v*(1-u)+tip*u
                return crest(*vec,.0013+.0025*(1-u)*(1-v))
            grid('Nose badge • facet','Aluminium' if s==1 else 'Steel',
                 steps(12,7,4),2,lambda u,v:facet(.999*u,v),aim=(0,1,0))
            pipe('Nose badge • keyline','Satin',[facet(j/12,1) for j in range(13)],.00087,5)
block('Seat floor','Shadow',(0,.138,-.624),(.382,.031,.668),.014)
# S-duct outlet, timing aerials, multi-port pitot probe.
oval('S-duct','Enamel',(0,.644,-1.587),(.135,.0055,.036),steps(32,24,12))
pipe('S-duct lip','Silver',path([(-.144,.642,-1.599),(-.075,.654,-1.589),(0,.656,-1.588),(.075,.654,-1.589),(.144,.642,-1.599)]),.007,flat=.55)
slab('Pitot • pedestal','Carbon',[(-1.974,.564),(-1.949,.71),(-1.93,.709),(-1.914,.574)],0,.009)
rod('Pitot • shaft','Graphite',(0,.656,-1.936),(0,.656,-2.017),[.009,.004],10)
if DETAIL:
    for j in range(3):
        rod('Pitot • probe','Steel',(0,.666+.014*j,-1.94),(0,.666+.014*j,-1.997),.0011,6)
    for z,h in [(-1.65,.104),(-1.49,.053)]:
        rod('Telemetry aerial','Satin',(0,cross(z)[2],z),(0,cross(z)[2]+h,z+.008),[.003,.0013],8)

# W11 02 | The shoulder, sidepod undercut, bottle tail and fin are one skin per side.
section('02  •  Sidepods and power-unit cowling')
# z, beam, shoulder height, lower shoulder, base beam, cowl shoulder X/Y, roof Y, fin beam, keel
pods=[
    (-.65,.556,.539,.347,.284,.263,.598,.624,.211,.073),
    (-.62,.597,.568,.34,.301,.275,.61,.631,.219,.069),
    (-.574,.63,.585,.31,.32,.288,.619,.636,.218,.068),
    (-.429,.672,.566,.233,.349,.285,.636,.667,.188,.064),
    (-.302,.689,.535,.182,.378,.274,.659,.708,.145,.063),
    (-.188,.69,.497,.146,.383,.251,.682,.799,.098,.063),
    (-.053,.678,.445,.14,.365,.224,.708,.911,.078,.064),
    (.071,.651,.437,.139,.34,.186,.69,.956,.052,.065),
    (.214,.601,.42,.133,.317,.166,.68,.961,.028,.065),
    (.41,.527,.366,.128,.295,.145,.672,.962,.014,.067),
    (.56,.449,.34,.121,.273,.158,.658,.963,.009,.07),
    (.739,.361,.333,.13,.254,.152,.625,.962,.006,.071),
    (.88,.32,.327,.142,.238,.14,.6,.922,.005,.072),
    (1.056,.297,.32,.145,.224,.127,.571,.849,.005,.075),
    (1.292,.277,.325,.155,.211,.119,.541,.761,.005,.079),
    (1.457,.255,.331,.163,.199,.105,.516,.703,.005,.083),
    (1.632,.211,.35,.183,.176,.094,.491,.628,.005,.094),
    (1.757,.179,.36,.204,.15,.085,.464,.572,.005,.121),
    (1.855,.143,.373,.242,.121,.071,.446,.511,.005,.148)]
@lru_cache(None)
def profiles(z):
    w,h,l,b,a,t,r,f,k=sample(pods,z)
    gap=w-b
    cap=max(.001,h-l)
    # successive longitudinal splines from the undertray up to the spine.
    return [(0,k),(b*.78,k),(b,k+.012),(b+.21*gap,k+.04),
            (w-gap*.23,l-.018),(w-.006,l+.082*cap),(w,l+.36*cap),(w-.009,l+.76*cap),
            (w-.031,h-.019),(w-.074,h),(a+(w-a)*.42,h+.18*(t-h)),
            (a+.058,h+.59*(t-h)),(a,t),(a*.61+f*.39,t+.36*(r-t)),
            (f+.016,t+.68*(r-t)),(f+.004,r-.014),(f,r-.002),(0,r)]
def pod(s,z,t):
    x,y=cat(profiles(z),t)
    # Keep a genuine cockpit opening forward of the headrest.
    return (s*x,y,z)
for s in sides:
    tag=side(s)
    for i,j,lo in [(0,12,pods),(12,17,pods[4:])]:
        longitudinal('Sculpted sidepod '+tag if i==0 else 'Engine cover and fin '+tag,
                     'Body_'+tag,lo,(j-i)*steps(4,3,1),lambda z,v:pod(s,z,lerp(i,j,v)),sideUV(s),(s,.35,0))
    longitudinal('Headrest fairing '+tag,'Silver',pods[:5],steps(8,5,2),
                 lambda z,v:V(pod(s,z,12)).lerp(V((s*(.203-.054*ease((z+.487)/.19)),.642+.057*ease((z+.532)/.23),z)),v),None,(0,1,0))
    # Tall but narrow radiator entry with a radiused silver surround and a recessed core.
    def mouth(a,r):
        return (s*(.432+r*.145*sp(cos(a),.46)),.448+r*.078*sp(sin(a),.46),-.652-.01*cos(a))
    # Link a continuous perimeter at the leading shoulder to its inner rolled lip.
    def inlet(u,v):
        a=u*tau
        out=V((s*(.407+.165*sp(cos(a),.5)),.445+.110*sp(sin(a),.52),-.625))
        inside=V(mouth(a,1))
        p=out.lerp(inside,v)
        p.z-=.014*sin(pi*v)
        return p
    grid('Radiator inlet lip '+tag,'Silver',steps(60,36,18),steps(7,4,2),inlet,aim=(0,0,-1))
    grid('Radiator intake tunnel '+tag,'Carbon',steps(52,32,16),5,
         lambda u,v:V(mouth(tau*u,1-v*.12))+V((0,-v*.03,.118*v)),
         lambda p,u,v:(u*5,v),aim=(s,0,-1))
    block('Radiator matrix '+tag,'Shadow',(s*.425,.415,-.523),(.342,.227,.024),.009)
    if DETAIL:
        for j in range(21):
            x=s*(.305+.0124*j)
            rod('Radiator fin','Graphite',(x,.328,-.541),(x,.508,-.543),.0012,5)
        for j in range(5):
            rod('Radiator rib','Satin',(s*.3,.36+.029*j,-.55),(s*.563,.36+.029*j,-.55),.0021,6)
    # The undercut sweeps inward below the impact tube.
    grid('Intake chin '+tag,'Body_'+tag,steps(18,11,6),steps(10,6,3),
         lambda u,v:(s*(.244+(.31-.206*v**1.6)*u),.37-.271*v,
                      -.65+.102*v-.014*sin(u*pi)),sideUV(s),aim=(0,0,-1))
    grid('Shoulder curl '+tag,'Silver',12,7,
         lambda u,v:(s*(.253+.33*u),.522+.03*sin(pi*u)+v*(.071-.038*u),-.66+.068*v**1.8+.014*(1-u)),aim=(0,.5,-1))
    grid('Intake end fillet '+tag,'Body_'+tag,10,6,
         lambda u,v:(s*(.564+.044*sin(u*pi/2)),.34+.185*v,-.665+.066*u),
         sideUV(s),aim=(s,0,-1))
    # Heat shielding at the outlet, engine cover catches and flush fasteners.
    grid('Cowl • outlet '+tag,'Shadow',steps(37,21,12),1,lambda u,v:V(pod(s,1.855,u*17)).lerp(V((0,.342,1.826)),v),aim=(0,0,1))
    pipe('Heat shield seam','Titanium',[pod(s,1.855,17*i/42) for i in range(43)],.0026,6)
    if DETAIL:
        for z in [-.304,.068,.362,.655,.944,1.241,1.49]:
            p=V(pod(s,z,10.75))
            oval('Quarter-turn catch','Aluminium',p,(.007,.003,.007),10)
            rod('Catch slot','Satin',p+V((-.003,.002,0)),p+V((.003,.002,0)),.00086,5)
        pipe('Fin lower seam','Graphite',[pod(s,.263+j*.032,13.8) for j in range(44)],.0015,5)
        pipe('Sidepod • parting line','Graphite',[pod(s,-.53+j*.037,9.86) for j in range(57)],.00096,5)
# Airbox with a volute lip, split internal runners and top TV pod.
section('03  •  Roll hoop, induction and TV pod')
boxStations=[(-.212,.109,.794,.92),(-.20,.12,.774,.941),(-.166,.123,.771,.952),
             (-.08,.129,.768,.963),(.086,.133,.767,.963),(.242,.125,.77,.96),
             (.359,.111,.788,.949),(.446,.056,.838,.926),(.48,.012,.863,.896)]
def air(s,z,v):
    w,b,h=sample(boxStations,z)
    t=pi*v
    return (s*w*sp(sin(t),.69),lerp(h,b,.5-.5*sp(cos(t),.68)),z)
for s in sides:
    tag=side(s)
    longitudinal('INEOS • airbox '+tag,'Markings',boxStations,steps(36,21,10),lambda z,v:air(s,z,v),
                 panel('Air'+tag,s,-.204,.437,.768,.961),(s,0,0))
    def inletEdge(u,v):
        p=V(air(s,-.212,u))
        return (p.x*(1-.12*v),.855+(p.y-.855)*(1-.16*v),p.z-.009*sin(pi*v))
    grid('Intake • rolled edge','Oxblood',steps(40,22,12),6,inletEdge,aim=(0,0,-1))
    grid('Plenum','Shadow',steps(32,20,10),4,lambda u,v:V(inletEdge(u,1)).lerp(V((0,.855,-.093)),v),
         aim=(0,0,-1))
    grid('Airbox • shadow stop','Shadow',steps(28,18,9),1,lambda u,v:V(inletEdge(u,1)).lerp(V((0,.85,-.167)),v)+V((0,0,.017)),aim=(0,0,-1))
    rod('Airbox splitter','Satin',(s*.021,.91,-.216),(s*.048,.792,-.214),.004,8)
    oval('Airbox • camera port','Satin',(s*.128,.872,-.06),(.007,.023,.073),steps(24,16,8))
    if DETAIL:
        oval('Lens','Glass',(s*.134,.873,-.088),(.003,.014,.014),14)
    # Neck of the intake joins the driver headrest.
    grid('Roll hoop shoulder','Silver',steps(26,16,7),steps(18,12,6),
         lambda u,v:(s*lerp(.198,.101,v)*(1-.23*u)-s*.016*sin(v*pi),.638+.17*v+.056*u,-.315+.267*u+.126*v**1.55),
         aim=(s,0,-.5))
    grid('Hoop front','Silver',steps(12,7,3),5,lambda u,v:(s*u*(lerp(.198,.101,v)-.016*sin(v*pi)),.638+.17*v,-.315+.126*v**1.55-.023*(1-u*u)),aim=(0,0,-1))
# Slotted TV camera mounting and glass.
slab('T-cam • pylons','Satin',[(-.157,.945),(-.121,1.021),(-.033,1.021),(-.063,.952)],0,.065,0,chamfer=.006)
block('T-cam • housing','Satin',(0,1.024,-.107),(.254,.034,.128),.016)
oval('T-cam • cap','Enamel',(0,1.035,-.118),(.123,.01,.065),steps(28,18,10))
for s in sides:
    block('T-cam • lateral fins','Carbon',(s*.123,1.019,-.096),(.011,.035,.102),.005)
    block('T-cam • capture window','Glass',(s*.068,1.023,-.172),(.034,.018,.004),.001)
    if DETAIL:
        for j in range(4):
            block('T-cam vent','Graphite',(s*.13,1.02,-.136+j*.018),(.001,.012,.009))
