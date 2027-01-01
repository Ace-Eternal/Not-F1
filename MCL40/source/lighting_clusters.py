"""2026-12-26 · Codex。上海站三组尾灯和镜侧警示灯，保留 09 的全部底片及父节点。"""


def build_lighting_clusters():
    # 灯位按原始 512 像素展开图回投，曲率与车高由原件决定。下面局部截面尺寸单位为毫米。
    original_lights = original(9)
    uv = (original_lights['uv'] * (1, -1) + (0, 2)) * 512
    points, triangles = world_source(9)
    normals = original_lights['norm']
    bases = {int(o['components']): o for o in scene.objects if o.get('source_index') == 9}
    assert set(bases) == set(range(5))
    material('RIS • smoked polycarbonate', '414244', .22, .210, coat=.61)
    material('RIS • cold reflector', '939aa0', .65, .229, coat=.40)
    material('RIS • passive optic', '373b42', .32, .118, coat=.76)
    material('LSL • inactive yellow', 'ccac51', .36, .28, coat=.56)
    setp('LSL • inactive yellow', Emission_Strength=0., Emission_Color=linear('000000'))
    stages = defaultdict(lambda: [[], [], []])
    z_axis = V((0, 0, 1))
    y_axis = V((0, 1, 0))

    @lru_cache(None)
    def chart(j):
        ids = triangles[original_lights['index'] == j]
        uv_tri = np.concatenate((uv[ids], np.ones((len(ids), 3, 1))), axis=2)
        good = np.abs(np.linalg.det(uv_tri)) > 1.e-7
        return ids[good], np.linalg.inv(uv_tri[good])

    def locate(j, u, v):
        ids, inv = chart(j)
        weights = np.array((u, v, 1)) @ inv
        best = np.argmax(weights.min(axis=1))
        w, i = weights[best], ids[best]
        if min(w) < -.025:
            raise ValueError(('09 UV', j, u, v, min(w)))
        return V(w @ points[i]), V(w @ normals[i]).normalized()

    def shape(r, h, z, radius=None, n=12):
        if radius is None:
            return [(r*cos(i*tau/n), h*sin(i*tau/n), z) for i in range(n)]
        # 矩形光导保留圆角，在低分辨率下也不把相邻的灯格连成一条红线。
        corners = ((1, 1), (-1, 1), (-1, -1), (1, -1))
        result = []
        for i, (sx, sy) in enumerate(corners):
            for step in range(n//4):
                a = (i + step/(n//4 - 1))*pi/2
                result.append(((r-radius)*sx+radius*cos(a), (h-radius)*sy+radius*sin(a), z))
        return result

    def relief(j, title, finish, p, sections, n=12, normal=None, cap=None, lamp=False):
        # 一列共用一个网格。发光芯采用互不相连的几何与各自可选的顶点组。
        pts, faces, bulbs = stages[(j, title, finish)]
        start = len(pts)
        axis = normal if normal is not None else z_axis
        ex = y_axis.cross(axis).normalized()
        ey = axis.cross(ex)
        for row, section_data in enumerate(sections):
            a = len(pts)
            for x, y, z in shape(*section_data, n=n):
                pts.append(p + (.001*x)*ex + (.001*y)*ey + (.001*z)*axis)
            if row:
                for k in range(n):
                    u, v = a+k, a+(k+1) % n
                    faces.append((u-n, v-n, v, u))
        if cap is not None:
            c = len(pts)
            pts.append(p + axis*(.001*cap))
            faces.extend((a+k, a+(k+1) % n, c) for k in range(n))
        if lamp:
            bulbs.append((start, len(pts)))

    def fastener(j, px, py, h, size):
        p, axis = locate(j, px, py)
        relief(j, 'countersinks', 'Black', p, [(size, size, h-.23), (size, size, h+.08),
               (size*.8, size*.8, h+.09)], normal=axis, cap=h+.09)
        relief(j, 'retainers', 'Bare alloy', p,
               [(size*.88, size*.88, h+.04), (size*.77, size*.77, h+.26),
                (size*.45, size*.45, h+.31), (size*.33, size*.33, h+.27)], normal=axis)
        relief(j, 'sockets', 'Gunmetal', p,
               [(size*.468, size*.468, h+.308), (size*.363, size*.363, h+.145)],
               n=6, normal=axis, cap=h+.145)

    # 中央防撞结构。三圈交错排列，巴林实拍可数到中圈 13 个红色光斑。
    p, _ = locate(0, 161.25, 210)
    relief(0, 'housing', 'Rim gloss', p,
           [(41.07, 50.98, -.18), (41.07, 50.98, .45), (40.73, 50.66, .72),
            (40.38, 50.31, .79), (40.1, 50, .6)], 88)
    relief(0, 'annulus', 'RIS • smoked polycarbonate', p,
           [(40.49, 50.44, .56), (40.28, 50.23, .84), (39.94, 49.89, .91),
            (22, 32.44, .91), (21.60, 32.04, .73), (21.44, 31.83, .39)], 88)
    relief(0, 'camera plate', 'Matte composite', p,
           [(21.58, 32, .26), (21.54, 31.96, .55), (21.15, 31.57, .60)], 64, cap=.60)
    for px, py in [(161.5, 122), (116.5, 260), (206.5, 260)]:
        fastener(0, px, py, .60, 2.78)
    camera, _ = locate(0, 161.5, 169)
    relief(0, 'camera seat', 'Black', camera,
           [(8.48, 7.28, .45, 1.75), (8.48, 7.28, 1.04, 1.75),
            (8.11, 6.91, 1.38, 1.47)], n=20, cap=1.38)
    relief(0, 'camera barrel', 'Gunmetal', camera,
           [(5.88, 5.88, 1.19), (5.81, 5.81, 1.83), (5.54, 5.54, 2.04),
            (4.92, 4.92, 2.04), (4.74, 4.74, 1.68)], n=32)
    relief(0, 'objective', 'Lens', camera,
           [(4.81, 4.81, 1.59), (3.65, 3.65, 2.01), (2.63, 2.63, 2.23)], n=32)
    relief(0, 'pupil', 'Sapphire', camera,
           [(2.66, 2.66, 2.2), (1.73, 1.73, 2.35)], n=28, cap=2.42)

    # 原贴图的三圈灯位，按车尾视角顺时针排序。
    banks = [
        [(184.5, 99.5), (221.5, 130), (240.5, 173.5), (244, 221.5), (233, 268),
         (205.5, 307), (161.5, 324.5), (117.5, 307), (89.5, 268), (78.5, 221.5),
         (82, 173.5), (101, 129.5), (138, 99.5)],
        [(161, 75.5), (214, 95), (248.5, 140), (263, 195.5), (258, 252),
         (234, 303.5), (189.5, 338), (133.5, 338), (88.5, 303.5), (64.5, 252),
         (59.5, 195), (74, 140), (108.5, 95)],
        [(192, 70), (241.5, 107), (268.5, 163), (274, 225), (258, 285.5),
         (219.5, 334), (161.5, 354.5), (103.5, 334), (64.5, 285.5), (49, 225),
         (54, 163), (81, 107), (130.5, 70)]]
    n = steps(12, 10, 8)
    for row, bank in enumerate(banks):
        for px, py in bank:
            origin, _ = locate(0, px, py)
            relief(0, 'optic collars', 'Rim gloss', origin,
                   [(3.86, 3.86, .73), (3.79, 3.79, 1.32), (3.39, 3.39, 1.48)], n)
            relief(0, 'reflector cups', 'RIS • cold reflector', origin,
                   [(3.43, 3.43, 1.43), (3.05, 3.05, 1.59), (2.62, 2.62, 1.39)], n)
            if row == 1:
                relief(0, 'red guides', 'Red lens', origin,
                       [(2.74, 2.74, 1.31), (2.79, 2.79, 1.77), (2.46, 2.46, 2.03)], n)
                relief(0, 'red emitters', 'Red diode', origin,
                       [(2.52, 2.52, 1.97), (2.18, 2.18, 2.27)], n, cap=2.48, lamp=True)
            else:
                relief(0, 'passive optics', 'RIS • passive optic', origin,
                       [(2.74, 2.74, 1.31), (2.80, 2.80, 1.82),
                        (2.34, 2.34, 2.18), (1.28, 1.28, 2.43)], n)
                relief(0, ('inner' if row == 0 else 'outer')+' cells',
                       'RIS • cold reflector', origin, [(1.35, 1.35, 2.36)], n, cap=2.52, lamp=True)

    # 端板：定位在原件向后的狭长截面，侧面的五颗固定件另沿各自的外法线布置。
    for j in (1, 2):
        p, _ = locate(j, 503, 256.5)
        p.x += (1 if j == 2 else -1)*.00012
        # 原贴图绕到端板外侧有约 2.3 毫米的灯格。基座向前包住这段，避免斜后方露出第二列。
        relief(j, 'strip flange', 'Rim gloss', p,
               [(4.11, 72.68, -2.75, 1.32), (4.76, 72.74, -2.60, 1.32),
                (4.76, 72.78, .26, 1.32), (4.46, 72.54, .57, 1.08)], n=16, cap=.57)
        relief(j, 'strip carrier', 'RIS • smoked polycarbonate', p,
               [(3.97, 71.42, .49, 1.34), (3.84, 71.29, .73, 1.21),
                (3.74, 71.19, .81, 1.11)], n=16, cap=.81)
        for i in range(15):
            cell = p + y_axis*((7-i)*.0095)
            relief(j, 'strip cups', 'RIS • cold reflector', cell,
                   [(3.58, 3.79, .77, 1.26), (3.45, 3.66, 1.08, 1.13),
                    (3.12, 3.33, 1.11, .92)], n=12)
            relief(j, 'strip optics', 'Red lens', cell,
                   [(3.19, 3.40, .97, 1.02), (3.05, 3.26, 1.40, .95),
                    (2.65, 2.86, 1.63, .88)], n=12)
            relief(j, 'red emitters', 'Red diode', cell,
                   [(2.72, 2.93, 1.57, .91), (2.36, 2.57, 1.81, .84)], n=12, cap=1.97, lamp=True)
        for px, py in [(432, 38), (463, 19), (440, 243), (429, 464), (463, 493)]:
            fastener(j, px, py, 0, 2.98)

    # 镜侧双行警示灯。沿 UV 曲面贴合灯槽，外壳及镜面节点独立保留。
    for j in (3, 4):
        for row, py in enumerate((451, 481)):
            pts, faces, _ = stages[(j, 'smoked channels', 'RIS • smoked polycarbonate')]
            start = len(pts)
            count = 32
            for i in range(count+1):
                u = sin((i/count-.5)*pi)
                width = sqrt(1-(max(abs(u)-.81, 0)/.1901)**2)
                for dv, height in ((-12.56, -.10), (-12.39, .28), (-11.01, .54),
                                   (0, .61), (11.01, .54), (12.39, .28), (12.56, -.10)):
                    p, axis = locate(j, 91.78+53.1*u, py+dv*width)
                    pts.append(p + axis*(.001*height))
                if i:
                    for k in range(6):
                        a = start+7*(i-1)+k
                        quad = (a, a+7, a+8, a+1)
                        faces.append(quad if j == 4 else quad[::-1])
            for px in (61.5, 81.5, 102, 122):
                p, axis = locate(j, px, py)
                relief(j, 'lateral barrels', 'Rim gloss', p,
                       [(2.16, 3.26, .11, 1.83), (2.12, 3.22, .83, 1.79),
                        (1.83, 2.93, 1.02, 1.55)], normal=axis, cap=1.02)
                relief(j, 'lateral optics', 'RIS • cold reflector', p,
                       [(1.67, 2.03, .94, .86), (1.58, 1.94, 1.20, .77),
                        (1.18, 1.54, 1.33, .42)], normal=axis, cap=1.33)
                relief(j, 'warning cells '+('upper' if row else 'lower'), 'LSL • inactive yellow', p,
                       [(.93, 1.12, 1.29, .36), (.82, 1.01, 1.46, .26)],
                       normal=axis, cap=1.52, lamp=True)

    for (j, title, finish), (pts, faces, bulbs) in stages.items():
        base = bases[j]
        section(base.users_collection[0].name)
        prefix = ('RIS', 'Plate L', 'Plate R', 'LSL L', 'LSL R')[j]
        with attach(base.parent.name):
            obj = mesh(prefix+' • '+title, finish, pts, faces)
        obj['lighting_island'] = j
        if bulbs:
            obj['lamps'] = len(bulbs)
            obj['channel'] = 'Rain' if finish == 'Red diode' else 'Passive'
            for i, (a, b) in enumerate(bulbs):
                obj.vertex_groups.new(name=f'LED {i:02d}').add(list(range(a, b)), 1., 'REPLACE')


build_lighting_clusters()
