"""11 号方向盘补件、动态仪表、座椅、手套及车手。手臂和座椅以实测方向盘为基准。"""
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
# 原车 18、19 碳板和按键均已导入。LCD 与转速灯分别贴合 22、26 号原件。
material('Harness weave','24262b',.015,.671)
setp('Harness weave',Sheen_Weight=.34)
with attach('LCD'):
    center=lifted((0,.661373,-.51506))-SEAT
    def facepoint(u,v):return center+V(((u-.5)*.09608,(v-.5)*.05499,0))
    grid('Dashboard • LCD','Telemetry',8,4,facepoint,lambda p,u,v:(u,v),aim=(0,0,1))
with attach('Rack'):
    for j in range(15):
        group('Rev%02d'%j,WC,'Rack')
        p=lifted(((j-7)*.006193,.69448,-.5142))-SEAT
        rod('Shift LED • baffle','Satin',p-V((0,0,.0007)),p+V((0,0,.0003)),.00261,16)
        with attach('Rev%02d'%j):
            oval('Shift LED',('Green diode' if j<5 else 'Red diode' if j<10 else 'Tint'),p+V((0,0,.0008)),(.00205,.00205,.00121),14)
    for sign in sides:
        # 拨片迎指面依手套食指反向定位，铰链跟随方向盘。
        x=sign*.0615
        pivot=xy(x,.026,-.041)
        with attach('Paddle'+side(sign)):
            block('Gear • carbon blade','Carbon',xy(sign*.0865,.023,-.05),(.073,.022,.008),.0026,Matrix.Rotation(sign*.127,3,'Y'))
            for dy in (-.006,-.002,.002,.006):
                rod('Paddle • grip ridge','Satin',xy(sign*.079,.023+dy,-.054),xy(sign*.113,.023+dy,-.0575),.00062,8)
        rod('Paddle • shoulder','Graphite',pivot,xy(x,.026,-.021),.00491,14)
        rod('Paddle • pin','Titanium',pivot+V((0,-.015,0)),pivot+V((0,.015,0)),.00314,16)
        bolt(pivot+V((0,.015,0)),(0,1,0),.00241,'Aluminium','Paddle • journal')
        for j in range(3):
            p=lifted((sign*.0535,.675+.0065*j,-.514))-SEAT
            oval('Flag light',('Amber','Tint','White')[j],p,(.0019,.0019,.0014),12)
    # 复原三枚旋钮的滚花、中心螺丝及指示箭头，保留原件周围的独立丝印。
    for j in range(3):
        x=(j-1)*.03725
        center=lifted((x,.5887,-.5112))-SEAT
        mat=('Amber','Vermilion','Blue')[j]
        rod('Encoder • dial',mat,center-V((0,0,.001)),center+V((0,0,.006)),.00823,24)
        for i in range(16):
            t=i*tau/16
            pos=center+V((.00807*cos(t),.00807*sin(t),0))
            rod('Encoder • knurl',mat,pos,pos+V((0,0,.0054)),.0007,6)
        bolt(center+V((0,0,.006)),(0,0,1),.00205,'Steel','Encoder • boss')
        block('Encoder • index','White',center+V((0,.0056,.0061)),(.00112,.00378,.0004),.00014)
    for y in (.706,.631):
        for x in (-.055,.055):
            pt=lifted((x,y,-.5137))-SEAT
            bolt(pt,(0,0,1),.00184,'Graphite','LCD • fixing')
    for z,r0,m in ((-.637,.02,'Steel'),(-.65,.0225,'Graphite'),(-.659,.0185,'Titanium')):
        center=lifted((0,.619,z))-SEAT
        rod('Quick release • collar',m,center,center+V((0,0,.012)),r0,48)
with attach('Chassis'):
    for j in range(3):
        points=[(-.014+j*.01,.678,-.637),(-.027+j*.01,.637,-.692),(-.049+j*.009,.616,-.731),(-.093+j*.009,.62,-.8)]
        pipe('Wheel • braided bus',('Black','Graphite','Rubber')[j],path(points,7),.003,12)
        p,q=map(V,points[:2])
        rod('Data • gland','Bare alloy',p,p.lerp(q,.112),.0046,14)
    for j in range(16):
        a=tau*j/16
        p=V((.0213*cos(a),.659+.0213*sin(a),-.648))
        rod('Quick release • spline','Gunmetal',p,p+V((0,0,.009)),.0018,7)

section('15  •  Driver  |  optional')
group('Pilot',under='SeatFrame')
group('SuitTorso',under='Pilot')
group('Helmet',(0,.743,-.536),'Pilot')
group('Gloves',WC,'Rack')
# 沿穿着赛车服的躯干椭球取样，宽带两边独立贴肩，锁扣与穿带方向正交。
chest=V((0,.419,-.533))
trunk=Matrix.Rotation(.57,3,'X')
def harness(sign):
    def track(t,x=0,extra=0):
        a=1.97-t*2.83
        lateral=sign*(.071-.036*ease(t)+x)
        r=sqrt(1-(lateral/.135)**2)
        p=V((lateral,.216*r*sin(a),-.098*r*cos(a)))
        normal=V((lateral/.135**2,p.y/.216**2,p.z/.098**2)).normalized()
        pad=.0032+.0012*sin(7*t)**2+.0015*exp(-((t-.565)/.051)**2)
        return chest+trunk@(p+normal*(extra+pad))
    def strap(start,end,h,tag):
        grid('Harness • '+tag,'Harness weave',12,steps(64,36,21),
             lambda u,v:track(lerp(start,end,v),(u-.5)*.044,h+.0006*sin(u*pi)),flip=sign<0)
        for k in (-1,1):
            pipe('Harness • selvage','Satin',[track(lerp(start,end,j/48),k*.022,h-.00074) for j in range(49)],.00145,7)
            pipe('Harness • top stitch','Graphite',[track(lerp(start,end,j/48),k*.0195,h+.00019) for j in range(49)],.00039,5)
    strap(0,1,0,'shoulder web')
    strap(.591,.823,.0029,'adjustment tail')
    for t in (.765,.792,.819):
        pipe('Harness • back stitch','Graphite',[track(t,(j-5)*.00385,.0034) for j in range(11)],.00049,5)
    for flip in (-1,1):
        pipe('Harness • lock stitch','Graphite',[track(.765+j*.0054,flip*(j-5)*.00382,.0034) for j in range(11)],.00043,5)
    t=.567
    dx=(track(t,.003)-track(t,-.003)).normalized()*sign
    down=(track(t+.001)-track(t-.001)).normalized()
    outward=dx.cross(down).normalized()
    down=outward.cross(dx)
    frame=Matrix((dx,down,outward)).transposed()
    def pos(x,y,z):return track(t)+frame@V((x,y,z))
    for k in (-1,1):
        block('Shoulder adjuster • rail','Titanium',pos(.025*k,0,.003),(.006,.039,.009),.0014,frame)
        block('Shoulder adjuster • bridge','Steel',pos(0,.0165*k,.004),(.051,.006,.007),.0017,frame)
        rod('Shoulder adjuster • pin','Bare alloy',pos(.025*k,0,.004),pos(.025*k,0,.0096),.0025,14)
    rod('Shoulder adjuster • roller','Graphite',pos(-.022,0,.0046),pos(.022,0,.0046),.0053,20)
    for j in range(9):
        x=.004*(j-4)
        rod('Shoulder adjuster • knurl','Gunmetal',pos(x-.00039,0,.0046),pos(x+.00039,0,.0046),.00565,14)
    block('Harness • pull tab','Vermilion',track(.835,0,.005),(.032,.009,.0035),.001,frame)
with attach('SuitTorso'):
    oval('Suit • torso','Nomex',(0,.419,-.533),(.135,.216,.098),steps(56,32,14),trunk)
    oval('Neck seal','Leather',(0,.64,-.497),(.084,.088,.081),steps(18,12,8))
    for s in sides:
        oval('HANS • collar','Carbon',(s*.097,.613,-.485),(.037,.033,.103),steps(18,12,8))
        harness(s)
        group('Sleeve'+side(s),under='Pilot')
        def dressed(pts,tag,v0,v1,nu,nv,owner,wrinkles=True):
            def point(t,angle,pad=0):
                k=t*(len(pts)-1)
                j=min(len(pts)-2,int(k));p=k-j
                x,y,z=cat([a[:3] for a in pts],k)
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
        sleeveSpec=[(x-(.005+.012*(i/(len(sleeveSpec)-1))**1.45),y,z-.005*i/(len(sleeveSpec)-1),w,r,a) for i,(x,y,z,w,r,a) in enumerate(sleeveSpec)]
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
        gloveSpec=[(x-.0195,y,z-.01,w,r,a) for x,y,z,w,r,a in gloveSpec]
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
            xyzn=[xy(s*(x-19.5)*.001,y*.001,(z-10)*.001) for x,y,z in points]
            glove=mesh('Racing glove '+side(s),'Glove1',xyzn,quads.tolist(),None,True,s<0)
            layer=glove.data.uv_layers.new(name='Grip')
            layer.uv.foreach_set('vector',wrapped_glove(grip,LOD,s).ravel())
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
    group(pedal,hinge,'SeatFrame')
    with attach(pedal):
        block('Pedal • tread','Aluminium',(s*.061,.404,-1.473),(.081,.124,.012),.004)
        rod('Pedal • lever','Titanium',hinge,(s*.061,.412,-1.481),.009)
        if DETAIL:
            for k in range(10):
                block('Pedal • grip','Rubber',(s*.061,.357+k*.0106,-1.4658),(.068,.0038,.0026),.00082)
    if DETAIL:
        with attach('SeatFrame'):
            rod('Pedal • pivot pin','Titanium',hinge+V((-.023,0,0)),hinge+V((.023,0,0)),.0068)
            for v in [-1,1]:
                block('Pedal • clevis','Aluminium',hinge+V((v*.014,-.009,0)),(.0047,.035,.018),.0026)
            block('Footwell • heel stop','Rubber',(s*.061,.284,-1.378),(.103,.012,.165),.004)

groups['Helmet'].location+=V(convert((0,.006,.019)))
with attach('Helmet'):
    shell=[(.605,.071,.114,-.555),(.622,.105,.139,-.556),(.665,.117,.151,-.553),
           (.722,.122,.147,-.544),(.762,.121,.139,-.536),(.797,.115,.131,-.533),
           (.836,.091,.106,-.532),(.858,.052,.06,-.53),(.867,.002,.002,-.53)]
    def helmet(a,y,offset=0):
        x,z,cz=sample(shell,y)
        return ((x+offset)*sin(a),y,cz-(z+offset)*cos(a))
    for lo,hi,mat in [(.605,.622,'Leather'),(.622,.647,'Violet'),(.647,.657,'Teal'),(.657,.804,'Violet'),(.804,.851,'Teal'),(.851,.867,'Violet')]:
        grid('Helmet • shell',mat,steps(56,32,16),max(2,round((hi-lo)*steps(153,99,47))),lambda u,v:helmet(u*tau,lerp(lo,hi,v)),aim=(0,0,1))
    grid('Helmet crown','Violet',steps(40,20,10),6,lambda u,v:helmet(u*tau,.857+.009*v,.001),aim=(0,1,0))
    def shieldPoint(u,v,d):
        a=lerp(-1.41,1.41,u)
        return helmet(a,lerp(.693+.047*(a/1.41)**4,.797-.011*(a/1.41)**2,v),d)
    grid('Visor rubber','Enamel',steps(38,22,10),8,lambda u,v:shieldPoint(u,v,.004),aim=(0,0,-1))
    grid('Visor • iridium','Visor',steps(40,24,12),10,lambda u,v:shieldPoint(.016+.968*u,.055+.93*v,.005),aim=(0,0,-1))
    grid('Visor • brow','Band',68,6,lambda u,v:shieldPoint(.119+.762*u,.708+.29*v,.006),
         lambda p,u,v:(1-u,v),aim=(0,0,-1))
    for s in sides:
        oval('Visor pivot','Graphite',(s*.123,.754,-.568),(.008,.019,.019),steps(18,12,6))
        disk('Pivot screw','Aluminium',(s*.132,.754,-.568),.006,axis=0,n=8,sign=s)
        for j in range(3):
            oval('Helmet chin vent','Enamel',helmet(s*(.15+j*.115),.676,.002),(.005,.008,.004),10)
    grid('Helmet • spoiler','Enamel',12,4,lambda u,v:((u-.5)*.193,.766+.022*v,.028*sin(u*pi)-.438+.017*v),aim=(0,1,0))
