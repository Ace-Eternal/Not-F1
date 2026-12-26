"""SF-26 adjustments, fastener seats and optical hardware. Positive Z points aft."""
section('09  •  Body hardware')
def source_tree(k,mask):
    pts,f=world_source(k)
    return BVHTree.FromPolygons(pts.tolist(),f[mask].tolist(),all_triangles=True)
def seat(tree,p,d,reach=.009):
    origin=V(p);axis=V(d).normalized()
    h,n,i,l=tree.ray_cast(origin+axis*reach,-axis,reach*2)
    if h is None:return None
    if n.dot(axis)<0:n=-n
    return h,n
def sink(p,n,r,finish='Gunmetal',label='Quarter turn'):
    """Conical countersink, real hex pocket, blackened bottom."""
    p=V(p);n=V(n).normalized()
    u=n.orthogonal().normalized();v=n.cross(u)
    pts=[];faces=[];steps=12
    for rad,t in [(1.1,-.18),(1.054,.038),(.962,.082),(.88,.18),(.56,.195),(.437,.124),(.414,-.04)]:
        for k in range(steps):
            ang=k*tau/steps;rr=rad*(.8660254 if k%2 and rad<.56 else 1)
            pts.append(p+r*(rr*(cos(ang)*u+sin(ang)*v)+t*n))
            j=len(pts)-1
            if j>=steps:
                a=j-steps;b=a+1 if k<steps-1 else a+1-steps
                faces.append((a,b,b+steps,j))
    mesh(label+' • sunk socket',finish,pts,faces,smooth=False)
    mesh(label+' • black oxide','Duct',pts[-steps:],[tuple(range(steps))],smooth=False)
def panel_hardware():
    d=original(1);count=0;fitted=[]
    for j in range(64,215):
        tri=d['tri'][d['index']==j]
        q=vertices(1,j);span=np.ptp(q,0);dims=np.sort(span)
        if not (8<=len(tri)<=16 and .0057<dims[2]<.013 and dims[1]>.0041 and dims[0]<.0065):continue
        p=V((q.max(0)+q.min(0))*.5)
        n=V(np.mean(d['norm'][tri].reshape(-1,3),0))
        if n.length<.32:continue
        n.normalize()
        # Only use a visible original marker if a ray also finds its seat.
        hits=[]
        for k in [22,27,0,24,26]:
            for direction in [n,-n]:
                hit=seat(trees[k],p,direction,.005)
                if hit:
                    point,N=hit
                    if N.dot(n)<0:N=-N
                    if N.dot(n)>.64:hits.append(((point-p).length,k,point,N))
        if not hits:continue
        gap,k,point,N=min(hits,key=lambda v:v[0])
        owner='Chassis'
        if abs(p.x)>.516 and -1.83<p.z<-1.266:owner='KingF'+side(1 if p.x>0 else -1)
        if p.z< -2 and abs(p.x)<.597:owner='FrontFlap'
        # Bring the head out just beyond the original two-dimensional mark.
        h=point+N*max(.000037,min(.00088,(p-point).dot(N)+.000048))
        with attach(owner):sink(h,N,float(dims[2])*.417,'Ti oxide' if j%5==0 else 'Gunmetal','Dzus %03d'%j)
        count+=1;fitted.append(dict(marker=int(j),source=k,owner=owner,gap_m=gap,seat=tuple(point),normal=tuple(N)))
    (ROOT/'checks/fittings.json').write_text(json.dumps(fitted,indent=1))
    print('Ray-seated markers',count)
panel_hardware()
frontBase=source_tree(0,(front==0)&(original(0)['index']==1))
frontLow=source_tree(0,front==1);frontTop=source_tree(0,front==2)
nose=source_tree(0,original(0)['index']==8)
tailBase=source_tree(0,original(0)['index']==13)
tailLow=source_tree(0,original(0)['index']==21)
tailTop=source_tree(0,original(0)['index']==23)
def aero_seat(tree,x,z,y,up=1):
    p=V((x*.001,y*.001+LIFT,z*.001))
    hit=seat(tree,p,(0,up,0),.019)
    assert hit,(x,z,y)
    return hit
AERO_LINKS=[]
FRONT_TRAVEL=radians(7.5);REAR_TRAVEL=radians(20.0)
def linkage(name,key,foot,cap,r):
    # The two journals sit on measured faces. Use the chord angle and length
    # between them so the telescoping rod never detaches from either pin.
    (a,n),(b,m)=foot,cap
    A=a+V((0,copysign(r*1.65,n.y),0));B=b+V((0,copysign(r*1.65,m.y),0))
    assert abs(A.x-B.x)<1e-5
    rail='Actuator'+name;slide='Piston'+name
    group(rail,A,'Chassis');group(slide,B,rail)
    AERO_LINKS.append(dict(key=key,base=tuple(A),tip=tuple(B),rail=rail,slide=slide))
    for key0,point,N,centre in [('Chassis',a,n,A),(key,b,m,B)]:
        with attach(key0):
            rod('Bracket • ferrule','Graphite',point-N*r*.68,centre,r*1.22,16)
            rod('Bracket • insert','Ti oxide',point-N*r*.21,point+N*r*.33,r*1.81,16)
            rod('Turnbuckle • eye','Gunmetal',centre-V((2*r,0,0)),centre+V((2*r,0,0)),r*1.6,18)
            for j in sides:
                axis=V((j,0,0))
                sink(centre+axis*(2*r),axis,r*1.19,'Bare alloy','Clevis')
    with attach(rail):
        rod('Actuator • sleeve','Gunmetal',A,A.lerp(B,.65),1.24*r,16)
        rod('Actuator • travel stop','Ti oxide',A.lerp(B,.57),A.lerp(B,.659),1.52*r,8)
    with attach(slide):rod('Actuator • polished piston','Steel',B,B.lerp(A,.69),.81*r,18)
for s in sides:
    tag=side(s)
    section('04  •  Front wing')
    linkage('FW'+tag,'FrontFlap',aero_seat(frontBase,s*566,-2390,212),aero_seat(frontLow,s*566,-2349,241),.00245)
    for x,z,y,layer,owner in [(362,-2534,191,frontBase,'Chassis'),(539,-2469,206,frontBase,'Chassis'),
       (483,-2232,273,frontLow,'FrontFlap'),(482,-2113,324,frontTop,'FrontFlap'),(553,-2307,247,frontLow,'FrontFlap')]:
        h,n=aero_seat(layer,s*x,z,y)
        with attach(owner):sink(h,n,.00255,'Gunmetal','Foil')
    section('06  •  Rear wing')
    for slot,x,z0,h0,z1,h1 in [('I',243,2419,852,2464,865),('O',562,2426,893,2468,917)]:
        linkage('RW'+slot+tag,'RearFlap',aero_seat(tailBase,s*x,z0,h0),aero_seat(tailLow,s*x,z1,h1,-1),.00224)
    # The transverse journal is concentric with the kinematic axis.
    pivot=origins['RearFlap']
    test=seat(trees[0],pivot+V((s*.61,0,0)),(s,0,0),.023)
    if test:
        hit,n=test
        for x0,x1,r0,finish in [(.556,.582,.0054,'Ring satin'),(.577,.598,.0071,'Gunmetal'),(.593,abs(hit.x),.0096,'Rim gloss')]:
            rod('Hinge • bearing',finish,(s*x0,pivot.y,pivot.z),(s*x1,pivot.y,pivot.z),r0,24)
        sink(hit,n,.00458,'Steel','Aero hinge')
section('04  •  Front wing')
linkage('FWC','FrontFlap',aero_seat(nose,0,-2388,281,-1),aero_seat(frontLow,0,-2375,223),.0039)
section('06  •  Rear wing')
linkage('RWC','RearFlap',aero_seat(tailBase,0,2393,853),aero_seat(tailLow,0,2456,861,-1),.0028)
for row in AERO_LINKS:
    A,B=V(row['base']),V(row['tip']);O=origins[row['key']]
    angle=FRONT_TRAVEL if row['key']=='FrontFlap' else REAR_TRAVEL
    lengths=[(O+Matrix.Rotation(angle*i/24,3,'X')@(B-O)-A).length for i in range(25)]
    print(row['rail'],lengths[0],min(lengths),max(lengths))
section('13  •  Thermal protection')
material('Titania','ffffff',.88,.31,'Titania',.12,'Titania',.49)
def exhaust():
    # 36-point factory roll transitions to a round, double-lipped hot side.
    def coord(t,z,r):
        return V((.000045+r*cos(t),.55745+LIFT+.01728*(z-2.4068)+r*sin(t),z))
    def body(label,m,profile,flip=False):
        def point(u,v):
            z,r=profile[round(v*(len(profile)-1))]
            return coord(u*tau,z,r)
        grid('Turbo • '+label,m,144,len(profile)-1,point,lambda p,u,v:(u,.01+.98*sat((p.z-2.271)/.136)),flip=flip)
    body('Heat affected zone','Titania',[(2.273,.0517),(2.28,.05215),(2.289,.05225),(2.313,.05222),
        (2.336,.05217),(2.371,.05215),(2.39,.05214),(2.4048,.05218)])
    body('Rolled edge','Ti oxide',[(2.401,.0522),(2.4046,.05228),(2.40605,.05209),(2.4068,.05173),
       (2.4071,.05113),(2.407,.05008),(2.4066,.04963),(2.4053,.04928),(2.4026,.04931)])
    body('Gas side','Inconel',[(2.4028,.04929),(2.391,.04927),(2.376,.04926),(2.347,.04906)])
    body('Bore','Duct',[(2.3471,.0491),(2.301,.04885),(2.275,.0486),(2.272,.0372)])
    for z in [2.291,2.377,2.4]:
        # Overlapping pulsed TIG scallops in the circumferential bead.
        def bead(u,v):
            a=tau*u
            d=z+(v-.5)*.0033+.00037*sin(76*a+.5*pi*v)
            radius=.05212+.00063*max(0,sin(pi*v))**.79*(1+.19*cos(76*a+2*pi*v))
            return coord(a,d,radius)
        grid('TIG • circumferential seam','Titanium' if z!=2.377 else 'Heat blue',304,6,bead)
    for z in (2.3988,2.382,2.302):
        pipe('Exhaust • draw mark','Heat' if z>2.36 else 'Ti oxide',[coord(i*tau/116,z,.052148) for i in range(116)],.000147,5,closed=True)
exhaust()
section('12  •  Rain light clusters')
def optics():
    def ring(name,p,axis,profile,n,mat):
        axis=V(axis).normalized();u=axis.orthogonal().normalized();w=axis.cross(u)
        def edge(i,j):
            z,r=profile[round(j*(len(profile)-1))]
            rad=r*(cos(tau*i)*u+sin(tau*i)*w)
            if name=='ERS • retaining flange':rad.y*=1.357 if r<.025 else 1.231
            return p+axis*z+rad
        return grid(name,mat,n,len(profile)-1,edge)
    middle=V((0,.408175+LIFT,2.7368));up=V((0,0,1))
    for m,r0 in [('Gunmetal',.0376),('Ruby',.03565),('Gunmetal',.02112)]:
        ring('ERS • retaining flange',middle,up,[(0,r0+.0013),(.0012,r0+.001),(.0016,r0-.0001),(0,r0-.00073)],96,m)
    for j in range(20):
        angle=j*pi/10
        aim=middle+V((.02835*cos(angle),.03715*sin(angle),0))
        h=seat(trees[25],aim,up,.01)
        assert h is not None
        p,N=h
        ring('ERS • reflector',p,N,[(-.0006,.0022),(.0013,.00427),(.0022,.00429),(.0024,.00385),(.00125,.00221),(.0002,.00198)],16,'Bare alloy')
        oval('ERS • ruby optic','Red lens',p+up*.0023,(.00389,.00389,.00176),12)
        ring('ERS • LED',p,N,[(.00325,.00321),(.00428,.0024),(.00446,.00146),(.0045,.00001)],16,'Red diode')
    for s in sides:
        for j in range(18):
            y=.8073+LIFT+.00992*j
            q=V((s*(.6057+.00046*j/17),y,2.702))
            hit=seat(trees[25],q,up,.0075)
            if not hit:hit=seat(trees[0],q,up,.006)
            assert hit,(s,j)
            p=hit[0]
            block('Fin • lamp bezel','Graphite',p,(.0071,.0097,.0033),.00088)
            ring('Fin • reflector',p,up,[(.0011,.0022),(.002,.00341),(.00241,.00328),(.0024,.0022)],12,'Bare alloy')
            block('Fin • Fresnel lens','Red lens',p+up*.00241,(.0058,.0082,.0025),.0011)
            block('Fin • emitter','Red diode',p+up*.00375,(.0038,.00582,.00072),.00032)
    section('08  •  Optics')
    # Follow the actual paired camera windows, one forward and one rearward.
    for j,sign,width in [(215,-1,.0099),(216,1,.00536)]:
        pts=vertices(1,j)
        centre=V(pts.mean(0));a=V((0,0,sign))
        hit=seat(trees[1],centre,a,.004)
        p,N=hit if hit else (centre,a)
        for label,m,r,z0,z1 in [('gasket','Black',1.05,-.002,.0006),('bayonet','Gunmetal',.94,.0004,.0022),
                                ('lens','Lens',.805,.0017,.00245),('iris','Sapphire',.504,.0024,.00256)]:
            rod('Onboard • '+label,m,p+N*z0,p+N*z1,width*r,44)
        ring('Onboard • optical edge',p,N,[(.00201,width*.846),(.00265,width*.825),(.00269,width*.752),(.00225,width*.701)],48,'Tint')
        u=N.orthogonal().normalized()
        oval('Onboard • glint','Glass',p+N*.00254+u*(width*.39),(.00066,.00094,.00036),12)
    for s in sides:
        for i in [0,1]:
            p=V((s*(.064+.026*i),1.164+LIFT,.386))
            hit=seat(trees[30],p,(0,1,0),.022) or seat(trees[22],p,(0,1,0),.022)
            if hit:sink(*hit,.00229,'Gunmetal','Camera access')
        # Gasket around the actual cut edge of the convex glass.
        v=vertices(29,int(s>0));c=v.mean(0)
        a=np.arctan2(v[:,1]-c[1],(v[:,0]-c[0])*.22)
        v=v[np.argsort(a)]
        outline=[V(h) for h in v if abs(h[1]-c[1])>.016 or abs(h[0]-c[0])>.079]
        if outline:pipe('Mirror • silicone seal','Black',outline,.00105,8,closed=True)
        for j in range(4):
            for k in range(2):
                p=V((s*(.6807+.0052*j),.783+LIFT+.0096*k,-.451))
                h=seat(trees[31],p,(s*.79,0,-.61),.035)
                if not h:continue
                p,N=h
                rod('Mirror • photodiode','Bare alloy',p-N*.0004,p+N*.00081,.00179,14)
                rod('Mirror • LED','White',p+N*.0008,p+N*.0011,.00136,12)
optics()
