# RB20 12 | Halo fairings, head protection, wing mirrors and cockpit hardware.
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

section('14  •  Steering wheel and displays')
rod('Quick release • spline','Titanium',(0,.564,-.929),(0,.575,-.879),.038,16)
# Wheel centre just below the cockpit rim. The screen remains in the wheel frame.
section('14  •  Steering wheel and displays')
WC=V((0,.573,-.855))
group('Rack',WC,'Chassis')
group('LCD',WC,'Rack')
def xy(x,y,d=0):return WC+V((x,y,d))
with attach('Rack'):
    shape=[(-.125,.064),(-.094,.081),(-.065,.086),(.065,.086),(.094,.081),(.125,.058),(.129,.029),
           (.108,.009),(.102,-.034),(.112,-.067),(.081,-.084),(.045,-.089),(-.045,-.089),(-.081,-.084),(-.112,-.067),(-.102,-.034),(-.108,.009),(-.129,.029)]
    slab('Multifunction wheel • chassis','Carbon',[(x,y+WC.y) for x,y in shape],WC.z,.028,2,chamfer=.005)
    block('Dash • bezel','Satin',xy(0,.025,.015),(.139,.079,.014),.006)
    with attach('LCD'):
        quad('Dash • steering display','Telemetry',xy(-.062,.058-.064,.023),xy(.062,-.006,.023),xy(.062,.058,.023),xy(-.062,.058,.023),lambda p,u,v:(u,v))
    for i in range(15):
        group('Rev%02d'%i,WC,'Rack')
        with attach('Rev%02d'%i):
            oval('Shift LED','Teal' if i<5 else 'Rain' if i<10 else 'Blue',xy((i-7)*.0085,.074,.017),(.0031,.0031,.0026),steps(10,8,6))
    for j,kind in enumerate(['Mode','Menu','SOC']):
        x=(j-1)*.05;y=-.047-.012*(j==1)
        c=xy(x,y,.016)
        disk(kind+' • range','Markings',c,.0233,axis=2,uv=lambda p,u,v:tile(kind,.5+(p[0]-x)/.047,.5+(p[1]-c.y)/.047))
        rod(kind+' • selector',('Teal','Ruby','Amber')[j],c,xy(x,y,.032),.0108,14)
        block(kind+' • index','White',xy(x,y+.004,.032),(.002,.011,.0015))
        if FINE:
            for i in range(14):
                a=tau*i/14
                rod('Rotary • knurl',('Teal','Ruby','Amber')[j],xy(x+.0107*cos(a),y+.0107*sin(a),.021),xy(x+.0107*cos(a),y+.0107*sin(a),.031),.00082,5)
    for s in sides:
        rail=[xy(s*x,y,d) for x,y,d in [(.102,.067,0),(.136,.053,.002),(.147,.018,.01),(.142,-.045,.011),(.12,-.066,.004),(.092,-.061,.002)]]
        pipe('Wheel • grip','Microfibre',path(rail),.017,steps(16,10,6),flat=1.02,uv=lambda p,u,v:(u*1.78,v))
        for j in range(2):
            key='Paddle'+side(s) if not j else 'Rack'
            if not j:group(key,xy(s*.081,.026,-.031),'Rack')
            with attach(key):
                block('Gear paddle' if not j else 'Clutch paddle','Carbon',xy(s*.106,.023-.07*j,-.04),(.073,.022,.008),.003,Matrix.Rotation(s*.127,3,'Y'))
            rod('Paddle hinge','Steel',xy(s*.081,.026-.069*j,-.039),xy(s*.081,.028-.069*j,-.009),.0045,8)
        for i,(dx,y) in enumerate([(.086,.057),(.085,.031),(.085,.005),(.086,-.021),(.081,-.048),(.105,.046)]):
            x=s*dx;k=i+(6 if s>0 else 0)
            c=xy(x,y,.026)
            # Keep DRS on the inboard thumb reach. Model the crown and the
            # fixed bezel separately so the driver can actually depress it.
            push=k==11
            key={6:11,11:6}.get(k,k)
            rod('Control bezel','Satin',xy(x,y,.014),xy(x,y,.0227) if push else c,.0096,16)
            if push:
                group('DRSButton',c,'Rack')
            with attach('DRSButton' if push else 'Rack'):
                if push:rod('Control • DRS crown','Blue',xy(x,y,.020),c,.00831,20)
                disk('Control '+str(k),'Markings',c+V((0,0,.0002)),.0082,axis=2,
                     uv=lambda p,u,v:tile('Key'+str(key),.5+(p.x-x)/.0164,.5+(p.y-c.y)/.0164),n=steps(20,12,8))
        if DETAIL:
            for i in range(3):
                c=xy(s*.111,.017-i*.017,.017)
                rod('Thumbwheel','Graphite',c,c+V((s*.015,0,0)),.0065,12)
                for j in range(3):
                    rod('Thumbwheel ridge','Satin',c+V((s*.004*j,0,0)),c+V((s*(.004*j+.001),0,0)),.0074,10)
            for y in [-.072,.071]:
                disk('Countersunk screw','Aluminium',xy(s*.072,y,.015),.0024,2,n=6)
    quad('Serial plate','Identity',xy(-.026,-.024,.015),xy(.026,-.024,.015),xy(.026,-.011,.015),xy(-.026,-.011,.015),lambda p,u,v:(u,v))

# RB20 15 | Optional fictional driver. Kept in its own collection for launch photos.
section('15  •  Driver  |  optional')
group('Pilot',under='Chassis')
group('SuitTorso',under='Pilot')
group('Helmet',(0,.743,-.536),'Pilot')
group('Gloves',WC,'Rack')
with attach('SuitTorso'):
    # Reclined shoulders, HANS collar, shoulder harness and belt tabs.
    oval('Suit • torso','Nomex',(0,.419,-.533),(.135,.216,.098),steps(28,18,9),Matrix.Rotation(.57,3,'X'))
    oval('Neck seal','Leather',(0,.64,-.497),(.084,.088,.081),steps(18,12,8))
    for s in sides:
        oval('HANS • collar','Carbon',(s*.097,.613,-.485),(.037,.033,.103),steps(18,12,8))
        pipe('Harness • webbing','Enamel',path([(s*.071,.643,-.403),(s*.055,.606,-.48),(s*.041,.55,-.552),(s*.035,.456,-.574),(s*.017,.324,-.621)]),.024,flat=.17)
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
        cuff=dressed(gloveSpec,'Driver • flared gauntlet and wrist print',.3,.713,
                     steps(44,31,14),steps(58,43,15),'Sleeve'+side(s))
        with attach('Sleeve'+side(s)):
            for t,mat,r in [(.007,'Satin',.0028),(.042,'Teal',.0017),(.89,'Leather',.0024),(.986,'Satin',.0018)]:
                pipe('Glove • rolled binding',mat,[cuff(t,i*tau/steps(42,28,14),.0004) for i in range(steps(42,28,14))],
                     r,steps(8,6,4),closed=True)
            if DETAIL:
                for k in (-1,1):
                    pipe('Glove • overlock seam','White',[cuff(t/24,k*1.065,.0004) for t in range(1,22)],.00092,5)
        group('Index'+side(s),xy(s*.156,.028,.007),'Gloves')
        group('Thumb'+side(s),xy(s*.131,-.003,.043),'Gloves')
        group('Hand'+side(s),WC,'Gloves')
        with attach('Hand'+side(s)):
            import importlib.util
            if s<0:
                glove_spec=importlib.util.spec_from_file_location('grip',SRC/'glove.py')
                grip=importlib.util.module_from_spec(glove_spec)
                glove_spec.loader.exec_module(grip)
            points,quads,_=grip.sculpt(LOD)
            xyzn=[xy(s*x*.001,y*.001,z*.001) for x,y,z in points]
            glove=mesh('Racing glove '+side(s),'Glove1',xyzn,quads.tolist(),None,True,s<0)
            layer=glove.data.uv_layers.new(name='Grip')
            layer.uv.foreach_set('vector',wrapped_glove(grip,LOD,s).ravel())
# With the hips reclined the knees rise just behind the bottom of the rim.
# Keep the foot hinges independent from the sternum mesh hidden at eye level.
for s in sides:
    keys=[(.058,.254,-.551,.056,.057),(.058,.252,-.64,.056,.052),
          (.060,.266,-.719,.057,.059),(.062,.286,-.795,.059,.058),
          (.063,.311,-.884,.06,.058),(.065,.369,-.954,.057,.057),
          (.066,.403,-1.012,.052,.052),(.064,.403,-1.064,.047,.048),
          (.062,.372,-1.187,.049,.051),(.062,.352,-1.3,.04,.041),
          (.061,.347,-1.367,.031,.031)]
    def leg(t,a,add=0):
        j=t*(len(keys)-1)
        x,y,z=cat([k[:3] for k in keys],j)
        w,h,_=cat([(*k[3:],0) for k in keys],j)
        fold=.0024*sin(t*128+sin(a*3)*1.4)*exp(-((t-.399)*7)**2)+.0013*sin(t*93+sin(4*a)*2.5)
        return V((s*(x+(w+fold+add)*sin(a)),y+(h+fold+add)*cos(a),z))
    with attach('Pilot'):
        grid('Suit • quilted knee and shin','Nomex1',steps(35,23,10),steps(63,48,12),
            lambda u,t:leg(t,(u-.5)*tau),lambda p,u,t:((u+(0 if s<0 else 1))*.5,.015+t*.252),aim=(0,1,0))
        for a,binding_mat,width in [(1.03,'Graphite',.0059),(1.19,'Teal',.0023),(-.93,'Satin',.0017)]:
            pipe('Suit • trouser braid',binding_mat,[leg(i/39,a,.001) for i in range(40)],width,steps(8,6,4))
        if DETAIL:
            for j in range(7):
                pipe('Suit • kneecap pleats','Nomex',[leg(.421+.023*j+.016*cos(a/10),a/10,.0005) for a in range(-9,10)],.0019,6)
    ankle='Ankle'+side(s)
    group(ankle,(s*.061,.347,-1.367),'Pilot')
    with attach(ankle):
        oval('Boot • toe box','Leather',(s*.061,.371,-1.399),(.043,.079,.066),steps(23,15,8))
        oval('Boot • grip sole','Satin',(s*.061,.383,-1.45),(.043,.086,.019),steps(18,13,7))
        oval('Boot • padded cuff','Nomex',(s*.061,.347,-1.358),(.043,.039,.028),steps(18,13,7))
    hinge=V((s*.061,.305,-1.492))
    pedal='Pedal'+side(s)
    group(pedal,hinge,'Chassis')
    with attach(pedal):
        block('Pedal • tread','Aluminium',(s*.061,.404,-1.473),(.081,.124,.012),.004)
        rod('Pedal • lever','Titanium',hinge,(s*.061,.412,-1.481),.009)
        if DETAIL:
            for k in range(10):
                block('Pedal • grip','Rubber',(s*.061,.357+k*.0106,-1.4658),(.068,.0038,.0026),.00082)
    if DETAIL:
        with attach('Chassis'):
            rod('Pedal • pivot pin','Titanium',hinge+V((-.023,0,0)),hinge+V((.023,0,0)),.0068)
            for v in [-1,1]:
                block('Pedal • clevis','Aluminium',hinge+V((v*.014,-.009,0)),(.0047,.035,.018),.0026)
            block('Footwell • heel stop','Rubber',(s*.061,.284,-1.378),(.103,.012,.165),.004)

# Chin bar clearance above the rotating wheel.
groups['Helmet'].location+=V(convert((0,.006,.019)))
with attach('Helmet'):
    shell=[(.605,.071,.114,-.555),(.622,.105,.139,-.556),(.665,.117,.151,-.553),
           (.722,.122,.147,-.544),(.762,.121,.139,-.536),(.797,.115,.131,-.533),
           (.836,.091,.106,-.532),(.858,.052,.06,-.53),(.867,.002,.002,-.53)]
    def helmet(a,y,offset=0):
        x,z,cz=sample(shell,y)
        return ((x+offset)*sin(a),y,cz-(z+offset)*cos(a))
    for lo,hi,mat in [(.605,.622,'Leather'),(.622,.647,'Violet'),(.647,.657,'Teal'),(.657,.804,'White'),(.804,.851,'Violet'),(.851,.867,'White')]:
        grid('Helmet • shell',mat,steps(56,32,16),max(2,round((hi-lo)*steps(153,99,47))),lambda u,v:helmet(u*tau,lerp(lo,hi,v)),aim=(0,0,1))
    grid('Helmet crown','Violet',steps(40,20,10),6,lambda u,v:helmet(u*tau,.857+.009*v,.001),aim=(0,1,0))
    def shieldPoint(u,v,d):
        a=lerp(-1.41,1.41,u)
        return helmet(a,lerp(.693+.047*(a/1.41)**4,.797-.011*(a/1.41)**2,v),d)
    grid('Visor rubber','Enamel',steps(38,22,10),8,lambda u,v:shieldPoint(u,v,.004),aim=(0,0,-1))
    grid('Visor • iridium','Visor',steps(40,24,12),10,lambda u,v:shieldPoint(.016+.968*u,.055+.93*v,.005),aim=(0,0,-1))
    grid('Visor band','Markings',steps(30,18,10),4,lambda u,v:shieldPoint(.157+.686*u,.714+.285*v,.006),
         lambda p,u,v:tile('Visor',1-u,v),aim=(0,0,-1))
    for s in sides:
        oval('Visor pivot','Graphite',(s*.123,.754,-.568),(.008,.019,.019),steps(18,12,6))
        disk('Pivot screw','Aluminium',(s*.132,.754,-.568),.006,axis=0,n=8,sign=s)
        for j in range(3):
            pts=[helmet(s*(1.31+t*.015),.655+.031*j+.043*sin(t*pi/114),.002) for t in range(120)]
            pipe('Helmet • side ribbon',['Violet','Teal','Enamel'][j],pts[::steps(2,4,9)],.009,steps(6,5,4),flat=.82)
        for j in range(3):
            oval('Helmet chin vent','Enamel',helmet(s*(.15+j*.115),.676,.002),(.005,.008,.004),10)
    grid('Helmet • spoiler','Enamel',12,4,lambda u,v:((u-.5)*.193,.766+.022*v,.028*sin(u*pi)-.438+.017*v),aim=(0,1,0))
    with attach('Rack'):
        for s in sides:
            # Vertical warning LED strips beside the shift lights.
            for j in range(3):
                x=s*(.075+.005*j)
                rod('Wheel • alarm bezel','Graphite',xy(x,.073,.011),xy(x,.073,.017),.0036,9)
                disk('Wheel • marshal flag',['Amber','Blue','White'][j],xy(x,.073,.0171),.00285,2,n=9)
            for i in range(3):
                x=s*.107;y=.018-.017*i
                rod('Thumbwheel • rubber band',['Amber','Blue','Ruby'][i],xy(x,y,.017),xy(x+s*.003,y,.017),.0071,10)
        grid('Steering • lower script','Identity',5,3,
            lambda u,v:xy((u-.5)*.055,-.086+v*.009,.0145),
            lambda p,u,v:(u,v),aim=(0,0,1))
section('00  •  Moving assemblies')
station=group('SeatFrame',(0,0,0),'Chassis')
for obj in list(groups['Chassis'].children):
    if obj.name in ('Pilot','Rack','PedalL','PedalR') or (obj.type=='MESH' and obj.name.startswith(('Quick release','Footwell','Pedal'))):obj.parent=station
station.location=convert((0,.04,.176))
