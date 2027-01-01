"""2026-12-26 · Codex。按原件中可量取的几何拆分机舱。内部件用作检修示意。"""
section('17  •  Powertrain')
def engine_group(key,p,parent_name='Powertrain'):
    c=(p[0]*.001,p[1]*.001+LIFT,p[2]*.001)
    node=group(key,c,parent_name)
    node['evidence']='Component layout from the source asset • illustrative'
    return node

# 区分几何父层和摄影机，避免 Blender 自动加序号。
engine_group('Powertrain',(0,427,695),'Chassis')
engine_group('Combustion',(0,427,682))
engine_group('Intake',(0,637,609))
centre_cooler=engine_group('CoolerCentre',(0,773,861))
centre_cooler['evidence']='AS-web / N. Carpentiers + Giorgio Piola, 2026; dimensions and connections illustrative'
centre_cooler['source_parts']='12.015, 12.239-245, 12.294-295'
engine_group('GearCase',(0,345,1091))
engine_group('Turbine',(0,397,928))
engine_group('Tailpipe',(0,429,914),'Turbine')
for sign in sides:
    key=side(sign)
    engine_group('Cooler'+key,(sign*476,439,35))
    engine_group('Manifold'+key,(sign*197,354,675),'Combustion')
    engine_group('Ignition'+key,(sign*221,470,674),'Combustion')
material('Cast and plated','FFFFFF',.7,.395,'Casting')
material('Inconel • primaries','FFFFFF',.79,.358,'Primaries',0.,'Primaries',.67)
material('Heat exchanger','FFFFFF',.74,.493,'Louvres',0.,'Louvres',.728)
material('End tank','6e7375',.76,.318)
material('Cooler • alloy','8a8e8e',.812,.409)
material('Coupler','26222a',.06,.713)
material('Heat shield','9d8b7c',.749,.421)
material('Gas seal','56504d',.748,.363)
material('Soot','1a171a',.284,.693)
material('Heat • transition','FFFFFF',.794,.352,'Secondary',0.,'Secondary',.52)

PRIMARY_IDS={13:1,14:1,18:2,19:2,23:3,27:3}
COOLER_VANES=(295,294,245,244,243,242,241,240,239)

def cooling_panels(j,ids):
    # 12.015 的斜芯、出口护边和进气道共用顶点。按原件右半面序分组，左半按重心镜像核对。
    # 两侧 12.010/011 的管座、金属上沿和碳布扩散风道同样接成一片。保留原始面序及所有角点。
    d=original(12)
    half=70 if j==15 else 0
    ref=np.flatnonzero(d['index']==(15 if j==15 else 11))[half:]
    assert len(ref)==(70 if j==15 else 223)
    def centres(keys):
        p=d['pos'][d['tri'][keys]].astype(float).mean(1)
        p[:,0]=np.abs(p[:,0])
        return p
    distances=np.linalg.norm(centres(ids)[:,None,:]-centres(ref)[None,:,:],axis=2)
    assert distances.min(1).max()<.000001
    idx=distances.argmin(1)+half
    zones=np.full(len(ids),'',dtype='U54')
    if j==15:
        zones[np.isin(idx,[96,97,98,99,104,105])]='Overhead • cooler matrix'
        zones[np.isin(idx,np.r_[106:120,130:134])]='Overhead • exit fences'
        zones[np.isin(idx,[87,94,95,122,128])]='Overhead • header cap'
        assert np.count_nonzero(zones=='Overhead • cooler matrix')==12
    else:
        duct=np.r_[3,14:38,89:98,186,200,203:223]
        zones[np.isin(idx,duct)]='Radiator • lower shroud'
        assert np.count_nonzero(zones)==len(duct)
        # 外侧壁沿上、下压边连成整片。避免把跨接两端的三角线误作金属和碳布的接缝。
        zones[np.isin(idx,np.r_[0,1,8,9:13,76,187:191,199,201,202])]='Radiator • side tank'
        zones[np.isin(idx,np.r_[166:176])]='Coolant • return seat'
    return zones

def cooler_crossing(triangles,axis,point):
    # 沿指定轴射至三角面，选择位于该侧的首个壁面。此处全程使用含车高的米制坐标。
    plane=[i for i in range(3) if i!=axis]
    tri=triangles[:,:,plane]
    e=tri[:,1:]-tri[:,:1]
    valid=np.abs(np.linalg.det(e))>1.e-12
    uv=np.einsum('ij,ijk->ik',point[plane]-tri[valid,0],np.linalg.inv(e[valid]))
    w=np.c_[1-uv.sum(1),uv]
    hit=(w*triangles[valid,:,axis]).sum(1)[w.min(1)>-1.e-6]
    if axis==0:
        hit=hit[np.sign(point[0])*hit>0]
    return float(hit[np.abs(hit).argmin()]) if hit.size else None

def fit_cooler_vanes(d,pos,normals):
    # 原件最后一片的前缘压入芯面，另外几片悬在两道薄壁之间。保留前后缘与纵向站位。
    # 两侧端头按实际护边内壁落座，前缘给下蒙皮留厚度。只补偿发生形变的法线增量。
    idx=d['index']
    base=np.flatnonzero(idx==15)
    zones=cooling_panels(15,base)
    def surface(name):
        return pos[d['tri'][base[zones==name]]].astype(float)
    core=surface('Overhead • cooler matrix')
    fence=surface('Overhead • exit fences')
    for j in COOLER_VANES:
        ids=d['tri'][idx==j]
        vertices=np.unique(ids)
        original_face=pos[ids].astype(float)
        # 左右外侧两端在每片的前、后缘各取一列，与中间折线列分开。
        outer=np.unique(np.abs(pos[vertices,0]).round(5))[-2]-.00001
        for v in vertices:
            p=pos[v].astype(float)
            # 纵向中缝的两半互相越界约 2.29 微米，统一到对称面，保留各自图集与分裂法线。
            if abs(p[0])<.000005:p[0]=0.
            y=cooler_crossing(core,1,p)
            if y is not None:
                p[1]=max(p[1],y+.00245)
            if abs(p[0])>=outer:
                x=cooler_crossing(fence,0,p)
                assert x is not None and abs(x-p[0])<.0035,(j,p,x)
                p[0]=x
            pos[v]=p
        def averages(tris):
            f=np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0])
            a=np.zeros((len(vertices),3))
            for column in ids.T:np.add.at(a,np.searchsorted(vertices,column),f)
            return a/np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1.e-12)
        n=normals[vertices]+averages(pos[ids].astype(float))-averages(original_face)
        normals[vertices]=n/np.linalg.norm(n,axis=1,keepdims=True)

def engine_identity(j,lo,hi,t,label=''):
    x,y,z=lo
    X,Y,Z=hi
    cast='Cast and plated'
    def item(label,owner='Combustion',mat=cast):
        return 17,label,owner,mat
    if j==3:return 7,'Cell • monocoque and roll structure','Chassis','Woven'
    if j==247:return 7,'Cell • lower airbox stay','Chassis','Woven'
    if j==304:return 7,'Nose • bulkhead','Chassis','Liner'
    if j==86:return 15,'Tub • left restraint','Chassis',names[12]
    if label=='Radiator • lower shroud':return item(label+' '+t,'Cooler'+t,'Woven')
    if label=='Radiator • side tank':return item(label+' '+t,'Cooler'+t,'Cooler • alloy')
    if label=='Coolant • return seat':return item(label+' '+t,'Cooler'+t,'Coupler')
    if j in (10,11):return item('Radiator • end tanks '+t,'Cooler'+t)
    if j in (257,258,278,279):
        label='Radiator • '+('inlet face ' if j in (257,278) else 'outlet face ')+t
        return item(label,'Cooler'+t,'Heat exchanger')
    if j in (121,122,123,135,136,137):return item('Radiator • clips '+t,'Cooler'+t,'End tank')
    if j in (106,115):return item('Coolant • lower tube '+t,'Cooler'+t,'Steel braid')
    if j in (50,51):return item('Transmission • fairing '+t,'GearCase','Woven')
    if j in (46,48):return item('Manifold • collector '+t,'Manifold'+t,'Heat shield')
    if j in (109,113):return item('Manifold • coupling '+t,'Manifold'+t,'Gas seal')
    if j in (87,88,89,96,97,98):
        no=(1 if z<.60 else 2 if z<.72 else 3)
        return item('Ignition • pack '+t+str(no),'Ignition'+t)
    if j in (99,100,104,105):return item('Ignition • keeper '+t,'Ignition'+t)
    if j==2:return item('V6 • block and covers')
    if j in (44,45):return item('V6 • lower bank '+t)
    if j==12:return item('Turbine • casing','Turbine')
    if j==15:
        if label=='Overhead • cooler matrix':return item(label,'CoolerCentre','Heat exchanger')
        if label=='Overhead • header cap':return item(label,'CoolerCentre','Woven')
        if label=='Overhead • exit fences':return item(label,'CoolerCentre','Resin')
        return item('Intake • duct and overhead cooler','Intake','Woven')
    if j==71:return item('Intake • inner throat','Intake','Woven')
    if j in (64,84,85):return item('Intake • forwards manifold','Intake')
    if j in (20,22):return item('Intake • upper clamp' if j==22 else 'Intake • upper plenum','Intake')
    if j in (24,26,32,33,34,35,38,39,41,42,66,68,69,73,78,79):
        return item('V6 • upper pipes '+t+' '+str(j))
    if j in COOLER_VANES:return item('Intake • cooler fins','CoolerCentre','Woven')
    if j in (140,141):return item('Intake • plenum cover '+t,'Intake','Resin')
    if j in (223,226):return item('Intake • terminal block '+t,'Intake','Panel')
    if j in (303,305):return item('Intake • support pad '+t,'Intake','Coupler')
    if 210<=j<=215:return item('Intake • terminal tabs '+t,'Intake','Steel braid')
    if j in (302,306):return item('Exhaust • flange '+t,'Manifold'+t,'Gas seal')
    if Z<.16 and y>.25 and (x+X)*.5<.312 and (x+X)*.5>-.312:
        return 15,'Cockpit • switchgear and brackets','Chassis',names[12]
    if abs(x+X)>.488 and Z<.542:
        return item('Cooling • fittings '+t,'Cooler'+t)
    if y>.6:return item('Intake • duct fittings','Intake')
    if z>.83:return item('Turbine • lines '+t,'Turbine')
    return item('V6 • ancillaries '+t)

def core_uv(obj):
    # 芯面原纹理分辨率约 80 × 510。保存这层 UV，另按芯面实长定义纹理坐标。
    data=obj.data
    layer=data.uv_layers[0]
    old=np.empty((len(data.loops),2),'f')
    layer.uv.foreach_get('vector',old.ravel())
    origin=origins[obj.parent.name]
    xyz=np.array([V((p.co.x,p.co.z,-p.co.y))+origin for p in data.vertices])
    u=xyz[:,0]*31.25
    pitch=(.525,.8511) if obj.parent.name=='CoolerCentre' else (.3907,.9205)
    v=(xyz[:,1]*pitch[0]-xyz[:,2]*pitch[1])*31.25
    uv=np.c_[u,v][[l.vertex_index for l in data.loops]]
    layer.uv.foreach_set('vector',np.ascontiguousarray(uv,dtype='f').ravel())
    data.uv_layers.new(name='Source UV').uv.foreach_set('vector',old.ravel())
    data.uv_layers.active_index=0
    data.uv_layers[0].active_render=True

def primary_sections(j):
    # 原网格为八边形圆环。源 UV 沿管方向单调，可直接定位中心、外径和焊缝。
    data=original(12)
    ii=np.unique(data['tri'][data['index']==j])
    uv=(1.-data['uv'][ii,1]%1.)*2048.
    xyz=data['pos'][ii].astype(float)*1000.
    sections=[];axes=[]
    for ids in np.split(np.argsort(uv),np.flatnonzero(np.diff(np.sort(uv))>7.)+1):
        ring=np.unique(xyz[ids].round(3),axis=0)
        assert ring.shape==(8,3),(j,len(ring))
        p=ring.mean(axis=0)
        r=float(np.linalg.norm(ring-p,axis=1).mean())
        sections.append((float(np.mean(uv[ids])),*p.tolist(),r))
        axes.append(V(np.linalg.svd(ring-p,full_matrices=False)[2][-1]))
    assert len(sections)==13-2*PRIMARY_IDS[j],(j,len(sections))
    for index,axis in enumerate(axes):
        a=V(sections[max(0,index-1)][1:4])
        b=V(sections[min(len(axes)-1,index+1)][1:4])
        if axis.dot(b-a)<0:axis.negate()
    return sections,axes

def make_primary(j):
    source,axes=primary_sections(j)
    label=('L' if source[0][1]<0. else 'R')
    n=24
    stations=set(x[0] for x in source)
    # 小跨度按半径自适应采样。焊趾两侧的过渡用实面起伏。
    for a,b in zip(source,source[1:]):
        count=max(2,ceil(dist(a[1:4],b[1:4])/18))
        for i in range(1,count):stations.add(lerp(a[0],b[0],i/count))
    seams=(1637.,1737.,1892.)
    for d in seams:
        for offset in (-1.62,-.733,.0,.77,1.66):
            v=d+offset
            if min(abs(v-a) for a in stations)>.43:stations.add(v)
    stations=sorted(stations)
    previous=V((0.,0.,1.))
    pts=[];faces=[];uv=[]
    for step,t in enumerate(stations):
        idx=next(i for i in range(len(source)-1) if source[i+1][0]>=t)
        left,right=source[idx:idx+2]
        a=V(left[1:4]);b=V(right[1:4])
        u=(t-left[0])/(right[0]-left[0])
        # 较紧的第二缸转弯处，直接对 XYZ 分轴插值会在靠内弧折返。
        # 使用八点拟合截面的主轴和弦长定义曲线切向与过渡平面。
        length=(b-a).length
        nor,next_nor=axes[idx:idx+2]
        tangent=length*u*(1-u)*((1-u)*nor-u*next_nor)
        c=station(*(a.lerp(b,ease(u))+tangent))
        e=nor.slerp(next_nor,u).normalized()
        r=sample(source,t)[-1]
        u=(previous-e*e.dot(previous)).normalized()
        v=e.cross(u).normalized()
        previous=u
        weld=max(exp(-((t-d)/.91)**2) for d in seams)
        for i in range(n):
            ang=tau*i/n
            radius=r+(.376+.019*cos(13*ang-.447*t))*weld
            pts.append(c+radius*.001*(cos(ang)*u+sin(ang)*v))
            if step:
                q=n*step+i
                k=n*step+(i+1)%n
                faces.append((q-n,k-n,k,q))
                lo=1-(stations[step-1]-1498)/544
                hi=1-(t-1498)/544
                uv.extend((i/n,lo,(i+1)/n,lo,(i+1)/n,hi,i/n,hi))
    with attach('Manifold'+label):
        obj=mesh('Manifold • primary '+label+str(PRIMARY_IDS[j]),'Inconel • primaries',pts,faces)
        layer=obj.data.uv_layers.new(name='UVMap')
        layer.uv.foreach_set('vector',uv)
        obj['derived_from']='12.%03d'%j
        obj['control_sections']=len(source)
        obj['weld_stations']=list(seams)
    return dict(component=j,name=obj.name,source_sections_px_mm=source,
                source_axes=[list(axis) for axis in axes],rings=len(stations),segments=n)

def blend_casting_normals(pos,normal,index):
    # 两侧盖板各有一个长三角的原法线朝向管口。用相同位置、同一盖板的内侧邻面续接它。
    vertices=np.unique(index)
    q=pos[vertices].copy()
    q[:,0]=np.abs(q[:,0])
    q[:,1]-=LIFT
    rows=np.flatnonzero((q[:,2]>.693)&(q[:,2]<.822)&(q[:,0]>.261)&
                        (q[:,0]<.273)&(q[:,1]>.404)&(q[:,1]<.434))
    for i in rows:
        v=vertices[i]
        copies=vertices[np.linalg.norm(pos[vertices]-pos[v],axis=1)<.000005]
        match=copies[(normal[copies,1]<-.1)&(np.abs(normal[copies,0])>.87)&(np.abs(normal[copies,2])<.2)]
        if len(match):normal[v]=normal[match[0]]

def radiator_straps(j,tag):
    # 逐三角与原条带相交，装配压片沿真实芯面的折线走，保留端面间隙。
    d=original(12)
    ids=d['tri'][d['index']==j]
    uv=(1-d['uv'][ids][:,:,1]%1)*2048
    p=d['pos'][ids].copy()
    p[:,:,1]+=LIFT
    pts=[];faces=[]
    rows=0
    for v in np.linspace(1554,2012,15):
        chain=[]
        for a,q in zip(uv,p):
            for h in range(3):
                u=(h+1)%3
                if min(a[h],a[u])<=v<max(a[h],a[u]):
                    t=(v-a[h])/(a[u]-a[h])
                    chain.append(V((1-t)*q[h]+t*q[u]))
        points=[]
        for c in sorted(chain,key=lambda x:x.x):
            if not points or (c-points[-1]).length>1.e-5:points.append(c)
        if len(points)<2:continue
        rows+=1
        for idx,pt in enumerate(points):
            axis=(points[min(idx+1,len(points)-1)]-points[max(idx-1,0)]).normalized()
            cross=axis.cross(V((0,.924,.382))).normalized()
            normal=cross.cross(axis)
            for i,(s,h) in enumerate([(-1.83,-.57),(-1.68,1.21),(-1.28,1.59),(1.28,1.59),(1.68,1.21),(1.83,-.57)]):
                k=len(pts)
                pts.append(pt+.001*(s*cross+h*normal))
                if idx and i:faces.append((k-7,k-1,k,k-6))
    with attach('Cooler'+tag):
        obj=mesh('Radiator • transverse ties '+tag,'End tank',pts,faces)
        obj['rows']=rows
    return rows

def dress_engine():
    section('17B  •  Exhaust primaries')
    pipes=[make_primary(j) for j in PRIMARY_IDS]
    section('17C  •  Cooling')
    ties=[radiator_straps(i,t) for i,t in ((258,'L'),(279,'R'))]
    part('plumbing.py')
    part('cooling.py')
    report=dict(ties=ties,primaries=pipes,cooling=cooling_detail())
    (ROOT/'checks/powertrain.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    print('Power unit •',len(pipes),'primary pipes • cooling ties',ties,flush=True)
