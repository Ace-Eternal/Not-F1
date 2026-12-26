"""Four curved front elements and a spoon rear mainplane with rolled tips."""
section('06  •  Front wing and adjustable flaps')
# Chordwise camber and thickness, with a rounded nose and sharp trailing edge.
def foil(fn,u,t,face):
    x,y,z,chord,rise,camber,depth=fn(u)
    f=sin(pi*.5*t)**2
    dy=rise+4*camber*(1-2*f)
    normal=1/hypot(chord,dy)
    half=depth*(.01+1.38*sqrt(f)*(1-f)*(.91+.32*(1-f)))
    return (x,y+rise*f+4*f*(1-f)*camber+face*chord*normal*half,
            z+chord*f-face*dy*normal*half)
# Span stations in one half of the wing. Each pair is the sweep and height
# at one slot reference. They are deliberately not a scale copy of one foil.
frontSections=[
 (0.,  -3.094,.055, -2.928,.076, -2.808,.103, -2.685,.134, -2.590,.161),
 (.055,-3.090,.057, -2.927,.078, -2.806,.112, -2.682,.145, -2.581,.174),
 (.124,-3.074,.065, -2.915,.087, -2.788,.122, -2.666,.157, -2.554,.190),
 (.238,-3.036,.078, -2.891,.094, -2.763,.132, -2.637,.183, -2.513,.230),
 (.398,-2.982,.094, -2.841,.119, -2.714,.166, -2.587,.221, -2.468,.272),
 (.537,-2.943,.103, -2.801,.137, -2.675,.181, -2.550,.234, -2.429,.293),
 (.630,-2.914,.102, -2.774,.137, -2.651,.178, -2.527,.228, -2.410,.283),
 (.713,-2.887,.101, -2.746,.130, -2.626,.170, -2.506,.210, -2.393,.247),
 (.825,-2.849,.100, -2.709,.122, -2.594,.155, -2.480,.181, -2.375,.203),
 (.918,-2.820,.099, -2.682,.121, -2.571,.154, -2.459,.176, -2.363,.190),
 (.988,-2.801,.098, -2.663,.120, -2.556,.154, -2.450,.179, -2.353,.196)]
@lru_cache(None)
def frontFoil(i,x):
    a=abs(x);stations=sample(frontSections,a)
    start,base,end,top=stations[2*i:2*i+4]
    # The first slot drops through the printed part of the wing. This
    # leaves the base of both words on the shallow, low mainplane while
    # the bowl of each glyph follows the second element.
    # Steeper shoulder next to the tyre and a shallow dip towards
    # the endplate, with independently profiled upper elements.
    cut=ease((a-.54)/.323)
    lift=(.009,.003,.002,-.005,-.0165)
    base+=cut*lift[i]
    top+=cut*lift[i+1]
    dip=(0.,.0151,.0062,-.0024,0.)
    distribution=.33+.67*ease((a-.11)/.386)
    base-=dip[i]*distribution
    top-=dip[i+1]*distribution
    # Equal roll-in radii preserve the normal gap at the last millimetre
    # of span. A different radius on each flap pinches the outer slots.
    run=.057
    u=sat((a-(.988-run))/run)
    kick=run*(1-sqrt(max(0.,1.-u*u)))
    # Size the clearance in the normal direction even where the chord
    # shrinks. Positive shingle overlap retains a deep, open air channel.
    # The upper lip overhangs the pressure face beneath it. The slot
    # remains open behind the rolled nose at every spanwise station.
    lead=start-(0.,.0070,.0092,.0174)[i]
    if i==3:lead-=.0061*ease((a-.476)/.089)*(1.-ease((a-.681)/.077))
    trail=end+(.004,.005,.005,0.)[i]
    y0=base+(0.,.0059,.0053,.0049)[i]
    y1=top-(.0118,.0103,.0108,0.)[i]
    # Account for the outboard reduction in chord. The flap spars
    # turn through this radius with each slot still open. Keep the
    # same mean height of the adjacent leading and trailing faces.
    tip=ease((a-.629)/.281)
    y0+=tip*(0.,.0026,.0034,.0046)[i]
    y1-=tip*(.0023,.0029,.0037,0.)[i]
    lead+=tip*(0.,.0025,.0024,.0033)[i]
    return (x,y0+kick,lead,trail-lead,y1-y0,[-.0078,-.0066,-.0061,-.0049][i],[.0178,.0202,.0157,.0146][i])
def element(i,x,t,face):
    _,y,z,c,r,m,d=frontFoil(i,x)
    f=sin(pi*.5*t)**2
    incline=r+4*m*(1-2*f)
    if i==3:
        # The upper flap has a steeper entry above the tyre wake.
        # Rotate both skins about the mean camber line, leaving the
        # passage open at the pressure face and trailing lip underneath.
        width=.081
        droop=(.0016+.00329*ease((abs(x)-.334)/.15)*(1.-ease((abs(x)-.673)/.142)))*exp(-(f/width)**2)
        y-=droop
        incline+=2*f*droop/(width*width)
    q=1/hypot(incline,c)
    # Finite leading radius and a 0.9 mm trailing skin.
    half=d*1.57*sqrt(f)*(1-f)*(1.245-.41*f)+.00046*f
    return V((x,y+r*f+4*f*(1-f)*m+face*c*q*half,
              z+c*f-face*incline*q*half))
def front_span(i,u):
    # Use a denser arc at the rolled tips with the same print scale.
    start=0 if not i else .074
    edge=.921
    return lerp(start,edge,u/.82) if u<.82 else lerp(edge,.988,sin((u-.82)/.18*pi/2))
for s in sides:
    k=side(s)
    for i in range(4):
        def front(u,v,f):return element(i,s*front_span(i,u),v,f)
        def decoration(p,u,v):
            # Print alignment is measured in metres across the wing. The
            # slot can change in chord or height without shearing a letter.
            d=abs(p.x)/.988 if i<2 else (abs(p.x)-.074)/.914
            return tile(('Main' if i<2 else 'Foil')+k,d if s<0 else 1-d,
                        ((i%2)+sin(v*pi/2)**2)*.5)
        nu=steps(106,62,29)
        grid('Front • painted element %d '%(i+1)+k,'FrontWing',nu,steps(27,16,9),
             lambda u,v:front(u,v,1),decoration,aim=(0,1,0))
        grid('Front • suction face %d '%(i+1)+k,'Carbon',nu,steps(21,13,7),
             lambda u,v:front(u,v,-1),planeUV(1,8.22),aim=(0,-1,0))
        grid('Front • trailing closure %d '%(i+1)+k,'Carbon',nu,2,
             lambda u,v:front(u,1,2*v-1),planeUV(2,8.22),aim=(0,-.45,1))
        if i==0:
            # A U-wrapped leading shoe follows the V of the mainplane.
            # The fine ply turns around the edge instead of stretching to
            # a single row of texels where the surface becomes vertical.
            rail=[front(j/nu,.017,0)+V((0,-.0012,.0025)) for j in range(nu+1)]
            pipe('Front • mainplane leading radius '+k,'Carbon',rail,
                 [.0101-.0011*ease(abs(p.x)/.81) for p in rail],steps(20,13,8),
                 ref=(0,1,0),cap=False,uv=lambda p,u,v:((p.x+.26*p.z)*10.98+.47*v,.406*v))
        if DETAIL:
            # Thin resin tape on the trailing lip catches an uninterrupted
            # highlight. The leading radius is part of the foil itself.
            pipe('Front • sealed lip','Enamel',[front(j/nu,1,0) for j in range(nu+1)],.00083,steps(7,5,4))
    # Carbon slot-gap brackets. Their feet follow both skins; none are loose
    # cylinders standing on the wing. A small dark spindle runs through each.
    for i,xs in enumerate(((.194,.496,.764),(.371,.735),(.261,.731)),1):
        for x in xs:
            p=element(i-1,s*x,.741,1)
            q=element(i,s*x,.220,1)
            r=element(i,s*x,.021,1)
            track=[p-V((0,.003,.001)),p+V((0,.006,.002)),r+V((0,.001,-.009)),
                   r+V((0,.0115,-.004)),q+V((0,.0075,.002)),q-V((0,.002,-.004))]
            pipe('Slot gap • bridge %d '%i+k,'Enamel',path(track,steps(5,3,2)),.0093,
                 steps(14,9,6),flat=.744,ref=(1,0,0))
            if DETAIL:
                for b in [p,q]:
                    oval('Slot gap • fillet','Enamel',b,(.0072,.0041,.0122),steps(14,10,6))
                c=r+V((0,.003,-.0053))
                rod('Slot gap • insert','Graphite',c-V((.005,0,0)),c+V((.005,0,0)),.0024,9)
    # Skin of the endplate. The outer faces carry Mobil and Pegasus, the
    # inboard faces carry Claro. Both edges turn over into real radii.
    plate=[(-2.812,.121,.124),(-2.809,.108,.163),(-2.793,.092,.202),
           (-2.748,.085,.284),(-2.686,.085,.368),(-2.658,.086,.405),
           (-2.638,.087,.411),(-2.557,.09,.422),(-2.444,.094,.442),
           (-2.387,.095,.456),(-2.357,.095,.473),(-2.345,.096,.489)]
    def endplate(z,u,thickness=0):
        a,b=sample(plate,z)
        longitudinal_t=(z+2.816)/.471
        return (s*(.992-.014*u**2-.004*longitudinal_t*u+.002*sin(pi*u)+thickness),lerp(a,b,u),z)
    for sign in (1,-1):
        def wallPrint(p,u,v):
            f=(p[2]+2.819)/.477
            # The high point of the Claro sunburst is aft of the leaning
            # front edge. Give each inboard face its own orientation.
            t=(p[1]-.08)/.397
            if sign<0:
                return tile('Claro',print_margin(.533+(f-.59)*s*1.032,.102),print_margin(t))
            return tile('FrontMobil'+k,f if s<0 else 1-f,t-.115*(f-.65))
        longitudinal('Front endplate • '+('Mobil ' if sign>0 else 'Claro ')+k,'Markings',plate,steps(28,17,9),
            lambda z,t:endplate(z,t,.00365*sign),wallPrint,(s*sign,0,0))
    for t in [0,1]:
        pipe('Endplate • rolled edge','Carbon',[endplate(lerp(-2.812,-2.345,j/92),t) for j in range(93)],.00455,steps(11,7,5))
    for z in (-2.812,-2.345):
        pipe('Endplate • trailing seam','Carbon',[endplate(z,t/20) for t in range(21)],.0042,8)
    rail=[(.996,.203,-2.735),(1.004,.197,-2.69),(1.008,.204,-2.603),
          (1.003,.229,-2.486),(.992,.252,-2.389),(.988,.256,-2.369)]
    def dive(u,v,f):
        q=cat(rail,u*5)
        full=.004+.035*sqrt(max(0.,sin(pi*u)))
        return V((s*(q.x-.011+full*v),q.y+.006*v**2+f*.0045*sin(pi*v),q.z+.016*v))
    for f in [-1,1]:
        grid('Front endplate • diveplane','Carbon',steps(42,24,12),steps(12,7,4),
             lambda u,v:dive(u,v,f),planeUV(1,8.22),aim=(0,f,0))
    pipe('Front endplate • canard return','Enamel',[dive(j/48,1,0) for j in range(49)],.0017,6)
    # The keel blends smoothly into the round foot at the end of the
    # mainplane. Narrow skid strips sit just above its lowest point.
    def heel(u,v):
        t=u*pi*.5
        a=element(0,s*.941,v,-1)
        b=V(endplate(lerp(-2.812,-2.658,sin(pi*v*.5)**2),0,.00365))
        return V((lerp(a.x,b.x,sin(t)),lerp(a.y-.001,b.y,1-cos(t)),lerp(a.z,b.z,sin(t))))
    grid('Endplate • leading shoe '+k,'Carbon',steps(22,13,8),steps(32,21,12),heel,planeUV(1),aim=(s,-1,0))
    def toe(u,v):
        bottom=heel(u,0)
        cap=element(0,s*(.941+.047*sin(.5*pi*u)),0,0)
        return bottom.lerp(cap,v)
    grid('Endplate • toe radius '+k,'Carbon',steps(20,14,8),4,toe,planeUV(2),aim=(0,0,-1))
    for j in range(3):
        z=-2.663+j*.105
        pipe('Wing • scuff strip','Carbon',[endplate(z+t*.098,0) for t in (0,.5,1)],.004,9,flat=.67)
    if DETAIL:
        for j in range(4):
            p=V(endplate(-2.425+j*.018,.122,.0038))
            disk('Endplate • countersink','Graphite',p,.0024,0,n=9,sign=s)
section('07  •  Beam wing and rear wing')
group('DRS',(0,.935,2.372),'Chassis')
group('Ram',(0,.887,2.134),'Chassis')
for j in range(2):
    def beam(u):
        x=u-.5;a=abs(x)*2
        return (x,.376+.064*j+.081*a**2+.085*exp(-(a*4.6)**2),
                1.964+.057*j+.04*a,.184-.029*j,.057+.039*j-.022*a,-.015,.016)
    for f in [-1,1]:
        grid('Beam wing • '+str(j+1),'Carbon',steps(92,54,26),steps(12,8,4),
            lambda u,t:foil(beam,u,t,f),planeUV(1),aim=(0,f,0))
# Lower element rolls down toward the centreline and curls into the endplates.
def mainWing(u):
    x=(u-.5)*1.052
    a=abs(x)/.526
    return (x,.702+.054*a**2+.05*a**9,1.984+.06*a**3,.216-.047*a**2,
            .106-.033*a**3,-.04,.033)
for face in (1,-1):
    base_uv=lambda p,u,v:tile('RearBase',1-u,sin(v*pi/2)**2)
    grid('Rear • spoon mainplane','Markings' if face>0 else 'Carbon',steps(127,73,37),steps(29,17,9),
         lambda u,v:foil(mainWing,u,v,face),base_uv if face>0 else planeUV(1),aim=(0,face,0))
for s in sides:
    k=side(s)
    def curtain(u,v):
        # Sculpt the transition of the upright into the broad, open wing tip.
        z0=1.871+.115*v-.025*sin(v*pi)
        z1=2.288+.062*v
        z=lerp(z0,z1,u)
        bottom=.287+.081*(1-u)**2+.061*u**3
        top=.78+.083*u+.041*sin(pi*u)
        y=lerp(bottom,top,v)
        x=.499+.033*v**2-.013*sin(pi*v)-.016*(1-u)**4
        return V((s*x,y,z))
    grid('Rear • Mobil 1 • '+k,'Markings',steps(37,24,11),steps(38,25,12),curtain,
         panel('Mobil'+k,s,1.855,2.353,.284,.873),aim=(s,0,0))
    grid('Rear • inner riser','Markings',steps(32,21,10),steps(34,21,10),
         lambda u,v:curtain(u,v)-V((s*.007,0,0)),panel('BackInner',-s,1.855,2.353,.284,.873),aim=(-s,0,0))
    for j in [0,1]:
        pipe('Upright • edge','Satin',[curtain(j,a/36)-V((s*.003,0,0)) for a in range(37)],.0057,7)
        pipe('Upright • shoulder','Carbon',[curtain(a/36,j)-V((s*.003,0,0)) for a in range(37)],.0058,7)
    for j in range(11):
        p=curtain(1,.16+j*.06)
        block('Safety light • vertical strip','Rain',p+V((0,0,.006)),(.014,.018,.007),.002)
    # Wing tip roll and support for the pivot.
    pipe('Rear wing • downturned tip','Carbon',path([(s*.49,.789,2.042),(s*.513,.858,2.128),
        (s*.52,.892,2.262),(s*.509,.933,2.374)]),.016,steps(15,9,5),flat=.7)
    rod('DRS • bearing','Titanium',(s*.487,.935,2.372),(s*.522,.935,2.372),.012,12)
    # Mounting fork around the hot exhaust pipe.
    pipe('Rear • arched centre pylon','Carbon',path([(s*.091,.296,1.692),(s*.096,.453,1.789),
        (s*.078,.548,1.865),(s*.021,.626,1.978),(s*.012,.725,2.11)]),.059,steps(19,12,7),flat=.179,ref=(1,0,0))
with attach('DRS'):
    def flap(u):
        x=(u-.5)*.99;a=abs(x)/.495
        return (x,.824+.06*a**3,2.188+.046*a**3,.184-.046*a**3,.111-.06*a**3,-.006,.019)
    for f in [1,-1]:
        grid('DRS • '+('BYBIT' if f>0 else 'ORACLE'),'Markings',steps(76,43,23),steps(15,10,6),
             lambda u,t:foil(flap,u,t,f),lambda p,u,t:tile('DRS' if f>0 else 'Chase',1-u if f>0 else u,sin(pi*t/2)**2),aim=(0,f,-f))
    for t in (0,1):
        pipe('DRS • lip','Enamel',[foil(flap,i/58,t,0) for i in range(59)],.0043,8)
    rod('DRS • clevis pin','Steel',(-.018,.887,2.296),(.018,.887,2.296),.011,12)
    slab('DRS • moving clevis','Satin',[(2.261,.878),(2.302,.878),(2.322,.924),(2.288,.926)],0,.021)
slab('DRS • actuator fairing','Carbon',[(2.028,.695),(2.013,.799),(2.064,.89),(2.105,.916),(2.147,.907),(2.145,.853),(2.119,.757)],0,.042,chamfer=.009)
with attach('Ram'):
    rod('DRS • ram','Steel',(0,.887,2.134),(0,.887,2.296),.0065,12)
    rod('DRS • cylinder','Graphite',(0,.887,2.134),(0,.887,2.205),.0105,12)
    rod('DRS • bushing','Aluminium',(0,.887,2.203),(0,.887,2.208),.011,12)
