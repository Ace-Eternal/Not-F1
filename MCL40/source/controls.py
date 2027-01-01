"""2026-12-26 · Codex。MCL40 1 号方向盘，复用 SF26 的网格工具与 W17 的节点约定。
原盘主体、握把、实体按钮、三旋钮、拇指滚轮和背部拨片保留。实拍差异见 reference/controls。
"""


def build_norris_controls():
    import csv

    # 所有定位尺寸来自 work/islands 及原顶点，毫米只用于小零件输入。
    def mm(x, y, z):
        return V((x*.001, y*.001+LIFT, z*.001))

    def mid(k, j):
        p, tri = world_source(k)
        v = p[np.unique(tri[ids(k, j)])]
        return V((v.min(0)+v.max(0))*.5)

    # 下载件把同一方向盘的高低面数网格放在同一 primitive 内。
    # 20、23 的 UV.v 在连续分界处从 (1,2) 跳至 (0,1)，22 在光导尾部重启面板。
    # 先分离近乎重合的简化层再拆零件，使重叠区不再闪烁，也不会把低模认成独立拨片。
    limits = {20: 14520, 22: 5290, 23: 2359}

    def ids(k, components):
        return np.flatnonzero(np.isin(original(k)['index'][:limits.get(k)], components))

    def edge_parts(k, face_ids, split_uv=False):
        # 离合和支座在单个点相接。只按共享边继续分组，不焊原网格或 UV。
        d = original(k)
        keys = np.round(d['pos']*1000, 2)
        if split_uv:
            keys = np.c_[keys, np.round(d['uv']*2048, 2)]
        _, index = np.unique(keys, axis=0, return_inverse=True)
        faces = index.reshape(-1)[d['tri'][face_ids]]
        adj = defaultdict(list)
        for i, (a, b, c) in enumerate(faces):
            for v, w in ((a, b), (b, c), (c, a)):
                adj[min(v, w), max(v, w)].append(i)
        links = defaultdict(list)
        for face_list in adj.values():
            for i in face_list:
                links[i].extend(face_list)
        unseen = set(range(len(faces)))
        while unseen:
            todo = [min(unseen)]
            part_ids = []
            while todo:
                i = todo.pop()
                if i in unseen:
                    unseen.remove(i)
                    part_ids.append(i)
                    todo.extend(links[i])
            yield face_ids[sorted(part_ids)]

    def replace_uv(obj, xy):
        # 将工艺 UV 与原图档分开。xy 是 Blender 的每角点坐标，原始 glTF 坐标可回查。
        data = obj.data
        layers = data.uv_layers
        if 'Source UV' not in layers:
            original_uv = np.empty((len(data.loops), 2), np.float32)
            layers[0].uv.foreach_get('vector', original_uv.ravel())
            layers.new(name='Source UV').uv.foreach_set('vector', original_uv.ravel())
        layers[0].uv.foreach_set('vector', np.ascontiguousarray(xy, dtype='f').ravel())
        layers.active_index = 0
        layers[0].active_render = True

    def cloth_uv(v):
        # 方格平纹沿正反盖连续投影，窄侧边使用自身主面，保持真实织物密度。
        normal = np.abs(np.cross(v[:, 1]-v[:, 0], v[:, 2]-v[:, 0]))
        axis = normal.argmax(1)
        uv = np.empty((*v.shape[:2], 2), dtype='f')
        for i, dims in enumerate(((2, 1), (0, 2), (0, 1))):
            mask = axis == i
            uv[mask] = v[mask][:, :, dims]
        return (uv @ np.asarray([[1, -1], [1, 1]], dtype='f'))/(.048*sqrt(2))

    rows = []
    counts = defaultdict(int)

    def record(k, source_ids, owner, label, mat, status):
        index = original(k)['index'][source_ids]
        for j in np.unique(index):
            rows.append((int(k), int(j), int(np.count_nonzero(index == j)), owner, label, mat, status))
        counts[status] += len(source_ids)

    def substitute(k, source_ids, owner, label, mat):
        claims[k][source_ids] += 1
        record(k, source_ids, owner, label, mat, '重制')

    def use(k, source_ids, owner, label, mat=None, uv_fn=None):
        if not len(source_ids):
            return
        mat = mat or names[k]
        obj = import_faces(k, source_ids, owner, label, mat)
        original_data = original(k)
        if mat == 'SW • plain weave':
            uv_fn = cloth_uv
        if uv_fn is not None:
            replace_uv(obj, uv_fn(original_data['pos'][original_data['tri'][source_ids]]))
        record(k, source_ids, owner, label, mat, '保留')
        return obj

    def use_parts(k, components, owner, label, mat=None, uv_fn=None):
        return use(k, ids(k, components), owner, label, mat, uv_fn)

    def node(key, pivot, travel=None):
        obj = group(key, pivot, 'Rack')
        obj.empty_display_size = .004
        if travel is not None:
            obj['axis_GLTF'] = [0., 1., 0.]
            obj['travel_rad'] = float(travel)
        return obj

    @lru_cache(None)
    def rear_surface(k, j):
        p, tri = world_source(k)
        tri = tri[ids(k, j)]
        tree = BVHTree.FromPolygons(p.tolist(), tri.tolist(), all_triangles=True)

        def surface(x, y, offset=.21):
            # 局部饰片逐点投射到原壳，避免平片切穿双曲面和背部叠印。
            point, _, _, _ = tree.ray_cast(mm(x, y, -800), (0, 0, 1), .24)
            if point is None:
                raise ValueError((k, j, x, y))
            return point-V((0, 0, offset*.001))
        return surface

    # 按巴林实拍的平纹层压板、橡胶、玻璃、阳极件和模压键帽区分反射。
    weave = 'SW • plain weave'
    material(weave, 'ffffff', .26, .317, 'SWCloth', .448, 'SWCloth', .52)
    lacquer(weave, .448, .134)
    material('SW • switch body', '171820', .105, .375, coat=.146)
    material('SW • moulded grip', '202026', .016, .62, coat=.038)
    material('SW • palm rubber', '202026', .016, .595, None, .011, 'SWGrip', .34)
    material('SW • grip return', 'ffffff', .11, .356, 'SWReturn', .136, 'SWReturn', .61)
    material('SW • charcoal selector', '343641', .28, .36, coat=.13)
    material('SW • grip pad', '292830', .033, .706)
    material('SW • gritty pad', 'ffffff', .065, .55, 'SWGrip', .017, 'SWGrip', .86)
    material('SW • anodised lock', '171922', .68, .247, coat=.31)
    material('SW • barrel', '1a1b20', .4, .268, coat=.23)
    material('SW • lens smoke', '131721', .08, .212, coat=.54)
    material('SW • boot', 'f14a20', .032, .507)
    material('SW • sleeve green', '00bb5d', .024, .481)
    material('SW • sleeve red', 'ee3020', .024, .481)
    material('SW • porcelain', 'f1ede4', .096, .421)
    material('SW • key caps', 'ffffff', .066, .369, 'SWKeys', .231)
    material('SW • rotary scale', 'ffffff', .023, .478, 'SWScale', .062)
    material('SW • index film', 'ffffff', .023, .413, 'SWRoll', .19)
    decal('SW • rotary scale')
    decal('SW • index film')
    material('Telemetry', 'ffffff', .032, .347, 'SWTelemetry', .065)
    bs = shader('Telemetry')
    mats['Telemetry'].node_tree.links.new(bs.inputs['Base Color'].links[0].from_socket,
                                          bs.inputs['Emission Color'])
    setp('Telemetry', Emission_Strength=1.25, Specular_IOR_Level=.189)

    section('14  •  Driver controls')
    for k, limit in limits.items():
        data = original(k)
        if k != 22:
            tex_y = data['uv'][data['tri'], 1].mean(1)
            assert np.all(tex_y[:limit] > 1) and np.all(tex_y[limit:] <= 1)
        else:
            assert data['index'][limit-1] == 1 and data['index'][limit] == 0
        substitute(k, np.arange(limit, len(data['tri'])), 'Rack', 'Overlapping coarse shell removed', names[k])
    use_parts(22, 0, 'Rack', 'SW • moulded carbon pan', weave)
    use_parts(22, 1, 'Rack', 'SW • smoked light guide', 'SW • lens smoke')
    use_parts(20, 3, 'Rack', 'SW • display surround', 'SW • switch body')
    use_parts(20, 5, 'Rack', 'SW • recessed rotary plate', 'SW • switch body')
    use_parts(20, [11, 12, 17, 18], 'Rack', 'SW • switch escutcheons', 'SW • switch body')
    use_parts(20, [24, 25, 103, 104, 105, 112], 'Rack', 'SW • thumb bridges', 'SW • barrel')
    for s in sides:
        label = side(s)
        j = 1 if s < 0 else 0
        chosen = ids(20, j)
        d = original(20)
        # 握把边界沿原 UV 岛分割。按车身高度硬切会跨过上、下两道斜接缝。
        returns, rubber, switches = [], [], []
        for island in edge_parts(20, chosen, True):
            v = d['pos'][d['tri'][island]]
            if v[:, :, 1].min() < .54:
                returns.extend(island)
            elif v[:, :, 1].min() < .568 and np.abs(v[:, :, 0]).min() > .1085:
                rubber.extend(island)
            else:
                switches.extend(island)
        assert len(returns) == 301 and len(rubber) == 412, (s, len(returns), len(rubber))
        lower_ids = np.sort(returns)
        lower_uv = d['uv'][d['tri'][lower_ids]]
        local_px = ((lower_uv*[1, -1])%1)*2048
        local_uv = (local_px-[224, 1376])/[800, 672]
        use(20, lower_ids, 'Rack', 'SW • carbon grip return '+label, 'SW • grip return',
            lambda v: local_uv*[1, -1]+[0, 1])
        use(20, np.sort(switches), 'Rack', 'SW • thumb knuckle '+label, 'SW • barrel')
        # 左右各一个完整岛。复用拨片颗粒的法线，约 30.5 毫米一张，每像素约 0.06 毫米。
        palm = np.sort(rubber)
        palm_uv = d['uv'][d['tri'][palm]] * 8
        use(20, palm, 'Rack', 'SW • elastomer grip '+label, 'SW • palm rubber', lambda v: palm_uv)

    # LCD 前层有两套重叠三角形。重用一套圆角前片和一套后衬，档位与电量由同一个 UV 屏驱动。
    lcd_pos = mid(18, 0)
    screen = node('LCD', lcd_pos)
    screen['texture_size'] = [1024, 592]
    screen['mode'] = 'Q3 example • bidirectional MGU-K bar and independent charge state'
    for j, count in ((0, 20), (1, 4)):
        chosen = ids(18, j)
        p = original(18)['pos'][original(18)['tri'][chosen]]
        assert np.max(np.abs(p[:count]-p[count:])) < .00001
        if j == 0:
            def lcd_uv(v):
                xy = v[:, :, :2]
                return (xy-xy.min(axis=(0, 1)))/np.ptp(xy, axis=(0, 1))
            use(18, chosen[:count], 'LCD', 'SW • LCD active matrix', 'Telemetry', lcd_uv)
        else:
            use(18, chosen[:count], 'Rack', 'SW • display backer', 'Black')
        substitute(18, chosen[count:], 'LCD', 'Duplicate LCD planes removed', 'Telemetry')
    for k in (24, 25, 26):
        substitute(k, ids(k, [0, 1]), 'LCD', 'State of charge in the display', 'Telemetry')

    # 以实测 15+6 个面心重制光导，不再依赖共面的透明贴图。
    for i, j in enumerate(sorted(range(15), key=lambda a: mid(19, a).x)):
        p = mid(19, j)+V((0, 0, .00056))
        owner = f'Rev{i:02}'
        name, rgb, strength = [('Green', '00ef5d', 2.7), ('Red', 'ff1d0a', 2.9),
                               ('Blue', '3858c3', 3.1)][i//5]
        colour = f'SW • Rev {i:02} {name}'
        threshold = 9300+200*i
        material(colour, rgb, .056, .187, coat=.43, emit=strength if 11140 >= threshold else .22)
        lamp = node(owner, p)
        lamp['index_from_left'], lamp['rpm_example'] = i, threshold
        substitute(19, ids(19, j), owner, 'Shift lens', colour)
        with attach(owner):
            rod('SW • rev socket', 'SW • lens smoke', p-V((0, 0, .0017)), p, .00247, 22)
            oval('SW • rev diode %02d'%i, colour, p, (.001957, .001957, .00089), 22)
    for j in range(6):
        owner = 'Marshal'+('L' if j < 3 else 'R')+str(j%3)
        colour = 'SW • '+owner
        material(colour, '4d5564', .115, .193, coat=.46)
        setp(colour, Emission_Color=linear('ffee8c'))
        p = mid(21, j)+V((0, 0, .001093))
        node(owner, p)['index_from_bottom'] = j%3
        substitute(21, ids(21, j), owner, 'Marshal flag lens', colour)
        with attach(owner):
            rod('SW • marshal socket', 'SW • lens smoke', p-V((0, 0, .002)), p, .00239, 20)
            oval('SW • marshal lens', colour, p, (.001883, .001883, .00071), 20)

    # 使用原有键帽和覆膜的实际弧面。丝印更新为 2026 车队实拍可辨的两列八键。
    controls = [(32, 7, 'B'), (36, 4, 'Red'), (37, 6, 'X'), (38, 8, 'N'),
                (40, 11, 'PLS'), (34, 13, 'Cancel'), (33, 12, 'Amber'), (39, 10, 'C'),
                (35, 3, 'Step10'), (41, 5, 'Step1')]
    for i, (j, print_id, function) in enumerate(controls):
        p = mid(20, j)
        key = 'Button'+function
        node(key, p)
        use_parts(20, j, key, 'SW • cap '+function, 'SW • switch body')
        if i < 8:
            def cap_uv(v):
                xy = v[:, :, :2]
                unit = (xy-xy.min(axis=(0, 1)))/np.ptp(xy, axis=(0, 1))
                return (unit*.935+[i%4+.0325, 1-i//4+.0325])/[4, 2]
            use_parts(23, print_id, key, 'SW • '+function+' legend', 'SW • key caps', cap_uv)
        else:
            use_parts(23, print_id, key, 'SW • '+function+' legend')
        with attach('Rack'):
            center = p-V((0, 0, .00155))
            rod('SW • key collar', 'SW • barrel', center-V((0, 0, .0020)),
                center+V((0, 0, .00074)), .00692, 30)
            seal = [center+V((.0065*cos(tau*a/36), .0065*sin(tau*a/36), .00091)) for a in range(36)]
            pipe('SW • key seal', 'Seal', seal, .00054, 7, ref=(0, 0, 1), closed=True)
            if function == 'PLS':
                angles = [radians(-129+258*j0/44) for j0 in range(45)]
                rail = [center+V((.0097*cos(a), .0097*sin(a), .00257)) for a in angles]
                pipe('SW • limiter finger guard', 'SW • switch body', rail, .001545, 12,
                     flat=1.45, ref=(0, 0, 1))
                rod('SW • limiter guard base', 'SW • switch body', center-V((0, 0, .0011)),
                    center+V((0, 0, .00065)), .01083, 44)

    # 旋钮指针和自身颜色贴纸同时归入可编辑的旋钮节点，固定刻度留在底板。
    use_parts(23, 2, 'Rack', 'SW • three selector scales', 'SW • rotary scale',
              lambda v: (v[:, :, :2]+[.055, -.526])/[.11, .055])
    for j, tag, angle, overlays in [(19, 'L', -20, [25, 28, 29]),
                                      (20, 'M', 24, []), (21, 'R', -63, [26, 30, 31])]:
        owner = 'Selector'+tag
        # 拟合 32 个基环顶点求出实体旋钮轴心。角度仅对应照片的静态视觉位置。
        points = vertices(20, j)
        base = points[points[:, 2] < points[:, 2].min()+.0001]
        assert len(base) == 32
        p = V(base.mean(0))
        knob = node(owner, p)
        knob.rotation_euler.y = -radians(angle)
        knob['pose_example_deg'] = angle
        use_parts(20, j, owner, 'SW • rotary '+tag,
                  'SW • charcoal selector' if tag == 'M' else 'SW • barrel')
        if overlays:
            use_parts(23, overlays, owner, 'SW • pointer '+tag)

    for s in sides:
        label = side(s)
        a = s > 0
        for key, islands, labels, paint in [
            ('Upper', [43] if a else [42], [16] if a else [15], a),
            ('Inner', [13] if a else [14], [0] if a else [1], a),
            ('Lower', [29] if a else [28], [14] if a else [9], False)]:
            wheel = 'Thumb'+key+label
            node(wheel, mid(20, islands[0]))
            use_parts(20, islands, wheel, 'SW • '+wheel, 'SW • barrel')
            use_parts(23, labels, wheel, 'SW • '+wheel+' index', 'SW • index film' if paint else names[23])
        # 肩上两只翘板和背面开关的支撑座来自原件。
        toggle = 'Toggle'+label
        node(toggle, mid(20, 23 if a else 22))
        use_parts(20, [23, 67, 132] if a else [22, 62, 128], toggle,
                  'SW • toggle stem '+label, 'SW • barrel')
        use_parts(23, 20 if a else 22, toggle, 'SW • toggle tip '+label)
        substitute(23, ids(23, 34 if a else 33), 'Rack', 'Witness mark replacing old lettering', 'SW • porcelain')
        with attach('Rack'):
            p = mm(s*72.8, 655.3, -612.2)
            rod('SW • switch witness', 'SW • porcelain', p-V((0, 0, .0014)), p+V((0, 0, .00031)), .00188, 24)
            p = mm(s*67.92, 625.72, -609.47)
            rod('SW • lower witness', 'SW • porcelain', p-V((0, 0, .0028)), p+V((0, 0, .00031)), .00181, 24)

    section('14B  •  Paddles and release')
    use_parts(23, 21, 'Rack', 'SW • top Mastercard and priceless marks')
    substitute(15, ids(15, 1), 'Rack', 'NORRIS 1 • projected from source artwork', names[15])
    substitute(23, ids(23, [19, 27]), 'Rack', 'Speedmark and Mastercard • projected once', names[23])
    rear_pan = rear_surface(22, 0)
    with attach('Rack'):
        # 原模型印成 1 NORRIS，且在重叠区截断 N、重印了车队标。按实拍重排原字形。
        for title, x0, x1, left, right, top, bottom in [
                ('NORRIS', 43.4, -2.4, 122, 365, 22, 78),
                ('1', -5.0, -10.9, 422, 458, 52, 127)]:
            grid('SW • '+title, names[15], 28 if title == 'NORRIS' else 6, 8,
                 lambda u, v: rear_pan(lerp(x0, x1, u)-(v-.5), 647.3+10.65*v, .31),
                 lambda p, u, v: (lerp(left, right, u)/512, 1-lerp(bottom, top, v)/512),
                 aim=(0, 0, -1))
        grid('SW • Speedmark and Mastercard', names[23], 32, 8,
             lambda u, v: rear_pan(-14.1-32.8*u, 647.69+9.1*v, .31),
             lambda p, u, v: ((1368-106*v)/2048, 1-(989-377*u)/2048), aim=(0, 0, -1))
    # 上拨片为两块独立实体，中排为完整的贯通件。三者保留原型面。
    for s in sides:
        tag = side(s)
        owner = 'Paddle'+tag
        node(owner, mm(s*5.85, 615.8, -672.2), -s*.04)
        chosen = ids(20, 6 if s < 0 else 7)
        v = original(20)['pos'][original(20)['tri'][chosen]]
        pad = np.abs(v[:, :, 0]).min(1) > .0829
        use(20, chosen[~pad], owner, 'SW • upper carbon blade '+tag, weave)
        use(20, chosen[pad], owner, 'SW • upper traction pad '+tag, 'SW • grip pad')
    node('Rocker', mm(0, 602.22, -672.45))
    use_parts(20, 8, 'Rocker', 'SW • lower rocker', weave)
    use_parts(20, [68, 83], 'Rack', 'SW • rocker screws', 'SW • anodised lock')
    use_parts(20, 102, 'Rack', 'SW • rocker fulcrum', 'Aluminium')

    for s in sides:
        tag = side(s)
        group_id = 'Clutch'+tag
        node(group_id, mm(s*23.94, 542.4, -672.45), -s*.14)
        use_parts(20, [47, 48, 74, 76] if s < 0 else [49, 50, 88, 91],
                  group_id, 'SW • clutch cap bolts '+tag, 'Steel')
        with attach(group_id):
            # 两个圆头螺栓的倾角由原有端面法线确定，保留螺栓并补上内六角和车削边。
            for j in ([74, 76] if s < 0 else [88, 91]):
                data = original(20)
                indices = np.unique(data['tri'][ids(20, j)])
                top = indices[data['norm'][indices, 2] < -.85]
                p = V(data['pos'][top].mean(0))+V((0, LIFT, 0))
                axis = V(data['norm'][top].mean(0)).normalized()
                rod('SW • clutch cap rim', 'Bare alloy', p-axis*.00018, p+axis*.00014, .00326, 32)
                rod('SW • clutch cap crown', 'Gunmetal', p+axis*.0001, p+axis*.00024, .00289, 32)
                rod('SW • clutch hex', 'Duct', p+axis*.0002, p+axis*.00036, .0015, 6)
    blades = {}
    for part_ids in edge_parts(20, ids(20, 2)):
        v = original(20)['pos'][original(20)['tri'][part_ids]]
        x = v[:, :, 0]
        s = -1 if x.mean() < 0 else 1
        if np.max(abs(x)) > .075:
            blades[s] = len(part_ids)
            use(20, part_ids, 'Clutch'+side(s), 'SW • clutch blade '+side(s), weave)
        elif np.min(abs(x)) > .038:
            use(20, part_ids, 'Clutch'+side(s), 'SW • clutch register '+side(s), 'SW • barrel')
        else:
            use(20, part_ids, 'Rack', 'SW • clutch housing', 'SW • anodised lock')
    assert sorted(blades.values()) == [196, 196], blades
    use_parts(20, [9, 10, 15, 16, 27, 63, 64, 65, 66, 75, 90, 108, 109],
              'Rack', 'SW • clutch pivots', 'Gunmetal')
    use_parts(20, [30, 31, 46, 51], 'Rack', 'SW • rear toggles', 'SW • barrel')
    substitute(20, ids(20, [52, 53]), 'Rack', 'Rear trigger alignment', 'SW • grip pad')
    use_parts(20, [54, 55, 58, 59, 106, 107, 110, 111],
              'Rack', 'SW • rear switch bezels', 'Steel')
    use_parts(20, [56, 57, 60, 61, 99, 100],
              'Rack', 'SW • shift plungers', 'SW • boot')
    use_parts(20, 26, 'Rack', 'SW • spindle register', 'SW • anodised lock')
    substitute(20, ids(20, 4), 'Rack', 'Turned quick release and involute appearance', 'SW • anodised lock')
    rest = np.flatnonzero(claims[20] == 0)
    use(20, rest, 'Rack', 'SW • retained fasteners and trims')

    with attach('Rack'):
        make_wheel_release(mm)
        finish_rear_controls(mm, rear_surface)
    for k in range(18, 27):
        assert np.all(claims[k] == 1), (k, np.unique(original(k)['index'][claims[k] != 1]))
    assert np.all(claims[15][ids(15, 1)] == 1)
    with (ROOT/'checks/controls-ownership.csv').open('w', newline='', encoding='utf-8-sig') as out:
        audit = csv.writer(out)
        audit.writerow(['material', 'island', 'triangles', 'parent', 'component', 'finish', 'action'])
        audit.writerows(sorted(rows))
    print('MCL40 • controls', dict(counts), 'source blade triangles', blades, flush=True)


def make_wheel_release(mm):
    """背部黑色快拆、轻量化手环、红色见证环和中空花键。轮廓以巴林照片校核。"""
    hub = 'SW • anodised lock'
    def ring(name, mat, profile, n=80):
        def surface(u, v):
            z, radius = profile[round(v*(len(profile)-1))]
            return mm(radius*cos(tau*u), 574.08+radius*sin(tau*u), z)
        return grid('SW • '+name, mat, n, len(profile)-1, surface)

    ring('quick release case', hub, [(-752, 19.45), (-751, 20.7), (-748, 21.15),
          (-731, 21.15), (-729.5, 20.65), (-724, 20.65), (-722.5, 21.28),
          (-706, 21.28), (-705, 21.85), (-700.5, 21.85), (-699, 21.4), (-697, 20.7)])
    ring('outer lock chamfer', 'SW • barrel', [(-752.8, 17.9), (-752.8, 19.4),
          (-752.22, 20.3), (-751.17, 20.3), (-750.72, 20.04), (-750.5, 19.4)])
    ring('bearing cap', 'SW • barrel', [(-752.9, 13.05), (-753.17, 14), (-753.17, 17.13),
          (-752.7, 17.96), (-751.9, 18.15)])
    ring('ring • red telltale', 'SW • sleeve red', [(-709.4, 21.22), (-709.25, 21.52),
          (-707.35, 21.52), (-707.2, 21.22)])
    ring('ring • detent', 'SW • barrel', [(-710.7, 21.13), (-710.6, 21.58),
          (-710.15, 21.58), (-710.05, 21.13)])
    ring('ring • hand rim', hub, [(-731.3, 31.9), (-731.3, 33.7), (-730.93, 34.1),
          (-730.12, 34.1), (-729.8, 33.7), (-729.8, 31.9), (-730.04, 31.58),
          (-730.96, 31.58), (-731.3, 31.9)], 108)
    ring('ring • spider root', hub, [(-731.3, 20.7), (-731.3, 23.5), (-731.05, 23.8),
          (-730.0, 23.8), (-729.8, 23.5), (-729.8, 20.7)], 108)
    for i in range(5):
        a = tau*i/5+pi*.5
        points = []
        for sg in (-1, 1):
            for radius, span in [(23.2, .271), (23.8, .248), (24.5, .179), (25.8, .151),
                                 (29.5, .135), (30.7, .177), (31.6, .213), (32.2, .219)][::(-sg)]:
                theta = a+sg*span
                points.append((radius*.001*cos(theta), 574.08*.001+LIFT+radius*.001*sin(theta)))
        slab('SW • cutout spider', hub, points, -.73055, .00146, axis=2, chamfer=.00017)
    for i in range(3):
        a = tau*i/3+.22
        x, y = 17.2*cos(a), 574.08+17.2*sin(a)
        rod('SW • ball detent cup', hub, mm(x, y, -752.3), mm(x, y, -754), .00248, 18)
        oval('SW • captive ball', 'Aluminium', mm(x, y, -754), (.00158, .00158, .00141), 16)

    # 插轴利用实拍可见比值估计，齿数和内部插接深度仅供近景。轴向与方向盘共线。
    ring('spline bore', 'Steel', [(-752.5, 8.3), (-783.47, 8.3), (-784.42, 9.12),
          (-784.42, 10.44), (-783.81, 11.04), (-782.7, 11.35), (-751.7, 11.35)], 108)
    ring('spline ferrule', 'Bare alloy', [(-786.1, 9.95), (-785.9, 10.66), (-785.16, 11.1),
          (-782.9, 11.1), (-782.4, 11.27), (-782.2, 11.4)], 108)
    ring('countersink', 'Bare alloy', [(-782.2, 8.3), (-784.85, 8.39), (-786.1, 9.08),
          (-786.1, 10.19)], 108)
    ring('connector tube', 'SW • barrel', [(-752.5, 4.1), (-780, 4.1), (-780.9, 4.83),
          (-780.9, 5.47), (-780.2, 5.94), (-752.5, 5.94)], 64)
    ring('connector lip', 'Steel', [(-780.9, 4.47), (-781.04, 4.78), (-781.04, 5.46),
          (-780.3, 5.94)], 64)
    disk('SW • connector cavity', 'Shadow', mm(0, 574.08, -756.5), .0084, axis=2, n=48, sign=-1)
    def splines(u, v):
        z, rise = [(-783.43, 0), (-782.37, .56), (-781.88, .905), (-754.65, 1),
                   (-753.35, .78), (-752.51, 0)][round(v*5)]
        amount = (0., 0., .13, .78, 1., 1., .78, .13)[round(u*32*8)%8]
        radius = 11.29+rise*amount
        return mm(radius*cos(tau*u), 574.08+radius*sin(tau*u), z)
    grid('SW • 32 spline insert', 'Aluminium', 32*8, 5, splines)


def finish_rear_controls(mm, rear_surface):
    """巴林两张背视可见的顺接细节。线束路径、开关行程与紧固结构按照片拟合。"""
    for y in (602.19, 615.73):
        p = mm(0, y, -678.61)
        rod('SW • rocker socket head', 'SW • barrel', p+V((0, 0, .00055)),
            p+V((0, 0, -.00018)), .00212, 26)
        rod('SW • Allen socket', 'Duct', p-V((0, 0, .00015)), p-V((0, 0, .00025)), .00148, 6)
        rod('SW • Allen well', 'Shadow', p-V((0, 0, .00023)), p-V((0, 0, .00029)), .00117, 6)

    for s in sides:
        # 握把背面两枚同色圆形嵌片和薄压边，沿模压曲面布置。
        skin = rear_surface(20, 0 if s > 0 else 1)
        for x, y, radius in [(124.75, 597.65, 4.84), (113.5, 507.1, 4.71)]:
            p = skin(s*x, y)
            rod('SW • grip plug gasket', 'SW • barrel', p+V((0, 0, .0033)),
                p-V((0, 0, .00018)), radius*.001, 32)
            rod('SW • grip plug', 'SW • moulded grip', p+V((0, 0, .0016)),
                p-V((0, 0, .00034)), (radius-.45)*.001, 32)

        # 中拨杆止滑片、左右离合指垫跟随各自原杠杆。不把两片离合接回同一刚体。
        rocker = rear_surface(20, 8)
        clutch = rear_surface(20, 2)
        with attach('Rocker'):
            grid('SW • rocker finger pad '+side(s), 'SW • gritty pad', 12, 10,
                 lambda u, v: rocker(s*(84.77+18.2*u), 587.64+26.76*v-4.6*u**7*v, .38),
                 lambda p, u, v: (u*.52, v*.79), aim=(0, 0, -1))
        with attach('Clutch'+side(s)):
            grid('SW • clutch finger pad '+side(s), 'SW • gritty pad', 11, 12,
                 lambda u, v: clutch(s*(93.24+7.71*u+8.46*v), 516.6-1.66*u+28.38*v, .47),
                 lambda p, u, v: (u*.251, v*.81), aim=(0, 0, -1))

        # 握把背侧上缘各有一只受护按键。
        centre = mm(119*s, 634.6, -644.6)
        axis = V((s*.07, .25, -1)).normalized()
        rod('SW • rear cap seat', 'SW • barrel', centre+axis*-.008, centre+axis*.0036, .00744, 30)
        rod('SW • rear cap', 'SW • moulded grip', centre+axis*.0035, centre+axis*.0058, .00532, 32)
        oval('SW • rear cap crown', 'SW • grip pad', centre+axis*.0059, (.00494, .00489, .00066), 24,
             rot=V((0, 0, -1)).rotation_difference(axis).to_matrix())
        for i in (-1, 1):
            p = centre+V((.00843*i, 0, s*.00059*i))
            rod('SW • cap flange', 'SW • barrel', p+axis*-.0075, p+axis*.00237, .00275, 18)
            rod('SW • cap screw', 'Steel', p+axis*.0022, p+axis*.00279, .00154, 16)
            rod('SW • hex recess', 'Duct', p+axis*.00275, p+axis*.00281, .00079, 6)
        # 后侧开关伸向驾驶员的食指，根部接原件 20.030 / 031。
        start = mm(87*s, 647.2, -658)
        end = mm(103.2*s, 651.1, -668.6)
        direction = (end-start).normalized()
        rod('SW • rear toggle pivot', 'SW • anodised lock', start-direction*.005, start+direction*.0024, .00456, 20)
        rod('SW • rear toggle stem', 'Steel', start, start.lerp(end, .36), .00193, 16)
        pipe('SW • rear toggle lever', 'SW • grip pad', [start.lerp(end, f) for f in (.3, .37, .83, .96, 1)],
             [.0023, .00276, .00311, .00347, .00306], 18)
        oval('SW • toggle nose', 'SW • grip pad', end, (.0031, .0031, .0031), 16)

        # 侧分线从离合支座接入背板，左右采用红、绿护套，以背视照片为准。
        wires = [mm(x*s, y, z) for x, y, z in [(30, 559, -681), (31, 566, -689),
                 (35, 570, -692), (43, 571, -689), (55, 569, -682), (57, 564, -675),
                 (57, 562, -664), (57, 562, -656)]]
        pipe('SW • clutch signal loop', 'SW • moulded grip', path(wires, 7), .00166, 12)
        pipe('SW • circuit identifier', 'SW • sleeve green' if s > 0 else 'SW • sleeve red',
             path(wires[4:7], 7)[:11], .00227, 14)
        rod('SW • clutch cable grommet', 'SW • barrel', wires[7], wires[6], .00383, 18)
        rod('SW • cable gland sleeve', 'SW • grip pad', wires[6]+V((0, 0, .001)),
            wires[6]-V((0, 0, .00165)), .00295, 16)
        rod('SW • ferrule body', 'SW • porcelain', mm(s*30, 553, -681), mm(s*30.75, 562, -682), .00538, 18)
        rod('SW • gland', 'SW • barrel', mm(s*30.75, 561.75, -682), mm(s*31, 564.4, -684), .0043, 16)
        rod('SW • ferrule keeper', 'Gunmetal', mm(s*30, 557, -686), mm(s*30, 557, -686.9), .00138, 14)
        rod('SW • clutch preload dial', 'Blue', mm(s*37, 552, -683), mm(s*37, 552, -689), .00412, 10)
        rod('SW • preload index', 'Steel', mm(s*37, 552, -688), mm(s*37, 552, -690), .00219, 6)
        for j in (-1, 1):
            p = mm(s*22.5, 586.73, -695.5)
            if j == -1:
                p = mm(s*19.1, 532.8, -674.5)
            rod('SW • release stay', 'SW • anodised lock', p+V((0, 0, .008)), p, .00492, 18)
            rod('SW • release stay cap', 'SW • barrel', p, p-V((0, 0, .0009)), .00369, 24)
            rod('SW • release stay inset', 'Duct', p-V((0, 0, .00085)), p-V((0, 0, .00099)), .00173, 6)
            if j == 1:
                rod('SW • locking witness', 'SW • sleeve red', p+V((.00165*s, .0019, -.00099)),
                    p+V((.004*s, .0038, .0009)), .0008, 9)


build_norris_controls()
