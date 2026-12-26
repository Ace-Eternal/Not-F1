"""Fitted driver for the original Ferrari multifunction controls."""
def wrapped_glove(grip,detail,s):
    """Round each finger around its own moving frame, keeping the cloth
    continuous through a bend and on the return under the thumb."""
    import numpy as np
    pts,faces,paths=grip.sculpt(detail)
    layout,back=grip.pattern(detail)
    tex=grip.unwrap(detail,s).copy()
    if s<0:tex=tex[:,::-1]
    free=~back
    for k,line in enumerate(paths):
        # Match each cut to its own arc in the shared handmade pattern.
        delta=np.diff(line,axis=0)
        lengths=np.linalg.norm(delta,axis=1)
        scale=9.1 if k==4 else 7.5*147/lengths.sum()
        start=1276 if k==4 else 46
        arc,angle,_=grip.rolled(pts,line,[-1,0,0] if k==4 else [0,1,0])
        chart=free&(np.abs(layout[:,:,0]-(start+arc[faces]*scale))<.0001).all(axis=1)
        theta=angle[faces]
        seam=(np.ptp(theta,axis=1)>np.pi)[:,None]
        theta=np.where(seam&(theta<0),theta+2*np.pi,theta)
        chart&=(np.abs(layout[:,:,1]-(1422-101*np.minimum(3.47,theta)))<.0001).all(axis=1)
        free&=~chart
        vertices=faces[chart]
        # The nearest point on a segment stops at its endpoint. Extend
        # across the knuckle on the bisector so no rows of fabric pile up.
        knots=np.r_[0.,lengths.cumsum()]
        tangent=grip.unit(delta)
        tangent=grip.unit(np.vstack((tangent[0],tangent[:-1]+tangent[1:],tangent[-1])))
        knot=np.argmin(np.abs(arc[:,None]-knots[None,:]),axis=1)
        gap=((pts-line[knot])*tangent[knot]).sum(axis=1)
        distance=np.where(np.abs(arc-knots[knot])<1e-7,arc+gap,arc)
        # Ease the return into unprinted suede, leaving the patches and
        # embroidery on the back of the glove at the artwork's exact scale.
        x=start+distance[vertices]*scale
        limit=1268 if k==4 else 4
        w=96 if k==4 else 159
        mask=x<limit+w
        x[mask]=limit+w*w/(2*w+limit-x[mask])
        theta=theta[chart]
        high=theta>3.18
        theta[high]=3.49-.31**2/(theta[high]-2.87)
        tex[chart,:,0]=x/2048
        tex[chart,:,1]=1-(1422-theta*101)/2048
    return np.ascontiguousarray(tex[:,::-1] if s<0 else tex,dtype=np.float32)

section('14  •  Controls')
def xy(x,y,d=0):return WC+V((x,y,d))
with attach('Rack'):
    # Shaft and locking boss behind the measured Ferrari instrument panel.
    for key,r,z,d,m in [('Sleeve',.025,-.128,-.087,'Carbon'),('Collet',.029,-.086,-.071,'Ti oxide'),
       ('Hub',.032,-.076,-.069,'Gunmetal'),('Boss',.034,-.068,-.047,'Satin')]:
        rod('Quick release • '+key,m,xy(0,0,z),xy(0,0,d),r,36)
    for j in range(12):
        a=j*tau/12
        rod('Hub • knurl','Bare alloy',xy(.03*cos(a),.03*sin(a),-.083),xy(.03*cos(a),.03*sin(a),-.072),.00158,9)
    for s in sides:
        tag=side(s)
        p=origins['Paddle'+tag]
        with attach('Paddle'+tag):
            block('Gear paddle '+tag,'Carbon',xy(s*.084,.013,-.048),(.073,.022,.008),.003,Matrix.Rotation(s*.127,3,'Y'))
            rod('Blade • stub','Graphite',p,xy(s*.072,.013,-.0465),.00446,12)
        block('Clutch blade '+tag,'Carbon',xy(s*.086,-.053,-.045),(.061,.016,.006),.0026,Matrix.Rotation(s*.123,3,'Y'))
        for j in range(2):
            y=.021-.074*j
            rod('Paddle • pivot','Steel',xy(s*.065,y-.009,-.0375),xy(s*.065,y+.009,-.0375),.00389,12)
            block('Paddle • anchor','Gunmetal',xy(s*.065,y,-.029),(.013,.017,.023),.0026)
            sink(xy(s*.065,y+.009,-.0375),(0,1,0),.00275,'Bare alloy','Paddle hinge')
        # Small cast knobs are already in the donor. Add actual ribs at the
        # depth returned by their own tread surface, leaving all prints visible.
        for x,y,dx,dy in [(.0792,.6765,.0042,.011),(.0768,.6405,.0044,.0097),(.1241,.6863,.009,.0031)]:
            for j in range(-4,5):
                p0=V((s*(x+(dx*j/4 if dx>dy else 0)),y+LIFT+(dy*j/4 if dx<dy else 0),-.432))
                hit=seat(trees[18],p0,(0,0,1),.012)
                if hit:
                    q,n=hit;w=V((.003,0,0) if dx<dy else (0,.0021,0))
                    rod('Thumbwheel • knurl','Tail gold',q-w+n*.00016,q+w+n*.00016,.000378,6)
    for x,y,z,r0 in [(-.041,.617,-.429,.0066),(.041,.617,-.429,.0066),(0,.619,-.427,.0136)]:
        for j in range(16):
            a=j*pi/8
            p=V((x+r0*cos(a),y+LIFT+r0*sin(a),z))
            h=seat(trees[18],p,(0,0,1),.014)
            if h:
                q,n=h
                rod('Manettino • scallop','Graphite',q-n*.00374,q+n*.00013,.000545,6)
    # Identification plate on the lower bevel.
    quad('44 • ID','Identity',xy(-.017,-.050,.014),xy(.017,-.050,.014),xy(.017,-.044,.014),xy(-.017,-.044,.014),lambda p,u,v:(u,v),aim=(0,0,1))
    # The original light strip contains 15 physical windows.
    for j in range(15):
        q=vertices(16,j);p=V((q.min(0)+q.max(0))/2)
        with attach('Rev%02d'%j):
            oval('Rev • lens '+str(j),'Shift lens',p+V((0,0,.00057)),(.00198,.00196,.00126),12)
    for s in sides:
        for j in range(3):
            q=vertices(13,j+3*int(s>0));p=V((q.min(0)+q.max(0))/2)
            oval('Flag • indicator',['Amber pilot','Sapphire','Green diode'][j],p+V((0,0,.0005)),(.0017,.0017,.0012),12)
# Spiral lead exits the fixed column behind the quick-release socket.
for s in sides:
    points=[xy(s*.027,-.019,-.105),xy(s*.046,-.054,-.112),xy(s*.067,-.069,-.132),xy(s*.122,-.084,-.172),xy(s*.164,-.098,-.204)]
    pipe('Harness • wheel cable','Black',path(points,8),.00335,10)
    for i in range(8):
        b=cat(points,.13+i*.11);a=cat(points,.16+i*.11)
        rod('Harness • spiral relief','Graphite',a,b,.00394,10)
section('15  •  Driver  |  optional')
group('Pilot',under='Chassis')
group('SuitTorso',under='Pilot')
group('Helmet',(0,.846,-.086),'Pilot')
group('Gloves',WC,'Rack')
with attach('SuitTorso'):
    # Reclined shoulders, HANS collar, shoulder harness and belt tabs.
    oval('Suit • torso','Nomex',(0,.466,-.086),(.135,.224,.103),steps(28,18,9),Matrix.Rotation(.57,3,'X'))
    oval('Neck seal','Leather',(0,.708,-.044),(.084,.088,.081),steps(18,12,8))
    for s in sides:
        oval('HANS • collar','Carbon',(s*.097,.664,-.042),(.037,.033,.103),steps(18,12,8))
        belt=path([(s*.093,.636,.164),(s*.088,.682,.105),(s*.079,.686,.004),(s*.069,.642,-.099),
                   (s*.057,.571,-.158),(s*.047,.479,-.207),(s*.028,.383,-.234)],7)
        pipe('Harness • shoulder strap','Enamel',belt,.024,14,flat=.16,ref=(0,1,0))
        for h in [-1,1]:
            pipe('Harness • stitched edge','Amber',[v+V((.020*h,.0034,0)) for v in belt],.00029,5)
        block('Harness • adjuster','Gunmetal',(s*.086,.685,.092),(.055,.013,.044),.0025)
        # Shoulder, elbow and cuff. The local frame of each forearm
        # follows the same two-link mechanism in Blender and the game.
        group('Sleeve'+side(s),under='Pilot')
        def dressed(pts,tag,v0,v1,nu,nv,owner,wrinkles=True):
            # Each cross-section supplies centre, two radii and the outward
            # dorsal direction. UVs cross the back of the hand exactly once.
            def point(t,angle,pad=0):
                k=t*(len(pts)-1)
                j=min(len(pts)-2,int(k));p=k-j
                x,y,z=cat([a[:3] for a in pts],k)
                w,r,angleBack=cat([a[3:] for a in pts],k)
                ca,sa=cos(angle),sin(angle)
                a=lerp(v0,v1,t)
                crease=(exp(-((a-.305)*14)**2)+.52*exp(-((a-.676)*24)**2))*(
                         .0022*sin(a*197+2*sa)+.0019*sin(a*94-2.6*sa+ca))
                # Compressed fabric bunches near the wrist, with smaller folds
                # across the base of each finger. The seams follow the cloth.
                crease+=.00152*sin(a*117-2*sa+2*ca)*exp(-((a-.581)*20)**2)
                crease+=.00102*sin(a*179+4*sa+1.2*ca)*exp(-((a-.427)*18)**2)
                cord=.0009*cos(6*angle+t*1.7)*sin(pi*t)
                cord+=.00127*exp(-((sa*s-.49)*2.7)**2)*cos(t*22.2-2.1*sa*s)*sin(pi*t)
                cord+=.00072*cos(12*angle-1.7*t+1.2*sa)*sin(pi*t)
                bulge=crease+.0011*sin(angle*3-9*a)*sin(pi*t) if wrinkles else cord
                depth=(r+pad+bulge)*ca
                return V((s*x+(w+pad+bulge)*sa,y+cos(angleBack)*depth,z+sin(angleBack)*depth))
            def weave(p,u,v):return ((u+(0 if s<0 else 1))*.5,lerp(v0,v1,v))
            with attach(owner):
                grid(tag,'Nomex1',nu,nv,lambda u,v:point(v,(u-.5)*tau),weave,aim=(0,.73,.68))
            return point
        # Inclined shoulders, bent elbow, then the forearm. The final rings
        # overlap the glove binding, which turns rigidly with the steering rim.
        sleeveSpec=[(.122,.557,-.409,.061,.053,2.21),
                    (.138,.527,-.468,.061,.056,2.16),
                    (.146,.457,-.507,.056,.052,2.32),
                    (.15,.404,-.548,.052,.046,1.9),
                    (.152,.376,-.585,.052,.048,.25),
                    (.152,.382,-.620,.051,.046,.38),
                    (.15,.406,-.644,.053,.047,.694),
                    (.148,.437,-.671,.052,.047,.799),
                    (.146,.456,-.693,.048,.045,.785)]
        def fitted(spec):
            # Interpolate the shoulder and wrist corrections through the elbow.
            stations=[(-.8,-.022,.0838,.4005),(-.786,-.022,.0838,.4005),(-.585,-.014,.060,.406),(-.409,-.004,.061,.423)]
            for i,(x,y,z,w,r,b) in enumerate(spec):
                a,d,h=sample(stations,z)
                spec[i]=(x+a,y+d,z+h,w*.928,r*.957,b)
        fitted(sleeveSpec)
        dressed(sleeveSpec,'Driver • Nomex suit and elbow',0,.323,
                steps(38,24,12),steps(59,37,17),'Sleeve'+side(s))
        gloveSpec=[(.147,.439,-.676,.054,.049,.794),
                   (.146,.445,-.682,.055,.05,.784),
                   (.146,.452,-.690,.055,.049,.78),
                   (.145,.465,-.702,.054,.048,.773),
                   (.145,.482,-.721,.052,.044,.738),
                   (.144,.501,-.740,.049,.042,.724),
                   (.143,.517,-.759,.045,.0375,.697),
                   (.143,.533,-.777,.040,.035,.629),
                   (.143,.539,-.786,.0415,.0358,.595),
                   (.143,.542,-.793,.041,.034,.55),
                   (.143,.545,-.799,.037,.032,.532)]
        fitted(gloveSpec)
        cuff=dressed(gloveSpec,'Driver • flared gauntlet and wrist print',.3,.713,
                     steps(44,31,14),steps(58,43,15),'Sleeve'+side(s))
        with attach('Sleeve'+side(s)):
            for t,mat,r in [(.007,'Satin',.0028),(.042,'Teal',.0017),(.89,'Leather',.0024),(.986,'Satin',.0018)]:
                pipe('Glove • rolled binding',mat,[cuff(t,i*tau/steps(42,28,14),.0004) for i in range(steps(42,28,14))],
                     r,steps(8,6,4),closed=True)
            if DETAIL:
                for k in (-1,1):
                    pipe('Glove • overlock seam','White',[cuff(t/24,k*1.065,.0004) for t in range(1,22)],.00092,5)
        group('Hand'+side(s),WC,'Gloves')
        with attach('Hand'+side(s)):
            import importlib.util
            if s<0:
                glove_spec=importlib.util.spec_from_file_location('grip',SRC/'glove.py')
                grip=importlib.util.module_from_spec(glove_spec)
                glove_spec.loader.exec_module(grip)
            points,quads,_=grip.sculpt(LOD)
            xyzn=[xy(s*x*.001,y*.001,z*.001) for x,y,z in points+grip.OFFSET]
            glove=mesh('Racing glove '+side(s),'Glove1',xyzn,quads.tolist(),None,True,s<0)
            layer=glove.data.uv_layers.new(name='Grip')
            layer.uv.foreach_set('vector',wrapped_glove(grip,LOD,s).ravel())
group('Footwell',under='Pilot')
# With the hips reclined the knees rise just behind the bottom of the rim.
# Keep the foot hinges independent from the sternum mesh hidden at eye level.
for s in sides:
    keys=[(.056,.132,-.551,.049,.054),(.054,.120,-.64,.051,.051),
          (.055,.129,-.719,.052,.052),(.055,.158,-.795,.051,.052),
          (.056,.279,-.884,.05,.051),(.056,.344,-.954,.05,.047),
          (.057,.375,-1.012,.05,.046),(.058,.37,-1.064,.047,.045),
          (.059,.362,-1.187,.046,.04),(.060,.352,-1.3,.038,.036),
          (.061,.347,-1.367,.031,.031)]
    def leg(t,a,add=0):
        j=t*(len(keys)-1)
        x,y,z=cat([k[:3] for k in keys],j)
        w,h,_=cat([(*k[3:],0) for k in keys],j)
        fold=.0024*sin(t*128+sin(a*3)*1.4)*exp(-((t-.399)*7)**2)+.0013*sin(t*93+sin(4*a)*2.5)
        return V((s*(x+(w+fold+add)*sin(a)),y+(h+fold+add)*cos(a),z))
    with attach('Footwell'):
        grid('Suit • quilted knee and shin','Nomex1',steps(35,23,10),steps(63,48,12),
            lambda u,t:leg(t,(u-.5)*tau),lambda p,u,t:((u+(0 if s<0 else 1))*.5,.015+t*.252),aim=(0,1,0))
        for a,binding_mat,width in [(1.03,'Graphite',.0059),(1.19,'Teal',.0023),(-.93,'Satin',.0017)]:
            pipe('Suit • trouser braid',binding_mat,[leg(i/39,a,.001) for i in range(40)],width,steps(8,6,4))
        if DETAIL:
            for j in range(7):
                pipe('Suit • kneecap pleats','Nomex',[leg(.421+.023*j+.016*cos(a/10),a/10,.0005) for a in range(-9,10)],.0019,6)
    ankle='Ankle'+side(s)
    group(ankle,(s*.061,.347,-1.367),'Footwell')
    with attach(ankle):
        oval('Boot • toe box','Leather',(s*.061,.371,-1.394),(.043,.079,.066),steps(23,15,8))
        oval('Boot • grip sole','Satin',(s*.061,.383,-1.4449),(.043,.086,.01814),steps(40,22,12))
        oval('Boot • padded cuff','Nomex',(s*.061,.347,-1.358),(.043,.039,.028),steps(18,13,7))
    hinge=V((s*.061,.305,-1.492))
    pedal='Pedal'+side(s)
    group(pedal,hinge,'Footwell')
    with attach(pedal):
        block('Pedal • tread','Aluminium',(s*.061,.404,-1.473),(.081,.124,.012),.004)
        rod('Pedal • lever','Titanium',hinge,(s*.061,.412,-1.481),.009)
        if DETAIL:
            for k in range(10):
                block('Pedal • grip','Rubber',(s*.061,.357+k*.0106,-1.4658),(.068,.0038,.0026),.00082)
    if DETAIL:
        with attach('Footwell'):
            rod('Pedal • pivot pin','Titanium',hinge+V((-.023,0,0)),hinge+V((.023,0,0)),.0068)
            for v in [-1,1]:
                block('Pedal • clevis','Aluminium',hinge+V((v*.014,-.005,0)),(.0047,.025,.018),.0026)
            block('Footwell • heel stop','Rubber',(s*.061,.307,-1.378),(.103,.012,.165),.004)


groups['Footwell'].location=convert((0,.165,.371))
