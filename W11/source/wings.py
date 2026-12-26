# W11 04 | Five-element front assembly.
section('04  •  Front wing • five elements')
def foil(name,mat,fn,nx,nt,thick,uv=None):
    """Pressure and suction surfaces meeting at the trailing edge."""
    def skin(u,t,side):
        x,y,z=fn(u,t)
        d=thick*(.035+.965*sqrt(max(0,t))*(1-t)*2.59)
        return (x,y+side*.5*d,z)
    for sign in ([1,-1] if DETAIL else [1]):
        grid(name+(' • crown' if sign>0 else ' • return'),mat if sign>0 else 'Carbon',nx,nt,
             lambda u,t:skin(u,.5-.5*cos(t*pi),sign),uv if sign>0 else planeUV(1),aim=(0,sign,0))
    if DETAIL:
        for i in (0,1):
            grid(name+' • tip','Satin',nt,1,lambda t,v:skin(i,.5-.5*cos(t*pi),v*2-1),aim=(copysign(1,fn(i,.5)[0]-fn(1-i,.5)[0]),0,0))
def mainplane(x,t):
    p=abs(x)
    z=-3.125+.052*(p/.26)**1.5+(.315-.122*ease((p/.26-.69)/.31))*t
    y=.075+.041*t**1.8-.007*sin(t*pi)+.01*(p/.26)**1.7
    return x,y,z
foil('Neutral section','Silver',lambda u,v:mainplane(.52*u-.26,v),steps(32,18,8),steps(16,10,5),.019)
pipe('Neutral section • carbon nose','Carbon',[mainplane(.26*(j/24-1),0) for j in range(49)],.005,8)
for s in sides:
    tag=side(s)
    slab('Nose mounting leg','Silver',[(-2.936,.226),(-2.807,.219),(-2.787,.132),(-2.811,.104),(-2.926,.09)],s*.069,.013,chamfer=.004)
    slab('Nose mounting • core','Satin',[(-2.916,.207),(-2.821,.199),(-2.814,.123),(-2.908,.107)],s*.076,.0018)
    # Each element sweeps back and curls up toward the outboard plate.
    def fw(j,x,t):
        a=(x-.26)/.7
        wave=.019*sin((a-.28)*tau)-.009*sin(a*3*pi)
        root=ease(a/.19)
        out=ease((a-.71)/.29)
        # Use a common, monotone chord coordinate. At each station the
        # tail of the upstream element overlaps the following nose by
        # 9–11 mm. The latter passes below it, leaving an open slot.
        q0=(0,.183,.266,.34,.405)[j]
        q1=(.193,.276,.35,.415,.495)[j]
        q=lerp(q0,q1,t)
        h0=(0,.003,.018,.048,.09)[j]
        h1=(.026,.046,.081,.127,.189)[j]
        z=-3.073+.136*a+.027*sin(a*pi)+q
        z+=ease((q-.17)/.325)*(.046*(1-root)-.052*ease(a/.33)*(1-ease((a-.55)/.3))-.051*out)
        y=.085+(.022*root+.021*out+wave*root)*(1-.45*j/4)
        lift=.82+.345*root-.42*out
        y+=lift*lerp(h0,h1,t**1.54)-.004*sin(t*pi)
        y+=.025*(q/.495)*sin((a-.21)*pi)+.016*(1-root)
        if j==0:
            y-=.016*(1-root)*(1-t)
            y=lerp(.085+.041*t**1.8-.007*sin(t*pi),y,root)
        else:
            y-=.018*(1-root)*(j-1)/3
        return (s*(x+ease((x-.81)/.15)*(.946+.017*sin(sat((z+2.978)/.545)*pi)-.026*sat((z+2.978)/.545)**2-.96)),y,z)
    for j in range(5):
        for a,b,mat in [(.26,.68,'Silver'),(.68,.696,'Enamel'),(.696,.722,'Teal'),(.722,.96,'Carbon')]:
            n=steps(28,17,8) if a<.68 else steps(17,11,5) if a>.7 else 2
            fn=lambda u,t:fw(j,lerp(a,b,u),t)
            uv=None
            if j>=3 and a==.26:
                mat='Markings'
                uv=lambda p,u,v:tile('WingPetronas' if j==4 else 'WingSyntium',
                                     u if s<0 else 1-u,.5-.5*cos(v*pi))
            foil(f'Flap {j+1} '+tag,mat,fn,n,steps(13,8,4),.019 if j==0 else .0105,uv)
        if j:
            for x in [.371,.548,.824]:
                a,b=V(fw(j-1,x,.72)),V(fw(j,x,.55))
                rod('Slot separator','Silver' if x<.68 else 'Graphite',a,b,.009,steps(8,6,4),flat=.21,ref=(1,0,0))
                if FINE:
                    oval('Slot fastener','Steel',b+V((0,.003,0)),(.003,.003,.0035),8)
        if DETAIL:
            pipe('Leading edge '+tag,'Graphite' if j else 'Enamel',[fw(j,.26+.42*k/36,0) for k in range(37)],.0024 if j else .0045,6)
            if j<4:
                pipe('Flap • carbon trailing edge '+tag,'Graphite',
                     [V(fw(j,.26+.42*k/36,1))-V((0,.0019,0)) for k in range(37)],.0026,6)
            if j:
                for x in [.371,.548]:
                    a=V(fw(j-1,x,.905))
                    b=V(fw(j,x,.404))
                    rod('Slot anchor','Aluminium',a,b,.0078,6,flat=.27,ref=(1,0,0))
    for x in [.334,.431,.581,.767,.847]:
        a=fw(0,x,.16);b=fw(0,x,.96)
        slab('Front strake','Carbon',[(a[2],a[1]),(b[2],b[1]),(b[2]+.03,b[1]-.041),(a[2]+.035,a[1]-.039)],s*x,.003)
    # Curved front wing endplate, a separate footplate and a red inner face.
    def end(u,t,offset=0):
        return (s*(.946+.017*sin(u*pi)-.026*u*u+offset),
                .072+.213*t+.005*cos(pi*u)-.015*u,
                -2.978+.545*u-.021*t-.069*ease((u-.78)/.22)*ease((t-.21)/.68))
    for k in sides:
        name=('IWC' if k==1 else 'Inner')+tag
        grid('Front endplate '+name,'Markings',steps(22,14,7),steps(13,7,3),
             lambda u,t:end(u,t,.004*k),
             lambda p,u,t:tile(name,u if s*k<0 else 1-u,t),aim=(s*k,0,0))
    for t in [0,1]:
        pipe('Endplate edging','Enamel',[end(i/24,t) for i in range(25)],.0055,8)
    for t in [0,1]:
        pipe('Endplate cap','Enamel',[end(t,i/12) for i in range(13)],.005,8)
    foil('Footplate','Carbon',lambda u,v:(s*(.913+.086*u),.061+.011*sin(u*pi)+.012*v**2,-2.995+.511*v+.016*u),6,10,.012)
    pipe('Outwash • outer rim','Graphite',path([(s*.998,.064,-2.99),(s*.999,.067,-2.94),(s*.999,.067,-2.721),(s*.993,.075,-2.554),(s*.976,.086,-2.49)]),.005,7)
    pipe('IWC • dive plane','Enamel',path([end(.035,.9,.006),end(.101,.85,.017),end(.151,.75,.023),end(.213,.664,.026)]),.011,flat=.16)
    for j in range(2):
        x=.808+j*.079
        a=V(fw(4,x,.38))
        rod('Flap adjuster','Satin',a,a+V((-.004*s,.048,0)),.005,8)
        if DETAIL:rod('Adjuster • swivel','Steel',a+V((0,.046,-.011)),a+V((0,.046,.017)),.0034,8)
    if DETAIL:
        for u in [.08,.22,.43,.63,.82]:
            oval('Endplate bolt','Graphite',end(u,.046,.005),(.002,.003,.003),8)

# W11 05 | Lower plane, rolling flap, DRS mechanism and aero end plates.
section('05  •  Rear wing and DRS')
group('DRS',(0,.935,2.372),'Chassis')
def rearPlane(x,t):
    tip=ease((abs(x)-.282)/.23)
    return (x,.724+.053*t**1.75-.021*sin(t*pi)+.018*tip,2.026+.209*t-.045*tip)
foil('Rear • main plane','Carbon',lambda u,v:rearPlane(1.003*u-.5015,v),steps(48,26,14),steps(18,12,6),.032)
for s in sides:
    pipe('Rear • teal accent','Teal',path([rearPlane(s*x,.93) for x in [.419,.458,.48,.492,.513]]),.009,9)
    # Twin swan necks wrap around the exhaust.
    rail=[(s*.069,.273,1.856),(s*.092,.483,1.925),(s*.115,.697,1.972),
          (s*.12,.792,1.999),(s*.12,.806,2.046),(s*.12,.733,2.131)]
    pipe('Swan-neck support','Carbon',path(rail),.037,steps(18,12,7),flat=.18,ref=(1,0,0))
    if DETAIL:
        rod('Pylon bushing','Aluminium',(s*.109,.767,2.105),(s*.13,.767,2.105),.009,10)
    tag=side(s)
    # Upper blade step and gently tapered forward shoulder.
    def endRear(u,v):
        f=1-ease(v/.91)
        z=lerp(1.895+.033*(1-v)**2+.125*ease((v-.74)/.26),2.389-.08*(1-v),u)
        return (s*(.524-.011*f),.638+.322*v-.036*ease((u-.82)/.18),z)
    grid('Rear wing • '+tag,'Markings',steps(29,16,8),steps(18,10,6),endRear,
         panel('Epson'+tag,s,1.907,2.411,.637,.963),aim=(s,0,0))
    grid('Rear wing • carbon inner','Carbon',steps(20,14,7),steps(14,9,4),
         lambda u,v:V(endRear(u,v))-V((s*.009,0,0)),planeUV(0),aim=(-s,0,0))
    for a in (0,1):
        pipe('Rear wing • shoulder fillet','Enamel',[V(endRear(a,j/32))-V((s*.004,0,0)) for j in range(33)],.0055,8)
        pipe('Rear wing • endplate edging','Enamel',[V(endRear(j/32,a))-V((s*.004,0,0)) for j in range(33)],.0055,8)
    for j in range(4):
        y=.651+.054*j
        pp=[(s*.512,y,2.309),(s*.52,y+.012,2.349),(s*.523,y+.053,2.394),(s*.523,y+.068,2.409)]
        pipe('Outwash • louvre '+str(j+1),'Satin',path(pp),.02,steps(12,8,5),flat=.185,ref=(1,0,0))
    slab('Wing • INEOS tip','Oxblood',[(2.106,.645),(2.376,.645),(2.353,.575),(2.101,.575)],s*.499,.016,0,chamfer=.004)
    for z in (2.107,2.231,2.343):
        rod('Tip divider','Ruby',(s*.507,.579,z),(s*.508,.636,z),.003,7)
    # Swept inboard lower wing leg, dive slots and rear-facing LED strip.
    def leg(u,v):
        return s*lerp(.383,.495,ease((v-.49)/.51)),.29+.354*v,lerp(1.93-.049*v,2.149+.127*v,u)
    grid('Endplate • lower beard','Carbon',steps(19,13,6),steps(14,9,5),leg,planeUV(0),aim=(s,0,0))
    grid('CrowdStrike • falcon','Markings',steps(12,8,4),steps(13,8,4),
         lambda u,v:V(leg(.03+u*.78,.225+.403*v))+V((s*.002,0,0)),lambda p,u,v:tile('Falcon',u if s<0 else 1-u,v),aim=(s,0,0))
    for i in range(4):
        z=2.092+i*.052
        slab('Rear • cascade','Carbon',[(z,.586),(z+.041,.587),(z-.026,.339+.038*i),(z-.039,.329+.038*i)],s*(.35+i*.018),.005)
    rod('LED • upright housing','Satin',(s*.515,.688,2.361),(s*.515,.91,2.394),.013,9)
    for i in range(9 if DETAIL else 3):
        k=i/(8 if DETAIL else 2)
        block('Endplate rain diode','Rain',(s*.516,.705+k*.195,2.376+k*.032),(.008,.013 if DETAIL else .056,.008),.002)
    rod('Flap axle','Steel',(s*.489,.935,2.372),(s*.527,.935,2.372),.009,12)
    rod('Flap axle • cap','Satin',(s*.527,.935,2.372),(s*.531,.935,2.372),.006,9)
# DRS hinge runs along X. Leading lip opens upward around the upper rear edge.
with attach('DRS'):
    def flap(u,t,k=0):
        x=(u-.5)*.994
        return (x,.8+.135*t+.009*sin(t*pi)+k*.006,2.233+.139*t-.014*sin(t*pi)-.006*k)
    for k in sides:
        grid('DRS • PETRONAS '+str(k),'Markings',steps(44,26,14),steps(12,7,4),lambda u,t:flap(u,t,k),
             lambda p,u,v:tile('DRS' if k>0 else 'Chase',1-u if k>0 else u,v),aim=(0,k,-k))
    for t in (0,1):
        rod('DRS • exposed carbon lip','Enamel',flap(0,t),flap(1,t),.009,9)
    rod('DRS • actuator eye','Steel',(-.018,.887,2.296),(.018,.887,2.296),.011,12)
    slab('DRS • moving clevis','Satin',[(2.259,.883),(2.302,.878),(2.319,.913),(2.294,.925)],0,.021)
slab('DRS • fixed housing','Carbon',[(2.029,.741),(2.041,.82),(2.096,.89),(2.203,.913),(2.234,.895),(2.176,.78)],0,.041,0,chamfer=.008)
group('Ram',(0,.887,2.204),'Chassis')
with attach('Ram'):
    rod('DRS • ram','Steel',(0,.887,2.204),(0,.887,2.296),.0065,12)
    rod('DRS • cylinder','Graphite',(0,.887,2.204),(0,.887,2.246),.0105,12)
    rod('DRS • bushing','Aluminium',(0,.887,2.244),(0,.887,2.249),.011,12)
# Double T-wing behind the spine.
for j in range(2):
    y=.588+.035*j
    foil('T-wing '+str(j+1),'Carbon',lambda u,v:((u-.5)*.742,y+.012*v*v+.01*cos(u*tau),1.654+.072*v+.054*j+.052*cos(u*tau)),steps(24,14,8),6,.012)
    for s in sides:
        oval('T-wing tip','Satin',(s*.372,y+.017,1.74+.055*j),(.004,.015,.048),12)

# W11 06 | Splitter, bargeboard cascade and a slotted, stepped floor.
section('06  •  Undertray and diffuser')
slab('Skid block','Plank',[(-.128,-1.375),(.128,-1.375),(.15,-1.33),(.15,1.67),(-.15,1.67),(-.15,-1.33)],.036,.011,1,chamfer=.002)
slab('Reference plane','Carbon',[(-.14,-1.42),(.14,-1.42),(.19,-1.36),(.211,-.71),(.228,1.66),(-.228,1.66),(-.211,-.71),(-.19,-1.36)],.048,.014,1,chamfer=.005)
slab('Splitter • keel','Carbon',[(-1.417,.051),(-1.07,.187),(-.84,.138),(-.84,.048)],0,.045,chamfer=.007)
for z in [-1.23,-.702,-.09,.764,1.53]:
    for s in sides:
        disk('Titanium skid','Titanium',(s*.087,.03,z),.035,1,n=16,sign=-1)
        disk('Skid fastener','Graphite',(s*.087,.0294,z),.01,1,n=6,sign=-1)
for s in sides:
    tag=side(s)
    pp=[(.161,-1.227),(.44,-1.23),(.582,-1.131),(.718,-1.035),(.789,-.703),(.797,-.49),(.8,1.312),(.612,1.352),(.582,1.292),(.559,1.174),(.518,1.204),(.509,1.677),(.16,1.677)]
    slab('Floor • '+tag,'Carbon',[(s*x,z) for x,z in pp],.067,.015,1,chamfer=.003)
    pipe('Junction fillet','Carbon',path([(s*.19,.052,-1.16),(s*.215,.067,-.82),(s*.236,.075,.49),(s*.237,.074,1.67)]),.023,flat=.65)
    grid('Radiused floor edge','Carbon',steps(26,16,8),6,
         lambda u,v:(s*(.772+.028*v),.074+.014*v*v+.009*ease((u-.84)/.16),-.652+1.968*u),
         planeUV(1),aim=(0,1,0))
    if DETAIL:
        for i in range(6):
            z=1.043+i*.043
            pipe('Tyre squirt slot','Shadow',path([(s*.633,.075,z),(s*.718,.076,z-.013),(s*.776,.077,z-.055),(s*.793,.088,z-.089)]),.0052,7,flat=.29)
        for j in range(2):
            x=.739+.018*j
            pipe('Floor slot • longitudinal','Shadow',path([(s*x,.075,-.266),(s*x,.076,.381),(s*x,.076,.88),(s*(x+.016),.08,.983)]),.0046,7,flat=.26)
        for z in (-.242,.022,.289,.621,.91):
            rod('Floor • countersunk rivet','Steel',(s*.772,.075,z),(s*.772,.077,z),.004,9)
    grid('EQ Performance • floor','Markings',2,2,
         lambda u,v:(s*(.745-v*.116),.0753,lerp(.24,.875,u if s<0 else 1-u)),lambda p,u,v:tile('EQ',u,v),aim=(0,1,0))
    # Multi-stage pressure recovery. A curved diffuser rather than a vertical closure.
    def ramp(u,v):
        return s*u*(.503+.016*v),.054+.184*v**1.57+.011*sin(pi*u),1.635+.603*v
    grid('Diffuser roof','Carbon',steps(18,11,6),steps(22,14,8),ramp,planeUV(1),aim=(0,1,0))
    for j,u in enumerate([.235,.493,.771,1.]):
        grid('Venturi strake','Carbon',steps(19,12,6),3,
             lambda a,b:(ramp(u,a)[0],lerp(.05+.028*a**3,ramp(u,a)[1],b),ramp(u,a)[2]-.032*(1-b)),planeUV(0),aim=(s,0,0))
        if DETAIL:pipe('Diffuser trailing lip','Enamel',[ramp(u,j/14) for j in range(15)],.0037,7)
    for j in range(3):
        foil('Diffuser • gurney '+tag,'Carbon',
             lambda u,v:(s*(.045+.48*u),.223+j*.021+.019*v*v+.008*cos(u*pi),2.165+.078*v+.012*j),steps(14,9,4),5,.006)
    slab('Diffuser • end fence','Carbon',[(1.81,.073),(2.263,.087),(2.277,.316),(2.246,.288),(2.072,.251),(1.81,.122)],s*.523,.009,chamfer=.003)

    section('07  •  Bargeboards, boomerangs and deflectors')
    # Main bargeboard peels away from the floor toward the outer wheel wake.
    def board(u,v):
        x=.272+.284*u+.081*sin(u*pi*.77)
        return s*(x+.022*(1-v)**2),.078+(.278-.063*u+.024*sin(u*2*pi))*v,-1.51+.788*u+.118*(1-v)
    grid('Bargeboard • primary','Carbon',steps(29,16,8),steps(11,6,3),board,planeUV(0),aim=(s,0,0))
    pipe('Bargeboard • hem','Graphite',[board(j/24,1) for j in range(25)],.0045,7)
    grid('Homologation marking','Markings',5,2,lambda u,v:V(board(.107+.145*u,.781+.129*v))+V((s*.003,0,0)),lambda p,u,v:tile('Code',u if s<0 else 1-u,v),aim=(s,0,0))
    for i in range(6 if DETAIL else 3):
        z=-1.321+i*.082;x=.425+i*.052
        slab('Bargeboard • comb','Carbon',[(z,.062),(z-.048,.185),(z+.032,.156),(z+.062,.099),(z+.125,.079),(z+.105,.059)],s*x,.006)
        foil('Bargeboard • foot','Carbon',lambda u,v:(s*(x-.023+u*.119),.071+.018*v-.013*sin(pi*u),z-.096+.194*v+.077*u),6,5,.006)
    # A set of curved transverse boomerangs suspended from the chassis.
    for j in range(2):
        rail=[(s*.218,.347-j*.045,-1.33),(s*.39,.373-j*.044,-1.22),(s*.6,.365-j*.051,-1.049),(s*.742,.327-j*.047,-.968)]
        pipe('Boomerang '+str(j+1),'Carbon',path(rail),.047,steps(16,10,6),flat=.132)
    for j in range(6 if DETAIL else 3):
        y=.146+j*.033
        foil('Venetian vane','Carbon',lambda u,v:(s*(.556+.158*u+.008*v),y+.014*v**1.35+.018*(1-u),-1.083+.169*u+.209*v),steps(9,7,4),steps(6,4,2),.007)
    for x,z in ((.714,-1.048),(.759,-.883)):
        pipe('Vane • arch','Carbon',path([(s*x,.068,z+.014),(s*(x+.014),.167,z+.016),(s*x,.305,z),(s*(x-.082),.349,z-.06)]),.022,flat=.21,ref=(1,0,0))
    # Sidepod shoulder wing, outboard vertical Petronas shield and lower curl.
    def shield(u,v):
        return (s*(.746+.018*sin(pi*v)-.017*cos(u*pi)),.156+.375*v,-.789+.194*u+.01*v)
    grid('PETRONAS • side shield '+tag,'Markings',steps(12,9,5),steps(22,12,6),shield,lambda p,u,v:tile('Blade'+tag,u if s<0 else 1-u,v),aim=(s,0,0))
    grid('Shield • inside','Carbon',9,7,lambda u,v:V(shield(u,v))-V((s*.006,0,0)),planeUV(0),aim=(-s,0,0))
    for j in [0,1]:
        pipe('Shield return','Satin',[shield(j,i/12) for i in range(13)],.004,8)
    def shieldTop(u,v):
        return (s*(.391+.36*sin(u*pi*.5)-.018*cos(v*pi)*u),.53+.072*cos(u*pi*.5)**.55+.011*sin(v*pi),-.78+v*.194+.09*(1-u)**2)
    grid('Sidepod wing • wrap','Silver',steps(26,15,8),steps(12,7,4),shieldTop,aim=(0,1,0))
    pipe('Sidepod wing • lip','Enamel',[shieldTop(i/30,0) for i in range(31)],.004,7)
    pipe('Sidepod • impact structure','Carbon',path([(s*.231,.39,-.734),(s*.389,.391,-.74),(s*.662,.387,-.735),(s*.701,.393,-.726)]),.036,steps(18,12,8),flat=.41)
    pipe('Blade • foot','Carbon',path([shield(.5,0),(s*.736,.116,-.705),(s*.675,.083,-.686),(s*.576,.074,-.611)]),.09,steps(14,8,5),flat=.113,ref=(1,0,0))
    slab('Deflector • outer flick','Carbon',[(-.946,.279),(-.907,.391),(-.85,.317),(-.853,.159),(-.886,.136)],s*.738,.005)
    slab('Deflector • red tip','Oxblood',[(-.931,.339),(-.907,.397),(-.857,.331),(-.862,.302)],s*.743,.005)
    section('06  •  Undertray and diffuser')

# Gearbox fairing, crash structure and heat-coloured tail pipes.
section('08  •  Exhaust, gearbox and rain lamp')
block('Transmission case','Graphite',(0,.267,1.764),(.23,.247,.63),.048)
for j in range(5):
    block('Case rib','Satin',(0,.27,1.938+.022*j),(.245-.009*j,.218,.01),.004)
slab('Rear crash box','Carbon',[ (1.94,.16),(2.264,.228),(2.264,.395),(1.94,.391)],0,.139,0,chamfer=.018)
def exhaust(x,y,r,z):
    def ring(u,t):return (x+r*cos(tau*u),y+r*sin(tau*u)+t*.028,z+t*.279)
    grid('Exhaust • Inconel','Titanium',steps(44,28,15),7,ring,aim=(-1,0,0))
    grid('Exhaust • soot','Shadow',steps(36,24,12),4,lambda u,t:(x+r*.935*cos(tau*u),y+r*.935*sin(tau*u)+t*.028,z+t*.279),aim=(1,0,0))
    disk('Exhaust bore','Shadow',(x,y,z+.026),r*.972,axis=2)
    for t in [.27,.69,1]:
        pipe('Exhaust • weld','Steel' if t==1 else 'Titanium',[ring(j/32,t) for j in range(32)],.0032,6,closed=True)
exhaust(0,.464,.062,1.782)
for s in sides:
    exhaust(s*.079,.413,.018,1.802)
    rod('Exhaust support','Graphite',(s*.089,.317,2.023),(s*.059,.47,2.013),.006,9)
block('Rear lamp • frame','Satin',(0,.31,2.256),(.134,.175,.047),.009)
block('Rear lamp • lens','Ruby',(0,.31,2.281),(.11,.154,.011),.005)
for i in range(3):
    for j in range(5):
        oval('Rear LED','Rain',((i-1)*.032,.31+(j-2)*.028,2.289),(.0115,.0102,.004),steps(12,8,6))
if DETAIL:
    for x in (-.057,.057):
        for y in (.233,.387):disk('Lamp fastener','Steel',(x,y,2.281),.004,axis=2,n=6)
