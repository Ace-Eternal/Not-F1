"""The three elements of the MP4-21 front wing. X positive to driver right,
Y up, Z aft, in metres. A smaller Z on an upper foil is its dropped edge.
Both sections share only the span stations, not the incidence or the chord.
"""
from functools import lru_cache
from math import ceil, copysign, pi, sin, cos, sqrt

SPAN=.616
# Radius, leading edge heights of nickel plane / red flap / printed flap,
# trailing edge height of printed flap. Symmetric about the centreline.
SECTIONS=(
 (0.,   .087,.148,.204,.249),
 (.064, .094,.153,.209,.262),
 (.100, .103,.165,.221,.270),
 (.143, .119,.183,.241,.283),
 (.165, .132,.193,.252,.294),
 (.191, .146,.206,.264,.309),
 (.220, .162,.224,.282,.328),
 (.247, .176,.238,.297,.343),
 (.276, .189,.251,.309,.358),
 (.308, .201,.265,.319,.373),
 (.340, .211,.277,.326,.386),
 (.370, .218,.286,.331,.396),
 (.404, .222,.292,.334,.403),
 (.439, .224,.295,.335,.405),
 (.471, .224,.296,.334,.403),
 (.510, .224,.299,.332,.399),
 (.535, .224,.299,.331,.391),
 (.552, .224,.299,.328,.383),
 (.575, .224,.299,.319,.372),
 (.593, .223,.298,.310,.359),
 (.608, .222,.295,.300,.350),
 (SPAN, .221,.289,.295,.346))

@lru_cache(None)
def section_at(x):
    return sample(SECTIONS,abs(x))

def mainplane(x,v):
    k=(x/SPAN)**2
    h=section_at(x)[0]
    z=-2.683+.038*k+(.331-.036*k)*v
    y=h+.038*v*v-.009*sin(pi*v)
    end=wall(z,y)+.5*PLATE_WIDTH
    return V((x+copysign(ease((abs(x)-.381)/.235),x)*(end-SPAN),y,z))

# The upper wall is plumb. Its sweep in plan is independent of height.
# All distances below are in m. The rolled perimeter shares its vertices
# with both skins, from the front corner to the high aft tip.
PLATE_WIDTH=.0112
RIM_RISE=.0034
TOE=.210
# Stations include the two changes in slope in front of the letters.
RAIL=(
    # Z, top of rail, bottom of wall
    (-2.655,.269,.171),(-2.653,.294,.169),(-2.646,.323,.168),
    (-2.635,.341,.168),(-2.618,.356,.168),(-2.593,.364,.171),
    (-2.561,.366,.176),(-2.526,.364,.181),(-2.496,.362,.183),
    (-2.476,.360,.185),(-2.466,.359,.186),
    (-2.461,.360,.1865),(-2.455,.366,.187),(-2.426,.400,.189),
    (-2.421,.404,.1895),(-2.415,.406,.19),(-2.346,.413,.192),
    (-2.281,.4205,.197),(-2.270,.421,.199),(-2.266,.420,.20),
    (-2.263,.415,.201),(-2.259,.390,.202),(-2.246,.342,.209),
    (-2.228,.283,.226),(-2.225,.250,.233))

def tip_x(z):
    return .5125-TOE*(z+2.395)

# Swept line of the inner face at the intermediate flap. The mounting
# face sits inboard of the lower mainplane end and turns out towards it.
@lru_cache(None)
def inside(z):
    # Tangent-matched change in sweep just aft of the leading edge.
    # The leading edge sits at the start of a straight section in plan.
    u=(-2.443-z)/.055
    if u<=0:return tip_x(z)
    if u>=1:return .5346+.455*(-2.498-z)
    h=.055*u*(1.-u)
    return lerp(tip_x(-2.443),.5346,ease(u))+h*(TOE*(1.-u)-.455*u)

def wall(z,y):
    # The saddle turns out beneath the intermediate blade. A small
    # outward flare smooths the forward fairing into the footplate.
    front=ease((-z-2.445)/.053)
    # Shallow rolled transition from the front cheek into the top bead.
    # Preserve the flat contact surface below this radius.
    h=max(0.,y-.310+.25*(z+2.5))
    high=inside(z)+front*(.103*(y-.299)-1.26*h*h)
    seat=.202+.014*ease((z+2.518)/.112)
    return lerp(SPAN-.5*PLATE_WIDTH,high,ease((y-seat)/(.263-seat)))

def wall_width(z,y):
    knee=ease((-z-2.391)/.053)*(1.-ease((-z-2.446)/.029))
    cap=ease((-z-2.460)/.131)*(1.-ease((-z-2.616)/.039))
    return PLATE_WIDTH+.0088*knee*ease((y-.261)/.058)+.019*cap*ease((y-.29)/.055)

def middle(x,v):
    a=abs(x)
    k=(x/SPAN)**2
    z=-2.506+.018*k+(.128+.003*k)*v-.011*(1.-v)*ease((a-.408)/.208)
    # A separate end seal follows the plane of the inner wall. A constant
    # standoff is maintained through both skins and the leading radius.
    blend=ease((a-.35)/.266)
    r=a+blend*(inside(z)-.00138-SPAN)
    _,lead,next_lead,_=section_at(r)
    gap=.0142+.0041*(1.-min(1.,r/.517))**2
    # The pressure side has a gentle continuous bow across the span;
    # the end section falls slightly as it meets the side plate.
    lead-=.0033*ease((r-.322)/.16)
    # Reduce tip camber as the flap enters the seal. The endpoints
    # and the chord retain their position across the whole span.
    camber=sin(pi*v)
    y=lerp(lead,next_lead-gap,v)+.0068*camber
    y-=.018*(1.-v)*ease((r-.407)/.106)*camber**2
    r+=blend*(wall(z,y)-inside(z))
    return V((copysign(r,x),y,z))

def flap_z(x,v):
    return -2.405+.015*(x/SPAN)**2+(.097+.006*abs(x)/SPAN)*v

def upper(x,v):
    # The printed element has its own chord, pitch, twist and cambers.
    _,_,lead,trail=section_at(x)
    return V((x,lead+(trail-lead)*v+.0027*sin(pi*v),flap_z(x,v)))

@lru_cache(None)
def tip_span(v):
    x=.51
    for _ in range(6):
        z=flap_z(x,v)
        x=tip_x(z)-.0011
    return x

def blade_at(s,u,v):
    x=.074+(tip_span(v)-.074)*u
    return upper(s*x,v)

def profile_point(point,u,v,thickness,face):
    # Rounded leading edge and finite trailing edge. Surface offsets are
    # normal to the chord so that incidence does not change wall thickness.
    base=point(u,v)
    chord=point(u,1)-point(u,0)
    n=V((0,chord.z,-chord.y)).normalized()
    h=thickness*sqrt(v)*(1-v)*(2.52-.52*v)+.00093*v
    out=base+n*(h*face)
    # Keep the skin offset on the same side of the mirror at a rounded tip.
    if point==plane:
        weight=ease((abs(2*u-1)*SPAN-.381)/.235)
        out.x+=copysign(weight,base.x)*(wall(out.z,out.y)-wall(base.z,base.y))
    elif point==flap:
        out.x+=copysign(ease((abs(2*u-1)*SPAN-.35)/.266),base.x)*(wall(out.z,out.y)-wall(base.z,base.y))
    return out

def solid_foil(name,point,top,bottom,direction,span,chord,thick,art=None):
    # Weld the leading edge, trailing wall and end caps. Normals stay
    # continuous around the leading edge and split at the trailing bevel.
    m=steps(span,int(span*.64),int(span*.36))
    n=steps(chord,int(chord*.65),max(8,int(chord*.365)))
    row=2*n+1
    pts=[];faces=[];ids=[];coords=[]
    for j in range(row):
        high=j<=n
        v=(1-cos(pi*(j if high else row-j)/n))*.5
        for i in range(m+1):
            u=i/m
            p=profile_point(point,u,v,thick,.55 if high else -.45)
            pts.append(p)
            coords.append(art(u,v) if high and art else (p.x*5.6,p.z*5.6))
    for j in range(row):
        a=j*(m+1);b=(j+1)%row*(m+1)
        for i in range(m):
            faces.append((a+i,a+i+1,b+i+1,b+i))
            ids.append(0 if j<n else 2 if j==n else 1)
    for end in (0,m):
        for j in range(n):
            ring=[j,j+1,row-j-1]+([row-j] if j else [])
            if end:ring.reverse()
            faces.append(tuple(k*(m+1)+end for k in ring));ids.append(2)
    obj=mesh(name,top,pts,faces,coords,flip=direction>0)
    data=obj.data
    data.materials.append(mats[bottom]);data.materials.append(mats['Satin'])
    data.polygons.foreach_set('material_index',ids)
    data.polygons.foreach_set('use_smooth',[i!=2 for i in ids])
    for edge in data.edges:
        j,i=divmod(edge.vertices[0],m+1);k,l=divmod(edge.vertices[1],m+1)
        if (i==l and i in (0,m)) or (j==k and j in (n,n+1)):edge.use_edge_sharp=True
    data.update()
    return obj

def plane(u,v):return mainplane((2*u-1)*SPAN,v)
def flap(u,v):return middle((2*u-1)*SPAN,v)
solid_foil('Front • dished nickel mainplane',plane,'Nickel','Carbon',1,168,36,.021)
solid_foil('Front • intermediate flap',flap,'Signal','Ruby',1,152,30,.011)
pipe('Mainplane • composite leading edge','Carbon',[plane(i/168,0) for i in range(169)],.0078,steps(14,9,6),flat=1.11)
# Polished narrow aluminium strip bounded by carbon edges on the flap.
def lowerLip(u,v):
    p=flap(u,0)
    q=p+V((0,-.004-.019*v,-.002-.011*v-.00028*sin(pi*v)))
    q.x+=copysign(ease((abs(2*u-1)-.8)/.2),p.x)*(wall(q.z,q.y)-wall(p.z,p.y))
    return q
grid('Flap • lower flange','Silver',steps(168,102,64),6,lowerLip,aim=(0,0,-1))
for v in (0,1):
    pipe('Flap • carbon fold','Enamel',[lowerLip(i/168,v) for i in range(169)],.0041,9)
for s in sides:
    for x,w in [(.392,.071),(.556,.060)]:
        grid('Flap • gap separator','Satin',steps(12,7,4),4,
          lambda u,v:lowerLip(.5+s*(x+w*u)/(2*SPAN),v)+V((0,0,-.00084)),aim=(0,0,-1))
    def blade(u,v):return blade_at(s,u,v)
    solid_foil('Front • Emirates cascade '+side(s),blade,'Markings','Ruby',s,104,34,.0105,
               lambda u,v:tile('Front',.04+.892*u if s<0 else 1.072-.914*u,.085+1.154*v))
    # The downstream tail of the middle flap projects under the lip of the
    # next element. Only a slim adjuster bridges the open slot on each side.
    x=s*.267
    foot=profile_point(flap,.5+x/(2*SPAN),.526,.011,.55)
    head=upper(x,.245)
    tab=[(foot.z,foot.y-.001),(foot.z+.025,foot.y-.006),
         (head.z+.012,head.y-.006),(head.z+.004,head.y+.001),
         (head.z-.027,head.y-.013),(foot.z+.012,foot.y+.012)]
    slab('Flap • gap adjuster','Titanium',tab,x,.0024,chamfer=.00064)
    rivet((x,foot.y+.004,foot.z+.011),0,s,.0026)
    # The inner blade root attaches to a short rib under the nose.
    def shoe_rib(t,q):
        edge=upper(s*.074,t)
        return edge+V((-s*.028*q,.013*q+.008*sin(pi*q),-.002*q))
    for offset,face in ((0,1),(-.004,-1)):
        grid('Flap • inboard socket','Ruby',steps(20,12,7),7,
             lambda t,q:shoe_rib(t,q)+V((0,offset,0)),aim=(s,face,0))
    for t in (0,1):
        pipe('Socket • hem','Enamel',[shoe_rib(t,i/12) for i in range(13)],.0027,7)

def make_fence(s):
    # One closed endplate. The vertical web continues up past the flap,
    # with a thick rounded edge and a short steeper step at the front.
    # The 11.2 mm wide upright broadens into the forward shoulder.
    zs=[]
    for a,b in zip(RAIL,RAIL[1:]):
        n=max(1,ceil((b[0]-a[0])/steps(.0033,.005,.009)))
        zs.extend(lerp(a[0],b[0],j/n) for j in range(n))
    zs.append(RAIL[-1][0])
    rise=steps(46,32,19)
    arc=steps(16,10,6)
    span=rise+arc
    cycle=span*2
    pts=[];coords=[];faces=[];slots=[]
    artwork=panel('End',s,-2.642,-2.233,.178,.326)
    def rim(z):
        hi,lo=sample(RAIL,z)
        return hi-RIM_RISE,lo+.002
    def vertex(x,y,z):
        p=V((s*x,y,z))
        pts.append(p);coords.append(artwork(p,0,0))
    for z in zs:
        hi,lo=rim(z)
        for j in range(rise):
            y=lerp(lo,hi,j/rise)
            vertex(wall(z,y),y,z)
        for j in range(arc):
            a=pi*j/arc
            vertex(wall(z,hi)+wall_width(z,hi)*.5*(1.-cos(a)),hi+RIM_RISE*sin(a),z)
        for j in range(rise):
            y=lerp(hi,lo,j/rise)
            vertex(wall(z,y)+wall_width(z,y),y,z)
        for j in range(arc):
            a=pi*j/arc
            vertex(wall(z,lo)+wall_width(z,lo)*.5*(1.+cos(a)),lo-.002*sin(a),z)
    def add(f,material=0):
        faces.append(f);slots.append(material)
    for i in range(len(zs)-1):
        for j in range(cycle):
            a=i*cycle+j;b=i*cycle+(j+1)%cycle
            f=(a,a+cycle,b+cycle,b)
            # Only the lower exterior carries the Mobil artwork. The mirror,
            # cap, both edges and the exposed upright have no colour map.
            exterior=span<=j<span+rise and min(pts[k].y for k in f)<.307
            add(f,int(exterior))
    # Cap the exposed ends with quads through the web and triangle fans
    # across the two half-round edges. The centres are inside each arc.
    smooth=len(faces)
    for start,reverse in ((0,False),((len(zs)-1)*cycle,True)):
        def cap(*ids):
            add(tuple(start+k for k in (ids[::-1] if reverse else ids)))
        for j in range(rise):
            cap(j,j+1,cycle-arc-j-1,cycle-arc-j)
        for base in (rise,span+rise):
            for j in range(1,arc):
                cap(base,base+j,(base+j+1)%cycle)
    obj=mesh('Side fence • polished face '+side(s),'WingMirror',pts,faces,coords,flip=s<0)
    data=obj.data
    data.materials.append(mats['Markings'])
    data.polygons.foreach_set('material_index',slots)
    data.polygons.foreach_set('use_smooth',[i<smooth for i in range(len(faces))])
    for edge in data.edges:
        i,j=edge.vertices
        if i//cycle==j//cycle and i//cycle in (0,len(zs)-1):edge.use_edge_sharp=True
    data.update()
    # The outer print is the only textured part of this watertight mesh.
    # Remove texture coordinates on all the chrome faces.
    uv=data.uv_layers.active.data
    for poly in data.polygons:
        if not poly.material_index:
            for loop in poly.loop_indices:uv[loop].uv=(0.,0.)
    # Fit the dark mounting strip to the actual edge of the foil, including
    # its leading radius. No trim protrudes over the top of the chrome.
    def strip(t,q):
        p=profile_point(lambda u,v:blade_at(s,u,v),1,t,.0105,.55)
        e=V((s*(tip_x(p.z)+.00015),p.y+.0016,p.z))
        return (p+V((-s*.0022,.00008,-.00008))).lerp(e,q)+V((0,.00055*sin(pi*q),-.00045*sin(pi*q)))
    grid('Side fence • root seal','Enamel',steps(66,44,20),6,strip,aim=(-s,1,0))
    # A closed gasket wraps the actual tip of the middle element. A
    # continuation down the flange stops daylight showing at the joint.
    end=(s+1)*.5
    def gasket(u,v):
        edge=flap(end,v)
        x=lerp(abs(edge.x)-.00038,wall(edge.z,edge.y)+.00024,u)
        return V((s*x,edge.y+.00026*u,edge.z))
    solid_foil('Side fence • middle seal '+side(s),gasket,'Enamel','Enamel',s,5,30,.01138)
    seam=[flap(end,0)]+[lowerLip(end,i/12) for i in range(13)]
    pipe('Side fence • flange seal '+side(s),'Enamel',
         [pt+V((s*.00058,0.,-.00048)) for pt in seam],.00148,steps(12,8,6))
    # Seat the lower wing in the curved foot of the side plate. Keep
    # the dark joint on the actual intersection as the saddle flares.
    def seat_edge(t):
        p=profile_point(plane,end,t,.021,.55)
        return V((s*(wall(p.z,p.y)-.00016),p.y+.00032,p.z))
    n=steps(86,62,42)
    pipe('Mainplane • seat seal '+side(s),'Enamel',
         [seat_edge(.008+.977*i/n) for i in range(n+1)],.00134,steps(12,8,6))
    if DETAIL:
        # Countersunk fasteners at the base and on the side of the web.
        for z,y in ((-2.605,.286),(-2.599,.209),(-2.283,.224),(-2.371,.275)):
            loc=V((s*(wall(z,y)+PLATE_WIDTH),y,z))
            dz=wall(z+.0005,y)-wall(z-.0005,y)
            dy=wall(z,y+.0005)-wall(z,y-.0005)
            normal=V((s*.001,-dy,-dz)).normalized()
            rod('Endplate • flush screw','Steel',loc-.0019*normal,loc+.00042*normal,.0032,steps(16,9,6))
            rod('Endplate • hex recess','Enamel',loc+.00042*normal,loc+.00051*normal,.0012,6)
        z=-2.346
        y=sample(RAIL,z)[0]
        point=V((s*(inside(z)+.5*PLATE_WIDTH),y,z))
        normal=V((0.,1.,-.102)).normalized()
        rod('Side fence • top countersink','Satin',point-.0013*normal,point+.00015*normal,.0021,steps(28,12,7))
        rod('Side fence • recess','Blackout',point+.00015*normal,point+.00019*normal,.00138,steps(16,9,6))
