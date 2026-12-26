"""RB20 • narrow low nose, open monocoque, twin shoulder channels and sidepods."""
section('01  •  Impact attenuator and monocoque')
# z, half beam, floor, crown, Lamé exponent.
stations=[
 (-3.089,.002,.054,.056,.77),(-3.085,.049,.052,.064,.74),(-3.078,.079,.052,.073,.68),
 (-3.067,.097,.052,.088,.55),(-3.051,.108,.054,.104,.47),(-3.026,.115,.057,.131,.423),
 (-3.002,.118,.065,.16,.401),(-2.981,.119,.072,.179,.397),(-2.949,.119,.078,.197,.39),
 (-2.897,.119,.084,.216,.39),(-2.817,.119,.095,.24,.423),(-2.712,.119,.127,.276,.459),
 (-2.585,.119,.182,.311,.426),(-2.43,.12,.225,.352,.44),(-2.254,.123,.246,.396,.454),
 (-2.061,.131,.247,.445,.466),(-1.93,.144,.239,.48,.478),
 (-1.823,.155,.222,.514,.49),(-1.638,.177,.192,.557,.46),(-1.413,.199,.151,.592,.47),
 (-1.25,.214,.124,.612,.49),(-1.13,.231,.112,.622,.49),(-1.045,.244,.10,.624,.49),(-.973,.251,.094,.621,.5)]
@lru_cache(None)
def cross(z):return sample(stations,z)
def fore(s,z,t):
    w,b,h,e=cross(z)
    return (s*w*sp(sin(t),e),lerp(b,h,.5+.5*sp(cos(t),e)),z)
def longitudinal(name,mat,zs,segments,fn,uv,aim,density=None):
    # Evaluate each interval separately to retain all measured knots.
    def skin(u,v):
        a=u*(len(zs)-1);j=min(int(a),len(zs)-2)
        return fn(lerp(zs[j][0],zs[j+1][0],a-j),v)
    return grid(name,mat,(len(zs)-1)*(density or steps(5,3,1)),segments,skin,uv,aim=aim)
def nose_at(s,z,t):
    x,y,z=fore(s,z,t)
    w,b,h,_=cross(z)
    # Measure the actual cross-section rather than linear angle at the sharp shoulder.
    distance=abs(x)+h-y
    if t>pi/2:
        # Continue around the underside in the same direction. The width
        # now decreases towards the centre line while arc length increases.
        half=.5*(h-b)
        distance=w+half+(half+.004)*(b+half-y+w-abs(x))/(w+half)
    return ((z+3.015)/2.042,.5+s*.494*distance/(w+h-b+.005))
def fairing_split(t):
    # The colour break is a continuous rolled edge. At the shoulders it
    # sweeps aft while the dark lower face runs down to the mainplane.
    a=abs(sin(t))**1.289
    return -2.986+.071*a+.181*ease((t-1.06)/1.99)
def fairing_z(u,t,cap):
    end=fairing_split(t)
    if cap:
        # Cosine spacing resolves the tight radius of the foremost shoe.
        return lerp(stations[0][0],end,1-cos(pi*.5*u))
    return lerp(end,-.973,u)
def fairing_uv(p,u,v):
    # One uninterrupted bias-cut ply moulded around the bottom of the nose.
    # Account for the changing slope so that the yarn is not stretched at
    # the transition from the vertical face onto the underside.
    x,y,z=p
    return (4.88*((y-.055)*.039+(z+3.089)*.055),
            13.19*(x+copysign(.46*max(0.,abs(x)-.097),x)))
for s in sides:
    circum=steps(84,52,30)
    def fore_angle(v):return pi*ease(v)
    grid('Nose • woven ramp '+side(s),'Carbon',steps(52,33,17),circum,
         lambda u,v:fore(s,fairing_z(u,fore_angle(v),True),fore_angle(v)),fairing_uv,aim=(s,0,-.25))
    grid('Nose wrap • '+side(s),'Nose',steps(186,108,60),circum,
         lambda u,v:fore(s,fairing_z(u,fore_angle(v),False),fore_angle(v)),
         lambda p,u,v:nose_at(s,p[2],fore_angle(v)),aim=(s,0,0))
    # Inner return below the cockpit and the two exposed chassis sides.
    tub=[(-.973,.251,.094,.621),(-.919,.261,.077,.614),(-.8,.273,.066,.622),
         (-.61,.279,.062,.632),(-.447,.279,.061,.669),(-.309,.283,.061,.708),(-.18,.285,.061,.733),(.058,.265,.056,.669),(.32,.216,.053,.512)]
    def cheek(z,v):
        w,y,h=sample(tub,z)
        return (s*(w-.056*(1-v)**6-.027*v**11),lerp(y,h,v),z)
    longitudinal('Tub • outer laminate','Navy',tub,steps(28,18,8),cheek,None,(s,0,0))
    longitudinal('Tub • inward sill','Navy',tub,7,lambda z,v:V(cheek(z,1)).lerp(V((s*.222,sample(tub,z)[2]-.01,z)),v),None,(0,1,0))
    longitudinal('Tub • inside','Carbon',tub,6,lambda z,v:(s*(.222+.006*(1-v)),lerp(.108,sample(tub,z)[2]-.01,v),z),planeUV(0),(-s,0,0))
    longitudinal('Keel • underside','Carbon',tub,5,lambda z,v:V(cheek(z,0)).lerp(V((0,sample(tub,z)[1],z)),v),planeUV(1),(0,-1,0))
    for z in (-1.884,-1.261,-.975):
        pipe('Nose • joint reveal','Satin',[fore(s,z,t*pi/55) for t in range(56)],.00046 if z<-1 else .0012,5)
    for z in [-2.397,-2.19,-2.041,-1.906,-1.558,-1.209]:
        p=V(fore(s,z,1.41))
        rod('Quick fastener','Graphite',p,p+V((s*.001,0,0)),.0053,10)
        disk('Quarter turn','Steel',p+V((s*.0011,0,0)),.0024,sign=s,n=6)
    if DETAIL:
        for j in range(6):
            z=-2.158+j*.023
            a=V(fore(s,z,1.14))
            oval('Cooling outlet','Duct',a,(.004,.011,.008),10)
block('Heel board','Carbon',(0,.097,-.503),(.427,.021,1.011),.008)
block('Instrument binnacle','Carbon',(0,.498,-.987),(.38,.21,.065),.021)
# Pressure instrumentation behind the race number, clear of the sponsor train.
for z,h,r in [(-1.673,.124,.005),(-1.601,.071,.006),(-1.565,.125,.0023),(-1.334,.02,.004)]:
    y=cross(z)[2]
    rod('Sensor base','Graphite',(0,y-.005,z),(0,y+.005,z),r*2.3,12)
    pipe('Pitot / telemetry mast','Satin',[(0,y,z),(0,y+.68*h,z-.006),(0,y+h,z-.01)],[r,r*.64,r*.45],10)
    if z==-1.673:
        rod('Pitot • probe','Steel',(0,y+h,z-.093),(0,y+h,z+.005),.003,10)
        rod('Pitot • sleeve','Graphite',(0,y+h,z-.052),(0,y+h,z+.004),.0044,10)
        for s in sides:
            rod('Pitot • foot bolt','Steel',(s*.038,y-.002,z-.033),(s*.038,y+.001,z-.033),.0033,8)
if DETAIL:
    # FIA electronics access hatch, pitot footplate and four countersunk bolts.
    def topNose(z,x,offset):
        w,b,h,e=cross(z)
        return (x,fore(1,z,asin((abs(x)/w)**(1/e)))[1]+offset,z)
    grid('Pitot • removable panel','Navy',10,9,
        lambda u,v:topNose(-1.758+.178*v,(u-.5)*.157,.00091),aim=(0,1,0))
    for x in [-.071,.071]:
        for z in [-1.749,-1.588]:
            a=V(topNose(z,x,.001))
            rod('Pitot • screw','Steel',a,a+V((0,.0017,0)),.0031,9)
            disk('Pitot • hex recess','Satin',a+V((0,.0018,0)),.0015,1,n=6)
    for s in sides:
        pipe('Nose • FIA joint',[ 'Satin','Graphite'][s>0],[fore(s,-1.713+.035*cos(i*pi/31),.68+.032*sin(i*pi/31)) for i in range(32)],.00081,5)
        # Recessed instrumentation in the upper suspension wake.
        rod('Forward camera • winglet','Carbon',(s*.112,.3,-1.731),(s*.196,.3,-1.731),.037,14,flat=.34)
        oval('Forward camera • fairing','Satin',(s*.192,.304,-1.731),(.022,.012,.042),steps(26,16,8))
        disk('Forward camera • lens','Glass',(s*.192,.302,-1.773),.004,2,n=12,sign=-1)
section('02  •  Cooling inlets and downwash ramps')
# z / outer width / maximum height / floor of undercut / inboard edge.
podStations=[(-.843,.597,.628,.381,.266),(-.788,.647,.633,.353,.256),(-.7,.688,.641,.326,.249),
 (-.555,.727,.662,.275,.238),(-.34,.753,.675,.221,.228),(-.073,.766,.653,.18,.216),
 (.154,.753,.625,.146,.20),(.368,.718,.584,.124,.19),(.612,.615,.453,.106,.176),
 (.833,.495,.329,.096,.174),(1.033,.381,.264,.081,.16),(1.221,.274,.176,.073,.15),
 (1.358,.171,.107,.069,.14)]
@lru_cache(None)
def podKnots(z):
    w,top,b,inner=sample(podStations,z)
    span=w-inner;h=top-b
    # Cross sections run from the shoulder valley, over the lip and deep
    # under the radiator mouth. The outer chine descends towards the axle.
    profile=[(0,.87),(.19,.929),(.424,.986),(.676,1),(.811,.987),(.921,.925),(.985,.815),
       (1,.699),(.992,.541),(.966,.398),(.858,.236),(.703,.128),(.52,.066),(.346,.02),(.118,.004),(0,.038)]
    return [(inner+span*x,b+h*y) for x,y in profile]
def pod(s,z,t):
    x,y=cat(podKnots(z),t*15)
    # Swept leading edge. The top shelf projects beyond the inlet face.
    over=(1-ease((z+.843)/.361))
    return (s*x,y,z+over*(.141*ease((t-.34)/.24)+.062*(1-ease((t-.05)/.18))))
def podUV(s):
    return lambda p,u,v:((p[2]+1.02)/2.4 if s<0 else (1.38-p[2])/2.4,.499-.492*podPrint(p,v))
def podPrint(p,v):
    # Stabilise the wordmark in side elevation. Gradually relax back to
    # arclength around the upper shelf and the lower carbon return.
    z=p[2]
    centre=.49-.086*(z+.041)
    f=.44+(centre-p[1])*1.29
    blend=ease((v-.205)/.125)*ease((.84-v)/.2)*ease((1.-z)/.47)
    return lerp(v,sat(f),blend)
for s in sides:
    k=side(s);paint='Body_'+k
    longitudinal('Sidepod • sculpted outer skin '+k,paint,podStations,steps(55,32,15),
        lambda z,t:pod(s,z,t),podUV(s),(s,0,0))
    longitudinal('Sidepod • radiator return','Carbon',podStations,4,
        lambda z,v:V(pod(s,z,0)).lerp(V(pod(s,z,1)),v),planeUV(0),(-s,0,0))
    for end in [-.843,1.358]:
        grid('Sidepod • termination','Duct' if end<0 else 'Carbon',steps(34,22,11),6,
             lambda u,v:V(pod(s,end,u*.48)).lerp(V(pod(s,end,1-.52*u)),v),
             planeUV(2) if end>0 else None,aim=(0,0,end))
    # Recess the dark radiator down and aft. A rounded intake rolls the blue
    # upper shelf into the duct, continuing to the outside of the monocoque.
    def mouth(u,v):
        return (s*(.275+.322*u-.021*v**3),.409+.128*v+.012*u+.012*u**8,-.737-.082*v+.046*u**5)
    grid('Cooling • horizontal slot','Duct',42,9,mouth,aim=(0,0,-1))
    for j in (0,1):
        pipe('Intake • return lip','Carbon',[mouth(i/42,j) for i in range(43)],.011 if not j else .008,steps(16,9,6),flat=.43)
    def inlet(u,v):
        # Sections measured from the dark roof of the horizontal inlet to
        # the upper edge of the cockpit. Rounded corners share their tangents.
        x=.263+.343*u
        p=cat([(-.803,.531),(-.838,.539),(-.859,.555),(-.869,.578),
               (-.86,.603),(-.819,.617),(-.774,.625),(-.684,.635),(-.58,.642)],v*8)
        dz=.073*u**5
        dy=.016*u**2+.007*sin(pi*u)-.037*u**9-.012*sin(pi*v)
        return (s*(x+.033*v*u**3),p.y+dy,p.x+dz)
    grid('Intake • cantilevered upper lip','Markings',steps(54,29,17),steps(36,22,12),inlet,
         lambda p,u,v:tile('Lip'+k,u if s<0 else 1-u,v),aim=(0,1,-1))
    grid('Intake • curved outer return','Navy',steps(24,15,8),steps(28,16,10),
         lambda u,v:V(inlet(1,v)).lerp(V(pod(s,-.835+.24*v,.321+.139*(1-v))),u)+V((s*.018*sin(pi*u),0,0)),
         None,aim=(s,.05,-.2))
    inner=[(s*.273,.286,-.707),(s*.32,.346,-.776),(s*.332,.489,-.85),(s*.308,.597,-.886),(s*.274,.61,-.891)]
    pipe('Vertical slot • jamb','Navy',path(inner),.011,steps(13,10,5),flat=.83)
    grid('Vertical radiator duct','Duct',4,20,lambda u,v:V((s*.26,.276+.338*v,-.712-.185*v)).lerp(cat(inner,v*4),u),aim=(0,0,-1))
    if DETAIL:
        for j in range(18):
            t=.037+.051*j
            rod('Intake • radiator strake','Satin',mouth(t,.04),mouth(t,.956),.00125,5)
        for z in [-.484,.134,.465,.762]:
            pipe('Removable panel • reveal','Navy',[pod(s,z,j/65) for j in range(57)],.00084,5)
            for t in [.108,.257,.625]:
                p=pod(s,z,t)
                oval('Panel • captive fastener','Graphite',p,(.0034,.0035,.0034),8)
        # Chassis-mounted mirror stay, fin and pressure tab.
        pipe('Mirror horizontal stay','Carbon',path([(s*.24,.653,-.861),(s*.313,.661,-.884),(s*.411,.656,-.878),(s*.552,.661,-.87)]),.013,13,flat=.23)
        # The sidepod pinstripe is part of its continuous painted surface.
        pipe('Pod shoulder • fence','Navy',path([(s*.37,.607,-.819),(s*.369,.621,-.719),(s*.365,.649,-.527)]),.011,10,flat=.46)
section('03  •  Power unit cover and intake')
# z / half-width / lower edge / shoulder / backbone height / backbone width
cover=[(-.331,.21,.227,.671,.716,.061),(-.273,.247,.172,.716,.813,.082),
       (-.198,.281,.146,.752,.852,.1),(-.098,.307,.133,.771,1.071,.115),
       (.069,.328,.11,.77,1.081,.101),(.254,.338,.105,.766,1.07,.079),
       (.458,.333,.103,.754,1.029,.047),(.695,.309,.112,.743,.968,.024),
       (.907,.271,.12,.716,.914,.014),(1.086,.231,.147,.689,.864,.009),
       (1.263,.203,.179,.634,.809,.006),(1.407,.188,.215,.564,.759,.005),
       (1.529,.169,.248,.523,.692,.004),(1.634,.152,.287,.481,.505,.003)]
@lru_cache(None)
def coverKnots(z):
    w,b,shoulder,h,f=sample(cover,z)
    # Coke-bottle flank and shoulder scallop; ridge is a separate fairing.
    return [(.094,b),(w*.65,lerp(b,shoulder,.11)),(w*.86,lerp(b,shoulder,.3)),
        (w*.973,lerp(b,shoulder,.56)),(w,lerp(b,shoulder,.77)),(w*.947,shoulder-.024),
        (w*.72,shoulder-.012),(lerp(f,w,.32),lerp(shoulder,h,.176)),
        (lerp(f,w,.13),lerp(shoulder,h,.419)),(f,lerp(shoulder,h,.81)),
        (f*.76,h-.008),(0,h)]
def cowling(s,z,t):
    x,y=cat(coverKnots(z),t*11)
    # Blend the longitudinal offset of the top inlet back into the
    # shoulder without stretching either of the two livery projections.
    z+=.131*ease((y-.675)/.272)*(1.-ease((z+.072)/.65))
    return (s*x,y,z)
def engineUV(s):
    # Keep an unprinted return below the body graphics. The projected
    # height alone can reverse at the flat shoulder and the rolled ridge.
    # Follow the surface distance there, matching both ends in each section.
    @lru_cache(None)
    def develop(u):
        f=u*(len(cover)-1);i=min(int(f),len(cover)-2)
        z=lerp(cover[i][0],cover[i+1][0],f-i)
        pts=[cowling(s,z,j/96) for j in range(97)]
        h=[(y-.335)/.768 if y>.483 else (y-.078)*(.148/.405)/.768 for x,y,q in pts]
        arc=[0.]
        for k in range(96):
            arc.append(arc[-1]+max(h[k+1]-h[k],.112*dist(pts[k],pts[k+1])/.768))
        return [lerp(h[0],h[-1],amount/arc[-1]) for amount in arc]
    def uv(p,u,v):
        band=develop(u)
        f=96*v;i=min(int(f),95)
        height=lerp(band[i],band[i+1],f-i)
        return ((p[2]+.48)/2.4 if s<0 else (1.92-p[2])/2.4,.502+.496*height)
    return uv
for s in sides:
    k=side(s)
    longitudinal('Power unit • cover '+k,'Body_'+k,cover,steps(48,27,14),
        lambda z,t:cowling(s,z,t),engineUV(s),(s,0,0))
    for z in [cover[0][0],cover[-1][0]]:
        grid('Cover • bulkhead','Duct',5,26,lambda u,v:(cowling(s,z,v)[0]*u,cowling(s,z,v)[1],z),aim=(0,0,z))
    rail=[(-.327,.212,.684,.038),(-.192,.248,.716,.066),(.042,.277,.746,.068),
          (.364,.309,.75,.072),(.728,.298,.741,.064),(1.003,.26,.722,.051),(1.106,.216,.707,.032),(1.166,.183,.687,.015)]
    def torpedo(z,v):
        x,y,r=sample(rail,z)
        a=v*tau
        return (s*(x+cos(a)*r),y+r*.637*sin(a),z)
    longitudinal('Shoulder • cooling fairing '+k,'Navy',rail,steps(35,21,10),torpedo,None,(-s,0,0))
    for i in [0,-1]:
        z,x,y,r=rail[i]
        oval('Shoulder • heat outlet' if i else 'Shoulder • additional intake','Duct',
             (x*s,y,z),(.976*r,.619*r,.015),steps(24,16,8))
        pipe('Cooling tunnel • edge','Navy',[torpedo(z,t/36) for t in range(36)],.003,7,closed=True)
    script=grid('ROKT • channel','Markings',16,9,lambda u,v:torpedo(-.117+.245*u,(v-.42)*.2),
         lambda p,u,v:tile('ROKT',u if s<0 else 1-u,v),aim=(s,0,0))
    # Place the script just clear of the rounded shell.
    for vert in script.data.vertices:vert.co.x+=s*.001
    if DETAIL:
        for j in range(8):
            z=.284+j*.045
            q=V(cowling(s,z,.588))
            pipe('Spine • cooling louvre','Shadow',path([q+V((s*.026,-.013,-.009)),q,q+V((-s*.025,.021,.006))],3),.0055,7,flat=.49,ref=(0,0,1))
        for z in [.077,.662,1.17]:
            pipe('Engine cover • joint','Satin',[cowling(s,z,.51+i*.49/43) for i in range(44)],.00084,5)
# Elliptical, broad roll-hoop inlet with a recessed carbon throat, internal
# splitters and projecting yellow lip. The mouth sits above the helmet.
def snorkel(t,z,w,h,y=.961):
    a=t*tau
    return (w*sp(cos(a),.72),y+h*sp(sin(a),.8),z+.131)
intake=[(-.268,.104,.081),(-.279,.109,.085),(-.278,.118,.095),(-.255,.124,.102),(-.183,.126,.112),(-.058,.124,.115),(.078,.116,.112),(.146,.096,.098)]
def duct(u,v):
    a=v*(len(intake)-1);j=min(int(a),len(intake)-2)
    return snorkel(u,*(lerp(x,y,a-j) for x,y in zip(intake[j],intake[j+1])))
grid('Airbox • rolled yellow entry','Sun',steps(62,40,24),steps(35,21,10),duct,aim=(-1,0,0))
grid('Airbox • inner skin','Carbon',steps(58,35,18),8,lambda u,v:snorkel(u,-.268+.094*v,.104-.014*v,.081-.017*v),
     lambda p,u,v:(u*4.86,v*.78),aim=(1,0,0))
oval('Airbox • plenum','Shadow',(0,.961,-.089),(.109,.086,.039),steps(26,18,12))
for s in sides:
    rod('Roll hoop • divider','Satin',(s*.049,.882,-.105),(s*.013,1.042,-.105),.002,9)
    pipe('Intake • lower buttress','Sun',path([(s*.074,.647,-.136),(s*.076,.779,-.115),(s*.074,.884,-.084)]),.031,steps(22,14,8),flat=1.75,ref=(0,0,1))
    # Lower mouth pillars meet a transverse saddle on the bulkhead.
    oval('Airbox • saddle','Navy',(s*.079,.672,-.143),(.081,.042,.072),steps(24,16,10))
    oval('Airbox • onboard pod','Satin',(s*.122,.937,.137),(.026,.022,.115),steps(22,16,8))
    rod('Camera • lens','Glass',(s*.126,.937,.032),(s*.126,.937,.024),.011,10)
block('T-cam • support','Satin',(0,1.108,.022),(.052,.09,.104),.016)
block('T-cam • transverse housing','Satin',(0,1.158,.024),(.267,.036,.102),.021)
for s in sides:
    oval('Camera • end housing','Enamel',(s*.128,1.159,.024),(.016,.018,.052),16)
    rod('Camera • lens bezel','Graphite',(s*.098,1.157,-.026),(s*.098,1.157,-.037),.016,12)
    disk('Camera • optical window','Glass',(s*.098,1.157,-.0374),.012,axis=2,sign=-1,n=16)
    rod('GPS aerial','Satin',(s*.047,1.175,.031),(s*.047,1.197,.031),.0056,8)
