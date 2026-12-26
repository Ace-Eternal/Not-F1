"""Bespoke number-three helmet graphics wrapped on the project driver's shell."""
section('15  •  Driver  |  optional')
with attach('Helmet'):
    # Circumferential crown piping following the variable longitudinal radius.
    for j,(h0,width,coat) in enumerate([(.806,.006,'Vermilion'),(.8145,.002,'Piping'),(.836,.0021,'Sun')]):
        grid('Helmet • crown piping',coat,128,4,lambda u,v:helmet(tau*u,h0+.005*sin(3*tau*u)+v*width,.0016),aim=(0,0,1))
    for s in sides:
        for j,(dy,width,coat) in enumerate([(.0,.004,'Piping'),(.005,.012,'Vermilion'),(.019,.002,'Sun')]):
            def stripe(u,v):
                a=1.33+u*1.812
                y=.755+.047*sin(pi*u*.85)-.025*cos(u*pi*1.89)+dy+v*width
                return helmet(s*a,y,.0025)
            grid('Helmet • swept livery',coat,62,4,stripe,aim=(s,0,0))
        # Titanium tear-off posts and transparent visor laminate edge.
        p=V(helmet(s*1.071,.744,.006))
        n=V((s*.88,0,-.47))
        rod('Visor • tear-off post','Steel',p,p+n*.006,.0045,20)
        rod('Visor • post cap','Graphite',p+n*.005,p+n*.008,.0061,24)
        bolt(p+n*.008,n,.003,'Steel','Visor')
        for j in (0,1) if s==1 else ():
            pipe('Visor • edge',('Tint','Gunmetal')[j],[shieldPoint(.027+.946*t/68,.078+j*.623,.0056) for t in range(69)],.00078,7)
        for i in range(3):
            a=s*(.55+.186*i)
            block('Helmet • inlet', 'Enamel',helmet(a,.814,.0015),(.014,.0043,.008),.002,Matrix.Rotation(-a,3,'Y'))
    # Conform the badge to the actual crown instead of sinking it into the shell.
    def medallion(u,v):
        a=.0315*v
        return (a*sin(u*tau),.8684-.0026*v*v,-.530+a*cos(u*tau))
    grid('Helmet • number 3','Roundel',96,12,lambda u,v:medallion(u,.006+.994*v),lambda p,u,v:(.5+(.006+.994*v)*.5*sin(tau*u),.5-(.006+.994*v)*.5*cos(tau*u)),aim=(0,1,0))
    disk('Top • centre','Vermilion',(0,.86842,-.530),.00022,1)
    for s in sides:
        pipe('Helmet • rear spoiler mount','Sapphire',[(s*.083,.768,-.448),(s*.087,.774,-.418),(s*.079,.779,-.418)],.0047,10,flat=.5)
section('16  •  Cockpit and trim')
# Side padding, bolsters and visible woven surround in the original cockpit.
for s in sides:
    rail=[(s*.189,.631,-.624),(s*.196,.654,-.533),(s*.194,.667,-.405),(s*.176,.681,-.258),(s*.156,.693,-.156),(s*.098,.699,-.113),(s*.006,.704,-.105)]
    pipe('Cockpit • padded cheek','Microfibre',path(rail,11),.024,24,flat=1.45,uv=lambda p,u,v:(u*3.7,v))
    seam=path(rail,11)
    pipe('Cockpit • welt','Leather',[p+V((-s*.011,.021,0)) for p in seam],.00154,8)
    for j in range(32):
        a=cat(rail,j*.178);b=cat(rail,j*.178+.097)
        rod('Headrest • stitch','Graphite',a+V((-s*.012,.022,0)),b+V((-s*.012,.022,0)),.00063,5)
    block('Harness • upper anchor','Satin',(s*.083,.646,-.156),(.079,.07,.11),.018)
    for k in range(3):bolt((s*.083+.017*(k-1),.681,-.144),(0,1,0),.003,'Graphite','Seat')
    for j in range(4):
        p=(s*.183,.482,-.707+j*.032)
        block('Cockpit • switch','Satin',p,(.018,.037,.028),.004)
        oval('Cockpit • switch cap','Ruby' if j==0 else 'Steel',(s*.172,.49,p[2]),(.005,.006,.006),10)
