TYRE_SHOULDER_STENCIL=True
part('tyre_profile.py')
def bolt(p,axis=(0,1,0),r=.0037,mat='Steel',label='Flush fastener'):
    a=V(axis).normalized()
    rod(label+' • seat','Black',V(p)-a*r*.23,V(p)+a*r*.091,r*1.14,16)
    rod(label+' • cap',mat,V(p)+a*r*.09,V(p)+a*r*.174,r,16)
    rod(label+' • recess','Duct',V(p)+a*r*.17,V(p)+a*r*.18,r*.525,6)
def corner(s,front):
    c,z,w=(FX,FZ,.166) if front else (RX,RZ,.207)
    tag=('F' if front else 'R')+side(s)
    section('10  •  Wheel assembly    /    '+tag)
    def at(d,r,a):return (s*(c+d),RAD+r*cos(a),z+r*sin(a))
    def barrel(name,mat,profile,n=128,uv=None):
        def coords(u,v):
            d,h=profile[round(v*(len(profile)-1))]
            return at(d,h,u*tau)
        return grid(name+' '+tag,mat,n,len(profile)-1,coords,uv,flip=s>0)
    def ring(name,mat,d,r,t,n=120,m=8):
        return barrel(name,mat,[(d+t*cos(b*tau/m),r+t*sin(b*tau/m)) for b in range(m+1)],n)
    depth=.126 if front else .148
    bell=.103 if front else .104
    with attach('Carrier'+tag):
        racing_slick(s,front,w,tag,at,barrel)
        lip=.16727 if front else .21038
        for sign in (-1,1):
            ring('Turned shoulder','Gunmetal',sign*lip,.246,.00124,168)
            ring('Bead protector','Rubber',sign*(lip-.001),.249,.00143,168)
            ring('Safety witness','Bead',sign*lip,.244,.001,168)
        ring('Inner channel','Black',depth,.218,.0012,150)
        for j in range(4):
            a=(.5+j)*tau/4+(.114 if front else 0)
            bolt(at(.153 if front else .193,.206,a),(s,0,0),.00265,'Steel','Dish fastener')

        barrel('Lock • seat','Rim gloss',[(bell-.016,.016),(bell+.01,.019),(bell+.012,.047),(bell+.006,.053),(bell-.008,.054)],96)
        barrel('Concentric safety mark','Tail gold',[(bell+.008,.048),(bell+.011,.049),(bell+.012,.051),(bell+.01,.053)],128)
        ring('Boss bevel','Steel',bell+.011,.045,.00098)
        barrel('Lock • collar','Tail gold',[(bell+.011,.018),(bell+.034,.02),(bell+.037,.023),(bell+.036,.032),(bell+.032,.036),(bell+.015,.038),(bell+.01,.042)],128)
        for j in range(12):
            a=tau*j/12
            rod('Nut • castellated drive','Tail gold',at(bell+.014,.038,a),at(bell+.037,.0335,a),.00565,10)
            rod('Nut • keyway','Duct',at(bell+.031,.033,a+pi/12),at(bell+.034,.033,a+pi/12),.00245,6)
            if j%3==0:
                rod('Nut • anodised tab','Vermilion',at(bell+.018,.039,a),at(bell+.027,.038,a),.0048,10)
        for j in range(12):
            a=tau*(j+.5)/12
            block('Nut • broached crown','Tail gold',at(bell+.034,.029,a),(.008,.007,.0068),.0008,Matrix.Rotation(a,3,'X'))
        ring('Release collar','Teal',bell+.05,.01718,.00145,96)
        barrel('Splined spindle','Graphite',[(bell+.018,.012),(bell+.049,.013),(bell+.052,.014),(bell+.052,.017),(bell+.05,.019),(bell+.035,.019)],96)
        for j in range(5):ring('Spindle thread','Steel',bell+.039+j*.002,.0189,.00055,64,5)
        disk('Spindle bore','Shadow',at(bell+.028,0,0),.014,axis=0,n=48,sign=s)
        for j in (0,1):
            a=pi*j+.28
            rod('Pin • spring','Teal',at(bell+.025,.024,a),at(bell+.037,.024,a),.0028,10)
        a=pi
        depth=.115 if front else .139
        rod('Valve • grommet','Black',at(depth-.015,.197,a),at(depth-.001,.197,a),.0075,20)
        rod('Tyre pressure • stem','Steel',at(depth-.001,.197,a),at(depth+.007,.197,a),.0044,12)
        rod('Valve • cap','Graphite',at(depth+.006,.197,a),at(depth+.012,.197,a),.005,6)
    with attach('Spin'+tag):
        section('11  •  Carbon brakes    /    '+tag)
        d=.019 if front else .024
        for k in (-1,1):
            a=d+k*.009;b=d+k*.016
            pr=[(a,.081),(b,.081),(b,.148),(b-k*.0007,.149),(a,.149),(a,.081)]
            barrel('Rotor • friction ring','Brake',pr if k==1 else pr[::-1],160)
            for r0 in (.092,.121,.14,.146):ring('Rotor • swept groove','Satin',b,r0,.00018,100,4)
        barrel('Rotor • bell','Graphite',[(d-.017,.029),(d+.02,.028),(d+.02,.061),(d+.017,.079),(d+.014,.09),(d-.014,.09),(d-.017,.029)])
        pts=[];faces=[]
        for j in range(108):
            off=len(pts)
            for r0,da in ((.089,0),(.148,.125)):
                for depth0,u in ((-.009,-.012),(.009,-.012),(.009,.012),(-.009,.012)):
                    pts.append(at(d+depth0,r0,da+j*tau/108+u))
            for f in [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]:faces.append(tuple(off+k for k in f))
        mesh('Rotor • curved cooling vanes '+tag,'Brake',pts,faces,smooth=False,flip=s<0)
        for j in range(12):bolt(at(d+.017,.078,tau*j/12),(s,0,0),.0055,'Ti oxide','Rotor bobbin')
    with attach('Incline'+tag):
        for j in (-1,0,1):
            a=(pi/2 if front else -pi/2)+.212*j
            block('Caliper • bridge','Graphite',at(d,.153,a),(.081,.048,.038),.008,Matrix.Rotation(a,3,'X'))
            for sx in (-1,1):
                bolt(at(d+.041*sx,.153,a),(s*sx,0,0),.007,'Ti oxide','Caliper • bleed port')
        for j in (-1,1):
            rod('Caliper • tie','Steel',at(d-.043,.166,a:=((pi/2 if front else -pi/2)+.14*j)),at(d+.043,.166,a),.00355,12)
        ring('Bearing • seal','Black',-.048,.058,.006,80)
        rod('Bearing • spindle','Graphite',at(-w-.027,0,0),at(d,0,0),.047,48)
        points=[at(-w-.008,.073,1.23),at(-w+.044,.142,1.16),at(-.068,.166,1.21),at(d-.039,.167,1.38)]
        if not front:points=[(x,y,2*z-zz) for x,y,zz in points]
        pipe('Caliper • brake line','Satin',path(points,9),.004,12)
        for k in (0,2):
            m,n=map(V,points[k:k+2]);rod('Caliper • ferrule','Steel',m.lerp(n,.2),m.lerp(n,.39),.006,12)
for s in sides:
    for ft in (True,False):corner(s,ft)
