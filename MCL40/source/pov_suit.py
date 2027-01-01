"""2026-12-26 · Codex。基于 W17/source/driver.py 与 SF26/source/driver.py 的连续截面。
使用 MCL40 座舱、手轮和手套实测尺寸。输入为车体毫米，最后一次性转为 Blender 米。
"""
from collections import defaultdict
from math import pi, tau

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree


def unit(p):
    return p/np.maximum(np.linalg.norm(p, axis=-1, keepdims=True), 1.e-9)


def interpolate(keys, t):
    # 依次穿过尺寸表中的每个控制截面，端部不外推。
    values = np.asarray(keys)
    f = np.clip(t, 0., 1.)*(len(values)-1)
    i = np.minimum(f.astype('i'), len(values)-2)
    u = (f-i)[...,None]
    a, b, c, d = (values[np.clip(i+k,0,len(values)-1)] for k in (-1,0,1,2))
    return b+.5*u*((c-a)+u*((2*a-5*b+4*c-d)+u*(3*(b-c)+d-a)))


def bell(x):
    return np.exp(-np.clip(x,-9,9)**2)


def fold(x, r):
    # 一道受力褶由一道低谷和相邻的两条凸脊构成。
    return .83*bell((x+1.89*r)/(1.23*r))-bell(x/r)+.64*bell((x-2.78*r)/(1.63*r))


def section(keys, kind, s):
    def position(t, a, outset=0.):
        t, a = np.broadcast_arrays(np.asarray(t), np.asarray(a))
        x, y, z, w, h, angle = np.moveaxis(interpolate(keys,t), -1, 0)
        sn, cs = np.sin(a), np.cos(a)
        if kind == 'sleeve':
            roll = (1.6*fold(t-.499+.075*sn+.018*s,.027)
                    +1.75*fold(t-.629+.071*sn+.032*np.sin(2*a),.026)
                    +1.67*fold(t-.805-.067*sn+.021*cs,.022)
                    +.95*fold(t-.375+.047*np.sin(3*a),.021))
            crush = 1.3*np.sin(t*56+1.1*sn+.7*cs+s*.47)*bell((t-.58)/.32)
            forearm = (2.35*fold(t-.368+.12*sn-.054*s,.0175)*bell((sn+.03)/.72)
                       +1.89*fold(t-.493+.058*sn+.059*s,.014)*bell((sn-.25)/.57))
            drape = (1.23*roll+crush+forearm+1.12*np.cos(a*7-1.33*t)+.33*np.cos(a*15+2.7*t))*np.sin(pi*t)
        elif kind == 'cuff':
            # 长袖筒的主要拉纹沿前臂延伸，腕口局部受压并环向堆积。
            ribbon = (.69*np.cos(6*a+t*2.3+s*.27)+.42*np.cos(9*a-3*t)
                      +.35*np.cos(13*a-2.9*t+1.36*sn))
            wrist = (1.11*fold(t-.806+.021*sn,.017)+1.02*fold(t-.886-.026*sn,.013)
                     +.64*fold(t-.945+.013*cs,.012))
            tension = 1.14*fold(t-.654+.114*sn,.039)*bell((sn-.58)/.64)
            rolling = (.84*fold(t-.414+.157*sn+.042*cs,.026)*bell((sn-.42)/.73)
                       +1.26*fold(t-.716-.044*sn+.037*cs,.028)*bell((sn+.26)/.78))
            drape = 1.41*ribbon*np.sin(pi*t)**.78 + 1.56*wrist + 1.6*tension + 1.15*rolling
        else:
            pleats = (2.26*fold(t-.368+.041*sn,.017)
                      +1.52*fold(t-.441+.021*sn+.009*cs,.014)
                      +1.26*fold(t-.517-.024*sn,.012)
                      +1.73*fold(t-.677+.024*np.sin(2*a),.012)
                      +1.36*fold(t-.74-.021*sn,.018))
            tension = .56*np.sin(t*95+sn*2.7+s*.54)*bell((t-.49)/.26)
            seated = (2.83*fold(t-.255+.031*sn+.012*cs,.018)
                      +1.96*fold(t-.319-.047*sn+.017*np.cos(a*2),.015))
            # 前侧布片沿股面拉紧，两侧朝膝弯收拢。左右膝的折线以不同角度汇向拼缝。
            gather = (4.16*fold(t-.37+.058*sn+.014*s+.017*cs,.0081)*bell((a+.19)/.593)
                      +3.31*fold(t-.322-.052*sn+.021*s-.011*cs,.0068)*bell((a-.52)/.617)
                      +3.59*fold(t-.402-.031*sn-.017*s+.022*cs,.0075)*bell((a-.37)/.56)
                      +2.73*fold(t-.254+.059*sn+.027*s+.006*cs,.0086)*bell((a+.13)/.75)
                      +2.76*fold(t-.438+.056*sn+.021*s,.0073)*bell((a+.4)/.58))
            # 上腿的布面受到坐姿挤压，折线从外侧向大腿中部消失。避免左右腿完全镜像。
            lap = (3.37*fold(t-.278+.041*sn-.019*s+.012*np.sin(4*a),.0049)*bell((a+.11)/.64)
                   +3.28*fold(t-.315+.067*sn-.016*s-.014*cs,.0054)*bell((a-.26)/.62)
                   +3.78*fold(t-.352-.024*sn-.019*s-.019*np.sin(2*a),.0052)*bell((a+.08)/.62)
                   +3.25*fold(t-.408-.036*sn+.014*s-.009*np.sin(3*a),.0049)*bell((a+.16)/.55)
                   +2.96*fold(t-.459+.043*sn+.015*s,.0053)*bell((a-.14)/.48))
            x = x+(2.52+1.82*s)*bell((t-.357)/.139)
            y = y-3.25*s*bell((t-.459)/.126)
            folds = 1.28*pleats+1.62*seated+tension+.87*gather+lap
            drape = (folds+1.63*np.cos(5*a-2.3*t)+.72*np.cos(10*a+1.3))*np.sin(pi*t)
        width = w+outset+drape
        depth = (h+outset+drape)*cs
        return np.stack((s*(x+width*sn), y+np.cos(angle)*depth, z+np.sin(angle)*depth), axis=-1)
    return position


def profile_to_length(points, spacing):
    p = np.asarray(points)
    distance = np.r_[0.,np.linalg.norm(np.diff(p,axis=0),axis=1).cumsum()]
    steps = np.linspace(0,distance[-1],max(3,1+int(np.ceil(distance[-1]/spacing))))
    return np.array([np.interp(steps, distance, key) for key in p.T]).T


def local_visibility(surface, sign):
    """用相邻衣片的地平角估算局部遮蔽，保持展开区域的原色。"""
    tangent = np.roll(surface,-1,axis=1)-np.roll(surface,1,axis=1)
    normal = sign*unit(np.cross(tangent,np.gradient(surface,axis=0)))
    shade = np.zeros(normal.shape[:2])
    along = np.arange(len(surface))
    for i,j in ((1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1)):
        horizon = np.zeros_like(shade)
        for r in (1,2,3,5,8,12):
            line = np.clip(along+i*r,0,len(along)-1)
            d = np.roll(surface[line],j*r,axis=1)-surface
            sine = (unit(d)*normal).sum(axis=-1)
            horizon = np.maximum(horizon,sine)
        shade += horizon*horizon
    return np.asarray((1.-shade/8.)**1.56,'f')


class Sewing:
    """将同一部位的线迹批成单网格，保留机缝的间距和每一针的弧度。"""
    def __init__(self):
        self.batches = defaultdict(list)

    def pipe(self, name, mat, points, radius, n=7, closed=False):
        p = np.asarray(points)
        d = np.roll(p,-1,axis=0)-np.roll(p,1,axis=0)
        if not closed:
            d[0] = p[1]-p[0]
            d[-1] = p[-1]-p[-2]
        tangent = unit(d)
        forward = np.eye(3)[np.argmin(np.max(np.abs(tangent),axis=0))]
        normal = unit(np.cross(tangent,forward))
        binormal = np.cross(tangent,normal)
        a = np.arange(n)*tau/n
        radial = normal[:,None,:]*np.cos(a)[None,:,None]+binormal[:,None,:]*np.sin(a)[None,:,None]
        q = p[:,None,:]+radius*radial
        ids = np.arange(len(p)*n).reshape((-1,n))
        across = np.roll(ids, -1, axis=1)
        faces = np.stack((ids, across, np.roll(across,-1,axis=0), np.roll(ids,-1,axis=0)),axis=-1)
        if not closed:
            faces = faces[:-1]
        self.batches[(name,mat)].append((q.reshape((-1,3)),faces.reshape((-1,4))))

    def stitch(self, name, mat, points, normal, radius=.164, pitch=2.75, contour=None):
        p = profile_to_length(points,pitch)
        tangents = unit(np.diff(p,axis=0))
        mid = .5*(p[:-1]+p[1:])
        n = normal(mid) if callable(normal) else np.tile(normal,(len(mid),1))
        across = unit(np.cross(tangents,n))
        up = unit(np.cross(across,tangents))
        v = np.linspace(.036,.875,5)
        centers = p[:-1,None,:]+(p[1:]-p[:-1])[:,None,:]*v[None,:,None]
        if contour is not None:
            centers = contour(centers.reshape((-1,3)),.059).reshape(centers.shape)
        centers += (.28*np.sin(pi*v)-.115)[None,:,None]*up[:,None,:]
        a = np.arange(5)*tau/5
        shell = across[:,None,:]*np.cos(a)[None,:,None]+up[:,None,:]*np.sin(a)[None,:,None]
        q = centers[:,:,None,:]+radius*shell[:,None,:,:]
        ids = np.arange(len(mid)*25).reshape((-1,5,5))
        across = np.roll(ids,-1,axis=2)
        faces = np.stack((ids[:,:-1], across[:,:-1], across[:,1:], ids[:,1:]),axis=-1)
        self.batches[(name,mat)].append((q.reshape((-1,3)),faces.reshape((-1,4))))

    def assembly(self):
        for (name, mat), data in self.batches.items():
            v, f = [], []
            offset = 0
            for p, q in data:
                v.append(p)
                f.append(q+offset)
                offset += len(p)
            yield name,mat,np.concatenate(v),np.concatenate(f)


def glove_seams(sewing, hand, quads, paths, center, sign):
    # 直接从雕刻后的曲面投射边线，指侧的卷边不会穿过虎口或悬在空中。
    tree = BVHTree.FromPolygons(hand.tolist(), quads.tolist())
    def project(origin, axis, maxdist=140.):
        hit, normal, _, _ = tree.ray_cast(origin, axis, maxdist)
        if hit is None:
            raise ValueError(('glove seam',origin,axis))
        return (np.asarray(hit)+np.asarray(normal)*.14)*[sign,1,1]+center
    thumb = [(106.1,-27.8),(102.5,-21),(96.5,-12),(91.1,-3),(86.9,7),(84.9,17),
             (85.8,24.4),(88.7,30),(92.3,35.4+.63*sign),
             (96.8,39.64+1.11*sign),(101.2,41.89+1.41*sign),(104.6,42.74+1.45*sign)]
    for dx in (0.,1.02):
        points = interpolate(thumb, np.linspace(0,1,122))
        direction = unit(np.gradient(points,axis=0))
        offset = dx*direction[:,[1,0]]*(1,-1)
        q = np.array([project((u,v,110.),(0,0,-1)) for u,v in points+offset])
        # 锁边经过拇指上缘后朝向握把一侧收口。
        q[-7:,2] -= np.linspace(0.,1.39,7)**2
        if dx:
            sewing.stitch('Glove side lock', 'topstitch', q, (0,0,1),.171,2.08)
        else:
            sewing.pipe('Glove piping', 'overlock', q,.39)
    # 每根手指的外包边沿指骨两侧连续绕过指尖。由轴线向外投射，以免串到邻指。
    for j, path in enumerate(paths[:4]):
        line = interpolate(path,np.linspace(.153,1.,99))
        tangent = unit(np.gradient(line,axis=0))
        dorsal = unit(np.cross(tangent,(0,1,0)))
        side = np.cross(dorsal,tangent)
        a = np.linspace(0,pi,33)[1:-1,None]
        cap = np.cos(a)*side[-1]+np.sin(a)*tangent[-1]
        positions = np.vstack((line, np.tile(line[-1],(len(cap),1)),line[::-1]))
        spans = np.vstack((side,cap,-side[::-1]))
        back = np.vstack((dorsal,np.tile(dorsal[-1],(len(cap),1)),dorsal[::-1]))
        directions = unit(spans+.52*back)
        block, stitch, normals = [], [], []
        for p,d,b in zip(positions,directions,back):
            hit, n, _, distance = tree.ray_cast(p,d,16.4)
            if hit is None or n.dot(d)<.32:
                if len(block)>40:
                    break
                block.clear()
                stitch.clear()
                normals.clear()
                continue
            q = (np.asarray(hit)+np.asarray(n)*.095)*[sign,1,1]+center
            if block and np.linalg.norm(q-block[-1])>3.9:
                if len(block)>40:
                    break
                block.clear()
                stitch.clear()
                normals.clear()
            block.append(q)
            n = np.asarray(n)
            inward = unit(b-n*np.dot(n,b))
            stitch.append(q+inward*[sign,1,1]*.762)
            normals.append(n*[sign,1,1])
        if len(block)>60:
            sink = np.zeros(len(block))
            sink[:7] = np.linspace(.827,0.,7)
            sink[-7:] = sink[6::-1]
            block = np.array(block)-sink[:,None]*np.array(normals)
            stitch = np.array(stitch)-sink[:,None]*np.array(normals)
            def thread_up(mid):
                near = np.argmin(np.linalg.norm(mid[:,None,:]-np.array(stitch)[None,:,:],axis=2),axis=1)
                return np.asarray(normals)[near]
            sewing.pipe('Finger binding', 'piping', block,.394)
            sewing.stitch('Finger overlock','topstitch',stitch,thread_up,.146,2.16)


def dress(collection, owner, materials, wc, sign, vertices, quads, paths, art, fibre):
    """按左右分组。掌内坐标依附实测轴心，前臂与膝腿依附座舱轮廓。"""
    label = 'L' if sign < 0 else 'R'
    sewing = Sewing()
    def part(name, material, v, f, cut=None, knit=None, mirror=True):
        obj_name = 'POV • '+name+' '+label
        data = bpy.data.meshes.new(obj_name)
        p = np.asarray(v)
        coords = p[:,[0,2,1]]*(.001,-.001,.001)
        flip = mirror and sign < 0
        data.from_pydata(coords.tolist(), [], (f[:,::-1] if flip else f).tolist())
        data.materials.append(materials[material])
        data.polygons.foreach_set('use_smooth', np.ones(len(f), dtype='?'))
        for title, uv in [('Cut',cut),('Fibre',knit)]:
            if uv is None:
                continue
            layer = data.uv_layers.new(name=title)
            vec = uv[:,::-1,:] if flip else uv
            layer.uv.foreach_set('vector',np.ascontiguousarray(vec,dtype='f').ravel())
        data.update()
        obj = bpy.data.objects.new(obj_name,data)
        collection.objects.link(obj)
        obj.parent = owner
        obj['kit_side'] = label
        obj['kit_role'] = material
        return obj

    part('Hand', 'hand', vertices*(sign,1,1)+wc, quads, art, fibre)
    glove_seams(sewing, vertices, quads, paths, wc, sign)

    # 腕部末端按手套截平面量测。手背方向高 27.9 毫米、横向半宽约 34.8 毫米。
    cuff = section([
        (146.1,461.,-435.,48.1,43.6,.429),
        (145.1,464.,-442.,48.3,43.9,.428),
        (142.4,472.,-461.,46.4,41.6,.439),
        (139.8,482.,-482.,45.,39.9,.453),
        (136.7,492.,-503.,42.7,37.3,.47),
        (133.6,502.,-524.,39.,34.2,.479),
        (130.9,511.2,-539.,37.7,32.2,.473),
        (128.8,519.,-552.,35.,29.22,.457),
        (127.7,524.4,-561.,34.31,28.28,.447),
        (126.9,528.7,-569.,35.28,28.58,.446),
        (126.3,531.6,-574.6,34.84,27.91,.441)], 'cuff', sign)
    sleeve = section([
        (162.,426.,-255.,50.,51.,.117),
        (160.,429.,-288.,49.6,48.1,.148),
        (158.,434.,-329.,49.65,47.1,.241),
        (153.,443.,-376.,47.1,44.6,.331),
        (148.,453.,-415.,45.9,41.14,.434),
        (145.,464.,-444.,43.8,37.9,.441),
        (143.,473.,-465.,39.48,34.3,.415)], 'sleeve', sign)

    def tube(position, name, mat, n, m, mm, half=False, boundaries=None):
        t,a = np.meshgrid(np.linspace(0,1,m+1), np.linspace(-pi,pi,n+1),indexing='ij')
        panel = a[:-1,:-1]+pi/n
        if boundaries is not None:
            # 将侧片接缝精确放在网格的四分之一圆处，沿缝线分配两侧布面。
            left,right = boundaries(t)
            a = np.where(a<-.25*pi, left+(a+.25*pi)*(pi+left)/(.75*pi),
                         np.where(a>.25*pi, right+(a-.25*pi)*(pi-right)/(.75*pi),
                                  left+(a+.25*pi)*(right-left)/(.5*pi)))
        surface = position(t[:,:-1],a[:,:-1])
        v = surface.reshape((-1,3))
        i = np.arange((m+1)*n).reshape((-1,n))
        k = np.roll(i,-1,axis=1)
        q = np.stack((i[:-1],k[:-1],k[1:],i[1:]),axis=-1).reshape((-1,4))
        j = np.arange((n+1)*(m+1)).reshape((m+1,n+1))
        loop = np.stack((j[:-1,:-1],j[:-1,1:],j[1:,1:],j[1:,:-1]),axis=-1).reshape((-1,4))
        u = a/tau+.5
        along = np.r_[0., np.linalg.norm(np.diff(position(t[:,0],0.),axis=0),axis=1).cumsum()]
        printed = (u+(sign>0))*.5 if half else (1.-u if sign<0 else u)
        uv = np.stack((printed,t),axis=-1).reshape((-1,2))[loop]
        knit = np.stack((u*mm/16.,np.broadcast_to((along/16.)[:,None],u.shape)),axis=-1).reshape((-1,2))[loop]
        obj = part(name, mat, v, q, uv if mat!='leg' else None, knit)
        obj['section_count'] = n
        ao = obj.data.attributes.new('Cloth visibility','FLOAT','POINT')
        ao.data.foreach_set('value', local_visibility(surface,sign).ravel())
        return obj, panel, t[:-1,:-1]+.5/m

    tube(sleeve,'Suit sleeve','sleeve',68,99,288,True)
    tube(cuff,'Gauntlet','cuff',80,133,240)
    around = np.linspace(-pi,pi,112,endpoint=False)
    for t, rad, k in ((.003,1.39,'piping'),(.032,.51,'overlock'),(.873,.77,'overlock'),
                      (.926,.69,'piping'),(.983,1.24,'piping')):
        sewing.pipe('Cuff binding',k,cuff(t,around,.07),rad,9,True)
    for t in (.047,.856,.967):
        sewing.stitch('Cuff lock stitch','topstitch',cuff(t, np.linspace(-pi,pi,128),.095),
                      lambda p:p-cuff(t,np.array([0.,pi])).mean(axis=0),.154,2.48)
    for side in (-1.,1.):
        line = np.linspace(.016,.965,103)
        angle = side*(1.174-.123*line+.045*np.sin(7.12*line))
        sewing.pipe('Cuff piping','overlock',cuff(line,angle,.033),.557)
        sewing.stitch('Cuff lock stitch','topstitch',cuff(line,angle+.027,.12),
                      (side*sign,.43,.19),.155,2.23)
    # 反折口实接手腕，袖背接合处也保留翻边，近摄看不到空管。
    for t, depth, radii in [(1., -1.13, (1.,.96,.80,.56)), (0., 1.42,(1.,.96,.88,.75))]:
        ring = cuff(t,around)
        center = ring.mean(axis=0)
        pts = np.array([center+(ring-center)*r+np.array((0,.431,-.902))*depth*(j/3)
                        for j,r in enumerate(radii)])
        ids = np.arange(len(pts)*len(around)).reshape((len(pts),-1))
        k = np.roll(ids,-1,axis=1)
        f = np.stack((ids[:-1],k[:-1],k[1:],ids[1:]),axis=-1).reshape((-1,4))
        part('Folded cuff hem','piping',pts.reshape((-1,3)),f if t else f[:,::-1])

    line = np.linspace(.015,.76,106)
    inner = (551.-.086*1024*(1.-line)+23*np.sin(1024*(1.-line)/292.))/1536*tau-pi
    sewing.pipe('Sleeve side panel','underarm',sleeve(line,inner,.1),.63)
    sewing.stitch('Sleeve run stitch','orange stitch',sleeve(line,inner+.026,.1),
                  (-sign,.4,.17),.161,2.33)

    # 腿部从坐垫上方沿座椅上坡进入腿舱，膝顶避开轴柱，末端收于仪表前隔板下方。
    leg = section([
        (66.,356.,-331.,44.,44.,0.), (67.,320.,-381.,52.,56.,0.),
        (67.,281.,-435.,55.,58.,0.), (67.,269.,-485.,56.,63.,0.),
        (65.,284.,-535.,56.,65.,0.), (66.,309.,-590.,57.,66.,0.),
        (68.,348.,-640.,57.,62.,0.), (68.5,384.,-686.,56.,59.,0.),
        (69.,414.,-731.,55.,56.,0.), (70.4,441.,-775.,54.,54.,0.),
        (72.,451.,-819.,53.,52.,0.), (72.,449.,-858.,51.,52.,0.),
        (71.,441.,-902.,49.,49.,0.), (69.,430.,-958.,47.,46.,0.),
        (68.,422.,-1021.,43.,43.,0.), (68.,417.,-1085.,40.,40.,0.),
        (68.,418.,-1147.,34.,35.,0.)], 'leg', sign)
    def boundaries(t):
        return (-.779+.074*np.sin(6*t)+.037*sign,
                .655+.12*np.cos(8*t)+.063*sign+.133*bell((t-.58)/.125))
    cloth, a, t = tube(leg, 'Knee and shin','leg',80,336,336,boundaries=boundaries)
    cloth.data.materials.append(materials['gusset'])
    dark = np.abs(a)>.25*pi
    cloth.data.polygons.foreach_set('material_index',dark.astype('i').ravel())
    # 最深的裤褶在几毫米内弯折。压线按细分后的实际三角面回贴，避开连续函数与离散网格的偏差。
    data = cloth.data
    data.calc_loop_triangles()
    points = np.empty((len(data.vertices),3),'f')
    data.vertices.foreach_get('co',points.ravel())
    faces = np.empty((len(data.loop_triangles),3),'i')
    data.loop_triangles.foreach_get('vertices',faces.ravel())
    fitted = BVHTree.FromPolygons((points[:,[0,2,1]]*(1000,1000,-1000)).tolist(),
                                  faces.tolist(),all_triangles=True)
    def contour(path, distance):
        result = []
        for p in path:
            point, normal, _, _ = fitted.find_nearest(p)
            result.append(np.asarray(point)+np.asarray(normal)*distance)
        return np.array(result)
    for j in (-1,1):
        line = np.linspace(.036,.944,308)
        angle = boundaries(line)[int(j>0)]
        sewing.pipe('Trouser seam','orange',contour(leg(line,angle),.087),.658)
        sewing.stitch('Trouser lock stitch','orange stitch',leg(line,angle-.025*j,.17),
                      (j*sign,.41,.04),.16,2.86,contour)
    for where in (.368,.492,.706):
        angle = np.linspace(*boundaries(where),93)
        tv = where+.017*np.cos(1.58*angle)+.009*sign*np.sin(angle)
        sewing.pipe('Knee dart','orange',contour(leg(tv,angle),.06),.52)
        sewing.stitch('Knee topstitch','orange stitch',leg(tv+.0022,angle,.11),
                      (0,1,0),.141,2.92,contour)

    # 上海站入舱照中左膝包有一圈黑色织物，外侧开口能看见下层橙色裤面。
    if sign < 0:
        def brace(t, a, outset=0.):
            at = .416+.198*t+.013*np.cos(a+1.33*t)+.009*np.sin(a)
            lip = 1.02*bell((t-.035)/.027)+.83*bell((t-.964)/.026)
            return leg(at, a, 2.32+lip+.54*np.sin(19*t+a)+outset)
        # 两片的接缝共用顶点，只有实际开口分成上下两条边。包边沿同一条轮廓走线。
        span = np.linspace(0.,pi,41)
        slit = 1.01-.776*np.cos(span)
        angle = np.r_[np.linspace(-pi,slit[0],72,endpoint=False),slit,np.linspace(slit[-1],pi,30)[1:]]
        opening = np.zeros_like(angle)
        opening[73:112] = .091*np.sin(span[1:-1])
        upper = .519-.087*np.sin(angle)-opening
        lower = upper+2.*opening
        n,m = len(angle)-1,36
        s = np.linspace(0.,1.,m+1)[:,None]
        fraction = np.vstack((s*upper,s+(1.-s)*lower))
        a = np.broadcast_to(angle,fraction.shape)
        cloth = brace(fraction[:,:-1],a[:,:-1])
        surface = cloth.reshape((-1,3))
        ids = np.arange((m+1)*2*n).reshape((-1,n))
        ids[m+1] = np.where(opening[:-1]>0,ids[m+1],ids[m])
        across = np.roll(ids,-1,axis=1)
        rows = np.r_[0:m,m+1:2*m+1]
        q = np.stack([ids[rows],across[rows],across[rows+1],ids[rows+1]],axis=-1).reshape((-1,4))
        selected,index = np.unique(q,return_inverse=True)
        fibre = np.stack(((a/tau+.5)*22.,fraction*10.2),axis=-1)
        knit = np.stack((fibre[rows,:-1],fibre[rows,1:],fibre[rows+1,1:],fibre[rows+1,:-1]),
                        axis=2).reshape((-1,4,2))
        wrap = part('Knee wrap','knee',surface[selected],index.reshape((-1,4)),knit=knit)
        ao = np.concatenate([local_visibility(panel,sign) for panel in np.split(cloth,2)])
        attr = wrap.data.attributes.new('Cloth visibility','FLOAT','POINT')
        attr.data.foreach_set('value',ao.ravel()[selected])
        edge = np.r_[cloth[m,72:112],cloth[m+1,112:72:-1]]
        sewing.pipe('Knee binding','piping',edge,.638,7,True)
        for at in (.018,.979):
            sewing.pipe('Knee binding','piping',brace(at,around,.1),.66,7,True)

    for name,mat,v,f in sewing.assembly():
        part(name,mat,v,f,mirror=False)
