"""Survey-based 18 inch slicks. Radii and arc lengths in metres.
One tangent frame crosses the sidewall, shoulder and belt seams.
"""
def meridian(front):
    # Axial offset and radius in millimetres, outside to centre. Use the tread
    # station means and the two mould faces, softening only the bead steps.
    factor=1 if front else WIDTHS[1]/WIDTHS[0]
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
    if not FINE:shoulder=shoulder[::2];cheek=cheek[::2]
    half=[(x*factor*.001,y*.001) for x,y in cheek+shoulder]
    return [(-d,r) for d,r in half]+[(0,RAD)]+half[::-1],len(cheek)-1
def racing_slick(s,front,w,suf,at,barrel):
    n=steps(288,144,72)
    profile,left=meridian(front);right=len(profile)-left-1
    band=.104 if front else .125
    wrap=True
    while profile[left][1]<.347 and left<len(profile)//2:
        left+=1;right-=1
    signface=(2.63 if front else -2.1)
    def wallUV(d,r,a):
        angle=a+s*d*signface
        return .5-s*d*r*sin(angle)/.706,.5+r*cos(angle)/.706
    # Cumulative real length eliminates stretching where the surface rounds off.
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
    # A depth gauge can be inserted into any one of three sets of six witness
    # holes. Their bevels, walls and bottoms are actual parts of the tread.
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
            v=(beltV(j)+beltV(j+1))*.5;rad=.00272
            def circle(radius,depth,tilt):
                ring=[]
                for k in range(12):
                    t=tau*k/12-pi*.75
                    a=c+cos(t)*radius/r;ds=sin(t)*radius
                    # The normal of the hole wall points into the measuring hole.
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
        # Append the extra vertices only after indexing the regular grid.
        for hole in holes:recess(*hole)
        name='P Zero • tread' if sign==0 else 'Tyre • sidewall '+('inner' if sign<0 else 'outer')
        part_mesh=mesh(name+' '+suf,'Slick' if sign==0 else 'Sidewall',pts,faces,uv,flip=s<0).data
        part_mesh.normals_split_custom_set_from_vertices(normals)

    if DETAIL:
        for direction in (1,-1):
            for rad in [.2581,.263,.3211,.3272]:
                profile1=[]
                for delta,h in [(-.00063,-.00092),(.00033,-.00047),(.00058,.00008),(.00011,.00052),(-.00065,.00081)]:
                    d=float(np.interp(rad+h,[b for a,b in profile[:left+1]],[-a for a,b in profile[:left+1]]))
                    profile1.append((direction*(d+delta),rad+h))
                if direction<0:profile1.reverse()
                barrel('Tyre • mould bead','Sidewall',profile1,n,
                       lambda p,u,v:wallUV(direction,profile1[round(v*4)][1],u*tau))
        # Centre parting line and intermittent rubber mould registration ticks.
        barrel('P Zero • mould seam','Slick',[(x,RAD+v) for x,v in
            [(-.00074,-.00018),(-.00045,.00017),(.00019,.00029),(.00075,-.00016)]],n,
            lambda p,u,v:(u+phase,.497+.006*v))
        for step in range(24):
            a=tau*step/24
            def tick(u,v):
                rad=.2518+.0041*v
                ax=float(np.interp(rad,[b for d,b in profile[:left+1]],[-d for d,b in profile[:left+1]]))
                return at(ax+.0002,rad,a+.004*(u-.5))
            grid('Casting • radial tick','Rubber',2,3,tick,aim=(s,0,0))
        # Actual raised, curved compound and batch codes at the foot of the
        # transfer. Each stem has a relief of 0.35 mm above the casing.
        stamp(s,front,at,profile[:left+1])
def stamp(s,front,at,inside):
    glyph={'F':['611118','1454'],'R':['180260657445','4568'],'L':['1868','1801'],'X':['0168','6108'],
           'P':['180161644414'],'0':['1161671811'],'2':['116164141868'],'6':['611118686414'],'8':['1161681811','1464'],
           '4':['111564','6168'],'3':['11616818','2464'],'S':['611114646818'],'5':['611114646818'],'7':['116138'],
           '1':['3118'],'-':['1464'],'C':['61111868'],'A':['1814316468','1464']}
    # Characters are engraved along a constant-radius arc in the mould.
    for phrase,centre in [('P-44',-.77 if front else -.42),('F-338' if front else 'R-406',1.24 if front else 1.53),('SF-26',2.48 if front else 2.74)]:
        for j,char in enumerate(phrase):
            for path0 in glyph[char]:
                pts=[]
                for v in range(0,len(path0),2):
                    x=int(path0[v]);y=int(path0[v+1])
                    r0=.2665+(4.5-y)*.00064
                    d=float(np.interp(r0,[b for a,b in inside],[-a for a,b in inside]))
                    a=centre-s*((j-(len(phrase)-1)*.5)*.0063+(x-3)*.00064)/r0
                    pts.append(at(d+.000071,r0,a))
                pipe('Mould • '+phrase,'Rubber',pts,.00045,6)
