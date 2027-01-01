"""2026-12-26 · Codex。基于 SF26 胎肩、模线、磨耗孔，适配发布版白色胎字。"""
def meridian(front):
    factor=WIDTHS[0 if front else 1]/.16878
    cheek=[(155.7,245.25),(158.3,245.65),(159.8,246.55),(160.4,247.4),
           (161.9,248.2),(164.5,249.2),(165.8,249.7),(166.4,250.6),
           (166.15,251.7),(165.32,252.5),(165.0,253.6),(165.3,255.4),
           (166.08,257.9),(166.49,259.4),(166.35,260.2),(166.76,261.1),
           (167.53,264.8),(168.1,268.7),(168.7,273.4),(168.78,277),
           (167.95,283.1),(166.72,290.1),(164.6,297.2),(161.55,304.2),
           (158.5,310.2),(154.9,316.45),(150.7,322.1),(147.0,327.3),(143.9,331.2)]
    shoulder=[(139.7,335.5),(135.22,338.5),(130.3,341.15),(124.2,343.62),
      (117.4,346.0),(110.1,348.13),(102.3,350.03),(91,351.96),(80,353.62),
      (68,354.96),(56,355.98),(44,356.66),(33,357.09),(22,357.41),(11,357.58)]
    if not FINE:
        shoulder=shoulder[::2]
        # 低档几何也要保留胎宽最大点与接地分型线。
        cheek=[p for j,p in enumerate(cheek) if j%2==0 or j==19]
    half=[(x*factor*.001,y*.001) for x,y in cheek+shoulder]
    return [(-d,r) for d,r in half]+[(0,RAD)]+half[::-1],len(cheek)-1
def racing_slick(s,front,w,suf,at,barrel):
    n=steps(288,144,72)
    profile,left=meridian(front);right=len(profile)-left-1
    band=.104 if front else .125
    while left<len(profile)//2 and profile[left][1]<.347:
        left+=1;right-=1
    # 从发布照按胎壁反投影五段移印。列为周向角、周向补偿、径向偏置、径向缩放。
    # 另一侧以胎壁外法线为准，字形保持可读。P ZERO 以负角连续跨越下止点。
    # 右前轮内侧在高机位照中可见 P ZERO 朝上，内外模具因此错开半圈。
    marks=[
        (-4.07,.533,.0062,1.228),(-3.59,.552,.0048,1.228),(-3.15,.575,.0035,1.228),
        (-2.77,.579,.0024,1.228),(-2.59,.551,-.0040,1.084),(-2.36,.553,-.0013,1.084),
        (-2.26,.522,.0027,1.063),(-1.93,.585,.0018,1.063),(-1.61,.681,.0009,1.063),
        (-1.27,.776,-.0001,1.063),(-.98,.827,-.0009,1.063),(-.74,.851,-.0016,1.063),
        (-.42,.740,.0095,1.199),(-.19,.748,.0046,1.199),(.025,.740,.0001,1.199),
        (.2,.728,-.0036,1.199),(.475,.503,-.0064,1.083),(.785,.522,-.007,1.083),
        (1.11,.589,-.0076,1.083),(1.41,.652,-.0081,1.083),(1.69,.694,-.0087,1.083),
        (1.946,.726,-.0092,1.083)
    ] if front else [
        (-3.92,.689,.0092,1.227),(-3.44,.698,.0097,1.227),(-3,.720,.0102,1.227),
        (-2.61,.729,.0107,1.227),(-2.47,.664,.0036,1.159),(-2.25,.667,.003,1.159),
        (-2.20,.578,.0013,1.034),(-1.89,.638,.0006,1.034),(-1.56,.729,-.0002,1.034),
        (-1.21,.820,-.001,1.034),(-.94,.865,-.0017,1.034),(-.68,.886,-.0022,1.034),
        (-.42,.747,.0012,1.197),(-.19,.737,.0027,1.197),(.025,.731,.0042,1.197),
        (.2,.723,.0054,1.197),(.475,.488,-.0022,1.015),(.785,.509,-.0005,1.015),
        (1.11,.581,.0013,1.015),(1.41,.650,.0029,1.015),(1.69,.698,.0045,1.015),
        (1.946,.735,.0059,1.015)
    ]
    marks.append((marks[0][0]+tau,*marks[0][1:]))
    @lru_cache(None)
    def phase_map(d,a):
        t=(-s*d*a+(pi if d<0 else 0)-marks[0][0])%tau+marks[0][0]
        delta,dr,k=sample(marks,t)
        return sin(t-delta),cos(t-delta),dr,k
    def wallUV(d,r,a):
        sn,cs,dr,k=phase_map(d,a)
        h=(r-.296)*k+dr
        if h>.027:h=.027+.016*(1-exp(-((h-.027)/.016)))
        r_uv=(.307+h)/.706
        return .5+r_uv*sn,.5+r_uv*cs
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
            if sign:uv.append(wallUV(sign,r,a))
            else:uv.append((a/tau+phase,v))
            normals.append(convert(normal))
            return len(pts)-1
        def recess(i,j,corners):
            D,R=profile[j];E,S=profile[j+1]
            c=(i+.5)*tau/n;d=(D+E)*.5;r=(R+S)*.5
            v=(beltV(j)+beltV(j+1))*.5;rad=.00185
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
            # 三角扇封底以便 glTF 在凹孔处同样能导出切线空间。
            center=emit(d,r-.00304,c,v,(0,cos(c),sin(c)))
            for k in range(12):faces.append((top[k-1],top[k],center))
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
        part_mesh.normals_split_custom_set_from_vertices(normals)

    barrel('P Zero • mould seam','Slick',[(x,RAD+v) for x,v in
        [(-.00074,-.00018),(-.00045,.00017),(.00019,.00029),(.00075,-.00016)]],n,
        lambda p,u,v:(u+phase,.497+.006*v))
    if DETAIL:
        for direction in (1,-1):
            for rad in [.2581,.263,.3239,.3289]:
                profile1=[]
                for delta,h in [(-.00063,-.00092),(.00033,-.00047),(.00058,.00008),(.00011,.00052),(-.00065,.00081)]:
                    d=float(np.interp(rad+h,[b for a,b in profile[:left+1]],[-a for a,b in profile[:left+1]]))
                    profile1.append((direction*(d+delta),rad+h))
                if direction<0:profile1.reverse()
                barrel('Tyre • mould bead','Sidewall',profile1,n,
                       lambda p,u,v:wallUV(direction,profile1[round(v*4)][1],u*tau))
        # 分型线和胎肩排气痕使用同一圆弧截面。合并细纹，减少展厅的绘制调用。
        pts=[];faces=[]
        radii=[b for d,b in profile[:left+1]]
        depths=[-d for d,b in profile[:left+1]]
        for step in range(80):
            a=tau*step/80+.041
            for direction in (-1,1):
                width=.00218 if step%2==0 else .00137
                for j in range(7):
                    rad=lerp(.3205 if step%2==0 else .326,.344 if step%2==0 else .338,j/6)
                    ax=float(np.interp(rad,radii,depths))
                    for k in (-1,0,1):
                        pts.append(at(direction*(ax+(.00058 if k==0 else -.00008)),rad,a+k*width))
                        l=len(pts)-1
                        if j and k>-1:
                            face=(l-4,l-3,l,l-1)
                            faces.append(face if s*direction<0 else face[::-1])
        mesh('Curing • shoulder vents '+suf,'Cure trace',pts,faces)
