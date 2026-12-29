"""Blender 5.x non-interactive model builder. See README for invocation.
Coordinates in metres: X driver's right, Y up, Z rearward (as in Three.js).
The authoring helpers convert to Blender's Z-up space before writing meshes.
"""
import bpy, json, os, sys, time, itertools
from math import *
from pathlib import Path
from mathutils import Vector, Matrix, geometry
from functools import lru_cache
from contextlib import contextmanager

SRC=Path(__file__).resolve().parent
ROOT=SRC.parent
r=ROOT
TEX=ROOT.parent/'RB22/textures'
LOD=int(os.getenv('RB14_LOD',2))
DETAIL=LOD>0
FINE=LOD==2
START=time.monotonic()
if not bpy.app.background:
    raise RuntimeError('Run the builder in a new Blender background process. See README.md.')
if LOD not in (0,1,2):raise ValueError('RB14_LOD must be 0, 1 or 2')
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.unit_settings.scale_length=1
scene.name='Aston Martin Red Bull Racing | 2018'
V=Vector
sides=(-1,1)
FZ,RZ=-1.775,1.775
FX,RX=.8475,.7975
RAD=.335
def side(s):return 'L' if s<0 else 'R'
def sat(u):return min(1,max(0,u))
def ease(u):u=sat(u);return u*u*(3-2*u)
def lerp(a,b,u):return a+(b-a)*u
def sp(x,n):return copysign(abs(x)**n,x) if abs(x)>1e-8 else 0.
def steps(a,b,c):return (c,b,a)[LOD]
def sample(stations,z):
    """Shape-preserving cubic interpolation of measured longitudinal stations."""
    if z<=stations[0][0]:return stations[0][1:]
    if z>=stations[-1][0]:return stations[-1][1:]
    i=0
    while stations[i+1][0]<z:i+=1
    a,b=stations[i],stations[i+1]
    c,d=stations[max(0,i-1)],stations[min(i+2,len(stations)-1)]
    h=b[0]-a[0];u=(z-a[0])/h
    def blend(x,y):return 2*x*y/(x+y) if x*y>0 else 0
    def hermite(j):
        m=(b[j]-a[j])/h
        l=blend(m,(a[j]-c[j])/(a[0]-c[0])) if a!=c else m
        r=blend(m,(d[j]-b[j])/(d[0]-b[0])) if b!=d else m
        return lerp(a[j],b[j],ease(u))+h*u*(1-u)*(l*(1-u)-r*u)
    return tuple(hermite(j) for j in range(1,len(a)))
def cat(pts,i):
    i=max(0,min(len(pts)-1.000001,i));n=int(i);u=i-n
    a,b,c,d=(V(pts[max(0,min(j,len(pts)-1))]) for j in (n-1,n,n+1,n+2))
    return .5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u**3)
def path(pts,n=None):
    n=n or steps(5,3,1)
    return [cat(pts,i/n) for i in range(n*(len(pts)-1))]+[V(pts[-1])]
def linear(h):
    return tuple((v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in bytes.fromhex(h) for v in [v/255])+(1.,)
mats={}
def material(key,color,metal=0,rough=.42,tex=None,coat=0,normal=None,micro=1,emit=0):
    m=bpy.data.materials.new(key);m.use_nodes=True
    m.diffuse_color=linear(color);m.metallic=metal;m.roughness=rough
    m.use_backface_culling=False
    nodes=m.node_tree.nodes;links=m.node_tree.links
    bs=nodes.get('Principled BSDF')
    bs.location=(100,270);nodes.get('Material Output').location=(500,260)
    bs.inputs['Base Color'].default_value=m.diffuse_color
    bs.inputs['Metallic'].default_value=metal
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Coat Weight'].default_value=coat
    bs.inputs['Coat Roughness'].default_value=.155
    if key in ('Nose','Body_L','Body_R','Navy'):
        bs.inputs['Specular IOR Level'].default_value=.285
    if emit:
        bs.inputs['Emission Color'].default_value=m.diffuse_color
        bs.inputs['Emission Strength'].default_value=emit
    def image(name,x,y,noncolor=False):
        node=nodes.new('ShaderNodeTexImage');node.location=(x,y)
        node.image=bpy.data.images.load(str(TEX/(name+'.png')),check_existing=True)
        if noncolor:node.image.colorspace_settings.name='Non-Color'
        node.label=name
        return node.outputs['Color']
    if tex:links.new(image(tex,-670,380),bs.inputs['Base Color'])
    if normal:
        norm=nodes.new('ShaderNodeNormalMap');norm.location=(-310,-220)
        norm.inputs['Strength'].default_value=micro
        links.new(image(normal+'_N',-660,-290,True),norm.inputs['Color'])
        links.new(norm.outputs['Normal'],bs.inputs['Normal'])
        if not (TEX/(normal+'_MR.png')).exists():
            links.new(image(normal+'_R',-660,45,True),bs.inputs['Roughness'])
    if tex and (TEX/(tex+'_MR.png')).exists():
        split=nodes.new('ShaderNodeSeparateColor');split.location=(-310,85)
        links.new(image(tex+'_MR',-665,58,True),split.inputs[0])
        links.new(split.outputs['Green'],bs.inputs['Roughness'])
        links.new(split.outputs['Blue'],bs.inputs['Metallic'])
    mats[key]=m
material('Navy','141c31',.18,.43,coat=.14)
material('Sun','ffca08',.06,.36,coat=.19)
material('Signal','f20f2c',.055,.43,coat=.12)
material('Lime','d3ed2a',.1,.34)
material('Duct','080a10',.1,.71)
material('Inconel','6d6572',.82,.38)
material('Cobalt','445ba2',.82,.26)
material('Carbon','ffffff',.29,.34,'Carbon',.19,'Carbon',.88)

material('Satin','1b1e26',.34,.37)
material('Shadow','080910',.015,.82)
material('Rubber','23242a',.03,.68)
material('Sidewall','ffffff',.01,.53)
material('Slick','ffffff',.02,.51)
material('Enamel','111421',.51,.26,coat=.28)
material('Teal','ffbd0b',.18,.24,coat=.39)
material('Oxblood','8f082f',.29,.26,coat=.3)
material('Aluminium','c5c6c5',.84,.275)
material('Graphite','464c57',.7,.32)
material('Steel','828898',.9,.23)
material('Titanium','9e7663',.81,.31)
material('Blue','102967',.61,.26)
material('Glass','b2ccda',.96,.081)
material('Rain','ff1724',.17,.24,emit=2.2)
material('Ruby','870e1e',.36,.27)
material('Amber','f5a606',.15,.34)
material('White','e8ebf0',.04,.46)
material('Nomex','161b34',0,.79)
material('Nomex1','ffffff',0,.75)
material('Glove1','ffffff',0,.78)
material('Microfibre','ffffff',0,.76,'Microfibre',0,'Microfibre',.71)
material('Leather','262633',0,.76)
material('Plank','886349',0,.72)
material('Visor','32256b',.82,.095,coat=.48)
material('Violet','152048',.34,.22,coat=.52)
material('Brake','433834',.58,.57)
def convert(p):return p[0],-p[2],p[1]
collections={}
def collection(key):
    if key not in collections:
        col=bpy.data.collections.new(key);scene.collection.children.link(col);collections[key]=col
    return collections[key]
def section(name):
    global current
    current=collection(name)
section('00  •  Moving assemblies')
groups={};origins={};parent='Chassis'
def group(key,center=(0,0,0),under=None):
    o=bpy.data.objects.new(key,None)
    o.empty_display_type='PLAIN_AXES';o.empty_display_size=.058
    current.objects.link(o)
    origins[key]=V(center)
    if under:o.parent=groups[under]
    o.location=convert(V(center)-origins.get(under,V((0,0,0))))
    groups[key]=o
    return o
group('RB14')
group('Chassis',under='RB14')
@contextmanager
def attach(key):
    global parent
    old=parent;parent=key
    try:yield
    finally:parent=old
def planeUV(axis,scale=8.22):
    i,j=((2,1),(0,2),(0,1))[axis]
    return lambda p,u,v:(p[i]*scale,p[j]*scale)
def mesh(name,mat,pts,faces,uv=None,smooth=True,flip=False):
    if flip:faces=[f[::-1] for f in faces]
    data=bpy.data.meshes.new(name)
    offset=origins[parent]
    data.from_pydata([convert(V(p)-offset) for p in pts],[],faces)
    data.materials.append(mats[mat])
    if smooth:data.polygons.foreach_set('use_smooth',[True]*len(faces))
    if uv:
        layer=data.uv_layers.new(name='UVMap')
        layer.uv.foreach_set('vector',[c for f in faces for i in f for c in uv[i]])
    data.update()
    obj=bpy.data.objects.new(name,data)
    current.objects.link(obj);obj.parent=groups[parent]
    return obj
def grid(name,mat,nu,nv,fn,uv=None,flip=False,aim=None,smooth=True):
    """i varies along U, j along V. aim gives an outside normal for open panels."""
    pts=[];faces=[];coords=[]
    if uv is None and mat=='Carbon':uv=planeUV(1)
    for j in range(nv+1):
        for i in range(nu+1):
            u,v=i/nu,j/nv
            p=fn(u,v)
            pts.append(p)
            if uv:coords.append(uv(p,u,v))
            idx=j*(nu+1)+i
            if j and i:faces.append((idx-nu-2,idx-nu-1,idx,idx-1))
    if aim:
        i=(nv//2)*(nu+1)+nu//2
        flip=(V(pts[i+1])-V(pts[i])).cross(V(pts[i+nu+1])-V(pts[i])).dot(V(aim))<0
    return mesh(name,mat,pts,faces,coords,smooth,flip)
def quad(name,mat,a,b,c,d,uv=None,aim=None,nu=1,nv=1):
    return grid(name,mat,nu,nv,lambda u,v:V(a).lerp(V(b),u).lerp(V(d).lerp(V(c),u),v),uv,aim=aim)
def block(name,mat,center,size,r=0,rot=None):
    sx,sy,sz=[v/2 for v in size]
    pts=[]
    for x,y,z in itertools.product((-sx,sx),(-sy,sy),(-sz,sz)):
        p=V((x,y,z));pts.append(V(center)+(rot@p if rot else p))
    f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    obj=mesh(name,mat,pts,f,None,False)
    if mat=='Carbon':
        data=obj.data;layer=data.uv_layers.new(name='UVMap')
        for poly,axis in zip(data.polygons,[0,0,1,1,2,2]):
            for li in poly.loop_indices:
                layer.uv[li].vector=planeUV(axis)(pts[data.loops[li].vertex_index],0,0)
    if r and DETAIL:
        bevel=obj.modifiers.new('Machined radius','BEVEL')
        bevel.width=min(r,min(size)*.46);bevel.segments=3 if FINE else 2
        bevel.harden_normals=True
    return obj
def oval(name,mat,p,dims,n=None,rot=None,uv=None):
    n=n or steps(24,16,8)
    def fn(u,v):
        t=2*pi*u;a=pi*(v-.5)*.9998
        q=V((dims[0]*cos(t)*cos(a),dims[1]*sin(a),dims[2]*sin(t)*cos(a)))
        return V(p)+(rot@q if rot else q)
    if mat=='Carbon' and uv is None:
        # Follow the circumference and the meridian around rounded shells.
        rx,ry,rz=dims
        run=pi*(3*(rx+rz)-sqrt((3*rx+rz)*(rx+3*rz)))
        arch=.5*pi*(ry+.5*(rx+rz))
        uv=lambda p,u,v:(8.22*run*u,8.22*arch*v)
    return grid(name,mat,n,n//2,fn,uv,flip=True)
def pipe(name,mat,points,r,n=None,flat=1,ref=(0,1,0),closed=False,cap=True,uv=None):
    """Parallel transport the section frame along a rail. Radius can taper."""
    n=n or steps(14,9,5)
    pp=[V(p) for p in points]
    if closed:pp=pp+[pp[0]]
    frames=[];pts=[];faces=[];coords=[]
    a=V(ref);length=0
    for i,pt in enumerate(pp):
        tangent=(pp[i+1 if i+1<len(pp) else (1 if closed else i)]-pp[i-1 if i or not closed else -2] if i or closed else pp[1]-pp[0]).normalized()
        if abs(tangent.dot(a))>.99:a=tangent.orthogonal().normalized()
        a=(a-tangent*a.dot(tangent)).normalized()
        b=tangent.cross(a).normalized()
        rad=r[i%len(r)] if isinstance(r,(list,tuple)) else r
        if i:length+=(pt-pp[i-1]).length
        # An ellipse has nonuniform arc length. Keep a real, unwrapped
        # distance around the circumference, including both sides of its seam.
        if mat in ('Carbon','Microfibre'):
            arc=[0.]
            for j in range(n):
                t0=tau*j/n;t1=tau*(j+1)/n
                arc.append(arc[-1]+hypot(flat*(cos(t1)-cos(t0)),sin(t1)-sin(t0)))
            frames.append((length,rad,arc))
        for j in range(n):
            t=2*pi*j/n
            p=pt+rad*(a*cos(t)*flat+b*sin(t))
            pts.append(p)
            if uv and not frames:coords.append(uv(p,i/(len(pp)-1),j/n))
            if i:
                l=i*n+j;k=i*n+(j+1)%n
                faces.append((l-n,k-n,k,l))
    if not closed and cap:
        faces.extend([tuple(range(n))[::-1],tuple(range(len(pts)-n,len(pts)))])
    obj=mesh(name,mat,pts,faces,coords)
    if frames:
        # A shared geometric vertex at the join has two UV coordinates.
        # The cap uses a radial projection on its own two-dimensional island.
        data=obj.data
        layer=data.uv_layers.new(name='UVMap')
        rings=[]
        for i,(length,rad,arc) in enumerate(frames):
            if uv:
                ring=[uv(pts[i*n+(j%n)],i/(len(pp)-1),j/n) for j in range(n+1)]
            else:
                ring=[(length*7,rad*t*7) for t in arc]
            rings.append(ring)
        loops=[]
        for i in range(1,len(pp)):
            a,b=rings[i-1],rings[i]
            for j in range(n):
                loops.extend((*a[j],*a[j+1],*b[j+1],*b[j]))
        if not closed and cap:
            for i,order in ((0,reversed(range(n))),(-1,range(n))):
                size=frames[i][1]*(8.22 if mat=='Carbon' else 9.6)
                for j in order:
                    t=tau*j/n
                    loops.extend((.5+flat*size*cos(t),.5+size*sin(t)))
        layer.uv.foreach_set('vector',loops)
    if not closed and cap:
        for poly in obj.data.polygons[-2:]:
            poly.use_smooth=False
        for e in obj.data.edges:
            a,b=e.vertices
            if max(a,b)<n or min(a,b)>=len(pts)-n:e.use_edge_sharp=True
    return obj
def rod(name,mat,a,b,r,n=None,**kw):return pipe(name,mat,[a,b],r,n,**kw)
def slab(name,mat,profile,z,thickness,axis=0,uv=None,chamfer=0):
    # Profile axes: (longitudinal, vertical) for a side blade;
    # (transverse, longitudinal) for a flat tray; (transverse, vertical) for bulkheads.
    pts=[]
    for h in [z-thickness/2,z+thickness/2]:
        for x,y in profile:pts.append(((h,y,x),(x,h,y),(x,y,h))[axis])
    n=len(profile)
    faces=[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    area=sum(profile[i-1][0]*p[1]-profile[i-1][1]*p[0] for i,p in enumerate(profile))
    wrap_edges=not uv and mat=='Carbon'
    if wrap_edges:uv=planeUV(axis)
    obj=mesh(name,mat,pts,faces,[uv(p,0,0) for p in pts] if uv else None,False,(area>0)==(axis!=2))
    if wrap_edges:
        # Two planar faces and a separate continuous band around the lip.
        # Projecting both heights onto the face would collapse the entire
        # edge to a line, visible in particular above the shift lights.
        layer=obj.data.uv_layers.active
        run=0.
        for i,poly in enumerate(obj.data.polygons[2:]):
            end=run+dist(profile[i],profile[(i+1)%n])
            for li in poly.loop_indices:
                k=obj.data.loops[li].vertex_index
                layer.uv[li].vector=(8.22*(run if k%n==i else end),8.22*thickness*(k//n))
            run=end
    if chamfer and DETAIL:
        m=obj.modifiers.new('Edge fillet','BEVEL');m.width=chamfer;m.segments=steps(3,2,1)
    return obj
def disk(name,mat,center,r,axis=0,uv=None,n=None,sign=1):
    n=n or steps(40,24,12)
    pts=[V(center)];faces=[]
    for i in range(n):
        a=i*tau/n;x=r*cos(a);y=r*sin(a)
        pts.append(V(center)+V(((0,y,x),(x,0,y),(x,y,0))[axis]))
        faces.append((0,i+1,(i+1)%n+1))
    return mesh(name,mat,pts,faces,[uv(p,0,0) for p in pts] if uv else None,False,(sign>0)==(axis!=2))
def part(filename):exec(compile((SRC/filename).read_text(),str(SRC/filename),'exec'),globals())
def shader(key):
    return next(n for n in mats[key].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def setp(key,**kw):
    bs=shader(key)
    for n,val in kw.items():bs.inputs[n.replace('_',' ')].default_value=val
def lacquer(key,strength,r,ior=1.49):
    setp(key,Coat_Weight=strength,Coat_Roughness=r,Coat_IOR=ior)
material('Black','13171c',.35,.34)
material('Forged','1f2026',.66,.262,coat=.35)
material('Bead','182960',.41,.264,coat=.67)
material('Ti oxide','b3a196',.84,.24)
"""Geometry drivers remain active on opening the native Blender scene."""
import importlib.util
root=groups['RB14']
root.empty_display_size=.37
for key,lo,hi,label in [('Steer',-18,18,'Steering angle, degrees'),('Roll',-36000,36000,'Wheel rotation, degrees'),('Aero',0,1,'DRS'),('Brake',0,1,'Brake pedal and rain cluster'),('Throttle',0,1,'Throttle pedal'),('Upshift',0,1,'Right paddle'),('Downshift',0,1,'Left paddle'),('Service',0,1,'Slide wheels outwards to see rotors and calipers')]:
    root[key]=0.
    root.id_properties_ui(key).update(min=float(lo),max=float(hi),description=label)
def drive(node,field,index,expr,**targets):
    target=groups[node] if isinstance(node,str) else node
    driver=(target.driver_add(field,index) if index is not None else target.driver_add(field)).driver
    for symbol,key in targets.items():
        if key=='Rack pull':
            import re
            expr=re.sub(r'\b'+symbol+r'\b','0',expr)
            continue
        var=driver.variables.new();var.name=symbol;var.type='SINGLE_PROP'
        var.targets[0].id=root;var.targets[0].data_path='["'+('Aero' if key=='Flap' else key)+'"]'
    driver.expression=expr
