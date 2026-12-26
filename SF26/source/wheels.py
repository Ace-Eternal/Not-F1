"""Four independent corner assemblies. Profiles in axial/radial metres."""
TYRE_SHOULDER_STENCIL=True
part('tyre_profile.py')
material('CC • friction face','ffffff',.486,.577,'RotorFace',.0,'RotorFace',.72)
def bolt(p,axis=(0,1,0),r=.0037,mat='Steel',label='Flush fastener'):
    a=V(axis).normalized()
    rod(label+' • seat','Black',V(p)-a*r*.23,V(p)+a*r*.091,r*1.14,16)
    rod(label+' • cap',mat,V(p)+a*r*.09,V(p)+a*r*.174,r,16)
    rod(label+' • recess','Duct',V(p)+a*r*.17,V(p)+a*r*.18,r*.525,6)
def donor_wheel(s,front,tag):
    # Preserve the spoked forging, dished cover, lock indication and seat
    # locations. The low-polygon tube, spindle and nut get real turned surfaces.
    fit=SURVEY['corners'][tag];sgn=1 if s>0 else -1
    R=Matrix.Rotation(-s*CAMBER if front else 0,3,'Z')
    d=original(5);centre=np.array(fit['source_centre'])
    p=(d['pos']-centre)@np.array(R).T
    norm=d['norm']@np.array(R).T
    r=np.linalg.norm(p[:,1:],axis=1)
    f=d['tri'];idx=d['index']
    inside=(np.sign(d['pos'][f[:,0],0])==s)&((d['pos'][f[:,0],2]<0)==front)
    # Both original annular seating rings were slightly eccentric to the tyre.
    # Centre the retained face on the mean of the fitted flange centres.
    offset=np.mean([m['centre_YZ_from_tread'] for m in fit['flanges']],axis=0)
    p[:,1:]-=offset
    p+=np.array(origins['Carrier'+tag])
    for name,mask in [
        ('Ferrari • forged spokes',np.isin(idx,[0,1,6,7])&(r[f].min(1)<.21)),
        ('Ferrari • dished face',np.isin(idx,[2,3,4,5])),
        ('Ferrari • valve seat',np.isin(idx,[46,47,48,49])),
        ('Ferrari • rim screws',np.isin(idx,[i for i in range(15,46) if i not in (29,30,41)])),
        ('Ferrari • wheel register',idx>=54)]:
        ids=np.flatnonzero(inside&mask)
        if not len(ids):continue
        import_faces(5,ids,'Carrier'+tag,name+' '+tag,names[5],p,norm)
        for j in np.unique(idx[ids]):
            summary.append([5,int(j),0,int(sum(idx[ids]==j)),'10  •  Wheel assembly',name,'Carrier'+tag,names[5]])
    return p
def corner(s,front):
    c,z,w=(FX,FZ,WIDTHS[0]) if front else (RX,RZ,WIDTHS[1])
    tag=('F' if front else 'R')+side(s)
    section('10  •  Wheel assembly    /    '+tag)
    def at(d,r,a):return (s*(c+d),wheel_y(front)+r*cos(a),z+r*sin(a))
    def barrel(name,mat,profile,n=128,uv=None):
        def coords(u,v):
            d,h=profile[round(v*(len(profile)-1))]
            return at(d,h,u*tau)
        return grid(name+' '+tag,mat,n,len(profile)-1,coords,uv,flip=s>0)
    def ring(name,mat,d,r,t,n=112,m=7):
        return barrel(name,mat,[(d+t*cos(b*tau/m),r+t*sin(b*tau/m)) for b in range(m+1)],n)
    depth=.166 if front else .20295
    bell=.108 if front else .093
    with attach('Carrier'+tag):
        racing_slick(s,front,w,tag,at,barrel)
        spoke_pos=donor_wheel(s,front,tag)
        # Smooth forged well with turned lip and bead retaining lands.
        reach=.124 if front else .151
        profile=[(-depth+.008,.2465),(-depth+.001,.2475),(-depth,.2467),(-depth,.24365),(-depth+.003,.2401),
            (-depth+.005,.235),(-depth+.011,.2329),(-depth+.024,.2325),(-.097,.2313),(-.064,.2313),
            (-.036,.2298),(.028,.2291),(.067,.2286),(reach-.011,.221),(reach-.003,.216),
            (reach-.001,.211),(reach+.003,.208),(reach+.008,.208),(reach+.009,.214),(reach+.016,.222),
            (depth-.008,.228),(depth-.004,.231),(depth-.001,.236),(depth+.0002,.244),(depth-.0009,.2479),
            (depth-.004,.2486),(depth-.008,.2469),(depth-.021,.2451),(depth-.026,.2417),
            (.072,.2412),(.016,.2367),(-.045,.2371),(-depth+.022,.244),(-depth+.008,.2465)]
        barrel('Forging • drop centre','Forged',profile,184)
        ring('Rim • diamond-cut witness','Gunmetal',depth-.00022,.2438,.00069,168)
        ring('Rim • dark lacquer edge','Rim gloss',depth-.00114,.2359,.00115,168)
        ring('Rim • bead keeper','Gunmetal',-depth,.2442,.00087,144)
        ring('Rim • seat chamfer','Graphite',reach+.006,.209,.0015,156)
        # In-field valve position is taken from the original valve island.
        j0={'FL':46,'FR':49,'RL':47,'RR':48}[tag]
        vv=spoke_pos[np.unique(original(5)['tri'][original(5)['index']==j0])]
        v=(vv.min(0)+vv.max(0))/2
        a=atan2(v[2]-z,v[1]-wheel_y(front));radius=hypot(v[1]-wheel_y(front),v[2]-z)
        valve=vv[:,0].max()-c if s==1 else -vv[:,0].min()-c
        for label,mm,d0,d1,rr,n in [('seat','Black',-.003,.002,.0069,24),('flat','Steel',.001,.004,.0054,6),
            ('stem','Bare alloy',.004,.010,.00375,18),('cap','Gunmetal',.009,.014,.00487,8),('seal','Ruby',.008,.0094,.0043,16)]:
            rod('Valve • '+label,mm,at(valve+d0,radius,a),at(valve+d1,radius,a),rr,n)
        # Centre lock: hollow socket with driven splines, locking face, safety marks.
        barrel('Lock • seat','Rim gloss',[(bell-.016,.0246),(bell+.01,.0246),(bell+.012,.047),(bell+.006,.053),(bell-.008,.054)],96)
        barrel('Concentric safety mark','Safety latch',[(bell+.008,.048),(bell+.011,.049),(bell+.012,.051),(bell+.01,.053)],128)
        ring('Boss bevel','Steel',bell+.011,.045,.00098)
        barrel('Lock • collar','Ti oxide',[(bell+.011,.018),(bell+.034,.02),(bell+.035,.023),(bell+.0345,.027),(bell+.031,.0292),(bell+.015,.03236),(bell+.01,.042)],128)
        # An alternating twelve-tooth drive and a pawl. The open centre leaves
        # the full helical spindle visible. Section changes round the tooth tips.
        def castellated(u,v):
            i=round(u*12*10);j=i%10
            a=tau*i/120
            rise=(0,0,.17,.85,1,1,1,.85,.17,0)[j]
            d,r,offset=[(.011,.034,0),(.013,.036,.001),(.015,.036,.004),
                (.022,.035,.0044),(.031,.032,.0043),(.032,.031,.004),(.0327,.03,.0025),(.0326,.029,0),(.031,.028,0)][round(v*8)]
            return at(bell+d,r+offset*rise,a)
        grid('Lock • drive broach '+tag,'Steel',120,8,castellated,flip=s>0)
        for j in range(12):
            a=(j+.5)*tau/12
            if j%3==0:
                rod('Nut • anodised tab','Vermilion',at(bell+.019,.039,a),at(bell+.027,.038,a),.0031,10)
            for m,r0,l in [('Black',.00248,.0004),('Ti oxide',.00172,.00068)]:
                rod('Drive • face detent',m,at(bell+.0321,.031,a),at(bell+.0327+l,.031,a),r0,8)
        barrel('Splined spindle','Graphite',[(bell+.018,.012),(bell+.049,.013),(bell+.052,.014),(bell+.052,.017),(bell+.05,.019),(bell+.035,.019)],96)
        disk('Spindle bore','Shadow',at(bell+.028,0,0),.014,axis=0,n=48,sign=s)
        for j in (0,1):
            a=pi*j+.28
            rod('Pin • sleeve','Gunmetal',at(bell+.030,.024,a),at(bell+.0358,.024,a),.00372,12)
            rod('Pin • spring','Safety latch',at(bell+.031,.024,a),at(bell+.0364,.024,a),.00265,12)
            rod('Pin • dimple','Bronze',at(bell+.0364,.024,a),at(bell+.0366,.024,a),.00105,7)
        barrel('Gauge • yellow annulus','Bead',[(bell+.01,.0485),(bell+.0116,.049),(bell+.013,.0539),(bell+.012,.0544)],144)
        for j in range(30):
            a=j*tau/30
            disk('Nut • lock scale','Black',at(bell+.0132,.052,a),.00108,axis=0,n=8,sign=s)
        # Helical machined lock with a retained central safety pin.
        def lockthread(u,v):
            return at(bell+.036+.013*u+.0008*(2*v-1),.01886+.00054*sin(pi*v),u*6*tau)
        grid('Lock • screw thread','Ring satin' if 'Ring satin' in mats else 'Steel',240,4,lockthread,flip=s<0)
        ring('Lock • oxide washer','Bronze',bell+.034,.0327,.00092)
        rod('Pin • return','Ti oxide',at(bell+.027,0,0),at(bell+.054,0,0),.0113,24)
        barrel('Pin • lime tip','Safety latch',[(bell+.049,.0113),(bell+.055,.0113),(bell+.056,.0098),(bell+.056,.003)],72)
        disk('Pin • core','Black',at(bell+.0555,0,0),.0041,axis=0,n=8,sign=s)
    with attach('Spin'+tag):
        # The rotor is an annulus with independent faces and open radial cooling
        # passages. Vented channel edges remain visible on an exploded wheel.
        section('11  •  Carbon brakes    /    '+tag)
        d=-.003 if front else -.030
        for k in (-1,1):
            a=d+k*.009;b=d+k*.016
            pr=[(a,.081),(b,.081),(b,.148),(b-k*.0007,.149),(a,.149),(a,.081)]
            barrel('Rotor • friction ring','CC • friction face',pr if k==1 else pr[::-1],160,
              lambda p,u,v:(u,.012+.975*(hypot(p[1]-wheel_y(front),p[2]-z)-.081)/.068))
            for r0 in (.092,.121,.14,.146):ring('Rotor • swept groove','Satin',b,r0,.00018,100,4)
        barrel('Rotor • bell','Graphite',[(d-.017,.029),(d+.02,.028),(d+.02,.061),(d+.017,.079),(d+.014,.09),(d-.014,.09),(d-.017,.029)])
        barrel('Axle • inner journal','Gunmetal',[(d-.0206,.024),(d-.0206,.027),(d+.019,.027),(d+.019,.024),(d-.0206,.024)],64)
        pts=[];faces=[]
        # Three open cooling galleries, bounded axially by thin carbon webs.
        for offset in [-.0031,.0031]:
            e=d+offset
            barrel('Rotor • partition','Brake',[(e-.00056,.092),(e+.00056,.092),(e+.00056,.1487),(e,.14895),(e-.00056,.1487),(e-.00056,.092)],152)
        for j in range(132):
            off=len(pts)
            for r0,da in ((.089,0),(.14885,.105)):
                for depth0,u in ((-.009,-.008),(.009,-.008),(.009,.008),(-.009,.008)):
                    pts.append(at(d+depth0,r0,da+j*tau/132+u))
            for f in [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]:faces.append(tuple(off+k for k in f))
        mesh('Rotor • curved cooling vanes '+tag,'Brake',pts,faces,smooth=False,flip=s<0)
        for j in range(12):bolt(at(d+.017,.078,tau*j/12),(s,0,0),.0055,'Ti oxide','Rotor bobbin')
    with attach('Camber'+tag):
        for j in (-1,0,1):
            a=(pi/2 if front else -pi/2)+.212*j
            block('Caliper • bridge','Graphite',at(d,.166,a),(.081,.025,.023),.005,Matrix.Rotation(a,3,'X'))
            for sx in (-1,1):
                bolt(at(d+.041*sx,.166,a),(s*sx,0,0),.007,'Ti oxide','Caliper • bleed port')
        for j in (-1,1):
            rod('Caliper • tie','Steel',at(d-.043,.166,a:=((pi/2 if front else -pi/2)+.14*j)),at(d+.043,.166,a),.00355,12)
        ring('Bearing • seal','Black',d-.037,.058,.006,80)
        barrel('Bearing • races','Ring satin' if 'Ring satin' in mats else 'Steel',
          [(d-.068,.045),(d-.055,.072),(d-.034,.072),(d-.028,.069),(d-.023,.056),(d-.023,.046),(d-.068,.045)],96)
        ring('Bearing • dust seal','Rubber',d-.027,.065,.0032,96)
        for i in range(12):
            a=tau*i/12
            rod('Bearing • cage','Ti oxide',at(d-.038,.054,a),at(d-.021,.054,a),.0047,9)
        rod('Bearing • spindle','Graphite',at(-w-.027,0,0),at(d-.021,0,0),.047,48)
        # Braided hydraulic line with a pair of crimp ferrules.
        points=[at(-w-.008,.073,1.23),at(-w+.044,.142,1.16),at(-.068,.166,1.21),at(d-.039,.167,1.38)]
        if not front:points=[(x,y,2*z-zz) for x,y,zz in points]
        pipe('Caliper • brake line','Satin',path(points,9),.004,12)
        for k in (0,2):
            m,n=map(V,points[k:k+2]);rod('Caliper • ferrule','Steel',m.lerp(n,.2),m.lerp(n,.39),.006,12)
for s in sides:
    for ft in (True,False):corner(s,ft)
