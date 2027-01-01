"""2026-12-27 · Codex。单体壳内的转向支承、座椅、织带、踏板和电器。"""
material('Harness twill','ffffff',.012,.62,'Belt',0,'Belt',.83)
setp('Harness twill',Sheen_Weight=.192,Sheen_Roughness=.56)
material('Harness thread','46474b',0,.614)
material('Buckle titanium','a4a09b',.744,.349)
material('Harness hardware','8b8985',.804,.412,normal='RotorBillet',micro=.43)
# 调节桥在舱内受窄条灯直射。沿用机加工法线，改用比卡钳更宽的高光过渡。
for wire in list(shader('Harness hardware').inputs['Roughness'].links):
    mats['Harness hardware'].node_tree.links.remove(wire)
material('Strap patch','ffffff',.01,.645,'BeltTag',0)
material('Saddle thread','555558',0,.68)
material('Stitch black','101015',0,.67)
material('Seat foam','292a2d',0,.765)
material('Seat piping','1a1b1f',0,.683)
material('Carbon satin','212225',.211,.39,coat=.182)
material('Shift cable','131316',.04,.48)
material('Red safety','b01918',.526,.292,coat=.116)
material('Column lacquer','21242c',.571,.218,coat=.36)
material('Heel pad','151619',.084,.604)
material('Pedal black','3c3e43',.526,.336,normal='RotorBillet',micro=.57,coat=.058)
material('Pedal grip','ffffff',.035,.582,'SWGrip',0.,'SWGrip',.84)


def card_from_source(k,ids):
    p,t=world_source(k,ids)
    return BVHTree.FromPolygons(p.tolist(),t.tolist(),all_triangles=True)


def buckle_webbing():
    # 源模型 10.002–005、008–009 的弯曲带面。以下为测得的起伏段、内外边界，单位 mm。
    # 横腰带按 X 取截面，腿带和调节扣下的肩带按 Z 取截面。实际高度由原件三角面决定。
    lap=[(43,-485,-453),(49,-491,-451),(56,-498,-449),(65,-507,-446),
         (73,-510,-444),(81,-511,-443),(96,-509,-442),(108,-507,-441),(115,-506,-440)]
    leg=[(-603,8,47),(-585,10,50),(-555,14,54),(-540,16,56),(-529,18,56),
         (-520,21,56),(-513,24,54),(-509,26,52)]
    shoulder=[(-423,12,61),(-416,9,68),(-409,6,73),(-398,5,79),(-389,5,83),
              (-382,8,86),(-369,15,91),(-353,24,95),(-344,27,97)]
    rows=((2,lap,'lap',73,103),(4,leg,'leg',-559,-531),(8,shoulder,'shoulder',-405,-371))
    for sign in sides:
        for k,stations,name,begin,end in rows:
            tree=card_from_source(10,[k+int(sign>0)])
            label='Harness • '+name+' '+side(sign)
            def surface(t,f):
                a,z=sample(stations,t)
                x,longitudinal=(t,lerp(a,z,f)) if k==2 else (lerp(a,z,f),t)
                p,n,_,_=tree.ray_cast(((sign*x+.1)*.001,.69,longitudinal*.001),(0,-1,0),.65)
                if p is None:
                    raise ValueError((label,t,f))
                return p
            # 相邻两针交接处向下压入带面。线迹用同一条扫掠面，保留连续的纱线与暗槽。
            def sew(t0,f0,t1,f1,weight=.000265):
                count=max(4,round((surface(t1,f1)-surface(t0,f0)).length/.0031))
                path_points=[]
                gauges=[]
                for j in range(3*count+1):
                    u=j/(3*count)
                    p=surface(lerp(t0,t1,u),lerp(f0,f1,u))
                    bend=j%3==0
                    rise=-.00009 if bend else .000115
                    path_points.append(p+V((0,rise,0)))
                    gauges.append(weight*(.67 if bend else 1.))
                pipe(label+' lockstitch','Harness thread',path_points,gauges,6,ref=(0,1,0))
            for border in (.066,.934):
                sew(stations[0][0],border,stations[-1][0],border)
            # 回折处两道横向套结，较窄的腿带用更细的线。
            for mark in (begin,end):
                sew(mark,.105,mark,.895,.00021)
                sew(mark+1.52,.105,mark+1.52,.895,.00021)


def harness_release():
    # 11.001 上盖投影拟合得到 y ≈ 214.04 + .335(z + 460) mm。扣芯、转翼及凹头螺钉共用其法线。
    c=station(.1,212.80,-463.70)
    axis=Matrix.Rotation(-atan(.335),3,'X')
    normal=axis@V((0,1,0))
    def local(x,y,z):
        return c+axis@V((x*.001,y*.001,z*.001))
    def cap(name,mat,profile):
        pts=[c+normal*(depth*.001) for depth,_ in profile]
        radii=[r*.001 for _,r in profile]
        part=pipe('Harness • '+name,mat,pts,radii,steps(72,48,24))
        part['mount']='11.001'
        return part
    # 车削座上的固定外环与内扣芯形成清晰的高低差。最下缘插入拟合面 0.62 mm。
    cap('release boss','Buckle titanium',[(-.62,21.42),(.51,21.52),(1.15,21.36),
        (1.62,21.05),(1.85,20.57),(1.96,20.18)])
    cap('bearing seat','Gunmetal',[(1.88,16.73),(2.08,16.73),(2.47,16.42),(2.51,16.18)])
    cap('wave washer','Aluminium',[(2.46,15.51),(2.69,15.48),(2.77,15.32)])
    cap('annular recess','Duct',[(2.73,14.91),(2.88,14.84),(3.01,14.73)])
    cap('anodised centre','Red safety',[(2.94,13.98),(3.42,14.15),(4.37,14.15),
        (4.91,13.93),(5.12,13.34),(5.18,12.91)])
    # 四个固定点和主轴螺钉沿用轮端的带六角沉孔实体。释放翼略微倒圆，指端有四道防滑凸筋。
    for i in range(4):
        a=tau*(i+.5)/4
        brake_button('Harness • flange socket',local(18.5*cos(a),2.17,18.5*sin(a)),
                     normal,.00129,.00077,'Hub • turned steel',18)
    block('Harness • turn tab','Red safety',local(0,6.62,-6.55),(.0107,.00587,.0341),.00223,axis)
    for j in range(4):
        z=-20.68+j*1.92
        rod('Harness • thumb grip','Red safety',local(-3.18,9.44,z),local(3.18,9.44,z),.00044,10)
    brake_button('Harness • tab screw',local(0,9.92,0),normal,.00352,.00196,'Steel',24)
    # 防止固定件漂浮，使用原舌片的实测平面。固定点在槽外，避开织带折口。
    for sign in sides:
        tongue=card_from_source(11,[12+int(sign>0)])
        p,n,_,_=tongue.ray_cast((sign*.0347,.55,-.4504),(0,-1,0),.46)
        if p is None:
            raise ValueError('未找到搭扣舌片 '+side(sign))
        if n.y<0:n.negate()
        brake_button('Latch • tongue pin '+side(sign),p+n*.00062,n,.00184,.00111,
                     'Buckle titanium',18)


def seat():
    section(SHELL_SECTIONS[16])
    pan=card_from_source(12,[0])
    tub=card_from_source(12,[1])
    belts={s:card_from_source(10,[int(s>0)]) for s in sides}
    straps=[q for q in scene.objects if q.get('source_index')==10]
    for strap in straps:
        data=strap.data
        a=np.empty((len(data.vertices),3),'f')
        data.vertices.foreach_get('co',a.ravel())
        # 肩带顺着肩部和腰部转折，跨过调节扣后改变经纱方向。
        x,y,z=a[:,0],a[:,2],-a[:,1]
        if strap.name.startswith('Shoulder'):
            uv=np.c_[x,.628*y+.777*z]
        elif 'Lap' in strap.name:
            uv=np.c_[z,x]
        else:uv=np.c_[x,.77*z+.637*y]
        idx=np.empty(len(data.loops),'i')
        data.loops.foreach_get('vertex_index',idx)
        old=data.uv_layers[0]
        data.uv_layers.new(name='Source UV',do_init=True)
        old=data.uv_layers[0]
        old.uv.foreach_set('vector',np.ascontiguousarray(uv[idx]*19.0,dtype='f').ravel())
        data.uv_layers.active_index=0
        old.active_render=True
        data.materials[0]=mats['Harness twill']
    for item in scene.objects:
        if item.get('source_index')!=11 or not item.name.startswith('Harness • buckle'):
            continue
        # 依原件三角形次序按实长展布，锁舌、眼环、调节桥仍是单一可追溯的原件网格。
        data=item.data
        src=original(11)
        ids=np.empty(len(data.polygons),'i')
        data.attributes['source_triangle'].data.foreach_get('value',ids)
        uv=metric_weave(src['pos'],src['tri'][ids],src['uv'],src['index'][ids],11,ids)
        uv*=np.array((1/.167,1/.124))/11.5
        data.uv_layers.new(name='Source UV',do_init=True)
        data.uv_layers[0].uv.foreach_set('vector',np.ascontiguousarray(uv,dtype='f').ravel())
        data.uv_layers.active_index=0
        data.uv_layers[0].active_render=True
        data.materials[0]=mats['Harness hardware']
    # 截面由原始桶椅向上投射，中央留出脊柱排气凹槽。
    @lru_cache(None)
    def height(x,z):
        q,_,_,_=pan.ray_cast((x,.715,z),(0,-1,0),.65)
        if q is None:raise RuntimeError(('Seat outside shell',x,z))
        return q.y
    def pad(u,v,s):
        z=lerp(-.419,-.052,v)
        width=sample([(-.419,.089),(-.342,.116),(-.279,.127),(-.195,.143),(-.121,.153),(-.052,.141)],z)[0]
        x=s*(.005+u*width)
        y=height(x,z)
        p=belts[s].ray_cast((x,.7,z),(0,-1,0),.55)[0]
        loft=sample([(-.419,.008),(-.327,.014),(-.249,.021),(-.173,.021),(-.124,.036),(-.071,.084),(-.052,.063)],z)[0]
        lift=loft*max(sin(pi*u)*sin(pi*v),0.)**.24
        if p is not None:lift=min(lift,max(0,p.y-y-.006))
        return V((x,y+lift-.0015,z))
    for s in sides:
        def pad_at(u,v):return pad(u,v,s)
        grid('Seat • bolster '+side(s),'Microfibre',21,51,pad_at,
            uv=lambda p,u,v:(u*1.84,v*5.74),aim=(0,1,-.7))
        for u in (.046,.951):
            q=[pad_at(u,z/48)+V((0,.00066,0)) for z in range(1,48)]
            pipe('Seat • welt','Seat piping',q,.000884,8)
        # 织带上的轻微缝纫凸起。紧贴原带面，不以悬空平面遮盖原扣件。
        edges=[(-.286,.053,.101),(-.262,.037,.105),(-.233,.036,.108),(-.204,.036,.109),
               (-.173,.038,.112),(-.149,.040,.114),(-.122,.043,.116),(-.1,.047,.12),
               (-.08,.054,.129),(-.060,.065,.136),(-.035,.071,.138),(-.010,.072,.138)]
        def strap_at(z,f,offset):
            inner,outer=sample(edges,z)
            x=s*lerp(inner,outer,f)
            q,_,_,_=belts[s].ray_cast((x,.675,z),(0,-1,0),.55)
            if q is None:raise RuntimeError(('Shoulder surface',x,z))
            return q+V((0,offset,-offset*.46))
        for f in (.05,.95):
            pts=[strap_at(lerp(-.28,-.023,i/54),f,.00038) for i in range(55)]
            pipe('Webbing • selvedge '+side(s),'Saddle thread',pts,.00053,7)
        for zz in (-.267,-.128):
            for step in range(3):
                pts=[strap_at(zz+.00236*step,lerp(.09,.91,i/15),.00059) for i in range(16)]
                pipe('Webbing • bar tack','Stitch black',pts,.000722,7)
        def tag_surface(u,v):
            return strap_at(lerp(-.249,-.144,u),.5+s*(v-.5)*.612,.00131)
        grid('Webbing • sparco '+side(s),'Strap patch',21,10,tag_surface,
            uv=lambda p,u,v:(u,v),aim=(0,1,-.45))
        # 椅背肩带上端的开口、衬圈和后肩压边。
        p=station(s*103,609,1)
        block('Belt outlet • surround','Rubber',p,(.096,.036,.013),.00636)
        block('Belt outlet • inner edge','Black',p+V((0,.004,-.005)),(.082,.022,.008),.0031)
        for t in sides:
            p0=p+V((t*.043,.001,-.00677))
            rod('Belt outlet • retaining head','Steel',p0,p0-V((0,0,.00153)),.00276,10)
        # 沿头枕内沿收口，保护套包覆在原有承力件上。
        welt=[station(s*x,y,z) for x,y,z in [(165,690,-317),(161,717,-271),(160,745,-221),
             (159,749,-184),(159,750,-126),(157,746,-78),(151,741,-45),(136,749,-21)]]
        pipe('Head surround • seam '+side(s),'Seat piping',path(welt,7),.00131,9)
        # 侧衬从真实单体壳内表面起伏，内缘沿支撑段收口。
        def insert(u,v):
            a=2*u-1
            z=lerp(-.569,-.226,v)
            y=.368+.147*(u+.018*sin(pi*v))+LIFT
            z+=.017*a*a*(1-2*v)
            q=tub.ray_cast((0,y,z),(s,0,0),.4)[0]
            if q is None:raise ValueError(('Cell',u,v))
            depth=(.031+.012*v)*max(sin(pi*v)*sin(pi*u),0.)**.27
            return V((q.x+s*(.001-depth),y,z))
        grid('Side cushion • cell '+side(s),'Microfibre',14,35,insert,uv=lambda p,u,v:(u*1.76,v*3.3),aim=(-s,0,0))
        q=[insert(.892,i/32)-V((s*.00045,0,0)) for i in range(1,32)]
        pipe('Liner • piping','Seat piping',q,.00083,8)
    buckle_webbing()
    harness_release()
    # 原件后脑支撑下边到桶椅之间的软垫。
    block('Headrest • backing','Seat foam',station(0,635,1),(.313,.201,.044),.020)
    def cushion(u,v):
        a=pi*(v-.5)
        return station(156*sp(cos(a),.11)*(2*u-1),643+114*sp(sin(a),.62),
                       -13-13*sp(cos(a),.55)-9*abs(2*u-1)**4)
    grid('Headrest • suede face','Microfibre',32,27,cushion,uv=lambda p,u,v:(u*2.1,v*1.65),aim=(0,0,-1))
    for s in sides:
        edge=[cushion(.5+s*.429,i/32)-V((0,0,.00021)) for i in range(10,31)]
        pipe('Headrest • seam','Seat piping',edge,.00092,8)

def steering_post():
    section('15B  •  Steering column')
    p=V((0,WC.y,0))
    def rolled(label,mat,profile):
        sleeve_bore(label,mat,p,[(z*.001,r*.001) for z,r in profile],72)
    # 原轮毂最外样条半径 12.29 mm，套筒保留贯通的 12.68 mm 内孔。
    with attach('Column'):
        rolled('Column • socket','Bare alloy',[(-825,15.1),(-819,16),(-793,16),(-789,16.58),(-758,16.58),
              (-756.5,16.36),(-755.84,15.21),(-755.84,13.14),(-756.5,12.68),(-822,12.68)])
        rolled('Column • retaining band','Column lacquer',[(-775,16.28),(-774.1,17.1),(-767,17.1),(-766,16.46)])
        rolled('Column • thin keeper','Ti oxide',[(-761,16.49),(-760.8,16.84),(-759.2,16.84),(-758.9,16.38)])
        rolled('Column • spindle','Steel',[(-1005,12),(-1000,14.4),(-845,14.4),(-836,15.14),(-821,15.1),(-821,10),(-1005,10)])
        for j in range(6):
            angle=tau*j/6.
            d=V((sin(angle),cos(angle),0))
            q=p+d*.01705-V((0,0,.77))
            rod('Column • locking stud','Gunmetal',q,q+d*.00094,.00147,8)
    with attach('Chassis'):
        rolled('Column • steering bearing','Column lacquer',[(-850,20),(-841,22),(-815,24),(-812,23),
              (-809,20),(-809,17.5),(-840,17.5),(-849,16.6)])
        rolled('Column • labyrinth seal','Steel',[(-815,22),(-812,22.42),(-811,22.11),(-811,18.91),(-816,18.42)])
        # 两条机加工支耳跨过轴套，中央不再保留原件偏轴的实心壁。
        for s in sides:
            a=station(19.77*s,585,-828)
            b=station(35.22*s,672,-830)
            rod('Steering • yoke','Carbon satin',a,b,.0117,16,flat=.67,ref=(1,0,0))
            rod('Steering • relief','Gunmetal',a+V((0,0,.0105)),b+V((0,0,.0105)),.00385,12,flat=.67,ref=(1,0,0))
            for q in (b,a):
                tip=q+V((0,0,.014))
                rod('Steering • yoke bolt','Aluminium',tip-V((0,0,.003)),tip,.0037,6)
                rod('Steering • recess','Black',tip,tip+V((0,0,.00026)),.0018,6)
        block('Steering • upper anchor','Carbon satin',station(0,677,-827),(.093,.028,.032),.007)
        # 外侧接插件和斜跨防磨软管在旋转包络之外。
        for s in sides:
            cable=[station(s*x,y,z) for x,y,z in ((122,654,-765),(116,658,-788),(77,660,-812),(51,643,-832),
                   (45,619,-843),(55,597,-858),(87,588,-914))]
            pipe('Steering • loom '+side(s),'Shift cable',path(cable,7),.00349,12)
            rod('Steering • pigtail','Gunmetal',cable[0],cable[1],.0054,12)
            for j in (2,4):
                tangent=(cable[j+1]-cable[j-1]).normalized()
                rod('Steering • cable ferrule','Ti oxide',cable[j]-tangent*.0022,cable[j]+tangent*.0022,.00425,13)
def footwell():
    # 以原单体壳内壁截面为隔板边界，同时给静止缸体提供安装基座。
    tub=card_from_source(12,[1])
    p=station(0,530,-1454.06)
    edge=[]
    for i in range(120):
        a=i*tau/120
        out=V((cos(a),sin(a),0.))
        q=tub.ray_cast(p,out,.26)[0]
        if q is None:raise ValueError(('Footwell contour',i))
        edge.append(q+out*.00025)
    plate=[p]+edge
    mesh('Cell • forward bulkhead','Liner',plate,
        [(0,i+1,(i+1)%len(edge)+1) for i in range(len(edge))],
        [(q.x*15.71,q.y*15.71) for q in plate],False)
    pipe('Cell • bonded return','Carbon',[p.lerp(q,.951) for q in edge],.00368,10,ref=(0,0,1),closed=True)
    forward=V((0,0,1))
    for s in sides:
        o=origins['Pedal'+side(s)]+V((0,.077,-.135))
        block('Pedal • reinforcement','Carbon satin',o+forward*.002,(.093,.061,.0044),.002)
        rod('Pedal • gland plate','Graphite',o+forward*.004,o+forward*.008,.0222,28)
        rod('Pedal • hex union','Ti oxide',o+forward*.008,o+forward*.012,.0161,6)
        for dz in sides:
            for dx in sides:
                center=o+V((dx*.036,dz*.021,.004))
                rod('Bulkhead • bolt','Steel',center,center+forward*.002,.00346,16)
                rod('Bulkhead • drive','Duct',center+forward*.002,center+forward*.0022,.0019,6)
        q=o+V((s*.032,0,.008))
        hose=path([q,q+V((s*.009,.001,.009)),q+V((s*.022,.021,.012)),q+V((s*.026,.049,.01)),
                q+V((s*.019,.076,.009)),q+V((s*.007,.087,.005)),q+V((0,.088,-.008))],6)
        pipe('Bulkhead • line','Shift cable',hose,.00363,12)
        for point in (q,q+V((0,.088,0))):
            rod('Bulkhead • hose tail','Gunmetal',point-forward*.008,point,.00741,6)
        cleat=o+V((s*.059,.044,.01))
        block('Bulkhead • saddle','Gunmetal',cleat,(.009,.006,.021),.002)

def pedal_plate(sign,p,w,axis):
    # 沿局部角度展开板面。机加工纹理和颗粒材料取自同车的铣削件与防滑面。
    label='Brake • pressure plate' if sign<0 else 'Throttle • blade'
    pad=block(label,'Pedal black',p,(w,.118,.0094),.00364,axis)
    layer=pad.data.uv_layers.new(name='UVMap')
    for poly,omit in zip(pad.data.polygons,[0,0,1,1,2,2]):
        for idx in poly.loop_indices:
            co=pad.data.vertices[pad.data.loops[idx].vertex_index].co
            q=axis.transposed()@(V((co.x,co.z,-co.y))+origins['Pedal'+side(sign)]-p)
            a,z=(q[i] for i in range(3) if i!=omit)
            layer.uv[idx].vector=(.5+a/.167,.5+z/.124)
    normal=axis@V((0,0,1))
    def point(x,y,z):
        return p+axis@V((x,y,z))
    # 圆端压条沉入板面，边缘自然滚降；纹理坐标随压条横向行进，避免斜切处拉伸。
    r=.00160
    half=w*.41
    lobe=[(-half,0.),(-half+.00015,.38),(-half+.00052,.761),
          (-half+.0011,.961),(-half+.00163,1.),(0,1.)]
    lobe+= [(-x,k) for x,k in reversed(lobe[:-1])]
    for j in range(9):
        offset=(j-4)*.011
        def ridge(u,v):
            x,scale=lobe[round((len(lobe)-1)*u)]
            phi=(v-.5)*pi
            return point(x,offset+r*sin(phi)*(.048+.952*scale),.00443+r*cos(phi)*scale)
        def grit_uv(q,u,v):
            x,scale=lobe[round((len(lobe)-1)*u)]
            return .5+x/.066,.5+(offset+(v-.5)*r*pi)/.066
        grid('Pedal • transverse ridge','Pedal grip',len(lobe)-1,steps(10,8,6),ridge,
             uv=grit_uv,aim=normal)
    # 以踏板法线安装四颗带挡肩、六方凹槽的真实端头。螺帽根部比板面低 0.55 mm。
    for u in sides:
        for v in sides:
            brake_button('Pedal • cap screw',point(u*w*.34,.049*v,.00562),normal,
                         .00314,.00147,'Steel',24)


def pedals():
    section('15C  •  Pedal box')
    footwell()
    # 踏板位于车身深处。未公开的角度、限位和踏板孔距仅用于视觉演示。
    for s in sides:
        t=side(s)
        anchor=origins['Pedal'+t]
        w=.061 if s<0 else .047
        with attach('Pedal'+t):
            p=anchor+V((0,.136,.015))
            axis=Matrix.Rotation(-.12,3,'X')
            sleeve_bore('Pedal • bush '+t,'Ti oxide',anchor,[(-.011,.00791),(-.011,.0106),
                (-.009,.0121),(.009,.0121),(.011,.0106),(.011,.00791)],28,0)
            # 踏臂嵌入压板背面，避免椭圆杆端从踩踏面穿出。
            rear=p-axis@V((0,0,.00688))
            rod('Pedal arm • '+t,'Gunmetal',anchor.lerp(rear,.068),rear,.0114,18,flat=.45,ref=(0,0,1))
            contact=anchor+V((0,.077,.00849))
            rod('Pedal • piston '+t,'Bare alloy',contact-V((0,0,.070)),contact,.0037,20)
            rod('Pedal • tappet '+t,'Ti oxide',contact-V((0,0,.0096)),contact,.00638,18)
            pedal_plate(s,p,w,axis)
        with attach('Chassis'):
            rod('Pedal • lower axle','Bare alloy',anchor-V((.024,0,0)),anchor+V((.024,0,0)),.00756,16)
            for u in sides:
                q=anchor+V((.017*u,0,0))
                block('Pedal • mount','Carbon satin',q+V((0,-.004,0)),(.007,.034,.032),.003)
                ring=anchor+V((u*.02125,0,0))
                sleeve_bore('Pedal • thrust washer','Steel',ring,[
                    (-.00081,.00760),(-.00081,.00862),(-.00058,.00894),
                    (.00058,.00894),(.00081,.00862),(.00081,.00760)],24,0)
                rod('Pedal • pivot nut','Titanium',q+V((u*.005,0,0)),q+V((u*.009,0,0)),.0081,6)
                brake_button('Pedal • pivot recess',q+V((u*.0094,0,0)),
                             (u,0,0),.00524,.00186,'Hub • turned steel',18)
            top=anchor+V((0,.077,-.053))
            sleeve_bore('Pedal • hydraulic sleeve','Gunmetal',top,[(-.082,.0102),(-.082,.01273),
                (-.001,.01273),(.003,.0118),(.003,.0102)])
            sleeve_bore('Pedal • hydraulic nose','Bare alloy',top,[(.001,.0117),(.003,.0134),
                (.006,.0134),(.007,.0101),(.003,.0101)])
            spring=[top+V((.009*cos(k*tau/14),.009*sin(k*tau/14),.006+k*.000428)) for k in range(86)]
            pipe('Pedal • return spring','Steel',spring,.00078,7)
    shelf=station(0,406,-1274)
    tilt=Matrix.Rotation(.166,3,'X')
    block('Floor • heel shelf','Carbon',shelf,(.209,.007,.222),.0026,tilt)
    for s in sides:
        block('Heel • non-slip','Heel pad',shelf+tilt@V((s*.054,.004,.043)),(.087,.0038,.095),.0018,tilt)
        for j in range(7):
            center=shelf+tilt@V((s*.054,.0059,.013+j*.01))
            rod('Heel • key','Rubber',center-V((.034,0,0)),center+V((.034,0,0)),.00154,9)
seat()
steering_post()
pedals()
