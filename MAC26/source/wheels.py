"""按实测宽度制作四套轮组。制动器与轮辋分别归属轴端和可拆载体。"""
TYRE_SHOULDER_STENCIL=True
part('tyre_profile.py')
def bolt(p,axis=(0,1,0),r=.0037,mat='Steel',label='Flush fastener'):
    a=V(axis).normalized()
    rod(label+' • seat','Black',V(p)-a*r*.23,V(p)+a*r*.091,r*1.14,16)
    rod(label+' • cap',mat,V(p)+a*r*.09,V(p)+a*r*.174,r,16)
    rod(label+' • recess','Duct',V(p)+a*r*.17,V(p)+a*r*.18,r*.525,6)
def corner(s,front):
    c,z=(FX,FZ) if front else (RX,RZ)
    tag=('F' if front else 'R')+side(s)
    section(wheel_section(tag))
    w=AXLES[tag]['width']*.5
    def at(d,r,a):return (s*(c+d),RAD+r*cos(a),z+r*sin(a))
    def barrel(name,mat,profile,n=128,uv=None):
        def coords(u,v):
            d,h=profile[round(v*(len(profile)-1))]
            return at(d,h,u*tau)
        return grid(name+' '+tag,mat,n,len(profile)-1,coords,uv,flip=s>0)
    def ring(name,mat,d,r,t,n=120,m=8):
        return barrel(name,mat,[(d+t*cos(b*tau/m),r+t*sin(b*tau/m)) for b in range(m+1)],n)
    depth=.167 if front else .210
    bell=.113 if front else .102
    with attach('Spin'+tag):
        racing_slick(s,front,w,tag,at,barrel)
        # 黑色开孔辐条和白色导风环保留原件，另做切削边、内唇及止退肩。
        finish='Vermilion' if s<0 else 'Electrostatic green'
        ring('Diamond cut • edge','Gunmetal',depth+.0002,.237,.00094,180)
        ring('Inboard rim seat','Forged',-depth+.004,.239,.00155,180)
        ring('Sealing bead','Rubber',depth-.005,.244,.0014,168)
        ring('Pearl • fine edge','Pearl white',.1666 if front else .2032,.1554,.00094,172)
        ring('Inner barrel • rib','Graphite',-.074,.223,.0013,156)
        ring('Inner barrel • rib','Graphite',-.068,.223,.0012,156)
        for j in range(5):
            a=(j+.5)*tau/5
            bolt(at(.14395 if front else .1807,.2118,a),(s,0,0),.0048,'Ti oxide','Rim • quarter turn')
            bolt(at(.127 if front else .116,.081,a+pi/5),(s,0,0),.00287,'Gunmetal','Spoke • insert')
        barrel('Drive seat','Rim gloss',[(bell-.016,.026),(bell+.007,.026),(bell+.011,.041),(bell+.006,.045),(bell-.009,.046),(bell-.016,.026)],128)
        barrel('Anodised locking face',finish,[(bell+.006,.025),(bell+.018,.024),(bell+.022,.032),(bell+.017,.041),(bell+.011,.0435),(bell+.007,.043)],144)
        ring('Hub witness','Steel',bell+.018,.039,.00083)
        barrel('Titanium spline socket','Ti oxide',[(bell+.017,.0216),(bell+.036,.0216),(bell+.039,.023),(bell+.038,.029),(bell+.036,.031),(bell+.022,.033),(bell+.018,.035)],144)
        for j in range(16):
            a=tau*j/16
            block('Nut • drive tooth','Bare alloy',at(bell+.029,.0324,a),(.016,.0058,.0072),.0008,Matrix.Rotation(a,3,'X'))
            rod('Nut • relief','Duct',at(bell+.034,.030,a+pi/16),at(bell+.038,.030,a+pi/16),.0016,6)
        for j in range(3):
            a=.18+tau*j/3
            rod('Safety key','Titanium',at(bell+.013,.039,a),at(bell+.024,.038,a),.00358,10)
            bolt(at(bell+.024,.038,a),(s,0,0),.00285,'Gunmetal','Key')
        a=pi if front else 2.74
        stem=.151 if front else .188
        rod('TPMS • rubber gland','Satin',at(stem,.174,a),at(stem+.018,.174,a),.00655,20)
        rod('Valve • threaded stem','Steel',at(stem+.018,.174,a),at(stem+.027,.174,a),.00382,16)
        rod('Valve • hex cap','Gunmetal',at(stem+.025,.174,a),at(stem+.033,.174,a),.0048,6)
        for j in range(4):
            rod('Valve • grip','Graphite',at(stem+.026+j*.0015,.174,a),at(stem+.0266+j*.0015,.174,a),.00498,12)
        section('11  •  Carbon brakes    /    '+tag)
        # 螺纹轴不随拆轮平移，内壁及锁止爪在装轮和拆轮时均可见。
        d=.004 if front else -.006
        barrel('Axle • through bore','Gunmetal',[(d+.052,.0149),(bell+.054,.0149),(bell+.055,.0158),(bell+.055,.0186),(bell+.053,.0196),(bell+.027,.0206),(bell+.004,.0209),(d+.052,.0223)],120)
        barrel('Axle • dark bore','Duct',[(bell+.053,.0148),(d+.02,.0148)],96)
        disk('Axle • recess','Shadow',at(d+.021,0,0),.015,0,n=64,sign=s)
        def thread(u,v):
            return at(bell+.009+.038*u+.0014*(2*v-1),.02027+.00113*sin(v*pi),u*12*tau)
        grid('Axle • continuous thread '+tag,'Steel',360,4,thread,flip=s<0)
        for j in range(3):
            a=tau*j/3+.36
            block('Secondary safety spring',finish,at(bell+.047,.0206,a),(.009,.006,.0086),.001,Matrix.Rotation(a,3,'X'))
            rod('Latch • pin','Aluminium',at(bell+.046,.0211,a),at(bell+.052,.0211,a),.0023,10)
        # 两个独立摩擦面，盘缘通风孔实际贯穿至内部导流片。
        outer=.159 if front else .149
        for k in (-1,1):
            a=d+k*.0117;b=d+k*.016
            pr=[(a,.081),(b,.081),(b,outer-.001),(b-k*.00077,outer),(a,outer),(a,.081)]
            barrel('Rotor • friction ring','Brake',pr if k==1 else pr[::-1],192)
            for r0 in (.092,.121,.14,outer-.003):ring('Rotor • swept groove','Satin',b,r0,.00018,120,4)
        barrel('Rotor • bell','Graphite',[(d-.017,.029),(d+.02,.028),(d+.02,.061),(d+.017,.079),(d+.014,.09),(d-.014,.09),(d-.017,.029)])
        channels=252 if front else 216
        pts=[];faces=[];inside=[]
        for i in range(channels):
            a=(i+.5)*tau/channels
            for lane in range(4):
                x0=d+(lane-1.5)*.00585
                start=len(pts)
                for j in range(8):
                    ang=j*pi/4
                    u,v=cos(ang),sin(ang)
                    t=.5/max(abs(u),abs(v))
                    pts.append(at(x0+u*t*.00585,outer,a+t*v*tau/channels))
                    pts.append(at(x0+u*.00152,outer,a+v*.00152/outer))
                    pts.append(at(x0+u*.00143,outer-.010,a+v*.00143/outer+.007))
                for j in range(8):
                    q=start+3*j;r=start+3*((j+1)%8)
                    faces.append((q,r,r+1,q+1));inside.append((q+1,r+1,r+2,q+2))
        vent=mesh('Matrix • '+str(channels*4)+' drilled ports '+tag,'Brake',pts,faces+inside,smooth=False,flip=s>0)
        vent.data.materials.append(mats['Duct'])
        vent.data.polygons.foreach_set('material_index',[0]*len(faces)+[1]*len(inside))
        pts=[];faces=[]
        for j in range(channels//3):
            offset=len(pts)
            for r0,da in ((.089,0),(outer-.010,.125)):
                for dx,u in ((-.0117,-.009),(.0117,-.009),(.0117,.009),(-.0117,.009)):
                    pts.append(at(d+dx,r0,da+j*tau/(channels//3)+u))
            for f in [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]:faces.append(tuple(offset+k for k in f))
        mesh('Rotor • ventilation vanes '+tag,'Brake',pts,faces,smooth=False,flip=s<0)
        for j in range(12):bolt(at(d+.017,.078,tau*j/12),(s,0,0),.0055,'Ti oxide','Rotor bobbin')
    with attach('Camber'+tag):
        for j in (-1,0,1):
            a=(pi/2 if front else -pi/2)+.212*j
            block('Caliper • bridge','Graphite',at(d,.157,a),(.081,.048,.038),.008,Matrix.Rotation(a,3,'X'))
            for sx in (-1,1):
                bolt(at(d+.041*sx,.153,a),(s*sx,0,0),.007,'Ti oxide','Caliper • bleed port')
        for j in (-1,1):
            rod('Caliper • tie','Steel',at(d-.043,.166,a:=((pi/2 if front else -pi/2)+.14*j)),at(d+.043,.166,a),.00355,12)
        ring('Bearing • seal','Black',-.048,.058,.006,80)
        rod('Bearing • spindle','Graphite',at(-w-.027,0,0),at(d,0,0),.047,48)
        points=[at(-w-.008,.073,1.23),at(-w+.044,.142,1.16),at(-.068,.166,1.21),at(d-.039,.167,1.38)]
        if not front:points=[(x,y,2*z-zz) for x,y,zz in points]
        pipe('Caliper • brake line','Satin',path(points,9),.004,12)
        for k in (0,2):
            m,n=map(V,points[k:k+2]);rod('Caliper • ferrule','Steel',m.lerp(n,.2),m.lerp(n,.39),.006,12)
        line=[at(-w-.006,.082,1.27),at(-w+.024,.156,1.07),at(-.045,.176,1.14),at(d-.026,.169,1.32)]
        if not front:line=[(x,y,2*z-zz) for x,y,zz in line]
        pipe('Brake temperature • loom','Black',path(line,8),.00218,9)
        for k in (0,2):
            m,n=map(V,line[k:k+2]);rod('Thermocouple • crimp','Ti oxide',m.lerp(n,.34),m.lerp(n,.41),.0034,10)
        # 背板留下卡钳开口。接头保持在轮架上。
        base=pi*.5 if front else -pi*.5
        def backing(u,v):
            dx,r0=[(-.125,.051),(-.096,.091),(-.084,.148),(-.074,outer+.013),(-.065,outer+.017),(-.058,outer+.016),(-.058,outer+.011)][round(v*6)]
            return at(dx,r0,base+.47+u*(tau-.94))
        grid('Brake • carbon backing '+tag,'Carbon',124,6,backing,lambda p,u,v:(u*7,v*1.28),flip=s>0)
        for j in range(10):
            a=base+.61+(tau-1.22)*j/9
            pipe('Duct • radial guide','Carbon',[at(-.092,.068,a-.07),at(-.083,.118,a-.04),at(-.072,outer+.006,a)],.0036,9,flat=.67)
            bolt(at(-.058,outer+.014,a),(s,0,0),.0028,'Gunmetal','Duct rivet')
    # 根据外倾后的真实顶点求最低点，保留车身的 40 毫米高度基准。
    tread=next(o for o in collections[wheel_section(tag)].objects if 'tread' in o.name)
    rot=groups['Camber'+tag].rotation_euler.to_matrix()
    road=min((rot@v.co).z for v in tread.data.vertices)
    # 上球头位于轮心内侧约 176 毫米、后方 42 毫米。保留原轮距与直行姿态。
    upright=groups['King'+tag]
    pin=V((-s*.176,-.042,0)) if front else V((0,0,0))
    upright.location+=pin
    for child in upright.children:
        if child.type=='MESH':
            child.data.transform(Matrix.Translation(-pin))
        else:
            child.location-=pin
    groups['Camber'+tag].location.z=-road-RAD
    AXLES[tag]['kingpin']=[upright.location.x,upright.location.z,-upright.location.y]
    AXLES[tag]['road_center_y']=-road
for s in sides:
    for ft in (True,False):corner(s,ft)
for row in assignments:
    if row[13].startswith('King') or row[13].startswith('Fairing'):
        row[14:17]=[round(x,7) for x in AXLES[row[13][-2:]]['kingpin']]
    elif row[13].startswith(('Camber','Spin','Carrier')):
        row[15]=round(AXLES[row[13][-2:]]['road_center_y'],7)
with (ROOT/'checks/parts.csv').open('w',encoding='utf-8-sig',newline='') as out:
    table=csv.writer(out)
    table.writerow('网格 区域 碳板分片 材质号 材质名 面数 X小 Y小 Z小 X大 Y大 Z大 部件 父级 轴X米 轴Y米 轴Z米 处理'.split())
    table.writerows(assignments)
(ROOT/'checks/axles.json').write_text(json.dumps(AXLES,indent=2),encoding='utf8')
