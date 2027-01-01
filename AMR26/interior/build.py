"""2026-12-26 Codex。AMR26 方向盘、镜面和内饰。Blender 5.3，入口 enhance()。"""
import math
from pathlib import Path

import bpy
from mathutils import Vector


def _interior_dir():
    places = [Path(globals().get("__file__", ".")).resolve().parent,
              Path.cwd(), Path(bpy.data.filepath).resolve().parent,
              Path("D:/iscas2025/code/Not-F1/AMR26")]
    for path in places:
        for folder in (path, path/"interior", path.parent/"interior", path/"AMR26/interior"):
            if (folder/"lcd14.png").is_file():
                return folder
    raise FileNotFoundError("缺少 AMR26/interior/lcd14.png")


def _mat(name, rgb, rough, metal=0, coat=0, emit=0, texture=None, normal=None):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = (*rgb,1)
    nodes = mat.node_tree.nodes
    link = mat.node_tree.links.new
    bs = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    inputs = bs.inputs
    inputs["Base Color"].default_value = (*rgb,1)
    inputs["Roughness"].default_value = rough
    inputs["Metallic"].default_value = metal
    inputs["Coat Weight"].default_value = coat
    inputs["Coat Roughness"].default_value = .16
    if emit:
        inputs["Emission Color"].default_value = (*rgb,1)
        inputs["Emission Strength"].default_value = emit

    def image(stem, y):
        n = nodes.new("ShaderNodeTexImage")
        n.location = (-760, y)
        n.image = bpy.data.images.load(str(_interior_dir()/(stem+".png")), check_existing=True)
        if not n.image.packed_file:
            n.image.pack()
        return n

    if texture:
        img = image(texture,360)
        link(img.outputs["Color"], inputs["Base Color"])
        if emit:
            link(img.outputs["Color"], inputs["Emission Color"])
    if normal:
        img = image(normal,-50)
        img.image.colorspace_settings.name = "Non-Color"
        n = nodes.new("ShaderNodeNormalMap")
        n.location = (-415,-110)
        link(img.outputs["Color"],n.inputs["Color"])
        link(n.outputs["Normal"],inputs["Normal"])
    return mat


def _original(material):
    matches = [ob for ob in bpy.context.scene.objects if ob.type=="MESH"
               and len(ob.data.materials) and ob.data.materials[0].name==material]
    if len(matches) != 1:
        raise RuntimeError("需要独立原件网格 "+material+"，实得 "+str(len(matches)))
    return matches[0]


def _millimeters(ob):
    return [(ob.matrix_world @ v.co)*1000 for v in ob.data.vertices]


def _trim(ob, total, count):
    """去掉单材质中混入的简化网格，只取上游保留原顺序的高模面。"""
    mesh = ob.data
    if len(mesh.polygons)==count:
        return
    if len(mesh.polygons)!=total:
        raise ValueError(f"{ob.name} 原三角形顺序或面数变化")
    polys = list(mesh.polygons)[:count]
    ids = sorted({i for f in polys for i in f.vertices})
    rev = {vi:i for i,vi in enumerate(ids)}
    new = bpy.data.meshes.new(mesh.name+" • high")
    new.from_pydata([mesh.vertices[i].co[:] for i in ids],[],[[rev[i] for i in f.vertices] for f in polys])
    new.update()
    new.materials.append(mesh.materials[0])
    uv = new.uv_layers.new(name="UVMap")
    source = mesh.uv_layers.active.data
    normals = mesh.corner_normals
    for i in range(count*3):
        uv.data[i].uv = source[i].uv
    new.polygons.foreach_set("use_smooth",[True]*count)
    new.normals_split_custom_set([normals[i].vector[:] for i in range(count*3)])
    new.update()
    ob.data = new
    ob["source_triangles"] = total
    ob["overlap_removed"] = total-count


def _assign(ob,mat):
    ob.data.materials.clear()
    ob.data.materials.append(mat)


def _project(ob, points, faces, period):
    mesh = ob.data
    uv = mesh.uv_layers.active.data
    for f in faces:
        axis = max(range(3),key=lambda n:abs(f.normal[n]))
        a,b = [(1,2),(0,2),(0,1)][axis]
        for i in f.loop_indices:
            p = points[mesh.loops[i].vertex_index]
            uv[i].uv = (p[a]/period,p[b]/period)


def _islands(ob,points):
    """按实际空间连通，避免把手柄边缘与拇指旋钮分入同组。"""
    roots = list(range(len(points)))
    def parent(i):
        while roots[i]!=i:
            roots[i] = roots[roots[i]]
            i = roots[i]
        return i
    positions = {}
    for i,p in enumerate(points):
        q = tuple(round(k,3) for k in p)
        roots[i] = positions.setdefault(q,i)
    for e in ob.data.edges:
        a,b = e.vertices
        roots[parent(a)] = parent(b)
    groups = {}
    for f in ob.data.polygons:
        groups.setdefault(parent(f.vertices[0]),[]).append(f)
    for faces in groups.values():
        vs = [points[i] for i in {i for f in faces for i in f.vertices}]
        lo = Vector(map(min,zip(*vs)))
        hi = Vector(map(max,zip(*vs)))
        yield faces,(lo+hi)/2,hi-lo


def _mirrors():
    mirror = _original("force_india_mirror_left")
    mesh = mirror.data
    p = _millimeters(mirror)
    mesh.materials.clear()
    for s,side in [(1,"L"),(-1,"R")]:
        mat = _mat("mirror_"+side,(.79,.87,.94),.043,1)
        mesh.materials.append(mat)
        side_points = [q for q in p if q.x*s>0]
        x = min(q.x for q in side_points)
        z = min(q.z for q in side_points)
        width = max(q.x for q in side_points)-x
        height = max(q.z for q in side_points)-z
        for f in mesh.polygons:
            if p[f.vertices[0]].x*s<0:
                continue
            f.material_index = 0 if s>0 else 1
            for li in f.loop_indices:
                v = p[mesh.loops[li].vertex_index]
                mesh.uv_layers.active.data[li].uv = (1-(v.x-x)/width,(v.z-z)/height)
    mirror.name = "Rear view • optical pair"


class _Machining:
    """轮廓回转加工，输入毫米。以材质归并静态小件，控制实时绘制批次。"""
    def __init__(self,parent):
        self.parent = parent
        self.groups = {}

    def add(self,mat,x,z,profile,count=32,phase=0):
        verts,faces = self.groups.setdefault(mat,([],[]))
        base = len(verts)
        for r,y in profile:
            for i in range(count):
                a = 2*math.pi*i/count+phase
                verts.append((x+r*math.cos(a),y,z+r*math.sin(a)))
        for j in range(len(profile)-1):
            for i in range(count):
                a = base+j*count+i
                b = base+j*count+(i+1)%count
                faces.append((a,a+count,b+count,b))

    def cap(self,mat,x,z,r,y,sign=1,count=24,bulge=.2):
        start = len(self.groups.get(mat,([],[]))[0])
        path = [(r,y),(r*.92,y+sign*bulge*.6),(r*.70,y+sign*bulge)]
        self.add(mat,x,z,path,count)
        verts,faces = self.groups[mat]
        if sign<0:
            for i in range(1,2*count+1):
                faces[-i] = faces[-i][::-1]
        top = list(range(start+2*count,start+3*count))
        faces.append(tuple(top[::-1] if sign>0 else top))

    def finish(self):
        inv = self.parent.matrix_world.inverted()
        for mat,(verts,faces) in self.groups.items():
            mesh = bpy.data.meshes.new(mat.name)
            mesh.from_pydata([inv @ (Vector(v)*.001) for v in verts],[],faces)
            mesh.materials.append(mat)
            mesh.update()
            for f in mesh.polygons:
                f.use_smooth = len(f.vertices)==4
            name = mat.name if mat.name.startswith("LED_") else "SW • "+mat.name
            ob = bpy.data.objects.new(name,mesh)
            self.parent.users_collection[0].objects.link(ob)
            ob.parent = self.parent


def _display(sw,parts,rim,seal):
    for name in ("vehicle_revs_type1","indicator_lights.005","indicator.001","kers_white"):
        bpy.data.objects.remove(_original(name),do_unlink=True)
    ob = _original("generic_lcd.001")
    _trim(ob,48,24)
    ob.name = "LCD_14"
    _assign(ob,_mat("LCD_14",(.05,.06,.07),.25,.08,.12,1.35,"lcd14"))
    p = _millimeters(ob)
    xmin,xmax = min(v.x for v in p),max(v.x for v in p)
    zmin,zmax = min(v.z for v in p),max(v.z for v in p)
    for loop in ob.data.loops:
        v = p[loop.vertex_index]
        ob.data.uv_layers.active.data[loop.index].uv = ((xmax-v.x)/(xmax-xmin),(v.z-zmin)/(zmax-zmin))

    colors = [(.02,.78,.15),(1,.018,.008),(.045,.24,1)]
    for i in range(15):
        x,z = (7-i)*6.19,714.34
        c = colors[i//5] if i<12 else (.018,.032,.068)
        mat = _mat("LED_%02d"%(i+1),c,.18,.15,.44,3.5 if i<12 else 0)
        parts.add(seal,x,z,[(2.68,-394.6),(2.68,-393.36),(2.53,-393.2),(2.03,-393.2),(2.0,-393.5)])
        parts.cap(mat,x,z,2.08,-393.43,bulge=.67)
    for s,side in [(1,"L"),(-1,"R")]:
        for i in range(3):
            x,z = s*58.08,694.17+5.78*i
            mat = _mat("FLAG_"+side+str(i+1),(.018,.043,.072),.18,.22,.31)
            parts.add(rim,x,z,[(2.33,-394),(2.33,-393.6),(2.08,-393.47),(1.86,-393.47)],20)
            parts.cap(mat,x,z,1.94,-393.59,bulge=.52)


def _surfaces(carbon,grip,alloy,seal):
    shell = _original("force_india_carbon4")
    _trim(shell,12529,10990)
    _assign(shell,carbon)
    _project(shell,_millimeters(shell),shell.data.polygons,34)
    shell.name = "Steering • CFRP monocoque and rockers"
    labels = _original("force_india_sw_decals")
    _trim(labels,778,641)
    # 透空区不能遮挡碳板或按键，保留原厂位图及已校正方向的 UV。
    mat = labels.data.materials[0]
    tree = mat.node_tree
    bs = next(n for n in tree.nodes if n.type=="BSDF_PRINCIPLED")
    tx = next(n for n in tree.nodes if n.type=="TEX_IMAGE" and n.image and n.image.colorspace_settings.name=="sRGB")
    tree.links.new(tx.outputs["Alpha"],bs.inputs["Alpha"])
    bs.inputs["Roughness"].default_value = .42
    bs.inputs["Metallic"].default_value = 0
    labels.name = "SW • printed legends"
    controls = _original("force_india_steeringwheel")
    _trim(controls,11740,10425)
    mats = controls.data.materials
    controls.name = "SW • switchgear and grips"
    for mat in (grip,carbon,alloy,seal):
        mats.append(mat)
    pts = _millimeters(controls)
    colors = [(.73,.77,.81),(.018,.19,.75),(.97,.68,.02),(.018,.41,.11),(.82,.87,.91),(.157,.048,.31),
              (.75,.78,.81),(.014,.19,.69),(.83,.87,.93),(.79,.115,.39),(.75,.027,.036),(.95,.7,.025)]
    # 从下至上，先左后右。铃鹿与上海车载可见颜色，字样继续使用作者贴图。
    for i,rgb in enumerate(colors):
        mats.append(_mat("Push • %02d"%(i+1),rgb,.31,.03,.15))
    for faces,center,span in _islands(controls,pts):
        x,y,z = center
        m = 0
        if span.z>115 and abs(x)>90:
            m = 1
        elif span.y>47 and y<-472 and abs(x)>58:
            m = 2
        elif y<-480 and abs(x)<5 and span.x>65:
            m = 3
        elif 10<span.x<12 and abs(y+389.44)<.17 and 10<span.z<12:
            row = min(range(6),key=lambda i:abs(z-[626.52,646.55,666.12,685.02,699.73,704.53][i]))
            m = 5+row+(6 if x<0 else 0)
        if m:
            for f in faces:
                f.material_index = m
            if m in (1,2):
                _project(controls,pts,faces,24 if m==1 else 34)
    controls.data.update()


def _hardware(parts,rim,seal,alloy):
    copper = _mat("Harness • contact gold",(.72,.395,.076),.245,.87)
    bore = _mat("Connector • PEEK",(.009,.012,.016),.51,.12)
    # 快拆定位套及接触针位于原作者 78.59 毫米三槽环内。
    x,z = 0,624.96
    parts.add(rim,x,z,[(20,-498.9),(19.8,-499.8),(18.9,-500.4),(15.3,-500.4),(14.8,-499.95),(14.7,-499.1)][::-1],64)
    parts.cap(bore,x,z,14.8,-499.38,-1,56,.23)
    for r,n in [(0,1),(5.2,6),(10.4,12)]:
        for i in range(n):
            a = i*2*math.pi/n
            px,pz = x+math.sin(a)*r,z+math.cos(a)*r
            parts.add(alloy,px,pz,[(1.08,-499.55),(1.08,-499.98),(1.25,-500.23),(1.52,-500.23),(1.65,-499.5)],14)
            parts.cap(copper,px,pz,.76,-499.72,-1,12,.5)
    for i in range(3):
        a = math.pi*.5+2*math.pi*i/3
        px,pz = 30*math.cos(a),z+30*math.sin(a)
        parts.add(rim,px,pz,[(1.35,-499.6),(1.43,-500.1),(2.7,-500.1),(3,-499.3),(3,-498.4)],18)
        parts.cap(bore,px,pz,1.35,-499.56,-1,6,.15)
    # 指尖触发器的硬质压圈、密封胶套和拨片转轴。
    for sign in (1,-1):
        for x,z in [(70.43,626.52),(70.43,646.55),(70.43,666.12),(73.88,685.02),(86.64,699.73),(105.79,704.53)]:
            parts.add(rim,sign*x,z,[(6.78,-390.22),(6.77,-389.31),(6.49,-389.06),(6.09,-389.03),(5.9,-389.2)],28)
            parts.add(seal,sign*x,z,[(6.05,-389.37),(5.97,-389.08),(5.68,-389.04),(5.61,-389.31)],28)
        for x,y,z,r in [(64.03,-398.38,610.09,3.44)]:
            parts.add(alloy,x*sign,z,[(r,y-.28),(r,y+.05),(r*.89,y+.39),(r*.51,y+.39),(r*.43,y)],20)
            parts.cap(bore,x*sign,z,r*.52,y+.07,1,6,.05)
        # 背盖沉头螺钉从前轴方向装入。
        x,y,z = 59.32*sign,-424.3,716.22
        parts.add(alloy,x,z,[(1.14,y),(1.36,y-.38),(2.39,y-.38),(2.95,y+.08)],24)
        parts.cap(bore,x,z,1.46,y-.03,-1,6,.16)
        for z in (660.72,678.20):
            parts.add(rim,sign*9.29,z,[(1.22,-459.9),(1.48,-460.5),(2.9,-460.5),(3.23,-460.1),(3.23,-458.5)],18)
            parts.cap(bore,sign*9.29,z,1.5,-459.91,-1,6,.16)


def _inner_trim(body,grip,seal,alloy,dark):
    """使用原件内壁截面安装护垫和线束，转向件保持净空。"""
    inv = body.matrix_world.inverted()
    coll = body.users_collection[0]
    groups = {}

    def loft(mat,rings):
        verts,faces = groups.setdefault(mat,([],[]))
        start = len(verts)
        steps = len(rings[0])
        for ring in rings:
            verts.extend(ring)
        for j in range(len(rings)-1):
            for i in range(steps):
                a = start+j*steps+i
                b = start+j*steps+(i+1)%steps
                faces.append((a,a+steps,b+steps,b))
        faces.append(tuple(start+i for i in range(steps)))
        faces.append(tuple(len(verts)-i-1 for i in range(steps)))

    def route(mat,path,radius,sides=10):
        curves = [Vector(v) for v in path]
        points = [curves[0],*curves,curves[-1]]
        centers = []
        for j in range(len(points)-3):
            a,b,c,d = points[j:j+4]
            for i in range(4):
                t = i/4
                p = b+(c-a)*(.5*t)+(2*a-5*b+4*c-d)*(.5*t*t)+(3*b-a-3*c+d)*(.5*t*t*t)
                centers.append(p)
        centers.append(points[-1])
        rings = []
        n = Vector((1,0,0))
        for j,p in enumerate(centers):
            tangent = (centers[min(j+1,len(centers)-1)]-centers[max(j-1,0)]).normalized()
            b = n.cross(tangent).normalized()
            n = tangent.cross(b).normalized()
            angles = [i*math.tau/sides for i in range(sides)]
            rings.append([p+radius*(n*math.cos(a)+b*math.sin(a)) for a in angles])
        loft(mat,rings)

    # 内衬顶沿贴合前段的变截面，向后避开肩带与侧头枕。
    sections = [(-410,222,611,469,9),(-395,209,625,447,18),(-370,206,632,430,23),
                (-325,209,638,413,26),(-280,214,643,399,26),(-220,216,646,387,27),
                (-150,217,649,385,28),(-70,218,651,398,28),(10,216,651,429,27),
                (70,214,644,485,24),(123,211,638,530,20),(153,216,628,557,10)]
    for sign in (-1,1):
        rings = []
        for y,x,top,bottom,w in sections:
            mid = (top+bottom)/2
            hh = (top-bottom)/2
            ring = []
            for i in range(24):
                a = i*math.tau/24
                dx = math.copysign(abs(math.cos(a))**.42,math.cos(a))
                dz = math.copysign(abs(math.sin(a))**.39,math.sin(a))
                ring.append((sign*(x+w+5*(1-dz))+w*dx,y,mid+hh*dz))
            rings.append(ring)
        loft(grip,rings)
        route(seal,[(sign*(x+2),y,top-9) for y,x,top,bottom,w in sections],2.05)
        # 固定线束与应力释放护套不随方向盘或车轮旋转。
        path = [(sign*218,-592,566),(sign*203,-558,564),(sign*197,-496,559),
                (sign*197,-425,542),(sign*202,-360,526),(sign*207,-284,508),
                (sign*207,-195,486),(sign*203,-126,471),(sign*208,-60,465),
                (sign*224,-18,454),(sign*245,22,438)]
        route(seal,path,4.25,12)
        route(dark,[(x-sign*1.5,y,z+7.95) for x,y,z in path],2.62)
        for j in (3,5,7):
            point = Vector(path[j])
            axis = (Vector(path[j+1])-Vector(path[j-1])).normalized()
            route(dark,[point-5*axis,point+5*axis],5.7,14)
            route(alloy,[point-1.3*axis,point+1.3*axis],5.84,14)
            x,y,z = path[j]
            route(dark,[(x,y,z-3),(x+sign*3,y,z-8),(x+sign*26,y,z-11)],2.6)
    # 照片中方向盘上方可见细线和接头。沿固定柱套布置，避让快拆背盖。
    route(seal,[(0,-589,689),(12,-570,702),(25,-553,701),(31,-545,687),
                (21,-542,669),(2,-551,658),(0,-572,646),(0,-592,639)],2.9)
    route(dark,[(9,-590,685),(19,-563,692),(31,-551,682),(25,-547,668),
                (4,-554,659),(-8,-571,655),(-12,-594,641)],1.85)
    for mat,(verts,faces) in groups.items():
        name = "Cockpit • "+mat.name
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata([inv @ (Vector(v)*.001) for v in verts],[],faces)
        mesh.materials.append(mat)
        mesh.update()
        for face in mesh.polygons:
            face.use_smooth = len(face.vertices)==4
        ob = bpy.data.objects.new(name,mesh)
        coll.objects.link(ob)
        ob.parent = body
        if mat==grip:
            mesh.uv_layers.new(name="UVMap")
            _project(ob,verts,mesh.polygons,42)
            # 圆形端面转三角形后再交给 glTF 求切线。
            import bmesh
            bm=bmesh.new()
            bm.from_mesh(mesh)
            bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
            bm.to_mesh(mesh)
            bm.free()
            mesh.update()


def enhance():
    """应在原始材质分组完成、导出与压缩之前调用。"""
    bpy.context.view_layer.update()
    sw = bpy.data.objects["steering_wheel"]
    carbon = _mat("SW • twill 2×2",(.036,.04,.046),.38,.23,.2,texture="cfrp",normal="cfrp_n")
    grip = _mat("SW • microfibre",(.018,.021,.023),.82,texture="grip",normal="grip_n")
    dark = _mat("Hard anodized • graphite",(.086,.099,.113),.32,.83)
    alloy = _mat("Hardware • Ti",(.34,.37,.399),.29,.88)
    seal = _mat("Seals • EPDM",(.008,.011,.014),.68)
    _mirrors()
    _surfaces(carbon,grip,alloy,seal)
    parts = _Machining(sw)
    _display(sw,parts,dark,seal)
    _hardware(parts,dark,seal,alloy)
    parts.finish()
    _inner_trim(bpy.data.objects["body"],grip,seal,alloy,dark)
    bpy.context.view_layer.update()
    print("AMR26 • LCD_14, LED_01–15, mirror_L/R, quick release and controls ready",flush=True)

