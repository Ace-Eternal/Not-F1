"""2026-12-26 · Codex。沿用 SF26 和 W17 的独立轮角，各部件在未加外倾的局部系内成形。"""
part('tyre_profile.py')
part('brakes.py')
material('Sidewall','ffffff',.01,.535,'Sidewall',0,'Sidewall',.76)
material('Slick','ffffff',.005,.49,'Slick',0,'Slick',.65)
setp('Sidewall',Specular_IOR_Level=.286)
setp('Slick',Specular_IOR_Level=.224,IOR=1.435)
material('Tyre • position ink','ffffff',.01,.575,'TyrePosition')
decal('Tyre • position ink')
material('Wheel • Google print','ffffff',.086,.255,'WheelDish',.318,'WheelPolish',.61)
lacquer('Wheel • Google print',.326,.154)
material('Wheel • lock alloy','ffffff',.72,.247,'Source08',.185,'WheelPolish',.77)
material('Wheel • lime index','ffffff',.115,.337,'WheelLime',.136,'WheelLime',.64)
material('Wheel • silver centre','c7cbd0',.87,.218,coat=.071,normal='WheelCut',micro=.66)
material('Wheel • bright cut','94959b',.86,.226)
material('Wheel • dark magnesium','202126',.56,.258,coat=.204)
material('Wheel • socket','16161a',.4,.278)


def bolt(p,axis=(0,1,0),r=.0037,mat='Steel',label='Flush fastener'):
    a=V(axis).normalized()
    rod(label+' • seat','Black',V(p)-a*r*.23,V(p)+a*r*.091,r*1.14,16)
    rod(label+' • cap',mat,V(p)+a*r*.09,V(p)+a*r*.174,r,16)
    rod(label+' • recess','Duct',V(p)+a*r*.17,V(p)+a*r*.18,r*.525,6)


def wheel_original(tag, sign, front, rotation):
    # 保留原辐条、开孔整流罩、渐变图案、左右异色锁母和装配扣件。圆周上四组方向互相独立。
    corner = SURVEY['corners'][tag]
    source = np.array(corner['source_centre'])
    untilt = Matrix.Rotation(-sign*corner['angle'],3,'Z')
    turn = Matrix.Rotation(rotation,3,'X')
    matrix = np.array(turn @ untilt)
    d = original(8)
    centre = np.array(origins['Carrier'+tag])
    pos = (d['pos']-source) @ matrix.T + centre
    norm = d['norm'] @ matrix.T
    point = d['pos'][d['tri'][:,0]]
    mask = (np.sign(point[:,0])==sign) & ((point[:,2]<0)==front)
    for lo,hi,label,mat in [
        (0,4,'Forged rim and spokes',names[8]),
        (4,8,'Google • vented dish','Wheel • Google print'),
        (8,12,'Lock • sixteen splines','Wheel • lock alloy'),
        (16,28,'Spoke inserts','Twill mist'),
        (28,40,'Balance fittings',names[8]),
        (40,64,'Dish anchors',names[8]),
        (64,88,'Retaining clips',names[8])]:
        ids = np.flatnonzero(mask & (d['index']>=lo) & (d['index']<hi))
        if len(ids):
            obj = import_faces(8,ids,'Carrier'+tag,label+' '+tag,mat,pos,norm)
            obj['phase_rad'] = rotation
            obj['source_centre'] = source.tolist()
            if lo==16:
                # 后轮辐间有六片碳板。原贴图坐标保存在第二层，织纹使用真实毫米比例。
                m = obj.data
                old = np.empty((len(m.loops),2),'f')
                m.uv_layers[0].uv.foreach_get('vector',old.ravel())
                m.uv_layers.new(name='Source UV').uv.foreach_set('vector',old.ravel())
                faces = d['tri'][ids]
                active = metric_weave(pos,faces,d['uv'],d['index'][ids],8,ids)
                m.uv_layers[0].uv.foreach_set('vector',np.ascontiguousarray(active,dtype='f').ravel())
                m.uv_layers.active_index = 0
                m.uv_layers[0].active_render = True
    # 端头原件纵向分段很少。新轴头、螺纹与轴承归入 Spin，拆轮时留在车轴上。
    section('11  •  Carbon brakes    /    '+tag)
    rim = original(1)
    index = {'FL':29,'RL':30,'RR':31,'FR':32}[tag]
    ids = np.flatnonzero(rim['index']==index)
    assert len(ids)==96
    import_faces(1,ids,'King'+tag,'Shroud • papaya rim '+tag,names[1],rim['pos']-source+centre,rim['norm'])
    section('10  •  Wheel assembly    /    '+tag)


def wheel_corner(sign, front):
    tag = ('F' if front else 'R') + side(sign)
    section('10  •  Wheel assembly    /    '+tag)
    spec = SURVEY['front' if front else 'rear']
    lip = spec['half_lip']
    c,z = (FX,FZ) if front else (RX,RZ)
    y = wheel_y(front)
    # 上海排位画面有运动模糊，左侧两只轮罩按四色环红黄区的中心角定位。
    rotation = {'FL':-1.81, 'FR':.64, 'RL':-2.74, 'RR':2.57}[tag]

    def at(d,r,angle):
        return (sign*(c+d),y+r*cos(angle),z+r*sin(angle))

    def lathe(name,mat,profile,n=96,uv=None,reverse=False,span=(0,tau),smooth=True):
        # 径向为外法向时，剖面沿轴向递增。完整闭合剖面按有向面积校正。
        if profile[-1]==profile[0]:
            reverse = sum(d1*r2-d2*r1 for (d1,r1),(d2,r2) in zip(profile,profile[1:]))>0
        def coords(u,v):
            d,r = profile[round(v*(len(profile)-1))]
            return at(d,r,lerp(*span,u))
        return grid(name+' '+tag,mat,n,len(profile)-1,coords,uv,flip=(sign<0)^reverse,smooth=smooth)

    def ring(name,mat,d,r,t,n=96,m=6):
        profile = [(d+t*cos(k*tau/m),r+t*sin(k*tau/m)) for k in range(m)]
        return lathe(name,mat,profile+[profile[0]],n)

    with attach('Carrier'+tag):
        wheel_original(tag,sign,front,rotation)
        # 胎标与轮圈拥有各自的安装初相，之后绕同轴同步滚转。
        sidewall_angle = rotation + (pi if front else (.287 if sign<0 else -.287))
        racing_slick(sign,front,tag,at,lathe,sidewall_angle)
        # 随轮圈滚动的轮唇保护边、镗削高光和谷歌环内侧压边。
        for side_sign in (-1,1):
            ring('Rim • bead protector','Wheel • dark magnesium',side_sign*(lip-.00067),.24753,.00125,steps(168,108,60))
            ring('Rim • turning witness','Gunmetal',side_sign*(lip-.00013),.24535,.00054,steps(168,108,60),5)
        ring('Dish • inner rolled edge','Rim gloss',lip-.00135,.15523,.0011,steps(144,96,60))
        ring('Dish • machined lip','Wheel • bright cut',lip-.00043,.15527,.00038,steps(168,108,60),5)
        # 根据静态正视实拍，黑色碳圈上均分六枚沉头螺钉，第二组紧固点位于辐条之间。
        outer = .1454 if front else .18836
        lathe('Dish • carbon fastening band','Woven',
              [(outer-.0003,.22387),(outer+.00039,.22338),(outer+.00054,.21485),
               (outer+.00058,.21272),(outer+.00199,.2086)],steps(156,96,60),
              uv=lambda p,u,v:(u*11.03,v*.126))
        if DETAIL:
            for j in range(6):
                a = rotation + tau*(j+.5)/6
                for label,d0,r0,sz in [('Dish',outer+.00049,.21402,.00595),
                                       ('Spoke',.09055 if front else .09021,.09172,.00648)]:
                    for mat,start,end,r1,n in [('Wheel • socket',-.00081,.00041,1.18,20),
                                               ('Wheel • bright cut',.00033,.00073,1.,18),
                                               ('Gunmetal',.00065,.00101,.84,16),
                                               ('Duct',.00096,.00114,.45,6)]:
                        rod(label+' • fixing '+tag,mat,at(d0+start,r0,a),at(d0+end,r0,a),r1*sz,n)
        # 两圈压边贴合原铸件的锥度。左侧红锁和右侧金锁使用原车 UV。
        offset = 0. if front else -.00031
        lathe('Lock • fluorescent ring','Wheel • lime index',
              [(offset+d,r) for d,r in [(.1101,.06156),(.1147,.06136),(.1153,.0617),
               (.12124,.07171),(.12114,.0727),(.12058,.0733),(.11933,.0731),
               (.11796,.0711),(.1101,.06156)]],steps(144,96,48),
              uv=lambda p,u,v:(u-rotation/tau,(0,.11,.16,.67,.753,.821,.857,.934,1.)[round(8*v)]))
        ring('Lock • aperture chamfer','Wheel • socket',.11442+offset,.06151,.00063,108)
        lock_offset = .0 if front else -.00228
        lathe('Lock • black sleeve','Wheel • socket',
              [(lock_offset+d,r) for d,r in [(.085,.0358),(.0853,.045),(.0997,.045),
               (.1003,.042),(.101,.0368),(.099,.0346),(.085,.0358)]],80)
        ring('Lock • burnished face','Wheel • bright cut',.12721+lock_offset,.03385,.00042,96,5)
        if DETAIL:
            for j in range(2):
                a = rotation+j*pi
                p = V(at(.10832+offset,.05836,a))
                u = V((sign,-.746*cos(a),-.746*sin(a))).normalized()
                for mat,d0,d1,r1,n in [('Gunmetal',-.00145,.00032,.00351,18),
                                       ('Duct',.00031,.00046,.00289,18),
                                       ('Wheel • socket',.00044,.00058,.00161,6)]:
                    rod('Lock • service recess '+tag,mat,p+u*d0,p+u*d1,r1,n)
            for j in range(8):
                a = rotation + tau*(j+.5)/8
                rod('Lock • inspection seat '+tag,'Wheel • socket',
                    at(.12662+lock_offset,.03288,a),at(.12767+lock_offset,.03288,a),.00136,10)
                rod('Lock • inspection pin '+tag,'Stud',
                    at(.12757+lock_offset,.03288,a),at(.12787+lock_offset,.03288,a),.00087,6)
        # 透过原整流罩上的气门孔，能看见有六角螺帽和橡胶密封圈的偏置气门嘴。
        a = rotation - sign*radians(150)
        r0 = .18955
        depth = .1004 if front else .1074
        extension = .023 if front else .055
        for label,mat,d0,d1,r,n in [
            ('Grommet','Rubber',-.0019,.0102,.00763,20),
            ('Hex seat','Wheel • bright cut',.0099,.014,.00654,6),
            ('Stem','Wheel • socket',.0137,extension+.0244,.00436,20),
            ('Seal','Black',extension+.0229,extension+.0244,.00512,18),
            ('Cap','Gunmetal',extension+.0242,extension+.0305,.00555,8),
            ('Crown','Steel',extension+.0304,extension+.0309,.00457,14)]:
            rod('Valve • '+label+' '+tag,mat,at(depth+d0,r0,a),at(depth+d1,r0,a),r,n)

    section('11  •  Carbon brakes    /    '+tag)
    brake_corner(sign,front,tag,at,lathe,ring,rotation)


for wheel_sign in sides:
    for wheel_front in (True,False):
        wheel_corner(wheel_sign,wheel_front)


def record_wheel_replacements():
    # 与车身和驾驶舱共用逐三角面归属表。保留的原件由 import_faces 逐面登记。
    rows = []
    for k,indices,why in [
        (3,range(55,59),'Shroud • curved open sectors'),
        (5,range(8),'Sidewall • projected source ink and mould relief'),
        (6,range(4),'Slick • measured shoulder and wear wells'),
        (7,range(4),'Rotor • ventilated carbon-carbon'),
        (8,range(12,16),'Spindle • machined silver tip and drive')]:
        for j in indices:
            ids = np.flatnonzero(original(k)['index']==j)
            assert len(ids) and not np.any(claims[k][ids])
            claims[k][ids] += 1
            rows.append([k,j,len(ids),why])
    assert all(np.all(claims[k]==1) for k in (5,6,7,8))
    (ROOT/'checks/wheels-replacements.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False),encoding='utf-8')


record_wheel_replacements()
