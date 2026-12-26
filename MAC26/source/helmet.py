"""原创 11 号荧光黄黑头盔与座舱防护。所有图案沿实际盔壳曲面展开。"""
section('15  •  Driver  |  optional')
with attach('Helmet'):
    for j,(h0,width,coat) in enumerate([(.803,.006,'Black'),(.8112,.002,'Piping'),(.836,.005,'Sapphire')]):
        grid('Helmet • crown piping',coat,128,4,lambda u,v:helmet(tau*u,h0+.005*sin(3*tau*u)+v*width,.0016),aim=(0,0,1))
    for s in sides:
        for j,(dy,width,coat) in enumerate([(.0,.004,'Piping'),(.006,.014,'Teal'),(.023,.003,'Teal')]):
            def stripe(u,v):
                a=1.33+u*1.812
                y=.755+.047*sin(pi*u*.85)-.025*cos(u*pi*1.89)+dy+v*width
                return helmet(s*a,y,.0025)
            grid('Helmet • swept livery',coat,62,4,stripe,aim=(s,0,0))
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
        def lower(u,v):
            a=s*(.81+1.38*u)
            return helmet(a,.649+.017*u+.044*v,.003)
        grid('Helmet • 11 cheek','Cheek',42,5,lower,lambda p,u,v:(u if s<0 else 1-u,v),aim=(s,0,0))
        for j,(y,mat,w) in enumerate([(.635,'Teal',.008),(.646,'Piping',.002),(.664,'Teal',.004),(.692,'Teal',.006)]):
            def ribbon(u,v):
                return helmet(s*(.13+u*2.96),y+.021*u+.009*sin(pi*u*2)+w*v,.0019)
            grid('Helmet • cheek flash',mat,84,3,ribbon,aim=(s,0,0))
    def medallion(u,v):
        a=.0315*v
        return (a*sin(u*tau),.86815-.00385*v*v,-.530+a*cos(u*tau))
    grid('Helmet • number 11','Roundel',96,12,lambda u,v:medallion(u,.006+.994*v),lambda p,u,v:(.5-(.006+.994*v)*.5*sin(tau*u),.5+(.006+.994*v)*.5*cos(tau*u)),aim=(0,1,0))
    disk('Top • centre','Black',(0,.86842,-.530),.00022,1)
    for s in sides:
        pipe('Helmet • rear spoiler mount','Sapphire',[(s*.083,.768,-.448),(s*.087,.774,-.418),(s*.079,.779,-.418)],.0047,10,flat=.5)
    for s in sides:
        for j in range(4):
            rod('Chin • slot','Shadow',helmet(s*(.11+j*.11),.664,.003),helmet(s*(.14+j*.11),.678,.003),.0025,9)
        rail=[helmet(s*1.88,.7,.003),(s*.118,.667,-.454),(s*.099,.631,-.459),(s*.092,.611,-.472)]
        pipe('Helmet • restraint tether','Leather',path(rail,6),.0067,10,flat=.24)
        bolt(rail[0],(s,0,.32),.0043,'Gunmetal','HANS • clasp')
section('16  •  Cockpit and trim')
parent='SeatFrame'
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

parent='Chassis'
