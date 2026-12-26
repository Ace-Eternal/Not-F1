"""Codex · 2026-12-26。碳盘随半轴滚动，卡钳和冷却鼓相对立柱静止。"""
material('Carbon carbon','ffffff',.366,.54,'CCRotor',.035,'CCRotor',.75)
material('Oxide grey','535357',.52,.44)
material('Stud','77685a',.7,.32)
material('Ring satin','737177',.88,.292)
material('Pad','34302b',.27,.57)
material('Nut key','bfc9db',.94,.255)
def brakes(tag):
    front=tag[0]=='F'
    s=-1 if tag[1]=='L' else 1
    z=CORNERS[tag]['center'][2]
    w=CORNERS[tag]['halfwidth']
    at,barrel,ring=polar(tag)
    # 两侧独立摩擦环和有开口的径向冷却叶道。
    with attach('Spin'+tag):
        section('11  •  Carbon brakes    /    '+tag)
        d=.016 if front else .02
        for k in (-1,1):
            a=d+k*.009;b=d+k*.016
            pr=[(a,.081),(b,.081),(b,.157),(b-k*.0007,.158),(a,.158),(a,.081)]
            center=CORNERS[tag]['center']
            barrel('Rotor • friction ring','Carbon carbon',pr if k==1 else pr[::-1],160,
                   lambda p,u,v:(.5+(p[2]-center[2])/.319,.5+(p[1]-center[1])/.319))
            for r0 in (.092,.121,.145,.155):ring('Rotor • swept groove','Satin',b,r0,.00018,100,4)
        barrel('Rotor • bell','Graphite',[(d-.017,.029),(d+.02,.028),(d+.02,.061),(d+.017,.079),(d+.014,.09),(d-.014,.09),(d-.017,.029)])
        pts=[];faces=[]
        for j in range(144):
            off=len(pts)
            for r0,da in ((.089,0),(.157,.125)):
                for depth0,u in ((-.009,-.012),(.009,-.012),(.009,.012),(-.009,.012)):
                    pts.append(at(d+depth0,r0,da+j*tau/144+u))
            for f in [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]:faces.append(tuple(off+k for k in f))
        mesh('Rotor • curved cooling vanes '+tag,'Brake',pts,faces,smooth=False,flip=s<0)
        for j in range(12):bolt(at(d+.017,.078,tau*j/12),(s,0,0),.0055,'Ti oxide','Rotor bobbin')
    with attach('Axle'+tag):
        for j in (-1,0,1):
            a=(pi/2 if front else -pi/2)+.212*j
            block('Caliper • bridge','Graphite',at(d,.161,a),(.081,.048,.038),.008,Matrix.Rotation(a,3,'X'))
            for sx in (-1,1):
                bolt(at(d+.041*sx,.161,a),(s*sx,0,0),.007,'Ti oxide','Caliper • bleed port')
        for j in (-1,1):
            rod('Caliper • tie','Steel',at(d-.043,.174,a:=((pi/2 if front else -pi/2)+.14*j)),at(d+.043,.174,a),.00355,12)
        ring('Bearing • seal','Black',-.048,.058,.006,80)
        rod('Bearing • spindle','Graphite',at(-w-.027,0,0),at(d,0,0),.047,48)
        # 铸造转向节的承载杯、压盖和通往卡钳的两只耳座。拆下外鼓仍能看到安装路径。
        barrel('Upright • bearing carrier','Gunmetal',[(-w+.004,.054),(-w+.012,.067),(-w+.025,.077),
               (-w+.045,.078),(-.077,.071),(-.069,.074),(-.06,.074),(-.056,.056),(-.054,.049)],96)
        barrel('Bearing • end cover','Ring satin',[(-.066,.074),(-.064,.075),(-.061,.075),(-.059,.073),
               (-.058,.057),(-.055,.056),(-.053,.055),(-.053,.046)],96)
        for j in range(8):
            a=tau*j/8+.15
            bolt(at(-.059,.066,a),(s,0,0),.00338,'Ti oxide','Bearing • shoulder')
            p0=at(-w+.012,.123,a);p1=at(-.077,.069,a+.11)
            rod('Upright • web','Graphite',p0,p1,[.0054,.0091],8,flat=.71)
        for v in (-1,1):
            a=(pi/2 if front else -pi/2)+v*.284
            bracket=[at(-.093,.061,a+v*.38),at(-.084,.095,a+v*.228),
                     at(-.065,.145,a+v*.082),at(d-.037,.165,a)]
            pipe('Carrier • caliper lug','Gunmetal',path(bracket,6),.0124,13,flat=.66)
            rod('Carrier • cross pin','Steel',at(-.049,.161,a),at(d-.039,.161,a),.007,12)
            bolt(at(-.049,.161,a),(-s,0,0),.0051,'Ti oxide','Upright • socket')
        points=[at(-w-.008,.073,1.23),at(-w+.044,.142,1.16),at(-.068,.174,1.21),at(d-.039,.175,1.38)]
        if not front:points=[(x,y,2*z-zz) for x,y,zz in points]
        pipe('Caliper • brake line','Satin',path(points,9),.004,12)
        for k in (0,2):
            m,n=map(V,points[k:k+2]);rod('Caliper • ferrule','Steel',m.lerp(n,.2),m.lerp(n,.39),.006,12)
    name,ft,sign,pt=tag,front,s,at
    def turned(n,m,profile,N=84):
        return grid(n+' '+name,m,N,len(profile)-1,lambda u,v:pt(*profile[round(v*(len(profile)-1))],u*tau),flip=sign>0)
    def rivet(n,m,off,r,t,size,l):
        rod(n,m,pt(off,r,t),pt(off+l,r,t),size,12)
    with attach('Spin'+name):
        for j in range(12):
            a=(j+.5)*tau/12
            block('Hat • drive tab','Gunmetal',pt(d+.017,.077,a),(.006,.026,.015),.0022,Matrix.Rotation(a,3,'X'))
            rivet('Hat • heat shield','Stud',d+.02,.082,a,.0054,.002)
            rivet('Hat • drive bush','Black',d+.022,.082,a,.0025,.0004)
            rivet('Hat • torx','Ti oxide',d+.020,.072,a,.0027,.0014)
            rod('Bell • vane','Graphite',pt(d+.020,.046,a+.054),pt(d+.02,.068,a),.0023,8)
        for r0,m in [(.045,'Bare alloy'),(.052,'Gunmetal'),(.061,'Stud'),(.089,'Graphite')]:
            b=d+(.020 if r0<.062 else .0145)
            turned('Hat • step',m,[(b-.001,r0-.0019),(b+.0006,r0-.001),(b+.001,r0+.0005),(b-.0004,r0+.0012)])
        # 从制动盘帽一直贯通车轮锁紧面。拆轮时空心半轴、螺纹和弹性锁片都不随轮离开。
        hub=CORNERS[name]['lock_depth']
        turned('Splined tube','Ring satin',[(d+.017,.049),(d+.032,.042),(d+.033,.035),
              (d+.04,.031),(d+.042,.023),(hub-.024,.0219),(hub+.016,.0214),
              (hub+.019,.0199),(hub+.019,.016),(hub+.017,.015),(d+.019,.015)][::-1],96)
        disk('Spindle • recess','Shadow',pt(d+.020,0,0),.0152,0,n=48,sign=sign)
        for h,r0,width in [(d+.023,.046,.0017),(d+.037,.032,.0015),(hub-.026,.022,.00106)]:
            ring('Axle • turning mark','Gunmetal',h,r0,width,96)
        for j in range(16):
            a=j*pi/8
            rod('Hub • serration','Graphite',pt(d+.033,.0307,a),pt(d+.041,.0267,a),.00265,7)
        def thread(u,v):
            theta=u*9*tau
            return pt(hub-.019+u*.031+.00145*(2*v-1),.02161+.00092*sin(v*pi),theta)
        grid('Hub • helical thread '+name,'Nut key',288,3,thread,flip=sign<0)
        for j in range(3):
            a=.47+j*tau/3
            block('Spring • retainer','Amber',pt(hub+.0163,.0189,a),(.014,.005,.007),
                  .0008,Matrix.Rotation(a,3,'X'))
        for j in range(6):
            a=tau*j/6
            rivet('Drive stud • foot','Gunmetal',d+.02,.053,a,.006,.005)
            rivet('Drive stud • pin','Ti oxide',d+.024,.053,a,.0042,.012)
            rivet('Drive stud • socket','Shadow',d+.036,.053,a,.002,.0001)
        for r0 in (.102,.111,.1218,.133,.1407):
            turned('Rotor • swept edge','Oxide grey',[(d+.01604,r0-.00022),(d+.0161,r0),(d+.01604,r0+.00022)],128)
    with attach('Axle'+name):
        base=pi/2 if ft else -pi/2
        def cast(u,v):
            a=base+.79*(u-.5)
            x0,r0=[(-.039,.133),(-.042,.137),(-.041,.174),(-.035,.185),(-.027,.188),(.028,.188),(.037,.183),(.042,.175),(.042,.139),(.039,.132),(.032,.129)][round(v*10)]
            return pt(d+x0,r0-.007*abs(2*u-1)**4,a)
        grid('Caliper • machined bridge '+name,'Graphite',42,10,cast,flip=sign<0)
        for h in (-1,1):
            a=base+.35*h
            block('Caliper • shoulder','Graphite',pt(d,.16,a),(.081,.044,.024),.006,Matrix.Rotation(a,3,'X'))
            rivet('Caliper • bleed','Titanium',d+.039,.174,a,.004,.010)
            rivet('Caliper • cap','Black',d+.048,.174,a,.0035,.004)
            block('Friction pad','Pad',pt(d+h*.021,.125,base),(.009,.035,.066),.003,Matrix.Rotation(base,3,'X'))
        for j in range(-1,2):
            a=base+.216*j
            for off,r0,m,t in [(.041,.0151,'Gunmetal',.002),(.043,.0133,'Ring satin',.0012),(.0442,.012,'Black',.001),(.0452,.0106,'Graphite',.0013)]:
                rivet('Piston • bore',m,d+off,.161,a,r0,t)
            bolt(pt(d+.0467,.161,a),(sign,0,0),.005,'Ti oxide','Piston')
        for j in range(8):
            a=base+.077*(j-3.5)
            block('Caliper • cooling fin','Black',pt(d,.188,a),(.053,.0021,.0044),.0006,Matrix.Rotation(a,3,'X'))

        # 内侧液压接头和回路。管线贴着制动鞍座，避免穿过盘面。
        for j in (-1,1):
            pts=[pt(d+.038,.17,base+j*.355),pt(d+.05,.176,base+j*.29),
                 pt(d+.05,.181,base+j*.139),pt(d+.048,.181,base)]
            pipe('Brake • crossover','Titanium',path(pts,6),.00245,9)
            rod('Bleed • banjo','Steel',pt(d+.038,.17,base+j*.355),pt(d+.052,.17,base+j*.355),.0051,8)
        section('11B •  Brake drum    /    '+tag)
        for j in range(8):
            a=base+pi+j*tau/8
            rod('Duct • backplate mounting','Graphite',pt(-.088,.166,a),pt(-.042,.168,a),.004,8)
        # 嵌套导流筒独立成组。可分别观察装轮、拆轮和取下外筒的状态。
        barrel('Drum • return inner','Woven',[(-w+.012,.185),(-w+.022,.193),(-.114,.196),
                (-.049,.2),(-.031,.196),(-.032,.185),(-.055,.18),(-w+.012,.185)],
               128,lambda p,u,v:(u*9,v*1.38))
        barrel('Drum • shroud','Woven',[(-.054,.196),(-.031,.201),(.003,.202),
                 (.044,.198),(.068,.191),(.074,.171),(.073,.138),(.067,.112),
                 (.059,.091),(.054,.063),(.051,.061),(.05,.062)],144,
                 lambda p,u,v:(u*9,v*1.77))
        ring('Duct • clamping band','Gunmetal',.055,.195,.0022,144)
        ring('Duct • bell register','Ti oxide',.053,.063,.0021,96)
        for j in range(12):
            a=tau*j/12+.19
            bolt(pt(.073,.151,a),(s,0,0),.0032,'Ti oxide','Duct • latch')
        for j in range(6):
            a=tau*j/6+.13
            block('Drum • collar lug','Graphite',pt(.059,.193,a),(.014,.011,.021),.0016,Matrix.Rotation(a,3,'X'))
            bolt(pt(.066,.193,a),(s,0,0),.0027,'Steel','Duct • collar')
        for j in range(3):
            r=.128+j*.006
            def guide(u,v):
                a=base-.47+.94*u
                return pt(.0748+.001*sin(pi*u)+.0011*v,r+.0021*v,a)
            grid('Brake • cooling slot '+tag,'Duct',36,3,guide,flip=s>0)
for wheel_tag in CORNERS:brakes(wheel_tag)
