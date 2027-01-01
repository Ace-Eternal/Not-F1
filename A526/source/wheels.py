"""2026-12-26 · Codex。A526 发布车轮盖，基于 FW48 的轮圈与冷却道、SF26 胎壳及 W17 制动总成。"""
part('tyre_profile.py')
for material_key,texture_name in [('Sidewall','A526_PZero'),('Slick','A526_Slick')]:
    for node in mats[material_key].node_tree.nodes:
        if node.type=='TEX_IMAGE' and node.label in (material_key,material_key+'_N',material_key+'_R'):
            node.label=node.label.replace(material_key,texture_name)
            node.image=bpy.data.images.load(str(TEX/(node.label+'.png')),check_existing=True)
            if node.label!=texture_name:node.image.colorspace_settings.name='Non-Color'
material('Pressed graphite','272a2f',.38,.343,'RimGrain',.094,'RimGrain',.66)
material('Friction carbon','464644',.31,.47,'CarbonTrack',0,'CarbonTrack',.47)
material('Machined lock','646972',.76,.34,None,.064,'RimGrain',.83)
material('Rim bead','252932',.72,.196,None,.27)
material('Sealed alloy','15181f',.71,.31,None,.54,'RimGrain',.19)
material('Cure trace','14171c',.015,.59)
material('Satin duct','191b20',.055,.51,'Carbon',.032,'Carbon',.36)
duct_surface=shader('Satin duct')
mats['Satin duct'].node_tree.nodes.remove(duct_surface.inputs['Roughness'].links[0].from_node)
duct_surface.inputs['Specular IOR Level'].default_value=.235
shader('Pressed graphite').inputs['Coat Roughness'].default_value=.219
shader('Sidewall').inputs['Specular IOR Level'].default_value=.26
shader('Slick').inputs['Specular IOR Level'].default_value=.26
shader('Slick').inputs['Normal'].links[0].from_node.inputs['Strength'].default_value=.49

# 正视近似测量值。外盘七个圆孔等角分布，额外的偏心孔供气嘴使用。
DISH_PLANS={
    True: (.1812,-.240,.1731,.00935,.02075,[
        (.053,.107),(.055,.117),(.058,.1215),(.062,.1228),(.072,.1226),
        (.078,.1215),(.083,.1196),(.090,.1115),(.096,.1065),(.102,.1058),
        (.108,.1083),(.115,.1159),(.124,.1256),(.137,.1355),(.154,.1405),
        (.166,.1409),(.1812,.1355),(.189,.129),(.197,.1199),(.204,.1157),
        (.209,.1152),(.212,.1144),(.214,.1122),(.2148,.1075)]),
    False: (.174,-.1805,.15985,.00965,.0223,[
        (.046,.091),(.049,.0965),(.052,.0982),(.059,.0984),(.064,.0976),
        (.070,.0941),(.075,.092),(.081,.0923),(.091,.0978),(.101,.1098),
        (.11,.1238),(.122,.1405),(.135,.155),(.149,.1655),(.162,.1694),
        (.174,.1661),(.186,.1573),(.194,.150),(.2,.1437),(.205,.1395),
        (.210,.1386),(.214,.1355),(.215,.130)])}

def dish_cover(s,front,tag,at):
    r_pitch,rotation,r_valve,r_small,r_large,stations=DISH_PLANS[front]
    rings=steps(32,20,12)
    N=7*rings
    angles=[rotation+i*tau/N for i in range(N)]
    # 给偏心大孔留 50 mm 宽的连续曲面。倒角与内壁属于外罩本身。
    regular=np.linspace(.129,.198,steps(17,13,9))
    radii=[k for k,d in stations if k<.129]+list(regular)+[k for k,d in stations if k>.198]
    slots=[]
    for j in range(7):
        slots.append((j*rings,r_pitch,r_small,steps(3,2,2),.0148))
    slots.append((rings*9//2,r_valve,r_large,steps(6,4,3),.0278))
    boundary=set()
    loops=[]
    for col,r0,hole,half,margin in slots:
        lo=max(i for i,r in enumerate(radii) if r<r0-margin)
        hi=min(i for i,r in enumerate(radii) if r>r0+margin)
        for j in range(lo,hi):
            for i in range(col-half,col+half):boundary.add((i%N,j))
        path=[(i,lo) for i in range(col-half,col+half)]
        path+=[(col+half,j) for j in range(lo,hi)]
        path+=[(i,hi) for i in range(col+half,col-half,-1)]
        path+=[(col-half,j) for j in range(hi,lo,-1)]
        loops.append((col,r0,hole,path))

    pts=[];faces=[];normals=[];indices={}
    @lru_cache(None)
    def section_at(r):
        d=sample(stations,r)[0]
        dr=(sample(stations,r+.00002)[0]-sample(stations,r-.00002)[0])/.00004
        return d,dr
    def emit(a,r,depth=0,wall=None,tilt=0):
        d,dr=section_at(r)
        pts.append(at(d-depth,r,a))
        n=V((s,-dr*cos(a),-dr*sin(a))).normalized()
        if wall is not None:n=(n*cos(tilt)+wall*sin(tilt)).normalized()
        normals.append(convert(n))
        return len(pts)-1

    def index(i,j):
        p=i%N,j
        if p not in indices:indices[p]=emit(angles[p[0]],radii[j])
        return indices[p]
    for j in range(len(radii)-1):
        for i in range(N):
            if (i,j) in boundary:continue
            faces.append((index(i,j),index(i+1,j),index(i+1,j+1),index(i,j+1)))
    for col,r0,hole,loop in loops:
        a0=angles[col]
        center_y=r0*cos(a0);center_z=r0*sin(a0)
        prev=[index(i,j) for i,j in loop]
        # 将最外圈格点沿局部半径压入圆孔，跨接处连续使用解析法线。
        rays=[]
        for i,j in loop:
            a=angles[i%N]
            dy=radii[j]*cos(a)-center_y
            dz=radii[j]*sin(a)-center_z
            rays.append(V((0,dy,dz)).normalized())
        for bevel,depth,tilt in [(.0018,0,0),(.00062,.00012,.31),(.00012,.00053,1.15),
                                 (0,.00136,pi/2),(.00013,.00545,pi/2),(.00068,.00602,2.06)]:
            row=[]
            for ray in rays:
                y=center_y+ray.y*(hole+bevel);z=center_z+ray.z*(hole+bevel)
                row.append(emit(atan2(z,y),hypot(y,z),depth,-ray,tilt))
            for k in range(len(row)):
                faces.append((prev[k-1],prev[k],row[k],row[k-1]))
            prev=row
    grain=[((z-(FZ if front else RZ))*4.75,(y-RAD)*4.75) for x,y,z in pts]
    cover=mesh('A526  /  seven-port dish '+tag,'Pressed graphite',pts,faces,grain,flip=s>0)
    cover.data.normals_split_custom_set_from_vertices(normals)
    cover['Pitch radius mm']=1000*r_pitch
    cover['Valve angle']=degrees(rotation+tau*4.5/7)-360
    return rotation+tau*4.5/7,r_valve

def front_fairing(s,tag):
    # F1-1 和 launch1 的前方照片都显示圆角碳面，按两张正面照交会的截面放样。
    # 列依次为纵向位置、内外边、底部、顶部与横向倾斜量。
    sections=[
        (-1.8955,.552,.557,.393,.396,.0002),(-1.894,.529,.59,.379,.408,.004),
        (-1.888,.511,.606,.351,.418,.007),(-1.878,.503,.612,.327,.423,.009),
        (-1.860,.499,.613,.312,.427,.009),(-1.833,.5,.613,.302,.429,.009),
        (-1.807,.511,.613,.298,.431,.008),(-1.779,.531,.613,.298,.444,.005),
        (-1.749,.553,.613,.299,.452,.002),(-1.709,.566,.612,.303,.453,.002),
        (-1.661,.579,.612,.31,.429,.001),(-1.602,.591,.612,.32,.38,.001),
        (-1.565,.606,.612,.333,.347,.0003),(-1.562,.609,.611,.338,.341,.0001)]
    @lru_cache(None)
    def cross(u):
        z=lerp(sections[0][0],sections[-1][0],sine01(u))
        return z,*sample(sections,z)
    @lru_cache(None)
    def skin(u,v):
        z,x0,x1,low,high,tilt=cross(u)
        a=sp(cos(tau*v),.48)
        b=sp(sin(tau*v),.51)
        x=lerp(x0,x1,(a+1)*.5)
        y=lerp(low,high,(b+1)*.5)+tilt*a
        x+=(x1-x)*.51*max(0,-b)**1.31
        y=.334+.86*(y-.335)
        return s*x,y,z
    n,m=steps(50,31,18),steps(48,32,20)
    # 以每圈实际弧长铺设斜纹，避免圆角处纤维拉成扇状。
    sections_xyz=np.array([[skin(i/n,j/m) for j in range(m+1)] for i in range(n+1)])
    across=np.linalg.norm(np.diff(sections_xyz,axis=1),axis=2)
    along=np.linalg.norm(np.diff(sections_xyz,axis=0),axis=2).mean(1)
    u_map=np.r_[0,along].cumsum()*13.4
    v_map=np.column_stack([np.zeros(n+1),across]).cumsum(1)*13.4
    grid('Brake inlet  /  launch fairing '+tag,'Carbon',n,m,skin,
         lambda p,u,v:(u_map[round(u*n)],v_map[round(u*n),round(v*m)]),aim=(-s,0,0))
    for end in (0,1):
        loop=[skin(end,j/m) for j in range(m)]
        center=np.mean(loop,axis=0)
        faces=[(m,j,(j+1)%m) for j in range(m)]
        mesh('Brake inlet  /  return '+tag,'Black',loop+[center],faces,flip=(end==0)==(s>0))

def base_hardware(s,front,tag):
    c,z=(FX,FZ) if front else (RX,RZ)
    x0,h0,z0=(.807846,.361035,-1.69075) if front else (.772476,.358606,1.71445)
    w=WIDTHS[0 if front else 1]
    def recenter(p):
        p[:,0]=s*(np.abs(p[:,0])-x0+c)
        p[:,1]+=RAD+.00029-h0
        p[:,2]+=z-z0
        return p
    def wheel(p):
        recenter(p)
        r=np.hypot(p[:,1]-RAD-.00029,p[:,2]-z)
        ax=np.abs(p[:,0])-c
        shell=ax*(w*.949/(.15949 if front else .20045))
        # 轮圈与辐条交界处的长三角跨过盖边，内移外法兰，避免遮住折返面。
        lip=np.clip((.242-r)/.011,0,1)*np.clip((shell-.084)/.018,0,1)
        shell-=(.0148 if front else .0157)*lip
        # 保留镁轮圈与辐条的原始径向尺寸，沿轴向为发布版整片罩腾出空间。
        web=.074+.205*(ax-.023) if front else .078+.178*(ax-.006)
        f=np.clip((r-.217)/.007,0,1)
        web=np.minimum(web,.098 if front else .083+.019*np.clip((r-.078)/.063,0,1))
        p[:,0]=s*(c+web*(1-f)+shell*f)
        return p
    def drum(p):
        recenter(p)
        d=np.abs(p[:,0])-c
        r=1-(.008 if front else .006)
        p[:,1]=(p[:,1]-RAD-.00029)*r+RAD+.00029
        p[:,2]=(p[:,2]-z)*r+z
        # 鼓罩朝外一侧在卡钳处隆起，留出放气嘴和冷却翅片的间隙。
        radii=np.hypot(p[:,1]-RAD-.00029,p[:,2]-z)
        face=np.interp(radii,[.073,.092,.112,.169,.196,.208,.212],
                            [.048,.061,.0687,.0698,.0632,.022,.009])
        p[:,0]=s*(c+np.where(d<-.05,d,face))
        return p
    def throat(p):
        recenter(p)
        p[:,1]=.313+.408*(p[:,1]-.392)
        return p
    def vanes(p):
        recenter(p)
        p[:,0]=s*(.612+(np.abs(p[:,0])-.612)*.4)
        return p
    def carbon(item):
        # 隐藏的原车风道贴图面积不足。按面投影到主方向，并交错铺设斜纹。
        m=item.data
        layer=m.uv_layers.active
        for face in m.polygons:
            axis=max(range(3),key=lambda i:abs(face.normal[i]))
            u,v=((1,2),(0,2),(0,1))[axis]
            for li in face.loop_indices:
                q=m.vertices[m.loops[li].vertex_index].co
                layer.uv[li].vector=(q[u]*9.16,q[v]*9.16)
    with attach('Carrier'+tag):
        wheel_id={'FL':163,'RL':166,'FR':169,'RR':172}[tag]
        original(wheel_id,'Forged rim  /  18 in '+tag,'Sealed alloy',[0],wheel,keep=True)
    with attach('Incline'+tag):
        section('11B  •  Brake shrouds    /    '+tag)
        if front:
            carbon(original(143 if s<0 else 153,'Front drum  /  carbon '+tag,'Dry carbon',[0],drum,keep=True))
        else:
            i=150 if s<0 else 160
            carbon(original(i,'Rear drum  /  carbon '+tag,'Dry carbon',[2],drum,keep=True))
        # 检修特写只移开鼓罩。内侧风道、立柱和液压管继续保留。
        section('11C  •  Brake ducts    /    '+tag)
        if front:
            i=144 if s<0 else 154
            carbon(original(i,'Cooling duct  /  front backplate '+tag,'Satin duct',[2],recenter,keep=True))
            carbon(original(i,'Cooling duct  /  inner throat '+tag,'Satin duct',[0],throat))
            carbon(original(i,'Cooling duct  /  lower vanes '+tag,'Satin duct',[1,3,4],vanes,keep=True))
            front_fairing(s,tag)
        else:
            carbon(original(i,'Cooling duct  /  rear vanes '+tag,'Twill',[0,1,3,4,5,6,7,8,9,10,11,12],recenter,keep=True))

def centre_lock(s,front,tag,at,barrel,ring):
    # 按发布照的可见轮廓拟合六方锁母和圆法兰。前轴中央带平塞，后轴为深色拱形端盖。
    d=.104 if front else .085
    barrel('Lock • seat','Anodised',[(d-.018,.018),(d+.002,.018),(d+.004,.033),(d+.003,.044),
            (d+.001,.052),(d-.004,.054),(d-.006,.056),(d-.011,.057)],steps(120,72,42))
    ring('Lock • seal','Black',d+.002,.047,.0014)
    ring('Lock • witness','Black',d+.004,.0452,.00074)
    profile=[(-.002,.043,0),(-.0007,.0441,0),(.0036,.0441,0),(.0045,.0438,0),
             (.0051,.0426,0),(.0052,.0409,.13),(.0059,.0399,.58),(.007,.0396,.94),
             (.0082,.0396,1),(.0233,.0396,1),(.0242,.0396,1),(.0253,.0389,.99),
             (.0266,.0375,.81),(.0279,.0356,.48),(.0285,.0339,.15),(.0288,.0328,0),
             (.0288,.0298,0),(.0284,.0288,0),(.0272,.0279,0),(.0262,.0276,0),
             (.012,.0276,0),(.009,.0272,0),(.006,.0264,0),(.004,.024,0)]
    def hexagon(u,v):
        delta,r0,power=profile[round(v*(len(profile)-1))]
        a=tau*u+(.145 if front else -.148)
        corner=(tau*u+pi/6)%(pi/3)-pi/6
        ratio=cos(pi/6)/cos(pi/6-hypot(corner,.011))
        r=r0*lerp(1,ratio,power)
        return at(d+delta,r,a)
    grid('Centre nut  /  hex '+tag,'Machined lock',steps(120,72,48),len(profile)-1,hexagon,
         lambda p,u,v:(2*u,v*.54),flip=s<0)
    ring('Lock • keeper','Graphite',d+.020,.0278,.00086)
    barrel('Lock • socket','Anodised',[(d+.005,.027),(d+.009,.026),(d+.011,.024),(d+.01,.021),
           (d+.007,.02),(d+.001,.019)],steps(96,64,32))
    if front:
        disk('Stub axle • blank '+tag,'Graphite',at(d+.005,0,0),.0203,n=steps(72,40,24),sign=s)
        ring('Lock • cap rim','Black',d+.006,.0186,.00135)
    else:
        oval('Stub axle • domed '+tag,'Rim bead',at(d+.003,0,0),(.015,.0205,.0205),steps(42,24,14))
    if DETAIL:
        for j in range(3):
            a=j*tau/3+(.669 if front else .376)
            rod('Lock • detent','Anodised',at(d+.003,.0404,a),at(d+.0056,.0404,a),.0015,10)

def brake_core(s,front,tag,w,at,barrel,ring):
    d=.012 if front else .013
    section('11  •  Carbon brakes    /    '+tag)
    with attach('Spin'+tag):
        for sign in (-1,1):
            u=d+sign*.009;v=d+sign*.016
            pr=[(u,.081),(v,.081),(v,.148),(v-sign*.0007,.149),(u,.149),(u,.081)]
            # 使用展开长度让盘边、散热槽内壁也有有效的 UV 面积。
            if sign<0:pr.reverse()
            track=[0.]
            for a,b in zip(pr,pr[1:]):track.append(track[-1]+dist(a,b))
            start=track[1 if sign>0 else 4]
            barrel('Rotor • friction ring','Friction carbon',pr,steps(168,96,58),
                   lambda p,u,v:(2*u,(.002+sign*(track[round(v*5)]-start))/.072))
            if DETAIL:
                for rr in (.092,.121,.14,.146):
                    ring('Rotor • swept groove','Satin',v,rr,.00018,steps(106,68,46),4)
        barrel('Rotor • bell','Graphite',[(d-.017,.029),(d+.02,.028),(d+.02,.061),(d+.017,.079),
                 (d+.014,.09),(d-.014,.09),(d-.017,.029)],steps(104,72,40))
        pts=[];faces=[]
        count=steps(108,80,42)
        for j in range(count):
            off=len(pts)
            for rr,da in ((.089,0),(.148,.125)):
                for depth,u in ((-.009,-.012),(.009,-.012),(.009,.012),(-.009,.012)):
                    pts.append(at(d+depth,rr,da+j*tau/count+u))
            for f in [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]:
                faces.append(tuple(off+k for k in f))
        mesh('Rotor • curved cooling vanes '+tag,'Brake',pts,faces,smooth=False,flip=s<0)
    with attach('Incline'+tag):
        for k in (-1,1):
            a=(pi/2 if front else -pi/2)+.14*k
            rod('Caliper • tie','Steel',at(d-.043,.166,a),at(d+.043,.166,a),.00355,12)
        ring('Bearing • seal','Black',-.048,.058,.006,80)
        rod('Bearing • spindle','Graphite',at(-w-.027,0,0),at(d,0,0),.047,steps(48,28,16))
        # 与悬架的 Hydraulic feed 共用收口位置。短软管在前轮转向时保留两个准确端点。
        direction=1 if front else -1
        feed=V((s*(.594 if front else .526),.435,-1.629 if front else 1.669))
        axis=V((s*.034,-.007,-.022)).normalized()
        # 前侧保留回弯余量，在转向极限处也不过度拉长。
        points=([feed,feed+axis*.026,(s*.6304,.43009,-1.69539),(s*.701,.475,-1.724),
                 (s*.738,.449,-1.54904)] if front else
                [feed,feed+axis*.018,(s*.555,.428,1.624),at(-w+.052,.144,-1.05),at(-.068,.166,-1.21)])
        points.append(at(d-.039,.167,direction*1.38))
        curve=path(points,8)
        # 软管不使用图像纹理，第一维 UV 同时储存通往转向节的权重，供 glTF 运行时复原 Hook。
        lo,span=(11.7,23.3) if front else (7.,15.)
        line=pipe('Caliper • brake line '+tag,'Satin',curve,.004,10,
                  uv=lambda p,u,v:(ease((u*(len(curve)-1)-lo)/span),v))
        line['A526BrakeLine']=tag
        if front:
            weights=line.vertex_groups.new(name='Chassis ferrule')
            for i in range(35):
                weights.add(list(range(10*i,10*i+10)),1-ease((i-lo)/span),'REPLACE')
            hook=line.modifiers.new('Hydraulic flex','HOOK')
            hook.object=groups['Chassis']
            hook.vertex_group=weights.name
            hook.matrix_inverse=Matrix.Translation(convert(origins['Incline'+tag]))
        with attach('Chassis'):
            rod('Feed • crimp '+tag,'Gunmetal',feed-axis*.009,feed+axis*.010,.0058,14)
            rod('Feed • union '+tag,'Ti oxide',feed-axis*.004,feed+axis*.005,.0068,6)
        m,n=map(V,(curve[-3],curve[-1]))
        rod('Caliper • ferrule','Steel',m,m.lerp(n,.76),.0058,12)
        rod('Caliper • union','Ti oxide',m.lerp(n,.74),n,.0066,6)

def corner(s,front):
    tag=('F' if front else 'R')+side(s)
    c,z,w=(FX,FZ,WIDTHS[0]) if front else (RX,RZ,WIDTHS[1])
    def at(d,r,a):return (s*(c+d),RAD+.00029+r*cos(a),z+r*sin(a))
    def barrel(name,mat,profile,n=128,uv=None):
        def coords(u,v):
            d,h=profile[round(v*(len(profile)-1))]
            return at(d,h,u*tau)
        return grid(name+' '+tag,mat,n,len(profile)-1,coords,uv,flip=s>0)
    def ring(name,mat,d,r,t,n=None,m=6):
        return barrel(name,mat,[(d+t*cos(b*tau/m),r+t*sin(b*tau/m)) for b in range(m+1)],
                      n or steps(112,72,42))
    section('10  •  Wheel assembly    /    '+tag)
    with attach('Carrier'+tag):
        racing_slick(s,front,w,tag,at,barrel)
        a,rv=dish_cover(s,front,tag,at)
        centre_lock(s,front,tag,at,barrel,ring)
        lip=w*.949
        for direction in (-1,1):
            ring('Rim • rolled edge','Rim bead',direction*(lip-.0012),.2431,.00195,steps(184,124,72),8)
            ring('Bead • seal','Rubber',direction*(lip-.001),.2491,.00116,steps(182,114,64))
        depth=.115 if front else .142
        ring('Dish • locating shoulder','Anodised',depth-.002,.2179,.0025,steps(164,108,60))
        barrel('Dish • backing','Duct',[(.101,.138),(.101,.206),(.103,.215),(depth,.219),
               (depth+.004,.221),(depth+.002,.223)],steps(120,76,44))
        # 气门位于检视孔的外下侧，前后阀帽的反射强度不同。
        a-=.036 if front else .027
        rv+=.0068
        rod('Valve • grommet','Black',at(.101,rv+.003,a),at(depth-.003,rv,a),.0085,18)
        rod('Valve • stem','Steel',at(depth-.008,rv,a),at(depth+.002,rv,a),.005,12)
        rod('Valve • cap','Steel' if front else 'Graphite',at(depth+.002,rv,a),at(depth+.007,rv,a),.0056,6)
        rod('Valve • recess','Duct',at(depth+.007,rv,a),at(depth+.0073,rv,a),.0024,6)
        if front and DETAIL:
            # 用前轮边缘的极坐标展开校正卡扣。每个小孔两侧的扣脚相隔约 20 度。
            for j in range(7):
                t=DISH_PLANS[True][1]+tau*j/7
                for da in (-.1745,.1745):
                    ang=t+da
                    block('Dish • edge clip','Anodised',at(depth+.006,.22,ang),
                          (.012,.017,.0074),.0019,Matrix.Rotation(ang,3,'X'))
                if j in (1,2):
                    rod('Dish • stud seat','Black',at(depth+.0001,.219,t),at(depth+.007,.219,t),.0073,20)
                    oval('Dish • stud','Steel',at(depth+.007,.219,t),(.0041,.0061,.0061),steps(18,12,8))
                    rod('Dish • recess','Duct',at(depth+.01,.219,t),at(depth+.0113,.219,t),.00245,6)
    base_hardware(s,front,tag)
    brake_core(s,front,tag,w,at,barrel,ring)

for side_sign in sides:
    for front_axle in (True,False):
        corner(side_sign,front_axle)
