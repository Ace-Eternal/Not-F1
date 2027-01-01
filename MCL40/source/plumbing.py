"""2026-12-26 · Codex。散热管、接头和缸盖螺钉。接头轮廓及表面加工为示意。"""
material('Flow tube','afb5b9',.824,.319)
material('Gland','85736c',.82,.341)
material('Lockwire','868484',.858,.258)
material('Anodized ferrule','514c5b',.713,.318,coat=.2)

def pressure_collar(label,mat,p,axis,r,width,n=24,t=.74):
    a=axis.normalized()
    flank=min(width*.186,t)
    profile=[(-.5*width,r-t),(-.5*width+flank*.48,r-.23*t),
             (-.5*width+flank,r),(.5*width-flank,r),(.5*width-flank*.48,r-.23*t),
             (.5*width,r-t)]
    return pipe(label,mat,[p+.001*x*a for x,y in profile],[y*.001 for x,y in profile],n)

def coolant_pipework(sign):
    tag=side(sign)
    # 取每截面原边界点均值。深色软接止于单体壳端面，壳体内部未给出流道。
    feed=[(631,500.1,6.),(620.14,512.07,29.93),(583.59,509.34,65.60),
          (512.60,494.02,108.45),(431.46,466.8,203.1),(352.92,436.93,305.26)]
    back=[(493.62,431.35,291.96),(468.18,430.16,310.18),(414.71,424.09,349.72),
          (359.73,392.7,410.05),(309.84,358.84,467.25),(277.06,355.24,472.64),
          (234.41,355.27,472.51)]
    for label,centres,r in (('flow',feed,12.55),('return',back,18.96)):
        title=tag+' '+label
        p=[station(x*sign,y,z) for x,y,z in centres]
        core=pipe('Coolant • hose '+title,'Flow tube',path(p,5),.001*r,22)
        core['based_on']='12.010' if sign==-1 else '12.011'
        # 管端、降径箍和皮套均用同一切向轴。过渡与粗略焊座有小量插接。
        a=(p[-1]-p[-2]).normalized()
        pressure_collar('Coolant • boot '+title,'Coupler',p[-1]-.007*a,a,r+2.27,29,28,1.96)
        pressure_collar('Coolant • union '+title,'Gland',p[-1]-.0157*a,a,r+3.09,7.88)
        pressure_collar('Coolant • ferrule '+title,'Steel',p[-1]-.0157*a,a,r+3.37,2.99)
        pressure_collar('Coolant • union seat '+title,'Gunmetal',p[-1]+.0021*a,a,r+4.16,7.92)
        a=(p[2]-p[0]).normalized()
        pressure_collar('Coolant • inlet seat '+title,'End tank',p[1],a,r+2.05,15.54)
        pressure_collar('Coolant • inlet clamp '+title,
                        'Anodized ferrule' if label=='return' else 'Bare alloy',p[1]+.0064*a,a,r+3.17,8.87)
        if label=='flow':
            a=(p[-1]-p[-3]).normalized()
            mid=p[-2]
            pressure_collar('Coolant • seam '+title,'Gland',mid,a,r+.593,1.93,t=.34)
        else:
            mid=p[2]
            a=(p[3]-p[1]).normalized()
            pressure_collar('Coolant • seam '+title,'Gland',mid,a,r+.575,2.18,t=.32)
            # 原件五边形接头的两个端环分别取截面中心，在外面压一层软套与两道钢箍。
            seat=station(sign*495.77,416.38,286.59)
            lip=station(sign*480.23,426.41,299.79)
            axis=(lip-seat).normalized()
            center=(seat+lip)*.5
            pressure_collar('Coolant • jacket '+tag,'Coupler',center,axis,26.86,24.23,36,1.51)
            for i in (-1,1):
                pressure_collar('Coolant • swaged band '+tag,'Steel braid',
                                center+.00714*i*axis,axis,27.62,3.88,36,.54)

def hot_coupler(sign):
    tag=side(sign)
    # 12.109 与 12.113 原有八边箍环。两侧压边以其实际轴线为基准。
    p=station(108.52*sign,353.90,945.15)
    e=V((-sign*13.2,-2.53,-.3)).normalized()
    pressure_collar('Manifold • band '+tag,'Heat shield',p,e,33.17,16.32,32,2.83)
    for j in (-1,1):
        pressure_collar('Manifold • band lip '+tag,'Steel',p+.0054*j*e,e,33.806,1.932,32,.42)

def casting_bolts(sign):
    # 源 2048 图集 12.002 号罩壳中的实测斑点，转换到三角面后沿局部法线起凸。
    # 不在三个原有线圈顶面重复生成键帽。
    coords=[(203.39,482.42,623.13,.70,.72,0,4.79),(232.75,454.02,624.13,.69,.72,0,4.79),
        (202.52,483.57,717.96,.70,.72,0,4.79),(233.06,454.24,719.06,.69,.72,0,4.79),
        (191.75,500.80,544.65,.94,.33,0,4.26),(250.96,443.19,546.65,.32,.95,0,4.26),
        (175.51,545.99,569.7,.69,.72,-.02,5.86),(297.51,427.62,570.93,.70,.72,-.02,5.86),
        (152.26,519.92,808.15,.09,1.,.04,5.51),(218.39,468.74,807.43,.69,.72,0,4.56)]
    surface_sockets(sign,coords,'V6 • cover ')

def surface_sockets(sign,coords,label):
    batches=defaultdict(lambda:([],[]))
    for x,y,z,nx,ny,nz,r in coords:
        center=station(sign*x,y,z)
        n=V((sign*nx,ny,nz)).normalized()
        u=V((0,0,1.)).cross(n).normalized()
        v=n.cross(u)
        profile=[(1.,-.45,'',False),(1.,.07,'Gas seal',False),(.914,.148,'Steel',False),
                 (.797,.148,'Steel',False),(.747,.113,'Socket',False),(.742,.38,'Machined head',False),
                 (.613,.518,'Machined head',False),(.387,.518,'Machined head',True),
                 (.324,.449,'Gland',True),(.324,.123,'Socket',True)]
        for ratio,step,mat,hex_shape in profile:
            ring=[]
            for i in range(12):
                theta=i*tau/12
                radius=r*ratio*(.866025 if hex_shape and i%2 else 1.)
                ring.append(center+.001*(r*step*n+radius*(cos(theta)*u+sin(theta)*v)))
            if mat:
                pts,faces=batches[mat]
                k=len(pts)
                pts.extend(prev)
                pts.extend(ring)
                for i in range(12):
                    j=(i+1)%12
                    faces.append((k+i,k+j,k+j+12,k+i+12))
            prev=ring
        faces.append(tuple(range(k+12,k+24)))
    for mat,(pts,faces) in batches.items():
        obj=mesh(label+side(sign)+' '+mat,mat,pts,faces,smooth=False)
        obj['sockets']=len(coords)

def rear_cover(sign):
    # 12.050 与 .051 原碳盖图集上的实测安装点。
    coords=[(153.31,434.86,1242.76,.927,-.329,.180,4.31),
        (142.66,417.48,1265.95,.927,-.329,.18,4.31),
        (172.53,407.48,1140.75,.909,-.322,.264,3.93),
        (167.89,380.46,1089.06,.767,-.618,.173,3.93),
        (146.14,278.68,987.47,.966,-.256,.037,3.78),
        (151.70,299.50,986.25,.966,-.256,.037,3.78),
        (113.58,268.89,1294.47,.984,-.136,.112,4.12),
        (109.83,261.40,1318.42,.984,-.136,.112,4.12),
        (104.77,216.58,1308.32,.984,-.136,.112,4.12)]
    surface_sockets(sign,coords,'Transmission • fixings ')
    # 端盖与截面交界处的上翻折边，按原来的界线行进。
    for k,line in enumerate([[(109.1,481.1,1429.0),(112.8,424.1,1432.0),(101.4,340.6,1427.7),(96.1,255.,1432.)],
            [(153.,495.4,1235.8),(156.1,438.9,1235.7),(135.9,382.,1235.9),(105.2,160.1,1235.8)]]):
        curve=[station(sign*x,y,z) for x,y,z in line]
        pipe('Transmission • return '+side(sign),'Carbon' if k==0 else 'Coupler',curve,.00328 if k==0 else .00195,12)

def coil_details(sign):
    # 在原有三枚线圈的外露盖板上装分缝、扣片，两只原有小定位销落在相邻线圈之间。
    t=side(sign)
    normal=V((sign*.692,.722,0)).normalized()
    lateral=V((.722,-sign*.692,0)).normalized()
    frame=Matrix((lateral,normal,V((0,0,1)))).transposed()
    for i,z in enumerate((577.28,673.17,769.05)):
        p=station(sign*236.87,487.0+.318*i,z)
        label=t+str(i+1)
        block('Ignition • seal '+label,'Coupler',p-.001*normal,(.0278,.0048,.0396),.00137,frame)
        block('Ignition • cover '+label,'Panel',p+.00134*normal,(.0264,.0026,.03746),.00081,frame)
        block('Ignition • bridge '+label,'Gunmetal',p+.00258*normal-sign*.00814*lateral,(.00461,.00153,.0336),.00057,frame)
        for k in (-1,1):
            base=p+.00259*normal+sign*.00768*lateral+V((0.,0.,k*.01206))
            rod('Ignition • rivet '+label,'Gland',base-.00018*normal,base+.00028*normal,.00131,12)

for direction in sides:
    with attach('Cooler'+side(direction)):
        coolant_pipework(direction)
    with attach('Manifold'+side(direction)):
        hot_coupler(direction)
    section('17D  •  Cylinder heads')
    with attach('Ignition'+side(direction)):
        casting_bolts(direction)
        coil_details(direction)
    with attach('GearCase'):
        rear_cover(direction)
    section('17C  •  Cooling')
