"""2026-12-27 · Codex。上部换热器和侧箱冷却件。
中央芯面、九片导流片、夹具及支管端点取自原件。依据 2026 年拆罩照补可见护边、
分段水室和接头。仅画可辨的左侧管路，流向、密封尺寸和遮挡后的回路不作推断。
"""

def cooler_weave(obj,density):
    # 原图集等面积处理后，两个布纹轴仍可能相差三倍。按每个角点的原始展开缝保留同一片织物。
    # 从三角面的 UV 到实长求面积加权度量，再把两个轴一起变回毫米尺度。只对退化面用主轴投影。
    data=obj.data
    pos=np.empty((len(data.vertices),3),'f')
    data.vertices.foreach_get('co',pos.ravel())
    ix=np.empty(len(data.loops),'i')
    data.loops.foreach_get('vertex_index',ix)
    pts=pos[ix].reshape(-1,3,3).astype(float)
    layer=data.uv_layers[0]
    uv=np.empty((len(data.loops),2),'f')
    layer.uv.foreach_get('vector',uv.ravel())
    uv=uv.reshape(-1,3,2).astype(float)
    edges=pts[:,1:]-pts[:,:1]
    cross=np.cross(edges[:,0],edges[:,1])
    areas=np.linalg.norm(cross,axis=1)
    delta=uv[:,1:]-uv[:,:1]
    ok=(np.abs(np.linalg.det(delta))>1.e-12)&(areas>1.e-12)
    change=np.linalg.inv(delta[ok])@edges[ok]
    units=np.linalg.svd(change,compute_uv=False)
    regular=units[:,0]<6.*units[:,1]
    metric=change[regular]@change[regular].transpose(0,2,1)
    warp=np.linalg.cholesky(np.average(metric,axis=0,weights=areas[ok][regular]))
    coords=(uv-np.mean(uv,axis=(0,1)))@warp
    rates=np.linalg.svd(np.linalg.inv(warp)@change,compute_uv=False)
    metrics_weight=areas[ok]
    valid=(rates[:,0]<1.88)&(rates[:,1]>.54)
    ok[ok]=valid
    normal=np.abs(cross).argmax(1)
    for i in range(3):
        fallback=(~ok)&(normal==i)
        coords[fallback]=pts[fallback][:,:,[k for k in range(3) if k!=i]]
    layer.uv.foreach_set('vector',np.ascontiguousarray(coords*density,dtype='f').ravel())
    obj.data.materials[0]=mats['Duct • cured twill']
    obj['twill_repeat_per_m']=density
    return dict(name=obj.name,repeat_per_m=density,projected_triangles=int((~ok).sum()),
                projected_area_ratio=float(areas[~ok].sum()/areas.sum()),
                distortion_before=float(np.average(units[valid,0]/units[valid,1],weights=metrics_weight[valid])),
                distortion_after=float(np.average(rates[valid,0]/rates[valid,1],weights=metrics_weight[valid])))


def cooler_returns():
    # 保留原件叶片作为外蒙皮。仅在背面补厚、折边，沿左右内壁收口。
    top=bpy.data.objects['Intake • cooler fins']
    skin=top.data
    n=len(skin.vertices)
    p=np.empty((n,3),'f')
    skin.vertices.foreach_get('co',p.ravel())
    p=np.c_[p[:,0],p[:,2],-p[:,1]]+np.array(origins['CoolerCentre'])
    # 原件纵向中缝已收拢，两套角点只在新折边里共用一个索引。
    _,first,mapping=np.unique(np.round(p,6),axis=0,return_index=True,return_inverse=True)
    p=p[first]
    tri=np.array([face.vertices[:] for face in skin.polygons],dtype='i')
    tri=mapping.reshape(-1)[tri]
    ix=np.empty(len(tri),'i')
    skin.attributes['component'].data.foreach_get('value',ix)
    d=original(12)
    base=np.flatnonzero(d['index']==15)
    ids=base[cooling_panels(15,base)=='Overhead • exit fences']
    wall=d['pos'][d['tri'][ids]].astype(float)
    wall[:,:,1]+=LIFT
    pts=[];faces=[];records=[]
    for j in COOLER_VANES:
        vertices,local=np.unique(tri[ix==j],return_inverse=True)
        local=local.reshape(-1,3)
        root=p[vertices]
        # 清除中线与三角化对角线。只沿单边接触的外缘生成折边。
        outline={}
        for facet in local:
            for a,b in zip(facet,np.roll(facet,-1)):
                if (b,a) in outline:del outline[(b,a)]
                else:outline[(a,b)]=True
        assert len(outline)==len(root)
        limits=np.unique(np.abs(root[:,0]).round(5))[-2]-.00001
        lead=np.where(root[:,2]<root[:,2].mean(),-1,1)
        count=len(root)
        start=len(pts)
        pts.extend(root)
        for depth,roll in ((.28,.234),(.78,.234),(1.08,0.)):
            edge=root.copy()
            edge[:,1]-=.001*depth
            edge[:,2]+=.001*roll*lead
            for pt in edge:
                if abs(pt[0])>=limits:
                    x=cooler_crossing(wall,0,pt)
                    assert x is not None and abs(x-pt[0])<.0012
                    pt[0]=x
            first=len(pts)
            pts.extend(edge)
            for a,b in outline:
                faces.append((first-count+b,first-count+a,first+a,first+b))
        faces.extend(tuple(first+f[::-1]) for f in local)
        records.append(dict(component=int(j),first=start,vertices=count,fold_mm=1.08))
    obj=mesh('Overhead • rolled vane returns','Gunmetal',pts,faces,smooth=False)
    obj['vane_count']=len(records)
    obj['wall_mm']=1.08
    return records


# 实测原件 12.015 侧削面，坐标依次是后向里程、半宽和高度，单位毫米。
RAIL_SAMPLES=[
    (550,49.41,915.),(590,50.02,899.),(620,50.02,892.),(650,52.33,875.),
    (670,53.57,865.),(700,56.54,845.),(740,60.79,817.),(770,63.76,797.),
    (800,66.61,777.),(820,69.35,762.),(850,73.14,741.),(880,76.93,720.),
    (910,80.50,700.),(940,84.79,680.),(980,90.42,654.),(1010,94.74,634.),
    (1045,98.61,612.),(1065,99.69,602.)]
RAIL_BAYS=((587,705),(710,856),(861,1032))

def rail_basis(z,sign):
    def centre(k):
        x,y=sample(RAIL_SAMPLES,k)
        return station(sign*x,y,k)
    tangent=(centre(z+.5)-centre(z-.5)).normalized()
    radial=V((sign,.231,.013))
    radial=(radial-tangent*radial.dot(tangent)).normalized()
    up=sign*tangent.cross(radial)
    return centre(z),radial,up,tangent

def rail_section(sign,name,mat,sections,shape):
    # 截面沿斜置水室走，保留段间缝及压紧条的嵌套关系。
    pts=[];faces=[];n=len(shape)
    for a,b in sections:
        start=len(pts)
        for j,z in enumerate(np.linspace(a,b,ceil((b-a)/7.8)+1)):
            p,r,u,t=rail_basis(z,sign)
            for i,(x,y) in enumerate(shape):
                k=len(pts)
                pts.append(p+.001*(x*r+y*u))
                if j:
                    q=k+1 if i<n-1 else k-n+1
                    faces.append((k-n,q-n,q,k))
        faces.extend((tuple(reversed(range(start,start+n))),tuple(range(len(pts)-n,len(pts)))))
    obj=mesh('Overhead • '+name+' '+side(sign),mat,pts,faces,smooth=False,flip=sign<0)
    obj['sections']=len(sections)
    return obj

def cooler_flanks(sign):
    tag=side(sign)
    rail_section(sign,'bedding','Coupler',((582,1037),),
                [(-4,-19),(1.5,-19),(3.4,-17.5),(3.4,18.4),(1.5,20.2),(-4,20.2)])
    rail_section(sign,'side headers','Cooler • alloy',RAIL_BAYS,
                [(1.8,-16.8),(5.8,-16.8),(7.9,-15.8),(8.93,-13.42),(9.23,-11.71),
                 (9.71,-6.2),(9.84,.4),(9.56,6.7),(9.23,11.71),(8.93,13.42),
                 (7.9,15.8),(5.8,16.8),(1.8,16.8)])
    rail_section(sign,'upper crimp','Gunmetal',RAIL_BAYS,
                [(1.8,13.4),(8.97,13.4),(9.67,15.8),(8.92,18.55),(4.1,19.8),(2.3,18.4)])
    rail_section(sign,'folded lip','Steel braid',RAIL_BAYS,
                [(8.5,-14.9),(9.4,-14.6),(9.86,-13.5),(9.8,-12.5),(8.3,-12.3)])
    rail_section(sign,'braze line','Gland',RAIL_BAYS,
                [(9.1,-4.42),(10.07,-4.32),(10.29,-3.37),(10.14,-1.96),(9.5,-1.72)])
    fasteners=[]
    for i,z in enumerate((707.5,858.5)):
        p,r,u,t=rail_basis(z,sign)
        frame=Matrix((r,u,sign*t)).transposed()
        label=tag+str(i+1)
        block('Overhead • bridge '+label,'Carbon',p+.0107*r-.0078*u,
              (.0065,.0575,.0216),.00272,frame)
        # 带耳伸到较宽的风道肩面，后侧有压入连接。垫圈、内六角孔和压边分材质。
        pivot=p-.032*u+.0118*r
        pressure_collar('Overhead • lug '+label,'Gunmetal',pivot,r,10.84,14.36,28,1.56)
        pressure_collar('Overhead • bushing '+label,'Bronze',pivot+.007*r,r,6.96,2.61,28,.47)
        seat=pivot+.00830*r
        fasteners.append((abs(seat.x)*1000,(seat.y-LIFT)*1000,seat.z*1000,
                          abs(r.x),r.y,r.z,4.72))
        # 上沿压片固定在实际分段的位置。
        cap=p+.01404*r+.0096*u
        fasteners.append((abs(cap.x)*1000,(cap.y-LIFT)*1000,cap.z*1000,
                          abs(r.x),r.y,r.z,3.42))
    # 后端检修盖的肩部和折口，取自原件 12.015。沿左右斜面法线压入两组紧固端。
    d=original(12)
    carrier=d['pos'][d['tri'][d['index']==15]].astype(float)*1000
    for i,weights in ((94,(.135,.715,.15)),(95,(.246,.55,.204))):
        a,b,c=carrier[i]
        normal=V(np.cross(b-a,c-a)).normalized()
        seat=np.array(weights)@carrier[i]
        fasteners.append((*seat,*normal,4.04))
    if sign<0:
        # 拆罩照可分辨左侧水室中段的两只短压接件。远侧没有可核对的管路，仅保留双侧框架。
        for k,z in enumerate((752.,818.)):
            p,r,u,t=rail_basis(z,sign)
            label='L'+str(k+1)
            frame=Matrix((r,u,sign*t)).transposed()
            block('Overhead • saddle base '+label,'End tank',p+.0107*r,
                  (.0054,.029,.0188),.00213,frame)
            block('Overhead • saddle '+label,'Aluminium',p+.01491*r-.00188*u,
                  (.00693,.0325,.0128),.00293,frame)
            boss=p+.0176*r-.0064*u
            pressure_collar('Overhead • relief '+label,'Flow tube',boss,r,8.14,9.65,24,1.42)
            pressure_collar('Overhead • relief hex '+label,'Bare alloy',boss+.00585*r,r,6.88,4.8,6,.67)
            cap=boss+.0083*r
            fasteners.append((abs(cap.x)*1000,(cap.y-LIFT)*1000,cap.z*1000,
                              abs(r.x),r.y,r.z,4.25))
    surface_sockets(sign,fasteners,'Overhead • tie bolts ')

def housing_rims():
    # 进风与出风两侧均沿实际折线包边，首尾留在原来的折角位置。
    for label,material_name,half,centre,r in (
            ('header seal','Coupler',(94.63,634.85,1020.23),(0.,663.12,1047.79),2.45),
            ('discharge edge','End tank',(103.01,579.59,1097.29),(0.,609.92,1126.93),1.63)):
        x,y,z=half
        pipe('Overhead • '+label,material_name,
             [station(-x,y,z),station(*centre),station(x,y,z)],r*.001,16)


def cooler_service_lines():
    # 从照片露出的前支管、后双头，到原件 12.140、12.118、12.117 可量取的藏入点。
    # 末端止于外表交界，不给隐藏的流道指定去向。端部保留压套与六角对边。
    routes=(
        ('forward',610.,7.32,140,(0.,-.965,-.263),(
            (-96.8,836.,592.),(-123.,791.,570.),(-159.,746.,558.),
            (-171.,706.,549.),(-167.,688.,538.),(-157.,675.,531.))),
        ('aft A',930.,5.71,118,(0.,-.973,.232),(
            (-120.,633.,945.),(-122.,605.,962.),(-122.,590.,980.),(-118.,583.,995.))),
        ('aft B',969.,6.77,117,(0.,-.989,.148),(
            (-133.,607.,983.),(-146.,589.,998.),(-144.,574.,1012.),(-129.,565.,1024.))))
    report=[]
    for tag,z,r,component,direction,anchors in routes:
        p,radial,up,tangent=rail_basis(z,-1)
        axis=V((-1.,0.,0.))
        p+=.0089*radial
        name='Overhead • '+tag+' '
        elbow=V(direction).normalized()
        pressure_collar(name+'seat','End tank',p+.001*axis,axis,r+5.52,5.05)
        pressure_collar(name+'flare','Flow tube',p+.0061*axis,axis,r+3.52,7.91)
        pressure_collar(name+'hex','Bare alloy',p+.0105*axis,axis,r+5.31,6.25,6,.85)
        centre=p+.0149*axis
        turn=.0144 if tag=='forward' else .0125
        bend=[p+.0129*axis]+[centre+turn*(sin(a)*axis+(1.-cos(a))*elbow)
                              for a in np.linspace(0.,pi/2,10)]
        neck=bend[-1]
        pipe(name+'elbow','Flow tube',bend+[neck+.0132*elbow],(r+.28)*.001,24)
        pressure_collar(name+'gland','Gunmetal',neck+.005*elbow,elbow,r+1.4,4.28)
        pressure_collar(name+'swage','Aluminium',neck+.0148*elbow,elbow,r+1.64,14.3)
        pressure_collar(name+'witness','Steel',neck+.0195*elbow,elbow,r+1.94,1.61,t=.27)
        # 离开压接套时先留一直段，避免不均匀站距把内弯挤入自身。
        control=[neck+.012*elbow,neck+.026*elbow]+[station(*c) for c in anchors]
        # 两端补虚拟切点，避免端部自动重复采样导致接头内出现急弯。
        guides=[2*control[0]-control[1],*control,2*control[-1]-control[-2]]
        line=path(guides,8)[8:-8]
        hose=pipe(name+'sleeve','Carbon',line,r*.001,20)
        hose.data.materials[0]=mats['Lagging' if tag!='aft A' else 'Rubber']
        hose['envelope_target']='12.%03d'%component
        hose['section_mm']=r*2
        end=line[-1]
        approach=(end-line[-6]).normalized()
        pressure_collar(name+'boot','Coupler',end-.0066*approach,approach,r+1.32,17.75,24,1.23)
        pressure_collar(name+'band','Steel braid',end-.0117*approach,approach,r+1.78,5.32)
        pressure_collar(name+'seat lip','End tank',end-.0027*approach,approach,r+1.86,3.45)
        report.append(dict(name=hose.name,component=component,points=len(line),segments=20,
                           radius_mm=r,first_z_mm=z))
    return report

def plenum_cap(sign):
    # 12.140/141 上两个近共面的三角形决定椭圆封盖朝向与螺钉中心。
    tag=side(sign)
    d=original(12)
    ids=d['tri'][d['index']==141][[10,11]]
    pts=np.unique((d['pos'][ids].reshape(-1,3)*1000).round(3),axis=0)
    assert len(pts)==4
    a,b,c=d['pos'][ids[1]].astype(float)
    q=pts.mean(0)
    p=station(sign*q[0],q[1],q[2])
    n=V(np.cross(b-a,c-a)).normalized()
    n.x*=sign
    along=V((.017*sign,-.339,.937)).normalized()
    pipe('Intake • pad seal '+tag,'Coupler',[p+t*n for t in (-.00073,.00155)],.0201,40,1.373,along)
    pipe('Intake • cap '+tag,'Fibre hood',[p+t*n for t in (.00137,.00265,.00315)],
         [.0193,.0193,.0186],40,1.355,along)
    seat=p+.00316*n
    fasteners=[(abs(seat.x)*1000,(seat.y-LIFT)*1000,seat.z*1000,abs(n.x),n.y,n.z,5.51)]
    for offset in (-.074,.069):
        footprint=p+offset*along
        fasteners.append((abs(footprint.x)*1000,(footprint.y-LIFT)*1000,footprint.z*1000,
                          abs(n.x),n.y,n.z,3.67))
    surface_sockets(sign,fasteners,'Intake • plenum sockets ')

def intake_mount(sign):
    # 原件每侧小方座的三个凸片都保留。按其四角建立局部坐标系，补安装垫、压簧片与螺钉。
    d=original(12)
    base=d['pos'][d['tri'][d['index']==226][2:4]].astype(float)*1000
    pts=np.unique(base.reshape(-1,3),axis=0)
    assert len(pts)==4
    p=pts.mean(0)
    center=station(sign*p[0],p[1],p[2])
    outer=V(np.cross(base[0,1]-base[0,0],base[0,2]-base[0,0])).normalized()
    if outer.x<0:outer.negate()
    outer.x*=sign
    order=np.argsort(pts[:,2])
    along=V(pts[order[2:]].mean(0)-pts[order[:2]].mean(0)).normalized()
    along.x*=sign
    up=sign*along.cross(outer).normalized()
    along=sign*outer.cross(up).normalized()
    frame=Matrix((outer,up,sign*along)).transposed()
    tag=side(sign)
    block('Intake • mount pad '+tag,'Coupler',center-.01791*outer,
          (.0118,.0444,.0609),.00305,frame)
    block('Intake • mount clip '+tag,'Gunmetal',center+.00082*outer,
          (.0032,.0122,.0287),.00139,frame)
    for i in (-1,0,1):
        block('Intake • mount rib '+tag,'Panel',center+.0028*outer+.0071*i*along,
              (.00123,.00838,.00237),.00052,frame)
    seats=[]
    for sign_z in (-1,1):
        seat=center+.00005*outer+sign_z*.02054*along
        seats.append((abs(seat.x)*1000,(seat.y-LIFT)*1000,seat.z*1000,
                      abs(outer.x),outer.y,outer.z,3.73))
    surface_sockets(sign,seats,'Intake • mount sockets ')

def radiator_clips(sign):
    # 对每枚夹具取外侧近共面的两个三角形。用实测四边形局部坐标压出一道加强筋与两处头座。
    d=original(12)
    fasteners=[]
    for j in (137,136,135):
        t=d['pos'][d['tri'][d['index']==j][4:6]].astype(float)*1000
        corner=np.unique(t.reshape(-1,3),axis=0)
        assert len(corner)==4
        k=np.argsort(corner[:,1])
        up=V(corner[k[2:]].mean(0)-corner[k[:2]].mean(0)).normalized()
        a,b,c=t[0]
        n=V(np.cross(b-a,c-a)).normalized()
        assert n.x>.84
        p=corner.mean(0)
        center=station(sign*p[0],p[1],p[2])
        n.x*=sign
        up.x*=sign
        lateral=up.cross(n).normalized()
        for offset in (-.0192,.0192):
            seat=center+offset*up+.00011*n
            fasteners.append((abs(seat.x)*1000,(seat.y-LIFT)*1000,seat.z*1000,
                              abs(n.x),n.y,n.z,4.97))
        outline=[center+.00016*n+(.0047*cos(a))*lateral+(.0108*sin(a))*up
                 for a in np.linspace(0,tau,32,endpoint=False)]
        pipe('Radiator • pressed rib '+side(sign)+str(138-j),'Gunmetal',outline,.00058,
             8,ref=n,closed=True)
    surface_sockets(sign,fasteners,'Radiator • clip heads ')

def radiator_seams(sign):
    # 原件上缘折线在接头处断开。靠驾驶舱端留出薄壁罩壳间隙。
    for j,coords in enumerate((
            [(652.45,620.2,-301.8),(661.94,590.89,-232.46),(650.26,521.12,-71.44)],
            [(636.2,484.4,18.6),(593.35,435.41,140.68),(568.34,411.42,200.38),
             (550.01,406.19,227.21),(502.67,375.58,293.92)])):
        points=[station(sign*x,y,z) for x,y,z in coords]
        name=side(sign)+str(j+1)
        pipe('Radiator • pressed hem '+name,'End tank',points,.00191,14)
        pipe('Radiator • bright arris '+name,'Aluminium',
             [p+V((.00125*sign,.00111,0)) for p in points],.00053,10)
    # C 形压边下缘，取自 12.011 共享的连续折线。金属压边和下方复材壳同缝装配。
    hem=[(667.63,571.02,-331.85),(669.03,536.09,-240.02),(646.46,453.43,-34.28),
         (581.85,374.33,159.69),(447.48,290.71,349.25)]
    pipe('Radiator • lower hem '+side(sign),'Coupler',
         [station(sign*x,y,z) for x,y,z in hem],.00217,16)

def radiator_foil():
    # 侧后方金色隔热箔上的卷边。用 12.011 第 199 面内切圆限位，再镜像到照片可见的左侧。
    d=original(12)
    tri=d['pos'][d['tri'][d['index']==11][199]].astype(float)*1000
    lengths=np.linalg.norm(np.roll(tri,1,axis=0)-tri,axis=1)
    mid=np.average(tri,axis=0,weights=np.roll(lengths,1))
    normal=V(np.cross(tri[1]-tri[0],tri[2]-tri[0]))
    radius=float(normal.length/lengths.sum())
    assert 26.<radius<27.
    normal.normalize()
    normal.x*=-1
    p=station(-mid[0],mid[1],mid[2])
    u=V((0.,1.,0.)).cross(normal).normalized()
    v=normal.cross(u)
    # 外缘退入实测内切圆 2.8 毫米，给水室下沿的卷边圈留出间隙。
    # 照片只说明银色卷边内有一层较暗的金属面。保留封闭底面，不推定孔道与功能。
    for label,mat,profile in (
            ('facing','Tail gold',[(25.96,-.231),(25.7,.307),(24.4,.77),(21.4,1.39),(19.56,1.23),(18.92,-.28)]),
            ('swage','Aluminium',[(22.34,.64),(22.25,2.15),(21.78,2.91),(21.52,3.04),
                                   (19.53,3.04),(18.84,2.78),(18.55,2.14),(18.55,.72)]),
            ('inset','Bronze',[(18.69,1.46),(18.07,1.26),(17.34,.81),(16.91,.76),
                               (15.46,.91),(13.4,.78),(7.32,.67),(1.2,.61)])):
        pts=[];faces=[];segments=96
        for a,(r,h) in enumerate(profile):
            for k in range(segments):
                angle=tau*k/segments
                crease=.084*sin(17*angle+.83*a)+.061*sin(31*angle+.72*a)
                if mat=='Aluminium':crease=0.
                if mat=='Bronze':crease*=.19*r/18.69
                size=r*(radius-2.8)/25.96
                pts.append(p+.001*(size*(cos(angle)*u+sin(angle)*v)+(h+crease)*normal))
                if a:
                    ix=a*segments+k
                    nxt=a*segments+(k+1)%segments
                    faces.append((ix-segments,nxt-segments,nxt,ix))
        if mat=='Bronze':
            center=len(pts)
            pts.append(p+.00061*normal)
            for i in range(segments):
                faces.append((center,center-segments+i,center-segments+(i+1)%segments))
        mesh('Radiator • thermal '+label+' L',mat,pts,faces)


def cooling_detail():
    material('Lagging','36423f',.092,.487,None,.046,'Carbon',.428)
    material('Duct • cured twill','ffffff',.172,.399,'Carbon',.105,'Carbon',.987)
    setp('Duct • cured twill',Specular_IOR_Level=.321,Coat_Roughness=.249)
    cloth=[]
    for obj in groups['Powertrain'].children_recursive:
        if obj.get('source_index')!=12:continue
        if not obj.name.startswith(('Intake • duct and overhead','Intake • cooler fins','Intake • plenum cover',
                                    'Radiator • lower shroud','Overhead • header cap','Overhead • exit fences')):continue
        cloth.append(cooler_weave(obj,8.24 if 'fins' not in obj.name else 9.22))
    sections={}
    section('17E  •  Centre cooling')
    with attach('CoolerCentre'):
        vanes=cooler_returns()
        for sign in sides:cooler_flanks(sign)
        housing_rims()
        lines=cooler_service_lines()
    with attach('Intake'):
        for sign in sides:
            plenum_cap(sign)
            intake_mount(sign)
    section('17C  •  Cooling')
    for sign in sides:
        with attach('Cooler'+side(sign)):
            radiator_clips(sign)
            radiator_seams(sign)
            if sign<0:radiator_foil()
    for obj in groups['Powertrain'].children_recursive:
        if obj.type=='MESH' and obj.get('source_index')==12:
            parts={int(t) for t in obj['components'].split(',')}
            if parts.intersection({10,11,15,*COOLER_VANES}):
                sections[obj.name]=dict(parent=obj.parent.name,triangles=len(obj.data.polygons),
                    material=obj.active_material.name,source=sorted(parts))
    return dict(sources=sections,vanes=vanes,lines=lines,header_bays=len(RAIL_BAYS),fabric=cloth)
