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


section('09  •  Bodywork hardware')

def fasteners():
    # 原细节网格中的小圆面标出紧固件位置。二次射线求落点和法线，避免平面贴片悬空。
    fitted=[]
    for k in (0,3):
        d=np.load(ROOT/f'work/{k:02}.npz')
        pos=d['pos'].copy()
        pos[:,1]+=LIFT
        for j in np.unique(d['index']):
            faces=d['tri'][d['index']==j]
            if len(faces)>24:continue
            vertices=pos[faces].reshape(-1,3)
            span=np.sort(np.ptp(vertices,axis=0))
            if not (.004<span[2]<.016 and span[1]>.003 and span[0]<.007):continue
            p=V((vertices.min(0)+vertices.max(0))*.5)
            normal=V(d['norm'][faces].reshape(-1,3).mean(0))
            if normal.length<.48:continue
            normal.normalize()
            if normal.dot(V((p.x,p.y-.38,0)))<0:normal.negate()
            hits=[]
            for material_id in [8,9,4,2]:
                q=surface(material_id,p,normal)
                if q and (q[0]-p).length<.0026:hits.append(q)
            if not hits:continue
            hit,n=min(hits,key=lambda v:(v[0]-p).length)
            if any((hit-v).length<.003 for v in fitted):continue
            fitted.append(hit)
            owner=ownership[k][j][4]
            with attach(owner):
                bolt(hit+n*.00016,n,float(span[1])*.392,'Ti oxide' if j%4==0 else 'Gunmetal','Flush quarter turn')
                a=n.orthogonal().normalized()*span[1]*.225
                m=hit+n*(.00016+span[1]*.074)
                rod('Quarter turn • slot','Duct',m-a,m+a,.00034,6)
    print('Ray fitted',len(fitted))
fasteners()

for s in sides:
    tag=side(s)
    section('04  •  Front wing')
    # 每侧前翼沿独立后掠轴布置轴套与端盖。
    key='FrontFlap'+tag
    hinge=MODEL['hinges'][key]
    origin=V(hinge['center'])
    direction=V(hinge['axis'])*s
    for t in (-.224,.235):
        hub=origin+direction*t
        rod('Flap • axle sleeve','Graphite',hub-direction*.008,hub+direction*.008,.0048,18)
        bolt(hub+direction*(.008 if t>0 else -.008),direction*(1 if t>0 else -1),.0033,'Steel','Flap • pivot')
    for x,h,z in [(.13,.207,-2.633),(.36,.193,-2.613),(.508,.191,-2.605),(.089,.18,-2.704),(.208,.184,-2.69),(.265,.186,-2.684)]:
        hit=surface(4,(s*x,h,z),(0,1,0))
        if hit:bolt(hit[0],hit[1],.0027,'Graphite','Foil insert')
    with attach(key):
        for x,h,z in [(.216,.255,-2.416),(.435,.292,-2.304),(.505,.303,-2.286)]:
            hit=surface(4,(s*x,h,z),(0,1,0))
            if hit:bolt(hit[0],hit[1],.0026,'Gunmetal','Flap insert')
        # 桥接件的两端均落在同一运动组件上。
        p=surface(4,(s*.529,.295,-2.327),(0,1,0))
        q=surface(4,(s*.538,.308,-2.259),(0,1,0))
        if p and q:bridge('Slot adjuster',p[0]+p[1]*.003,q[0]+q[1]*.003,s,.00255)
    section('05  •  Suspension and uprights')
    for x,y,z in [(.177,.427,-1.678),(.178,.55,-1.712),(.172,.465,-1.514),(.187,.474,1.539),(.168,.52,1.768)]:
        hit=surface(2,(s*x,y,z),(s,0,0))
        if hit:bolt(hit[0],hit[1],.0053,'Ti oxide','Suspension clevis')
    with attach('KingF'+tag):
        for x,y,z in [(.59,.44,-1.62),(.585,.334,-1.75),(.589,.245,-1.77)]:
            hit=surface(4,(s*x,y,z),(-s,0,0))
            if hit:bolt(hit[0],hit[1],.0041,'Graphite','Duct locator')
    section('06  •  Rear wing')
    c=V(MODEL['hinges']['RearFlap']['center'])
    rod('Wing • pivot shaft','Steel',c+V((s*.515,0,0)),c+V((s*.553,0,0)),.0045,24)
    bolt(c+V((s*.553,0,0)),(s,0,0),.0054,'Graphite','Wing • bearing')
    with attach('RearFlap'):
        for j in (0,1):
            p=(s*.314,.9+.008*j,2.343+.026*j)
            hit=surface(8,p,(0,1,0))
            if hit:bolt(hit[0],hit[1],.0028,'Graphite','Slot gap')
    section('12  •  Rain light clusters')
    for j in range(12):
        p=V((s*.5686,.812+.01247*j,2.5264))
        hit=surface(5,p,(0,0,1))
        if hit:p=hit[0]
        block('Vertical lamp • gasket','Black',p,(.0117,.0124,.0038),.0012)
        block('Vertical lamp • optic','Red lens',p+V((0,0,.0023)),(.0103,.0111,.0031),.0013)
        block('Vertical lamp • emitter','Red diode',p+V((0,0,.004)),(.0068,.0061,.0007),.0003)
    section('08  •  Optics')
    # 以镜面边界构造独立胶圈，和左右反射面共用实测法线。
    data=np.load(ROOT/('work/07.npz' if s<0 else 'work/10.npz'))
    v=data['pos'].copy()
    v[:,1]+=LIFT
    pts=np.unique(np.round(v,6),axis=0)
    n=V(MODEL['mirrors'][tag]['normal'])
    centre=pts.mean(0)
    angle=np.arctan2(pts[:,1]-centre[1],pts[:,0]-centre[0])
    from collections import Counter
    loops=Counter()
    for tri in data['tri']:
        for i in range(3):
            u,w=tuple(v[tri[i]]),tuple(v[tri[i-1]])
            loops[tuple(sorted((u,w)))]+=1
    edges={k for e,f in loops.items() if f==1 for k in e}
    if edges:
        outline=sorted(edges,key=lambda a:atan2((a[1]-centre[1])*3,a[0]-centre[0]))
        pipe('Mirror • rubber gasket','Soft black',[V(p)+n*.00045 for p in outline],.00142,9,closed=True)
    for x,y,z in ((.61,.817,-.51),(.53,.818,-.524)):
        hit=surface(8,(s*x,y,z),(0,1,0))
        if hit:bolt(hit[0],hit[1],.0022,'Ti oxide','Mirror • adjuster')
    for i in range(4):
        p=V((s*(.635+.007*i),.792,-.56))
        hit=surface(5,p,(0,0,-1))
        if hit:oval('Mirror • warning lens','Red lens',hit[0],(.0026,.0036,.0016),10)
section('12  •  Rain light clusters')
# W17 实车的中央灯是椭圆灯环，中心保持黑色。
for z,r0,mat in [(2.4884,.043,'Shadow'),(2.489,.041,'Graphite'),(2.490,.038,'Enamel')]:
    pipe('Rain • surround',mat,[(0,.4115,z-.003),(0,.4115,z)],r0,76,flat=1.232)
for j in range(28):
    a=tau*j/28
    x,y=.0308*cos(a),.4115+.0385*sin(a)
    rod('Rain • reflector','Bare alloy',(x,y,2.4897),(x,y,2.4911),.00386,16)
    oval('Rain • optic','Red lens',(x,y,2.4918),(.00368,.00368,.002),12)
    disk('Rain • diode','Red diode',(x,y,2.4937),.00249,axis=2,n=16)
for s in sides:
    for t in sides:bolt((s*.035,.4115+t*.041,2.4892),(0,0,1),.0026,'Graphite','Lamp retention')

section('13  •  Thermal protection')
def outlet():
    for name,mat,profile in [('Heat tint','Heat',[(-.067,.0471),(-.049,.0475),(-.034,.0475)]),
       ('Weld land','Inconel',[(-.034,.0475),(-.019,.0476),(-.01,.0476)]),
       ('Lip','Ti oxide',[(-.01,.0476),(-.004,.0474),(.003,.0473),(.004,.0466),(.0041,.0458),(.0036,.0452),(.002,.0448)]),
       ('Gas side','Duct',[(.002,.0448),(-.018,.0443),(-.065,.0438)])]:
        def edge(u,v):
            d,r0=profile[round(v*(len(profile)-1))]
            return (r0*sin(tau*u),.54444+r0*cos(tau*u)+.044*d,2.178+d-.044*r0*cos(tau*u))
        grid('M17 • '+name,mat,128,len(profile)-1,edge,flip=True)
    for index,d in enumerate([-.05,-.034,-.011,.0001]):
        pipe('Exhaust • weld bead',['Heat','Titanium','Inconel','Ti oxide'][index],
             [(.0476*cos(a*tau/160),.54444+.0476*sin(a*tau/160)+d*.044,2.178+d-.0021*sin(a*tau/160)) for a in range(160)],
             [.00069+.00011*cos(tau*j/4) for j in range(160)],7,closed=True)
    disk('Turbo • bore','Shadow',(0,.541,2.111),.0448,2,n=80)
outlet()
