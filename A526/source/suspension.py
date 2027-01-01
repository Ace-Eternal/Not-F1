"""2026-12-26 · Codex。发布车横臂、立柱、转向拉杆、推拉杆、半轴与制动油管。"""
section('09B  •  Suspension   /   outboard links')
material('Upright  /  satin billet','585859',.81,.377)
material('Upright  /  pocket','2d3034',.65,.366)
material('Suspension  /  lockwire','93999c',.85,.274)
material('Suspension  /  hose','171a20',.17,.53,'Carbon',.012,'Carbon',.36)

def moving_end(tag,index,a,b):
    # GLB 以中立几何和米制端点描述前后轴。后轴仅供游戏悬架压缩补偿。
    def joint(item,release=None):
        item['A526Joint']=tag
        item['A526Anchor']=list(a)
        item['A526Pin']=list(b)
        if release:item['A526Release']=list(release)
        return item
    # 前轮转向变换绕轮心旋转。标记跟随球节中心，保持车身方向，
    # 让挂钩只传递端点的平移。沿杆长分配权重以保留内侧固定端。
    if tag[0]!='F':
        return joint
    marker=group('Travel'+tag+'_'+str(index),b,'Incline'+tag)
    lock=marker.constraints.new('COPY_ROTATION')
    lock.target=groups['Chassis']
    lock.owner_space=lock.target_space='WORLD'
    arm=b-a
    def follow(item,release=None):
        slot=item.vertex_groups.new(name='Upright travel')
        for v in item.data.vertices:
            p=point(v.co.x,v.co.z,-v.co.y)
            f=sat((p-a).dot(arm)/arm.length_squared)
            if release:
                lo,hi=release
                f*=ease((hi-abs(p.x))/(hi-lo))
            if f>0:slot.add([v.index],f,'REPLACE')
        hook=item.modifiers.new('Spherical joint travel','HOOK')
        hook.object=marker
        hook.vertex_group=slot.name
        hook.matrix_inverse=Matrix.Translation(convert(-b))
        hook.falloff_type='NONE'
        return joint(item,release)
    return follow

def suspension_cap(label,mat,loop,axis,uv=None):
    # 直接复用外圈点并连至中心，以免多边形端盖沿共线边缘产生退化三角形。
    n=len(loop)
    center=sum(loop,V())/n
    flip=(loop[1]-loop[0]).cross(center-loop[0]).dot(axis)<0
    points=loop+[center]
    faces=[(i,(i+1)%n,n) for i in range(n)]
    return mesh(label,mat,points,faces,[uv(v) for v in points] if uv else None,False,flip)

def wishbone(name,a,b,width,rise,mat='Carbon',sweep=0,skew=0,follow=None,trim=(0,0),logo=None):
    # 调整截面的扭转，保证上下控制臂、操纵杆的铺层绕过前缘。
    a=V(a);b=V(b)
    tangent=(b-a).normalized()
    z=tangent.cross(V((0,1,0))).normalized()
    if z.z<0:z=-z
    y=z.cross(tangent).normalized()
    if y.y<0:y=-y
    length=(b-a).length
    low=trim[0]/length
    high=1-trim[1]/length
    def profile(p,v):
        u=lerp(low,high,p)
        t=.5-.5*cos(tau*v)
        h=(1-.25*ease(u))*(1+.09*cos(pi*2*u))
        # 铺层在端部缩入轴套。靠近轮罩处保留与活动球头之间的退让。
        k=1-.56*ease((p-.864)/.136) if trim[1] else 1.
        k*=1-.33*ease((.091-p)/.091) if trim[0] else 1.
        return a.lerp(b,u)+z*((t-.39)*width*h*k+sweep*4*p*(1-p))+y*(sp(sin(tau*v),.89)*rise*(1-.42*t)*h+skew*(t-.4)*k)
    wrap=follow or (lambda item:item)
    n=steps(34,24,14)
    wrap(grid(name,mat,steps(30,22,14),n,profile,lambda p,u,v:(length*u*9.35,v*width*18.9),aim=z))
    for u,axis in [(0,-tangent),(1,tangent)]:
        pts=[profile(u,i/n) for i in range(n)]
        wrap(suspension_cap(name+'  /  end face',mat,pts,axis,lambda p:(p.dot(z)*8.22,p.dot(y)*8.22)))
    if logo:
        sign=1 if logo[-1]=='R' else -1
        def transfer(u,v):
            p=(.532-sign*(u-.5)*.558-low)/(high-low)
            return profile(p,acos(1-2*(.392+.237*v))/tau)+y*.00037
        wrap(stamp('Alpine',transfer,(0,1,0),32,7,logo+' wishbone'))
    return y,z
def clevis(label,p,d,r,outer=False):
    # 分离杆端轴承、止推垫片与上锁紧螺母，横臂可以围绕竖销转向。
    up=point(0,1,0)
    def at(k):return p+up*k*r
    n=steps(22,16,10)
    rod(label+'  /  eye','Anodised',at(-.68),at(.68),r,n)
    rod(label+'  /  bush','Titanium',at(-.81),at(.81),.756*r,n)
    oval(label+'  /  rose joint','Steel',p,(.66*r,.922*r,.66*r),steps(18,12,8))
    rod(label+'  /  pivot','Gunmetal',at(-1.08),at(1.17),r*.366,n)
    rod(label+'  /  lock nut','Ti oxide',at(.875),at(1.149),.592*r,6)
    bolt(at(1.17),up,r*.318,'Steel',label+'  /  top screw')
    if outer:
        rod(label+'  /  lower keeper','Gunmetal',at(-1.085),at(-.817),.704*r,n)
    rod(label+'  /  neck','Gunmetal',p+d*(r*.72),p+d*(r*1.35),r*.64,n)

def link_insert(title,a,b,start,end,follow):
    # 过渡螺纹与双锁紧环连接碳纤维翼段；短端保留收口搭接。
    d=(b-a).normalized()
    for p,n,length in ((a,d,start),(b,-d,end)):
        if length<.012:continue
        adjust=length>.031
        r=.00675 if adjust else .0084
        for text0,material0,lo,hi,scale,sides0 in [
            ('stud','Gunmetal',.005,length+.0035,1,16),
            ('shoulder','Anodised',length-.005,length+.004,1.34,18),
            ('washer','Titanium',length-.006,length-.0047,1.31,18)]:
            follow(rod(title+'  /  '+text0,material0,p+n*lo,p+n*hi,r*scale,sides0))
        if adjust:
            for t in (.0135,length-.0131):
                follow(rod(title+'  /  counter nut','Ti oxide',p+n*t,p+n*(t+.0061),r*1.42,6))
            if DETAIL:
                tip=.0202
                for k in range(min(7,max(0,int((length-.033)/.0017)))):
                    at=tip+.0017*k
                    follow(rod(title+'  /  thread crest','Steel',p+n*at,p+n*(at+.00068),1.05*r,12))

def machined_web(label,a,b,s,wa,wb,depth):
    # 加工后的腹板两面各留一条减重槽。槽底和高筋共用截面顶点，
    # 避免用悬空色片表现机械深度。
    tangent=(b-a).normalized()
    transverse=tangent.cross(point(s,0,0)).normalized()
    normal=transverse.cross(tangent).normalized()
    row=[(1,0),(1,.44),(1,.58),(1,.72),(.96,.87),(.87,.96),(.7,1),(0,1)]
    contour=row+ [(-x,y) for x,y in reversed(row[:-1])]
    contour+= [(x,-y) for x,y in reversed(contour[1:-1])]
    length=len(contour)
    contour.append(contour[0])
    sections=[0,.027,.088,.142,.181,.214,.325,.5,.675,.786,.819,.858,.912,.973,1.]
    def skin(u,v):
        x,y=contour[round(u*length)]
        t=sections[round(v*(len(sections)-1))]
        w=lerp(wa,wb,ease(t))*(1-.117*sin(pi*t)**2)
        rise=1-.14*min(1,abs(2*t-1)**5)
        relief=ease((min(t,1-t)-.133)/.079)*(1-ease((abs(y)-.417)/.183))
        return a.lerp(b,t)+normal*(x*depth*(rise-.29*relief))+transverse*(y*w)
    web=grid(label,'Upright  /  satin billet',length,len(sections)-1,skin,aim=-normal)
    web.data.materials.append(mats['Upright  /  pocket'])
    for face in web.data.polygons:
        i,j=divmod(face.index,length)
        if 5<=i<=8 and max(abs(contour[j][1]),abs(contour[j+1][1]))<.5:
            face.material_index=1
    for end in (0,1):
        loop=[skin(j/length,end) for j in range(length)]
        suspension_cap(label+'  /  end','Upright  /  satin billet',loop,tangent if end else -tangent)

def wheel_upright(s,front,tag,links):
    # 主销及轮轴的局部零点均来自 assembly.py。轴孔半径 47.5 mm，
    # 给 47 mm 的轴头留 0.5 mm 径向间隙。外侧卡钳支臂避让旋转的盘帽。
    center=origins['Incline'+tag]
    c,h,z=abs(center.x),center.y,center.z
    start=c-WIDTHS[0 if front else 1]-.027
    base=start+(.069 if front else .044)
    billet='Upright  /  satin billet'
    pocket='Upright  /  pocket'
    axis=point(s,0,0)
    def at(x,r=0,a=0):
        return point(s*x,h+r*cos(a),z+r*sin(a))
    def turn(name,material0,pr):
        grid(name+' '+tag,material0,steps(64,40,24),len(pr)-1,
             lambda u,v:at(*pr[round(v*(len(pr)-1))],u*tau),flip=s<0)
    sleeve_end=c-.058
    lo,hi=base-.018,base+.017
    turn('Hub carrier  /  journal',pocket,[
        (start+.002,.0475),(start+.002,.053),(start+.004,.0554),(lo,.0555),
        (hi,.0564),(sleeve_end-.018,.0536),(sleeve_end-.005,.0538),(sleeve_end,.052),
        (sleeve_end,.0475),(start+.002,.0475)])
    cut=.0065 if front else 0.
    turn('Hub carrier  /  radial flange',billet,[
        (lo,.05493),(lo,.0691-cut),(lo+.003,.0725-cut),(base-.009,.07386-cut),
        (base+.009,.07386-cut),(hi-.002,.0727-cut),(hi,.0705-cut),(hi,.061),
        (hi+.01,.0581),(hi+.017,.0544),(lo,.05493)])
    for station in (lo-.006,sleeve_end-.019):
        turn('Hub carrier  /  retaining ring','Ti oxide',[
            (station-.0018,.053),(station-.0017,.05595),(station-.001,.0569),
            (station+.001,.0569),(station+.0017,.05595),(station+.0017,.053)])
    for j in range(8):
        angle0=(j+.5)*tau/8
        pitch=.065-cut*.54
        rod('Hub carrier  /  spot face '+tag,'Anodised',at(hi-.0003,pitch,angle0),at(hi+.0006,pitch,angle0),.00455,16)
        bolt(at(hi+.00066,pitch,angle0),axis,.00374,'Steel','Hub carrier '+tag)
    for i,(_,p,_) in enumerate(links):
        # 推杆内耳直接落在前立柱下后叉耳上，不在主轴上方穿孔。
        if front and i==4:
            foot=links[3][1]
            for side0 in sides:
                a=p+point(0,side0*.00946,0)
                b=foot+point(-s*.012,side0*.00946,.0056)
                rod('Pushrod  /  bifurcated ear '+tag,billet,b,a,.0049,14,flat=.55)
                rod('Pushrod  /  lug '+tag,billet,a-point(0,.0021,0),a+point(0,.0021,0),.00859,18)
            continue
        name=['Top arm','Top return','Bottom arm','Bottom return','Pullrod clevis','Steering horn' if front else 'Toe arm'][i]+' '+tag
        v=point(0,p.y-h,p.z-z)
        radial=v.normalized()
        # 上支臂外移至制动软管的回弯外侧，随转向留下扫掠空间。
        upper=front and i<2
        station=.754 if upper else base
        end=at(station)+v
        if v.length>.077:
            w=.0249 if i<4 else .0195
            begin=at(.708 if upper else station)+radial*(.055 if upper else .054)
            machined_web(name,begin,end,s,w,.0157,.0104 if upper else .012)
        r=.00905 if front and i==3 else .0146
        inner=abs(p.x)+.0116
        rod(name+'  /  trunnion',billet,point(s*inner,p.y,p.z),end+axis*.0126,r,steps(36,20,12))
        rod(name+'  /  counterbore',pocket,end+axis*.01247,end+axis*.0133,r*.746,steps(24,18,12))
        bolt(end+axis*.0134,axis,.00452,'Titanium',name)
        for side0 in sides:
            q=p+point(0,side0*.00923,0)
            mount_width=.0149 if front and i==3 else .0188
            block(name+'  /  clevis ear',billet,q+axis*.0093,(.0238,.00426,mount_width),.00196)
            rod(name+'  /  ear radius',billet,q-point(0,.00216,0),q+point(0,.00216,0),mount_width*.5,18)
    # 卡钳桥的两支撑固定在转向节上，检修时不会与轮毂或通风盘一同拆下。
    direction=1 if front else -1
    for k in sides:
        m=point(s*(base+.009),h+k*.030,z+direction*.059)
        n=point(s*(c-.056),h+k*.047,z+direction*.132)
        machined_web('Caliper carrier  /  rib '+tag,m,n,s,.0198,.0132,.0121)
        on_axis=point(s*(c-.073),n.y,n.z)
        end=point(s*(c-.0289),n.y,n.z)
        rod('Caliper carrier  /  ear '+tag,billet,on_axis,end,.01365,24)
        rod('Caliper carrier  /  thrust seat '+tag,'Ti oxide',on_axis-axis*.0014,on_axis,.01006,18)
        bolt(on_axis-axis*.0015,-axis,.0062,'Titanium','Caliper mounting '+tag)

def brake_feed(s,front,tag,links):
    # 油管从上横臂背侧穿过三处固定夹。最后两点与 wheels.py 的压接头一致，
    # 前侧最后一段柔性回弯释放转向位移，使压接头中心和轴线保持固定。
    a,b,follow=links[1]
    d=(b-a).normalized()
    zv=d.cross(point(0,1,0)).normalized()
    if zv.z<0:zv=-zv
    def support(u):
        v=(.015 if front else .007)*4*u*(1-u)
        return a.lerp(b,u)+point(0,-.0193,0)+zv*(v+.004)
    release=(.465,.546) if front else (.400,.480)
    end=point(s*(.594 if front else .526),.435,-1.629 if front else 1.669)
    tangent=point(s*.034,-.007,-.022)
    if front:
        points=[point(s*.149,.523,-1.269),support(.078),support(.2),support(.42),support(.62),
                support(.722),point(s*.531,.463,-1.561),end-tangent,end]
    else:
        points=[point(s*.088,.428,1.903),support(.078),support(.2),support(.42),support(.62),
                support(.74),point(s*.441,.431,1.742),point(s*.455,.443,1.724),
                point(s*.476,.454,1.704),end-tangent,end]
    curve=path(points,7)
    curve[-2]=end-tangent.normalized()*.0059
    hose=pipe('Hydraulic feed '+tag,'Suspension  /  hose',curve,[.0041]*(len(curve)-2)+[.00422,.00452],steps(12,10,8),cap=False,
              uv=lambda p,u,v:(u*6.47,v*.415))
    hose['Coupling']=list(end)
    follow(hose,release)
    for j,u in enumerate((.2,.42,.62)):
        p=support(u)
        vec=(support(u+.002)-support(u-.002)).normalized()
        follow(rod('Hydraulic  /  saddle '+tag,'Anodised',p-vec*.0053,p+vec*.0053,.00648,14),release)
        follow(rod('Hydraulic  /  strap '+tag,'Nut',p-vec*.00164,p+vec*.00164,.00668,16),release)
        follow(rod('Hydraulic  /  tab '+tag,'Anodised',p+point(0,.0043,0),p+point(0,.0149,0),.00385,12),release)
    stem=(points[1]-points[0]).normalized()
    rod('Hydraulic  /  bulkhead union '+tag,'Gunmetal',points[0]-stem*.005,points[0]+stem*.0117,.0072,6)
    rod('Hydraulic  /  ferrule '+tag,'Ti oxide',points[0]+stem*.0117,points[0]+stem*.0174,.00556,14)

def armature(s,front):
    tag=('F' if front else 'R')+side(s)
    if front:
        anchors=[('Upper wishbone  /  leading',(.133,.495,-1.787),(.62,.497,-1.728),.093,.0132,.012),
            ('Upper wishbone  /  trailing',(.18,.557,-1.259),(.61,.494,-1.652),.075,.0124,.015),
            ('Lower wishbone  /  leading',(.143,.339,-1.799),(.617,.352,-1.77),.086,.0145,-.004),
            ('Lower wishbone  /  trailing',(.195,.336,-1.228),(.616,.35,-1.642),.088,.0148,.023),
            ('Pushrod',(.174,.579,-1.322),(.603,.356,-1.659),.032,.0103,0),
            # F1-1 正面照的六处拉杆亮边投影，横跨上、下翼段之间的狭长空间。
            ('Steering link',(.149,.3662,-1.842),(.611,.3873,-1.814),.033,.006,0)]
    else:
        anchors=[('Rear W  /  upper front',(.134,.472,1.385),(.549,.453,1.690),.092,.0144,-.012),
            ('Rear W  /  upper back',(.106,.463,1.914),(.546,.45,1.737),.078,.0121,.007),
            ('Rear W  /  lower front',(.157,.232,1.283),(.545,.230,1.627),.099,.0139,.016),
            ('Rear W  /  lower back',(.119,.223,1.878),(.548,.23,1.762),.099,.0127,-.014),
            ('Rear link  /  pullrod',(.132,.181,1.537),(.528,.463,1.72),.031,.0108,0),
            ('Toe stay',(.142,.31,1.83),(.536,.317,1.798),.036,.0091,0)]
    links=[]
    for j,(label,p,q,w,h,sweep) in enumerate(anchors):
        a=point(p[0]*s,*p[1:]);b=point(q[0]*s,*q[1:])
        # 推杆叉耳内移至轴头的内端，端面仍按原始硬点安装。
        if front and j==4:b+=point(-s*.0165,0,.0046)
        follow=moving_end(tag,j,a,b)
        links.append((a,b,follow))
        title=label+' '+tag
        if j<4:trim=(.016,.022)
        elif j==4:trim=(.04,.047 if front else .066)
        else:trim=(.081 if front else .037,.053)
        wishbone(title,a,b,w,h,'Carbon',sweep,-.004,follow,trim,tag if front and j==0 else None)
        link_insert(title,a,b,*trim,follow)
        clevis('Rod end  /  '+tag,a,(b-a).normalized(),.0121 if j<4 else .0091)
        if j<5:
            oval('Load spreader  /  '+tag,'Vernis',a,(.029,.022,w*.724),26)
        with attach('Incline'+tag):
            clevis('Upright  /  '+tag,b,(a-b).normalized(),.0102 if j!=3 else .0093,True)
    with attach('Incline'+tag):
        section('09C  •  Suspension   /   uprights and bearing carriers')
        wheel_upright(s,front,tag,links)
    section('09B  •  Suspension   /   outboard links')
    if front:
        a,b,follow=links[5]
        d=(b-a).normalized()
        for k in range(4):
            r=.0103-.00069*k
            t=.019+.00623*k
            follow(rod('Rack  /  gaiter '+tag,'Rubber',a+d*t,a+d*(t+.00476),r,16))
        follow(rod('Rack  /  titanium extension '+tag,'Ti oxide',a+d*.042,a+d*.067,.00715,18))
        # 鼻锥两侧的前置传感器壳体。
        def sensor(u,v):
            a=tau*v
            return point(s*(.186+.137*u),.466+.017*sp(sin(a),.59),-1.91+.073*sp(cos(a),.698))
        grid('Wing camera  /  housing '+tag,'Carbon',13,30,sensor,lambda p,u,v:(1.1*u,2.7*v),aim=(0,0,-1))
        oval('Wing camera  /  tip','Anodised',(s*.323,.466,-1.91),(.003,.017,.073),24)
        rod('Wing camera  /  boss','Anodised',(s*.127,.469,-1.89),(s*.197,.466,-1.91),.0169,22)
        oval('Wing camera  /  port','Vernis',(s*.293,.466,-1.982),(.017,.009,.004),20)
        for j in range(3):
            bolt((s*(.219+.03*j),.483,-1.922),(0,1,0),.0024,'Anodised','Camera anchor')
    else:
        shaft=point(s*.089,.359,1.69)
        face=point(s*.5329,RAD+.00029,RZ)
        joint=moving_end(tag,6,shaft,face)
        joint(rod('Differential  /  halfshaft','Anodised',shaft,(s*.5316,RAD+.00029,RZ),.019,28))
        wishbone('Rear  /  halfshaft fairing '+tag,(s*.125,.359,1.704),(s*.474,.359,1.710),.097,.0335,'Carbon',follow=joint,trim=(.0,.005))
        for x in (.127,.462):
            for k in range(5):
                joint(rod('Tripod  /  bellows','Rubber',(s*(x+.011*k),.359,1.7),(s*(x+.011*k+.008),.359,1.7),.0356-.0008*k,24))
        for start,end,r,mat in [(.514,.525,.0317,'Graphite'),(.525,.5315,.037,'Gunmetal'),(.5315,.5329,.041,'Steel')]:
            joint(rod('Halfshaft  /  tripod flange '+tag,mat,(s*start,RAD+.00029,RZ),(s*end,RAD+.00029,RZ),r,24))
        # 防倾杆上下端分别固定在两片横臂上，插值轴采用两臂的中线。
        sway=moving_end(tag,7,links[2][0].lerp(links[0][0],.5),links[2][1].lerp(links[0][1],.5))
        first=len(current.objects)
        a=links[2][0].lerp(links[2][1],.406)
        b=links[0][0].lerp(links[0][1],.667)
        d=(b-a).normalized()
        rod('Rear  /  antiroll drop link '+tag,'Graphite',a+d*.0195,b-d*.0195,.0062,14)
        for anchor,tangent in ((a,d),(b,-d)):
            clevis('Antiroll link  /  '+tag,anchor,tangent,.0093)
            rod('Antiroll link  /  collar '+tag,'Ti oxide',anchor+tangent*.012,anchor+tangent*.023,.0081,12)
        for part0 in list(current.objects)[first:]:
            sway(part0)
    brake_feed(s,front,tag,links)
for s in sides:
    armature(s,True)
    armature(s,False)
