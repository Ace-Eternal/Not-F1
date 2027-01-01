"""2026-12-26 · Codex。设置 MCL_MODULES=wheels,wheel_test，在独立 Blender 后台进程执行 build.py。"""


def wheel_uprights_for_test():
    # 从车身模块读取同一份转向节清单，无须执行会输出整车归属表的 bodywork()。
    if any(o.get('brake_cover') for o in bpy.context.scene.objects):
        return
    import ast
    shell = ast.parse((SRC/'shell.py').read_text(encoding='utf-8'))
    load = next(item for item in shell.body if isinstance(item,ast.Assign) and
                any(getattr(target,'id',None)=='KNUCKLE' for target in item.targets))
    knuckle = eval(compile(ast.Expression(load.value),str(SRC/'shell.py'),'eval'))
    d = original(3)
    for tag in ('FL','FR','RL','RR'):
        pts = d['pos'][d['tri'][:,0]]
        mask = ((pts[:,2]<0)==(tag[0]=='F')) & ((pts[:,0]<0)==(tag[1]=='L'))
        ids = np.flatnonzero(mask & np.isin(d['index'],list(knuckle)))
        offset = np.array(origins['King'+tag])-SURVEY['corners'][tag]['source_centre']
        section('11B  •  Brake shrouds    /    '+tag)
        obj = import_faces(3,ids,'King'+tag,'Upright and cooling • '+tag,'Woven',d['pos']+offset)
        obj['brake_cover'] = True
    bpy.context.view_layer.update()


wheel_uprights_for_test()


def wheel_validation():
    from collections import Counter
    scene = bpy.context.scene
    deps = bpy.context.evaluated_depsgraph_get()
    result = {'date':'2026-12-26','author':'Codex','units':'m, degrees','lod':LOD,
              'service':[.001,.005,.01,.015,.02,.025,.031,.037,.044,.054,.062,.072,
                         .087,.094,.106,.121,.131,.145,.154,.189,.223,.284,.36,MODEL['service']],
              'steer':[-18,18,1],'roll':[0,7,32,71,103,190,272,353],'corners':{}}

    def body(tag):
        # 此处只取中立车身原始三角片，排除已移交四个转向节的风道和轮组。
        centre = np.array(origins['King'+tag])
        xyz,tri,labels,offset = [],[],[],0
        for k in (0,1,2,3,4,9,12):
            d = original(k)
            p = d['pos'] + [0,LIFT,0]
            f = d['tri']
            t = p[f]
            mask = ((t.max(1)>centre-.61)&(t.min(1)<centre+.61)).all(1)
            if k in (1,3):
                mask &= claims[k]==0
            if not mask.any():
                continue
            a,inv = np.unique(f[mask].ravel(),return_inverse=True)
            xyz.extend(np.c_[p[a,0],-p[a,2],p[a,1]].tolist())
            tri.extend((inv.reshape(-1,3)+offset).tolist())
            labels.extend(f'{k:02d}.{index:03d}' for index in d['index'][mask])
            offset += len(a)
        return BVHTree.FromPolygons(xyz,tri,all_triangles=True),labels

    def evaluated(objects):
        # 缓存求值后的实际三角面。转向和滚转测试只改变局部坐标系，不重复求修改器。
        xyz,tri,labels,offset = [],[],[],0
        for o in objects:
            obj = o.evaluated_get(deps)
            m = obj.data
            vertices = np.empty((len(m.vertices),3),'f')
            m.vertices.foreach_get('co',vertices.ravel())
            faces = np.empty((len(m.loop_triangles),3),'i')
            m.loop_triangles.foreach_get('vertices',faces.ravel())
            mat = np.array(obj.matrix_world)
            points = vertices @ mat[:3,:3].T+mat[:3,3]
            assert np.isfinite(points).all() and faces.min()>=0 and faces.max()<len(points)
            xyz.append(points)
            tri.extend((faces+offset).tolist())
            labels.extend([o.name]*len(faces))
            offset+=len(points)
        return np.concatenate(xyz),tri,labels

    def tree(model, transform=None):
        xyz,tri,labels = model
        if transform is not None:
            matrix = np.array(transform)
            xyz = xyz @ matrix[:3,:3].T+matrix[:3,3]
        return BVHTree.FromPolygons(xyz.tolist(),tri,all_triangles=True),labels

    def compare(label, first, second, pos):
        a,x = first
        b,y = second
        pairs = a.overlap(b)
        if pairs:
            for names,n in Counter(f'{x[i]} / {y[j]}' for i,j in pairs).items():
                contacts[label].setdefault(names,[]).append([pos,n])

    for tag in ('FL','FR','RL','RR'):
        sign = 1 if tag[-1]=='R' else -1
        front = tag[0]=='F'
        contacts = defaultdict(dict)
        king,camber,spin,carrier = (groups[name+tag] for name in ('King','Camber','Spin','Carrier'))
        def direct(o):
            return [m for m in o.children if m.type=='MESH']
        tyres = [m for m in direct(carrier) if m.name.startswith(('Tyre','P Zero'))]
        rims = [m for m in direct(carrier) if m not in tyres]
        discs = [m for m in direct(spin) if m.name.startswith(('Rotor','Bell','Bobbin'))]
        spindle = [m for m in direct(spin) if m not in discs]
        assert len(tyres)>=3 and sum(m.get('wear_wells',0) for m in tyres)==(18 if DETAIL else 0)
        assert len(direct(king))>=2
        assert all(m.parent==carrier for m in tyres+rims)
        assert all(m.parent==spin for m in spindle+discs)
        assert carrier.parent==spin and spin.parent==camber and camber.parent==king
        assert all(len(m.data.uv_layers)==2 for m in rims if m.name.startswith('Spoke inserts'))
        upright = tree(evaluated(direct(king)))
        calipers = tree(evaluated(direct(camber)))
        tyre, rim, rotor, axle = map(evaluated,(tyres,rims,discs,spindle))
        shaft = tree(axle)
        mounted = tree(rotor)
        static = body(tag)
        height = []
        centre = king.matrix_world.translation
        axis = camber.matrix_world.to_3x3() @ V((1,0,0))
        for angle in result['roll']:
            move = Matrix.Translation(centre) @ Matrix.Rotation(-radians(angle),4,axis) @ Matrix.Translation(-centre)
            tr = tree(tyre,move)
            rr = tree(rim,move)
            br = tree(rotor,move)
            M = np.array(move)
            height.append(float((tyre[0] @ M[2,:3]+M[2,3]).min()))
            compare('tyre_upright',tr,upright,angle)
            compare('tyre_caliper',tr,calipers,angle)
            compare('rotor_upright',br,upright,angle)
            compare('rotor_caliper',br,calipers,angle)
            compare('rim_caliper',rr,calipers,angle)
            compare('rim_upright',rr,upright,angle)
            if not angle:
                compare('rim_disc',rr,br,angle)
                compare('rim_drive',rr,shaft,angle)
                compare('drive_upright',shaft,upright,angle)
                compare('drive_caliper',shaft,calipers,angle)
        for deg in range(-18,19) if front else (0,):
            a = atan(tan(radians(deg))/(1.-sign*FX*tan(radians(deg))/BASE))
            pivot = centre-V((sign*MODEL['kingpin_inset'],MODEL['kingpin_trail'],0))
            steer = Matrix.Translation(pivot) @ Matrix.Rotation(-a,4,'Z') @ Matrix.Translation(-pivot)
            compare('tyre_body',tree(tyre,steer),static,deg)
        # 离开轴头以前，外移的锁环、螺帽和中心孔必须全部通过。以 1 mm 和 5 mm 检查起步。
        for travel in result['service']:
            off = Matrix.Translation(axis*(sign*travel))
            removed = tree(rim,off)
            compare('removed_rim_drive',removed,shaft,travel)
            compare('removed_rim_disc',removed,mounted,travel)
            compare('removed_rim_caliper',removed,calipers,travel)
            compare('removed_rim_upright',removed,upright,travel)
        report = dict(centre=list(centre),axis=list(axis),ground=height,
                      triangles={'tyre':len(tyre[1]),'rim':len(rim[1]),'rotor':len(rotor[1]),'axle':len(axle[1])},
                      contacts=contacts)
        result['corners'][tag]=report
        print(tag,'ground',min(height),max(height),'pairs',dict((k,len(v)) for k,v in contacts.items()),flush=True)
    path = ROOT/('checks/wheels-validation.json' if FINE else f'checks/wheels-validation-lod{LOD}.json')
    path.write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8')
    for tag,corner in result['corners'].items():
        assert min(corner['ground'])>-.00001 and max(corner['ground'])<(.00011 if DETAIL else .00035),tag
        assert not corner['contacts'],(tag,list(corner['contacts']))


if not os.getenv('MCL40_WHEEL_STILLS'):
    wheel_validation()
