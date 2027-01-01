"""2026-12-27 · Codex。按 SF26 的拆装层次制作盘、毂、轴承和固定卡钳。"""
material('CC • friction face','ffffff',.065,.465,'RotorFace',0,'RotorFace',.71)
material('CC • core','383637',.145,.588)
material('CC • pad','292829',.16,.643)
material('Stud','9c8976',.73,.321)
material('Caliper • casting','b9b4ac',.75,.292,coat=.053)
material('Caliper • billet','bcb9b3',.721,.301,coat=.037,normal='RotorBillet',micro=.79)
material('Caliper • cavity','39393b',.745,.273)
material('Hub • turned steel','767275',.872,.245)
material('Hub • molybdenum','4b4445',.778,.26)
material('Shield • spun foil','605e5c',.656,.399,coat=.081,normal='Carbon',micro=.825)


material('Brake • vent cloth','8a8784',.31,.451,normal='Carbon',micro=.64)
material('Caliper • pin finish','555961',.68,.306,coat=.093)
material('Caliper • rear anodised','404448',.72,.267,coat=.128,normal='RotorBillet',micro=.42)


def brake_fitting(name,origin,normal,radius,size,profile,metal,strips,sharp):
    # 车削件带真实凹壁、封底和倒角。内外六方均按顶点落在角点的规则分段。
    axis=V(normal).normalized()
    u=axis.orthogonal().normalized()
    v=axis.cross(u)
    ring_count=steps(size,18 if size>=24 else 12,12)
    point=V(origin)
    faces,points,labels=[],[],[]
    smooth=[]
    for j,(x,r,hexagon) in enumerate(profile):
        for k in range(ring_count):
            a=tau*k/ring_count
            ratio=cos(pi/6.)/cos(a%(pi/3)-pi/6.) if hexagon else 1.
            points.append(point+radius*(x*axis+(r*ratio)*(cos(a)*u+sin(a)*v)))
            if j:
                q,t=(j-1)*ring_count+k,(j-1)*ring_count+(k+1)%ring_count
                faces.append((q,t,t+ring_count,q+ring_count))
                labels.append(strips[j-1])
                smooth.append(not (hexagon or profile[j-1][2]))
    # 六方内壁每条边有多个共线角点。显式封成扇形，避免导出器将共线角点切出零面积三角片。
    centre=len(points)
    points.append(point+(radius*profile[-1][0])*axis)
    start=centre-ring_count
    for i in range(ring_count):
        faces.append((start+i,start+(i+1)%ring_count,centre))
        labels.append(strips[-1])
        smooth.append(False)
    cap=mesh(name,metal[0],points,faces)
    data=cap.data
    for key in metal[1:]:
        data.materials.append(mats[key])
    data.polygons.foreach_set('material_index',np.asarray(labels,dtype='i'))
    data.polygons.foreach_set('use_smooth',np.asarray(smooth,dtype=bool))
    for edge in data.edges:
        row0,row1=(k//ring_count for k in edge.vertices)
        if row0==row1 and row0 in sharp:
            edge.use_edge_sharp=True


def brake_button(name,origin,normal,radius,depth,shell='Hub • turned steel',size=18):
    profile=[(-depth/radius,1.,0),(-.082,1.,0),(-.032,.968,0),
             (0.,.898,0),(0.,.801,0),(-.037,.772,0),
             (-.037,.686,0),(-.011,.65,0),(-.011,.497,1),(-.059,.439,1),(-.18,.439,1)]
    strips=(0,0,1,0,2,2,1,1,0,2)
    sharp=(1,3,4,5,6,7,8)
    if size<24:
        # 盘帽小套筒的高光边和内孔保留，省去近轴端大锁帽才有的压边转折。
        profile=[profile[k] for k in (0,1,3,4,7,8,9,10)]
        strips=(0,1,0,2,1,0,2)
        sharp=(1,2,3,4,5)
    brake_fitting(name,origin,normal,radius,size,profile,
                  [shell,'Wheel • bright cut','Wheel • socket'],strips,sharp)


def brake_bleed(name,origin,normal):
    # 放气螺钉按外六角、锥肩、接管环和小孔建模。
    profile=[(-1.51,.82,0),(-1.38,1.,1),(-.73,1.,1),(-.65,.84,0),(-.65,.68,0),
             (-.58,.54,0),(-.41,.54,0),(-.29,.632,0),(-.21,.632,0),
             (-.043,.48,0),(0.,.412,0),(0.,.193,0),(-.046,.163,0),(-.402,.163,0)]
    brake_fitting(name,origin,normal,.00492,18,profile,
                  ['Stud','Wheel • bright cut','Wheel • socket'],
                  (0,0,1,0,1,0,1,0,1,1,0,1,2),(1,2,3,4,5,6,7,8,9,10,11,12))


def brake_track(front,radius):
    return radius-(.056 if front else .047),radius-.004


def brake_disc(sign, front, tag, at, lathe, ring, d, radius):
    # 前后盘按不同的直径制模。径向孔贯穿内外圈，盘面纹理仅表现接触痕。
    bore = .082 if front else .075
    outer = radius
    for k in (-1,1):
        a,b = d+k*.0105,d+k*.016
        edge = [(b,bore+.0006),(b-k*.00062,bore),(a,bore),(a,outer),
                (b-k*.00063,outer),(b,outer-.00064)]
        lathe('Rotor • bevels','CC • core',edge if k>0 else edge[::-1],steps(152,96,60))
        # 最外侧 4 mm 和盘帽周围没有片接触。磨合后的摩擦带浅退 0.10 mm，截面与纹理对齐。
        lo,hi=brake_track(front,outer)
        track=[(outer-.00064,0.,.008),(hi+.00042,0.,.057),(hi-.00035,.0001,.071),
               (hi-.0011,.0001,.082),(lo+.0013,.0001,.699),(lo+.00043,.0001,.711),
               (lo-.00028,0.,.724),(lo-.00116,0.,.739),(bore+.0006,0.,.992)]
        if k<0:
            track.reverse()
        face=[(b-k*depth,r) for r,depth,_ in track]
        lathe('Rotor • swept face','CC • friction face',face,steps(152,96,60),
              uv=lambda p,u,v:(u,1.-track[round(v*(len(track)-1))][2]))
    # C11.3.4 的 2.5 mm 下限仅作尺度约束，孔数、排距与倒角不是车队数据。
    # 内外圈各自按毫米求弦长，避免小半径处的孔口因扇形网格收窄。
    rows = steps(5, 3, 1)
    vents = steps(172 if front else 154, 104, 48)
    divisions = 12 if FINE else 8
    half_gap = .0105/rows
    pitch = tau/vents
    hole_radius = .001381
    pts, faces, seam = [], [], {}
    mouths = set()
    def point(p):
        key = tuple(round(v, 8) for v in p)
        if key not in seam:
            seam[key] = len(pts)
            pts.append(p)
        return seam[key]
    for j in range(vents):
        start = pitch*(.5+j)
        for row in range(rows):
            x = d-.0105+(2*row+1)*half_gap
            chain = []
            for h in range(divisions):
                phi = tau*(h+.5 if FINE else h)/divisions
                a,b = cos(phi),sin(phi)
                scale = max(abs(a),abs(b))
                px = x+half_gap*a/scale
                theta = start+.5*pitch*b/scale
                walls = []
                for r in (outer,bore):
                    angle = start+asin(hole_radius*b/r)
                    walls.append(len(pts))
                    pts.append(at(x+hole_radius*a,r,angle))
                mouths.update(walls)
                chain.append([point(at(px,outer,theta)),*walls,point(at(px,bore,theta))])
            for left,right in zip(chain,chain[1:]+chain[:1]):
                for k in range(3):
                    faces.append((left[k],left[k+1],right[k+1],right[k]))
    obj = mesh('Rotor • open galleries '+tag,'CC • core',pts,faces,smooth=True,flip=sign<0)
    # 入口边与径向孔壁分开着色，孔内沿径向连续，保留真实开口和暗边。
    for e in obj.data.edges:
        a,b = e.vertices
        if a in mouths and b in mouths and abs(a-b)>1:
            e.use_edge_sharp = True
    obj['cooling_cells'] = vents*rows
    obj['cooling_sides'] = divisions
    obj['cooling_rows'] = rows
    obj['bore_min_mm'] = 2000.*hole_radius*cos(pi/divisions)
    obj['evidence'] = 'Vent count and pitch for visualisation only. See reference/README.md.'
    obj['visual_diameter_mm'] = round(outer*2000)
    obj['visual_thickness_mm'] = 32
    # 盘帽上的驱动爪与浮动套替代原 12 面盘片。盘、轴和螺纹均随车轮滚转。
    lathe('Bell • centre hat','Hub • molybdenum',
          [(d-.015,.032),(d-.015,bore-.014),(d-.012,bore-.007),
           (d-.011,bore-.0004),(d+.011,bore-.0004),(d+.014,bore-.006),
           (d+.015,bore-.012),(d+.019,.056),(d+.019,.032),(d-.015,.032)],96)
    ring('Bell • turned land','Wheel • bright cut',d+.0188,.055,.00078,96)
    ring('Bell • retaining spring','Stud',d+.014,bore-.006,.0008,96)
    for j in range(12):
        a = (j+.5)*tau/12
        block('Bell • floating lug '+tag,'Gunmetal',at(d+.0156,bore-.0024,a),
              (.0067,.025,.0146),.00133,Matrix.Rotation(a,3,'X'))
        brake_button('Bobbin • recessed bushing '+tag,at(d+.02186,bore,a),(sign,0,0),.00542,.00312,'Stud')


def axle(sign, front, tag, at, lathe, ring, d, rotation):
    # 轮毂中心柱与端部不随拆轮离开。细螺纹只在轮圈拉出后暴露。
    x = .01832 if front else .01801
    shift = 0 if front else -.00228
    lathe('Drive • bearing seat','Hub • turned steel',
          [(d+.017,.024),(d+.017,.055),(d+.024,.054),(x-.005,.050),
           (x-.001,.045),(x,.042),(x,.033),(d+.017,.024)],96)
    for j in range(6):
        a = tau*j/6+rotation
        rod('Hub • base '+tag,'Graphite',at(d+.018,.052,a),at(x-.006,.052,a),.0066,16)
        brake_button('Hub • drive stud '+tag,at(x+.00008,.052,a),(sign,0,0),.00512,.0071,'Stud')
    lathe('Drive • splined spindle','Hub • turned steel',
          [(x-.004,.023),(x-.003,.033),(x+.0017,.0333),(x+.005,.0301),
           (x+.006,.0294),(.085+shift,.0294),(.090+shift,.0283),
           (.126+shift,.0283),(.130+shift,.0292),(.131+shift,.023),(x-.004,.023)],96)
    for j in range(16):
        a = tau*j/16+rotation
        rod('Drive • longitudinal spline '+tag,'Hub • molybdenum',
            at(x+.004,.0307,a),at(x+.037,.0298,a),.00191,7)

    def thread(u,v):
        # 旋入端与收刀端逐渐沉回轴颈，避免裸露的斜切端面。
        crest=.00072*sin(v*pi)*ease(min(u,1.-u)*56.)
        return at(.092+shift+u*.033+.00089*(2*v-1),.02824+crest,u*sign*14*tau)
    grid('Drive • helical thread '+tag,'Wheel • bright cut',steps(560,280,140),3,thread,flip=False)
    # 轴端 08.012–015 重建。按静态近照修正为一对止动片、四个端面紧固点与中央顶点。
    # 原件轴端对子午线离散取样。以偶次项拟合连续轮廓，保持外包半径、前后端和锁母间隙。
    radius=.02882
    end=acos(.00185/radius)
    def tip(t):
        st,ct=sin(t),cos(t)
        q=ct*ct
        h=.038562685
        conic=1.-.14664751*q+.15485244*q*q
        d=.1302+h*st*conic
        dd=h*ct*(conic-2*st*st*(-.14664751+2*.15485244*q))
        return d,radius*ct,dd,-radius*st
    n,m=steps(96,72,48),steps(24,18,12)
    stations=[(.12961,radius,.03856,0.)]+[tip(end*j/m) for j in range(m+1)]
    m=len(stations)-1
    cap=[(q+shift,r) for q,r,_,_ in stations]
    distance = [0.]
    for i,j in zip(cap,cap[1:]):
        distance.append(distance[-1]+dist(i,j))
    metal=lathe('Axle • conical silver tip','Wheel • silver centre',cap,n,
                uv=lambda p,u,v:(u,distance[round(v*m)]/distance[-1]))
    # 同一周线首尾共用精确切平面，避免展开后两端各自平均法线造成四度亮缝。
    normals=[convert(V((-sign*dr,dd*cos(tau*i/n),dd*sin(tau*i/n))).normalized())
             for _,_,dd,dr in stations for i in range(n+1)]
    metal.data.normals_split_custom_set_from_vertices(normals)
    lathe('Axle • centre punch','Hub • turned steel',
          [(.16866+shift,.00185),(.16857+shift,.00136),(.16823+shift,.00083)],36)
    disk('Axle • centre spot '+tag,'Wheel • socket',at(.16823+shift,0,0),.00083,0,n=36,sign=sign)
    ring('Axle • collar line','Wheel • socket',.1335+shift,.02839,.00042,80)
    ring('Axle • machined edge','Hub • turned steel',.1374+shift,.02828,.00035,80)
    for j in range(2):
        a = j*pi + rotation
        lip = [(.1381,.02762,.106),(.1404,.02863,.118),(.1459,.02881,.121),
               (.1507,.02811,.121),(.1559,.02667,.113),(.1571,.02458,.098),(.1575,.01851,.092)]
        n,h=steps(5,4,3),len(lip)
        pts=[at(q+shift,r,a+w*(2*i/n-1.)) for i in range(n+1) for q,r,w in lip]
        faces=[]
        for i in range(n):
            for b in range(h):
                p=i*h+b
                t=i*h+(b+1)%h
                faces.append((p,p+h,t+h,t))
        faces.extend((tuple(range(h)),tuple(range(n*h,(n+1)*h))[::-1]))
        dog=mesh('Axle • sprung dog '+tag,'Wheel • bright cut',pts,faces,smooth=False,flip=sign<0)
        dog.data.materials.append(mats['Hub • turned steel'])
        for p in dog.data.polygons[-2:]:
            p.material_index=1
        if DETAIL:
            bevel=dog.modifiers.new('Machined radius','BEVEL')
            bevel.width=.00024
            bevel.segments=2 if FINE else 1
            bevel.harden_normals=True
        path0=[tip(lerp(.21,.833,i/11)) for i in range(12)]
        for k in (-1,1):
            pipe('Axle • dog slot '+tag,'Wheel • socket',
                 [at(q+shift,r-.00005,a+k*.129) for q,r,_,_ in path0],.00041,7)
    for j in range(4):
        a = (j+.5)*pi/2 + rotation
        q,r,dd,dr=tip(acos(.01172/radius))
        axis=V((-sign*dr,dd*cos(a),dd*sin(a))).normalized()
        centre=V(at(q+shift,r,a))
        brake_button('Axle • countersunk screw '+tag,centre+.00081*axis,axis,
                     .00391,.00171,'Hub • turned steel',24)


def brake_cheek(sign,front,tag,at,d,radius,base,half,side_sign):
    # AP Racing 的 F1 样件为一体铝坯，缸体开口朝向来令片。外弧只保留轮廓和减重槽。
    low,_=brake_track(front,radius)
    def section_at(t):
        end=ease((abs(t)-.733)/.267)
        shoulder=.5-.5*cos(t*tau/.574)
        middle=1.-ease((abs(t)-.595)/.137)
        lower=low+.00555+.0104*end
        upper=radius+.01265-.00035*t*t-.00415*end
        face=.04594-.00049*t*t-.00542*end
        # 三个缸体背部按圆刀进给留出两条纵向浅槽，外弧承力梁和端部加工面保持连贯。
        back=.04398-.00111*t*t-.00502*shoulder**3.1*middle-.00316*end
        floor=.03525
        levels=[(.03031,.137),(.03031,.9),(.03071,.955),(.03162,.986),(.0332,1.),
                (face-.00296,1.),(face-.00227,.997),(face-.00039,.966),
                (face,.953),(face,.909),(face,.729),(face-.00011,.713),
                (face-.00094,.691),(face-.00153,.687),(floor+.00044,.664),
                (floor,.654),(floor,.598),(floor+.00054,.587),(back-.00085,.558),
                (back-.00019,.545),(back,.528),(back,.279),(back-.00037,.198),
                (back-.00107,.157),(back-.00284,.085),(back-.00331,.07),
                (.03437,.007),(.03348,0.),(.03174,.017),(.03076,.052)]
        cross=[]
        for x,y in levels:
            x=lerp(x,face,(1.-middle)*ease((y-.09)/.134)*(1.-ease((y-.744)/.156)))
            r=lerp(lower,upper,y)+.00483*shoulder**2.3*(1.-ease(y/.42))
            cross.append((d+side_sign*x,r))
        return cross
    width=steps(40,30,20)
    stations=[section_at(j*2/width-1.) for j in range(width+1)]
    ref=stations[width//2]
    height=len(ref)
    lengths=[0.]
    for a,b in zip(ref,ref[1:]+ref[:1]):
        lengths.append(lengths[-1]+dist(a,b))
    def surface(u,v):
        x,r=stations[round(u*width)][round(v*height)%height]
        return at(x,r,base+half*(2*u-1))
    metal='Caliper • billet' if front else 'Caliper • rear anodised'
    grid('Caliper • milled body '+tag,metal,width,height,surface,
         uv=lambda p,u,v:(u*2*half*radius/.167,lengths[round(v*height)]/.124),
         flip=sign*side_sign<0)
    for k in (-1,1):
        angle=base+k*half
        ends=[at(x,r,angle) for x,r in stations[0 if k<0 else -1]]
        mesh('Caliper • end wall '+tag,'Caliper • casting' if front else 'Caliper • pin finish',ends,[tuple(range(len(ends)))],
             smooth=False,flip=k*sign*side_sign>0)


def bridge_radius(q,crest=1.):
    land=ease((abs(q)-.66)/.34)
    return .0094+.00074*(1-q*q)-.00486*land+(.00617-.0039*land)*crest


def brake_bridges(sign,tag,at,d,radius,base,half):
    # 两根外桥和一道中肋绕过盘缘，在两侧缸体之间留下通风口。
    for j in (-1,0,1):
        a=base+j*half*.756
        span=.01091 if j else .0064
        def cross(u,v):
            q=v*2-1.
            width=span*(.89+.51*q*q)
            y=bridge_radius(q,sp(cos(tau*u),.54))
            angle=a+sp(sin(tau*u),.54)*width/(radius+y)
            return at(d+q*.03546,radius+y,angle)
        metal='Caliper • billet' if tag[0]=='F' else 'Caliper • rear anodised'
        grid('Caliper • bridge '+tag,metal,steps(16,12,8),steps(8,6,4),cross,
             uv=lambda p,u,v:(u*.375,v*.582),flip=sign<0)


def caliper(sign, front, tag, at, lathe, ring, d, radius):
    # 缸径和油路按公开实物近似，不推定 MCL40 未公开的内部尺寸。
    base = -2.53 if front else 2.54
    half = .418 if front else .455
    low,high=brake_track(front,radius)
    bore = (low+high)*.5+.0011
    for side_sign in (-1,1):
        pad = [(d+side_sign*u,r) for u,r in [
            (.01641,low),(.01641,high),(.02151,high-.00087),(.02294,high-.00253),
            (.02374,low+.0033),(.0228,low+.0018),(.01641,low)]]
        lathe('Caliper • friction pad','CC • pad',pad,24,span=(base-half+.046,base+half-.046))
        brake_cheek(sign,front,tag,at,d,radius,base,half,side_sign)
        for k in (-1,1):
            angle = base+k*half
            ends = [at(q,r,angle-k*.046) for q,r in pad[:-1]]
            mesh('Caliper • pad end '+tag,'CC • pad',ends,[tuple(range(len(ends)))],smooth=False,flip=k*sign*side_sign>0)
        for j in (-1,0,1):
            a = base+j*(half*.574)
            r=(.0139+.00042*j)*(1. if front else .88)
            for name,mat,x0,x1,k in [('Insulator','CC • pad',.02296,.02515,.942),
                                    ('Piston','Caliper • cavity',.02504,.03067,1.),
                                    ('Bore seat','Gunmetal',.02958,.03183,1.098)]:
                rod('Caliper • '+name+' '+tag,mat,at(d+side_sign*x0,bore,a),
                    at(d+side_sign*x1,bore,a),r*k,steps(18,12,10))
    brake_bridges(sign,tag,at,d,radius,base,half)
    for j in (-1,1):
        a=base+j*(half-.064)
        r=radius-.0137
        rod('Caliper • bleed boss '+tag,'Caliper • casting',at(d+.037,r,a),at(d+.0459,r,a),.0061,20)
        brake_bleed('Caliper • bleed port '+tag,at(d+.05234,r,a),(sign,0,0))
        a=base+j*(half-.033)
        block('Caliper • mounting ear '+tag,'Hub • molybdenum',at(d-.056,radius-.028,a),
              (.035,.048,.023),.0041,Matrix.Rotation(a,3,'X'))
    # 油管沿转向节引入；仅其静止一侧跟随主销，不随轮辋滚动。
    rear_x = -.172 if front else -.214
    # 两侧管端在原模型风道内，向车外收 16 毫米，留足接头和止口位置。
    entry=rear_x+.011
    rise=rear_x+.032 if front else rear_x+.039
    path0 = [at(entry,.084,base+.28),at(rise,.104,base+.32),
             at(d-.076,radius-.029,base+.27),at(d-.056,radius-.017,base+.21),
             at(d-.039,radius-.012,base+.22)]
    if front:
        front_line_anchor(tag,sign,at,base,entry,path0)
    pipe('Caliper • hydraulic line '+tag,'Steel braid',path(path0,6),.00373,10)
    for k in (0,3):
        m,n = map(V,path0[k:k+2])
        rod('Caliper • crimp '+tag,'Stud',m.lerp(n,.06),m.lerp(n,.58),.00559,10)
    lathe('Upright • bearing carrier','Graphite',[(rear_x,.031),(rear_x,.061),
          (rear_x+.009,.063),(d-.059,.054),(d-.048,.066),(d-.027,.065),
          (d-.020,.058),(d-.020,.034),(rear_x,.031)],96)
    ring('Upright • seal','Rubber',d-.022,.056,.0035,80)
    ring('Upright • bearing race','Hub • turned steel',d-.022,.050,.0034,80)


def fairing(sign, front, tag, at, lathe):
    # 保留 01 的木瓜橙环和 03 风道后壳。将外盖改为六段带边缘回折的可拆扇区。
    d = .01539 if front else .01208
    radius = .20263 if front else .199
    delta = .0278 if front else .021
    profile = [(d-.001,radius+.0006),(d+.0031,radius+.00032),
               (d+delta*.72,radius-.00664),(d+delta,radius-.01015),
               (d+delta+.0005,radius-.0124),(d+delta-.0016,radius-.01427),
               (d+delta-.0037,radius-.01284),(d+delta*.67,radius-.00858),
               (d-.001,radius-.00205),(d-.001,radius+.0006)]
    uv_dist = [0.]
    for a,b in zip(profile,profile[1:]):
        uv_dist.append(uv_dist[-1]+dist(a,b))
    for k in range(6):
        begin,end = k*tau/6+.023,(k+1)*tau/6-.023
        lathe('Shroud • open sector','Woven',profile,steps(28,18,12),
              uv=lambda p,u,v:(u*radius*(end-begin)*8.22,uv_dist[round(v*(len(profile)-1))]*8.22),
              span=(begin,end))
        for a in (begin,end):
            pipe('Shroud • edge roll '+tag,'Black',[at(x,r,a) for x,r in profile[:-1]],.00092,7,closed=True)
        for a in (begin+.032,end-.032):
            bolt(at(d+delta+.00022,radius-.01175,a),(sign,0,0),.00212,'Stud','Shroud • stud '+tag)



def front_line_anchor(tag,sign,at,base,feed_x,line):
    # 实拍无法量出供油端的孔距。利用轴承座外圆支承管接头，螺帽朝车内并避开原件风道背板。
    angle=base+.28
    centre=V(line[0])
    tangent=(V(line[1])-centre).normalized()
    axis=V((sign,0.,0.))
    def boss(label,metal,a,b,r,n=16):
        rod('Upright • '+label+' '+tag,metal,a,b,r,n)
    boss('line saddle','Gunmetal',at(feed_x,.0596,angle),at(feed_x,.0665,angle),.01055)
    boss('line neck','Hub • molybdenum',at(feed_x,.0664,angle),at(feed_x,.0764,angle),.00691)
    boss('line eye','Hub • turned steel',centre-.0065*axis,centre+.0055*axis,.01043,20)
    boss('line seal','Stud',centre-.00748*axis,centre-.00617*axis,.00871)
    brake_button('Upright • line screw '+tag,centre-.00942*axis,-axis,.00521,.00282,
                 'Caliper • casting',12)
    boss('line union','Hub • molybdenum',centre+.00331*tangent,centre+.0108*tangent,.00686,6)
    boss('line swage','Stud',centre+.0106*tangent,centre+.0121*tangent,.00632)


def seal_fairing_sweep(piece):
    # 闭合回边的纵缝和两端。UV 保留为每角独立值，防止碳纹在交界处反向拉丝。
    import bmesh
    data=piece.data
    body=bmesh.new()
    body.from_mesh(data)
    bmesh.ops.remove_doubles(body,verts=list(body.verts),dist=1.e-7)
    edges=[edge for edge in body.edges if edge.is_boundary]
    ends=bmesh.ops.holes_fill(body,edges=edges,sides=0)['faces']
    assert len(ends)==2
    tex=body.loops.layers.uv.active
    for end in ends:
        end.smooth=False
        for loop in end.loops:
            x,y,z=loop.vert.co
            loop[tex].uv=(x*10.8,hypot(y,z)*10.8)
    bmesh.ops.recalc_face_normals(body,faces=list(body.faces))
    assert all(e.is_contiguous for e in body.edges)
    body.to_mesh(data)
    body.free()
    data.update()


def front_caliper_fairing(tag,sign,at):
    # 上海站前轮近照能辨认到单独的黑色钳罩和两只风口。尺寸按现有钳体、放气嘴和轮辋实测净空拟合。
    # 毫米坐标为轴向、半径、弧长。罩体沿外侧肩部向轮心回折，内侧为跨过油管的进气端。
    base=-2.53
    def point(x,r,y):
        return at(x*.001,r*.001,base+y/190.)
    def crown(x,y):
        roll=ease((abs(y)-76.)/21.)
        wave=1.33*cos((x+49.)*.061+y*.028)*exp(-((y-34.)/49.)**2)
        return 191.37-.00056*(x+40.)**2-3.61*roll+wave-1.45*exp(-((y+16.)/18.)**2)
    def span(lo,hi,n):
        return [lerp(lo,hi,k/n) for k in range(n+1)]
    cells=steps(6,5,4)
    holes=[(-92.,-46.),(-36.,8.)]
    ribs=span(*holes[0],cells)+[-41.]+span(*holes[1],cells)
    arcs=[-98.,-96.,-91.,-80.,-68.,-52.,-35.,-17.]+span(9.,55.,cells)+[61.,68.,78.,85.,91.,95.,97.]
    inside=[(-131.,164.),(-129.,175.),(-126.,182.),(-121.,186.),(-115.,187.4),(-106.,188.)]
    outside=[(15.,187.),(21.,184.3),(25.,180.),(27.8,174.),(29.8,165.),(30.4,155.),
             (29.5,142.),(27.4,128.),(24.5,119.),(21.2,114.5),(16.,111.9),(10.,110.),(5.,108.2)]
    def section_curve(y):
        roll=ease((abs(y)-75.)/23.)
        return ([(x,r-2.*roll) for x,r in inside]+
                [(x,crown(x,y)) for x in ribs]+
                [(x-.65*roll,r+roll*(ease((155.-r)/40.)*8.-2.)) for x,r in outside])
    contour=section_curve(0)
    path_u=[0.]
    for a,b in zip(contour,contour[1:]):
        path_u.append(path_u[-1]+dist(a,b))
    verts,uv,faces=[],[],[]
    def vertex(x,r,y,u,v):
        verts.append(point(x,r,y))
        uv.append(((u*.917+v*.399)*.0123,(v*.917-u*.399)*.0123))
        return len(verts)-1
    panels={}
    for j,y in enumerate(arcs):
        row=section_curve(y)
        for i,(x,r) in enumerate(row):
            if i<len(inside)+len(ribs) and 9.<y<55. and any(a<x<b for a,b in holes):continue
            ax,ar=row[max(i-1,0)]
            bx,br=row[min(i+1,len(row)-1)]
            length=hypot(br-ar,bx-ax)
            # 1.16 mm 的折边板，内表面沿截面法线退让。
            ox,dr=(br-ar)*1.16/length,(ax-bx)*1.16/length
            panels[i,j]=(vertex(x,r,y,path_u[i],y),vertex(x+ox,r+dr,y,path_u[i]+.69,y+.81))
    nx,ny=len(contour)-1,len(arcs)-1
    for i in range(nx):
        for j in range(ny):
            quad=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            if all(idx in panels for idx in quad):
                faces.append(tuple(panels[idx][0] for idx in quad))
                faces.append(tuple(panels[idx][1] for idx in reversed(quad)))
    def close_rings(first,second):
        for k in range(len(first)):
            faces.append((first[k-1],first[k],second[k],second[k-1]))
    def outline(x,y,w,h):
        return ([(x+i,y) for i in range(w)]+[(x+w,y+i) for i in range(h)]+
                [(x+w-i,y+h) for i in range(w)]+[(x,y+h-i) for i in range(h)])
    border=[panels[idx] for idx in outline(0,0,nx,ny)]
    edge_start=len(faces)
    close_rings(*zip(*reversed(border)))
    # 风口的面环与薄板共用边界。入口圆角和出口回折都带厚度，两孔直通罩内。
    centres=[]
    for side,(lo,hi) in enumerate(holes):
        reserve=outline(len(inside)+ribs.index(lo),arcs.index(9.),cells,cells)
        ring=[panels[idx][0] for idx in reserve]
        xc,yc=.5*(lo+hi),35.-side*5.
        centres.append((xc,yc))
        for scale,depth in [(1.43,.02),(1.135,.51),(1.025,.19),(.97,-.63),(.91,-4.94),
                            (.925,-5.47),(1.02,-5.62),(1.073,-4.98),(1.13,-1.85),(1.22,-1.07),(1.44,-1.14)]:
            nxt=[]
            for i,j in reserve:
                phi=atan2((arcs[j]-32.)/23.,(contour[i][0]-xc)*2./(hi-lo))
                q=sp(sin(phi),.73)
                x=xc+scale*(sp(cos(phi),.72)*(10.7-2.4*q)+(1.-2.*side)*q*2.74)
                y=yc+scale*9.65*q
                nxt.append(vertex(x,crown(x,y)+depth,y,path_u[len(inside)]+x-ribs[0],y))
            close_rings(ring,nxt)
            ring=nxt
        close_rings(ring,[panels[idx][1] for idx in reserve])
    hood=mesh('Shroud • disc caliper duct '+tag,'Resin',verts,faces,uv,flip=sign>0)
    hood['vent_mouths']=len(centres)
    hood['mouth_centres_mm']=[q for pair in centres for q in pair]
    hood['evidence']='Shanghai 2026 • caliper fairing, two apertures. Internal dimensions are illustrative.'
    # 边缘板厚面不跨平滑，保留编织层转角的细窄高光。
    for face in hood.data.polygons[edge_start:edge_start+len(border)]:
        face.use_smooth=False
    edge_ids={idx[0]//2 for idx in border}
    for edge in hood.data.edges:
        if edge.vertices[0]%2==edge.vertices[1]%2 and max(edge.vertices)<len(panels)*2:
            a,b=(index//2 for index in edge.vertices)
            if a in edge_ids and b in edge_ids:edge.use_edge_sharp=True

    front_duct_lips(tag,sign,point,section_curve,path_u,ribs,arcs)
    front_duct_fittings(tag,sign,point,section_curve,len(inside)+len(ribs)+2)


def front_duct_lips(tag,sign,point,section_curve,path_u,ribs,arcs):
    # 钳罩两侧的封边隔开盘、钳两路气流。凹口按盘和盘帽的转动包络留空。
    for way,y in ((1,arcs[-1]),(-1,arcs[0])):
        row=section_curve(y)
        lower=[(-127.,154.),(-125.,147.),(-117.,143.),(-109.,140.),(-98.,136.),(-87.,132.)]
        recess=[(-92.,-77.,131.),(-78.,-60.,129.),(-69.,-55.,132.),(-61.,-53.8,143.),
                (-53.,-52.4,164.),(-46.,-49.2,169.8),(-41.,-42.,171.),(-36.,-35.,171.4),
                (-14.,-15.,171.4),(-6.,-8.,171.2),(1.,-4.,169.5),(8.,-2.,165.)]
        lower.extend(sample(recess,x) for x in ribs)
        lower.extend([(0.,160.),(.7,155.),(1.2,151.),(1.6,147.),(1.6,143.),(1.8,139.),
                      (2.,134.),(2.,130.),(2.1,126.5),(2.4,124.),(2.8,121.3),(3.1,118.8),(3.2,116.1)])
        trim=[(.008,-.54),(.012,.46),(.058,2.34),(.173,3.91),(.86,4.22),
              (1.,3.3),(.978,2.26),(.165,2.71),(.091,1.34),(.054,-.56)]
        pts,faces,uv=[],[],[]
        for i,(a,b) in enumerate(zip(row,lower)):
            for j,(u,w) in enumerate(trim):
                x,r=[lerp(p,q,u) for p,q in zip(a,b)]
                pts.append(point(x,r,y+w*way))
                uv.append((path_u[i]*.0108,j*.049))
            if i:
                n=len(trim)
                for j in range(n):
                    m=(i-1)*n+j
                    k=(i-1)*n+(j+1)%n
                    faces.append((m,m+n,k+n,k))
        faces.extend((tuple(range(n)),tuple(range(len(pts)-n,len(pts)))[::-1]))
        lip=mesh('Shroud • disc caliper fence '+tag,'Woven',pts,faces,uv,flip=sign*way>0)
        for f in lip.data.polygons[-2:]:
            f.use_smooth=False
            for idx in f.loop_indices:
                u,w=trim[lip.data.loops[idx].vertex_index%n]
                lip.data.uv_layers[0].uv[idx].vector=(u*.21,w*.0108)
    # 轴向进气唇沿油管上方回折，与内侧碳板相接。
    edge=[(-130.1,165.),(-133.,161.),(-134.4,153.),(-133.8,147.),
          (-131.3,142.1),(-128.,140.8),(-121.,141.1),(-119.,142.4),
          (-127.5,142.4),(-130.,143.8),(-132.5,148.),(-132.9,153.1),(-131.6,161.),(-129.5,164.9)]
    def opening(u,v):
        x,r=edge[round(v*len(edge))%len(edge)]
        return point(x,r,lerp(-98.,97.,u))
    turn=grid('Shroud • disc caliper return '+tag,'Woven',steps(22,16,12),len(edge),opening,
              uv=lambda p,u,v:(u*1.76,v*.64),flip=sign>0)
    seal_fairing_sweep(turn)
    # 两端各用两枚短隔套连接盘罩和钳罩，最低点避开旋转的盘缘。
    for a,b in ((99.65,105.7),(-111.8,-100.45)):
        for x in (-41.,-13.):
            rod('Shroud • disc ferrule mount '+tag,'Hub • molybdenum',
                point(x,174.85,a),point(x,174.85,b),.00425,12)


def front_duct_fittings(tag,sign,point,section_curve,edge):
    # 顶部两个大座带黑色凹套，壳面上的三个小沉头沿局部法线布置。
    def surface(x,y):
        r,=sample(section_curve(y)[:edge],x)
        return V(point(x,r,y))
    def tangent(x,y):
        normal=(surface(x,y+.25)-surface(x,y-.25)).cross(surface(x+.25,y)-surface(x-.25,y))
        return sign*normal.normalized()
    for x,y in ((-106.,82.),(8.,82.)):
        axis=tangent(x,y)
        where=surface(x,y)+axis*.00212
        mount=[(-.316,.936,0),(-.09,1.,0),(-.018,.936,0),(0.,.82,0),(-.016,.703,0),(-.109,.55,0)]
        brake_fitting('Shroud • disc caliper socket '+tag,where,axis,.0105,12,mount,
                      ('Wheel • socket','Gunmetal','Duct'),(0,0,1,0,2),(1,3,4))
        brake_button('Shroud • disc caliper keeper '+tag,where+axis*.00043,axis,.00472,
                     .00218,'Caliper • casting',12)
    for x,y in ((-67.,61.),(16.,26.),(-9.,-19.)):
        axis=tangent(x,y)
        brake_button('Shroud • disc caliper trim '+tag,surface(x,y)+axis*.00084,axis,
                     .00271,.00164,'Stud',12)
    for y in (-59.,62.):
        axis=V((sign,0.,0.))
        brake_button('Shroud • disc caliper screw '+tag,point(31.24,155.,y),axis,
                     .00322,.0018,'Hub • turned steel',12)
    if DETAIL:
        # 两道风口共享检修压边，压线从第二枚扣件下方转回。
        outline=[(-104.,49.),(-92.,63.),(-74.,67.),(-51.,68.5),(-27.,68.),
                 (-8.,65.),(8.,57.),(17.,42.),(20.,22.),(13.,5.),(-1.,-2.),
                 (-24.,+.9),(-47.,4.),(-75.,8.),(-94.,14.),(-105.,29.)]
        seam=path([surface(x,y) for x,y in outline[-2:]+outline+outline[:3]],steps(4,2,1))
        n=steps(4,2,1)
        pipe('Shroud • disc hatch seam '+tag,'Black',seam[2*n:-2*n-1],.00053,steps(6,4,4),closed=True)
    # 上沿编织束返回两侧压接端，穿过独立罩体之间的窄缝，避开两个钳罩通风口。
    line=[(-90.,181.7,110.),(-87.,185.2,105.),(-77.,190.8,99.),(-66.,191.8,96.4),
          (-45.,192.3,94.),(-24.,191.8,94.5),(-12.,190.7,97.),(-5.6,184.8,105.),(-6.3,177.,112.)]
    cable=[V(point(*p)) for p in line]
    pipe('Shroud • disc braid '+tag,'Carbon',path(cable,steps(4,3,2)),.00239,steps(8,6,5))
    for k,h in ((0,1),(-1,-2)):
        rod('Shroud • disc ferrule '+tag,'Hub • molybdenum',cable[k],cable[k].lerp(cable[h],.91),.00351,12)
        rod('Shroud • disc band '+tag,'Stud',cable[k].lerp(cable[h],.61),cable[k].lerp(cable[h],.78),.00372,12)


def front_disc_sleeve(tag,sign,at,lathe,d):
    # 仅向车内扩出银灰色编织肩部，保留原盘罩的内腔、两个端口和轮端压边。
    curve=[(-81.9,158.),(-82.4,161.),(-81.5,165.7),(-79.,170.9),(-78.,174.1),
           (-71.,178.4),(-62.7,180.8),(-51.2,181.9),(-49.7,181.3),(-48.8,180.86),
           (-47.4,181.59),(-45.2,182.2),(-22.,183.7),(7.,183.2),(13.8,182.),
           (17.7,179.7),(19.5,176.2),(19.9,174.6),(18.7,174.7),(18.4,175.98),
           (16.85,178.84),(13.45,180.8),(6.9,182.),(-22.,182.5),(-45.,181.),
           (-49.,179.5),(-61.7,179.63),(-70.2,177.4),(-77.3,173.1),(-77.9,170.5),
           (-80.2,165.4),(-81.2,160.9),(-80.8,158.4),(-81.9,158.)]
    profile=[(d+x*.001,r*.001) for x,r in curve]
    dist_v=[0.]
    for a,b in zip(curve,curve[1:]):dist_v.append(dist_v[-1]+dist(a,b))
    start,end=-1.962,-.087
    def bias(p,u,v):
        width=dist_v[round(v*(len(profile)-1))]*.0103
        length=u*3.49
        return .878*width-.478*length,.478*width+.878*length
    top=lathe('Shroud • disc feed','Shield • spun foil',profile,steps(51,36,24),
              uv=bias,span=(start,end))
    seal_fairing_sweep(top)
    top['evidence']='Shanghai 2026 • woven disc cover, grade and layup unspecified.'
    for a in (start,end):
        outline=[at(x,r,a) for x,r in profile[:-1]]
        pipe('Shroud • disc feed seal '+tag,'Black',outline,.00065,6,closed=True)
    # 外侧压口的沉头和沿进气肩长度分布的模压线。颜色仅按照片的明暗关系设置。
    for a in (-1.757,-1.107):
        axis=V((sign*.524,.852*cos(a),.852*sin(a))).normalized()
        centre=V(at(d+.0177,.1797,a))
        rod('Shroud • disc feed washer '+tag,'Gunmetal',centre-.00047*axis,centre+.00058*axis,.00441,16)
        brake_button('Shroud • disc feed drive '+tag,centre+.00131*axis,axis,.00296,.00157,'Stud',12)
    lathe('Shroud • disc feed seam','Hub • molybdenum',
          [(d-.04935,.18103),(d-.04886,.18126),(d-.04843,.18094)],
          steps(51,36,24),span=(start,end))

def front_disc_shield(tag,sign,at,lathe,d):
    front_caliper_fairing(tag,sign,at)
    front_disc_sleeve(tag,sign,at,lathe,d)
    # 2026 铃鹿工位影像可辨明亮的弧形盘罩和单独的卡钳位置。背面折返及紧固点按净空布置。
    # 前轮盘罩在 Camber 上，不随 Spin 旋转。首尾给钳体、油路与放气嘴留出间隙。
    profile = [(-22.,142.1),(-24.2,143.3),(-25.1,147.),(-25.1,168.9),
               (-24.3,172.6),(-21.8,174.6),(-19.2,175.1),(-8.4,175.7),
               (13.5,175.6),(19.7,174.9),(22.4,172.8),(23.6,169.7),
               (23.6,149.2),(22.9,145.7),(21.,144.2),(20.4,144.9),
               (21.9,146.4),(22.45,149.4),(22.45,169.4),(21.4,172.1),
               (19.25,173.85),(13.45,174.45),(-8.35,174.55),(-19.1,173.98),
               (-21.3,173.56),(-23.4,171.98),(-23.99,168.6),(-23.99,147.2),
               (-23.21,144.1),(-21.53,143.1),(-22.,142.1)]
    profile = [(d+dx*.001,r*.001) for dx,r in profile]
    length = [0.]
    for left,right in zip(profile,profile[1:]):
        length.append(length[-1]+dist(left,right))
    start,finish = -1.982, 3.173
    section = lathe('Shroud • disc jacket','Shield • spun foil',profile,steps(119,79,48),
                    uv=lambda p,u,v:(u*.174*(finish-start)/.138,
                                     length[round(v*(len(profile)-1))]/.138),
                    span=(start,finish))
    # 盘罩内侧为原碳导流壳上的斜向支臂让位，局部抬起回边，不动外径和间隙。
    for v in section.data.vertices:
        x,z,h=v.co
        r=hypot(z,h)
        lift=ease((.174-abs(atan2(-z,h)-1.325))/.112)*ease((.167-r)/.017)
        if abs(x)>.043 and lift:
            v.co.y*=1.+.0115*lift/r
            v.co.z*=1.+.0115*lift/r
    section.data.update()
    section['evidence']='Shanghai and Suzuka 2026 • visible arc. Dimensions, fixings and finish are illustrative.'
    section['inspection']='Remove with the other shrouds'
    for radius in (.1509,.1684):
        trim=[(d+.02345,radius-.00071),(d+.02377,radius-.00051),
              (d+.02392,radius-.00026),(d+.02392,radius+.00026),
              (d+.02377,radius+.00051),(d+.02345,radius+.00071)]
        lathe('Shroud • disc lip','Caliper • casting',trim,steps(119,79,48),
              span=(start+.005,finish-.005))
    for a in (start,finish):
        # 封住板厚的窄端，避免从下方看到无厚度的透明切口。
        pts = [at(x,r,a) for x,r in profile[:-1]]
        faces = [(j,j+1,len(pts)-j-2,len(pts)-j-1) for j in range(len(pts)//2-1)]
        mesh('Shroud • disc hem '+tag,'Hub • molybdenum',pts,faces,smooth=False,
             flip=(a==start)^(sign>0))
        pipe('Shroud • disc rolled edge '+tag,'Gunmetal',pts,.00066,8,closed=True)
    for a in (-1.66,-.51,.922,2.372,3.03):
        # 位置避开原件外环的接缝。短安装带从盘罩折边返回壳体内缘。
        hull=[(d+.0227,.156),(d+.0243,.156),(d+.0248,.163),(d+.0248,.17),
              (d+.0263,.176),(.0117,.1918),(.017,.1998),(.0156,.2002),
              (.0102,.1927),(d+.0249,.1765),(d+.0234,.17),(d+.0234,.163),
              (d+.0227,.156)]
        lathe('Shroud • disc stay','Gunmetal',hull,steps(5,4,3),span=(a-.046,a+.046))
        brake_button('Shroud • disc socket '+tag,at(d+.02626,.164,a),(sign,0,0),
                     .00368,.00182,'Caliper • casting',12)
        # 外折边扣在原外环内，单独移开外罩时，保留可见的沉孔与压边。
        direction=V((sign*.65,-.76*cos(a),-.76*sin(a))).normalized()
        foot=V(at(.01371,.19433,a))
        rod('Shroud • disc washer '+tag,'Hub • turned steel',foot-.00046*direction,
            foot+.00065*direction,.00425,20)
        brake_button('Shroud • disc outer drive '+tag,foot+.00166*direction,direction,
                     .00315,.00142,'Stud',12)


def rear_caliper_pins(sign,tag,at,d,radius):
    # 上海维修区的后视照片可见针柱从外桥和钳体边缘伸出。按当前钳体的曲面求每根的落脚点。
    base,half=2.54,.455
    feet=[]
    for side_sign in (-1,1):
        for row in range(2):
            for j in range(16):
                t=(j-7.5+(.25 if row else -.25))*.09
                a=base+half*t
                upper=radius+.01265-.00035*t*t
                feet.append((side_sign*(.03567+row*.00487),upper,a,.00665+.00112*cos(2.9*t)))
    for bridge in (-1,0,1):
        for i in range(-5,6):
            q=i*.0053/.03546
            # 落脚半径取自离散桥面。几何简化时也要跟随桥端下沉的轮廓。
            n=steps(8,6,4)
            v=.5*(q+1.)*n
            j=floor(v)
            r=radius+lerp(bridge_radius(j*2/n-1.),bridge_radius((j+1)*2/n-1.),v-j)
            feet.append((q*.03546,r,base+bridge*half*.756,.00604+.00083*(1.-q*q)))
    points,faces=[],[]
    n=steps(10,8,6)
    for x,r,a,length in feet:
        # 基部嵌入钳体，针尖有小倒角。圆周方向用真实弧长计算针脚间距。
        profile=[(-.00061,.00176),(.00029,.00176),(.00079,.00145),
                 (length-.00048,.00132),(length-.00012,.00124),(length,.001)]
        first=len(points)
        for k,(dy,width) in enumerate(profile):
            end=len(points)
            for j in range(n):
                phi=j*tau/n
                points.append(at(d+x+width*cos(phi),r+dy,a+width*sin(phi)/(r+dy)))
                if k:
                    m=end+(j+1)%n
                    faces.append((end+j-n,end+j,m,m-n))
        faces.append(tuple(range(first,first+n)))
        faces.append(tuple(range(len(points)-1,len(points)-n-1,-1)))
    obj=mesh('Caliper • pin bank '+tag,'Caliper • pin finish',points,faces,flip=sign<0)
    obj['pins']=len(feet)
    obj['source']='Shanghai 2026 • visible pin tips. Number, length and pitch illustrative.'


def rear_upright(sign,tag,at,lathe,d,radius):
    # 轴承支座与两侧钳耳由分叉的加强臂连接。垫圈、斜肋和内侧的油管端接按本模型空间布置。
    for i in (-1,1):
        a=2.54+i*.422
        axis=a+i*.263
        knots=[at(d-.131,.056,axis),at(d-.114,.0694,axis-i*.024),
               at(d-.095,.0847,a+i*.102),at(d-.0735,.097,a),at(d-.064,.113,a)]
        points=path(knots,5)
        sizes=[.01745+.0041*sin(pi*k/(len(points)-1)) for k in range(len(points))]
        pipe('Upright • diagonal rib '+tag,'Carbon',points,sizes,16,flat=.568,
             ref=(0,-sin(a),cos(a)))
        normal=(0.,cos(a),sin(a))
        rod('Upright • ear counterbore '+tag,'Forged',at(d-.058,.132,a),at(d-.058,.1355,a),.0082,24)
        brake_button('Upright • ear bolt '+tag,at(d-.058,.13618,a),normal,.00549,.00154,'Titanium',18)
        rod('Upright • ear bush '+tag,'Forged',at(d-.068,.112,a),at(d-.084,.112,a),.01104,24)
        brake_button('Upright • anchor '+tag,at(d-.087,.112,a),(-sign,0,0),
                     .00803,.0038,'Stud',18)
    lathe('Upright • journal collar','Forged',[(d-.129,.05986),(d-.1285,.06467),
          (d-.127,.06613),(d-.118,.06613),(d-.117,.06431),(d-.11695,.05995),
          (d-.129,.05986)],80)
    a=2.82
    deck=-.198
    mount=at(deck+.0001,.071,a)
    block('Upright • hose lug '+tag,'Graphite',mount,(.018,.037,.021),.004,Matrix.Rotation(a,3,'X'))
    for name,metal,u,v,r in (('Banjo','Hub • turned steel',-.013,.0001,.0093),
                             ('Copper seal','Stud',-.014,-.01275,.0081),
                             ('Stop','Gunmetal',-.0171,-.0139,.00686)):
        rod('Upright • '+name+' '+tag,metal,at(deck+u,.084,a),at(deck+v,.084,a),r,18)
    brake_button('Upright • stop bolt '+tag,at(deck-.01854,.084,a),(-sign,0,0),
                 .00594,.0023,'Titanium',12)
    # 针柱在两道钳臂表面就位，轮轴不传递到此结构。
    rear_caliper_pins(sign,tag,at,d,radius)


def rear_disc_fairing(sign,tag,at,lathe,d):
    # 盘罩的两道卷边沿端面回折，远离随轴转动的盘缘与轮辋。下方缺口为钳体留空。
    start,stop=-3.197,2.008
    radius=.149
    cells=8
    step=(stop-start)/cells
    half=radius*step*.5
    width=.0174
    profile=[(.0174,.149),(.0197,.14884),(.0225,.14802),(.02455,.14626),
             (.02561,.14415),(.02611,.1417),(.02608,.1264),(.02586,.1243),
             (.02496,.12254),(.02387,.12211),(.02326,.12257),(.02331,.12382),
             (.02417,.12572),(.02426,.1413),(.02362,.14383),(.02188,.14569),
             (.01983,.14672),(.0174,.1468)]
    segments=steps(18,14,10)
    for side_sign in (-1,1):
        rim=[(d+x*side_sign,r) for x,r in profile]
        dist_u=[0.]
        for p,q in zip(rim,rim[1:]):
            dist_u.append(dist_u[-1]+dist(p,q))
        k=steps(6,4,2)//2
        land=.0118/radius
        samples=[land*j/k for j in range(k)]+[land+(step-2*land)*j/segments for j in range(segments)]
        samples.extend(step-land+land*j/k for j in range(k))
        phi=[start+i*step+a for i in range(cells) for a in samples]+[stop]
        def edge(u,v):
            x,r=rim[round(v*(len(rim)-1))]
            return at(x,r,phi[round(u*(len(phi)-1))])
        panel=grid('Shroud • rear return '+tag,'Resin',len(phi)-1,len(rim)-1,edge,
                   uv=lambda p,u,v:(phi[round(u*(len(phi)-1))]*radius/.128,dist_u[round(v*(len(rim)-1))]/.128),
                   flip=(sign<0)^(side_sign<0))
        panel['source']='2026 Shanghai • brake fairing behind the outer drum. Dimensions illustrative.'
        for a in (start,stop):
            corners=[at(x,r,a) for x,r in rim]
            corners_inside=[(j,j+1,len(rim)-2-j,len(rim)-1-j) for j in range(len(rim)//2-1)]
            mesh('Shroud • rear turnback '+tag,'Gunmetal',corners,corners_inside,
                 flip=(a==start)^(sign*side_sign>0))
    # 在圆柱的展开面上构造圆角开孔，而后卷回圆柱。窗口唇和背衬分开成形。
    def outline(w,h,r):
        # 沿着四角的切线连续排点。外框沿角起止线的长度不会塌缩为零。
        poly=[]
        k=steps(6,4,2)
        for s in range(4):
            x=(1 if s in (0,3) else -1)*(w-r)
            z=(1 if s<2 else -1)*(h-r)
            for j in range(k+1):
                phi=(s+j/k)*pi*.5
                poly.append((x+r*cos(phi),z+r*sin(phi)))
            n=6 if s%2==0 else segments
            for j in range(1,n):
                poly.append((x*(1-2*j/n),h*copysign(1.,z)) if s%2==0 else
                            (w*copysign(1.,x),z*(1-2*j/n)))
        return poly
    def border(w,h):
        # 外框四角与相邻盖板共用几何边界。沿边等距分段。
        poly=[]
        k=steps(6,4,2)
        for s in range(4):
            sx=1 if s in (0,3) else -1
            sy=1 if s<2 else -1
            for j in range(k+1):
                u=(2*j/k-1)*(-1 if s%2 else 1)
                poly.append((sx*(w-.0093*max(0.,u)),sy*(h-.0118*max(0.,-u))))
            n=6 if s%2==0 else segments
            for j in range(1,n):
                u=1-2*j/n
                poly.append((sx*(w-.0093)*u,sy*h) if s%2==0 else (sx*w,sy*(h-.0118)*u))
        return poly
    verts,uv,quads=[],[],[]
    for index in range(cells):
        centre=start+(index+.5)*step
        # 相邻圆角窗口间保留 10 毫米肋板。凹入的浅色织物只表现透气材料的外观。
        edge=border(width,half)
        levels=[(radius,edge),
                (radius,outline(.0145,half-.0049,.00708)),
                (radius-.00021,outline(.0139,half-.00546,.00687)),
                (radius-.00082,outline(.01345,half-.00592,.00641)),
                (radius-.00179,outline(.01343,half-.00594,.00639)),
                (.1468,outline(.01386,half-.00551,.00684)),(.1468,edge)]
        n=len(edge)
        for k,(r,border_points) in enumerate(levels):
            off=len(verts)
            for j,(x,z) in enumerate(border_points):
                a=centre+z/radius
                verts.append(at(d+x,r,a))
                uv.append((x/.128,a*radius/.128))
                if k:
                    p=off+j
                    q=off+(j+1)%n
                    quads.append((p-n,q-n,q,p))
    frame=mesh('Shroud • rear window frame '+tag,'Resin',verts,quads,uv,True,sign>0)
    frame['windows']=cells
    frame['inspection']='Fixed to the upright. No measured air flow.'
    screen_profile=[(d-width,.14653),(d-.015,.14658),(d-.009,.1461),(d,.14556),
                    (d+.009,.1461),(d+.015,.14658),(d+width,.14653)]
    screen=lathe('Shroud • rear porous lining','Brake • vent cloth',screen_profile,cells*segments,
                 uv=lambda p,u,v:(u*(stop-start)*radius/.035,v*2*width/.035),span=(start,stop))
    screen['permeability']='Light woven appearance only. Internal fibres not resolved.'
    for a in (start,stop):
        end=[at(d+x,r,a) for x,r in ((-width,radius),(width,radius),(width,.1468),(-width,.1468))]
        mesh('Shroud • rear sill '+tag,'Gunmetal',end,[(0,1,2,3)],flip=(a==stop)^(sign>0))
        pipe('Shroud • rear bead '+tag,'Gunmetal',
             [at(d+side*x,r,a) for side,shape in ((-1,list(reversed(profile[:10]))),(1,profile[:10])) for x,r in shape],
             .00059,8)
    for a in (start+.035,start+2*step,start+4*step,start+6*step,stop-.035):
        brake_button('Shroud • rear retainer '+tag,at(d+.02768,.1326,a),(sign,0,0),
                     .00304,.00212,'Titanium',12)


def brake_corner(sign, front, tag, at, lathe, ring, rotation):
    d = -.0264 if front else -.0364
    radius = .167 if front else .138
    with attach('Spin'+tag):
        brake_disc(sign,front,tag,at,lathe,ring,d,radius)
        axle(sign,front,tag,at,lathe,ring,d,rotation)
    with attach('Camber'+tag):
        caliper(sign,front,tag,at,lathe,ring,d,radius)
        fairing(sign,front,tag,at,lathe)
        if front:
            front_disc_shield(tag,sign,at,lathe,d)
        else:
            rear_disc_fairing(sign,tag,at,lathe,d)
            rear_upright(sign,tag,at,lathe,d,radius)
