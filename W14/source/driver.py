"""Codex · 2026-12-26。保留原车 158 号方向盘与真握把，补表座、开关、手部与踏板。"""
def wrapped_glove(grip,detail,s):
    import numpy as np
    pts,faces,paths=grip.sculpt(detail)
    layout,back=grip.pattern(detail)
    tex=grip.unwrap(detail,s).copy()
    if s<0:tex=tex[:,::-1]
    free=~back
    for k,line in enumerate(paths):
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
        knots=np.r_[0.,lengths.cumsum()]
        tangent=grip.unit(delta)
        tangent=grip.unit(np.vstack((tangent[0],tangent[:-1]+tangent[1:],tangent[-1])))
        knot=np.argmin(np.abs(arc[:,None]-knots[None,:]),axis=1)
        gap=((pts-line[knot])*tangent[knot]).sum(axis=1)
        distance=np.where(np.abs(arc-knots[knot])<1e-7,arc+gap,arc)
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
def xy(x,y,d=0):return WC+V((x,y,d))
with attach('Rack'):
    # 原面板 109–135 留在新 LCD 玻璃后方，转向和电子显示共轴。
    block('LCD • surround','Satin',xy(0,.050,.0155),(.1003,.0579,.0055),.0021)
    with attach('LCD'):
        quad('Dash • steering display','Telemetry',xy(-.0478,.0238,.01841),xy(.0478,.0238,.01841),
             xy(.0478,.0766,.01841),xy(-.0478,.0766,.01841),lambda p,u,v:(u,v),aim=(0,0,1))
    for j in range(15):
        key=f'Rev{j:02d}';c=origins[key]
        with attach(key):
            oval('Shift • diffuser', 'Teal' if j<5 else 'Rain' if j<10 else 'Blue',
                 c+V((0,0,.0012)),(.00213,.00204,.00124),12)
    # 照原按钮位置做旋钮防滑花纹和读数游标，不覆盖原有文字。
    for j,(x,mat) in enumerate([(-.0381,'Amber'),(0,'Teal'),(.0381,'Blue')]):
        y=-.01455
        for h in range(18):
            a=tau*h/18
            rod('Encoder • rib',mat,xy(x+.00804*cos(a),y+.00804*sin(a),.0173),
                 xy(x+.00804*cos(a),y+.00804*sin(a),.02285),.00057,6)
        block('Encoder • zero','White',xy(x,y+.004,.02336),(.00143,.0057,.00084),.0003)
    for s in sides:
        for x,y in ((.054,.017),(.055,.071),(.078,-.021)):
            bolt(xy(s*x,y,.0159),(0,0,1),.00196,'Ti oxide','Wheel • cap')
        for j in range(3):
            c=xy(s*.055,.056+j*.0063,.01726)
            rod('Wheel • flag bezel','Graphite',c,c+V((0,0,.00114)),.00248,12)
            disk('Wheel • flag',('Amber','Blue','White')[j],c+V((0,0,.0012)),.00187,2,n=12)
        with attach('Paddle'+side(s)):
            block('Paddle • carbon tip','Carbon',xy(s*.1107,.038,-.04965),(.017,.017,.00555),.002)
            for j in range(4):
                y=.03275+.0035*j
                rod('Paddle • rubber ridge','Rubber',xy(s*.104,y,-.05213),xy(s*.117,y,-.05213),.00038,6)
        pin=origins['Paddle'+side(s)]
        rod('Rocker • pivot','Steel',pin-V((0,.008,0)),pin+V((0,.008,0)),.0032,14)
    c=xy(.088,.054,.02723)
    rod('DRS • bezel','Gunmetal',xy(.088,.054,.011),xy(.088,.054,.02354),.00751,24)
    group('DRSButton',c,'Rack')
    with attach('DRSButton'):
        rod('DRS • switch','Teal',c-V((0,0,.005)),c,.00626,24)
        disk('DRS • pad','Lime',c+V((0,0,.00015)),.00495,2,n=20)
    quad('Instrument • data plate','Race ID',xy(-.019,-.0004,.01863),xy(.019,-.0004,.01863),
        xy(.019,.007,.01863),xy(-.019,.007,.01863),lambda p,u,v:(u,v),aim=(0,0,1))
    for k in range(4):
        z=-.066-.0026*k
        rod('Quick release • land','Graphite' if k%2 else 'Ti oxide',xy(0,0,z),xy(0,0,z-.00159),.026,32)
section('15  •  Driver  |  optional')
group('Pilot',under='Chassis')
group('SuitTorso',under='Pilot')
group('Helmet',(0,.753,-.48),'Pilot')
group('Gloves',WC,'Rack')
with attach('SuitTorso'):
    oval('Suit • torso','Nomex',(0,.419,-.533),(.135,.216,.098),steps(28,18,9),Matrix.Rotation(.57,3,'X'))
    oval('Neck seal','Leather',(0,.64,-.497),(.084,.088,.081),steps(18,12,8))
    for s in sides:
        oval('HANS • collar','Carbon',(s*.097,.613,-.485),(.037,.033,.103),steps(18,12,8))
        # 织物肩带沿肩和胸口的切平面铺设，两条织边与调节扣贴合。
        belt=[(s*.092,.619,-.286),(s*.095,.652,-.392),(s*.091,.637,-.497),
            (s*.083,.602,-.568),(s*.068,.53,-.634),(s*.043,.451,-.644),(s*.019,.360,-.621)]
        def strap(u,v):
            return cat(belt,(1-v)*6)+V(((u-.5)*.047,.0017*sin(u*pi),-.00051*cos(u*pi*9)))
        grid('Harness • shoulder tape','Suit webbing',14,56,strap,lambda p,u,v:(1-u,v),aim=(0,.76,-.66))
        for u in (0,1):
            pipe('Harness • bound seam','Aramid',[strap(u,v/48) for v in range(49)],.00114,6)
        for v in (.423,.465):
            a,b=strap(0,v),strap(1,v)
            rod('Harness • clasp','Bare alloy',a,b,.00386,8)
        for u in (0,1):rod('Harness • slider','Graphite',strap(u,.418),strap(u,.473),.004,8)
        rod('HANS • tether','Rubber',(s*.089,.655,-.398),(s*.114,.719,-.417),.0049,10)
        bolt((s*.114,.719,-.417),(s,0,0),.00497,'Steel','Tether • retention')
        group('Sleeve'+side(s),under='Pilot')
        def dressed(pts,tag,v0,v1,nu,nv,owner,wrinkles=True):
            def point(t,angle,pad=0):
                k=t*(len(pts)-1)
                j=min(len(pts)-2,int(k));p=k-j
                x,y,z=cat([a[:3] for a in pts],k)
                # 肩点固定，实测腕点为 125 / 518.32 / −782.49 毫米。
                upper=ease((-.409-z)/.176);lower=ease((-.585-z)/.201)
                x-=.007*upper+.011*lower
                y-=.024*upper-.003316535*lower
                z+=.003506146*lower
                w,r,angleBack=cat([a[3:] for a in pts],k)
                ca,sa=cos(angle),sin(angle)
                a=lerp(v0,v1,t)
                crease=(exp(-((a-.305)*14)**2)+.52*exp(-((a-.676)*24)**2))*(
                         .0022*sin(a*197+2*sa)+.0019*sin(a*94-2.6*sa+ca))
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
        group('Hand'+side(s),WC,'Gloves')
        with attach('Hand'+side(s)):
            import importlib.util
            if s<0:
                glove_spec=importlib.util.spec_from_file_location('grip',SRC/'glove.py')
                grip=importlib.util.module_from_spec(glove_spec)
                glove_spec.loader.exec_module(grip)
            points,quads,_=grip.sculpt(LOD)
            xyzn=[xy(s*x*.001,y*.001,z*.001) for x,y,z in grip.fit_grip(points)]
            glove=mesh('Racing glove '+side(s),'Glove1',xyzn,quads.tolist(),None,True,s<0)
            layer=glove.data.uv_layers.new(name='Grip')
            layer.uv.foreach_set('vector',wrapped_glove(grip,LOD,s).ravel())
# 车手小腿、脚踝和踏板分开绑定。
for s in sides:
    keys=[(.058,.254,-.551,.056,.057),(.058,.252,-.64,.056,.052),
          (.065,.242,-.719,.056,.055),(.069,.257,-.795,.057,.056),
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
