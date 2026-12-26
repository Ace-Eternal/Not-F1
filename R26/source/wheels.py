# Geometry for both R26 sets. Each tyre has separate inside/outside lettering,
# physical witness wells and a handwheel-centred rolling axis.
TYRE_SHOULDER_STENCIL=True
part('tyre_profile.py')
if RACE:material('Sidewall','ffffff',.025,.57,'SoftSidewall',0,'Sidewall',.83)
material('Nut','d6260d',.66,.235,coat=.25)
material('Carbon ceramic','403f42',.31,.52)
def wheels(s,front):
    x,z,w=(FX,FZ,.146) if front else (RX,RZ,.188)
    suf=('F' if front else 'R')+side(s)
    section('11   /   Wheels   ·   '+suf)
    def ax(d,y=0,l=0):return V((s*(x+d),RAD+y,z+l))
    def at(d,r,a):return ax(d,r*cos(a),r*sin(a))
    def barrel(name,mat,profile,n=None,uv=None):
        n=n or steps(116,72,32)
        def coords(u,v):
            d,r=profile[round(v*(len(profile)-1))]
            return at(d,r,u*tau)
        return grid(name+' '+suf,mat,n,len(profile)-1,coords,uv,flip=s>0)
    def ridge(name,mat,d,r,size):
        barrel(name,mat,[(d+size*cos(b*tau/10),r+size*sin(b*tau/10)) for b in range(11)])
    with attach('Spin'+suf):
        racing_slick(s,front,w,suf,at,barrel)
        for k in (-1,1):
            ridge('Forged bead','Rim black',k*(w-.009),.239,.0033)
            ridge('Retaining ridge','Graphite',k*(w-.009),.231,.00095)
        # Sight through the spokes: annular carbon disc with cooling passages,
        # floating bobbins, brake bell and separate caliper.
        d0=.045 if front else .056
        barrel('Carbon disc','Carbon ceramic',[(d0-.027,.083),(d0-.027,.153),(d0-.026,.155),(d0+.002,.155),(d0+.004,.153),(d0+.004,.083),(d0-.027,.083)])
        barrel('Floating bell','Graphite',[(d0-.026,.03),(d0+.008,.03),(d0+.006,.059),(d0+.004,.08),(d0+.005,.093),(d0-.019,.093)])
        for r in (.101,.105,.132,.144,.15):
            ridge('Disc wear line','Brake',d0+.00396,r,.00021)
        for j in range(12):
            a=tau*j/12
            rod('Floating bobbin','Graphite',at(d0+.004,.083,a),at(d0+.007,.083,a),.0064,12)
            rod('Bobbin socket','Black',at(d0+.007,.083,a),at(d0+.0072,.083,a),.00397,6)
        if FINE:
            # Consolidate the radial vent openings into one mesh per disc.
            pts=[];faces=[]
            for j in range(88):
                for layer in range(3):
                    a=(j+.14*layer)*tau/88;k=len(pts)
                    for l in range(10):
                        t=tau*l/10
                        pts.append(at(d0-.0195+layer*.0078+.0026*cos(t),.15517,a+.019*sin(t)))
                    faces.append(tuple(range(k,k+10)))
            mesh('Disc cross drillings   /   '+suf,'Duct',pts,faces,smooth=False,flip=s<0)
        # Replace low-poly centre fastener externally, retaining the donor hub.
        off=w-(.054 if front else .079)
        barrel('Central drive seat','Black gloss',[(off-.024,.022),(off+.006,.025),(off+.009,.037),(off+.004,.045),(off-.006,.049),(off-.014,.048)])
        barrel('Anodised centre lock','Nut',[(off+.002,.025),(off+.019,.025),(off+.021,.027),(off+.021,.038),(off+.019,.041),(off+.003,.042),(off,.039)])
        for j in range(16):
            a=tau*j/16
            rod('Lock   /   drive spline','Nut',at(off+.005,.0403,a),at(off+.019,.0403,a),.0046,8)
            rod('Lock   /   broach','Black',at(off+.0204,.035,a),at(off+.02137,.035,a),.002,6)
        ridge('Centre lock washer','Oxide',off+.0213,.0275,.00087)
        barrel('Axle stub','Graphite',[(off+.0192,.013),(off+.037,.013),(off+.042,.016),(off+.041,.021),(off+.036,.024),(off+.014,.024)])
        for j in range(5):ridge('Splined spindle','Black gloss',off+.023+.0027*j,.0238,.00084)
        disk('Gun recess','Duct',ax(off+.0424),.0159,0,n=48,sign=s)
        for a in (.0,pi):
            rod('Lock indicator','Gold',at(off+.018,.03,a),at(off+.023,.03,a),.00191,10)
        # Valve and contrasting tyre registration dot.
        a=1.82 if front else 2.63
        rod('Schrader valve','Black',at(w-.037,.213,a),at(w-.011,.211,a),.0044)
        rod('Valve hex','Titanium',at(w-.018,.211,a),at(w-.007,.211,a),.0046,6)
        disk('Valve dot','White',at(w-.004,.264,a),.0025,0,sign=s)
    with attach('King'+suf):
        for j in (-1,0,1):
            b=(pi/2 if front else -pi/2)+j*.215
            t=Matrix.Rotation(b,3,'X')
            block('Caliper bridge','Graphite',at(d0-.009,.154,b),(.08,.056,.041),.011,t)
            rod('Caliper port','Aluminium',at(d0+.031,.151,b),at(d0+.032,.151,b),.0067,16)
            rod('Caliper recess','Black',at(d0+.032,.151,b),at(d0+.0324,.151,b),.0047,6)
        # Bearing support inside the bell.
        rod('Stub axle','Graphite',ax(-w-.035),ax(d0+.012),.046,48)
        barrel('Bearing cage','Graphite',[(-w-.019,.041),(-w+.022,.047),(-w+.012,.087),(-w-.005,.087),(-w-.018,.06)])
        if front:
            shaft('Cooling feed','Black',[ax(-w-.044,.006,-.113),ax(-w-.013,.031,-.101),ax(-w+.026,.05,-.03),ax(-w+.044,.044,.05)],.017,.86)
for s in sides:
    wheels(s,True);wheels(s,False)
