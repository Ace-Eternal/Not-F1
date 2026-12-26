"""13-inch Avon display assembly. X is the wheel axle. One patch per tread
pitch makes the angular seam and the relief on opposite sides identical."""
def grooved_tyre(s,front,w,suf,at,barrel):
    # The inner and outer sidewalls roll out to a broad crown. Units in mm.
    cheek=[(16,173),(11,178),(8.3,182.3),(7.2,183.9),(6.8,185.1),
       (6.8,186.3),(7.5,187.5),(9.5,190.2),(10.6,192.6),(10.8,195.6),(10,198.2),
       (8.3,200.3),(8.6,201.3),(7.7,204.8),(5.52,212),(2.36,225.3),(.72,238.8),
       (0,251.7),(.16,262),(.78,273.2),(2.2,285),(4.08,294),(6.6,301),(10,306)]
    if not FINE:cheek=[cheek[i] for i in ([0,2,4,6,8,10,11,13,15,17,19,20,21,22,23] if DETAIL else [0,4,8,14,17,20,22,23])]
    for sidewall in (-1,1):
        profile=[(sidewall*(w-.001*d),.001*r) for d,r in cheek]
        if sidewall<0:profile.reverse()
        def wall(p,u,v):
            return (.5-s*sidewall*(p[2]-(FZ if front else RZ))/.678,.5+(p[1]-RAD)/.678)
        # The inside has tyre construction stamps but no outside paint.
        def inside(p,u,v):
            x,y=wall(p,u,v)
            return (.5+(x-.5)*.47,.5+(y-.5)*.47)
        barrel('Tyre • sidewall '+('inner' if sidewall<0 else 'outer'),'Sidewall',profile,steps(200,110,55),wall if sidewall==1 else inside)
        if DETAIL:
            for rad,base in ((.206,.0074),(.297,.0052)):
                ring=[(sidewall*(w-base+delta),rad+offset) for delta,offset in
                      [(-.00084,-.00112),(.00039,-.00053),(.00064,.00016),(.00019,.00061),(-.001,.00114)]]
                if sidewall<0:ring.reverse()
                barrel('Tyre • mould rib','Sidewall',ring,steps(200,110,55),wall if sidewall==1 else inside)
            if FINE and sidewall>0:
                for j in range(52):
                    a=(j+.19)*tau/52
                    rod('Mould vent • nib','Rubber',at(w-.0042,.292,a),at(w-.0015,.293,a),.00086,5)
    # Six grooves, solid centre rib and two banks of three blocks. Real
    # 5 mm voids with rounded roots; perimeter cuts wrap over the shoulders.
    half=w-.010
    contour=[(0,.33),(.205,.32985),(.443,.3288),(.687,.3262),(.8,.321),(.895,.316),(.953,.311),(.981,.308), (1,.306)]
    rows=[(0,0)]
    for j,c in enumerate((.069,.345,.652)):
        g=(.0032 if j==0 else .0027)/half
        cuts=[(-1.56,0),(-1,0),(-.67,.0008),(-.51,.0044),(-.34,.0052),(.34,.0052),(.51,.0044),(.67,.0008),(1,0),(1.56,0)]
        if not FINE:cuts=[cuts[k] for k in ([1,2,4,5,7,8] if DETAIL else [1,4,5,8])]
        rows.extend([(c+g*offset,depth) for offset,depth in cuts])
        rows.append((c+.129,0))
    rows.extend([(.872,0),(.923,0),(.964,0),(.986,0),(1.,0)])
    rows=[(-x,d) for x,d in rows[:0:-1]]+rows
    pitch=52
    samples=[(0,.0044),(.022,.0043),(.038,.00091),(.056,0),(.106,0),(.5,0),(.894,0),(.944,0),(.962,.00091),(.978,.0043)]
    if LOD==1:samples=[samples[k] for k in [0,2,3,5,7,8]]
    if LOD==0:samples=[(0.,0.),(.5,0.)]
    count=pitch*len(samples)
    pts=[];uv=[];faces=[]
    # Tread UV is measured before slanting each cut. Molded walls and
    # colour darkening remain registered through rotation and compression.
    for j,(q,groove) in enumerate(rows):
        aq=abs(q);height=sample(contour,aq)[0]
        slant=-.334*ease((aq-.07)/.31)-.205*ease((aq-.38)/.30)+.14*ease((aq-.66)/.34)
        slant+=.28*ease(q/.07)
        gain=ease((aq-.062)/.024)*(1-ease((aq-.92)/.08))
        for i in range(count+1):
            phase,dip=samples[i%len(samples)]
            u=(i//len(samples)+phase)/pitch
            angle=tau*(u+slant/pitch)
            r=height-max(groove,dip*gain)
            pts.append(at(q*half,r,angle));uv.append((u,.5+.5*q))
            n=len(pts)-1
            if i and j:faces.append((n-count-2,n-count-1,n,n-1))
    skin=mesh('Avon • matched blocks '+suf,'Slick',pts,faces,uv,flip=s<0).data
    # Blend normals across the duplicate UV seam at the start of the lap.
    if DETAIL:
        normals=[v.normal.copy() for v in skin.vertices]
        for j in range(len(rows)):
            a=j*(count+1);b=a+count
            normals[a]=normals[b]=(normals[a]+normals[b]).normalized()
        skin.normals_split_custom_set_from_vertices(normals)
