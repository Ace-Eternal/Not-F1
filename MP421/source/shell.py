# MP4-21. Station coordinates below are in metres in Vale Dourado's road frame.
# The nose is a single continuous skin across both shoulders. At the scuttle
# its centre is cut back to make room for the fixed dash and steering column.
section('01  •  Monocoque and nose')
def flankUV(s):
    return lambda p,u,v:((p[2]+.55 if s<0 else 1.65-p[2])/2.2,p[1]/1.1)
def deckUV(p,u,v):return ((p[2]+.5)/1.64,abs(p[0])/.82)
def rivet(p,axis=1,sign=1,r=.004):
    if not DETAIL:return
    a=V((axis==0,axis==1,axis==2))*sign
    rod('Quarter turn • head','Titanium',V(p)-a*.002,V(p)+a*.001,r,steps(16,9,6))
    if FINE:disk('Quarter turn • recess','Shadow',V(p)+a*.0011,r*.41,axis,n=6,sign=sign)
def seam(name,mat,pts,r=.001):
    if DETAIL:pipe(name,mat,pts,r,steps(8,5,4))
# longitudinal, maximum half width, top, underside, bottom half width fraction
noseStations=[
 (-2.639,.005,.221,.208,.79),(-2.637,.036,.233,.201,.8),(-2.631,.056,.243,.193,.84),
 (-2.613,.072,.251,.186,.89),(-2.563,.079,.274,.189,.87),(-2.46,.08,.321,.213,.81),
 (-2.315,.083,.381,.253,.78),(-2.11,.094,.45,.292,.72),(-1.94,.113,.495,.312,.71),
 (-1.77,.143,.543,.309,.73),(-1.602,.16,.58,.292,.72),(-1.393,.17,.605,.272,.725),
 (-1.195,.189,.626,.249,.74),(-1.01,.203,.638,.219,.77),(-.87,.224,.64,.175,.78),
 (-.75,.242,.638,.119,.74),(-.63,.265,.632,.082,.78),(-.48,.292,.63,.067,.81),
 (-.31,.306,.624,.066,.86),(-.122,.313,.62,.066,.85),(.056,.295,.628,.066,.8),(.25,.262,.58,.066,.77)]
@lru_cache(None)
def fore(z):
    w,t,b,l=sample(noseStations,z)
    q=t-b
    return [(0,t),(.42*w,t-.003*q),(.76*w,t-.012*q),(.898*w,t-.026*q),
      (.964*w,t-.056*q),(.995*w,t-.103*q),(1.013*w,t-.166*q),(1.018*w,t-.26*q),
      (1.016*w,t-.43*q),(.996*w,t-.59*q),(.955*w,t-.754*q),
      (.898*w,t-.88*q),((.89+l)*w*.5,t-.946*q),(l*w,b+.014*q),
      (.81*l*w,b+.002*q),(.42*l*w,b),(0,b)]
def hull(z,t):
    pts=fore(z);x,y=cat(pts,abs(t))
    # The nose has a narrow waist behind its suspension pick-ups. The
    # scuttle broadens at the top before the inner duct wall flares outward.
    if -1.42<z<-.625:
        width=ease((z+1.42)/.314)*ease((-.625-z)/.277)
        limit=.163+.021*ease((z+1.083)/.42)
        profile=ease((abs(t)-4.31)/2.58)*ease((15.3-abs(t))/3)
        x-=width*profile*max(0,x-limit)
    return (copysign(x,t),y,z)
def hullUV(p,u,v):
    t=abs(lerp(-16,16,v));z=p[2]
    # Keep the catmull spans around the shoulder optically constant.
    a=sample([(0,0),(1,.075),(2,.129),(3,.15),(4,.163),(5,.179),(6,.20),(7,.238),(8,.305),(9,.37),(10,.432),(11,.487),(12,.524),(13,.552),(14,.57),(16,.615)],t)[0]
    # Project the side logo in elevation to compensate for the varying
    # depth of the safety cell. Preserve the continuous upper paint seam.
    if t>6 and z>-1.51:
        a=lerp(a,.289+(.474-p[1]),ease((t-6)/1.19)*ease((z+1.51)/.24)*ease((13-t)/2))
    return ((z+2.7)/2.5,.5+copysign(a/1.25,p[0]))
def noseZ(u):return -2.639+1.889*(.14*u+.86*u**1.55)
grid('Long keel • nose and forward tub','Nose',steps(180,118,64),steps(128,96,48),
     lambda u,v:hull(noseZ(u),lerp(-16,16,v)),hullUV,aim=(0,1,0))
# Flush oblong inlet and a rounded wraparound lip at the front of the nose.
def muzzle(a,rx,ry,z):
    return V((rx*sp(cos(a),.71),.214+ry*sp(sin(a),.83),z+.0018*cos(a)**2))
for i,(mat,A,B) in enumerate([
 ('Signal',(.065,.029,-2.623),(.049,.022,-2.636)),
 ('Signal',(.049,.022,-2.636),(.039,.012,-2.641)),
 ('Graphite',(.039,.012,-2.641),(.036,.009,-2.642)),
 ('Blackout',(.036,.009,-2.642),(.0001,.0001,-2.641))]):
    grid('Nose • intake lip '+str(i),mat,steps(64,40,22),3,lambda u,v:muzzle(tau*u,*A).lerp(muzzle(tau*u,*B),v),aim=(0,0,-1))

for z in (-1.659,-.934):
    seam('Monocoque • split line','Graphite',[hull(z,i/4) for i in range(-57,58)],.00077)
for s in sides:
    # Two polygonal access panels below the walking figure and the two
    # inspection plugs either side of the race number, on the rolled deck.
    if DETAIL:
        for pts in [
            [(-1.172,2.19),(-1.143,1.51),(-1.146,1.16),(-1.218,.43),(-1.261,.39),
             (-1.313,1.25),(-1.311,1.68),(-1.27,2.13),(-1.172,2.19)],
            [(-1.425,3.74),(-1.42,2.48),(-1.432,1.84),(-1.457,1.51),(-1.505,1.51),
             (-1.537,1.93),(-1.548,2.44),(-1.548,3.74),(-1.534,4.34),(-1.437,4.34),(-1.425,3.74)]
        ]:
            points=[hull(a,s*b) for a,b in (cat(pts,i/5) for i in range(5*(len(pts)-1)+1))]
            seam('Scuttle • inspection cover','Steel',points,.00083)
        for z in (-1.159,-1.303):rivet(hull(z,1.411*s),r=.0031)
    # The sides of the opening narrow behind the driver's shoulders.
    def lip(z):
        r=sample([(-.75,.19),(-.68,.218),(-.48,.228),(-.34,.23),(-.18,.222),(-.122,.207),(-.089,.197),(0,.08),(.084,.009),(.25,.002)],z)[0]
        return V((s*r,fore(z)[0][1],z))
    def sideSkin(z,t):
        if t<3:
            q=lip(z);p=V(hull(z,s*3));return q.lerp(p,t/3)
        return hull(z,t*s)
    grid('Safety cell • '+side(s),'Nose',steps(82,43,23),steps(64,48,26),
         lambda u,v:sideSkin(-.75+u,16*v),lambda p,u,v:hullUV(p,u,.5+.5*s*v),aim=(s,0,0))
    grid('Cockpit liner • twill','Carbon',steps(52,28,15),12,
         lambda u,v:lip(-.75+.85*u)+V((s*(.006*sin(pi*v)-.029*v**5),-.468*v,0)),planeUV(0),aim=(-s,0,0))
    pipe('Coaming • rolled bead','Satin',[lip(-.75+.843*i/60) for i in range(61)],.0045)
    pipe('Coaming • edge highlight','Silver',[lip(-.75+.83*i/60)+V((s*.004,.0012,0)) for i in range(61)],.0021)
    for z in (-.715,-.648,-.492,-.323,-.175):rivet(lip(z)+V((s*.012,-.001,0)))
    for z,t in [(-1.693,1.4),(-1.275,1.7),(-1.59,1.7),(-.957,1.15)]:rivet(hull(z,t*s))
    # Open-wheel front bulkhead access panel
    oval('Pick-up blister','Silver',(s*.151,.398,-1.549),(.042,.104,.146),steps(30,16,9))
    oval('Damper aperture','Shadow',(s*.169,.533,-1.536),(.011,.022,.038),steps(24,16,9))
    pipe('Steering arm fairing','Silver',path([(s*.137,.434,-1.715),(s*.187,.418,-1.71),(s*.251,.405,-1.687)]),[.054-(.038*i/steps(10,6,2)) for i in range(steps(10,6,2)+1)],flat=.64)
grid('Cabin • forward bulkhead','Carbon',20,16,lambda u,v:((u-.5)*.346,.46+.162*v,-.755),planeUV(2),aim=(0,0,1))
# Pitot, upper and static ports under the green rubber transit cap.
rod('Pitot • socket','Graphite',(0,.56,-1.652),(0,.576,-1.652),.018,flat=.557,ref=(1,0,0))
rod('Pitot • seal','Steel',(0,.576,-1.652),(0,.581,-1.652),.016,flat=.56,ref=(1,0,0))
rod('Pitot • polished mast','Silver',(0,.577,-1.652),(0,.716,-1.652),[.016,.013],22,flat=.365,ref=(1,0,0))
for y,l,r in [(.699,.083,.011),(.655,.046,.011)]:
    rod('Pitot • pressure channel','Emerald',(0,y,-1.657-l),(0,y,-1.648),[r,r+.003],18)
    disk('Pitot • cover end','Emerald',(0,y,-1.6572-l),r*.69,2,sign=-1,n=15)
block('Pitot • cover','Emerald',(0,.676,-1.671),(.024,.063,.032),.007)
block('Pitot • retaining tape','Enamel',(0,.68,-1.662),(.026,.011,.049),.004)
section('02  •  Twin side radiators')
# A non-elliptical intake with a narrow floor and deeply rolled upper lip.
# Sections are ordered from inboard roof to outboard, then back along floor.
podStations=[
 (-.46,.24,.657,.636,.214,.268),(-.413,.247,.678,.629,.187,.227),
 (-.313,.253,.687,.617,.148,.168),(-.164,.245,.692,.602,.124,.126),
 (.015,.22,.69,.575,.113,.096),(.242,.203,.659,.543,.112,.08),
 (.416,.191,.62,.514,.117,.072),(.595,.161,.561,.482,.123,.065),
 (.749,.132,.482,.431,.126,.06),(.893,.115,.404,.37,.125,.05),
 (1.052,.1,.328,.337,.114,.045),(1.183,.081,.257,.308,.115,.038),
 (1.34,.073,.198,.28,.11,.036)]
@lru_cache(None)
def podProfile(z):
    a,b,y,l,cut=sample(podStations,z);w=b-a;h=y-l
    return [(a-.042,y-.018),(a+.09*w,y-.002),(a+.32*w,y+.002),
        (a+.63*w,y+.004),(a+.803*w,y+.001),(a+.91*w,y-.012),
        (b-.009,y-.035),(b,y-.075),(b-.004,y-.25*h),
        (b-.018,y-.398*h),(b-cut*.51,y-.592*h),(b-cut*.876,y-.754*h),
        (b-cut,y-.846*h),(b-cut-.012,l+.026),(b-cut-.054,l+.006),
        (a+.21*w,l),(a-.047,l+.022),(a-.051,l+.37*h),(a-.05,l+.68*h),(a-.042,y-.018)]
def pod(s,z,t):
    x,y=cat(podProfile(z),t)
    # Sweep the bottom of the lip backwards in plan.
    return V((s*x,y,z+(.179*sat((.596-y)/.431)**1.66+.021*(x-.33))*ease((.127-z)/.587)))
for s in sides:
    mat='Body_'+side(s)
    for t0,t1,material,uv,aim in [(0,6,'Deck_'+side(s),deckUV,(0,1,0)),(6,16,mat,lambda p,u,v:flankUV(s)((p[0],p[1],-.46+1.8*u),u,v),(s,-.2,0)),(16,19,'Satin',None,(-s,0,0))]:
        grid('Sidepod • '+side(s)+' '+material,material,steps(112,67,31),steps(6,4,2)*(t1-t0),
            lambda u,v:pod(s,-.46+1.8*u,lerp(t0,t1,v)),uv,aim=aim)
    def mouth(t):
        if t<16:return pod(s,-.46,t)
        return pod(s,-.46,16).lerp(pod(s,-.46,0),(t-16)/3)
    arch=[(.186,.573),(.256,.573),(.345,.572),(.456,.572),(.531,.57),(.555,.565),
        (.567,.541),(.573,.507),(.555,.464),(.531,.427),(.491,.385),(.437,.344),
        (.384,.302),(.347,.266),(.319,.243),(.273,.24),(.214,.27),(.185,.372),(.18,.531),(.186,.579)]
    def collar(t,q):
        p=V(mouth(t));x,y=cat(arch,t)
        # The inboard lip on the real car blends into the wall under
        # the mirror rather than terminating in a vertical rectangular cut.
        advance=ease((.37-x)/.159)
        target=V((s*x,y+advance*.018,-.46+.156*sat((.562-y)/.303)**1.7-advance*(.253-.173*ease((y-.285)/.22))))
        # Roll the plated skin around the cut edge, tangent to the roof.
        dz=V((0,0,-.061))
        return cat([p,p+dz*.398,p.lerp(target,.322)+dz*.812,p.lerp(target,.755)+dz*.893,target+dz*.606,target+dz*.23,target],6*q)
    # Project the ink on the existing curved surface. A second curved
    # decal sheet would intersect the original at oblique viewing angles.
    def inletUV(p,u,v):
        # A plan projection would fold the letters over the rounded
        # edge. Use physical coordinates on the nearly vertical band.
        a=(abs(p.x)-.329)/.217
        return tile('Intake',a if s<0 else 1-a,(p.y-.587)/.033)
    grid('Radiator • polished bellmouth','Markings',steps(190,114,57),steps(32,19,11),
         lambda u,v:collar(19*u,v),inletUV,aim=(0,0,-1))
    # Inner carbon wall and the arc of the metallic undercut turn back
    # into the side of the safety cell at the bottom of the opening.
    grid('Sidepod • lower return','Silver',steps(36,22,12),9,
         lambda u,v:V(collar(12.2+u*4.06,.32)).lerp(V((s*(.32-.079*u),.255-.087*u,-.426-.068*u)),v),
         aim=(s,0,0))
    def duct(t,q):
        p=V(collar(t,1));return p.lerp(V((p.x*.95,p.y*.873+.043,-.135)),q)
    # Carbon intake faces sit just inside the lip and shield the inner tub.
    def occlude(u,v):
        edge=V(collar(u*19,.964))
        return edge.lerp(V((s*.369,.435,-.233)),v)+V((0,0,.024*sin(pi*v)))
    grid('Radiator • recess','Blackout',steps(120,76,38),8,occlude,aim=(0,0,-1))
    pipe('Radiator • shadowline','Satin',[collar(i*19/123,.97) for i in range(123)],.0024,6,closed=True)
    grid('Radiator • recessed duct','Blackout',steps(114,76,38),8,lambda u,v:duct(u*19,v),planeUV(0),aim=(-s,0,0))
    grid('Oil cooler • backing','Blackout',steps(114,76,38),3,lambda u,v:duct(u*19,1).lerp(V((s*.438,.415,-.133)),v),aim=(0,0,-1))
    if DETAIL:
        for i in range(steps(35,17,8)):
            x=.312+i*.205/steps(35,17,8)
            rod('Oil cooler • fin','Blackout',(s*x,.316+.18*(x-.43),-.14),(s*x,.505,-.14),.001,4)
    # Pinstripe continues up from the scuttle and across to the red
    # line on the roof of the radiator. Follow its compound curvature.
    def stripeArc(u,v):
        shoulder=V(hull(-.961,s*(3.61+v*.97)))
        edge=pod(s,-.46+.237*u,1.79+v*.287)
        return cat([shoulder,V(hull(-.759,s*(3.51+v*.96))),
             V((s*(.256+v*.02),.633-v*.011,-.65)),
             V((s*(.288+v*.017),.639-v*.006,-.539)),
             V((s*(.303+v*.02),.644,-.454)),edge],5*u)
    for name,mat,w,h in [('border','Enamel',1,.0),('vermilion','Signal',.454,.0013)]:
        grid('Scuttle • '+name,mat,steps(53,31,12),5,
             lambda u,v:stripeArc(u,(v-.5)*w+.5)+V((s*.62*h,h,.0)),aim=(s,1,0))
    for z in (-.161,.38,.763):
        seam('Radiator cover • fastener line','Graphite',[pod(s,z,i/6) for i in range(2,88)],.00067)
    for z in (-.175,.118,.381,.652):
        for t in (4.7,8.2,12.3):rivet(pod(s,z,t),1 if t<6 else 0,1 if t<6 else s,.003)
section('03  •  Roll hoop, airbox and engine cover')
coverStations=[
 (.045,.073,1.004,.199,.609),(.096,.079,1.006,.211,.604),(.215,.082,1.006,.227,.596),
 (.373,.071,1.003,.239,.587),(.50,.059,.989,.249,.55),(.673,.05,.942,.237,.502),
 (.865,.042,.854,.221,.475),(1.052,.032,.764,.199,.424),
 (1.27,.019,.661,.148,.394),(1.434,.011,.585,.126,.366),(1.558,.006,.53,.11,.342),
 (1.68,.004,.484,.095,.311),(1.79,.003,.419,.084,.287)]
@lru_cache(None)
def spine(z):
    w,h,b,l=sample(coverStations,z);g=h-l
    front=ease((.468-z)/.254)
    belly=max(.104,l-.322,.105+.174*ease((z-1.07)/.529))
    return [(0,h),(.37*w,h-.003),(.66*w,h-.011),(.86*w,h-.025),(.99*w,h-.064),
        (1.06*w,h-.28*g),(w*1.18,h-.44*g),(w*1.21*(1-.28*front)+.013,h-.536*g),
        (w*1.35+.022,h-.65*g),(.73*b,h-.813*g),(b,l),(.89*b,lerp(l,belly,.42)),(.49*b,lerp(l,belly,.89)),(0,belly)]
def cover(s,z,t):
    x,y=cat(spine(z),t)
    return V((x*s,y,z))
for s in sides:
    grid('Dorsal • plated spine '+side(s),'Body_'+side(s),steps(150,89,39),steps(72,45,25),
         lambda u,v:cover(s,.045+1.745*u,2.33+10.67*v),flankUV(s),aim=(s,.25,0))
    grid('Dorsal • fluorescent pinstripe','Signal',steps(150,89,39),steps(9,6,3),
         lambda u,v:cover(s,.045+1.745*u,2.33*v),aim=(0,1,0))
    for z in (.399,1.224):
        seam('Engine cover • split','Graphite',[cover(s,z,i/8) for i in range(9,85)],.00072)
        for i in [5,7,8.8]:rivet(cover(s,z,i),0,s,.0033)
    # Shoulder rounding into the narrow, upright rear cushion.
    def bustle(u,v):
        z=-.083+u*.544
        end=ease((z+.083)/.136)*ease((.461-z)/.253)
        r=.113+.075*end+.033*sin(u*pi)
        return (s*r*sp(sin(v*tau),.74),.605+(.077+.083*end)*sp(cos(v*tau),.82),z)
    grid('Survival cell • shoulder','Silver',steps(50,32,15),steps(60,36,18),bustle,aim=(0,-1,0))
    grid('Hugo Boss • head rest plaque','Markings',24,7,
        lambda u,v:V(bustle(.187+.243*(u if s<0 else 1-u),.22-.056*v))+V((s*.0015,.002,0)),
        lambda p,u,v:tile('Boss',u,v),aim=(s,1,0))
    oval('Hoop • lifting point','Duct',(s*.082,.788,.119),(.007,.027,.038),steps(22,16,9))
# Raised headrest is aft of the driver; a chrome welt follows its arch.
def rest(a,k):
    return V((.112*k*sp(cos(a),.87),.693+.10*k*sp(sin(a),.82),-.085-.013*(1-k*k)))
grid('Headrest • high back','Satin',steps(62,40,21),11,lambda u,v:rest(tau*u,.995*v+.005),aim=(0,0,-1))
grid('Headrest • metal return','Silver',steps(62,40,21),13,lambda u,v:rest(tau*u,1+v*.15)+V((0,0,.123*v*v)),aim=(s,0,0))
pipe('Headrest • piping','Silver',[rest(tau*i/64,1) for i in range(64)],.0056,9,closed=True)
def scoop(t):
    return V((.054*sp(sin(t),.79)*(1-.345*cos(t)),.914+.075*sp(cos(t),.72),.02+.004*cos(t)))
def intake(u,v):
    a=tau*u;sn=sin(a);cs=cos(a)
    base=scoop(a);b=cover(-1 if sn<0 else 1,.045,6.52*(1-cs)/2)
    if cs<-.66:b.x*=sat(abs(sn)/.751)
    return cat([b,base+V((.012*sn,.011*cs,.009)),base+V((.008*sn,.007*cs,-.002)),base,base+V((-.005*sn,-.005*cs,.009))],v*4)
grid('Airbox • roll over lip','Silver',steps(100,64,38),steps(24,13,8),intake,aim=(0,0,-1))
grid('Airbox • deep throat','Blackout',steps(100,64,38),16,lambda u,v:V(intake(u,1)).lerp(V((0,.898,.23)),v),aim=(0,1,-1))
rod('Aerial • mount','Signal',(0,1,.088),(0,1.012,.088),.034,16)
oval('Hoop • blanking plug','Enamel',(0,1.023,.088),(.027,.016,.052))
disk('Camera bracket • star','Markings',(0,1.031,.054),.017,2,lambda p,u,v:tile('Horn',.5-p.x/.034,.5+(p.y-1.031)/.034),sign=-1)
for s in sides:
    # Deep carbon lining masks the open roll hoop neck.
    oval('Airbox • light trap','Blackout',(0,.913,.051),(.052,.076,.013))
    # 2006 outboard horns, mounted just aft of the duct.
    def horn(u,v):
        q=V((s*(.063+.243*u),.793+.089*u+.012*u**6+.004*sin(v*pi),.128+.241*v-.018*u))
        return q
    grid('Airbox • Viking wing','Silver',steps(34,20,9),10,horn,aim=(0,1,0))
    pipe('Horn • front radius','Silver',[horn(i/26,0) for i in range(27)],.006,9)
    grid('Horn • curved end fence','Silver',steps(24,14,8),11,lambda u,v:horn(1,u*(1-.187*v)+.019*v)+V((s*.005*v,v*(.123-.037*u)*(.7+.3*sin(pi*u**.42)),.015*v)),aim=(s,0,0))
    seam('Horn • red top','Signal',[horn(1,.813*i/27+.019)+V((s*.005,(.123-.037*i/27)*(.7+.3*sin(pi*(i/27)**.42)),.015)) for i in range(28)],.0016)
section('04  •  Radiator outlets and exhausts')
for s in sides:
    # Outboard chimney supports flare behind the shoulders.
    def riser(u,v):
        q=cat([(.268,.586,.142),(.329,.651,.218),(.377,.714,.348),(.408,.69,.516),(.45,.648,.63),(.514,.588,.661)],u*5)
        return V((s*(q.x+.024*sin(v*pi)),q.y+.011*sin(v*pi),q.z+.191*v))
    grid('Shoulder • rising strake','Enamel',steps(55,33,16),12,riser,aim=(s,1,0))
    pipe('Strake • polished trim','Silver',[riser(i/36,0) for i in range(37)],.004,9)
    # Cooling gills take their colour from the same projected artwork as
    # the clamshell. Each has a carbon underside and a dark recessed slot.
    for i in range(5):
        z0=.034+i*.069
        def gill(u,v):
            z=z0+.071*v+.023*u
            p=pod(s,z,1.53+3.21*u)
            return p+V((0,.002+(.025+.004*i)*v**1.4*(.27+.73*sin(pi*u)**.7),0))
        grid('Gill • swept lip','Deck_'+side(s),steps(24,16,7),8,gill,deckUV,aim=(0,1,0))
        grid('Gill • slot','Duct',steps(24,16,7),2,lambda u,v:gill(u,1).lerp(pod(s,z0+.071+.023*u,1.53+3.21*u),v),aim=(0,0,1))
        for u in (0,1):rod('Gill • bridge','Graphite',gill(u,0),gill(u,1),.0025,5)
    # Slashed chimney with a deep carbon insert.
    def chimney(u,v):
        a=u*tau;z=.016+.148*sin(a)+.196*v+.004*cos(a)
        x=.479+.062*cos(a)+.095*v
        return V((s*x,.487+.204*v+.003*sin(a)*v+.026*v*(1-v),z))
    # Small red return at the back of the radiator shoulder.
    def bridge(u,v):
        start=pod(s,-.301,2.982+.202*v)
        end=chimney(.502+.012*v,.957)
        return start.lerp(end,u)+V((s*.012*sin(pi*u),.016*sin(pi*u),.112*sin(pi*u)))
    grid('Chimney • inner shield','Silver',steps(28,18,10),8,bridge,aim=(0,1,0))
    pipe('Chimney • red welt','Signal',[bridge(i/32,.413) for i in range(33)],.0049,9)
    grid('Chimney • sculpted exit','Silver',steps(81,45,25),steps(18,12,6),chimney,aim=(-s,0,0))
    grid('Chimney • dark throat','Shadow',steps(81,45,25),5,lambda u,v:chimney(u,1).lerp(V((s*.566,.654,.209)),v),aim=(0,1,0))
    grid('Chimney • throat','Carbon',steps(81,45,25),9,lambda u,v:chimney(u,1).lerp(V((s*.538,.562,.208)),v),planeUV(1),aim=(s,1,0))
    pipe('Chimney • rim','Silver',[chimney(i/64,1) for i in range(64)],.003,7,closed=True)
    # Heat shield and blue/gold bands on the thin-walled headers.
    def shield(u,v):
        a=tau*u
        return V((s*(.282+.098*cos(a)*(.87+.19*v)),.459+.087*sin(a)+.056*v-.06*v*v,.615+.34*v+.096*v*sin(a)))
    grid('Exhaust • carbon cowl','Carbon',steps(72,39,21),12,shield,planeUV(0),aim=(-s,0,0))
    grid('Exhaust • outlet shadow','Duct',steps(72,39,21),3,lambda u,v:shield(u,1).lerp(V((s*.282,.45,.925)),v),aim=(0,0,1))
    def exhaust(d):return V((s*(.281+.032*d),.434+.069*d,.801+.329*d))
    for a,b,mat in [(0,.655,'Inconel'),(.655,.715,'Titanium'),(.715,.763,'Cobalt'),(.763,.873,'Titanium'),(.873,.943,'Inconel'),(.943,.973,'Cobalt'),(.973,1,'Steel')]:
        rod('V8 • welded collector',mat,exhaust(a),exhaust(b),.045,steps(48,26,14),cap=False)
    rod('V8 • throat','Shadow',exhaust(1),exhaust(.62),.0427,steps(48,26,14),cap=False)
    pipe('Exhaust • rolled tip','Titanium',[exhaust(1)+V((.044*cos(tau*i/42),.044*sin(tau*i/42),-.009*sin(tau*i/42)-s*.004*cos(tau*i/42))) for i in range(42)],.0016,6,closed=True)
    # Floating two-element side wing, and the fence over the coke bottle.
    def shelf(u,v):
        return V((s*(.408+.244*u+.034*v),.571+.060*v+.016*sin(pi*v)+.026*(2*u-1)**4,.435+.289*v+.115*u))
    for j in range(2):
        grid('Shoulder wing • '+str(j),'Silver',steps(32,21,12),12,lambda u,v:shelf(u,j*.53+v*.47),aim=(0,1,0))
    for u in (0,1):
        grid('Shoulder • end fence','Silver',15,5,lambda a,v:shelf(u,a)+V((0,v*.031*(1-.47*a),0)),aim=(s,0,0))
    for v in (0,.53,1):
        pipe('Shoulder • flow edge','Silver',[shelf(i/36,v) for i in range(37)],.0024,7)
    rod('Shoulder • bracket','Carbon',(s*.51,.338,.65),shelf(.47,.53),.028,flat=.21,ref=(1,0,0))
    slab('Chimney • lower post','Carbon',[(.791,.087),(.79,.422),(.919,.403),(.927,.087)],s*.476,.018,chamfer=.005)
    def sweep(u,v):return V((s*(.322+.379*u),.351+.045*v+.019*sin(pi*u)+.043*(1-u)+.022*sin(pi*v),.316+.453*u+.306*v))
    grid('Pod • swept blade','Silver',steps(38,22,9),10,sweep,aim=(0,1,0))
    for v in (0,1):
        pipe('Pod • rolled edge','Silver',[sweep(i/36,v) for i in range(37)],.0028,7)
    rod('Winglet • lower stay','Carbon',(s*.475,.348,.874),sweep(.51,.696),.009,9,flat=.41)
    slab('Pod • trailing fence','Silver',[(.77,.355),(.866,.377),(1.028,.496),(1.073,.497),(1.075,.391)],s*.701,.006,chamfer=.002)
    pipe('Pod • rocket red accent','Signal',[sweep(u/50,.2+.392*sin(u*pi/50)) for u in range(51)],[.001+.009*sin(pi*i/50) for i in range(51)],8,flat=.32)
