"""Berlin front wing. Three swept airfoils and independent carbon footplates."""
section('06   /   Front wing   ·   Berlin')
def arcChord(t):
    return .5-.5*cos(pi*t)
def foilDepth(t,coeff):
    # Modified NACA thickness, thin trailing edge with a finite radius
    return coeff*(.2969*sqrt(t)-.1260*t-.3516*t*t+.2843*t**3-.1036*t**4)*8.32
def wshape(x):
    return sample([(0.,-2.931,.094,.215,.124,.134,.051,.041,.054),
       (.095,-2.916,.100,.215,.123,.135,.048,.041,.053),
       (.167,-2.887,.109,.213,.126,.141,.048,.043,.056),
       (.308,-2.824,.135,.209,.132,.151,.049,.051,.067),
       (.455,-2.747,.165,.207,.137,.154,.051,.053,.071),
       (.537,-2.718,.164,.209,.139,.152,.051,.051,.07),
       (.59,-2.71,.160,.209,.139,.152,.049,.048,.062),
       (.637,-2.705,.154,.208,.136,.152,.046,.044,.056)],x)
def air(s,i,u,v):
    x=lerp([0,.086,.094][i],.632,u)
    z,h,c0,c1,c2,a,b,c=wshape(x)
    base=z+[0,c0-.018,c0+c1-.036][i]
    y=h+[0,a+.018,a+b+.036][i]
    t=arcChord(abs(v))
    w=[c0,c1,c2][i];dy=[a,b,c][i]
    camber=[.014,.0076,.0064][i]*(4*t*(1-t))
    f=foilDepth(t,[.0205,.012,.0109][i])
    return V((s*x,y+dy*(.38*t+.62*t*t)-camber+copysign(f,v),base+t*w))
def wingtex(i,s,u,v):
    if i==2 and v>0:
        return 'Alloy',lambda p,u,v:tile('Flap',1-u if s>0 else u,arcChord(v))
    if v<0 and i>0:return 'Carbon',lambda p,u,v:(-p.x*8.22,-p.z*8.22)
    return 'Titanium',None
def closeSection(name,m,pts,axis):
    rr=[V(p) for p in pts]
    n=len(rr)
    center=sum(rr,V())/n
    a,b,c=rr[0],rr[n//3],rr[2*n//3]
    mesh(name,m,rr+[center],[(n,j,(j+1)%n) for j in range(n)],None,False,(b-a).cross(c-a).dot(V(axis))<0)
wingT=line(steps(68,38,20),-1,1)
wingU=lin(steps(96,54,26))
for s in sides:
    for i,title in enumerate(('Mainplane','Intermediate foil','Revolut   /   upper flap')):
        with attach('Chassis' if i==0 else 'Front flap '+side(s)):
            def wingfn(u,v):return air(s,i,u,v)
            skin(title+'   ·   '+side(s),wingU,wingT,wingfn,lambda u,v:wingtex(i,s,u,v),flip=s>0,close_v=True)
            for u in (0,1):
                if i==0 and u==0:continue
                # Pair upper and lower vertices to avoid a fan across the hollow camber.
                grid('Foil edge','Graphite',34,1,lambda w,v:wingfn(u,-w).lerp(wingfn(u,w),v),aim=(s*(2*u-1),0,0))
            seam('Carbon trailing edge',[wingfn(u,1) for u in wingU],.00118,'Black')
            if i==2:
                for u in (.043,.939):
                    rails('Flap   /   inspection seam',lambda v:wingfn(u,v),.0,1,27,.00061,'Graphite')
    # Nose spurs, swept inward towards the nose to meet the underside hard points.
    def pylon(u,v):
        a=v*tau;x=lerp(.127,.063,u)+.009*sin(u*pi);z=lerp(-2.792,-2.748,u)
        return (s*(x+(.012+.009*u)*sp(sin(a),.69)),.099+.125*u+.009*cos(a),z+(.082+.022*u)*sp(cos(a),.68))
    surf('Bifurcated nose pylon   /   '+side(s),'Titanium',32,44,pylon,flip=s<0)
    for t in (0,.914):
        seam('Pylon fillet',[pylon(t,v) for v in lin(48)],.0034,'Titanium',closed=True)
    for i in (1,2):
        with attach('Front flap '+side(s)):
            for u in (.025,.919):
                k=air(s,i,u,-.4)
                block('Underside bracket','Graphite',k+V((0,-.016,.005)),(.006,.039,.058),.0026)
                bolt(k+V((s*.003,-.021,.008)),(s,0,0),.0041)
    # Carbon fence and curved upper seam. The Visit Qatar decal is in
    # side elevation, separate from the silver slotted elements.
    endprof=[(-2.713,.134),(-2.699,.209),(-2.676,.251),(-2.633,.299),(-2.535,.354),
      (-2.382,.391),(-2.246,.398),(-2.185,.394),(-2.167,.38),(-2.15,.302),(-2.097,.153),(-2.086,.119),
      (-2.187,.112),(-2.389,.108),(-2.56,.112),(-2.662,.116)]
    edge=fillet('',endprof,[.021,.021,.027,.042,.059,.065,.034,.018,.016,.016,.018,.006,.017,.04,.051,.026],7)
    fence=slab('Outer endplate   /   '+side(s),'Deco',edge,s*.629,.013,axis=0,uv=panel('Qatar',s,-2.65,-2.11,.155,.401),chamfer=.003)
    fence.data.materials.append(mats['Carbon'])
    for poly in fence.data.polygons:
        if poly.normal.x*s<.91:
            poly.material_index=1
            for li in poly.loop_indices:
                q=fence.data.vertices[fence.data.loops[li].vertex_index].co
                fence.data.uv_layers[0].uv[li].vector=(-q.y*8.22,q.z*8.22)
    # Duct-like lip curves out under each endplate and turns upwards at the far edge.
    def shoe(t,v):
        x,y=cat([(.594,.137),(.625,.119),(.676,.108),(.74,.103),(.786,.111),(.816,.144),(.849,.153),(.881,.134),(.895,.095)],t*8)
        z0=lerp(-2.707,-2.576,ease(t))
        z1=lerp(-2.084,-2.057,ease(t))
        return V((s*x,y+.007*sin(v*pi)-.013*v+.017*v**6,lerp(z0,z1,v)))
    surf('Footplate   /   rolled overhang','Carbon',72,32,shoe,planeUV(1),aim=(0,1,0))
    surf('Footplate   /   underside','Black gloss',72,32,lambda u,v:shoe(u,v)-V((0,.006,0)),aim=(0,-1,0))
    for v in (0,1):pipe('Footplate   /   bullnose','Black gloss',[shoe(t,v)-V((0,.003,0)) for t in lin(86)],.00365,10)
    for t in (0,1):pipe('Footplate   /   edge','Black',[shoe(t,v)-V((0,.003,0)) for v in lin(38)],.00377,10)
    # Launch photographs show a low carbon scrolled lip beyond the fence.
    for k in range(2):
        rails('Floor lip   /   streak',lambda t:shoe(.535+.125*k,t),.238,.88,35,.0017,'Black gloss')
    for z,h in ((-2.552,.177),(-2.457,.221),(-2.243,.319),(-2.224,.211),(-2.148,.15),(-2.621,.26)):
        bolt((s*.6357,h,z),(s,0,0),.0041,'Graphite','Endplate   /   insert')
