"""Machined concentric galleries. Batches are kept independent by material and by architectural element."""
from setup import *
from mathutils import Matrix,Vector,Euler
import bpy as b
from collections import defaultdict
from functools import lru_cache
scene=b.context.scene
def color(s):
    return tuple((int(s[j:j+2],16)/255/12.92 if int(s[j:j+2],16)/255<=.04045 else ((int(s[j:j+2],16)/255+.055)/1.055)**2.4) for j in (0,2,4))
def link(o,col):col.objects.link(o);return o
def collection(name):
    g=b.data.collections.new(name)
    scene.collection.children.link(g);return g
materials={}
spec={}
def mat(key,h,rough=.32,metal=0,glow=0,grain=None):
    m=materials[key]=b.data.materials.new(key)
    m.use_nodes=True;m.diffuse_color=(*color(h),1)
    t=m.node_tree;bs=t.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=m.diffuse_color
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    if glow:
        bs.inputs['Emission Color'].default_value=m.diffuse_color
        bs.inputs['Emission Strength'].default_value=glow
        m.cycles.emission_sampling='NONE'
    if grain:
        coord=t.nodes.new('ShaderNodeTexCoord');coord.location=(-1100,120)
        scale=t.nodes.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.location=(-900,120)
        scale.inputs[1].default_value=grain[0]
        noise=t.nodes.new('ShaderNodeTexNoise');noise.location=(-660,120)
        noise.inputs['Scale'].default_value=1;noise.inputs['Detail'].default_value=3.5
        noise.inputs['Roughness'].default_value=.57
        r=t.nodes.new('ShaderNodeMapRange');r.location=(-355,235)
        r.inputs[3].default_value=rough-grain[1];r.inputs[4].default_value=rough+grain[1]
        bump=t.nodes.new('ShaderNodeBump');bump.location=(-364,-85)
        bump.inputs['Distance'].default_value=grain[2]
        bump.inputs['Strength'].default_value=.26
        for fr,to in [(coord.outputs['Object'],scale.inputs[0]),(scale.outputs[0],noise.inputs['Vector']),(noise.outputs[0],r.inputs[0]),(noise.outputs[0],bump.inputs['Height']),(bump.outputs[0],bs.inputs['Normal']),(r.outputs[0],bs.inputs['Roughness'])]:t.links.new(fr,to)
    spec[key]=dict(hex=h,rough=rough,metal=metal,glow=glow)
mat('Onyx','191d24',.216,.14,grain=((4,4,4),.061,.00018))
mat('Slate','303138',.335,.08,grain=((13,13,13),.108,.00027))
mat('Shadow','101218',.43,.1)
mat('Carbon','22242b',.335,.31,grain=((18,18,130),.15,.00016))
mat('Baffle','363841',.31,.52,grain=((14,14,110),.17,.0002))
mat('Graphite','515760',.24,.80,grain=((12,12,155),.125,.0002))
mat('Bronze','ac7953',.31,.86,grain=((6,6,140),.14,.00023))
mat('Champagne','e7be86',.235,.78,grain=((4,4,125),.119,.00013))
mat('Silver','c4c9cd',.25,.88)
mat('Turntable','4c4d54',.325,.16,grain=((30,30,30),.11,.00014))
mat('Crown','252327',.294,.15,grain=((13,13,13),.1,.00021))
mat('Brass type','fcdeb2',.26,.52,.52)
mat('Inlay','e6e2d9',.27,.29,.24)
mat('Indirect','ffcc8f',.35,.0,3.4)
mat('Fibre','ffe4bd',.38,.0,8.0)
mat('Diffuser','f1f6ff',.36,.0,4.9)
mat('Amber','ffad56',.4,.05,1.75)
mat('Daylight','9cbbef',.4,.05,1.3)
mat('Window','0d172f',.20,.3,.6)
mat('Seal','141619',.41,.26)
batches=defaultdict(lambda:[[],[]])
zone='Shell'
def section(s):
    global zone
    zone=s
def add(material,v,f):
    verts,faces=batches[(zone,material)]
    base=len(verts);verts.extend(v)
    faces.extend(tuple(base+k for k in face) for face in f)
cube=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(m,pos,dims,angle=0):
    t=radians(angle);c=cos(t);s=sin(t);x,y,z=pos
    w,d,h=(v/2 for v in dims)
    add(m,[(x+u*c-v*s,y+v*c+u*s,z+k) for k in [-h,h] for u,v in [(-w,-d),(w,-d),(w,d),(-w,d)]],cube)
def rib(m,a,r,z,w,d,h,turn=0):box(m,radial(a,r,z),(w,d,h),turn-a)
def arc(m,r1,r2,z1,z2,a=-46,d=46,o=(0,0),seg=None):
    # Quads on a lathed profile. The tangential direction is clockwise.
    n=seg or max(2,round((d-a)*max(.68,min(1.5,r2/20))))
    xx,yy=o
    v=[];f=[]
    for j in range(n+1):
        t=radians(a+(d-a)*j/n);sx,cy=sin(t),cos(t)
        for r,z in [(r1,z1),(r2,z1),(r2,z2),(r1,z2)]:v.append((xx+r*sx,yy+r*cy,z))
        if j==n:break
        k=j*4
        for i in range(4):f.append((k+i,k+4+i,k+4+(i+1)%4,k+(i+1)%4))
    if d-a<359.99:f.extend([(0,1,2,3),(n*4+3,n*4+2,n*4+1,n*4)])
    add(m,v,[face[::-1] for face in f])
def disc(m,pos,r,h,seg=192):
    x,y,z=pos
    v=[(x+r*cos(tau*j/seg),y+r*sin(tau*j/seg),z+k) for k in [-h,0] for j in range(seg)]
    f=[(j,(j+1)%seg,(j+1)%seg+seg,j+seg) for j in range(seg)]
    f.append(tuple(reversed(range(seg))));f.append(tuple(range(seg,2*seg)))
    add(m,v,f)
@lru_cache
def font(style):
    return b.data.fonts.load('/System/Library/Fonts/Supplemental/'+style+'.ttf')
def text(m,title,pos,height,angle=0,flat=False,style='Arial Bold',spacing=1.06,thick=.003,limit=0):
    curve=b.data.curves.new('Lettering','FONT')
    curve.font=font(style);curve.body=title;curve.size=1
    curve.align_x='CENTER';curve.align_y='CENTER';curve.space_character=spacing
    curve.resolution_u=6
    mesh=b.data.objects.new('Proof',curve);scene.collection.objects.link(mesh)
    b.context.view_layer.update()
    scale=height/max(.001,mesh.dimensions.y)
    curve.extrude=thick/scale/2
    curve.bevel_depth=min(.003,thick*.22)/scale
    curve.bevel_resolution=1 if thick>.01 else 0
    mesh.scale=(min(scale,limit/max(.001,mesh.dimensions.x)) if limit else scale,scale,scale)
    mesh.location=pos;mesh.rotation_euler=(0 if flat else pi/2,0,radians(angle))
    b.context.view_layer.update()
    evaluated=mesh.evaluated_get(b.context.evaluated_depsgraph_get())
    data=evaluated.to_mesh();matrix=mesh.matrix_world.copy()
    add(m,[tuple(matrix@v.co) for v in data.vertices],[tuple(p.vertices) for p in data.polygons])
    evaluated.to_mesh_clear()
    b.data.objects.remove(mesh,do_unlink=True);b.data.curves.remove(curve)
def flush():
    for (area,name),(verts,faces) in batches.items():
        me=b.data.meshes.new(area+' / '+name);me.from_pydata(verts,[],faces);me.update()
        me.materials.append(materials[name])
        obj=link(b.data.objects.new(me.name,me),shell)
        if name in ('Graphite','Champagne','Silver','Bronze','Baffle','Turntable','Crown','Carbon','Slate'):
            mod=obj.modifiers.new('Edge catch','BEVEL')
            mod.width=.007 if name in ('Slate','Carbon','Turntable','Crown') else .0023
            mod.segments=2;mod.limit_method='ANGLE';mod.angle_limit=.50;mod.harden_normals=True
        if spec[name]['glow']>1:obj.visible_shadow=False
    batches.clear()
def floor():
    section('01  •  Black basalt')
    disc('Onyx',(0,0,0),44,.33,256)
    for j in range(-13,14):
        box('Seal',(j*2.6,2,.0007),(.006,60,.001))
        box('Seal',(0,j*2.6,.0009),(70,.006,.001))
    for r in [5.5,12.5,12.59,14.9,17.59]:
        arc('Bronze',r,r+.018,.001,.0026,-87,87)
    for a in (-41,41):
        rib('Bronze',a,14,.002,.025,7.25,.002)
    for ri,ro,top in [(18.2,27.72,1.36),(27.70,39.4,3.16)]:
        section('02  •  Promenade '+str(top))
        base=0 if top<2 else 1.36
        arc('Carbon',ri+.10,ro,base,top-.12)
        arc('Shadow',ri+.031,ri+.13,top-.225,top-.065)
        arc('Indirect',ri+.022,ri+.042,top-.173,top-.131)
        arc('Graphite',ri-.06,ri+.11,top-.119,top-.066)
        arc('Slate',ri-.08,ro,top-.085,top)
        arc('Champagne',ri-.086,ri-.068,top-.056,top-.042)
        arc('Bronze',ri+.195,ri+.22,top,top+.002)
        arc('Graphite',ri+.017,ri+.24,base+.016,base+.094)
        arc('Amber',ri+.021,ri+.041,base+.102,base+.117)
        for i in range(-23,24):
            rib('Baffle',i*2,ri+.073,(top+base-.14)*.5,.026,.062,top-base-.421)
            if i%2==0:rib('Seal',i*2,(ri+ro)/2,top+.0005,.009,ro-ri-.48,.001)
        for sign in (-1,1):
            a,d=sorted([sign*46,sign*54])
            # Recessed lights on each individual stair nosing.
            steps=8 if top<2 else 11
            for j in range(steps):
                t=base+(top-base)*(j+1)/steps
                front=ri-(steps-1-j)*.355
                back=front+.355 if j<steps-1 else ro
                arc('Baffle',front,back,base,t,a,d)
                arc('Fibre',front-.006,front,t-.052,t-.038,a+.34,d-.34)
            rib('Graphite',sign*54.12,(ri+ro)/2,top/2,.12,ro-ri,top+.08)
def pads():
    for i,c in enumerate(cars):
        section('03  •  '+c['key'].upper())
        x,y,z=centre(c);a=c['angle'];r=c['r']
        radius=3.52 if not i else (2.90 if c["z"]<1 else 3.014 if i<=5 else 3.307)
        h=.25 if not i else .17
        disc('Shadow',(x,y,z-.067),radius-.132,h-.064)
        def ring(m,d,w,lo,hi,st=0,en=360):
            arc(m,radius+d-w,radius+d,z+lo,z+hi,st,en,(x,y),192 if en-st==360 else None)
        ring('Graphite',-.09,.085,-h+.01,-h+.046)
        ring('Fibre' if not i else 'Indirect',-.08,.064,-h+.046,-.09 if i else -.119)
        ring('Bronze',-.026,.075,-.091,-.066)
        disc('Graphite',(x,y,z-.014),radius,.062)
        ring('Champagne',.001,.026,-.034,-.022)
        disc('Crown' if not i else 'Turntable',(x,y,z),radius-.041,.018)
        ring('Bronze',-.113,.014,-.001,.0008)
        if not i:
            ring('Champagne',-.167,.008,0,.001)
            ring('Bronze',.225,.023,-h,-h+.003)
            ring('Bronze',.945,.036,-h,-h+.003)
            for j in range(120):
                t=j*3;size=.157 if j%5==0 else .055
                px,py,_=radial(t,radius+.254+size/2,0)
                box('Champagne' if j%5==0 else 'Bronze',(x+px,y+py,z-h+.003),(.014,size,.002),-t)
        # Inlaid lettering stays below the suspension line.
        v=r-radius-.55
        key='Lacquer '+c['key'];mat(key,c['color'],.26,.23,.18)
        rib('Graphite',a,v,z-h+.005,3.32,.76,.009)
        rib('Shadow',a,v,z-h+.010,3.29,.728,.006)
        rib(key,a,v+.331,z-h+.014,3.28,.041,.004)
        name=c['name']+('   /   '+c['variant'] if c['team']=='Audi' else '')
        text('Inlay',name,radial(a,v+.061,z-h+.018),.205,-a,True,'DIN Alternate Bold',1.15,limit=3.08)
        text('Brass type',c['year']+'   /   '+c['team'].upper(),radial(a,v-.177,z-h+.018),.071,-a,True,'Arial Bold',1.36)
        if i and z>1:
            # Metallic lettering on the vertical face of the tier.
            if i>5:
                rib('Shadow',a,38.32,6.52,4.16,.18,1.17)
                rib('Bronze',a,38.206,6.52,4.09,.06,1.096)
                rib('Carbon',a,38.184,6.52,4.06,.072,1.064)
                rib(key,a,38.135,6.856,.66,.022,.043)
                text('Inlay',name,radial(a,38.10,6.457),.41,-a,style='DIN Alternate Bold',spacing=1.15,thick=.035,limit=3.75)
                continue
            rf=18.2 if i<=5 else 27.70
            lev=.649 if i<=5 else 2.174
            rib('Shadow',a,rf-.048,lev,3.08,.109,.66)
            rib(key,a,rf-.106,lev+.187,.49,.018,.025)
            text('Inlay',name,radial(a,rf-.115,lev-.034),.243,-a,style='DIN Alternate Bold',spacing=1.11,thick=.015,limit=2.82)
def pavilion():
    section('04  •  Colonnade')
    arc('Carbon',38.84,39.38,0,15,-57,57)
    # Satin vertical blades behind the six cars. The lights are recessed in a deeper reveal.
    for i in range(-185,186):
        a=i*.30
        rib('Baffle' if i%3 else 'Graphite',a,38.71,5.73,.062,.232,5.2,26*sin(radians(9*a)))
    for j in range(-4,5):
        a=13.6*j
        rib('Shadow',a,38.48,6.71,1.03,.58,7.1)
        for d in (-.5,.5):
            rib('Bronze',a+d,38.07,6.78,.112,.49,7.27)
        rib('Baffle',a,38.05,5.71,.39,.24,5.13)
        rib('Indirect',a,37.91,5.88,.038,.06,4.91)
    arc('Graphite',38.22,38.84,3.16,3.48,-55,55)
    arc('Amber',38.26,38.77,3.49,3.54,-55,55)
    arc('Graphite',37.47,39.,8.19,8.56,-56,56)
    arc('Indirect',37.444,37.73,8.238,8.283,-56,56)
    arc('Shadow',37.57,38.94,8.44,12.68,-56,56)
    arc('Bronze',37.55,37.59,8.69,8.73,-56,56)
    arc('Bronze',37.55,37.59,12.44,12.53,-56,56)
    # A pair of machined wings sweeps up from the fascia.
    for sign in (-1,1):
        for k in range(17):
            lo=14+k*.29;hi=54.5
            verts=[];faces=[]
            for j in range(91):
                u=j/90;t=sign*(lo+(hi-lo)*u)
                z=10.48+(k-8)*(.066+.083*sin(pi*u)**2)+.64*sin(2*pi*u-.60)
                r=37.39-.34*sin(pi*u)
                thick=.026+.02*sin(u*pi)
                verts.extend([radial(t,r+dr,z+dz) for dr,dz in ((0,0),(.055,0),(.055,thick),(0,thick))])
                if j:
                    for q in range(4):
                        n=4*(j-1);p=(q+1)%4
                        quad=(n+q,n+p,n+4+p,n+4+q);faces.append(quad if sign==1 else quad[::-1])
            add('Brass type' if k in (4,12) else ('Champagne' if k%2==0 else 'Bronze'),verts,faces)
    arc('Carbon',37.10,39.15,12.73,13.33,-56,56)
    arc('Fibre',37.08,37.43,12.796,12.846,-56,56)
    # Letterforms on a tangent plaque, with a fine recessed illuminated return.
    box('Carbon',(0,36.28,10.56),(17.98,.36,3.90))
    box('Bronze',(0,36.04,10.56),(17.82,.15,3.74))
    box('Shadow',(0,35.973,10.56),(17.77,.16,3.68))
    text('Brass type','VALE DOURADO',(0,35.831,10.90),1.12,0,style='Arial Bold',spacing=1.33,thick=.103,limit=15.9)
    text('Inlay','MOTOR GALLERY',(0,35.839,9.56),.282,0,style='Arial',spacing=1.82,thick=.048)
    for q in (-1,1):
        box('Champagne',(5.18*q,35.831,9.58),(3.55,.046,.037))
    section('05  •  Radial roof')
    disc('Carbon',(0,0,15.4),44,.55)
    for n in range(-36,37):
        a=n*2
        rib('Graphite',a,25.28,14.35,.144,26.74,.95)
        rib('Bronze',a,25.28,13.875,.079,26.74,.022)
        if n%4==0:rib('Diffuser',a,26.43,13.826,.088,22,.058)
    for r in (13.16,17.86,26.1,36.98):
        arc('Shadow',r,r+.61,13.17,14.84,-74,74)
        arc('Bronze',r-.018,r+.22,13.19,13.31,-74,74)
        arc('Diffuser',r+.14,r+.412,13.142,13.17,-74,74)
    # Concentric hanging luminaire above the concept.
    for r in [3.98,4.28,5.18]:
        arc('Graphite',r,r+.17,10.81,11.14,0,360,(0,cars[0]['r']),192)
        arc('Fibre' if r==4.28 else 'Diffuser',r+.028,r+.148,10.794,10.81,0,360,(0,cars[0]['r']),192)
        arc('Bronze',r-.005,r+.08,10.832,10.913,0,360,(0,cars[0]['r']),192)
    for i in range(12):
        x,y,z=radial(i*30,4.59,11.18)
        box('Graphite',(x,y+cars[0]['r'],z),(.092,1.52,.091),-30*i)
        box('Graphite',(x,y+cars[0]['r'],13),(.031,.031,3.65))
    section('06  •  Entry')
    # Reverse side of the room: a ribbed, facetted entrance screen and illuminated portals.
    for sign in (-1,1):
        rib('Baffle',sign*55,23.0,7.45,.65,32,14.9)
        for j in range(100):
            r=7.45+.31*j
            rib('Bronze' if j%6==0 else 'Graphite',sign*54.38,r,6.68,.287,.10,13.32)
            if j%12==4:rib('Diffuser',sign*53.90,r,6.68,.257,.079,13.32)
        rib('Shadow',sign*55,23,7.53,.95,32,.37)
        rib('Bronze',sign*55,23,7.36,1.02,32,.086)
        rib('Shadow',sign*55,23,12.79,.98,32,.65)
        rib('Indirect',sign*55,23,12.51,1.04,32,.078)
        box('Carbon',(sign*6.79,-.56,7.45),(.63,10.44,14.9))
        for j in range(24):
            box('Baffle',(sign*6.42,-5.55+.42*j,7.4),(.22,.14,14.8))
        for k in (.24,4.68,8.60,12.24):
            box('Indirect',(sign*6.26,-.565,k),(.10,10.42,.05))
    box('Shadow',(0,-5.78,7.45),(14.26,.4,14.9))
    for j in range(-13,14):
        box('Baffle',(j*.49,-5.43,8.73),(.13,.3,12.31),24)
    for a in (-1,1):
        box('Bronze',(2.23*a,-5.0,2.35),(.18,.88,4.72))
        box('Window',(1.05*a,-5.41,2.26),(2.09,.06,4.53))
        box('Graphite',(a*.155,-5.28,1.84),(.061,.15,1.83))
        box('Indirect',(2.12*a,-4.64,2.31),(.043,.08,4.57))
    box('Bronze',(0,-5.0,4.62),(4.65,.9,.22))
    box('Fibre',(0,-4.65,4.50),(4.28,.085,.06))
    text('Brass type','XIV',(0,-5.16,7.39),2.18,180,style='DIN Alternate Bold',spacing=1.1,thick=.08)
    text('Inlay','VALE DOURADO',(0,-5.16,5.63),.256,180,style='Arial Bold',spacing=1.47,thick=.04)
def build():
    global shell
    shell=collection('01   /   Architecture')
    floor();pads();pavilion();flush()
    return shell
