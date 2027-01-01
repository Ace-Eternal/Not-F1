"""2026-12-27 · Codex。以 MCL40.blend 的原始模型、纹理和驱动拍摄两幅赛道静帧。
本文件坐标直接使用 Blender 的米制空间，+Y 行驶，+Z 朝上，+X 朝车手右侧。
静帧通过 source/render.py 调用 Cycles。CIRCUIT_MOTION 另启 24 fps 跟拍组，
使用原车和同一套程序几何，可保存不依赖脚本回调的独立 Blender 工程。
"""
import math
import os
import random
import runpy
import sys
import time
from collections import defaultdict
from pathlib import Path

import bpy
from mathutils import Matrix, Quaternion, Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SCENE = bpy.context.scene
CAR = SCENE.objects['MCL40']
TRIG = math.pi*2
RADIUS = 76.0
PIVOT = (-RADIUS, -1.59245, 0.)
GROUND = -.00019
MOTION = os.getenv('CIRCUIT_MOTION','').strip()
FPS = 24


def linked(name, data=None, parent=False):
    ob = bpy.data.objects.new(name, data)
    batch.objects.link(ob)
    if parent:
        ob.parent = movement
        ob.matrix_parent_inverse = Matrix.Translation(-Vector(movement.location))
    return ob


def material(key, color, rough=.52, metal=0., emission=0., reflect=.4):
    mat = bpy.data.materials.new('Circuit • '+key)
    if not mat.use_nodes:
        mat.use_nodes = True
    bs = mat.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (*color, 1.)
    bs.inputs['Roughness'].default_value = rough
    bs.inputs['Metallic'].default_value = metal
    bs.inputs['Specular IOR Level'].default_value = reflect
    if emission:
        bs.inputs['Emission Color'].default_value = (*color, 1.)
        bs.inputs['Emission Strength'].default_value = emission
        # 灯箱和反射条的照度由同位置的面光提供，避免灯珠重复参与重要性采样。
        mat.cycles.emission_sampling = 'NONE'
    return mat


def facing_normal(source, aim):
    return (Vector(source)-Vector(aim)).to_track_quat('Z', 'Y').to_euler()


def area(key, origin, aim, size, power, rgb, axis=(0, 1, 0), follow=False):
    data = bpy.data.lights.new('Track • '+key, 'AREA')
    data.shape = 'RECTANGLE'
    data.size, data.size_y = size
    data.energy, data.color = power, rgb
    obj = linked(key, data, follow)
    obj.location = origin
    z = (Vector(origin)-Vector(aim)).normalized()
    y = z.cross(Vector(axis)).normalized()
    x = y.cross(z).normalized()
    obj.rotation_euler = Matrix((x, y, z)).transposed().to_euler()
    return obj


def sunlight(direction, energy, tint, angle):
    lamp = bpy.data.lights.new('Circuit • morning sun', 'SUN')
    lamp.energy, lamp.color = energy, tint
    lamp.angle = math.radians(angle)
    linked('Morning', lamp, bool(MOTION)).rotation_euler = facing_normal(direction, (0., 0., 0.))


def sky(night):
    world = SCENE.world = bpy.data.worlds.new('Pit lane • blue hour' if night else 'Apex • morning')
    if not world.use_nodes:
        world.use_nodes = True
    shader = world.node_tree
    node, link = shader.nodes.new, shader.links.new
    bg = shader.nodes['Background']
    tex = node('ShaderNodeTexCoord')
    z = node('ShaderNodeSeparateXYZ')
    link(tex.outputs['Generated'], z.inputs[0])
    abs_z = node('ShaderNodeMath')
    abs_z.operation = 'ABSOLUTE'
    link(z.outputs[2], abs_z.inputs[0])
    colors = node('ShaderNodeValToRGB')
    horizon = (.184, .145, .222, 1.) if night else (1.025, 1.266, 1.571, 1.)
    mid = (.047, .089, .212, 1.) if night else (.438, .74, 1.193, 1.)
    top = (.008, .022, .089, 1.) if night else (.182, .385, .767, 1.)
    ramp = colors.color_ramp
    ramp.elements[0].color = horizon
    ramp.elements[1].position = .549
    ramp.elements[1].color = top
    ramp.elements.new(.13).color = mid
    link(abs_z.outputs[0], colors.inputs[0])
    bg.inputs['Strength'].default_value = .86 if night else .826
    if not night:
        noise = node('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value = 4.2
        noise.inputs['Detail'].default_value = 6.
        cloud = node('ShaderNodeMapRange')
        cloud.inputs[1].default_value, cloud.inputs[2].default_value = .503, .708
        cloud.inputs[4].default_value = .72
        if MOTION:
            turn=node('ShaderNodeVectorRotate')
            turn.name='Clouds • arc'
            turn.rotation_type='AXIS_ANGLE'
            turn.inputs['Axis'].default_value=(0.,0.,1.)
            link(tex.outputs['Generated'],turn.inputs['Vector'])
            link(turn.outputs['Vector'],noise.inputs[0])
        else:
            link(tex.outputs['Generated'], noise.inputs[0])
        link(noise.outputs[0], cloud.inputs[0])
        mix = node('ShaderNodeMixRGB')
        mix.inputs[2].default_value = (1.43, 1.48, 1.52, 1.)
        link(colors.outputs[0], mix.inputs[1])
        link(cloud.outputs[0], mix.inputs[0])
        link(mix.outputs[0], bg.inputs[0])
    else:
        link(colors.outputs[0], bg.inputs[0])


def weather(key, shade, dry, amount=.44, wet=False, road=False, metal=.0):
    # 使用对象局部坐标让磨损和水膜随路面一起移动。
    mat = material(key, shade, dry, metal=metal, reflect=.318 if not wet else .463)
    tree = mat.node_tree
    node, link = tree.nodes.new, tree.links.new
    shader = tree.nodes['Principled BSDF']
    def coord(scale):
        pos = node('ShaderNodeTexCoord')
        stretch = node('ShaderNodeVectorMath')
        stretch.operation = 'MULTIPLY'
        stretch.inputs[1].default_value = scale
        link(pos.outputs['Object'], stretch.inputs[0])
        return stretch.outputs[0]
    def fluctuations(vec, scale, detail):
        tex = node('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = scale
        tex.inputs['Detail'].default_value = detail
        link(vec, tex.inputs[0])
        return tex.outputs['Fac']
    def remap(value, lo, hi, floor, ceil):
        op = node('ShaderNodeMapRange')
        op.inputs[1].default_value, op.inputs[2].default_value = lo, hi
        op.inputs[3].default_value, op.inputs[4].default_value = floor, ceil
        link(value, op.inputs[0])
        return op.outputs[0]
    def product(a, b):
        op = node('ShaderNodeMath')
        op.operation = 'MULTIPLY'
        link(a, op.inputs[0])
        link(b, op.inputs[1])
        return op.outputs[0]
    near = coord((1., .82, 1.))
    far = coord((1., .195 if road else .85, 1.))
    fine = fluctuations(near, 124. if road else 53., 2.42)
    marks = fluctuations(far, 1.04 if road else .98, 4.8)
    shape = product(remap(fine, .24, .78, 1.-amount, 1.+amount),
                    remap(marks, .28, .70, 1.-.89*amount, 1.+.74*amount))
    albedo = node('ShaderNodeVectorMath')
    albedo.operation = 'SCALE'
    albedo.inputs[0].default_value = shade
    link(shape, albedo.inputs['Scale'])
    link(albedo.outputs[0], shader.inputs['Base Color'])
    bump = node('ShaderNodeBump')
    bump.inputs['Distance'].default_value = .00136 if road else .00073
    link(fine, bump.inputs['Height'])
    if wet:
        # 干燥胎迹之间保留零星浅水膜。最亮的灯光在凹陷处形成细长反射。
        waves = fluctuations(coord((1., 1.8, 1.)), 45., 1.35)
        ripple = node('ShaderNodeBump')
        ripple.inputs['Distance'].default_value, ripple.inputs['Strength'].default_value = .000094, .36
        link(waves, ripple.inputs['Height'])
        link(ripple.outputs[0], bump.inputs['Normal'])
        link(remap(marks, .325, .597, .073, dry), shader.inputs['Roughness'])
        link(remap(marks, .353, .635, .017, .306), bump.inputs['Strength'])
        link(remap(marks, .36, .647, .89, .09), shader.inputs['Coat Weight'])
        shader.inputs['Coat Roughness'].default_value = .096
        shader.inputs['Coat IOR'].default_value = 1.333
        link(bump.outputs[0], shader.inputs['Coat Normal'])
    else:
        bump.inputs['Strength'].default_value = .302 if road else .16
        link(remap(fine, .23, .71, dry-.086, min(.99, dry+.083)), shader.inputs['Roughness'])
    link(bump.outputs[0], shader.inputs['Normal'])
    return mat


class SetPieces:
    """按材质合并路面、支杆、看台的实体，减少大量独立对象带来的逐帧求值。"""
    def __init__(self):
        self.data = defaultdict(lambda: ([], []))

    def add(self, mat, points, faces):
        vertices, links = self.data[mat]
        base = len(vertices)
        vertices.extend(points)
        links.extend(tuple(base+i for i in face) for face in faces)

    def panel(self, mat, *points):
        self.add(mat, points, [tuple(range(len(points)))])

    def box(self, mat, center, size, angle=0.):
        side = Vector((math.cos(angle), math.sin(angle), 0.))*.5*size[0]
        along = Vector((-math.sin(angle), math.cos(angle), 0.))*.5*size[1]
        up = Vector((0., 0., .5*size[2]))
        c = Vector(center)
        vertices = [c+i*side+j*along+k*up for k in (-1, 1) for i, j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        faces = [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
        self.add(mat, vertices, faces)

    def tube(self, mat, a, b, radius, n=6):
        axis = (Vector(b)-Vector(a)).normalized()
        dx = axis.orthogonal().normalized()
        dy = axis.cross(dx)
        circle = [radius*(dx*math.cos(i*TRIG/n)+dy*math.sin(i*TRIG/n)) for i in range(n)]
        vertices = [Vector(p)+r for p in (a,b) for r in circle]
        faces = [(i,(i+1)%n,n+(i+1)%n,i+n) for i in range(n)]
        faces.extend([tuple(range(n))[::-1],tuple(range(n,2*n))])
        self.add(mat, vertices, faces)

    def finish(self):
        for mat, (p, f) in self.data.items():
            geom = bpy.data.meshes.new(mat.name)
            geom.from_pydata(p, [], f)
            geom.materials.append(mat)
            geom.update()
            linked(mat.name, geom, True)


def arc(x, s, z):
    # 以车的后轴为切点。移动赛道时的旋转中心、路肩和护栏共享弯道圆心。
    a = s/RADIUS
    return (-RADIUS+(x+RADIUS)*math.cos(a), PIVOT[1]+(x+RADIUS)*math.sin(a), z)


def strip(mat, a, b, start=-86., end=59., h=GROUND, far_h=None, step=.96):
    # 影片内后轴走过 227 米，主路面向两端各多铺超过 90 米，轮迹按局部起点单独裁切。
    if MOTION and start==-86. and end==59.:
        start,end=-110.,335.
    n = math.ceil((end-start)/step)
    if far_h is None:
        far_h = h
    for i in range(n):
        u, v = start+i*(end-start)/n, start+(i+1)*(end-start)/n
        geo.panel(mat, arc(a,u,h), arc(b,u,far_h), arc(b,v,far_h), arc(a,v,h))


def curve_floor():
    asphalt = weather('aggregate', (.057, .062, .075), .791, .57, road=True)
    ink = weather('lane white', (.51, .523, .546), .506, .34)
    coral = weather('kerb red', (.473, .022, .026), .553, .50)
    aqua = weather('aqua overshoot', (.012, .114, .105), .712, .56, road=True)
    green = weather('grass', (.052, .119, .038), .87, .58)
    black = weather('rubber stripe', (.024, .026, .03), .506, .50, road=True)
    seal = material('kerb backing', (.093,.098,.105), .67)
    strip(asphalt, -1.167, 12.411)
    strip(ink, -1.16, -1.032, h=.00013)
    strip(ink, 12.213, 12.395, h=.00018)
    strip(aqua, -5.33, -1.926, h=-.001, far_h=.018)
    strip(aqua, 12.41, 13.05, h=-.001)
    strip(ink, -3.163, -3.072, h=.0125)
    strip(green, -19., -5.328, h=-.001)
    strip(green, 13.04, 89., h=-.001, far_h=.51)
    strip(seal, -1.958, -1.162, h=.018, far_h=-.0011)
    # 尖齿由内侧低缘向外侧抬起。缝隙以真实面片表示。
    for i in (range(-107,328) if MOTION else range(-84,59)):
        surface = coral if i%2 else ink
        a,b = i*1.016+.009,(i+1)*1.016-.01
        steps = [(a,.022),(a+.076,.039),(a+.923,.063),(b,.042)]
        for (u,h),(v,k) in zip(steps,steps[1:]):
            geo.panel(surface, arc(-1.927,u,h),arc(-1.164,u,.00012),arc(-1.164,v,.00012),arc(-1.927,v,k))
            geo.panel(surface, arc(-1.927,u,.017),arc(-1.927,u,h),arc(-1.927,v,k),arc(-1.927,v,.017))
        for u,h in (steps[0],steps[-1]):
            geo.panel(surface,arc(-1.927,u,.017),arc(-1.164,u,-.00012),arc(-1.164,u,.00012),arc(-1.927,u,h))
    rng = random.Random(274)
    # 弯心前后两条不连续的黑胶迹，避开车辆本身。
    for x in (-.973, .974, 2.11, 3.793, 5.582):
        for i in range(89 if MOTION else 14):
            u=rng.uniform(-34.,253. if MOTION else 8.)
            v=u+rng.uniform(1.08,10.34)
            start=x+rng.uniform(-.085,.085)
            strip(black,start,start+rng.uniform(.002,.009),u,v,.00011+.000005*i,step=.51)
    for _ in range(2660 if MOTION else 520):
        x = rng.uniform(-3.05,-.985) if rng.random()<.56 else rng.uniform(1.98,13.)
        s = rng.uniform(-17.,245. if MOTION else 11.)
        if -1.932<x<-1.15:
            continue
        z = .019 if x < -1.932 else .0016
        w=rng.uniform(.002,.008)
        geo.box(black,arc(x,s,z),(w*1.24,w*2.8,w*.68),rng.uniform(0,6.))


def catch_fence():
    steel = material('Armco • zinc', (.192,.219,.249), .39, .71)
    cap = material('Armco • highlighted bead', (.465,.484,.512), .294, .74)
    post = material('barrier steel', (.071,.085,.09), .67, .27)
    wall = weather('cast concrete', (.278,.286,.304), .799, .27)
    blue = material('retardant • ocean', (.012,.093,.157), .71)
    white = material('retardant • oyster', (.582,.598,.601), .66)
    red = material('retardant • oxide', (.41,.025,.013), .588)
    strands = material('catch fence', (.139,.144,.148), .713, .344)

    def wall_segment(x,s0,s1,z0,z1,mat,far_x=None):
        b = x if far_x is None else far_x
        geo.panel(mat,arc(x,s0,z0),arc(b,s0,z1),arc(b,s1,z1),arc(x,s1,z0))

    for i in (range(-94,282) if MOTION else range(-72,39)):
        u,v = i*1.127,(i+1)*1.127
        wall_segment(15.84,u,v,.0,1.0,wall)
        # 压型护轨的两道波纹与镀锌卷边。
        for level in (.088, .392, .695):
            section=[(15.65,0.),(15.63,.02),(15.54,.09),(15.54,.126),
                     (15.608,.159),(15.54,.20),(15.54,.238),(15.62,.28),(15.62,.296)]
            for (x,k),(y,t) in zip(section,section[1:]):
                wall_segment(x,u,v,level+k,level+t,cap if k in (.2,.238) else steel,y)
        for z in [1.13,1.744,2.37,3.07,3.72]:
            geo.tube(strands, arc(15.719,u,z),arc(15.719,v,z),.0087,4)
        wall_segment(15.513,u,v,.044,.128,post)
        if i%3==0:
            geo.tube(post, arc(15.801,u,.95),arc(15.801,u,3.76),.048)
            geo.tube(post, arc(15.801,u,3.75),arc(15.423,u,4.21),.048)
        geo.tube(cap,arc(15.42,u,4.21),arc(15.42,v,4.21),.014)
        if -38 < i < 19 or (MOTION and -74 < i < 253):
            for k in range(7):
                p = u+k*(v-u)/7
                for sign in (1,-1):
                    geo.tube(strands, arc(15.71,p,1.02),arc(15.71,p+sign*1.17,3.75),.00245,3)
    for i in (range(-129,401) if MOTION else range(-95,67)):
        s = (i+.5)*.768
        tone=blue if i%25<18 else (white if i%25<22 else red)
        geo.box(tone,arc(14.878,s,.527),(.811,.885,1.031),s/RADIUS)
        geo.box(tone,arc(14.878,s,1.03),(.741,.877,.077),s/RADIUS)


def terrace():
    concrete = material('bleachers', (.248,.273,.3), .8)
    truss = material('parasol • supports', (.434,.459,.514), .479, .39)
    black = material('parasol • rings', (.066,.089,.105), .41, .42)
    cream = material('parasols • fabric', (.716,.691,.658), .63, emission=.164)
    underside = material('parasol • woven shade', (.439,.421,.397), .72, emission=.08)
    red = material('parasol • stitch', (.418,.032,.039), .56)
    deck = material('parasol • blue trim', (.03,.074,.12), .57)
    seats=[material('bank '+str(k), color, .518) for k,color in enumerate(
           [(.382,.055,.034),(.548,.1,.058),(.477,.084,.036),(.184,.247,.324),(.366,.441,.517),(.76,.783,.834),(.092,.129,.178)])]
    rng = random.Random(45)
    # 环形阶梯，每行带有离散座椅和通道，不采用背景图。
    for n in range(13):
        x = 36.6+n*.723
        z = .82+n*.303
        for i in (range(-88,294) if MOTION else range(-48,-6)):
            u,v = i-.005,i+1.005
            geo.panel(concrete,arc(x-.39,u,z),arc(x+.38,u,z),arc(x+.38,v,z),arc(x-.39,v,z))
            geo.panel(concrete,arc(x-.39,u,z-.315),arc(x-.39,u,z),arc(x-.39,v,z),arc(x-.39,v,z-.315))
        for sector in (range(-13,44) if MOTION else range(-7,-1)):
            for j in range(18):
                s = sector*6.588+j*.327
                t = 5 if (n%12 in (2,10) or (n+sector*2)%19 in (7,8)) else rng.choice((0,1,2,6,1) if sector%2 else (3,4,3,6))
                geo.box(seats[t], arc(x+.18,s,z+.427),(.101,.422,.453),s/RADIUS)
                geo.box(seats[t], arc(x-.012,s,z+.249),(.439,.425,.052),s/RADIUS)
    for i in (range(-88,294) if MOTION else range(-47,-7)):
        geo.panel(concrete,arc(36.2,i,.0),arc(36.2,i,1.121),arc(36.2,i+1.,1.121),arc(36.2,i+1.,.0))
        geo.panel(deck,arc(36.154,i,.116),arc(36.154,i,.9),arc(36.154,i+1.,.9),arc(36.154,i+1.,.116))
        for z in (1.206,1.578):
            geo.tube(truss,arc(36.22,i,z),arc(36.22,i+1,z),.021)
        geo.tube(truss,arc(36.22,i,.87),arc(36.22,i,1.594),.036)
    # 错位的伞形悬挑屋顶，径向吊索与双层边桁架。
    for i in (range(-8,41) if MOTION else range(-4,3)):
        s = -26.7+i*7.958
        radius = 6.035
        x = 44.6
        c = Vector(arc(x,s,7.17+.38*math.cos(i*1.3)))
        top = c.z+2.102
        def disc(r,a,z):
            return c+Vector((r*math.cos(a),r*math.sin(a),z))
        geo.tube(truss,(c.x,c.y,0.),(c.x,c.y,top),.201,14)
        for k in range(32):
            a,b = k*TRIG/32,(k+1)*TRIG/32
            cross = [(0.,.061),(1.047,.415),(3.915,.665),(5.735,1.092),(radius,1.14)]
            for (r,z),(r1,z1) in zip(cross,cross[1:]):
                geo.panel(cream if k%3 else underside,disc(r,a,z),disc(r1,a,z1),disc(r1,b,z1),disc(r,b,z))
            geo.panel(red,disc(radius,a,.954),disc(radius,b,.954),disc(radius,b,1.14),disc(radius,a,1.14))
            geo.tube(black,disc(radius,a,.731),disc(radius,b,.731),.041)
            geo.tube(truss,disc(radius,a,.964),disc(radius,b,.964),.052)
            geo.tube(truss,disc(radius,a,.976),disc(radius,b,.734),.027)
            if k%2==0:
                geo.tube(truss,disc(.12,a,-.783),disc(5.96,a,.74),.046)
            if k%4==0:
                geo.tube(black,(c.x,c.y,top),disc(5.6,a,1.127),.015)
    for i in (range(-81,287,18) if MOTION else (-42.21,-29.35,-16.27,-1.32,11.22)):
        p=arc(25.9,i,0.)
        geo.tube(truss,p,(*p[:2],9.8),.074)
        for z in (9.64,10.00):
            geo.box(black,(*p[:2],z),(.314,1.71,.31), i/RADIUS)
            geo.box(cream,(p[0]-.156,p[1]-.156*math.sin(i/RADIUS),z),(.033,1.59,.244), i/RADIUS)


def day():
    sky(False)
    sun=(-.082,-.891,.797) if MOTION else (-.877,-.121,.751)
    sunlight(sun,7.97,(1.,.924,.812),1.068)
    curve_floor()
    catch_fence()
    terrace()
    # 画面外的维修站亮色窗框，提供车壳上的连续反射。
    cool = material('pit wall shadow',(.036,.044,.055),.552)
    rail = material('pit wall stripe',(.71,.717,.731),.433)
    for s in (range(-83,305,2) if MOTION else range(-33,34,2)):
        geo.box(cool,arc(-9.89,s,.7),(.395,1.807,1.53),s/RADIUS)
        geo.box(rail,arc(-9.86,s,1.52),(.417,1.807,.14),s/RADIUS)
    area('Reflected sky', (1.62, -1.38, 2.941), (0., -.43, .45), (6.47,.725), 153., (.767,.869,1.))
    area('White wall fill',(-3.771, .66, 1.57),(-.4, .03, .515),(5.928,.409),113., (1.,.953,.879))
    SCENE.view_settings.exposure = -.638
    SCENE.view_settings.gamma = .945


def wet_surface():
    tar = weather('pit asphalt',(.027,.037,.053),.413,.492,True,True)
    lane = weather('clean line',(.018,.022,.028),.578,.53,True,True)
    stripe = weather('enamel • wet white',(.434,.494,.518),.324,.37,True)
    yellow = weather('safety line',(.69,.295,.014),.339,.38,True)
    apron = weather('apron',(.113,.129,.158),.377,.36,True,True)
    groove = material('water channels',(.044,.054,.069),.231,.53)
    dark = material('slotted drain',(.007,.009,.013),.24,.321)
    if MOTION:
        # 垫层低于面层和排水槽，下沉接缝不再透出天空。
        geo.box(dark,(-1.,93.,-.058),(43.,424.,.11))
    for i in (range(-11,46) if MOTION else range(-4,19)):
        y = i*5.972
        geo.box(apron,(-7.45,y,-.0481),(7.153,5.961,.095))
        geo.box(groove,(-3.611,y,-.0097),(.472,5.951,.018))
        for j in range(92):
            k = y-2.943+j*.06468
            geo.box(dark,(-3.608,k,.0001),(.38,.031,.002))
        geo.box(yellow,(-4.391,y,.0003),(1.91,.128,.001))
        geo.box(stripe,(2.117,y,.0004),(.15,1.565,.001))
        geo.box(yellow,(2.884,y-.163,.0004),(1.433,.086,.001))
    for x0,x1,surface in ((-3.383,-1.017,tar),(-1.017,-.528,lane),(-.528,.539,tar),(.539,1.011,lane),(1.011,22.,tar)):
        geo.box(surface,((x0+x1)/2,93. if MOTION else 17.56,GROUND-.040),(x1-x0,400. if MOTION else 180.,.08))
    for x,mat,span in [(-4.102,stripe,.147),(-3.132,yellow,.134),(-2.659,stripe,.112),(2.72,stripe,.141),(2.941,yellow,.071)]:
        geo.box(mat,(x,93. if MOTION else 17.56,.00031),(span,393. if MOTION else 168.,.00089))


def numeral(text,mat,location,size):
    curve=bpy.data.curves.new('Pit • bay',type='FONT')
    curve.body=text
    curve.size=size
    curve.space_character=1.03
    curve.align_x='CENTER'
    curve.align_y='CENTER'
    curve.extrude=.003
    curve.materials.append(mat)
    obj=linked('Bay '+text,curve,True)
    obj.location=location
    obj.rotation_euler=(math.pi/2.,0.,math.pi/2.)


def garages():
    # 开敞维修格、闭合卷闸、带玻璃的楼上包厢和钢桁架。
    black = material('Garage graphite',(.017,.022,.033),.41,.4)
    metal = material('Brushed aluminium',(.169,.222,.259),.338,.69)
    shutter = material('Door • zinc',(.128,.147,.179),.394,.61)
    concrete = weather('Structural piers',(.252,.266,.279),.68,.29)
    navy = material('Garage enamel',(.009,.027,.064),.294,.21)
    safety = material('Garage orange',(.722,.089,.009),.37,.17)
    white = material('Garage linen',(.709,.779,.793),.657)
    ink = material('Door stencil',(.741,.773,.791),.65,emission=.923)
    glass = material('Glass • baffles',(.02,.052,.082),.129,.498)
    glass_light = material('Glass • hospitality',(.047,.081,.135),.209,.353,emission=1.44)
    tyre = material('Volumes • dark',(.009,.011,.017),.669)
    # 低机位会将成排灯管反射到近处的湿路上，电影布光保留明暗分区。
    lens = material('Fixture • blue',(.372,.685,1.),.379,emission=3.317 if MOTION else 8.44)
    amber = material('Fixture • open pit',(1.,.411,.109),.271,emission=3.989 if MOTION else 7.55)
    lamp = material('Fixture • white',(.843,.923,1.),.274,emission=4.371 if MOTION else 12.85)
    red = material('Fixture • status',(1.,.024,.009),.253,emission=4.22)
    rhythm = [lens,lens,lamp,amber,amber,lamp,lens]
    rng = random.Random(3187)
    spacing = 5.972
    x = -7.09
    for n in (range(-11,46) if MOTION else range(-4,18)):
        y = spacing*n+1.74
        offset = spacing*.5
        on = (n%4 != 2)
        light = rhythm[(n+3)%len(rhythm)]
        hue = (1.,.504,.184) if light==amber else ((.33,.674,1.) if light==lens else (.777,.876,1.))
        geo.box(navy, (x-5.11,y,1.822),(.319,spacing,3.64))
        geo.box(concrete, (x-2.54,y,3.526),(5.84,spacing,.257))
        geo.box(black, (x-2.41,y+offset,1.748),(5.225,.159,3.496))
        geo.box(metal, (x+.023,y+offset,1.768),(.268,.193,3.538))
        geo.box(black, (x+.267,y+offset,1.598),(.376,.342,3.196))
        geo.box(safety if n%3==1 else navy,(x+.514,y+offset,1.626),(.154,.465,3.248))
        geo.box(light,(x+.605,y+offset-.166,1.642),(.035,.033,3.186))
        geo.box(black,(x+.641,y+offset,.294),(.281,.555,.588))
        geo.box(metal,(x+.628,y+offset,.601),(.269,.553,.029))
        geo.box(safety,(x+.784,y+offset,.306),(.022,.48,.091))
        geo.box(black,(x+.246,y,3.385),(.511,spacing-.045,.625))
        geo.box(safety if n%3!=2 else shutter,(x+.518,y+offset-.921,3.393),(.064,1.006,.523))
        geo.box(lamp,(x+.222,y,3.041),(.161,spacing-.48,.061))
        numeral(f'{n+(13 if MOTION else 9):02d}',ink,(x+.563,y+offset-.921,3.389),.411)
        geo.box(red if n%2==1 else lens,(x+.528,y-offset+.67,3.361),(.031,.391,.093))
        # 前沿悬挑两米，灯带朝下打亮地面。每个工位均有真实深度。
        geo.box(black,(x+.774,y,3.932),(1.734,spacing,.589))
        geo.box(navy,(x+1.651,y,3.913),(.074,spacing-.04,.398))
        geo.box(metal,(x+1.71,y,3.722),(.143,spacing,.085))
        geo.box(lamp,(x+1.509,y,3.609),(.097,spacing-.092,.091))
        geo.box(lens,(x+1.709,y,4.098),(.019,spacing-.071,.039))
        for j in (-1,1):
            geo.tube(metal,(x+.044,y+j*2.246,3.126),(x+1.519,y+j*2.246,3.692),.038)
        if on:
            for k in (-.999,-2.423,-3.971):
                geo.box(lamp,(x+k,y,3.253),(.142,spacing-.912,.094))
            # 视线从车尾穿过工位前沿，能看到靠前的横向操作台和测时屏。
            sy = y+offset-.111
            for j in range(6):
                cx=x-.264-.786*j
                geo.box(shutter,(cx,sy,1.767),(.767,.052,2.593))
                geo.box(navy,(cx,sy-.043,1.703),(.772,.071,1.488))
                geo.box(safety,(cx,sy-.049,2.573),(.784,.046,.053))
                geo.box(light,(cx,sy-.13,2.989),(.766,.066,.023))
                if j < 4:
                    geo.box(black,(cx,sy-.376,.552),(.746,.672,1.03))
                    for z in (.252,.469,.677,.885):
                        geo.box(metal,(cx,sy-.744,z),(.679,.093,.026))
                    geo.box(white,(cx,sy-.405,1.065),(.782,.743,.039))
                    if j != 3:
                        geo.box(black,(cx,sy-.139,1.791),(.722,.137,.462))
                        geo.box(glass_light,(cx,sy-.211,1.791),(.662,.015,.381))
                        for r in range(5):
                            geo.box(light if r==0 else lens,(cx+.07,sy-.222,1.933-.068*r),
                                    (.075+rng.random()*.395,.009,.008))
                            geo.box(amber if r==0 else ink,(cx+.271,sy-.222,1.933-.068*r),(.093,.009,.042))
            for k in (.51,1.22,1.939):
                geo.tube(black,(x-k,sy-.442,2.851),(x-k,sy-.442,3.394),.047)
                geo.tube(metal,(x-k,sy-.353,2.85),(x-k,sy-.353,3.394),.022)
            geo.box(light,(x-4.925,y,2.267),(.042,spacing-.344,.097 if MOTION else .251))
            geo.box(metal,(x-4.842,y,.751),(.598,spacing-.271,1.462))
            for k in (-2,-1,0,1,2):
                y0=y+k*.935
                high=.789+.343*(k%2)
                geo.box(black,(x-3.616,y0,high/2),(.813,.873,high))
                for z in (.16,.34,.52,.7):
                    geo.box(metal,(x-3.19,y0,z),(.078,.673,.022))
                geo.box(lamp if k==1 else safety,(x-3.15,y0,.728),(.028,.282,.011))
            for k in (1.622,2.282):
                for j in (0,1,2):
                    z=.237+j*.424
                    geo.tube(tyre,(x-.955,y+k,z-.207),(x-.955,y+k,z+.204),.32,20)
            if -1 <= n <= 7 or (MOTION and -3 <= n <= 20):
                area('Floor '+str(n),(x-.423,y,2.883),(x+4.662,y-.329,.0),(4.559,.609),
                     147.+47*(n%2),hue,follow=True).visible_glossy=False
                area('Garage '+str(n),(x-1.725,y,3.072),(x-3.433,y,.71),(3.627,.538),109.,hue,follow=True)
        else:
            geo.box(shutter,(x,y,1.446),(.071,spacing-.211,2.893))
            for j in range(24):
                geo.box(black,(x+.038,y,j*.1198+.041),(.018,spacing-.223,.016))
            geo.box(navy,(x+.077,y,1.623),(.044,spacing-.263,.343))
        # 包厢反射与内部灯形成两层纵深。
        geo.box(concrete,(x-1.311,y,6.371),(4.113,spacing,.336))
        geo.box(black,(x-2.057,y,5.154),(.198,spacing,2.121))
        for j in range(4):
            t=y+(j-1.5)*spacing/4
            geo.box(metal,(x-.011,t-.701,5.21),(.183,.062,1.92))
            mat=glass_light if rng.random()<.535 else glass
            geo.box(mat,(x-.108,t,5.168),(.041,spacing/4-.033,1.928))
            if mat==glass_light:
                geo.box(light,(x-.063,t,5.932),(.047,spacing/4-.106,.092))
                geo.box(shutter,(x-.061,t,4.67),(.026,spacing/4-.104,.09))
            geo.box(black,(x+.517,t-.725,4.473),(.062,.052,.725))
        for h in (4.31,4.802):
            geo.tube(metal,(x+.517,y-offset,h),(x+.517,y+offset,h),.029)


def night():
    sky(True)
    wet_surface()
    garages()
    # 跑道对侧的桁架、检修光源，位置位于相机之外，仍然产生实物高光。
    metal = material('Reverse wall',( .061,.079,.104),.442,.581)
    glass = material('Reverse light',(.481,.758,1.),.194,emission=4.71)
    for y in (range(-69,274,7) if MOTION else range(-32,80,7)):
        geo.box(metal,(7.26,y,.573),(.331,7.,1.225))
        geo.box(glass,(7.21,y,1.218),(.387,6.786,.054))
        geo.tube(metal,(7.33,y,1.16),(7.33,y,6.24),.077)
        geo.box(glass,(7.26,y,6.293),(.128,1.31,.882))
        if MOTION and -18 < y < 119:
            # 固定于对面护墙的灯组随路面平移，经过车侧时在车漆与轮辋上留下高光。
            area('Pole • '+str(y),(6.992,y,6.21),(0.,y+.831,.44),(2.1,.561),
                 207.,(.51,.758,1.),follow=True)
    area('Pit lane fill',(4.871,1.257,3.496),(.314,.0,.529),(6.812,1.148),631.,(.503,.731,1.))
    area('Pit lane edge',(2.781,-1.141,1.725),(.321,.02,.483),(5.472,.241),99.7,(1.,.883,.765))
    area('Bank • amber',(-1.978,1.314,3.456),(0.,.36,.268),(4.228,.579),276.,(1.,.535,.228))
    area('Bank • contour',(-2.621,-.534,2.046),(-.246,-.316,.65),(5.1,.147),
         101.,(.446,.771,1.))
    area('Trailer',(.115,-4.119,2.365),(0.,-1.589,.542),(3.802,.807),236.,(.708,.804,1.),(1.,0.,0.))
    area('Gantry',(.877,4.117,2.511),(.05,1.368,.351),(4.865,.327),147.,(.672,.81,1.),(1.,0.,0.))
    # 跟拍直接使用真实灯珠在湿地的反射，静帧保留原先的摄影补光。
    if not MOTION:
        area('Red signal',(0.,-2.352,.35),(.226,-3.052,-.02),(.075,.069),2.85,(1.,.004,.002),(1.,0.,0.))
    if MOTION:
        # 雨灯的细小二极管照亮相邻的熏黑外圈，光心取自原车中央发光体。
        ris=SCENE.objects.get('RIS • red emitters')
        if ris:
            center=ris.matrix_world@(sum((Vector(p) for p in ris.bound_box),Vector())*.125)
            area('Rain • inner spill',center+Vector((.011,-.057,.004)),center,(.05,.071),
                 .069,(1.,.003,.001),(1.,0.,0.))
    SCENE.view_settings.exposure = -.827
    SCENE.view_settings.gamma = .961


def photo(name,eye,aim,angle,center,width,aperture,focus):
    # 用车体在像面的边界确定焦距。镜头位移保留新机位的余量与地平线，不改变车体比例。
    import numpy as np
    camera=bpy.data.cameras.new(name)
    obj=linked(name,camera)
    obj.location=eye
    obj.rotation_euler=(Vector(aim)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    obj.rotation_euler.rotate_axis('Z',math.radians(angle))
    camera.clip_start=.022
    camera.clip_end=560.
    camera.dof.use_dof=True
    camera.dof.aperture_fstop=aperture
    camera.dof.focus_distance=(Vector(eye)-Vector(focus)).length
    camera.dof.aperture_blades=9
    obj['ratio']=16./9.
    bpy.context.view_layer.update()
    lo,hi=np.full(2,np.inf),np.full(2,-np.inf)
    view=obj.matrix_world.inverted()
    for piece in CAR.children_recursive:
        if piece.type!='MESH' or piece.hide_render or not piece.data.vertices:
            continue
        points=np.empty((len(piece.data.vertices),3),dtype='f')
        piece.data.vertices.foreach_get('co',points.ravel())
        m=np.asarray(view@piece.matrix_world,dtype='f')
        p=points@m[:3,:3].T+m[:3,3]
        xy=p[:,:2]/(-p[:,2:])
        lo=np.minimum(lo,xy.min(0))
        hi=np.maximum(hi,xy.max(0))
    lens=width*36./(hi[0]-lo[0])
    camera.lens=lens
    camera.shift_x=(lo[0]+hi[0])*.5*lens/36.+.5-center[0]
    camera.shift_y=(lo[1]+hi[1])*.5*lens/36.+(.5-center[1])/obj['ratio']
    SCENE.camera=obj
    print('CIRCUIT',name,'lens',round(lens,3),'shift',camera.shift_x,camera.shift_y,
          'focus',camera.dof.focus_distance,flush=True)


def tracking(is_night):
    # 摄影机架锁定车辆。路面曝光位移 s=v·t，轮轴角位移由同一距离和轮胎半径计算。
    settings=SCENE.render
    fps=60
    settings.fps=fps
    settings.fps_base=1.
    settings.use_motion_blur=True
    speed=20.9 if is_night else 47.3
    shutter=1./(62 if is_night else 84)
    settings.motion_blur_shutter=shutter*fps
    if hasattr(settings,'motion_blur_position'):
        settings.motion_blur_position='CENTER'
    if hasattr(SCENE.cycles,'motion_blur_position'):
        SCENE.cycles.motion_blur_position='CENTER'
    if hasattr(bpy.context.preferences.edit,'keyframe_new_interpolation_type'):
        bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
    ctr=11
    initial=112. if is_night else 318.
    values=dict(Steer=0. if is_night else -math.degrees(math.atan(3.258/RADIUS)),Roll=initial,
                Aero=0.,Brake=0.,Throttle=.353 if is_night else .86,Service=0.,PitLift=0.,
                Rain=1. if is_night else .0,Clutch=0.,RPM=8160. if is_night else 10910.,
                Upshift=0.,Downshift=0.)
    for key,v in values.items():
        os.environ[key.upper()]=str(v)
        CAR[key]=v
    for frame in (ctr-1,ctr,ctr+1):
        distance=(frame-ctr)*speed/fps
        CAR['Roll']=initial+math.degrees(distance/.354)
        CAR.keyframe_insert(data_path='["Roll"]',frame=frame)
        if is_night:
            movement.location.y=-distance
            movement.keyframe_insert(data_path='location',index=1,frame=frame)
        else:
            movement.rotation_euler.z=-distance/RADIUS
            movement.keyframe_insert(data_path='rotation_euler',index=2,frame=frame)
    CAR.update_tag()
    SCENE.frame_set(ctr)
    print('CIRCUIT exposure',round(speed*3.6,2),'km/h',round(shutter*1000,3),'ms',
          round(math.degrees(shutter*speed/.354),2),'degrees',flush=True)


def route(night,t):
    # t 为本段第 0 帧起的秒数，距离与速度保持积分关系。两段内部均维持同一挡位。
    v0,a,rpm=(18.,.58,7020.) if night else (43.4,.8,10100.)
    speed=v0+a*t
    return t*(v0+.5*a*t),speed,rpm*speed/v0


def dolly(shot,u):
    # 机架坐标相对整车。端点各保留约一帧运动余量，避免硬切截断快门或相机起停。
    sin,cos,pi=math.sin,math.cos,math.pi
    s=u-.061*sin(TRIG*u)
    bow=sin(pi*s)
    if shot==0:
        # 左前逐渐转为左侧，阳光擦过前翼，弯道外侧的看台和路肩向画面右侧甩开。
        a=math.radians(31.4+29.3*s)
        r=8.806-1.377*s
        eye=(-r*sin(a),r*cos(a),.493+.193*s+.112*bow)
        aim=(0.,.257,.49)
        focus=(-.443,1.323-.461*s,.44)
        roll=-2.19-1.52*s-.478*bow
        fill=.764+.096*s
        center=(.529-.017*s,.459+.033*s)
        fstop=7.437
    elif shot==1:
        # 焦点从前轮外肩移至侧箱后腰。低于座舱边缘，不透过 Halo 俯拍空座。
        eye=(-2.987-.397*s+.353*bow,1.763-3.013*s,.333+.167*s+.058*bow)
        aim=(-.673,1.526-2.58*s,.354+.112*s+.032*bow)
        focus=(-.917+.215*s+.037*bow,1.607-2.68*s,.353+.108*s)
        roll=-3.09+1.16*s
        fill=0.
        center=(.5,.5)
        fstop=6.587
    elif shot==2:
        # 右前极低位跟车，轨迹止于过侧面，车身下方留出湿地倒影所需的空间。
        eye=(5.405+.918*s,2.965-3.464*s,.225+.153*s-.053*bow)
        aim=(.0,.268,.453)
        focus=(.616,.997-1.218*s,.441)
        roll=2.593-1.917*s
        fill=.844-.052*s
        center=(.474+.013*s,.547-.037*s)
        fstop=7.105
    else:
        # 从右后绕向尾部，摄影车逐渐松开，雨灯和扩散器保持在同一景深范围。
        a=math.radians(52.6-30.1*s)
        r=6.983+1.346*s
        eye=(r*sin(a),-r*cos(a),.487+.361*s+.048*bow)
        aim=(0.,-.479,.456)
        focus=(.553-.542*s,-1.224-.724*s,.482)
        roll=1.916-1.444*s+.516*bow
        fill=.872-.112*s
        center=(.469+.024*s,.478+.048*s)
        fstop=8.44
    # 悬挂支架的微幅运动仅作用于机位，振幅控制在毫米量级。
    phase=2.5*u*TRIG
    eye=Vector(eye)+Vector((.0012*sin(phase*1.1),.0016*cos(phase*.91),.0021*sin(phase*1.817)))
    q=(Vector(aim)-eye).to_track_quat('-Z','Y')
    q=q@Quaternion((0.,0.,1.),math.radians(roll+.035*sin(phase*1.23)))
    return eye,q,(eye-Vector(focus)).length,fstop,fill,center


def points_for_camera():
    # 使用实车网格的实际顶点，避开外接长方体在斜向投影时对前翼、尾翼宽度的高估。
    import numpy as np
    sets=[]
    for item in CAR.children_recursive:
        if item.type!='MESH' or item.hide_render or not item.data.vertices:
            continue
        pts=np.empty((len(item.data.vertices),3),dtype='f')
        item.data.vertices.foreach_get('co',pts.ravel())
        m=np.asarray(item.matrix_world,dtype='f')
        sets.append(pts@m[:3,:3].T+m[:3,3])
    return np.concatenate(sets)


def gate(points,eye,q):
    import numpy as np
    view=q.inverted().to_matrix().to_4x4() @ Matrix.Translation(-eye)
    m=np.asarray(view,dtype='f')
    p=points@m[:3,:3].T+m[:3,3]
    return p[:,:2]/(-p[:,2:])


def silhouette(points,shot):
    # 先找出轨迹上若干投影的极点，逐帧只投影这些点，避免重复遍历完整网格。
    import numpy as np
    indices=set()
    for i in range(11):
        eye,q,*_=dolly(shot,i/10.)
        view=gate(points,eye,q)
        indices.update(view.argmin(axis=0))
        indices.update(view.argmax(axis=0))
    return points[sorted(indices)]


def motion_camera(night):
    data=bpy.data.cameras.new(MOTION+' • 24 fps')
    obj=linked(MOTION+' • tracking',data)
    SCENE.camera=obj
    obj.rotation_mode='QUATERNION'
    obj['ratio']=16./9.
    data.sensor_fit='HORIZONTAL'
    data.sensor_width=36.
    data.clip_start=.029
    data.clip_end=650.
    data.dof.use_dof=True
    data.dof.aperture_blades=9
    titles=('弯心跟拍','掠过侧箱','雨后出站','尾灯追视')
    points=points_for_camera()
    last_q=None
    SCENE.timeline_markers.clear()
    for part in (0,1):
        shot=2*int(night)+part
        start=1+60*part
        SCENE.timeline_markers.new(f'{shot+1:02d} • {titles[shot]}',frame=start)
        support=silhouette(points,shot) if shot!=1 else None
        # 一台摄影机使用亚帧保护键，快门范围小于 ±0.22 帧。切镜在相邻快门间完成。
        for f in (-.355,*range(60),59.355):
            frame=start+f
            u=f/59.
            eye,q,distance,stop,fill,center=dolly(shot,u)
            if last_q is not None and last_q.dot(q)<0.:
                q.negate()
            last_q=q.copy()
            if fill:
                p=gate(support,eye,q)
                lo,hi=p.min(0),p.max(0)
                lens=min(fill*36./(hi[0]-lo[0]),.724*36./obj['ratio']/(hi[1]-lo[1]))
                data.shift_x=(lo[0]+hi[0])*.5*lens/36.+.5-center[0]
                data.shift_y=(lo[1]+hi[1])*.5*lens/36.+(.5-center[1])/obj['ratio']
            else:
                lens=51.2+2.635*math.sin(math.pi*u)
                data.shift_x=data.shift_y=0.
            obj.location=eye
            obj.rotation_quaternion=q
            data.lens=lens
            data.dof.focus_distance=distance
            data.dof.aperture_fstop=stop
            for key in ('location','rotation_quaternion'):
                obj.keyframe_insert(data_path=key,frame=frame)
            for key in ('lens','shift_x','shift_y','dof.focus_distance','dof.aperture_fstop'):
                data.keyframe_insert(data_path=key,frame=frame)
            if f in (0,30,59):
                print('CIRCUIT CAMERA',shot+1,frame,'xyz',*[round(x,3) for x in eye],
                      'mm',round(lens,2),'focus',round(distance,3),flush=True)


def drive_motion(night):
    # 用于跟拍的虚拟车架固定在原点。移动的是整个布景，太阳随弯道旋转。
    SCENE.frame_start,SCENE.frame_end=1,120
    settings=SCENE.render
    settings.fps=FPS
    settings.fps_base=1.
    settings.use_motion_blur=True
    settings.motion_blur_shutter=FPS/(62. if night else 84.)
    if hasattr(settings,'motion_blur_position'):
        settings.motion_blur_position='CENTER'
    if hasattr(SCENE.cycles,'motion_blur_position'):
        SCENE.cycles.motion_blur_position='CENTER'
    if hasattr(bpy.context.preferences.edit,'keyframe_new_interpolation_type'):
        bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
    if not night and settings.bl_rna.properties['motion_blur_shutter'].is_animatable:
        # 侧箱特写速度相同，但镜头贴近字标，使用较短快门保留小字和碳纤维。
        for frame,denominator in ((0,84),(60.355,84),(60.645,172),(121,172)):
            settings.motion_blur_shutter=FPS/denominator
            settings.keyframe_insert(data_path='motion_blur_shutter',frame=frame)
    # 白天从相同轮辋相位往回退五十整圈，保证 227 米全程在根节点的角度范围内。
    origin=112. if night else 318.-50.*360.
    constants=dict(Steer=0. if night else -math.degrees(math.atan(3.258/RADIUS)),
                   Aero=0.,Brake=0.,Throttle=.353 if night else .86,Service=0.,
                   PitLift=0.,Rain=1. if night else 0.,Clutch=0.,Upshift=0.,Downshift=0.)
    for key,value in constants.items():
        CAR[key]=value
    CAR.update_tag()
    bpy.context.view_layer.update()
    if not night:
        # 共用原车的 Spin 驱动和阿克曼转向，仅给各轴补偿其到弯心的半径差。
        for axle in ('FL','FR','RL','RR'):
            hub=SCENE.objects['Spin'+axle]
            p=hub.matrix_world.translation
            factor=math.hypot(p.x-PIVOT[0],p.y-PIVOT[1])/RADIUS
            drv=next(curve.driver for curve in hub.animation_data.drivers
                     if curve.data_path=='rotation_euler' and curve.array_index==0)
            drv.expression=f'-((v-({origin}))*{factor:.10f}+({origin}))*pi/180'
        cloud=SCENE.world.node_tree.nodes['Clouds • arc'].inputs['Angle']
    for f in range(-1,121):
        distance,speed,rpm=route(night,f/FPS)
        CAR['Roll']=origin+math.degrees(distance/.354)
        CAR['RPM']=rpm
        for key in ('Roll','RPM'):
            CAR.keyframe_insert(data_path=f'["{key}"]',frame=f+1)
        if night:
            movement.location.y=-distance
            movement.keyframe_insert(data_path='location',index=1,frame=f+1)
        else:
            movement.rotation_euler.z=-distance/RADIUS
            movement.keyframe_insert(data_path='rotation_euler',index=2,frame=f+1)
            cloud.default_value=distance/RADIUS
            cloud.keyframe_insert(data_path='default_value',frame=f+1)
    CAR.update_tag()
    SCENE.frame_set(1)
    bpy.context.view_layer.update()


def configure_motion():
    # 后端、降噪和采样沿用 source/cinema.py 的运行参数，CPU 小样关闭 GPU 降噪。
    settings=SCENE.render
    c=SCENE.cycles
    settings.engine='CYCLES'
    settings.resolution_percentage=100
    settings.resolution_x=int(os.getenv('WIDTH','1920'))
    settings.resolution_y=round(settings.resolution_x*9./16.)
    settings.pixel_aspect_x=settings.pixel_aspect_y=1.
    settings.film_transparent=False
    settings.image_settings.file_format='PNG'
    settings.image_settings.color_mode='RGB'
    settings.image_settings.color_depth=os.getenv('DEPTH','8')
    settings.image_settings.compression=17
    settings.use_persistent_data=bool(int(os.getenv('REUSE','0')))
    settings.use_sequencer=False
    c.device='CPU'
    backend=os.getenv('CYCLES_BACKEND','CPU').upper()
    if backend!='CPU':
        cfg=bpy.context.preferences.addons['cycles'].preferences
        cfg.compute_device_type=backend
        cfg.refresh_devices()
        for dev in cfg.devices:
            dev.use=dev.type==backend
        if any(dev.use for dev in cfg.devices):
            c.device='GPU'
    c.samples=int(os.getenv('SPP','32'))
    c.use_adaptive_sampling=True
    c.adaptive_threshold=float(os.getenv('THRESHOLD','.018'))
    c.adaptive_min_samples=min(7,c.samples)
    c.use_denoising=True
    c.denoiser=os.getenv('DENOISE','OPTIX') if c.device=='GPU' else 'OPENIMAGEDENOISE'
    c.denoising_input_passes='RGB_ALBEDO_NORMAL'
    if hasattr(c,'denoising_use_gpu'):
        c.denoising_use_gpu=c.device=='GPU' and bool(int(os.getenv('DENOISE_GPU','1')))
    if hasattr(c,'preview_denoising_use_gpu') and c.device=='CPU':
        c.preview_denoising_use_gpu=False
    c.use_auto_tile=bool(int(os.getenv('TILES','0')))
    c.tile_size=int(os.getenv('TILE_SIZE','1024'))
    c.seed=40
    c.use_animated_seed=False
    c.max_bounces=6
    c.glossy_bounces=4
    c.diffuse_bounces=2
    c.transparent_max_bounces=14
    c.sample_clamp_indirect=5.
    if os.getenv('EXPOSURE'):
        SCENE.view_settings.exposure=float(os.environ['EXPOSURE'])
    if os.getenv('SMALL'):
        settings.use_simplify=True
        c.texture_limit_render='2048'


def linear_exposure():
    # Blender 的自动贝塞尔端点会使首尾帧快门内的速度超出整帧设计值。
    # 这些曲线已逐帧采样，显式设置线性段，原生工程回读时也保持相同的快门位移。
    for owner in (SCENE,CAR,movement,SCENE.camera,SCENE.camera.data,SCENE.world.node_tree):
        animation=owner.animation_data
        if not animation or not animation.action:
            continue
        for layer in animation.action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for curve in bag.fcurves:
                        for point in curve.keyframe_points:
                            point.interpolation='LINEAR'
                        curve.update()


def sequence(entries,offset):
    # 命令行默认用该布景的局部帧，文件始终用十秒成片的总帧号。
    global_frames=bool(int(os.getenv('CIRCUIT_GLOBAL','0')))
    for spec in entries:
        values=[int(n) for n in spec.split('-')]
        first,last=values[0],values[-1]
        if global_frames:
            first,last=first-offset,last-offset
        if not (len(values)<=2 and 0<=first<=last<120):
            raise ValueError('每个场景 120 帧。使用本地 0-119，或开启 CIRCUIT_GLOBAL 指定总帧。')
        yield from range(first,last+1)


def complete_png(path):
    # 避免把残帧或小样当作正式分辨率的已有图片。
    if not path.is_file() or path.stat().st_size<46:
        return False
    with path.open('rb') as image:
        header=image.read(25)
        image.seek(-8,2)
        end=image.read(8)
    r=SCENE.render
    return (header[:8]==b'\x89PNG\r\n\x1a\n' and
            int.from_bytes(header[16:20],'big')==r.resolution_x and
            int.from_bytes(header[20:24],'big')==r.resolution_y and
            header[24]==int(r.image_settings.color_depth) and end==b'IEND\xaeB\x60\x82')


def print_frame(f,offset,decals):
    # 工程回读只检查指定帧的快门范围，不做图像渲染。适用于另存后复查切点和机架速度。
    cam=SCENE.camera
    mov=SCENE.objects['Circuit • '+MOTION+' moving scenery']
    night=bool(offset)
    meter=-mov.location.y if night else -mov.rotation_euler.z*RADIUS
    sun=() if night else SCENE.objects['Morning'].matrix_world.to_quaternion()@Vector((0.,0.,1.))
    exp=SCENE.render.motion_blur_shutter
    hubs=[SCENE.objects['Spin'+axle] for axle in ('FL','FR','RL','RR')]
    positions=[]
    angles=[]
    drift=0.
    for timecode in (f+1-.5*exp,f+1+.5*exp):
        floor=math.floor(timecode)
        SCENE.frame_set(floor,subframe=timecode-floor)
        positions.append(cam.matrix_world.translation.copy())
        angles.append([h.rotation_euler.x for h in hubs])
        for part,reference in decals.items():
            change=part.parent.matrix_world.inverted()@part.matrix_world-reference
            drift=max(drift,*(abs(v) for row in change for v in row))
    SCENE.frame_set(f+1)
    speeds=[(a-b)*.354*FPS/exp for a,b in zip(*angles)]
    print('CIRCUIT FRAME',offset+f,'xyz',*[round(a,4) for a in cam.location],
          'mm',round(cam.data.lens,3),'m',round(meter,4),'rpm',round(CAR['RPM'],2),
          'roll',round(CAR['Roll'],3),'sun',*[round(a,3) for a in sun],flush=True)
    print('CIRCUIT EXP',offset+f,'1/'+str(round(FPS/exp)),'camera_mm',
          round((positions[1]-positions[0]).length*1000.,3),
          'm/s FL FR RL RR',*[round(a,3) for a in speeds],
          'decals',len(decals),'drift',f'{drift:.2e}',flush=True)


def motion(entries):
    if MOTION not in ('Apex','Afterglow'):
        raise ValueError('CIRCUIT_MOTION 取 Apex 或 Afterglow')
    night=MOTION=='Afterglow'
    offset=120 if night else 0
    requested=list(sequence(entries,offset))
    start=time.monotonic()
    loaded=SCENE.get('circuit_motion')
    if loaded:
        if SCENE['circuit_motion']!=MOTION:
            raise ValueError('已保存的工程对应其他场景，请选择同名工程')
    else:
        build_set(MOTION)
        drive_motion(night)
        motion_camera(night)
        linear_exposure()
        # Blender 网格已生成，释放构造过程中用于拓扑合并的临时 Python 数据。
        geo.data.clear()
        SCENE.name='MCL40   /   '+MOTION
        SCENE['circuit_motion']=MOTION
        SCENE['circuit_offset']=offset
        SCENE['circuit_meters']=route(night,5.)[0]
        SCENE.render.filepath='//work/cinema/track/'+MOTION+'-####'
        SCENE.frame_set(1)
    configure_motion()
    if night and not loaded:
        wet_optics(137.,.38)
        bpy.context.view_layer.update()
    print('CIRCUIT MOTION',MOTION,offset,'frames',len(requested),'device',SCENE.cycles.device,
          'setup',round(time.monotonic()-start,2),flush=True)
    if os.getenv('SAVE_MOTION'):
        save=(ROOT/os.environ['SAVE_MOTION']).resolve()
        if save.suffix.lower()!='.blend' or save==(ROOT/'MCL40.blend').resolve():
            raise ValueError('SAVE_MOTION 需要独立的新 .blend 文件名')
        save.parent.mkdir(parents=True,exist_ok=True)
        bpy.context.preferences.filepaths.save_version=0
        SCENE.frame_set(1)
        if not bpy.data.texts.get('24 • 跟拍说明'):
            bpy.data.texts.new('24 • 跟拍说明').write(
                '2026-12-27 · Codex。24 fps，1 到 120 帧，两个镜头，时间轴第 61 帧切换。\n'
                f'当前工程对应成片第 {offset:04d} 到 {offset+119:04d} 帧，脚本按总帧号保存 PNG。\n'
                '摄影机、光源、布景和轮组均使用原生关键帧。车体固定在追踪机架原点。\n'
                '声音由程序合成。两场景各取同一十秒母带的对应五秒，按时间轴裁切。\n'
                '速度、机位和环境为艺术设计，无驾驶者。署名请见 Credits。\n')
            if night:
                bpy.data.texts['24 • 跟拍说明'].write(
                    'Rain 在 0 与 1 之间联动中央灯、端板灯、雨灯散射和地面反射。散射半径按 3840 像素画幅配置。\n'
                    '可在 Afterglow • signal response 调整两层光晕。亮度和范围均为夜景摄影设定。\n')
        # 音频在工程内打包。时间轴当地第 1 帧对应母带第 0 或第 120 帧。
        sound=ROOT/'renders/film/MCL40-Circuit.wav'
        editor=SCENE.sequence_editor or SCENE.sequence_editor_create()
        if not any(s.type=='SOUND' for s in editor.strips):
            recording=editor.strips.new_sound('MCL40 • Circuit',str(sound),1,1-offset)
            recording.frame_final_start=1
            recording.frame_final_end=121
            assert recording.frame_final_duration==120
        bpy.ops.file.pack_all()
        bpy.ops.wm.save_as_mainfile(filepath=str(save),compress=True)
    dest=(ROOT/os.getenv('DEST','work/cinema/track')).resolve()
    resume=bool(int(os.getenv('RESUME','1')))
    info=bool(int(os.getenv('CIRCUIT_INFO','0')))
    if info:
        SCENE.frame_set(1)
        films=('McLaren • livery film','Norris • lettering','LN1','HaloClub','HaloWork','HaloCat','Shanghai')
        decals={o:o.parent.matrix_world.inverted()@o.matrix_world for o in CAR.children_recursive
                if o.type=='MESH' and any(m and m.name.startswith(films) for m in o.data.materials)}
    for f in requested:
        path=dest/f'{offset+f:04d}.png'
        if resume and not info and complete_png(path):
            print('CIRCUIT SKIP',path.name,flush=True)
            continue
        SCENE.frame_set(f+1)
        bpy.context.view_layer.update()
        if info:
            print_frame(f,offset,decals)
            continue
        path.parent.mkdir(parents=True,exist_ok=True)
        SCENE.render.filepath=str(path)
        t=time.monotonic()
        bpy.ops.render.render(write_still=True)
        print('PRINT',path.name,SCENE.render.resolution_x,SCENE.render.resolution_y,
              SCENE.cycles.samples,SCENE.cycles.device,round(time.monotonic()-t,3),flush=True)


def wet_optics(energy,spill):
    # 夜间跟拍用独立的曝光补偿。只改摄影副本，保留整车原始材质和可编辑的亮度控制。
    car=SCENE.objects['MCL40']
    mat=bpy.data.materials['Red diode'].node_tree
    socket=mat.nodes['Principled BSDF'].inputs['Emission Strength']
    curve=mat.animation_data.drivers.find(socket.path_from_id('default_value'))
    assert curve.driver.variables['v'].targets[0].id==car
    curve.driver.expression=f'.115+{energy:.3f}*v'

    def follow(node,prop,power):
        # 与原车 Rain 同源，关闭时去除灯罩反射和镜头散射。
        driver=node.driver_add(prop).driver
        var=driver.variables.new()
        var.type='SINGLE_PROP'
        var.name='rain'
        var.targets[0].id=car
        var.targets[0].data_path='["Rain"]'
        driver.expression=f'{power:.4f}*rain'

    follow(SCENE.objects['Rain • inner spill'].data,'energy',spill)
    SCENE.render.use_compositing=True
    SCENE.render.compositor_device='CPU'
    g=bpy.data.node_groups.new('Afterglow • signal response','CompositorNodeTree')
    g.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    layer=g.nodes.new('CompositorNodeRLayers')
    layer.scene=SCENE
    layer.location=(-625,125)
    result=g.nodes.new('NodeGroupOutput')
    result.location=(545,125)
    effect=SCENE.compositor_effects.new('Afterglow • optics')
    effect.node_group=g
    effect.enable_for_render=True

    # 取相机真正看见的 13 + 15 + 15 颗灯珠，车库白灯与车漆高光不参与红光散射。
    name='Signal • source'
    channel=SCENE.view_layers[0].aovs.add()
    channel.name=name
    channel.type='COLOR'
    mask=mat.nodes.new('ShaderNodeOutputAOV')
    mask.aov_name=name
    mask.inputs['Color'].default_value=(1.,.007,.002,1.)
    mask.location=(310,-275)
    bpy.context.view_layer.update()
    frame=layer.outputs['Image']
    for i,(radius,amount) in enumerate(((18.,2.45),(69.,2.05))):
        blur=g.nodes.new('CompositorNodeBlur')
        blur.inputs['Type'].default_value='Gaussian'
        blur.label=f'Rain   /   {radius:.0f} px at 4K'
        radius*=SCENE.render.resolution_x/3840.
        blur.inputs['Size'].default_value=(radius,radius)
        blur.location=(-350,-284-268*i)
        g.links.new(layer.outputs[name],blur.inputs['Image'])
        blend=g.nodes.new('ShaderNodeMix')
        blend.clamp_factor=False
        blend.data_type='RGBA'
        blend.blend_type='ADD'
        follow(blend.inputs[0],'default_value',amount)
        blend.location=(-55+289*i,125)
        g.links.new(frame,blend.inputs[6])
        g.links.new(blur.outputs['Image'],blend.inputs[7])
        frame=blend.outputs[2]
    g.links.new(frame,result.inputs['Image'])

    # 中央灯由相互独立的圆孔透光。端板灯珠排列更密，维持较低的能量。
    center=bpy.data.materials['Red diode'].copy()
    center.name='Afterglow • RIS'
    SCENE.objects['RIS • red emitters'].data.materials[0]=center
    tree=center.node_tree
    central=tree.animation_data.drivers.find(socket.path_from_id('default_value'))
    central.driver.expression=f'.115+{energy*1.85:.3f}*v'
    optic=next(node for node in tree.nodes if node.type=='OUTPUT_AOV')
    optic.inputs['Color'].default_value=(1.85,.013,.0037,1.)


def build_set(name):
    global batch,movement,geo
    is_night=name=='Afterglow'
    batch=bpy.data.collections.new('94  •  '+name)
    SCENE.collection.children.link(batch)
    movement=linked('Circuit • '+name+' moving scenery')
    if not is_night:
        movement.location=PIVOT
    geo=SetPieces()
    SCENE.view_settings.view_transform='Standard'
    SCENE.view_settings.look='None'
    if is_night:
        night()
    else:
        day()
    geo.finish()


def shoot(entry):
    name,w=entry.split(':')
    if name not in ('Apex','Afterglow'):
        raise ValueError('请指定 Apex:4096 或 Afterglow:4096')
    is_night=name=='Afterglow'
    build_set(name)
    tracking(is_night)
    if is_night:
        photo(name,(5.32,-6.155,.709),(0.,-.274,.434),2.31,(.48,.479),.844,8.22,(.41,-.977,.533))
    else:
        photo(name,(-5.328,6.509,.861),(0.,.22,.52),-4.1,(.508,.446),.813,7.142,(-.45,1.13,.45))
    os.environ['LIGHT']=name
    SCENE.cycles.max_bounces=7
    SCENE.cycles.glossy_bounces=4
    SCENE.cycles.diffuse_bounces=2
    SCENE.cycles.sample_clamp_indirect=5.
    SCENE.cycles.use_denoising=True
    SCENE.render.image_settings.color_depth='8'
    SCENE.render.dither_intensity=1.
    sys.argv=['render.py','--',entry]
    runpy.run_path(str(HERE/'render.py'),run_name='__main__')
    batch.hide_render=True


if __name__=='__main__':
    os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
    sys.dont_write_bytecode=True
    if not SCENE.get('circuit_motion'):
        for o in SCENE.objects:
            if o.type=='LIGHT' or o.name.startswith(('Negative fill','Sweep •')):
                o.hide_render=True
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else None
    if MOTION:
        motion(args or [])
    else:
        os.environ.setdefault('DEST','renders/circuit')
        os.environ.setdefault('SPP','112')
        os.environ.setdefault('THRESHOLD','.011')
        for shot in (args if args is not None else ['Apex:4096','Afterglow:4096']):
            shoot(shot)
