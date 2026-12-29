"""Parametric 13 / 18 inch slicks. Executed with the vehicle's Blender helpers.
All meridians run continuously from inboard bead to outboard bead. Both UV
domains use the same analytical normals on the shared shoulder circles.
"""
def racing_slick(s,front,w,suf,at,barrel):
    modern=RAD>.35
    n=steps(192,108,52)
    # (distance inside the widest part, radius), mm. Rolled bead lip, relief
    # at the bead seat, raised bead protector, flexible cheek and top shoulder.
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
    cheek=[(w-d*.001,r*.001) for d,r in cheek]
    # A flatter crown than a road tyre. The changing transverse radius is
    # independent of the tread texture, including the wider rear casing.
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
    # The launch car has its yellow transfer wrapped past the shoulder
    # line. Keep it on the physical profile and use the same meridians
    # and vertex normals on the two materials at their new boundary.
    wrap=modern and globals().get('TYRE_SHOULDER_STENCIL',False)
    if wrap:
        while profile[left][1]<.347 and left<len(profile)//2:
            left+=1;right-=1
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
        faceD=.729 if wrap else .689 if modern else .639
        def emit(d,r,a,v,normal):
            p=at(d,r,a)
            pts.append(p)
            if sign:uv.append((.5-s*sign*r*sin(a)/faceD,.5+r*cos(a)/faceD))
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
        # The mould halves leave a fine raised rib either side of the lettering.
        for direction in (1,-1):
            for rad,base in ([(.254,.0091),(.321,.0037)] if modern else [(.206,.0074),(.301,.0051)]):
                ring=[(direction*(w-base+delta),rad+offset) for delta,offset in
                      [(-.00084,-.00112),(.00039,-.00053),(.00064,.00016),(.00019,.00061),(-.001,.00114)]]
                if direction<0:ring.reverse()
                barrel('Tyre • mould rib','Sidewall',ring,n,
                       lambda p,u,v:(.5-s*direction*(p[2]-(FZ if front else RZ))/faceD,.5+(p[1]-RAD)/faceD))
    # The white transfers in the press garage face P ZERO upwards.
    # Rotate both mould ribs and wall coordinates; preserve tread geometry.
    if disrupt:
        for piece in groups['Carrier'+suf].children:
            if piece.type!='MESH' or piece.data.materials[0]!=mats['Sidewall']:continue
            uv=piece.data.uv_layers.active.uv
            xy=np.empty((len(uv),2),dtype='f')
            uv.foreach_get('vector',xy.ravel())
            theta=pi+(.112 if front else -.109)*s
            transformed=(xy-.5)@np.array([[cos(theta),sin(theta)],[-sin(theta),cos(theta)]])+.5
            uv.foreach_set('vector',np.ascontiguousarray(transformed,'f').ravel())
