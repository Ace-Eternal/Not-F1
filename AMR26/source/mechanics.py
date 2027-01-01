"""Codex 2026-12-26 · 采用 W17 制动盘回转截面布局，尺寸均为毫米。"""
from math import sin,cos,tau
from collections import defaultdict
def finish_metal(name,color,metal=.82,rough=.3,coat=.0,lit=0):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    b=mat.node_tree.nodes.get('Principled BSDF')
    b.inputs[0].default_value=(*color,1)
    b.inputs['Roughness'].default_value=rough
    b.inputs['Metallic'].default_value=metal
    b.inputs['Coat Weight'].default_value=coat
    if lit:
        b.inputs['Emission Color'].default_value=(*color,1)
        b.inputs['Emission Strength'].default_value=lit
    mat.diffuse_color=(*color,1)
    return mat
ti=finish_metal('Turned titanium',(.343,.36,.388),.905,.256)
smoke=finish_metal('DLC • charcoal',(.059,.066,.078),.81,.292)
gold=finish_metal('Tempered Inconel',(.32,.185,.093),.858,.303)
blue=finish_metal('Thermal oxide',(.104,.107,.162),.78,.345)
shadow=finish_metal('Graphite • deep',(.006,.007,.009),.32,.52)
seal=finish_metal('Vulcanized shoulder',(.012,.013,.015),.01,.57)
carbonbrake=finish_metal('Carbon • rotor',(.055,.052,.049),.18,.55)
red=finish_metal('Rain • ruby',(.96,.004,.001),.035,.19,.65,3.2)
lens=finish_metal('Lens • garnet',(.135,.001,.002),.14,.17,.65,.045)
ceramic=finish_metal('Ceramic • zirconia',(.56,.526,.445),.19,.43)
# 将同一机械装配、同一着色器的紧固件合并，保留可独立驱动的父级。
batches=defaultdict(lambda:[[],[],[]])
X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
def revolve(name,parent,mat,center,axis,profile,n=40,smooth=True):
    verts,faces,shading=batches[(name,parent,mat)]
    start=len(verts)
    w=Vector(axis).normalized()
    axis_u=w.cross(Vector(Z if abs(w.z)<.93 else Y)).normalized()
    axis_v=w.cross(axis_u)
    loc=Vector(center)
    for k,(offset,radius) in enumerate(profile):
        origin=loc+w*offset
        for j in range(n):
            theta=tau*j/n
            pos=origin+(axis_u*cos(theta)+axis_v*sin(theta))*radius
            verts.append(tuple(pos*.001))
            if k:
                a=start+(k-1)*n+j
                b=start+(k-1)*n+(j+1)%n
                faces.append((a,b,b+n,a+n))
                shading.append(smooth)
def screw(name,parent,center,axis,r=3.8):
    revolve(name,parent,ti,center,axis,[(-1.45,r*.83),(-.42,r),(.08,r),(.46,r*.84),(.46,r*.54),(.27,r*.445)],16)
    revolve(name,parent,shadow,center,axis,[(.22,r*.57),(.29,r*.47),(.29,.02)],6,False)
def tube(name,parent,mat,start,end,r,n=24):
    axis=Vector(end)-Vector(start)
    length=axis.length
    revolve(name,parent,mat,start,axis,[(0,r*.83),(.14*length,r),(.9*length,r),(length,r*.83),(length,.01)],n)
# 转向轴固定套止于快拆端面前，紧贴而不穿透触点。
revolve('Socket','body',smoke,(0,-500,624.96),Y,[(-34,12.2),(-28,14),(-15,14),(-11,18),(-9,19.7),(-1.4,19.7),(-.73,19),(-.71,.06)],64)
revolve('Socket','body',ti,(0,-500,624.96),Y,[(-7,19.8),(-6.6,20),(-5,20),(-4.5,19.8)],64)
for side,sg in [('l',1),('r',-1)]:
    ax=(sg,0,0)
    for a in 'fr':
        suffix=a+side
        wheel='wheel_'+suffix
        up='upright_'+suffix
        frontwheel=a=='f'
        at=(0,0,0)
        def part(n,material,profile,steps=96):
            revolve(n+'_'+suffix,wheel,material,at,ax,profile,steps)
        def radial(x,r,ang):
            return (sg*x,r*cos(ang),r*sin(ang))
        # 凸缘、轮锁和磨耗刻线从原轮辋截面取样，倾角取自原前制动盘法线。
        off=0 if frontwheel else 40.45
        edge=167.2+off
        part('SpunLip',smoke,[(edge-8,246),(edge,245.5),(edge+1.3,244.9),(edge+1.8,243.2),(edge+.85,241.9),(edge-6,240.6)],144)
        part('LipCut',ti,[(edge+1,244.8),(edge+1.85,244.2),(edge+1.83,243.3),(edge+1.3,243)],160)
        for r,offset in [(253,159.74),(258.5,161.67),(263,163.26),(308.5,158.14),(312,155.78)]:
            x=offset+((42 if r<300 else 43.43) if not frontwheel else 0)
            part('SidewallRibs',seal,[(x-1.1,r+.8),(x+.46,r+.38),(x+.57,r-.13),(x-1.08,r-.82)],160)
        x=160 if frontwheel else 139.65
        part('HubNut',smoke,[(x-8,34),(x-.8,33.85),(x+.1,32.5),(x+.3,31),(x-3,30)])
        part('HubNut',ti,[(x-1,33.96),(x,33.44),(x+.13,33.04)])
        part('Spindle',ti,[(x-1,19.5),(x+3.1,17.95),(x+3.8,16.55),(x+3.8,15.4),(x+2.1,14.8)])
        # 拆轮后可见的空心座、车削台阶和螺旋牙型。保留原作者主轴芯及外端锥面。
        part('Spindle',smoke,[(47,26),(49.2,29.4),(53,29.4),(54,28.1),(62,28.1),(62.8,27),(63,25.5)],64)
        part('Spindle',ti,[(52,29.45),(53,29.45),(54.2,28.2),(57,28.2)],64)
        part('Spindle',ti,[(62,25.8),(x-35,25.8),(x-32.3,25.4)],64)
        part('Spindle',smoke,[(x-32,25.4),(x-20.2,22.65),(x-19.6,22.1)],64)
        def thread():
            verts,faces,shading=batches[('Spindle_'+suffix,wheel,ti)]
            pitch,steps,turns=3.,36,10
            for i in range(steps*turns+1):
                t=tau*i/steps
                start=len(verts)
                for delta,radius in [(-1.26,25.68),(-.31,26.89),(.31,26.89),(1.26,25.68)]:
                    xyz=radial(x-66+pitch*i/steps+delta,radius,t)
                    verts.append(tuple(v*.001 for v in xyz))
                if i:
                    for idx in range(start,start+3):
                        quad=(idx-4,idx,idx+1,idx-3)
                        faces.append(quad if sg>0 else quad[::-1])
                        shading.append(True)
        thread()
        for j in range(12):
            theta=tau*j/12
            tube('LockDogs_'+suffix,wheel,smoke,radial(x-3.2,29,theta),radial(x+.4,28,theta),1.58,10)
        # 中央碳陶盘、驱动销、通风槽及支座。原 82 面盘片保留。
        offset=16.7 if frontwheel else 16.15
        part('BrakeBell',carbonbrake,[(offset-28,122),(offset-27,138),(offset-25,139),(offset-23,139),(offset-22,121)])
        part('BrakeBell',smoke,[(offset-.9,91),(offset+1.7,88),(offset+3.8,80),(offset+4.2,55),(offset+14,42),(offset+29,36),(offset+32,32),(offset+32,22)])
        part('BrakeBell',ti,[(offset+3.2,81),(offset+4.25,80.6),(offset+4.3,78.8)])
        for j in range(12):
            theta=(j+.5)*tau/12
            screw('BrakeBell_'+suffix,wheel,radial(offset+4.1,70,theta),ax,4.45)
        for j in range(54):
            theta=tau*j/54
            tube('RotorVanes_'+suffix,wheel,carbonbrake,radial(offset-13,116,theta-.08),radial(offset-13,138,theta),3.3,8)
        center=(0,0,0) if frontwheel else (-sg*206,0,0)
        end=173 if frontwheel else 212
        revolve('HubCarrier_'+suffix,up,smoke,center,ax,[(-33,33),(-9,43),(12,43),(18,36),(26,33),(end,29)],56)
        revolve('Bearing_'+suffix,up,ti,center,ax,[(-13,43),(-9,44),(-5,44),(-4,42)],64)
    # 后翼端板示宽灯，沿原镜片后缘倾斜。
    for j in range(15):
        z=833+j*9
        y=2691-(z-837)*.011
        revolve('Marker', 'body',lens,(sg*570,y,z),Y,[(-5,3.75),(.9,3.75),(1.64,3.35),(1.71,.1)],12)
        revolve('Marker', 'body',red,(sg*570,y,z),Y,[(1.63,2.58),(1.85,2.31),(2.06,.06)],12)
# 尾部圆环与嵌入式 LED，保留中心黑色光学窗。
for mat,profile in [(smoke,[(-2,44),(.2,44),(.72,43),(.7,40)]),(lens,[(-.3,42),(1,41),(1.52,39),(1.52,24),(1,22),(-1,22)]),(ti,[(.1,22.8),(.5,22.3),(.5,21.65)])]:
    revolve('RainHousing','body',mat,(0,2696.13,423.5),Y,profile,88)
for j in range(18):
    theta=j*tau/18
    center=(31.8*sin(theta),2697.63,423.5+31.8*cos(theta))
    revolve('RainCells','body',red,center,Y,[(-.3,4.12),(.6,4.2),(1.18,3.45),(1.4,.02)],16)
# 排气管热变色唇缘，内壁与焊点。
pipe=(0,2334.7,596.44)
for mat,profile in [(shadow,[(-119,44),(-1.2,44),(.5,43.7),(.7,43.25),(-119,43)]),
                    (gold,[(-23,46),(-1,46.35),(.7,46),(1,45.3),(.75,43.9),(-1,43.4)]),
                    (blue,[(-8.2,46.6),(-4,46.68),(-1.7,46.4)]),
                    (ti,[(-1,46.43),(.1,46.34),(.8,45.82)])]:
    revolve('Tailpipe','body',mat,pipe,Y,profile,112)
for j in range(24):
    a=tau*j/24
    revolve('Spots','body',gold,(45.2*sin(a),2335.63,596.44+45.2*cos(a)),Y,[(-.49,.71),(.07,.62),(.12,.03)],8)
# 识别原贴图内已有的圆形沉头位置，在原表面法向上加工压圈与内六角。
with np.load('work/03.npz') as parts:
    p=parts['v']*[1000,-1000,-1000]+[0,0,46]
    c=parts['c']
    n=parts['n']*[1,-1,-1]
    indices=parts['t']
    count=0
    for k in np.unique(c):
        f=indices[c==k]
        if len(f)!=16:continue
        idx=np.unique(f)
        geo=p[idx]
        span=np.ptp(geo,axis=0)
        if not (6.3<span.max()<13.8):continue
        mid=geo.mean(0)
        axis=n[idx].mean(0)
        if np.linalg.norm(axis)<.7:continue
        if abs(mid[0])<235 and -.55<mid[1]/1000<.58:continue
        if 'shape' in args:mid=form(mid.reshape(1,3)/1000)[0]*1000
        screw('Dzus','body',mid,axis,span.max()*.365)
        count+=1
print('Fasteners',count)
# 把原附件的浅色印刷层换成金属，保留作者做出的杆件、圆孔和横截面。
for key,metal in [('front_linkage',ti),('rear_linkage',ti),('front_flap',smoke),('drs_flap',smoke)]:
    for piece in groups[key].children:
        if piece.get('source_index')==3:
            piece.data.materials[0]=metal
def local_mount(parent,xyz):
    return Vector(xyz)-groups[parent].matrix_world.translation*1000
def bearing(parent,xyz,axis,r):
    p=local_mount(parent,xyz)
    revolve('Clevis',parent,smoke,p,axis,[(-1.2,r*.84),(-.38,r),(.62,r),(1.04,r*.88),(1.04,r*.67)],32)
    revolve('Bush',parent,gold,p,axis,[(.78,r*.79),(1.11,r*.75),(1.16,r*.58)],32)
    screw('Pin',parent,p+Vector(axis)*1.11,axis,r*.64)
for sg in (-1,1):
    # 后翼 131、128 号支架的三个轴孔。上端固定，下端随翼片转动。
    for parent,x,y,z,r in [('body',6.76,2329.16,1026.04,6.49),
                           ('drs_flap',5.21,2340.34,955.11,7.85),
                           ('drs_flap',3.27,2510.44,965.43,8.37)]:
        bearing(parent,(sg*x,y,z),(sg,0,0),r)
    bearing('front_flap',(sg*203.39,-2287.2,221.98),(sg,-.064,0),3.12)
    bearing('body',(sg*200.0,-2330.97,196.54),(sg,-.07,0),3.)
# 外缘弯曲处的标记单独保留。平面件按作者圆盘中心及法向加装有倒角的锁止圈和内六角。
with np.load('work/07.npz') as d:
    positions=d['v']*[1000,-1000,-1000]+[0,0,46]
    faces,classes,uv=d['t'],d['c'],d['uv']%1
    normals=d['n']*[1,-1,-1]
    total=0
    for k in np.unique(classes):
        ids=np.unique(faces[classes==k])
        if not 16<=len(ids)<=22:continue
        center_i=ids[np.linalg.norm(uv[ids]-[.56,.831],axis=1).argmin()]
        xyz=positions[center_i]
        if xyz[1]<2050 or abs(xyz[0])>535:continue
        parent='drs_flap' if k in drs[7] else 'body'
        axis=normals[center_i]
        center=local_mount(parent,xyz)
        revolve('AeroLock',parent,smoke,center,axis,[(-.55,9.1),(.12,9.45),(.46,8.8),(.46,5.4)],32)
        screw('AeroLock',parent,center+Vector(axis)*.43,axis,6.08)
        total+=1
    print('Rear wing fasteners',total)
for (name,parent,mat),(vertices,faces,shading) in batches.items():
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(vertices,[],faces)
    mesh.update()
    mesh.polygons.foreach_set('use_smooth',np.asarray(shading,dtype=bool))
    mesh.materials.append(mat)
    obj(name+' · '+mat.name,mesh,groups[parent],section='05   /   Machining')
