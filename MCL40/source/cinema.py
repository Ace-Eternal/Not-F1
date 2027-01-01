"""2026-12-27 · Codex。MCL40 电影摄影和灯光台。

在正式车副本上增设布景、轨道、调光和控制关键帧。使用原生动画数据，
不注册回调。输出沿用源项目的 CYCLES_BACKEND、SPP、DEST 约定。
镜头位置为 GLB 米制坐标，时间为 24 fps 成片帧号（从 0 算起）。
"""
import os
import sys
import time
from math import cos, sin, pi, radians, tau
from pathlib import Path

import bpy as b
from mathutils import Vector as V, Matrix, Quaternion

ROOT = Path(__file__).resolve().parents[1]
s = b.context.scene
car = s.objects['MCL40']
cuts = [0, 96, 180, 264, 348, 420, 504, 588, 684, 744, 816, 888, 984, 1152]
titles = ['Ignition of light', 'No. 1', 'Front flap', 'Service', 'Carbon brake',
          'Six into one', 'Survival cell', 'Self check', 'Paddles', 'Rear wing',
          'Exhaust', 'Profile', 'Papaya']
s.frame_start, s.frame_end = 1, 1152
s.render.fps = 24
s.render.fps_base = 1.
s.name = 'MCL40   /   01   •   Light study'
s.timeline_markers.clear()
for n, (frame, title) in enumerate(zip(cuts, titles)):
    s.timeline_markers.new(f'{n+1:02}   /   {title}', frame=frame+1)
s.render.engine = 'CYCLES'
s.render.resolution_percentage = 100
s.render.image_settings.file_format = 'PNG'
s.render.image_settings.color_mode = 'RGB'
s.render.image_settings.color_depth = os.getenv('DEPTH', '8')
s.render.image_settings.compression = 17
# 和整车摄影命令共用缓存开关。多工程同时渲染时可在每帧结束后归还显存。
s.render.use_persistent_data = bool(int(os.getenv('REUSE','1')))
s.render.use_motion_blur = not bool(os.getenv('NO_BLUR'))
s.render.motion_blur_shutter = .38
s.render.film_transparent = False
s.cycles.device = 'CPU'
backend = os.getenv('CYCLES_BACKEND', 'OPTIX')
if backend != 'CPU':
    settings = b.context.preferences.addons['cycles'].preferences
    settings.compute_device_type = backend
    settings.refresh_devices()
    for d in settings.devices:
        d.use = d.type == backend
    if any(d.use for d in settings.devices):
        s.cycles.device = 'GPU'
s.cycles.samples = int(os.getenv('SPP', 32))
s.cycles.use_denoising = True
s.cycles.denoiser = os.getenv('DENOISE', 'OPTIX' if s.cycles.device=='GPU' else 'OPENIMAGEDENOISE')
s.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
# 多个场景同时占用显存时，可单独把整帧降噪交给 CPU，保留 GPU 光线追踪。
if hasattr(s.cycles,'denoising_use_gpu') and 'DENOISE_GPU' in os.environ:
    s.cycles.denoising_use_gpu = s.cycles.device=='GPU' and bool(int(os.environ['DENOISE_GPU']))
s.cycles.max_bounces = 6
s.cycles.glossy_bounces = 4
s.cycles.diffuse_bounces = 2
s.cycles.transparent_max_bounces = 14
s.cycles.sample_clamp_indirect = 4.5
s.cycles.adaptive_threshold = float(os.getenv('THRESHOLD', '.018'))
s.cycles.adaptive_min_samples = min(7, s.cycles.samples)
s.cycles.use_animated_seed = False
s.cycles.seed = 26
s.cycles.use_auto_tile = bool(int(os.getenv('TILES','0')))
s.cycles.tile_size = int(os.getenv('TILE_SIZE','1024'))
if os.getenv('SMALL'):
    s.render.use_simplify = True
    s.cycles.texture_limit_render = '2048'
s.view_settings.view_transform = 'Khronos PBR Neutral'
s.view_settings.look = 'None'
s.view_settings.exposure = -.445

def wb(p):
    return V((p[0], -p[2], p[1]))

def clamp(x):
    return min(1., max(0., x))

def ease(t):
    t = clamp(t)
    return t*t*(3.-2.*t)

def ramp(t, a, z):
    return ease((t-a)/(z-a))

def key(o, attr, val, frame):
    setattr(o, attr, val)
    o.keyframe_insert(data_path=attr, frame=frame+1)

def child(o):
    studio.objects.link(o)
    return o

def mesh(name, pts, faces, mat, smooth=False):
    data = b.data.meshes.new(name)
    data.from_pydata(pts, [], faces)
    data.materials.append(mat)
    if smooth:
        for poly in data.polygons:
            poly.use_smooth = True
    return child(b.data.objects.new(name, data))

def finish(name, color, metallic, rough):
    mat = b.data.materials.new(name)
    mat.use_nodes = True
    bs = mat.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (*color, 1.)
    bs.inputs['Metallic'].default_value = metallic
    bs.inputs['Roughness'].default_value = rough
    return mat, bs

def glow(name, color):
    mat = b.data.materials.new(name)
    mat.use_nodes = True
    graph = mat.node_tree
    bs = graph.nodes.new('ShaderNodeEmission')
    bs.inputs[0].default_value = (*color, 1.)
    graph.links.new(bs.outputs[0], graph.nodes['Material Output'].inputs['Surface'])
    return mat, bs.inputs[1]

def polar(r, a, h):
    return r*cos(a), r*sin(a)+.302, h

def lathe(name, profile, mat, n=384):
    # 切面按地板向墙的顺序取点。内侧法线向上，经圆角过渡到摄影棚内侧。
    p, f = [], []
    for j, (r, h) in enumerate(profile):
        for i in range(n):
            p.append(polar(r, tau*i/n, h))
            a = j*n+i
            k = j*n+(i+1)%n
            if j:
                f.append((a-n, a, k, k-n))
    return mesh(name, p, f, mat, True)

def slats(name, n, shape, mat, phase=0., skip=0):
    p, f = [], []
    for i in range(n):
        if skip and i%skip == 0:
            continue
        a = (i+phase)*tau/n
        r0, r1, h0, h1, width = shape(i)
        w = width/(r0+r1)
        k = len(p)
        for h in (h0,h1):
            for r, t in [(r0,a-w),(r1,a-w),(r1,a+w),(r0,a+w)]:
                p.append(polar(r,t,h))
        for ids in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
            f.append(tuple(k+i for i in ids))
    return mesh(name, p, f, mat)

def light(name, at, aim, along, spans, power, color, spec=True):
    d = b.data.lights.new(name, 'AREA')
    d.energy = power
    d.color = color
    d.shape = 'RECTANGLE'
    d.size, d.size_y = spans
    o = child(b.data.objects.new(name,d))
    o.location = wb(at)
    n = (o.location-wb(aim)).normalized()
    y = n.cross(wb(along)).normalized()
    o.rotation_euler = Matrix((y.cross(n), y, n)).transposed().to_euler()
    o.visible_glossy = spec
    return o

studio = b.data.collections.new('95  •  Film    /    Stage and turntable')
s.collection.children.link(studio)
s.objects['Sweep • slate'].hide_render = True
s.objects['Sweep • slate'].hide_viewport = True
# 用实际斜边、环形槽和窄定位刻线，在掠角处控制切线高光。
floor, floorbs = finish('Film • iron grey', (.021,.026,.036), .43, .315)
floorbs.inputs['Specular IOR Level'].default_value = .27
graph = floor.node_tree
geo = graph.nodes.new('ShaderNodeNewGeometry')
noise = graph.nodes.new('ShaderNodeTexNoise')
noise.inputs['Scale'].default_value = 154.
noise.inputs['Detail'].default_value = 2.45
graph.links.new(geo.outputs['Position'], noise.inputs['Vector'])
rough = graph.nodes.new('ShaderNodeMapRange')
rough.inputs[3].default_value = .254
rough.inputs[4].default_value = .39
graph.links.new(noise.outputs['Fac'], rough.inputs[0])
graph.links.new(rough.outputs[0], floorbs.inputs['Roughness'])
bump = graph.nodes.new('ShaderNodeBump')
bump.inputs['Strength'].default_value = .18
bump.inputs['Distance'].default_value = .00017
graph.links.new(noise.outputs['Fac'], bump.inputs['Height'])
graph.links.new(bump.outputs[0], floorbs.inputs['Normal'])
plate, _ = finish('Film • cool oxide', (.016,.021,.029), .13, .454)
rim, _ = finish('Film • bright edge', (.156,.177,.193), .818, .355)
wall, wallbs = finish('Film • fluted wall', (.034,.041,.057), .344, .457)
dark, _ = finish('Film • return', (.007,.011,.018), .47, .354)
inset, _ = finish('Film • etched inlay', (.043,.053,.063), .36, .392)
strip, red_power = glow('Film • copper reveal', (1.,.253,.048))
cold, blue_power = glow('Film • horizon', (.314,.492,.716))
lathe('Stage • bed', [(.001,-.005),(3.17,-.005),(3.21,-.0065),(3.229,-.0065),(3.232,-.0008),
                       (3.245,-.0004),(9.,-.0004),(10.6,.02),(11.55,.255),(11.86,.95),(11.94,8.)], plate)
deck = lathe('Stage • turntable', [(.001,-.00022),(3.184,-.00022),(3.19,-.00037),
                                    (3.193,-.00073),(3.195,-.002),(3.195,-.006)], floor)
lathe('Stage • rim', [(3.204,-.006),(3.205,-.0016),(3.206,-.0011),
                     (3.213,-.0011),(3.214,-.0024),(3.214,-.007)],rim)
slats('Stage • index', 240, lambda i:(3.134 if i%10==0 else 3.158,3.175,-.0005,-.00014,.0029), inset)
lathe('Stage • shadow line', [(10.53,.001),(10.53,.216),(10.55,.218),(10.55,.274),(10.61,.341),(10.61,7.8)],dark)
lathe('Stage • slot', [(10.502,.191),(10.502,.208)], strip)
lathe('Stage • cold return', [(10.51,.276),(10.51,.2794)], cold)
slats('Stage • baffles', 352, lambda i:(10.34,10.591,.354,6.5,.165),wall, .005, 11)
slats('Stage • fins', 352, lambda i:(10.323,10.53,.359,6.49,.011),rim, .408, 11)
for name in ('Tail • undercut','Tail • right return'):
    s.objects[name].visible_glossy = False
sweep = light('Film • tracing card',(-2.21,2.54,-3.35),(0,.448,-.69),(1,0,0),
              (2.86,.076),46.,(1.,.921,.779))
light('Film • cold rim',(1.96,1.41,1.63),(0,.515,.352),(0,0,1),
      (4.82,.20),99.,(.484,.704,1.))
light('Film • soft amber',(-1.18,.91,3.38),(0,.362,.796),(1,0,0),
      (2.46,.376),56.,(1.,.435,.152), False)
light('Film • blue wash',(2.73,3.36,4.158),(3.29,1.,8.8),(1,0,0),
      (3.4,1.4),548.,(.487,.628,1.),False)
light('Film • left wash',(4.3,3.41,-.5),(9.,.59,-.57),(0,0,1),
      (4.85,1.31),396.,(.478,.613,.899),False)
light('Film • north wash',(-1.51,3.15,-4.34),(-2.,.28,-9.),(1,0,0),
      (3.31,1.02),365.,(.456,.609,.895),False)
light('Film • detail return',(-.325,.709,-.842),(0,.56,-.663),(0,1,0),
      (.09,.126),.791,(.651,.815,1.),False)


# 每组给出摄影机两端、构图中心两端、合焦标记、焦距、光圈及滚转角。
# 焦点沿主光轴投影，保证偏心细节仍落在焦平面。
shots = [
    ((.03,.322,-9.17),(-.55,.529,-7.48), (0,.503,-1.24),(.121,.492,-1.19),
     (.04,.325,-2.7),(0,.66,-1.65),81,76,9,0,0),
    ((-.465,1.617,-2.248),(-.098,1.375,-2.509), (-.032,.634,-1.785),(.019,.653,-1.638),
     (-.054,.61,-1.89),(.026,.66,-1.645),64,71,8.5,5,-3),
    ((-1.49,.563,-3.379),(-.84,.611,-3.846), (-.444,.208,-2.604),(-.349,.204,-2.552),
     (-.76,.212,-2.338),(-.358,.222,-2.56),52,59,12,1,0),
    ((-6.02,4.02,-5.47),(-5.47,4.57,-4.76), (0,.399,-.59),(0,.353,-.56),
     (0,.435,-.684),(0,.452,-.755),40,37,15,0,0),
    ((-1.593,.511,-2.006),(-1.52,.417,-1.56), (-.815,.32,-1.72),(-.825,.367,-1.624),
     (-.758,.238,-1.771),(-.932,.351,-1.667),66,76,12,-4,0),
    ((-1.278,.521,1.164),(-1.23,.437,.675), (-.193,.333,.773),(-.218,.346,.661),
     (-.252,.318,.812),(-.268,.322,.689),60,67,16,0,1.7),
    ((-.603,1.325,.272),(-.231,1.405,-.019), (-.104,.727,-.425),(-.014,.566,-.573),
     (-.212,.842,-.378),(0,.589,-.619),42,48,9.6,-3,3),
    ((-.141,.693,-.247),(.019,.58,-.20), (-.005,.588,-.642),(.003,.565,-.64),
     (-.064,.622,-.624),(.006,.601,-.615),37,31,13,-1,0),
    ((.157,.642,-1.098),(-.074,.602,-1.099), (.019,.58,-.673),(-.014,.581,-.674),
     (.052,.583,-.674),(-.057,.586,-.669),38,41,14,2,-.5),
    ((1.103,1.128,3.981),(.492,1.436,3.969), (.073,.808,2.03),(.004,.843,2.055),
     (.368,.856,2.197),(-.247,.872,2.204),53,49,13,0,-2),
    ((-.52,.633,3.188),(-.155,.444,3.347), (0,.455,2.122),(0,.357,2.137),
     (0,.486,2.171),(0,.256,2.235),67,63,10,-1.8,0),
    ((-8.92,.568,1.88),(-8.89,.838,-1.392), (0,.493,-.214),(0,.478,-.412),
     (-.563,.649,-.568),(-.542,.484,-.67),51,51,10,0,0),
    ((-4.13,.629,-7.623),(-6.57,2.046,-7.263), (0,.475,-1.012),(0,.461,-.721),
     (-.644,.37,-1.674),(-.427,.532,-.94),62,62,11,0,0)
]
stills = {
    'Obsidian': ((-5.35,1.343,-7.731),(-.018,.471,-.87),(-.531,.476,-1.129),65,15,0,2.4),
    'Profile': ((-9.246,.876,.547),(0,.484,-.192),(-.62,.517,-.291),54,16,0,2.4),
    'Vertical': ((-1.164,6.938,-4.228),(.036,.428,-.60),(0,.649,-1.559),46,11,-13,9/16)
}
def view_coords(p, target, focus, roll=0):
    eye = wb(p)
    direction = (wb(target)-eye).normalized()
    orient = direction.to_track_quat('-Z','Y') @ Quaternion((0.,0.,1.),radians(roll))
    distance = max(.051, direction.dot(wb(focus)-eye))
    return eye, orient, distance

def camera(name):
    data = b.data.cameras.new(name)
    data.clip_start = .006
    data.clip_end = 35
    data.sensor_width = 36
    data.dof.use_dof = True
    data.dof.aperture_blades = 9
    obj = child(b.data.objects.new(name, data))
    obj.rotation_mode = 'QUATERNION'
    return obj

cine = s.camera = camera('Film • CinemaScope')
cine['ratio'] = 2.4
for name, cfg in stills.items():
    obj = camera(name)
    obj.location, obj.rotation_quaternion, obj.data.dof.focus_distance = view_coords(*cfg[:3],cfg[5])
    obj.data.lens, obj.data.dof.aperture_fstop, obj['ratio'] = cfg[3], cfg[4], cfg[-1]
    obj.hide_set(True)

def position(k, t):
    start, end, a, z, near, far, fl0, fl1, fstop, r0, r1 = shots[k]
    u = .58*t+.42*ease(t)
    if k in (0,3,7,12):
        u = .28*t+.72*ease(t)
    if k == 12:
        u = .17*t+.83*ramp(t,-.06,.864)
    p = V(start).lerp(V(end),u)
    # 绕车的两段为弧形轨道，视差在镜头内部连续变化。
    if k in (11,12):
        scale = 1.+(.014 if k==11 else .011)*sin(pi*u)
        p.x *= scale
        p.y *= scale
    focus = V(near).lerp(V(far),ramp(t, .174, .783))
    target = V(a).lerp(V(z),u)
    eye, q, d = view_coords(p,target,focus,r0+(r1-r0)*u)
    return eye, q, d, fl0+(fl1-fl0)*u, fstop

# 原件操纵链只接受物理输入，镜头里仍然由原有驱动器计算关节角与轮轴位置。
def actuation(t):
    a = ramp(t,8.30,9.48)*(1-ramp(t,10.96,11.)) + ramp(t,31.62,32.82)*(1-ramp(t,33.96,34.))
    v = .78*ramp(t,11.70,13.66)*(1-ramp(t,14.46,14.5))
    def click(at):
        return ramp(t,at-.107,at)*(1-ramp(t,at+.048,at+.173))
    check = clamp((t-25.4)/1.34)*(1-ramp(t,27.16,27.415))
    rpm = (9260+2940*check if 25.36<=t<=27.46 else 0.)
    rain = (.077+.923*ramp(t,34.26,34.35))*(1-ramp(t,45.8,47.6))
    return {'Aero':a, 'Service':v, 'Upshift':click(29.05), 'Downshift':click(30.01),
            'RPM':rpm, 'Rain':rain}

# 实际使用贴在方向盘屏幕上的 UV 来上电，关闭时仍保有可反射的保护层。
lcd = b.data.materials['Telemetry'].node_tree
shader = lcd.nodes['Principled BSDF']
image_node = shader.inputs['Base Color'].links[0].from_node
image_node.image = b.data.images.load(str(ROOT/'textures/SWCheck.png'),check_existing=True)
image_node.image.pack()
mix = lcd.nodes.new('ShaderNodeMixRGB')
mix.location = (-217,475)
mix.inputs[1].default_value = (.002,.004,.007,1.)
lcd.links.new(image_node.outputs[0],mix.inputs[2])
lcd.links.new(mix.outputs[0],shader.inputs['Base Color'])
lcd.links.new(mix.outputs[0],shader.inputs['Emission Color'])
shader.inputs['Emission Strength'].default_value = 1.09
for frame, amount in [(0,0.),(600,0.),(602,.037),(604,.82),(610,1.),(1151,1.)]:
    key(mix.inputs[0],'default_value',amount,frame)
# 熄灭灯珠保留镜面反光。供电阈值沿用源工程的十五路驱动器。
for mat in b.data.materials:
    if mat.name.startswith('SW • Rev '):
        bs = mat.node_tree.nodes['Principled BSDF']
        color = bs.inputs['Base Color']
        color.default_value = (*[v*.106 for v in color.default_value[:3]],1.)
        for d in mat.node_tree.animation_data.drivers:
            if d.data_path.endswith('default_value'):
                d.driver.expression = d.driver.expression.replace('else .22','else .012')

# 将检修镜头中可见的组写入原生可见性轨道，便于在另存的影片工程里逐帧复核。
wheel = set(s.objects['Rack'].children_recursive)
removed = set(s.objects['CarrierFL'].children_recursive)
removed.update(q for q in s.objects['CamberFL'].children if q.name.startswith('Shroud • disc '))
pu = set(s.objects['Powertrain'].children_recursive)
pu.update(x for x in s.objects if x.name.startswith(('Cell • monocoque','Cell • lower airbox')))
for suffix in ['L','R']:
    pu.difference_update(s.objects['Cooler'+suffix].children_recursive)
visible = [None]*13
visible[4],visible[5],visible[7],visible[8] = set(s.objects)-removed,pu,wheel,wheel
for obj in list(s.objects):
    if obj.type!='MESH' or not obj.parent:
        continue
    last = False
    for k in [4,5,6,7,9]:
        hide = visible[k] is not None and obj not in visible[k]
        if last != hide:
            key(obj,'hide_render',last,cuts[k]-1)
            key(obj,'hide_render',hide,cuts[k])
            last = hide

# 标定色温分组，保持暗面中仍可分辨碳布与胎壁。
lamps = {o:o.data.energy for o in s.objects if o.type=='LIGHT' and not o.name.startswith(('Lift •','Front rig •','Brake rig •'))}
for lamp in lamps:
    if lamp.name.startswith('Bench •'):
        lamp.hide_render = False
def lux(name, k, t, u):
    broad = name.startswith(('Silk','Fill','Horizon','Floor •','Nose •','Front right'))
    back = name.startswith(('Contour','Rim •','Tail •','Sill','Papaya','Film • cold rim','Film • soft'))
    bench = name.startswith('Bench •')
    slot = name.startswith(('Film • blue','Film • left','Film • north'))
    if bench:
        return 1.03 if k==5 else 0.
    if name.startswith('Film • detail'):
        return 1.7 if k in (7,8) else 0.
    if slot:
        return .24 if k==0 else .83
    if name.startswith('Film • tracing'):
        return .21+(.94 if k in (1,2,4,5,7,8,10) else .513)*sin(u*pi)
    if k == 0:
        if back:
            return .374 + .882*ramp(t,.62,.85)
        return .016+.132*ramp(t,.62,.85)+.566*ramp(t,2.1,2.39)
    if k in (1,2,3,4,5,6,7,8,9,10):
        if k in (7,8) and name.startswith(('Seat','Cockpit')):
            return .8
        if k==10 and name.startswith('Tail • undercut'):
            return .307
        return (.71 if broad else .945 if back else .963)
    return (.64 if broad else 1.13 if back else .805)


def index_of(frame):
    return next(k for k, stop in enumerate(cuts[1:]) if frame < stop)

def resolution(width, ratio):
    s.render.resolution_x = width
    s.render.resolution_y = 2*round(width/(2*ratio))

def program():
    cam = cine.data
    # 光源和镜头按不同变化率抽样，镜头边界有单独的端点和快门键，避免切镜之间的残影。
    lens_keys, power_keys, input_keys = set(), set(), set()
    for a,z in zip(cuts,cuts[1:]):
        lens_keys.update([a,z-1,*range(a,z,4)])
        power_keys.update([a,z-1,*range(a,z,12)])
        input_keys.update([a,z-1])
        if s.render.bl_rna.properties['motion_blur_shutter'].is_animatable:
            for f,shutter in [(a,0.),(a+1,.38),(z-2,.38),(z-1,0.)]:
                key(s.render,'motion_blur_shutter',shutter,f)
    power_keys.update([14,15,18,21,49,50,54,57,58,1099,1121,1146])
    for a,z in [(8.24,9.59),(11.68,13.69),(25.31,27.52),(28.88,29.28),
                (29.86,30.26),(31.57,32.88),(34.2,34.39),(45.8,47.65)]:
        input_keys.update(range(int(a*24),int(z*24)+2))
    previous = {}
    def aim(lamp,q,frame):
        # 旋转用符号连续的四元数，避免轨道越过正面时产生非预期的回转。
        if lamp in previous and previous[lamp].dot(q)<0.:
            q.negate()
        previous[lamp] = q.copy()
        key(lamp,'rotation_quaternion',q,frame)
    for f in sorted(lens_keys):
        k = index_of(f)
        u = (f-cuts[k])/(cuts[k+1]-cuts[k]-1)
        eye,q,d,fl,fstop = position(k,u)
        key(cine,'location',eye,f)
        aim(cine,q,f)
        key(cam,'lens',fl,f)
        key(cam.dof,'focus_distance',d,f)
        key(cam.dof,'aperture_fstop',fstop,f)
        p = V((-2.21+3.92*u,2.33+.47*sin(u*pi),-3.79+4.88*u))
        key(sweep,'location',wb(p),f)
        q = (wb((0,.424,-1.06+.97*u))-wb(p)).to_track_quat('-Z','Y')
        sweep.rotation_mode = 'QUATERNION'
        aim(sweep,q,f)
    for f in sorted(input_keys):
        for k,v in actuation(f/24).items():
            car[k] = v
            car.keyframe_insert(data_path='["'+k+'"]',frame=f+1)
    car.update_tag()
    bg = s.world.node_tree.nodes['Background']
    for f in sorted(power_keys):
        t = f/24.
        k = index_of(f)
        u = (f-cuts[k])/(cuts[k+1]-cuts[k]-1)
        fade = (1.-ramp(t,45.8,47.704))**1.27
        main = .063+.937*ramp(t,.62,1.24)
        for lamp,p in lamps.items():
            key(lamp.data,'energy',p*lux(lamp.name,k,t,u)*fade,f)
        key(red_power,'default_value',(.156+1.38*main)*fade,f)
        key(blue_power,'default_value',(.063+.45*main)*fade,f)
        key(bg.inputs[1],'default_value',(.019+.164*ramp(t,1.95,2.5))*fade,f)
    if s.view_settings.bl_rna.properties['exposure'].is_animatable:
        for f,e in [(0,-3.),(15,-.917),(26,-.445),(1099,-.445),(1132,-1.35),(1147,-12.5),(1151,-20.)]:
            key(s.view_settings,'exposure',e,f)
    s.frame_set(1)
    b.context.view_layer.update()

def prepare_film_scene(scene):
    """仅在渲染进程内按父级与显隐轨道整理同一刚体上的网格，原生交付保留全部部件。"""
    import bpy
    import numpy as np
    from collections import defaultdict
    from time import monotonic
    t=monotonic()
    # 具有形态键、约束、子件、修改器、单独变换曲线、驱动或自定义法线的零件不动。
    def fit(o):
        m=o.data
        if o.children or o.modifiers or o.constraints or m.shape_keys or m.animation_data:
            return False
        if m.users!=1 or m.has_custom_normals or not m.polygons or o.hide_viewport or o.hide_get():
            return False
        if o.animation_data and (o.animation_data.drivers or o.animation_data.nla_tracks):
            return False
        return all(slot.material and slot.link=='DATA' for slot in o.material_slots) and bool(o.material_slots)
    def motion(o):
        a=o.animation_data
        if not a or not a.action:
            return ()
        if len(a.action.layers)!=1 or len(a.action.layers[0].strips)!=1:
            return None
        bag=a.action.layers[0].strips[0].channelbag(a.action_slot)
        if not bag or any(f.data_path!='hide_render' or f.modifiers for f in bag.fcurves):
            return None
        return tuple(tuple((tuple(v.co),v.interpolation) for v in f.keyframe_points) for f in bag.fcurves)
    def cols(d,key,n=1,dtype='f'):
        x=np.empty(len(d)*n,dtype=dtype)
        d.foreach_get(key,x)
        return x.reshape(-1,n)
    def record(o):
        m=o.data
        slots=np.array([x.name for x in m.materials],dtype=object)
        return (cols(m.vertices,'co',3),cols(m.loops,'vertex_index',1,'i'),
                cols(m.corner_normals,'vector',3),slots[cols(m.polygons,'material_index',1,'i')],
                cols(m.polygons,'loop_total',1,'i'),cols(m.polygons,'use_smooth',1,'?'),
                *[cols(layer.uv,'vector',2) for layer in m.uv_layers])
    def matrix(m):
        return tuple(v for row in m for v in row)
    flag=('hide_render','visible_camera','visible_shadow','visible_diffuse','visible_glossy',
          'visible_transmission','visible_volume_scatter','is_holdout','is_shadow_catcher')
    sets=defaultdict(list)
    car=set(scene.objects['MCL40'].children_recursive)
    for o in list(scene.objects):
        if o not in car or o.type!='MESH' or not o.parent or not fit(o): continue
        keys=motion(o)
        if keys is None: continue
        sig=(o.parent.name,matrix(o.matrix_basis),matrix(o.matrix_parent_inverse),
             tuple((uv.name,uv.active,uv.active_render) for uv in o.data.uv_layers),
             tuple(getattr(o,k) for k in flag),keys)
        sets[sig].append(o)
    # 只处理材质不依赖各网格独立包围盒或随机对象标识的集合。
    def local_shader(mat):
        if not mat.node_tree: return False
        for node in mat.node_tree.nodes:
            if node.type=='OBJECT_INFO' and any(q.is_linked for q in node.outputs): return True
            if node.type=='TEX_COORD' and node.outputs['Generated'].is_linked: return True
        return False
    source=len(scene.objects)
    tri=0
    corner=0
    err=[0.,0.,0.]
    for group in sets.values():
        if len(group)<2: continue
        if any(local_shader(m) for m in {m for o in group for m in o.data.materials}): continue
        dest=group[0]
        # 保留逐面材质与顶点序，核对平滑标志、角点法线和每一套 UV。
        old=[record(o) for o in group]
        start=0
        for r in old:
            r[1][:]+=start
            start+=len(r[0])
        raw=[np.concatenate(p) for p in zip(*old)]
        with bpy.context.temp_override(object=dest,active_object=dest,selected_objects=group,
                                       selected_editable_objects=group):
            state=bpy.ops.object.join()
            assert state=={'FINISHED'},dest.name
        merged=record(dest)
        assert len(merged)==len(raw)
        for i,(arr,orig) in enumerate(zip(merged,raw)):
            assert arr.shape==orig.shape,(dest.name,i,arr.shape,orig.shape)
            if i==0 or i==2 or i>5:
                slot=0 if i==0 else 1 if i==2 else 2
                err[slot]=max(err[slot],float(np.max(np.abs(arr-orig))))
            else:
                assert np.array_equal(arr,orig),(dest.name,i,'order')
        tri+=len(merged[1])-2*len(merged[4])
        corner+=len(merged[2])
    bpy.context.view_layer.update()
    stats=dict(source=source,result=len(scene.objects),joined=source-len(scene.objects),
               triangles=tri,corners=corner,max_delta=err,seconds=round(monotonic()-t,3))
    print('FILM GROUPS',stats,flush=True)
    assert err[0]==0 and err[1]<1.e-6 and err[2]==0,stats
    return stats


def render_to(path):
    s.render.filepath = str(path)
    start = time.monotonic()
    b.ops.render.render(write_still=True)
    print('PRINT',path.name,s.frame_current-1,s.render.resolution_x,s.render.resolution_y,
          s.cycles.samples,s.cycles.device,round(time.monotonic()-start,3),flush=True)

def main():
    start = time.monotonic()
    program()
    dest = ROOT/os.getenv('DEST','work/cinema/frames')
    dest.mkdir(parents=True, exist_ok=True)
    width = int(os.getenv('WIDTH','3840'))
    resolution(width, 2.4)
    print('PROGRAM',len(cuts)-1,s.frame_end,len(b.data.actions),round(time.monotonic()-start,2),flush=True)
    if os.getenv('SAVE_FILM'):
        b.context.preferences.filepaths.save_version = 0
        s.frame_set(1059)
        s.render.use_sequencer = False
        track = s.sequence_editor_create().strips.new_sound(
            'MCL40 • Original mechanical sound',str(ROOT/'renders/film/MCL40-Foley.wav'),1,1)
        assert track.frame_final_duration==1152
        s.render.filepath = '//work/cinema/animation/'
        b.data.texts.new('01 • 分镜说明').write(
            '2026-12-27 · Codex。24 帧每秒。第 1 帧对应电影第 0 帧。时间轴的十三枚标记为切点。\n'
            '各镜头使用摄影机与灯具的关键帧，MCL40 根节点控制展翼、拆轮、换挡灯、拨片和雨灯。\n'
            '两段主动翼动作放慢以展示连杆。检修镜头以渲染可见性为准。以 F12 或渲染视图检查。静帧摄像机另有 Obsidian、Profile 和 Vertical。\n'
            '机械拟音在 renders/film/MCL40-Foley.wav，和首帧对齐。棚拍主工程在 MCL40.blend。\n'
        )
        b.ops.file.pack_all()
        b.ops.wm.save_as_mainfile(filepath=str(ROOT/os.getenv('SAVE_FILM')),compress=True)
    entries = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    # 原生保存、静态摄影、GLB 与展厅保持完整的部件树。只对逐帧渲染做临时合并。
    if os.getenv('GROUP_STATIC')=='1' and entries and not any(':' in e for e in entries):
        prepare_film_scene(s)
    for entry in entries:
        if ':' in entry:
            name,w = entry.split(':')
            assert name in stills
            s.frame_set(1059)
            s.camera = s.objects[name]
            s.render.use_motion_blur = False
            resolution(int(w),s.camera['ratio'])
            render_to(dest/(name+'.png'))
            s.camera = cine
            s.render.use_motion_blur = not bool(os.getenv('NO_BLUR'))
            resolution(width,2.4)
            continue
        values = [int(i) for i in entry.split('-')]
        for frame in range(values[0],values[-1]+1):
            assert 0<=frame<1152
            path = dest/f'{frame:04}.png'
            if os.getenv('RESUME') and path.exists():
                with path.open('rb') as stream:
                    stream.seek(-8,2)
                    if stream.read(4)==b'IEND':
                        continue
            s.frame_set(frame+1)
            b.context.view_layer.update()
            render_to(path)

main()
