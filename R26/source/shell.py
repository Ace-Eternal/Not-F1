# Audi R26 | co-ordinates x across chassis, y height, z towards tail, metres
def knots(ctrl,n=4):
    return [lerp(a,b,i/n) for a,b in zip(ctrl,ctrl[1:]) for i in range(n)]+ctrl[-1:]
def skin(name,us,vs,fn,select,aim=None,flip=False,close_v=False,close_u=False):
    """Shared vertex normals across changes of paint and hard UV seams."""
    m,n=len(us),len(vs)
    pts=[fn(u,v) for v in vs for u in us]
    ix=lambda i,j:(j%(n-int(close_v)))*m+i%(m-int(close_u))
    if aim:
        a=(n//2)*m+m//2
        flip=(V(pts[a+1])-V(pts[a])).cross(V(pts[a+m])-V(pts[a])).dot(aim)<0
    faces=[];uv=[];slots=[];idx=[]
    for j in range(n-1):
        for i in range(m-1):
            u0,u1=us[i:i+2];v0,v1=vs[j:j+2]
            mat,mapper=select((u0+u1)/2,(v0+v1)/2)
            if mat not in slots:slots.append(mat)
            idx.append(slots.index(mat))
            face=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            if flip:face.reverse()
            faces.append(tuple(ix(a,b) for a,b in face))
            for a,b in face:
                uv.append(mapper(pts[b*m+a],us[a],vs[b]) if mapper else (us[a],vs[b]))
    if close_v or close_u:
        take=sorted({i for f in faces for i in f});perm={i:j for j,i in enumerate(take)}
        pts=[pts[i] for i in take];faces=[tuple(perm[k] for k in f) for f in faces]
    obj=mesh(name,slots[0],pts,faces)
    data=obj.data
    for k in slots[1:]:data.materials.append(mats[k])
    data.polygons.foreach_set('material_index',idx)
    layer=data.uv_layers.new(name='UVMap')
    layer.uv.foreach_set('vector',[c for pair in uv for c in pair])
    return obj
def lin(n):return [i/n for i in range(n+1)]
def line(n,lo=0,hi=1):return [lerp(lo,hi,i/n) for i in range(n+1)]
def rails(name,f,lo,hi,n=30,r=.00078,mat='Duct'):
    seam(name,[f(t) for t in line(n,lo,hi)],r,mat)
def smooth_line(name,material,pts,rad=.002,flat=1):
    pipe(name,material,path(pts,steps(6,4,2)),rad,steps(12,8,5),flat)
section('01   /   Survival cell     ·     Titanium')
# z, upper/lower ordinates, maximum half-width, top/bottom corner heights,
# cockpit cut-out half-width, squareness, lower width fraction.
body=[
 (-2.919,.2403,.2397,.0003,.002,.002,0,1,.8),
 (-2.917,.252,.229,.017,.011,.011,0,1,.91),
 (-2.911,.263,.218,.035,.022,.022,0,.96,.965),
 (-2.894,.275,.207,.055,.035,.033,0,.88,.97),
 (-2.862,.292,.197,.076,.05,.045,0,.81,.96),
 (-2.815,.309,.19,.092,.056,.051,0,.75,.92),
 (-2.745,.330,.188,.106,.065,.051,0,.684,.9),
 (-2.67,.35,.194,.113,.065,.047,0,.64,.91),
 (-2.50,.404,.221,.119,.072,.05,0,.6,.91),
 (-2.275,.47,.263,.125,.076,.052,0,.578,.89),
 (-2.10,.516,.287,.13,.08,.06,0,.55,.91),
 (-1.942,.556,.29,.135,.08,.056,0,.52,.95),
 (-1.79,.589,.286,.14,.077,.058,0,.5,.97),
 (-1.67,.609,.28,.148,.072,.056,0,.52,.98),
 (-1.51,.64,.264,.167,.068,.049,0,.5,.98),
 (-1.326,.664,.246,.184,.06,.052,0,.49,.93),
 (-1.21,.672,.238,.194,.059,.06,0,.5,.9),
 (-1.05,.68,.233,.212,.058,.065,0,.49,.88),
 (-.94,.683,.23,.232,.06,.066,0,.51,.84),
 (-.864,.684,.184,.253,.061,.077,0,.525,.81),
 (-.80,.683,.155,.27,.058,.082,.092,.56,.794),
 (-.746,.682,.13,.282,.054,.09,.144,.6,.772),
 (-.68,.678,.121,.294,.052,.094,.188,.635,.77),
 (-.575,.675,.117,.309,.054,.094,.223,.68,.78),
 (-.45,.674,.112,.318,.052,.096,.239,.68,.8),
 (-.265,.672,.111,.321,.055,.097,.247,.68,.85),
 (-.118,.688,.12,.324,.066,.088,.24,.65,.877),
 (-.03,.697,.143,.326,.066,.079,.214,.64,.888),
 (.043,.718,.158,.323,.062,.074,.164,.65,.89),
 (.088,.734,.158,.321,.061,.073,.095,.68,.888),
 (.105,.74,.161,.317,.059,.074,0,.68,.89),
 (.186,.754,.163,.298,.068,.074,0,.675,.9),
 (.39,.73,.162,.269,.065,.084,0,.673,.9),
 (.58,.666,.16,.232,.063,.094,0,.66,.91),
 (1.06,.49,.155,.185,.068,.088,0,.71,.922),
 (1.32,.446,.143,.174,.057,.082,0,.74,.88),
 (1.62,.39,.147,.14,.065,.078,0,.75,.86)]
@lru_cache(None)
def cellrow(z):return sample(body,z)
def shellpt(s,z,t):
    # Three tangential arcs on each side. The middle span carries the strut attachments.
    top,base,w,r,q,g,k,b=cellrow(z)
    if t<=1:
        a=pi*.5*t;x=g+(w-g)*sp(sin(a),k);y=top-r*(1-sp(cos(a),.81))
    elif t<=2:
        f=t-1;x=w*lerp(1,b,ease(f))+.0018*sin(pi*f)**2*sat((top-base-r-q)/.17)
        y=lerp(top-r,base+q,f)
    else:
        a=(t-2)*pi*.5;x=w*b*sp(cos(a),.77);y=base+q*(1-sin(a))
    return (s*x,y,z)
def topHeight(z,x):
    h,base,w,r,q,g,k,b=cellrow(z)
    return h-r*(1-max(0,1-sat((abs(x)-g)/(w-g))**(2/k))**.405)
def sideX(z,y):
    h,base,w,r,q,g,k,b=cellrow(z)
    if y>=h-r:return g+(w-g)*max(0,1-sat((y+r-h)/r)**(2/.81))**(k/2)
    if y<base+q:return w*b*max(0,1-sat((base+q-y)/q)**2)**.385
    f=sat((y-h+r)/(base+q-h+r))
    return w*lerp(1,b,ease(f))+.0018*sin(pi*f)**2*sat((h-base-r-q)/.17)
def bodypaint(s,z,t):
    if z<-.64:
        if t<.693:return 'Alloy',lambda p,u,v:tile('Dorsal',(-p[2]-.64)/2.3,.5-p[0]/.6)
        if t<2.23:
            if s<0:return 'Alloy',panel('Nose side',s,-2.94,-.64,.16,.76)
            center=-2.105 if z<-1.58 else -1.034
            return 'Alloy',lambda p,u,v:tile('Nose side',(2*center-p[2]+2.94)/2.30,(p[1]-.16)/.6)
    if t>2.4 and z>-.82:return 'Carbon',planeUV(1)
    if z>.395:return 'Carbon',lambda p,u,v:(zUV(u),v*2)
    return 'Titanium',None
def zUV(z):return z*8.22
zs=knots(sorted(set([x[0] for x in body]+[-.64,.395])),steps(5,3,2))
ts=knots([0,.2,.45,.693,.84,1,1.25,1.5,1.8,2,2.23,2.4,2.7,3],steps(6,4,2))
for s in sides:
    skin('R26   |   Nose & monocoque   '+side(s),zs,ts,lambda z,t:shellpt(s,z,t),lambda u,v:bodypaint(s,u,v),flip=s<0)
    if DETAIL:
        for z in (-1.684,-1.268,-.812):
            pts=[shellpt(s,z+(ease((t-.41)*1.46)*.046 if z==-1.268 else 0),t) for t in ts]
            seam('Section split',pts,.00087,'Graphite')
        for z in (-1.699,-1.291,-1.245):
            for t in (.59,1.1,1.77):
                bolt(shellpt(s,z,t),(s*.81, .5 if t<1 else 0,0),.003)
        for z in (-1.592,-1.546,-1.5):
            bolt(shellpt(s,z,1.18),(s,0,0),.0043,'Titanium')
# Cockpit aperture: use the exact same trim curve as the upper shell.
section('02   /   Cockpit well   ·   Rim and padding')
rimZ=[z for z in zs if -.864<=z<=.105]
for s in sides:
    def well(z,t):
        x,h,z=shellpt(s,z,0)
        return (x*(1-.162*ease(t)),lerp(h,.175,t),z)
    skin('Inside of survival cell '+side(s),rimZ,lin(12),well,lambda u,v:('Carbon',lambda p,u,v:(8.22*u,4.4*v)),flip=s>0)
    rail=[shellpt(s,z,0) for z in rimZ]
    pipe('Polished bead at opening','Black gloss',rail,.0046,16)
    pad=[(s*.198,.684,-.64),(s*.214,.714,-.57),(s*.223,.731,-.41),(s*.225,.736,-.219),(s*.216,.758,-.102),(s*.185,.77,-.025),(s*.144,.764,.045),(s*.06,.752,.079),(0,.75,.079)]
    shaft('Head restraint • removable pad','Seat',pad,[.009,.022,.029,.03,.032,.034,.034,.041,.042],2.1,32)
    shaft('Head restraint • piping','Black gloss',[(x-s*.018,y+.035,z) for x,y,z in pad],.0032)
    seam('Seat shell split',[(p[0],p[1]-.024,p[2]) for p in rail],.0016,'Graphite')
block('Seat pan','Seat',(0,.186,-.38),(.39,.045,1.034),.022)
# Dorsal camera aperture and pitot instrumentation.
section('03   /   Nose hardware   ·   Air data')
def patchTop(z,xhalf,zhalf,mat,r=.012,level=.001,label='Inspection panel'):
    pts=fillet('',[(-xhalf,z-zhalf),(xhalf,z-zhalf),(xhalf,z+zhalf),(-xhalf,z+zhalf)],r,7)
    v=[(x,topHeight(l,x)+level,l) for x,l in pts]
    vs=[(0,topHeight(z,0)+level,z)]+v
    mesh(label,mat,vs,[(0,(i+1)%len(v)+1,i+1) for i in range(len(v))],[(p[0]*8.22,p[2]*8.22) for p in vs])
    seam('Seal • '+label,v,.0013,'Graphite',closed=True)
patchTop(-1.115,.031,.083,'Black gloss',.023,.0018,'FIA optical recess')
for i,(r,y,mat) in enumerate([(.022,.002,'Graphite'),(.017,.0027,'Duct'),(.012,.003,'Lens'),(.007,.0033,'Glass')]):
    disk('Infrared array | '+mat,mat,(0,topHeight(-1.115,0)+y,-1.115),r,axis=1,n=48)
for z in (-1.175,-1.057):bolt((0,topHeight(z,0)+.002,z),r=.0026)
h=topHeight(-1.678,0)
pipe('Twin pitot • carbon blade','Black gloss',[(0,h-.003,-1.678),(0,h+.026,-1.679),(0,h+.157,-1.693),(0,h+.173,-1.698)],[.011,.006,.003,.0028],20,flat=2.6,ref=(0,0,1))
for height in (.105,.172):
    rod('Pitot • measuring tube','Graphite',(0,h+height,-1.752),(0,h+height,-1.684),.003,20)
    rod('Pitot • bright lip','Aluminium',(0,h+height,-1.754),(0,h+height,-1.746),.0028,16)
    disk('Pitot • orifice','Duct',(0,h+height,-1.7541),.00196,2,sign=-1)
for z,dx,height in ((-1.214,.11,.061),(-1.385,-.103,.049)):
    y=topHeight(z,dx)
    oval('Sensor mount','Black gloss',(dx,y,z),(.008,.006,.014))
    rod('Telemetry aerial','Graphite',(dx,y,z),(dx,y+height,z+.002),.00125)
    oval('Antenna bead','Black',(dx,y+height,z+.002),(.0018,.0024,.0018))
for s in sides:
    # Paired horizontal camera pods, aerofoil section and simulated apertures.
    for i,(x,w) in enumerate(((.197,.069),)):
        points=[(-2.061,.411,.047,.002,.78,s*x),(-2.051,.411,.059,.012,.66,s*x),(-2.019,.412,.063,.017,.68,s*x),(-1.974,.413,.063,.016,.67,s*x),(-1.921,.41,.061,.009,.69,s*x),(-1.89,.405,.057,.001,.6,s*x)]
        loft('Nose camera | '+side(s),'Graphite',points,40,28)
        block('Camera saddle','Black',(s*.143,.411,-1.974),(.036,.028,.108),.009)
        disk('Camera pupil','Lens',(s*.214,.411,-2.058),.006,2,sign=-1)
        for x in (.155,.231):bolt((s*x,.429,-2.007),r=.0023)
