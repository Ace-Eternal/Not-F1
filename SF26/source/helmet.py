"""Original yellow #44 artwork, mirrored shield and independent head restraint."""
section('15  •  Driver  |  optional')
def helmet(a,h,gap=0):
    # Spline cross-sections, helmet rim to crown. Rider faces negative Z.
    x,r,cz=sample(helmet_stations,h)
    taper=1-.045*max(0,cos(a))**2*ease((.788-h)/.09)
    return V(((x+gap)*sin(a)*taper,h,cz-(r+gap)*cos(a)))
helmet_stations=[(.704,.071,.111,-.113),(.719,.098,.133,-.111),(.743,.112,.146,-.11),(.773,.118,.147,-.106),
  (.82,.122,.144,-.098),(.861,.122,.142,-.091),(.899,.114,.132,-.086),
  (.936,.089,.105,-.083),(.96,.052,.06,-.081),(.969,.0015,.0018,-.081)]
def shield(u,v,gap=.006):
    a=lerp(-1.415,1.415,u)
    return helmet(a,lerp(.787+.050*(a/1.415)**4,.895-.012*(a/1.415)**2,v),gap)
with attach('Helmet'):
    for lo,hi,mat in [(.704,.714,'Leather'),(.714,.723,'Enamel'),(.723,.729,'Vermilion'),(.729,.733,'Piping'),
                      (.733,.757,'Yellow lacquer'),(.757,.762,'Enamel'),(.762,.896,'Yellow lacquer'),
                      (.896,.903,'Enamel'),(.903,.966,'Yellow lacquer'),(.966,.969,'Enamel')]:
        grid('Helmet • shell',mat,104,max(2,round((hi-lo)*236)),lambda u,v:helmet(u*tau,lerp(lo,hi,v)),aim=(0,0,1))
    grid('Visor • compression seal','Black',78,14,lambda u,v:shield(u,v,.0042),aim=(0,0,-1))
    grid('Visor • iridium','Visor',88,20,lambda u,v:shield(.015+.97*u,.049+.932*v,.0059),aim=(0,0,-1))
    grid('Visor • sun strip','Helmet print',88,5,lambda u,v:shield(.075+.85*u,.757+.236*v,.00687),lambda p,u,v:(1-u,v),aim=(0,0,-1))
    for t,finish in [(.069,'Gunmetal'),(.115,'Tint'),(.728,'Tint'),(.76,'Piping')]:
        pipe('Visor • laminate',finish,[shield(.027+.946*j/72,t,.00624) for j in range(73)],.00058,6)
    for s in sides:
        # Downward sweeping pinstripes split into two bands at the rear spoiler.
        for dy,w,mat in [(0,.0021,'Porcelain'),(.003,.006,'Enamel'),(.0105,.011,'Vermilion'),(.023,.0015,'Piping')]:
            def cheek(u,v):
                a=.14+u*(pi-.14)
                h=.733+.039*sin(a*.71)**3+.0082*sin(a*3)*sin(a)+.036*ease((a-1.2)/1.22)+w*v+dy
                return helmet(a*s,h,.00088)
            grid('Helmet • swept cheek',mat,80,3,cheek,aim=(s,0,0))
        for dy,w,mat in [(0,.012,'Enamel'),(.013,.002,'Porcelain'),(.016,.0045,'Vermilion')]:
            def cut(u,v):
                a=1.352+u*(pi-1.352)
                return helmet(s*a,.858+.031*sin(3*u)-.026*u+dy+v*w,.00105)
            grid('Helmet • quarter panel',mat,54,4,cut,aim=(s,0,0))
        for x0,w0,h0,mat in [(.115,.023,.021,'Satin'),(.122,.019,.018,'Gunmetal'),(.126,.016,.016,'Enamel')]:
            oval('Visor • pivot',mat,(s*x0,.848,-.124),(.006,w0,h0),20)
        for y0 in [.840,.856]:sink((s*.131,y0,-.124),(s,0,0),.00345,'Ti oxide','Visor pivot')
        p=shield(.5+s*.367,.434,.0066);n=V((s*.86,0,-.51))
        rod('Visor • tear-off post','Steel',p,p+n*.005,.0039,16)
        rod('Visor • tear-off button','Enamel',p+n*.004,p+n*.007,.00536,18)
        sink(p+n*.007,n,.00265,'Steel','Visor post')
        for j in range(3):
            a=s*(.177+.112*j)
            oval('Helmet • chin vent','Black',helmet(a,.774,.0011),(.0043,.0071,.0034),12,Matrix.Rotation(-a,3,'Y'))
        for k in range(2):
            a=s*(.472+.317*k)
            pts=[helmet(a,.913+i*.0026,.0014+.0037*exp(-i*.2)) for i in range(7)]
            pipe('Helmet • ram inlet','Yellow lacquer',pts,[.0091-.00087*i for i in range(7)],14,flat=.43,ref=(s*.6,0,-.8))
            oval('Helmet • inlet mesh','Duct',pts[0],(.0071,.0027,.0022),12,Matrix.Rotation(-a,3,'Y'))
        for x in (.056,.086):
            p=helmet(s*(pi-asin(x/.12)),.854,.0006)
            rod('Helmet • spoiler mount','Satin',p,(s*x,.874,.045),.00487,12)
    for y0,width,mat in [(.908,.0016,'Vermilion'),(.911,.0023,'Enamel'),(.938,.003,'Enamel'),(.943,.0017,'Porcelain')]:
        grid('Helmet • crown accent',mat,108,4,lambda u,v:helmet(u*tau,y0+.00435*cos(4*pi*u)+width*v,.00112),aim=(0,.6,1))
    # Small crown number on a curved panel with a narrow dark surround.
    def crown(u,v):
        t=.001+.999*v
        return (.0405*t*sin(tau*u),.9697-.00523*t*t,-.081+.0405*t*cos(tau*u))
    grid('44 • helmet roundel','Roundel',96,11,crown,lambda p,u,v:(.5+v*.5*sin(tau*u),.5-v*.5*cos(tau*u)),aim=(0,1,0))
    disk('Crown • centre','Black',(0,.9697,-.081),.00008,axis=1)
    for m,offset in [('Enamel',0),('Yellow lacquer',.00174)]:
        grid('Helmet • rear spoiler',m,34,6,lambda u,v:((u-.5)*.193,.866+.016*v+.0033*sin(u*pi)+offset,.003+.046*sin(u*pi)+.016*v),aim=(0,1,0))
# Twin lateral pads follow the inside of the open coaming between the
# driver's shoulders and head. They are fixed to the tub, not the visor.
section('16  •  Seat and harness')
for s in sides:
    curve=[(s*.163,.714,-.213),(s*.159,.715,-.18),(s*.157,.727,-.121),
        (s*.155,.736,-.06),(s*.156,.748,.011),(s*.155,.765,.081),
        (s*.144,.771,.127),(s*.118,.774,.153),(s*.064,.774,.159),(0,.774,.159)]
    def pad(u,v):
        p=cat(curve,u*(len(curve)-1))
        angle=v*tau
        t=ease((u-.62)/.22)*pi/2
        depth=.016+.004*ease((u-.44)/.25)
        x=sp(cos(angle),.55)*depth*(.36+.64*ease(u*4))
        y=sp(sin(angle),.55)*(.018+.029*ease((u+.06)*1.67))
        return p+V((s*x*cos(t),y,x*sin(t)))
    grid('Headrest • aramid foam '+side(s),'Microfibre',58,24,pad,lambda p,u,v:(u*4.12,v*1.42),aim=(-s,0,0))
    pipe('Headrest • edge tape','Leather',[pad(i/72,.37) for i in range(73)],.00148,7)
    for j in range(32):
        t=(j+1)/33;rod('Headrest • stitch','Graphite',pad(t,.408),pad(t+.014,.408),.00048,5)
    for j in range(2):
        p=V((s*.17,.743+.012*j,-.183+.253*j))
        hit=seat(trees[22],p,(0,1,0),.043)
        if hit:sink(*hit,.0034,'Gunmetal','Headrest • captive screw')
    # Separation runs along the inside of the tub to the service connector.
    belt=[(s*.154,.583,-.021),(s*.166,.601,-.093),(s*.163,.593,-.186),
          (s*.165,.569,-.303),(s*.171,.566,-.401),(s*.181,.594,-.56)]
    for j in range(3):
        rail=path([V(q)+V((0,.005*j,0)) for q in belt],6)
        pipe('Wiring • twisted pair',['Black','Ruby','Black'][j],rail,.002,7)
    for j in [1,3,4]:
        p=V(belt[j])+V((0,.005,0))
        block('Wiring • clip','Satin',p,(.009,.019,.009),.0016)
