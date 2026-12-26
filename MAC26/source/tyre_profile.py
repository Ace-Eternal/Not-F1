"""复用 18 寸光头胎的连续胎肩轮廓，按实测胎宽铺设胎面、模线和磨耗孔。"""
def stamp_uv(mesh_data,suf,sign,n,radii):
    layout=CAL['wheels'][suf]['stamps']['outer' if sign>0 else 'inner']
    bands=layout['bands']
    direction=layout['direction']
    start=np.angle(np.mean(np.exp(1j*np.array([v['angle'] for v in bands]))))
    # 按每个四边形的中点选择所属半周，确保接缝两边不跨越整幅纹理插值。
    ix=np.asarray([i for p in mesh_data.polygons for i in p.vertices]).reshape(-1,4)
    row,col=np.divmod(ix,n+1)
    a=col*tau/n
    lower=((a.mean(1)-start)*direction%tau)>=pi
    result=np.empty((*a.shape,2),'f')
    for k,info in enumerate(bands):
        mask=lower==bool(k)
        d=direction*(-1 if k else 1)
        delta=a[mask]-info['angle']-d*pi*.5
        result[mask,:,0]=.5+d*np.arctan2(np.sin(delta),np.cos(delta))/pi
        xr,yr=info['radii'],info['rows']
        v=np.interp(radii,xr,yr)
        # 将肩部延伸至原条带的空白胶层，避免在新胎肩重复末行文字。
        v+=np.maximum(0,radii-xr[-1])*(yr[-1]-yr[-2])/(xr[-1]-xr[-2])
        v+=np.minimum(0,radii-xr[0])*(yr[1]-yr[0])/(xr[1]-xr[0])
        result[mask,:,1]=np.clip(v,.003,.696)[row[mask]]
    mesh_data.uv_layers[0].uv.foreach_set('vector',result.ravel())

def racing_slick(s,front,w,suf,at,barrel):
    modern=RAD>.35
    n=steps(240,120,60)
    cheek18=[(16,230),(10.7,237.4),(8.5,240.2),(7.3,241.1),(6.6,242.3),
       (6.9,244.3),(7.6,245.7),(9.3,247.4),(9.8,250.8),(9.1,253.8),(8.5,255.4),
       (7.6,256.3),(7.9,257.2),(6.8,259.5),(4.9,264),(2.2,272.9),(.55,281.6),
       (0,289),(.19,297),(.84,305),(1.82,312),(3.42,319.8),(4.65,324.9),(6.6,330.9)]
    cheek13=[(16,173),(11,178),(8.3,182.3),(7.2,183.9),(6.8,185.1),
       (6.8,186.3),(7.5,187.5),(9.5,190.2),(10.6,192.6),(10.8,195.6),(10,198.2),
       (8.3,200.3),(8.6,201.3),(7.7,204.8),(5.52,212),(2.36,225.3),(.72,238.8),
       (0,251.7),(.18,262),(.78,273.2),(1.85,284),(3.12,292.5),(4.8,300.1),(6.6,305.9)]
    cheek=cheek18 if modern else cheek13
    keep=[0,2,4,6,8,10,11,13,15,17,19,21,23] if DETAIL else [0,4,8,14,17,20,23]
    if not FINE:cheek=[cheek[i] for i in keep]
    cheek=[(w-d*.001,r*.001-(.36-RAD)*max(0,(r-257)/73.9)) for d,r in cheek]
    shoulder=[(9.2,22.7),(11.2,18.8),(13.8,15.1),(16.4,12.35),(19.6,9.82),
              (23.1,7.83),(27.5,6.13),(33.1,4.67),(39.3,3.54),(46.6,2.75)]
    if not FINE:shoulder=shoulder[::2 if DETAIL else 4]
    belt=[(-w+d*.001,RAD-h*.001) for d,h in shoulder]
    band=w-.047
    rows=steps(8,6,3)
    belt+=[(-band*i/rows,RAD-.00254*(i/rows)**2) for i in range(rows-1,0,-1)]
    profile=[(-d,r) for d,r in cheek]+belt+[(0,RAD)]+[(-d,r) for d,r in reversed(belt)]+cheek[::-1]
    left=len(cheek)-1
    right=len(profile)-len(cheek)
    wrap=modern and globals().get('TYRE_SHOULDER_STENCIL',False)
    if wrap:
        while profile[left][1]<.347 and left<len(profile)//2:
            left+=1;right-=1
    lengths=[0.]
    directions=[]
    for (x0,y0),(x1,y1) in zip(profile,profile[1:]):
        a,b=x1-x0,y1-y0
        l=hypot(a,b)
        directions.append((a/l,b/l));lengths.append(lengths[-1]+l)
    def norm(j,a):
        dx,dr=directions[min(j,len(directions)-1)]
        x,y=directions[max(j-1,0)]
        dx+=x;dr+=y
        l=hypot(dx,dr)
        return (-s*dr/l,dx*cos(a)/l,dx*sin(a)/l)
    def beltV(j):return (lengths[j]-lengths[left])/(lengths[right]-lengths[left])
    wells=set()
    if DETAIL:
        for lane,f in enumerate((-.93,-.56,-.2,.2,.56,.93)):
            j=min(range(left+1,right),key=lambda k:abs((profile[k][0]+profile[k+1][0])*.5-f*band))
            for offset in (0,n//3,2*n//3):
                i=(round(-.102*n)+offset+lane-3+int(not front)*3)%n
                wells.add((i,j))
    phase={'FL':.03,'FR':.471,'RL':.19,'RR':.682}[suf]
    for a0,a1,sign in [(0,left,-1),(left,right,0),(right,len(profile)-1,1)]:
        pts=[];faces=[];uv=[];normals=[]
        def emit(d,r,a,v,normal):
            p=at(d,r,a)
            pts.append(p)
            uv.append((a/tau+phase,v))
            normals.append(convert(normal))
            return len(pts)-1
        def recess(i,j,corners):
            D,R=profile[j];E,S=profile[j+1]
            c=(i+.5)*tau/n;d=(D+E)*.5;r=(R+S)*.5
            v=(beltV(j)+beltV(j+1))*.5;rad=.00272
            def circle(radius,depth,tilt):
                ring=[]
                for k in range(12):
                    t=tau*k/12-pi*.75
                    a=c+cos(t)*radius/r;ds=sin(t)*radius
                    ny,nz=cos(a),sin(a)
                    m=cos(tilt);q=-sin(tilt)*cos(t)
                    normal=(-s*sin(tilt)*sin(t),m*ny-q*nz,m*nz+q*ny)
                    ring.append(emit(d+ds,r+ds*(S-R)/(E-D)-depth,a,
                                    v+ds*(beltV(j+1)-beltV(j))/(E-D),normal))
                return ring
            top=circle(rad+.00056,0,0)
            for k in range(4):
                a,b=corners[k],corners[(k+1)%4]
                c0=k*3
                faces.extend(((a,b,top[c0+2],top[c0+1]),(a,top[c0+1],top[c0]),(b,top[(c0+3)%12],top[c0+2])))
            for radius,depth,inclination in [(rad,.00057,1.28),(rad-.00008,.00268,pi/2),(rad-.0006,.00304,.0)]:
                under=circle(radius,depth,inclination)
                for k in range(12):faces.append((top[k-1],top[k],under[k],under[k-1]))
                top=under
            faces.append(tuple(top))
        holes=[]
        for j in range(a0,a1+1):
            d,r=profile[j]
            for i in range(n+1):
                a=tau*i/n
                here=emit(d,r,a,beltV(j),norm(j,a))
                if i and j>a0:
                    quad=(here-n-2,here-n-1,here,here-1)
                    if not sign and (i-1,j-1) in wells:holes.append((i-1,j-1,quad))
                    else:faces.append(quad)
        for hole in holes:recess(*hole)
        name='P Zero • tread' if sign==0 else 'Tyre • sidewall '+('inner' if sign<0 else 'outer')
        part_mesh=mesh(name+' '+suf,'Slick' if sign==0 else 'Sidewall',pts,faces,uv,flip=s<0).data
        if sign:stamp_uv(part_mesh,suf,sign,n,np.array([r for d,r in profile[a0:a1+1]]))
        part_mesh.normals_split_custom_set_from_vertices(normals)
    if DETAIL:
        for direction in (1,-1):
            for rad,base in ([(.254,.0091),(.321,.0037)] if modern else [(.206,.0074),(.301,.0051)]):
                ring=[(direction*(w-base+delta),rad+offset) for delta,offset in
                      [(-.00084,-.00112),(.00039,-.00053),(.00064,.00016),(.00019,.00061),(-.001,.00114)]]
                if direction<0:ring.reverse()
                barrel('Tyre • mould rib','Rubber',ring,n)
