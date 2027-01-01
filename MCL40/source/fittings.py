"""2026-12-26 · Codex。基于实测表面的外壳配件、尾管、检修盖和镜面封边。"""
from collections import Counter
material('Tailpipe','ffffff',.83,.339,'Tailpipe',0.,'Tailpipe',.61)
material('Fastener seat','38393a',.65,.433)
material('Machined head','b1a997',.83,.291)
material('Socket','101116',.45,.519)
material('Reflector gasket','191b1e',.27,.458)
def threaded_inserts():
    # 所有坐标均来自原装配件的实际支承面。把一个检修区的同材质环带合并，避免上千个独立绘制调用。
    section('09A  •  Captive fasteners')
    trays=defaultdict(lambda:([],[],[]))
    n=18
    for key,owner,record in mounts:
        p=V(record['center'])+V((0,LIFT,0))
        axis=V(record['normal']).normalized()
        a=axis.orthogonal().normalized()
        b=axis.cross(a)
        radius=record['radius']
        if record['base']==2 and p.z< -2.2:p.x*=.863
        zone=('Pylon' if p.z< -2.2 else 'Nose' if p.z< -1.013 else 'Rear plane' if p.z>1.727 else
              'Undertray' if p.y<.248 else 'Fairing' if p.y>.661 else 'Cowl')
        angle=int(key.split('.')[1])*1.873
        # 外座、环形阴影、倒角、内六角孔的深色孔壁与孔底。
        specs=[
            (1.,-.06,False,None),(.988,.037,False,'Fastener seat'),(.893,.083,False,'Fastener seat'),
            (.832,.065,False,'Fastener seat'),(.809,.026,False,'Socket'),(.781,.026,False,'Socket'),
            (.762,.085,False,'Machined head'),(.686,.117,False,'Machined head'),
            (.382,.117,True,'Machined head'),(.301,.084,True,'Machined head'),(.3,.012,True,'Socket')]
        previous=None
        for width,depth,hex_shape,label in specs:
            ring=[]
            for i in range(n):
                theta=tau*i/n
                r=width*radius
                if hex_shape:r*=cos(pi/6)/cos(theta%(pi/3)-pi/6)
                ring.append(p+axis*(depth*radius)+r*(a*cos(theta+angle)+b*sin(theta+angle)))
            if label:
                pts,fs,ids=trays[zone,owner,label]
                j=len(pts)
                pts.extend(previous)
                pts.extend(ring)
                fs.extend((j+i,j+(i+1)%n,j+(i+1)%n+n,j+i+n) for i in range(n))
                ids.extend([int(key[2:])]*n)
            previous=ring
        fs.append(tuple(range(j+n,j+2*n)))
        ids.append(int(key[2:]))
    for (zone,owner,label),(points,faces,ids) in trays.items():
        with attach(owner):
            obj=mesh(zone+' • '+label,label,points,faces,smooth=False)
            obj.data.attributes.new('mount_id','INT','FACE').data.foreach_set('value',ids)
            obj['fitted_heads']=len(set(ids))
    print('Fastener sets',len(mounts),'draw groups',len(trays),flush=True)

def burnt_outlet():
    section('13  •  Exhaust')
    # 外管各环的中心与椭圆半径直接来自 02.000 的 U 截面范围。
    # 管口入口保留原斜切量，与 1.79 米处卷边的圆截面准确连续。
    src=original(2)
    indices=np.unique(src['tri'][src['index']==0])
    uv=np.rint(src['uv'][indices,0]*2048).astype(int)
    measured=[]
    for tile in (30,113,186,262,287,313,454,475,518,540,554,606):
        p=src['pos'][indices[uv==tile]].astype(float)*1000
        ctr=(p.min(0)+p.max(0))*.5
        rx,ry,_=np.ptp(p,axis=0)*.5
        slope=float(np.dot(p[:,1]-ctr[1],p[:,2]-ctr[2])/np.sum((p[:,1]-ctr[1])**2))
        measured.append((float(ctr[2]),float(ctr[0]),float(ctr[1]),float(rx),float(ry),slope))
    measured[-1]=(1788.3,.205,496.43,45.5,45.5,0.)
    seams=(1195.,1365.,1571.5,1695.5)
    tracks={row[0] for row in measured}
    for a,b in zip(measured,measured[1:]):
        n=ceil((b[0]-a[0])/24.)
        for j in range(1,n):tracks.add(lerp(a[0],b[0],j/n))
    for d in seams:
        for k in (-2.,-.89,0.,.89,2.):
            if all(abs(d+k-t)>.46 for t in tracks):tracks.add(d+k)
    tracks=sorted(tracks)
    def sweep(u,v):
        a=tau*u
        z=tracks[round(v*(len(tracks)-1))]
        x,y,rx,ry,shear=sample(measured,z)
        seam=.37*max(exp(-((z-d)/1.057)**2) for d in seams)
        return station(x+(rx+seam)*cos(a),y+(ry+seam)*sin(a),z+ry*shear*sin(a))
    def swuv(p,u,v):
        z=tracks[round(v*(len(tracks)-1))]
        return u,1.-(z-902.)/900.
    tube=grid('Exhaust • annular transition','Heat • transition',56,len(tracks)-1,sweep,swuv)
    tube['derived_from']='02.000'
    tube['measured_rings']=len(measured)
    tube['source_stations_mm']=[d[0] for d in measured]
    # 截取原外管及原内孔的末截面。按外壁、卷边、焦黑的内壁构成连续开口，保留向发动机的视线。
    rings=[(1788.3,45.5,0.),(1790.26,46.31,0.),(1791.13,46.33,1.),(1829.,46.20,39.)]
    for z in (1883.26,1966.06):
        for t,step in ((-2.,0.),(-1.02,-.1),(-.83,.19),(-.39,.35),(.2,.38),(.78,.18),(1.,-.074),(1.59,0.)):
            rings.append((z+t,46.12+step,z+t-1790.26))
    rings.extend([(1986.,46.08,195.74),(1992.97,46.08,202.71),
        (1993.64,46.01,203.38),(1994.03,45.78,203.77),(1994.14,45.4,204.05),
        (1994.07,45.04,204.47),(1993.8,44.76,204.83),(1993.41,44.67,205.19),
        (1991.8,44.63,206.8),(1983.,44.54,215.6),(1960.,43.72,238.6),
        (1908.,41.77,290.6),(1875.1,40.23,323.5),(1872.6,40.03,326.),(1871.15,40.22,327.5)])
    n=112
    def point(u,v):
        z,r,d=rings[round(v*(len(rings)-1))]
        theta=tau*u
        weld=max(exp(-((d-pos)/.88)**2) for pos in (93.,175.8))
        r+=.034*sin(59.*theta-d*2.63)*weld
        t=sat((z-1790.26)/203.88)
        return station(.205*(1.-t)+r*cos(theta),496.43+1.17*t+r*sin(theta),z+.045*weld*sin(59*theta))
    def unwrap(p,u,v):
        return u,.025+rings[round(v*(len(rings)-1))][2]/360.
    obj=grid('Exhaust • rolled outlet','Tailpipe',n,len(rings)-1,point,unwrap)
    obj['diameter_mm']=92.16
    obj['exit_z_mm']=1994.14
    obj['bore_mm']=89.26

def mastercard():
    # 从两张上海实拍的轮廓坐标反解。使用实车壳同一套三角形、顶点法线和近表面间距。
    section('02B  •  Shanghai sidepods')
    survey=json.loads((ROOT/'checks/sidepod-registration.json').read_text())
    y,z,sy,sz,dydz,dzdy=survey['matrix']
    d=original(1)
    pt,all_tri=world_source(1)
    for s in sides:
        t=all_tri[d['index']==(4 if s<0 else 5)]
        xyz=pt[t]
        sel=((xyz[:,:,2].max(1)>.008)&(xyz[:,:,2].min(1)<.284)&
             (xyz[:,:,1].min(1)<.495)&(xyz[:,:,1].max(1)>.333))
        a,inv=np.unique(t[sel].ravel(),return_inverse=True)
        n=d['norm'][a]
        w=pt[a]+n*.000248
        local=np.linalg.solve([[dydz,sy],[sz,dzdy]],(pt[a,1:]-[y,z]).T).T
        uv=.5+local*[s*102./450.,-62.5/260.]
        assert (uv>0).all() and (uv<1).all(),(uv.min(0),uv.max(0))
        obj=mesh('Mastercard • Shanghai '+side(s),'ShanghaiCard',w,inv.reshape(-1,3).tolist(),uv.tolist())
        obj.data.normals_split_custom_set_from_vertices(np.c_[n[:,0],-n[:,2],n[:,1]].tolist())
        obj.visible_shadow=False
        obj['surface_id']='01.004' if s<0 else '01.005'

def mirror_seals():
    section('08B  •  Optical glass seals')
    for s in sides:
        t=side(s)
        p,tri=world_source(14,[int(s>0)])
        count=Counter(tuple(sorted((int(i),int(j)))) for a,b,c in tri for i,j in ((a,b),(b,c),(c,a)))
        border=defaultdict(list)
        for (i,j),hits in count.items():
            if hits!=1:continue
            border[i].append(j)
            border[j].append(i)
        walk=[next(iter(border))]
        while len(walk)<len(border):
            tail=[v for v in border[walk[-1]] if v not in walk]
            if not tail:raise ValueError('Mirror boundary')
            walk.append(tail[0])
        axis=V(MODEL['mirrors'][t]['normal'])
        with attach('Mirror'+t):
            pipe('Mirror • inner seal '+t,'Reflector gasket',[V(p[i])+axis*.00026 for i in walk],
                 .001047,10,ref=axis,closed=True)

def instruments():
    section('09B  •  Pitot and antenna')
    # 两根测压嘴保留原件的截面、倾角和尖端位置。管头使用带孔的回转截面。
    def nozzle(name,tip,seat,radius,bore,finish):
        z=(seat-tip).normalized()
        x=V((1,0,0))
        y=z.cross(x)
        length=(seat-tip).length
        profile=[(radius,length),(radius,.00266),(radius*.954,.00183),
                 (radius*.741,.00016),(radius*.643,0.),(bore,.000034),
                 (bore*.903,.00036),(bore*.903,min(length-.00027,.00311))]
        def shape(u,v):
            r,h=profile[round((len(profile)-1)*v)]
            return tip+z*h+r*(x*cos(tau*u)+y*sin(tau*u))
        grid('Pitot • '+name,finish,28,len(profile)-1,shape,flip=True)
        rod('Pitot • deep bore','Duct',tip+z*.00273,tip+z*.00319,bore*.929,28)
        if length>.01:
            for k in (.009,.036):
                rod('Pitot • silver bands','Steel',tip+z*k,tip+z*(k+.00089),radius*1.056,28)
    nozzle('total pressure',station(0,794.39,-1856.86),station(0,800.97,-1802.67),
           .00192,.000852,'Bare alloy')
    nozzle('lower inlet',station(0,767.1,-1829.51),station(0,767.85,-1824.94),
           .002891,.00129,'Graphite')
    a=station(0,679.94,-1576.97)
    b=station(0,900.73,-1601.89)
    rod('Radio • whip','Black',a,b,.00118,18)
    for q,u in ((a,b),(b,a)):
        direction=(u-q).normalized()
        rod('Radio • ferrule','Steel',q+direction*.007,q+direction*.0109,.00167,18)
    # 上海前视照片能看到左侧镜窗和对侧横缝，滤片的具体镀膜与孔径仅为外观拟合。
    section('08C  •  Forward T-camera')
    head=card_from_source(1,[1])
    def window(x,y,h=.14):
        q=head.ray_cast((x*.001,y*.001+LIFT,0),(0,0,1),.22)[0]
        if q is None:raise ValueError(('T-camera',x,y))
        return q-V((0,0,h*.001))
    def cover(name,cx,cy,w,h,rad,mat,lift):
        def fn(u,v):
            t=(v-.5)*h
            d=max(0,abs(t)-(h*.5-rad))
            edge=w*.5-rad+sqrt(max(0.,rad*rad-d*d))
            return window(cx+edge*(u*2-1),cy+t,lift)
        return grid(name,mat,10,26,fn,aim=(0,0,-1))
    cover('T-cam • bezel',-104.9,1113.3,28.6,19.25,2.75,'Fastener seat',.185)
    cover('T-cam • masked glass',-104.9,1113.3,26.4,17.56,1.76,'Enamel',.365)
    cover('T-cam • auxiliary slit',105.2,1114.3,35.4,3.01,1.28,'Lens',.208)
    for label,r,lower,depth,mat in [('Gasket',7.28,6.45,.566,'Seal'),('Retainer',6.45,5.78,.73,'Graphite'),
                                    ('Barrel',5.78,4.91,.93,'Black'),('Filter',4.91,0.,1.02,'Sapphire')]:
        points=[]
        faces=[]
        for j in range(5):
            radius=lerp(r,lower,j/(5 if not lower else 4))
            h=depth+(.36*(1.-(radius/r)**2) if not lower else 0.)
            for i in range(36):
                a=tau*i/36
                points.append(window(-104.9+radius*cos(a),1113.31+radius*sin(a),h))
                if j:
                    k=j*36+i
                    l=j*36+(i+1)%36
                    faces.append((k,l,l-36,k-36))
        if not lower:faces.append(tuple(range(144,180))[::-1])
        mesh('T-cam • '+label,mat,points,faces)
    for sign in sides:
        for k in (-1,1):
            q=window(-104.9+sign*11.43,1113.3+k*6.758,.607)
            rod('T-cam • lens screw','Steel',q,q+V((0,0,.00057)),.00079,10)

def wing_lettering():
    # 从实际承印面逐三角复刻。保留每个角的法线，在厚度方向留出 0.16 毫米漆膜。
    def film(k,j,owner,label,ink,offset,half):
        d=original(k)
        tri=d['tri'][d['index']==j]
        p=d['pos'].copy()
        x,y,z=p.T
        if half:
            uv=np.c_[.5+half*(z+2.323)/.512,.5+(y-.308-.109*(z+2.323))/.170]
            q=p[tri]
            n=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
            select=(n[:,0]*half<-.47*np.linalg.norm(n,axis=1))&(q[:,:,0].mean(1)*half>.565)
            lo,hi=(.229,.356),(.771,.644)
        else:
            uv=np.c_[.5-x/.992,.5+(z-2.138)/.176]
            select=np.ones(len(tri),bool)
            lo,hi=(.177,.273),(.919,.732)
        # 仅保留与有效图案相交的面。多留一小段空白给三线性滤波。
        select&=np.all(uv[tri].min(1)<hi,axis=1)&np.all(uv[tri].max(1)>lo,axis=1)
        ix,faces=np.unique(tri[select],return_inverse=True)
        assert len(ix)>2,label
        points=p[ix]+np.array(offset)+[0,LIFT,0]
        with attach(owner):
            obj=mesh(label,ink,points,faces.reshape(-1,3).tolist(),uv[ix].tolist())
        nn=d['norm'][ix]
        obj.data.normals_split_custom_set_from_vertices(np.c_[nn[:,0],-nn[:,2],nn[:,1]].tolist())
        obj.visible_shadow=False
        obj['printed_on']=f'{k:02d}.{j:03d}'
        obj['offset_mm']=.16
        print('Livery •',label,len(faces.reshape(-1,3)),'UV',uv[ix].min(0),uv[ix].max(0))
    for s in sides:
        film(3,1,'Chassis','Endplate • inside ARROW '+side(s),'ShanghaiArrow',(-.00016*s,0,0),s)
    film(1,12,'RearFlap','Active rear • DELL Shanghai','ShanghaiWing',(0,.000152,-.000050),0)

with attach('Chassis'):
    threaded_inserts()
    wing_lettering()
    mastercard()
    mirror_seals()
    instruments()
with attach('Tailpipe'):
    burnt_outlet()
dress_engine()
