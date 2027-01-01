"""2026-12-26 · Codex。握把局部坐标毫米。X 指向外侧、Y 指向车顶、Z 指向舱内。
曲面网格、光滑并集、变截面扫掠和手指展开沿用 SF26/source/glove.py。
关节曲线、手轮间隙和贴花分区依据 MCL40 单独定义。
"""
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np


def smooth_min(x,y,k):
    t=np.maximum(k-np.abs(x-y),0)
    return np.minimum(x,y)-.25*t*t/k

def smooth_max(x,y,k):
    return -smooth_min(-x,-y,k)

def sections(field,start,step):
    # 曲面网格法。用边界体元内部各有符号交点的均值构造共享顶点。
    shape=np.array(field.shape)-1
    loc=np.zeros((*shape,3),'f')
    count=np.zeros(shape,'i')
    faces=[]
    for k in range(3):
        di=np.eye(3,dtype=int)[k]
        a,b=np.roll(np.eye(3,dtype=int),-k,axis=0)[1:]
        x=field[tuple(slice(0,None if j==0 else -1) for j in di)]
        y=field[tuple(slice(j,None) for j in di)]
        key=np.nonzero((x<0)!=(y<0))
        edges=np.array(key).T
        t=x[key]/(x[key]-y[key])
        where=edges+di[None,:]*t[:,None]
        q=np.stack([edges,edges-a,edges-a-b,edges-b],axis=1)
        assert q.min()>=0 and (q<shape).all()
        flip=x[key]>0
        q[flip]=q[flip,::-1,:]
        faces.append(q)
        for offset in (0,a,a+b,b):
            ix=tuple((edges-offset).T)
            loc[ix]+=where
            count[ix]+=1
    cells=np.nonzero(count)
    p=loc[cells]/count[cells][:,None]
    numbers=np.full(shape,-1,'i')
    numbers[cells]=np.arange(len(p))
    f=numbers[tuple(np.concatenate(faces).transpose(2,0,1))]
    assert f.min()>=0
    edges=np.concatenate([f[:,[i,(i+1)%4]] for i in range(4)])
    degree=np.bincount(edges[:,0])
    for amount in [.41,-.188,.28]:
        avg=np.column_stack([np.bincount(edges[:,0],weights=col[edges[:,1]]) for col in p.T])/degree[:,None]
        p+=amount*(avg-p)
    return p*step+start,f


def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1.e-8)

def rolled(p,path,guide):
    # 将手指沿弧长和绕关节的偏角展开，圆周缝合线放在靠近掌心的下侧。
    d=np.diff(path,axis=0)
    length=np.linalg.norm(d,axis=1)
    arc=np.r_[0,length.cumsum()]
    basis=unit(d)
    tang=unit(np.vstack((basis[0],basis[:-1]+basis[1:],basis[-1])))
    offset=p[:,None,:]-path[None,:-1,:]
    t=np.clip((offset*basis[None,:,:]).sum(axis=2)/length,0,1)
    deviation=offset-d[None,:,:]*t[:,:,None]
    seg=(deviation**2).sum(axis=2).argmin(1)
    # 折线最近段与平滑切面所在段在指节处可能相差一格。沿切向前后校正，
    # 防止橙色指贴和小号字跨过指关节时出现局部断笔或压扁。
    for _ in range(3):
        s0=((p-path[seg])*tang[seg]).sum(1)
        s1=((p-path[seg+1])*tang[seg+1]).sum(1)
        move=np.where(s0<0, -1, np.where(s1>0,1,0))
        seg=np.clip(seg+move,0,len(d)-1)
    pos=np.arange(len(p)),seg
    s0=((p-path[seg])*tang[seg]).sum(1)
    s1=((p-path[seg+1])*tang[seg+1]).sum(1)
    u=np.clip(s0/np.maximum(.01,s0-s1),0,1)
    tangent=unit(tang[seg]*(1-u[:,None])+tang[seg+1]*u[:,None])
    dorsal=unit(np.cross(tangent,guide))
    lateral=np.cross(dorsal,tangent)
    delta=p-(path[seg]+d[seg]*u[:,None])
    a=(lateral*delta).sum(1)
    b=(dorsal*delta).sum(1)
    over=np.where(seg==len(d)-1,np.maximum(0,s1),0)
    return arc[seg]+length[seg]*u+over,np.arctan2(a,b),np.linalg.norm(deviation[pos],axis=1)


def ease(t):
    t=np.clip(t,0,1)
    return t*t*(3.-2*t)


def wheel_bodies(rack, graph, side):
    """取当前场景已求值的网格。分开处理握把、两级换挡机构和离合，保留指尖空隙。"""
    parts = [[], [], []]
    for obj in rack.children_recursive:
        if obj.type != 'MESH':
            continue
        data_obj = obj.evaluated_get(graph)
        matrix = np.array(rack.matrix_world.inverted() @ data_obj.matrix_world)
        data = data_obj.data
        points = np.empty((len(data.vertices), 3), 'f')
        data.vertices.foreach_get('co', points.ravel())
        points = ((points @ matrix[:3, :3].T + matrix[:3, 3])[:, [0, 2, 1]]
                  * (1000*side, 1000, -1000))
        if not len(points) or points[:, 0].max() < 61.:
            continue
        data.calc_loop_triangles()
        tris = np.empty((len(data.loop_triangles), 3), 'i')
        data.loop_triangles.foreach_get('vertices', tris.ravel())
        keep = (points[tris, 0].max(axis=1) > 61.)
        key = obj.parent.name
        slot = 1 if key.startswith(('Paddle', 'Rocker')) else 2 if key.startswith('Clutch') else 0
        parts[slot].append(points[tris[keep]])
    bodies = []
    for part in parts:
        q = np.concatenate(part).reshape((-1, 3))
        lo, hi = q.min(0)-4., q.max(0)+4.
        bvh = BVHTree.FromPolygons(q.tolist(), np.arange(len(q)).reshape((-1, 3)).tolist(),
                                   all_triangles=True)
        bodies.append((bvh, lo, hi))
    return bodies


def fit_to_grip(field, points, bodies):
    # 在每条垂直盘面的测线上保留前后两张包络。这样能够穿过拇指孔，并保留离合与握柄之间的空隙。
    x, y, z = points
    for tree, low, high in bodies:
        mask = ((field < 3.) & (x > low[0]) & (x < high[0]) &
                (y > low[1]) & (y < high[1]) & (z > low[2]) & (z < high[2]))
        ix, iy = np.where(mask.any(axis=2))
        back = np.full(mask.shape[:2], 999., 'f')
        front = np.full(mask.shape[:2], -999., 'f')
        for i, j in zip(ix, iy):
            u, v = float(x[i, j, 0]), float(y[i, j, 0])
            near = tree.ray_cast((u, v, low[2]), (0, 0, 1))[0]
            if near is None:
                continue
            far = tree.ray_cast((u, v, high[2]), (0, 0, -1))[0]
            if far is None:
                continue
            back[i, j], front[i, j] = near.z, far.z
        idx = np.where(mask)
        cloud = points[(slice(None), *idx)].T
        inside = (back[idx[0], idx[1]] < cloud[:, 2]) & (cloud[:, 2] < front[idx[0], idx[1]])
        # 精确的最近三角面距离只在手套与实物的交界层计算。压缩层留出织物厚度。
        values = (tree.find_nearest(co, 4.)[3] for co in cloud.tolist())
        gap = np.fromiter((q if q is not None else 4. for q in values),
                          dtype=np.float32, count=len(cloud))
        gap[inside] *= -1
        field[idx] = smooth_max(field[idx], .55-gap, 1.46)


def resolve_subvoxel_creases(field):
    # 极窄褶缝可能在一个体元平面上造成对角接触。仅把距零面更近的负角略向外让开，
    # 使每条边仍恰有两张面，也不会增加手掌与拨片相交的机会。
    for _ in range(8):
        changed = False
        for axis in range(3):
            g = np.moveaxis(field, axis, 0)
            corners = (g[:, :-1, :-1], g[:, :-1, 1:], g[:, 1:, 1:], g[:, 1:, :-1])
            a, b, c, d = (q < 0 for q in corners)
            where = np.where((a == c) & (b == d) & (a != b))
            for idx in zip(*where):
                selected = max((q for q in corners if q[idx] < 0), key=lambda q: q[idx], default=None)
                if selected is not None:
                    selected[idx] = .11
                    changed = True
        if not changed:
            return
    raise RuntimeError('MCL40 手套存在未解开的细小褶缝')


def sculpt(rack, graph, side, step=1.08):
    # 仅生成覆盖手套的局部窄区。两个方向均保留足够的体素，以免裁掉指尖和袖口。
    lower = np.array([68., -79., -66.])
    shape = np.ceil(([179., 67., 108.]-lower)/step).astype(int)
    points = np.stack(np.meshgrid(*[np.arange(n, dtype='f')*step+float(v)
                                  for v, n in zip(lower, shape)], indexing='ij'))
    x, y, z = points
    def ellipsoid(center,radii,turn=0.):
        xx=x-center[0];yy=y-center[1];zz=z-center[2]
        ca,sa=np.cos(turn),np.sin(turn)
        return (np.sqrt((xx/radii[0])**2+((ca*yy+sa*zz)/radii[1])**2+((ca*zz-sa*yy)/radii[2])**2)-1)*min(radii)
    def sweep(nodes,blend=2.5):
        dist=np.full(shape,100.,'f')
        for a,b in zip(nodes,nodes[1:]):
            A=np.array(a[:3],'f');B=np.array(b[:3],'f')
            r=a[3];dr=b[3]-r
            extent=max(a[3],b[3])+12.
            lo=((np.minimum(A,B)-extent-lower)/step).astype(int)
            hi=((np.maximum(A,B)+extent-lower)/step+1).astype(int)
            cut=tuple(slice(max(0,i),min(n,j)) for i,j,n in zip(lo,hi,shape))
            d=B-A
            u,v,w=points[(slice(None),*cut)]-A[:,None,None,None]
            m=np.clip((d[0]*u+d[1]*v+d[2]*w)/np.dot(d,d),0,1)
            gap=np.sqrt((u-d[0]*m)**2+(v-d[1]*m)**2+(w-d[2]*m)**2)-(r+dr*m)
            dist[cut]=np.minimum(dist[cut],gap) if not blend else smooth_min(dist[cut],gap,blend)
        return dist

    wrist = ellipsoid((126.3, -25.9, 62.8), (33.8, 31.1, 25.6), -.63)
    palm = ellipsoid((127.1, 1.2, 46.6), (32.4, 42.35, 20.45), -.397)
    cloth = smooth_min(wrist, palm, 7.9)
    # 四指由不同的掌骨高点过渡至指尖。食指和中指分别朝向上拨片与下摇臂。
    digits = [
        [(117,25,43,12.3), (129,34,44.2,12.1), (141,39.1,39,11.7),
         (148,41.2,31,11.15), (149.1,41.8,19.6,10.82), (148.6,42,6,10.45),
         (145.8,42.1,-4.9,10.22), (139.3,43.6,-14,10), (129,45.2,-22.5,9.78),
         (118.2,47,-33,9.4), (108.7,48.3,-39.6,9.3), (99.4,49.4,-41.2,9.21)],
        [(119,10,46.3,12.61), (132.1,14,45.4,12.2), (144,17.3,38.6,11.87),
         (151,18.4,29.4,11.28), (152.62,18.4,16.8,11.06), (152.2,18.35,4.5,10.94),
         (147.4,18.19,-7.68,10.53), (137.4,18.8,-17.91,10.34), (125,20,-24.2,10.38),
         (114.3,21.2,-32.6,9.81), (101.1,22.8,-36.8,9.31)],
        [(115,-9.4,46.3,12), (131.7,-7.22,43.7,11.7), (144,-5.3,38,11.19),
         (151,-4.84,27.6,10.83), (152.1,-4.8,14.3,10.68), (150,-4.73,2.3,10.07),
         (144,-4.6,-9.3,9.94), (134.72,-4.57,-16.8,9.82), (123,-4.45,-19.75,9.72),
         (111,-4.14,-18.7,9.6), (101,-3.55,-14.7,9.43)],
        [(114.9,-22,43.42,10.55), (130.3,-25.3,39.2,10.2), (140,-26.2,32.2,9.48),
         (145.3,-26.9,23.08,9.28), (146.6,-27.42,10.5,9.24), (143.4,-27.6,-2.2,9.07),
         (137.4,-27.7,-11.2,8.98), (127.7,-27.46,-16.6,8.63),
         (116.82,-27.45,-16.9,8.41), (106.76,-27.34,-10.6,8.26), (102.3,-26.8,-3.9,8.1)]]
    paths = []
    shells = []
    for i, nodes in enumerate(digits):
        # 左右手不作机械式镜像，指端留出少量姿势差异。
        nodes = [(u, v+side*(i-1.35)*.49, w, r) for u, v, w, r in nodes]
        paths.append(np.array(nodes)[:, :3])
        digit = sweep(nodes, 1.9)
        gap = np.clip((34.-z)*.25, -6., .89)
        for j, sign in ((i-1, 1), (i, -1)):
            if 0 <= j < 3:
                middle = (29.79, 6.84, -16.83)[j] + (1.8, .23, .16)[j]*ease((2-z)/27.)
                digit = smooth_max(digit, sign*(y-middle)+gap, 2.47)
        shells.append(digit)
    cloth = smooth_min(cloth, np.minimum.reduce(shells), 6.72)
    # 大鱼际与虎口内束，拇指顶节通过 24 × 29 毫米窗口落在镜像两只拇指托内。
    thumb = [(114.8,-20.6,54.2,15.6), (105,-10.1,53.4,14.7),
             (98.2,1,50.5,13.5), (94.7,11.9,47.34,12.9),
             (92.6,21.62,43.6,12.05), (93.8,30.22,37.85,11.42),
             (96.65,34.74,28.66,10.81), (98.6,35.35,18.86,10.28)]
    thumb = [(u, v+side*(i/7.)*1.6, w+side*(i/7.)*.81, r) for i, (u,v,w,r) in enumerate(thumb)]
    paths.append(np.array(thumb)[:, :3])
    cleft = 108.3 + .24*(y-17) + .012*(z-45)**2
    cloth = smooth_max(cloth, np.minimum.reduce((cleft-x, y-12, z-20)), 4.)
    cloth = smooth_min(cloth, sweep(thumb[:4], 2.91), 6.86)
    cloth = smooth_min(cloth, sweep(thumb[3:], 2.27), 2.72)
    # 袖口在切平面内接合，掌跟和手腕仍保持完整封闭。
    cloth = smooth_max(cloth, -.427*(y+38)+.904*(z-74)-2.64, 3.6)
    fit_to_grip(cloth, points, wheel_bodies(rack, graph, side))
    # 上拨片背面的压纹垫在 y=46.6 处有约 3 毫米高阶差。食指横跨台阶，避免织物嵌进锐边。
    blade = -35.56+.17*(x-100.)+2.96*ease((y-47)/4.)
    upper = smooth_max(x-106.85, blade-z, 1.14)
    upper = np.maximum.reduce((upper, np.abs(y-52)-10.2, z+20.))
    cloth = smooth_max(cloth, .46-upper, 2.)
    resolve_subvoxel_creases(cloth)
    vertices, quads = sections(cloth, lower, step)
    return drape(vertices, side), quads, paths


def drape(p, side):
    # 手背弯曲处的张力线、拇指根的对折和腕部压缩褶。压握一侧的贴合面不参与偏移。
    x, y, z = p.T
    v = .883*y-.47*(z-54)
    u = x-126
    def bell(x):
        return np.exp(-np.minimum(np.abs(x), 9.)**2)
    def fold(x, scale=1.):
        return (.78*bell((x+2.5)/(2.1*scale)) - 1.04*bell(x/(1.38*scale))
                + .61*bell((x-2.7)/(2.7*scale)))
    support = ease((z-37)/10.)*ease((x-94)/17)
    web = x-111.75+.074*y+.023*(y-9.2)**2
    band = v+26.8+.10*u+.004*u**2+.72*side
    base = 1.17*fold(v-19.8-.004*u**2+.24*u,1.01)*bell((u-7)/19.8)
    tendons = (.81*bell((u-10-.21*v)/5.2)+.58*bell((u-4+.57*v)/3.9)-.38)*bell((v+4)/18.)
    webbing = 1.43*fold(web-1.2,1.11)*bell((y-6)/14.1)
    tension = .42*np.sin(.722*y-.23*u+np.sin(.32*u+.148*y))*bell((u-19)/9.)*bell((v+2)/22.)
    hem = .93*fold(band,.97)+.63*fold(band+5.97+.285*u)+.56*fold(band-7.5+.104*u)
    knuckles = (1.68*bell((y-34.)/6.9)+1.07*bell((y-13.8)/7.4)+.93*bell((y+7.4)/6.9)
                -.58*bell((y-22.35)/3.15)-.56*bell((y-2.6)/3.6))*bell((x-136.7)/9.8)
    h = (base+1.28*tendons+webbing+tension+hem+knuckles)*support
    h += .59*np.cos(.941*y-.53*x)*bell((x-95)/8.)*bell((y-14.5)/10.2)*ease((z-39)/7)
    # 指背横向的浅折只延伸到侧面。近握柄的一侧保留原接触距离。
    d = .46*np.cos(.81*z-.13*y+.72*side)*ease((x-148)/8)*bell((z-18)/17.)
    # 远节指骨横向受力，在外侧见到对折的微隆起，内侧保持原接触间隙。
    band = x-122.4-.11*y+1.3*np.sin(.21*y+.17*z+.31*side)
    pinch = (.67*fold(band,1.15)+.46*fold(band-6.6,.96)+.34*fold(band+6.1,1.17))
    zone = ease((-z-13)/6.)*ease((148.-x)/9.)*ease((x-104)/7.)
    outside = (-17.8-.05*y-8.8*ease((y-6.8)/7.)-6.3*ease((y-29.8)/7.))
    exposed = zone*ease((outside-z)/7.)
    return p+np.column_stack((.17*h+d, -.11*h, h-pinch*exposed))


def unfold(p, f, paths, side):
    """图案 UV 和物理织纹分开。指套按弧长展开，左右手掌的印花保持正读。"""
    x, y, z = p.T
    cx, cy, cz = p[f].mean(axis=1).T
    ink = np.zeros((*f.shape, 2), 'f')
    fibre = np.zeros_like(ink)
    u = x-126.2-.10*(z-53)
    v = .875*y-.483*(z-53.)
    back = (cz > 34) & (cx > 99) & (cy < 37)
    ink[back, :, 0] = 512 + 1024*(side > 0) + 8.32*side*u[f[back]]
    ink[back, :, 1] = 490 - 8.32*v[f[back]]
    fibre[:,:,0] = u[f]
    fibre[:,:,1] = v[f]
    thumb = (~back) & (cx < 110.) & (cz > 4.)
    digits = (~back) & (~thumb) & ((cx > 112.) | (cz < 4.))
    finger = (cy < 29.8).astype(int) + (cy < 6.84) + (cy < -16.82)
    for i, path in enumerate(paths):
        mask = thumb if i == 4 else digits & (finger == i)
        subset, reverse = np.unique(f[mask],return_inverse=True)
        ids = reverse.reshape((-1,4))
        arc, angle, _ = rolled(p[subset], path, (-1,0,0) if i == 4 else (0,1,0))
        theta = angle[ids]
        seam = (np.ptp(theta, axis=1) > np.pi)[:, None]
        theta = np.where(seam & (theta<0), theta+2*np.pi, theta)
        distance = arc[ids]
        total = np.linalg.norm(np.diff(path, axis=0), axis=1).sum()
        along = np.minimum(distance / total, 1.035)
        # 指套与手掌各自按实物左右版制版，掌外侧读字时左右手都正读。
        if side < 0 and i < 2:
            axis = (450 if i==0 else 456)-42
            along = np.clip((2*axis)/910.-along,-.025,1.)
        ink[mask,:,0] = 42 + (0 if i in (0,2,4) else 1024) + 910*along
        ink[mask,:,1] = (1286 if i < 2 else 1770) - 66*theta
        fibre[mask,:,0] = distance
        fibre[mask,:,1] = 10.15*theta
    ink /= 2048
    ink[:,:,1] = 1-ink[:,:,1]
    return ink, fibre/16.
