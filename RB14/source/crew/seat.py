"""Harness, HANS, reclined seat trim, power panel, extinguisher and drink line.
The primary 2018 tub and lower bucket stay in their original material islands.
All trim outside the moving driver's torso is installed in body coordinates.
"""
section("17  •  Cockpit  /  HANS and harness")
material("Harness webbing","12151c",.03,.766)
setp("Harness webbing",Sheen_Weight=.042,Sheen_Roughness=.7)
material("Drink hose","819ba5",.082,.27,coat=.16)

def strap(name,points,half,normal=(0,0,-1),mat="Harness webbing",edge=True):
    line=path(points,steps(6,3,2))
    rails=[]
    for i,p in enumerate(line):
        tangent=(line[min(i+1,len(line)-1)]-line[max(i-1,0)]).normalized()
        a=tangent.cross(V(normal))
        if a.length<.04:a=tangent.cross(V((0,1,0)))
        a.normalize()
        if rails and rails[-1][1].dot(a)<0:a=-a
        n=a.cross(tangent).normalized()
        if n.dot(V(normal))<0:n=-n
        rails.append((p,a,n))
    def point(u,v):
        j=round(v*(len(rails)-1));p,a,n=rails[j]
        return p+a*((2*u-1)*half)+n*(.00052*cos((u-.5)*pi)+.00032*sin(24*u*pi))
    grid(name,mat,steps(12,6,3),len(rails)-1,point,aim=normal)
    if edge:
        for u in (.023,.977):
            pipe(name+" • selvedge","Leather",[point(u,i/(len(rails)-1)) for i in range(len(rails))],.00092,5)
        if FINE:
            for j in range(0,len(rails)-1,2):
                a=j/(len(rails)-1);b=(j+1)/(len(rails)-1)
                rod(name+" • seam","Satin",point(.13,a),point(.13,b),.00042,4)
    return point

with attach("SuitTorso"):
    for s in sides:
        # Belt ends cover the open upper shoulders and continue to the camlock.
        oval("HANS • yoke","Carbon",(s*.084,.581,-.478),(.046,.032,.101),steps(28,16,10),Matrix.Rotation(.28,3,"X"))
        pipe("HANS • shoulder pad","Microfibre",path([(s*.105,.572,-.386),(s*.113,.594,-.451),
             (s*.113,.578,-.534),(s*.079,.507,-.589)]),.023,18,flat=.56)
        strap("Belts • shoulder",[(s*.078,.559,-.31),(s*.079,.592,-.397),(s*.081,.614,-.466),
            (s*.094,.585,-.543),(s*.08,.514,-.599),(s*.073,.44,-.643),
            (s*.052,.374,-.674),(s*.028,.326,-.706),(s*.011,.289,-.732)],.023)
        strap("Belts • lap",[(s*.172,.237,-.558),(s*.145,.242,-.623),
            (s*.121,.261,-.686),(s*.069,.274,-.718),(s*.022,.283,-.727)],.022,(0,.6,-.8))
        # Rolled-metal adjusters with paired lugs and retaining sleeve.
        centre=V((s*.073,.447,-.642))
        for j in (-1,1):
            a=centre+V((-.025,.012*j,.007*j))
            b=centre+V((.025,.012*j,.007*j))
            rod("Harness • adjuster bridge","Graphite",a,b,.0028,10)
            a=centre+V((.024*j,-.012,-.007))
            b=centre+V((.024*j,.012,.007))
            rod("Harness • adjuster lug","Aluminium",a,b,.0024,10)
        rod("Harness • spindle","Steel",centre+V((-.024,0,-.002)),centre+V((.024,0,-.002)),.0044,16)
        block("Seat • upper belt guide","Satin",(s*.079,.561,-.305),(.069,.034,.052),.006)
        rod("Harness • fastening bolt","Aluminium",(s*.079,.571,-.306),(s*.079,.584,-.306),.0068,12)
        disk("Harness • star drive","Duct",(s*.079,.5843,-.306),.0032,axis=1,n=6)
    rod("Belts • release housing","Graphite",(0,.287,-.716),(0,.287,-.742),.034,32)
    disk("Belts • release button","Ruby",(0,.287,-.7424),.0214,axis=2,n=32,sign=-1)
    block("Belts • T handle","Signal",(0,.287,-.746),(.048,.008,.007),.002)
    pipe("HANS • back brace","Carbon",path([(-.102,.579,-.391),(-.084,.608,-.367),
          (0,.635,-.361),(.084,.608,-.367),(.102,.579,-.391)]),.023,18,flat=1.5)
    for s in sides:
        # The tether is a loose descending strap, anchored beside the helmet.
        strap("HANS • tether",[(s*.122,.663,-.443),(s*.124,.641,-.426),
             (s*.115,.625,-.389),(s*.094,.609,-.364)],.0085,(s,0,0),edge=False)
with attach("Chassis"):
    # The upper pad follows the actual RB14 opening, progressively narrowing at
    # the neck. A fine tubular seam outlines the replaceable cover.
    for s in sides:
        pad=[(s*.197,.608,-.534),(s*.196,.618,-.482),(s*.175,.629,-.417),
             (s*.161,.631,-.366),(s*.154,.634,-.305),(s*.157,.647,-.245),
             (s*.16,.663,-.179),(s*.154,.677,-.129),(s*.133,.694,-.088),
             (s*.084,.708,-.066),(s*.001,.715,-.067)]
        curve=path(pad,steps(8,4,2))
        pipe("Headrest • bolster","Microfibre",curve,.0142,steps(22,14,8),flat=1.89)
        pipe("Headrest • binding","Leather",[p+V((-.012*s,.016,0)) for p in curve],.00132,6)
        if FINE:
            for i in range(1,len(curve)-1,2):
                p=curve[i]+V((-.0121*s,.0166,0))
                q=curve[i+1]+V((-.0121*s,.0166,0))
                rod("Seat cover • stitch","Graphite",p,q,.00055,5)
        # Carbon liner follows the compound curve from the upper sill to the
        # deeper shell below. The removable seat and inner tub remain separate.
        sections=[(-.794,.152,.185,.647),(-.742,.167,.203,.621),(-.70,.18,.221,.601),
                  (-.65,.189,.235,.603),(-.60,.196,.243,.605),(-.55,.201,.253,.607),
                  (-.5,.196,.262,.609),(-.45,.186,.267,.611),(-.40,.172,.267,.609),
                  (-.35,.161,.259,.612),(-.3,.159,.257,.616),(-.24,.16,.255,.619),
                  (-.18,.158,.244,.624),(-.12,.149,.222,.624)]
        def liner(z,y,inset=0):
            x0,x1,top=sample(sections,z)
            x=lerp(x1,x0,sat((y-.296)/(top-.296))**2.18)
            return V((s*(x-inset),y,z))
        def linewall(u,v):
            z=lerp(sections[0][0],sections[-1][0],u)
            top=sample(sections,z)[2]
            return liner(z,lerp(.308,top,v))
        grid("Tub • woven liner","Carbon",steps(56,32,18),steps(12,8,5),linewall,planeUV(0,9.4),aim=(-s,0,0))
        pipe("Tub • lower supply loom","Satin",path([liner(z,y,.002) for z,y in [
            (-.783,.445),(-.731,.437),(-.682,.402),(-.579,.349),(-.46,.328),(-.322,.32),(-.197,.354)]]),.0057,12)
        for k in range(6):
            z=-.762+.07*k
            p=liner(z,.46,.001)
            rod("Tub • panel rivet","Graphite",p,p+V((-s*.002,0,0)),.0032,10)
            disk("Tub • screw recess","Black",p+V((-s*.0021,0,0)),.00155,axis=0,n=6,sign=-s)
        if s<0:
            grid("Driver • printed circuit map","RB14 controls",18,10,
                 lambda u,v:liner(-.519-.107*u,.497+.064*v,.00176),lambda p,u,v:ink("Track",u,v),aim=(1,0,0))
            grid("Tub • isolation warning","RB14 controls",12,12,
                 lambda u,v:liner(-.641-.052*u,.531+.061*v,.00191),lambda p,u,v:ink("Breaker",u,v),aim=(1,0,0))
            # Upper two toggle switches and a guarded red extinguisher button.
            def switchpoint(u,v,height=0):
                return liner(-.661-.080*v+.014*(u-.5),.458+.068*v+.024*(u-.5),height)
            for ofs in (.002,.016):
                grid("Power • toggle panel","Satin",5,13,lambda u,v:switchpoint(u,v,ofs),aim=(1,0,0))
            for j in (0,1):
                grid("Power • panel edge","Carbon",12,2,lambda u,v:switchpoint(j,u,.002+.014*v),planeUV(0),aim=(0,-1+2*j,0))
                grid("Power • panel end","Satin",5,2,lambda u,v:switchpoint(u,j,.002+.014*v),aim=(0,0,1-2*j))
            grid("Power • labels","RB14 controls",5,13,lambda u,v:switchpoint(u,v,.0164),
                 lambda p,u,v:ink("Switch",u,v),aim=(1,0,0))
            for j,v in enumerate((.773,.472,.145)):
                p=switchpoint(.5,v,.0164)
                a=V((1,.22,.11)).normalized()
                rod("Power • lock nut","Steel",p,p+a*.0038,.0084,6)
                rod("Power • insulator","Black",p+a*.0034,p+a*.0057,.00626,16)
                if j<2:
                    b=p+a*.019+V((0,.003,-.004))
                    rod("Power • toggle","Graphite",p+a*.005,b,.00281,10)
                    oval("Power • switch tip","Black",b,(.0044,.0035,.0036),12)
                else:
                    rod("Fire • button stem","Ruby",p+a*.005,p+a*.013,.0074,20)
                    rod("Fire • button cap","Signal",p+a*.012,p+a*.016,.0107,24)
        else:
            # Reroute toward the right shoulder, as on the full-scale tub.
            pipe("Driver • drinks hose","Drink hose",path([liner(-.684,.349,.009),
                 liner(-.507,.341,.008),liner(-.327,.443,.012),liner(-.21,.535,.012),
                 (.18,.578,-.174),(.129,.573,-.174),(.098,.614,-.232)]),.0037,12)
            rod("Driver • drink coupling","White",(.188,.577,-.174),(.176,.578,-.174),.0068,14)
    rear_pad=block("Headrest • rear support","Carbon",(0,.658,-.073),(.198,.088,.038),.017)
    rear_pad.data.materials[0]=mats["Microfibre"]
    for s in sides:
        block("Seat • neck insert","Leather",(s*.097,.577,-.074),(.073,.106,.066),.021)
        # Bridge the upper webbing to the rear hard points.
        rod("Seat • mounting eye","Graphite",(s*.079,.569,-.09),(s*.079,.569,-.044),.009,18)

