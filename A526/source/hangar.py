"""2026-12-26 · Codex。1 月 23 日发布片摄影棚。按墙脚、日光灯和门缝的视线构建实体布景。"""
def hangar():
    # 机位、灯排和摄影滤镜按原图记录，背景不使用照片、烘焙阴影或车身截片。
    primary=('Studio','HeadOn','Pink','Nose','Wake','Crown','Halo')
    if not all(k in CAMERAS for k in primary):return
    number='94  •  Launch   /   service bay'
    section(number);common=current
    group('Hangar')
    def rig(name,xyz,aim,w,h,power,rgb,axis=(0,0,1)):
        return studio_light('Bay  /  '+name,xyz,aim,w,h,power,rgb,coll=current.name,along=axis)
    def surface(name,a,b,base,tilt,scale,rough,distance):
        material(name,base,.016,rough[1])
        tree=mats[name].node_tree
        bs=shader(name)
        def node(kind,x,y):
            n=tree.nodes.new('ShaderNode'+kind);n.location=(x,y);return n
        def wire(s,k,d,i):tree.links.new(s.outputs[k],d.inputs[i])
        pos=node('NewGeometry',-1580,185)
        stretch=node('VectorMath',-1350,225);stretch.operation='MULTIPLY'
        stretch.inputs[1].default_value=tilt;wire(pos,'Position',stretch,0)
        def texture(y,freq,detail,r):
            n=node('TexNoise',-1060,y)
            n.inputs['Scale'].default_value=freq;n.inputs['Detail'].default_value=detail
            n.inputs['Roughness'].default_value=r
            wire(stretch,'Vector',n,0);return n
        cl=texture(685,scale,6,.678)
        peb=texture(229,scale*9.8,4.9,.692)
        pores=texture(-198,191,2.3,.584)
        mix=node('Math',-822,299);mix.operation='MULTIPLY'
        wire(cl,0,mix,0);wire(peb,0,mix,1)
        ramp=node('ValToRGB',-508,601)
        ramp.color_ramp.elements[0].position=.125
        ramp.color_ramp.elements[0].color=linear(a)
        ramp.color_ramp.elements[1].position=.408
        ramp.color_ramp.elements[1].color=linear(b)
        mid=ramp.color_ramp.elements.new(.281);mid.color=linear(base)
        wire(mix,0,ramp,0);wire(ramp,0,bs,'Base Color')
        gr=node('MapRange',-475,265)
        gr.inputs[1].default_value=.144;gr.inputs[2].default_value=.332
        gr.inputs[3].default_value=rough[0];gr.inputs[4].default_value=rough[1]
        gr.interpolation_type='SMOOTHERSTEP';wire(mix,0,gr,0);wire(gr,0,bs,'Roughness')
        normal=node('Bump',-518,-180);normal.inputs['Distance'].default_value=distance
        normal.inputs['Strength'].default_value=.39;wire(peb,0,normal,'Height')
        spec=node('Bump',-253,-91);spec.inputs['Distance'].default_value=distance*.32
        spec.inputs['Strength'].default_value=.25;wire(pores,0,spec,'Height')
        wire(normal,'Normal',spec,'Normal');wire(spec,'Normal',bs,'Normal')
    def phosphor(name,col,energy):
        material(name,col)
        mat=mats[name];nt=mat.node_tree
        n=nt.nodes.new('ShaderNodeEmission');n.location=(100,-137)
        n.inputs[0].default_value=linear(col);n.inputs[1].default_value=energy
        nt.links.new(n.outputs[0],nt.nodes.get('Material Output').inputs[0])
        if hasattr(mat.cycles,'emission_sampling'):mat.cycles.emission_sampling='NONE'
    surface('Bay  /  resin','0a0c12','3b3636','201e20',(1,1.42,1),1.63,(.184,.516),.0021)
    surface('Bay  /  cement','272d30','a79f91','57534e',(1,1,.81),.899,(.629,.866),.0087)
    surface('Bay  /  lower wall','222327','66686b','35363b',(1,1,1),1.94,(.511,.775),.0032)
    material('Bay  /  steel','23252c',.549,.359)
    material('Bay  /  duct','665e58',.701,.446)
    material('Bay  /  shutter','25323a',.31,.523)
    material('Bay  /  angle','171b22',.247,.377)
    material('Bay  /  wire','0f1014',.376,.444)
    material('Bay  /  sink','0e1118',.09,.827)
    material('Bay  /  paint','47413e',.09,.653)
    phosphor('Bay  /  daylight','d6f7ff',4.8)
    phosphor('Bay  /  LED','bce5ff',5.76)
    phosphor('Bay  /  LED pink','ffbbfe',5.4)
    def cub(name,mt,p,s,fillet=0):
        return block('Bay  /  '+name,'Bay  /  '+mt,p,s,fillet)
    def bar(name,mt,p,q,r,n=9):
        return rod('Bay  /  '+name,'Bay  /  '+mt,p,q,r,n)
    def strut(p,q,depth,width):
        d=V(q)-V(p)
        return block('Bay  /  brace','Bay  /  steel',(V(p)+V(q))*.5,
              (depth,width,d.length),.004,V((0,0,1)).rotation_difference(d.normalized()).to_matrix())
    with attach('Hangar'):
        cub('floor','resin',(0,-.04021,0),(26,.08,29))
        for x in (.568,5.62,-4.53):
            cub('saw cut','paint',(x,-.00018,0),(.009,.00009,22))
            cub('joint','angle',(x-.004,-.000157,0),(.006,.00007,22))
        for z in (-3.74,1.72,6.81):
            cub('casting seam','paint',(0,-.000135,z),(21,.00006,.01))
        wall=8.18
        cub('east','cement',(wall+.109,3.72,1),(.218,7.44,23))
        cub('kick plate','lower wall',(wall-.012,1.136,1),(.028,2.272,23))
        cub('north','cement',(0,3.72,10.842),(22,7.44,.214))
        cub('north return','cement',(-5.85,3.72,10.721),(8.029,7.44,.068))
        cub('west','lower wall',(-9.45,3.72,1),(.218,7.44,23))
        cub('south','sink',(0,3.72,-10.402),(22,7.44,.212))
        cub('roof','sink',(0,7.21,1),(24,.27,26))
        cub('skirting','angle',(0,.043,10.645),(20,.082,.076))
        for x in (-8.88,-1.826,7.56):
            cub('wall tie','steel',(x,5.804,10.6),(.117,2.677,.239))
            for i in range(4):
                strut((x,4.55,10.575),(x-2.32,6.94,10.575),.101,.089)
                x-=2.32
        for j in range(4):
            x=wall-.103-j*.052
            bar('conduit','duct' if not j else 'steel',(x,4.427-j*.484,-6),(x,4.427-j*.484,2.68),.022 if not j else .012,10)
        for z in (-5.135,1.819,4.86,8.923):
            cub('post','steel',(wall-.079,3.57,z),(.105,7.143,.137))
            cub('column','cement',(wall-.167,2.24,z+.367),(.32,4.48,.589))
            for k in range(15):
                cub('course','lower wall',(wall-.004,2.323+k*.156,z-1.1),(.022,.007,3.4))
        cub('masonry','shutter',(wall-.067,1.233,-1.19),(.14,2.466,4.47))
        for j in range(27):
            cub('shutter lamella','shutter',(wall-.163,j*.089+.069,-1.187),(.058,.082,4.434),.006)
        for z in (-3.477,1.11):
            cub('channel','angle',(wall-.146,1.256,z),(.243,2.51,.147),.007)
        cub('hood','angle',(wall-.163,2.49,-1.151),(.263,.095,4.682))
        bar('pipe','duct',(wall-.295,2.048,-2.769),(wall-.295,4.243,1.57),.078,18)
        for a in (0,.188):
            strut((wall-.274,.065,2.442+a),(wall-.274,5.766,5.671+a),.153,.126)
        strut((wall-.305,5.818,5.869),(wall-.305,.08,9.246),.135,.173)
        cub('supply box','duct',(wall-.169,1.983,3.015),(.269,.847,.527),.025)
        cub('breaker','lower wall',(wall-.318,1.983,3.015),(.029,.732,.463),.008)
        for j in range(4):
            z=2.846+.092*j;h=3.15+.049*j
            pipe('Bay  /  cable','Bay  /  wire',path([(wall-.211,h,-4),(wall-.211,h,z-.79),
                 (wall-.211,h-.061,z-.13),(wall-.211,h-.153,z),(wall-.211,2.405,z)],3),.015,8)
        for j in range(6):
            x=6.818-j*2.595
            cub('roof purlin','steel',(x,6.383,.42),(.145,.247,21))
            cub('bottom flange','steel',(x,6.262,.42),(.242,.024,21))
        for z in (-4.82,3.81,9.721):
            cub('truss','angle',(0,6.172,z),(17.4,.122,.262))
    # 每个点是灯管在 1125 × 750 参考画幅中的端点，向水平吊架面求交。
    studio=[
        [(39,132,144,163),(170,171,249,196),(275,202,336,220),(352,226,402,244)],
        [(181,114,286,146),(300,151,374,181),(398,187,452,208),(468,216,510,230)],
        [(381,83,460,125),(480,132,537,161),(555,168,598,196),(609,201,643,220)],
        [(582,59,636,101),(649,112,689,150),(701,160,730,184),(738,194,757,214)],
        [(840,17,866,75),(874,89,891,125),(898,141,912,166),(914,178,931,204)]]
    pink=[
        [(55,99,150,121),(175,129,244,147),(266,153,317,165),(329,170,370,184)],
        [(238,91,321,117),(332,119,390,142),(409,146,447,161),(458,166,489,175)],
        [(479,79,526,109),(538,114,570,133),(581,138,603,155),(609,160,628,173)],
        [(696,32,706,61),(709,67,720,98),(723,106,731,133),(733,139,741,154),(741,160,741,172)],
        [(986,54,957,92),(953,98,932,121),(928,130,918,145),(913,151,904,171)]]
    straight=[
        [(129,21,142,-52),(144,-59,155,-123)],
        [(310,45,345,-4),(350,-12,384,-56),(389,-62,412,-94)],
        [(489,75,547,26),(563,13,611,-27),(617,-35,661,-70)],
        [(610,97,679,61),(707,42,782,0),(796,-8,861,-43)],
        [(749,129,821,88),(855,74,955,26),(998,6,1087,-32)]]
    def bars(key,rows):
        cam=CAMERAS[key]
        def unproject(x,y):
            ray=cam.rotation_euler.to_matrix()@V(((x-562.5)/1125*36/cam.data.lens,
                (375-y)/1125*36/cam.data.lens,-1))
            pt=cam.location+ray*((3.43-cam.location.z)/ray.z)
            return V((pt.x,pt.z,-pt.y))
        def lift(obj,height):return V(obj)+V((0,height,0))
        def gantry(start,end):
            v=(end-start).normalized();a=start-v*.7;b=end+v*.7
            cross=v.cross(V((0,1,0)))*.119
            for dx in (-cross,cross):
                for h in (0,.239):bar('truss rail','steel',lift(a+dx,h),lift(b+dx,h),.021,9)
                for i in range(21):
                    bar('lattice','steel',lift(a.lerp(b,i/21)+dx,.239*(i%2)),
                        lift(a.lerp(b,(i+1)/21)+dx,.239*((i+1)%2)),.009,7)
            for t in (.15,.642,.85):
                p=a.lerp(b,t)
                bar('hanging wire','wire',p,lift(p,2.614),.005)
        first=[];last=[]
        for i,row in enumerate(rows):
            ends=[]
            for j,(x,y,u,v) in enumerate(row):
                a=unproject(x,y);b=unproject(u,v);p=(a+b)*.5
                ends.extend([a,b])
                bar('glass','LED pink' if key=='Pink' and i<2 else 'LED',a,b,.021,14)
                d=(b-a).normalized()
                for t in (a,b):bar('cap','steel',t-d*.011,t+d*.011,.023,10)
                bar('yoke','steel',lift(p,.026),lift(p,.387),.008)
                bar('clamp','angle',lift(p,.332),lift(p,.38),.037,12)
                bar('socket','wire',lift(p,.101),lift(p,.17),.019,10)
                tint=(.67,.813,1)
                if key=='Pink':tint=[(1,.025,.629),(1,.163,.812),(.883,.502,1),(.771,.711,1),(.702,.789,1)][i]
                # 实体灯管发光负责灯壳和反射，矩形光源投射条状高光。
                lam=rig('soft tube',lift(p,-.026),(p.x,.2,p.z),dist(a,b),.08,22.8*dist(a,b),tint,d)
                lam.data.specular_factor=.711
            a=lift(ends[0],.385);b=lift(ends[-1],.385)
            bar('carrier','steel',a,b,.026)
            first.append(a.lerp(b,.228));last.append(a.lerp(b,.831))
        gantry(*[lift(n,.031) for n in (first[0],first[-1])])
        gantry(*[lift(n,.031) for n in (last[0],last[-1])])
    def grade(key):
        # 薄透明光学片对相机光线添加冷雾、暖雾和边缘失光。没有照片纹理。
        name='Optics  /  '+key
        m=bpy.data.materials.new(name);m.use_nodes=True;mats[name]=m
        nt=m.node_tree;nt.nodes.clear()
        def new(t,x,y):
            n=nt.nodes.new('ShaderNode'+t);n.location=(x,y);return n
        def link(src,dst,j):nt.links.new(src,dst.inputs[j])
        win=new('TexCoord',-1840,172).outputs['Window']
        def radius(x,y,w,h,row):
            a=new('VectorMath',-1520,row);a.operation='SUBTRACT';link(win,a,0)
            a.inputs[1].default_value=(x/1125,1-y/750,0)
            b=new('VectorMath',-1270,row);b.operation='MULTIPLY';link(a.outputs[0],b,0)
            b.inputs[1].default_value=(1125/w,750/h,0)
            c=new('VectorMath',-1010,row);c.operation='DOT_PRODUCT'
            link(b.outputs[0],c,0);link(b.outputs[0],c,1)
            return c.outputs['Value']
        def falloff(r):
            a=new('MapRange',-741,619);a.interpolation_type='SMOOTHSTEP'
            a.inputs[1].default_value=.19;a.inputs[2].default_value=1.36
            a.inputs[3].default_value=.994;a.inputs[4].default_value=.289
            link(r,a,0);return a.outputs[0]
        fg=new('BsdfTransparent',118,683);link(falloff(radius(561,393,623,496,674)),fg,0)
        values=[(555,355,1118,747,(.0014,.0027,.0045))]
        if key=='Pink':
            values.extend([(298,209,267,244,(.289,.005,.239)),(370,140,228,106,(.36,.077,.395)),
                    (608,163,305,112,(.411,.275,.549)),(893,170,113,117,(.183,.152,.283)),
                    (603,324,391,206,(.113,.043,.112)),(463,503,284,159,(.027,.002,.023)),
                    (748,164,54,83,(.171,.247,.323))])
        elif key=='Studio':
            values.extend([(272,157,271,98,(.108,.132,.192)),(550,169,263,93,(.101,.133,.21)),
                    (874,131,101,135,(.096,.122,.193)),(506,288,437,236,(.015,.028,.048)),
                    (523,500,372,162,(.001,.004,.009))])
        elif key=='HeadOn':
            for x,y in [(134,8),(327,23),(514,53),(644,78),(789,105),(916,51)]:
                values.append((x,y,49,45,(.039,.065,.092)))
            values.append((659,54,530,120,(.001,.011,.019)))
        elif key in ('Crown','Halo'):
            x,y=(891,367) if key=='Crown' else (942,403)
            values.extend([(x,y,162,104,(.011,.037,.053)),(x-89,y-175,246,233,(.002,.008,.012))])
        total=None
        for i,(x,y,w,h,c) in enumerate(values):
            line=181-307*i
            a=new('Math',-813,line);a.operation='MULTIPLY';a.inputs[1].default_value=-1
            link(radius(x,y,w,h,line),a,0)
            b=new('Math',-626,line);b.operation='EXPONENT';link(a.outputs[0],b,0)
            tint=new('VectorMath',-424,line);tint.operation='SCALE';tint.inputs[0].default_value=c
            link(b.outputs[0],tint,'Scale')
            if total is None:total=tint.outputs[0]
            else:
                add=new('VectorMath',-138,line+362);add.operation='ADD'
                link(total,add,0);link(tint.outputs[0],add,1);total=add.outputs[0]
        emit=new('Emission',134,192);link(total,emit,0)
        add=new('AddShader',447,505);link(fg.outputs[0],add,0);link(emit.outputs[0],add,1)
        out=new('OutputMaterial',681,505);link(add.outputs[0],out,0)
        if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
        cam=CAMERAS[key]
        def at(x,y):
            q=cam.location+cam.rotation_euler.to_matrix()@V((x,y,-.083))
            return q.x,q.z,-q.y
        lens=mesh('Optical filter  /  '+key,name,[at(-.18,-.18),at(.18,-.18),at(.18,.18),at(-.18,.18)],[(0,1,2,3)])
        lens.visible_shadow=lens.visible_diffuse=lens.visible_glossy=lens.visible_transmission=False
        lens.visible_volume_scatter=False;lens.hide_viewport=True
    def keylights(k):
        # 车漆的高光带来自真实矩形柔光器和反光板。
        tint=(.712,.827,1);purple=k=='Pink'
        cool=(.989,.226,.847) if purple else tint
        soft=(1,.714,.972) if purple else (.937,.941,1)
        hard=(1,.071,.833) if purple else (.579,.822,1)
        rig('main',(-1.177,4.103,-1.777),(0,.379,-.683),4.57,.997,263,soft)
        rig('trailing strip',(2.521,2.417,.603),(0,.459,-.362),4.97,.211,133,hard)
        rig('back cross',(1.31,2.579,3.998),(0,.48,.31),3.677,.287,118,(.96,.762,.734),(1,0,0))
        rig('body edge',(-3.44,1.573,.119),(-.54,.456,.153),5.33,.174,84,cool)
        rig('brow',(-.621,2.663,-4.153),(0,.497,-1.269),2.876,.321,79,cool,(1,0,0))
        rig('ceiling bounce',(-.39,4.913,-2.111),(0,.41,-.173),3.8,2.3,68,soft)
        rig('slab at north',(-1.115,.837,8.88),(-1.053,.945,10.781),4.727,1.432,94,(1,.756,.604),(1,0,0))
        rig('east soft box',(5.51,3.5,-.12),(8.19,2.51,1.31),4.69,2.036,176,soft)
        rig('bounce over truss',(-.66,3.17,-.314),(0.,5.46,0.),5.79,4.6,52,tint)
        if k in ('Nose','Wake','Crown','Halo'):
            rig('close softbox',(.918,3.253,-.177),(.11,.457,-.377),4.883,.699,267,(.903,.958,1))
        if k in ('Crown','Halo'):
            cub('bay opening','cement',(-6.617,3.13,3.49),(.119,6.26,16))
            cub('sliding gate','sink',(-6.531,2.21,.447),(.127,4.42,3.958))
            cub('fine gap','daylight',(-6.434,2.516,2.476),(.026,2.989,.071))
            cub('louver','daylight',(-6.427,1.296,1.481),(.021,.317,1.376))
            rig('teal strip',(1.689,1.786,-.156),(.201,.652,-.35),1.861,.074,59,(.251,.656,1))
            rig('window',(-5.812,1.196,1.423),(0,.692,-.059),1.61,.436,221,(.379,.756,1))
            rig('door spill',(-4.295,1.62,4.49),(-6.591,2.16,4.157),2.913,2.418,118,(1,.829,.677))
        if k=='Wake':
            rig('exhaust reflection',(-1.44,1.834,1.719),(.087,.572,2.224),1.564,.226,47,(.961,.812,.704))
            rig('decal read',(-.279,1.667,3.67),(.56,.832,2.158),.622,.344,33,(.624,.793,1),(1,0,0))
        if k=='HeadOn':
            rig('frontal lines',(.033,1.65,-4.756),(0,.49,-1.78),2.512,.236,55,tint,(1,0,0))
        if purple:
            rig('gels',(2.991,2.891,-1.817),(-.338,.468,-.937),4.22,.55,409,(1,.011,.563))
            rig('fog bleed',(5.426,3.134,-.185),(8.11,2.719,1.21),3.791,1.348,352,(1,.008,.622))
    # 共享同一组车体数据。切场景即可得到正确机位、灯光、画幅和输出路径。
    layers=[]
    with attach('Hangar'):
        for i,key in enumerate(primary,1):
            section('95  •  Launch   /   '+key)
            layer=current;layers.append(layer)
            if key in ('HeadOn','Pink','Studio'):
                bars(key,{'Studio':studio,'Pink':pink,'HeadOn':straight}[key])
            keylights(key);grade(key)
            plate_scene=bpy.data.scenes.new('%02d  •  Launch   /   '%i+key)
            plate_scene['A526 plate']=key
            for col in list(scene.collection.children):
                if not col.name.startswith('9') or col in (common,layer):
                    plate_scene.collection.children.link(col)
            plate_scene.collection.objects.link(CAMERAS[key])
            plate_scene.camera=CAMERAS[key]
            plate_scene.world=scene.world
            plate_scene.unit_settings.system='METRIC'
            plate_scene.render.engine='CYCLES'
            c=plate_scene.cycles;c.max_bounces=5;c.diffuse_bounces=2;c.glossy_bounces=3
            c.transparent_max_bounces=16;c.sample_clamp_indirect=6
            c.use_denoising=True;c.samples=48;c.adaptive_threshold=.017;c.adaptive_min_samples=8
            plate_scene.render.resolution_percentage=100
            plate_scene.render.resolution_x=3072;plate_scene.render.resolution_y=2048
            plate_scene.render.image_settings.file_format='PNG'
            plate_scene.render.image_settings.color_mode='RGB'
            plate_scene.render.image_settings.compression=22
            plate_scene.render.filepath='//previews/'+key+'.png'
            plate_scene.view_settings.view_transform='Standard'
            plate_scene.view_settings.exposure={'Studio':-.28,'Pink':-.253,'HeadOn':-.149,
                'Nose':-.146,'Crown':-.014,'Wake':-.218,'Halo':-.04}[key]
    for col in [common]+layers:scene.collection.children.unlink(col)
    section('00  •  Moving assemblies')
hangar()
