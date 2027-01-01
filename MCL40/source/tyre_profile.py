"""2026-12-26 · Codex。以 SF26 的分区胎壳流程构建 MCL40 实测剖面，单位为米。"""


def racing_slick(s, front, tag, at, lathe, rotation):
    # 子午线由内侧胎唇顺序经过胎冠到外侧胎唇。高、低精度均保留两处真实接地点。
    spec = SURVEY['front' if front else 'rear']
    profile = [tuple(q) for q in spec['profile']]
    count = steps(240, 144, 72)
    if not FINE:
        contact = np.argmax([r*cos(spec['camber'])-d*sin(spec['camber']) for d,r in profile])
        keep = {0, len(profile)-1, len(profile)//2, contact, len(profile)-contact-1}
        keep.update(range(0,len(profile),2 if DETAIL else 3))
        profile = [profile[i] for i in sorted(keep)]
    if DETAIL:
        # 中央合模线直接融入胎冠，最高点仍等于标定半径。
        i = len(profile)//2
        radius = spec['radius']
        profile[i:i+1] = [(-.00107,radius-.000089),(-.00052,radius-.000094),
                          (0.,radius),(.00056,radius-.000091),(.00107,radius-.000088)]
    left = next(i for i,p in enumerate(profile) if p[1] >= .334)
    right = len(profile)-1-left
    lengths = [0.]
    dirs = []
    for (d0,r0),(d1,r1) in zip(profile,profile[1:]):
        delta = hypot(d1-d0,r1-r0)
        dirs.append(((d1-d0)/delta,(r1-r0)/delta))
        lengths.append(lengths[-1]+delta)
    directions = []
    for j in range(len(profile)):
        d,r = dirs[min(j,len(dirs)-1)]
        d0,r0 = dirs[max(j-1,0)]
        length = hypot(d+d0,r+r0)
        directions.append((-(r+r0)/length,(d+d0)/length))

    def normal(j, a):
        x,y = directions[j]
        return s*x,y*cos(a),y*sin(a)

    def belt_v(j):
        return (lengths[j]-lengths[left])/(lengths[right]-lengths[left])

    def wall_uv(sign, r, a):
        # 外侧两面为正字，内侧按观察面翻转。不同轮角继承各自的装配相位。
        angle = a-rotation
        return .5-s*sign*r*sin(angle)/.706, .5+r*cos(angle)/.706

    # 三处磨耗测量组，周向每隔 120° 各六孔，实体内壁和底面深约 3 mm。
    wells = set()
    if DETAIL:
        usable = [j for j in range(left+1,right-1) if profile[j+1][0]-profile[j][0]>.0069]
        half = .102 if front else .136
        for lane,f in enumerate((-.94,-.57,-.21,.21,.57,.94)):
            j = min(usable,key=lambda k:abs((profile[k][0]+profile[k+1][0])*.5-f*half))
            for offset in (0,count//3,2*count//3):
                i = (round((rotation/tau-.120)*count)+offset+lane-3)%count
                wells.add((i,j))
        assert len(wells)==18
    phase = {'FL':.037,'FR':.441,'RL':.21,'RR':.731}[tag]
    for j0,j1,sign in ((0,left,-1),(left,right,0),(right,len(profile)-1,1)):
        pts, faces, uv, normals = [], [], [], []

        def emit(d, r, a, v, norm):
            pts.append(at(d,r,a))
            uv.append(wall_uv(sign,r,a) if sign else (a/tau+phase,v))
            normals.append(convert(norm))
            return len(pts)-1

        def recess(i,j,corners):
            d0,r0 = profile[j]
            d1,r1 = profile[j+1]
            a0 = (i+.5)*tau/count
            d,r = (d0+d1)/2,(r0+r1)/2
            v = (belt_v(j)+belt_v(j+1))*.5
            slope = (r1-r0)/(d1-d0)

            def circle(rad, depth, tilt):
                ring = []
                for k in range(12):
                    t = tau*k/12-pi*.75
                    a = a0+cos(t)*rad/r
                    offset = sin(t)*rad
                    ny,nz = cos(a),sin(a)
                    m,q = cos(tilt),-sin(tilt)*cos(t)
                    norm = V((-s*(sin(tilt)*sin(t)+m*slope),m*ny-q*nz,m*nz+q*ny)).normalized()
                    ring.append(emit(d+offset,r+offset*slope-depth,a,
                                     v+offset*(belt_v(j+1)-belt_v(j))/(d1-d0),norm))
                return ring
            top = circle(.0031,0,0)
            for k in range(4):
                a,b = corners[k],corners[(k+1)%4]
                k0 = k*3
                faces.extend(((a,b,top[k0+2],top[k0+1]),(a,top[k0+1],top[k0]),
                              (b,top[(k0+3)%12],top[k0+2])))
            for rad,depth,tilt in ((.00262,.00053,1.25),(.0026,.00267,pi/2),(.0021,.00305,0)):
                under = circle(rad,depth,tilt)
                faces.extend((top[k-1],top[k],under[k],under[k-1]) for k in range(12))
                top = under
            faces.append(tuple(top))

        openings = []
        for j in range(j0,j1+1):
            d,r = profile[j]
            for i in range(count+1):
                a = tau*i/count
                idx = emit(d,r,a,belt_v(j),normal(j,a))
                if i and j>j0:
                    face = (idx-count-2,idx-count-1,idx,idx-1)
                    if not sign and (i-1,j-1) in wells:
                        openings.append((i-1,j-1,face))
                    else:
                        faces.append(face)
        for item in openings:
            recess(*item)
        label = 'P Zero • tread' if sign==0 else 'Tyre • sidewall '+('inner' if sign<0 else 'outer')
        obj = mesh(label+' '+tag,'Slick' if sign==0 else 'Sidewall',pts,faces,uv,flip=s<0)
        obj.data.normals_split_custom_set_from_vertices(normals)
        obj['wear_wells'] = len(openings)
        obj['source_tyre'] = '05.000 UV transfer' if sign else '06 tread profile'
        obj['compound'] = 'Soft'

    if DETAIL:
        curve = np.array(profile[:left+1])
        # 转印角位位于 O 字下方，按安装面调整朝向。几何跟随胎侧截面，压在表面约 0.2 mm。
        def position_mark(u,v):
            r = .26023+.01829*v
            d = float(np.interp(r,curve[:,1],-curve[:,0]))
            return at(d+.00021,r,rotation-s*(radians(161.1)+(u-.5)*.0956))
        symbol = grid('Tyre • position mark '+tag,'Tyre • position ink',8,10,position_mark,
                      uv=lambda p,u,v:((u+int(s>0))*.5,(v+int(front))*.5))
        symbol['corner'] = tag[::-1]
        for sign in (1,-1):
            for rad in (.2516,.2593,.3237,.3294):
                arc = []
                for offset,h in ((-.00021,-.00072),(.00029,-.00028),(.00037,.00008),
                                 (.00014,.00044),(-.00024,.00070)):
                    d = float(np.interp(rad+h,curve[:,1],-curve[:,0]))
                    arc.append((sign*(d+offset),rad+h))
                if sign>0:
                    arc.reverse()
                lathe('Tyre • mould rib','Sidewall',arc,steps(180,96,48),
                      uv=lambda p,u,v:wall_uv(sign,arc[round(v*4)][1],u*tau))
