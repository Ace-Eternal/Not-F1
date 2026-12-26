"""Attach mechanical detail in the source's coordinate system.
Surface fastener seats are taken from the manufacturer's panel graphics."""
section('09  •  Bodywork hardware')
def fitted_fasteners():
    d=np.load(ROOT/'work/01.npz')
    pos=d['pos'].copy();pos[:,1]+=LIFT
    count=0
    for j in np.unique(d['index']):
        tri=d['tri'][d['index']==j];q=pos[tri].reshape(-1,3)
        span=np.ptp(q,0);dims=np.sort(span);p=(q.max(0)+q.min(0))*.5
        if not (10<=len(tri)<=19 and .0058<dims[2]<.012 and dims[1]>.004 and dims[0]<.0058 and abs(p[2])<1.89):continue
        normal=np.mean(d['norm'][tri].reshape(-1,3),0);normal=V(normal)
        if normal.length<.45:continue
        normal.normalize()
        if normal.dot(V((p[0],p[1]-.38,0)))<0:normal=-normal
        with attach(("King"+("F" if p[2]<0 else "R")+side(1 if p[0]>0 else -1)) if abs(p[0])>.50 and abs(p[2])>1.39 and p[1]<.61 else "Chassis"):bolt(V(p)+normal*.00004,normal,float(dims[2])*.412,'Ti oxide' if j%3==0 else 'Gunmetal','Quarter turn')
        count+=1
    print('Panel fasteners',count)
fitted_fasteners()
def surface(k,p,axis):
    axis=V(axis).normalized()
    hit,n,_,dist=trees[k].ray_cast(V(p)+axis*.04,-axis,.08)
    if hit is None:return None
    if n.dot(axis)<0:n=-n
    return hit,n
def bridge(name,a,b,s,rad):
    a,b=V(a),V(b);d=(b-a).normalized()
    rod(name+' • sleeve','Graphite',a,a.lerp(b,.58),rad*1.3,18)
    rod(name+' • shaft','Steel',a.lerp(b,.5),b,rad,16)
    rod(name+' • stop','Ti oxide',a.lerp(b,.46),a.lerp(b,.54),rad*1.5,12)
    for p in [a,b]:
        rod(name+' • journal','Graphite',p-V((rad*1.6,0,0)),p+V((rad*1.6,0,0)),rad*2,18)
        for h in (-1,1):
            bolt(p+V((h*rad*1.61,0,0)),(h,0,0),rad*1.25,'Bare alloy',name+' • clevis')
for s in sides:
    tag=side(s)
    section('04  •  Front wing')
    # Joints at the actual fences inside the donor's slots.
    for x,y,z0,z1 in [(.225,.216,-2.545,-2.481),(.448,.22,-2.395,-2.353),(.082,.228,-2.58,-2.535)]:
        base=surface(4,(s*x,y,z0),(0,1,0));top=surface(4,(s*x,y+.042,z1),(0,1,0))
        if base and top:
            p=base[0]+base[1]*.0015;q=top[0]-V((0,.002,0))
            bridge('Slot adjuster',p,q,s,.00255)
    for x,h,z0 in [(.13,.207,-2.633),(.36,.191,-2.613),(.508,.186,-2.605),(.089,.18,-2.704),(.208,.184,-2.69),(.265,.186,-2.684)]:
        hit=surface(4,(s*x,h,z0),(0,1,0))
        if hit:bolt(hit[0],hit[1],.0023,'Graphite','Foil insert')
    with attach('FrontFlap'+tag):
        for x,h,z0 in [(.216,.255,-2.47),(.437,.296,-2.294),(.491,.291,-2.27)]:
            hit=surface(4,(s*x,h,z0),(0,1,0))
            if hit:bolt(hit[0],hit[1],.0026,'Gunmetal','Flap insert')
    # Actual fastener and airfoil coordinates on the upper wishbone.
    section('05  •  Suspension and uprights')
    for x,h,z0 in [(.147,.565,-1.831),(.148,.44,-1.831),(.162,.468,-1.761)]:
        bolt((s*x,h,z0),(s,0,0),.0062,'Ti oxide','Inboard joint')
    with attach('KingF'+tag):
        for x,h,z0 in [(.58,.42,-1.62),(.564,.331,-1.75),(.595,.231,-1.78)]:
            bolt((s*x,h,z0),(s,0,0),.0046,'Graphite','Duct locator')
    section('06  •  Rear wing')
    for a in (0,.011):
        rod('Upper pivot • bearing','Graphite',(s*.524,.95,2.266+a),(s*.542,.95,2.266+a),.0079,24)
        bolt((s*.542,.95,2.266+a),(s,0,0),.005,'Steel','Aero hinge')
    section('12  •  Rain light clusters')
    for j in range(11):
        p=(s*.562,.8+.01412*j,2.437+.015*j/10)
        hit=surface(4,p,(0,0,1))
        if hit:p=hit[0]+V((0,0,.001))
        block('Vertical lamp • gasket','Black',p,(.012,.013,.005),.0017)
        block('Vertical lamp • optic','Red lens',V(p)+V((0,0,.0027)),(.0102,.0111,.004),.0017)
        block('Vertical lamp • emitter','Red diode',V(p)+V((0,0,.0048)),(.0065,.005,.00087),.00034)
    section('08  •  Optics')
    # A ring and an optical element on the onboard pod.
    for d,r0,mat in [(0,.014,'Black'),(.0017,.011,'Graphite'),(.003,.0088,'Lens')]:
        rod('T-camera • lens cell',mat,(0,1.133,.08-d),(0,1.133,.077-d),r0,36)
    for j in range(2):
        bolt((s*.025,1.063,.081+.023*j),(s,0,0),.0026,'Graphite','Camera stud')
section('12  •  Rain light clusters')
for z0,r0,mat in [(2.447,.042,'Shadow'),(2.448,.0399,'Graphite'),(2.449,.0385,'Enamel')]:
    rod('ERS • weatherproof bezel',mat,(0,.393,z0-.004),(0,.393,z0),r0,96)
for k,(n,r0) in enumerate([(20,.033),(14,.0226),(8,.012)]):
    for j in range(n):
        t=tau*(j+k*.5)/n;x=r0*cos(t);y=.393+r0*sin(t)
        rod('ERS • reflector cup','Bare alloy',(x,y,2.449),(x,y,2.4502),.0045,12)
        oval('ERS • lens','Red lens',(x,y,2.451),(.0041,.0041,.0021),12)
        disk('ERS • emitter','Red diode',(x,y,2.4531),.00247,2,n=14)
for x in (-.032,.032):
    for y in (.351,.435):bolt((x,y,2.447),(0,0,1),.0027,'Ti oxide','Rain light')
section('13  •  Thermal protection')
def outlet():
    # Multi-wall tailpipe runs along the donor exhaust centreline.
    for name,mat,profile in [('Heat tint','Heat',[(-.082,.0494),(-.052,.0496),(-.033,.0497)]),
      ('Weld land','Inconel',[(-.033,.0497),(-.019,.0498),(-.01,.0500)]),
      ('Lip','Ti oxide',[(-.01,.0500),(-.004,.05),(.002,.0498),(.003,.049),(.0031,.0479),(.0024,.047),(.001,.0466)]),
      ('Gas side','Duct',[(.001,.0466),(-.018,.0463),(-.073,.046)])]:
        def edge(u,v):
            d,r0=profile[round(v*(len(profile)-1))]
            return (r0*sin(tau*u),.5742+r0*cos(tau*u)-.055*d,2.098+d)
        grid('Turbo • '+name,mat,128,len(profile)-1,edge,flip=True)
    for d in [-.032,-.011,.0001]:
        pipe('Circumferential weld','Titanium',[(.04997*cos(a*tau/128),.5742+.04997*sin(a*tau/128)-d*.055,2.098+d) for a in range(128)],.00065,7,closed=True)
    disk('Turbo • bore','Shadow',(0,.578,2.03),.0468,2,n=80)
outlet()
