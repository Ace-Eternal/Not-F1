"""2026-12-27 · Codex。使用 Cycles 拍摄整车、左前制动盘和主动翼的同机位对照。"""
import os,sys,json,time
from pathlib import Path
import bpy as b
root=Path(__file__).resolve().parents[1]
s=b.context.scene
settings=b.context.preferences.addons['cycles'].preferences
backend=os.getenv('CYCLES_BACKEND','CPU')
s.cycles.device='CPU'
if backend!='CPU':
    settings.compute_device_type=backend
    settings.refresh_devices()
    for d in settings.devices:d.use=d.type==backend
    if any(d.use for d in settings.devices):s.cycles.device='GPU'
s.cycles.samples=int(os.getenv('SPP','64'))
s.render.use_persistent_data=bool(int(os.getenv('REUSE','0')))
s.cycles.adaptive_threshold=float(os.getenv('THRESHOLD','.014'))
s.cycles.adaptive_min_samples=min(8,s.cycles.samples)
s.cycles.use_denoising=True
s.render.resolution_percentage=100
dest=root/os.getenv('DEST','renders')
dest.mkdir(exist_ok=True,parents=True)
if os.getenv('SMALL'):
    s.render.use_simplify=True
    s.cycles.texture_limit_render='2048'
if os.getenv('EXPOSURE'):s.view_settings.exposure=float(os.environ['EXPOSURE'])
if os.getenv('TRANSFORM'):s.view_settings.view_transform=os.environ['TRANSFORM']
if os.getenv('LOOK'):s.view_settings.look=os.environ['LOOK']
if os.getenv('CARD_SHIFT'):
    for key in ('Horizon • roof','Silk • left side','Contour • opposite rim'):
        s.objects[key].location.y-=float(os.environ['CARD_SHIFT'])

# 可选的左前盘摄影副本。输入检查通过后只在当前进程重建局部网格。
def macro_mesh(obj, xyz, quads, normals=None, tex=None):
    import numpy as np
    old=obj.data
    data=b.data.meshes.new(obj.name+' • macro')
    xyz=np.ascontiguousarray(xyz,dtype='f').reshape(-1,3)
    quads=np.ascontiguousarray(quads,dtype='i').reshape(-1,4)
    data.vertices.add(len(xyz))
    data.vertices.foreach_set('co',xyz.ravel())
    data.loops.add(quads.size)
    data.loops.foreach_set('vertex_index',quads.ravel())
    data.polygons.add(len(quads))
    data.polygons.foreach_set('loop_start',np.arange(0,quads.size,4,dtype='i'))
    data.polygons.foreach_set('use_smooth',np.ones(len(quads),dtype=bool))
    data.update(calc_edges=True)
    if tex is not None:
        uv=data.uv_layers.new(name='UVMap')
        uv.uv.foreach_set('vector',np.ascontiguousarray(tex,dtype='f').ravel())
    if normals is not None:
        data.normals_split_custom_set_from_vertices(np.ascontiguousarray(normals,dtype='f'))
    data.materials.append(old.materials[0])
    obj.data=data
    if not old.users:
        b.data.meshes.remove(old)


def rotor_lips(obj, angles):
    # 原两片侧肩各 152 段。重新车削到通风带边界的每个点，杜绝两圈分段数不同造成的暗缝。
    import numpy as np
    old=obj.data
    n=len(angles)
    count=9 if old.uv_layers else 6
    src=np.empty((len(old.vertices),3),'f')
    old.vertices.foreach_get('co',src.ravel())
    stride=len(src)//count
    assert stride==153, (obj.name,stride)
    profile=np.round(1000.*src[::stride,[0,2]].astype(float),3)
    uv=None
    if not old.uv_layers:
        # 保留原件 0.63 mm 斜边。将斜边靠圆柱的一端轻微收圆，落到边界时与圆柱相切。
        def soft(end,corner,base):
            e=(end-corner)/np.linalg.norm(end-corner)
            z=(base-corner)/np.linalg.norm(base-corner)
            t=np.linspace(0.,1.,5)[:,None]
            fillet=corner+.079*((1.-t)**2*e+t*t*z)
            return np.vstack([end,fillet,base])
        profile=np.vstack([soft(*profile[:3]),soft(*profile[-1:-4:-1])[::-1]])
    else:
        idx=np.empty(len(old.loops),'i')
        old.loops.foreach_get('vertex_index',idx)
        tex=np.empty((len(idx),2),'f')
        old.uv_layers.active.uv.foreach_get('vector',tex.ravel())
        v=np.empty(count,'f')
        v[idx//stride]=tex[:,1]
    theta=angles[None,:]
    x,r=profile.T[:,:,None]*.001
    p=np.stack(np.broadcast_arrays(x,-r*np.sin(theta),r*np.cos(theta)),axis=-1)
    j=np.arange((len(profile)-1)*n,dtype='i').reshape(-1,n)
    k=np.roll(j,-1,axis=1)
    quads=np.stack([j+n,k+n,k,j],axis=-1)
    if not old.uv_layers:
        # 原侧肩是一片独立的封口。与通风带精确相接后移除内部隔墙，接缝两侧法线都回到径向。
        quads=quads[np.abs(np.diff(profile[:,1]))<20.]
    if old.uv_layers:
        u=angles[quads%n]/(2*np.pi)
        u[:,-1,1:3]=1.
        uv=np.stack([u,v[quads//n]],axis=-1)
    macro_mesh(obj,p,quads,tex=uv)


def rotor_galleries():
    # 原件为左前 SpinFL 局部坐标。由已有 12 边口的轴线、环位和壁厚恢复工作尺寸。
    import numpy as np
    ob=s.objects['Rotor • open galleries FL']
    assert ob.parent.name=='SpinFL' and ob['cooling_sides']==12
    count,rows=ob['cooling_cells'],ob['cooling_rows']
    assert (count,rows)==(860,5)
    mesh=ob.data
    verts=np.empty((len(mesh.vertices),3),'f')
    mesh.vertices.foreach_get('co',verts.ravel())
    f=np.empty((count,12,3,4),'i')
    mesh.loops.foreach_get('vertex_index',f.ravel())
    near,far=[verts[f[:,:,1,i]].astype(float) for i in (3,2)]
    start=np.arctan2(-near[:,:,1].mean(1),near[:,:,2].mean(1))
    pitch=2*np.pi/(count//rows)
    a=pitch*(np.arange(count)//rows+.5)
    assert np.max(np.abs(np.sin(start-a)))<2e-6
    sites=np.round(near[:,:,0].mean(1),6)
    inner,outer=[round(float(np.linalg.norm(q[:,:,1:],axis=2).mean()),6) for q in (far,near)]
    gap=round(.5*float(sites[0]-sites[1]),6)
    tangential=-near[:,:,1]*np.cos(a[:,None])-near[:,:,2]*np.sin(a[:,None])
    radii=np.hypot(near[:,:,0]-sites[:,None],tangential)
    radius=round(float(np.mean(radii)),6)
    assert np.max(np.abs(radii-radius))<2.e-7 and (radius,inner,outer)==(.001381,.082,.167)
    sides=48
    stages=4
    arc=np.linspace(0.,.5*np.pi,stages+1)
    # 内缘节距最窄。内侧 R0.07、外侧 R0.10，直段仍为原孔轴的圆柱面。
    trims=(.00010,.00007)
    phi=2.*np.pi*np.arange(sides)/sides
    u,v=np.cos(phi),np.sin(phi)
    scale=np.maximum(abs(u),abs(v))
    bx=sites[:,None]-gap*u/scale
    bt=a[:,None]+.5*pitch*v/scale
    border=np.stack([np.stack([bx,-r*np.sin(bt),r*np.cos(bt)],axis=2)
                     for r in (outer,inner)])
    # 四方外缘只焊接共边。两个筒面的法线按各自半径确定，共享边上不出现明暗折带。
    bound,inverse=np.unique(np.round(border.reshape(-1,3),11),axis=0,return_inverse=True)
    nb=bound.copy()
    nb[:,0]=0.
    rho=np.linalg.norm(nb,axis=1)
    nb/=rho[:,None]
    nb[rho<(outer+inner)*.5]*=-1
    sn,cs=np.sin(a)[:,None],np.cos(a)[:,None]
    xyz,normals=[],[]
    for r,d,lip in [(outer,1.,trims[0]),(inner,-1.,trims[1])]:
        for t in (arc if d>0 else arc[::-1]):
            # 在孔轴法平面内量圆。孔口在曲面上逐点求交，圆角末端与贯通的直壁相切。
            w=radius+lip*(1.-np.sin(t))
            b1=w*v
            axis=np.sqrt(r*r-b1*b1)-d*lip*(1.-np.cos(t))
            xyz.append(np.stack([sites[:,None]-w*u,-sn*axis-cs*b1,cs*axis-sn*b1],axis=-1))
            # 曲面导数的叉积，消除 85 mm 深孔壁长四边形导致的平均法线偏斜。
            cp,sp=d*np.cos(t),np.sin(t)
            slope=b1/np.sqrt(r*r-b1*b1)
            nx=u*sp
            ny=-sp*v+cp*slope
            nz=np.full_like(nx,cp)
            m=np.stack([np.broadcast_to(nx,bx.shape),-cs*ny-sn*nz,-sn*ny+cs*nz],axis=2)
            normals.append(m/np.linalg.norm(m,axis=2,keepdims=True))
    wall=np.stack(xyz,axis=1).reshape(-1,3)
    normal=np.stack(normals,axis=1).reshape(-1,3)
    e=inverse.reshape(2,count,1,sides)+len(wall)
    loops=np.arange(len(wall),dtype='i').reshape(count,-1,sides)
    column=np.concatenate([e[0],loops,e[1]],axis=1)
    left,right=column[:,:-1],column[:,1:]
    quads=np.stack([np.roll(left,-1,axis=2),np.roll(right,-1,axis=2),right,left],axis=-1)
    macro_mesh(ob,np.vstack([wall,bound]),quads,np.vstack([normal,nb]))
    ob['cooling_sides']=sides
    ob['rim_steps']=stages
    ob['bore_min_mm']=float(2000.*radius*np.cos(np.pi/sides))
    ob['channel_radius_mm']=1000.*radius
    ob['outer_lip_mm'],ob['inner_lip_mm']=[1000.*x for x in trims]
    ob['axis_x_mm']=(1000.*sites[:rows]).round(4).tolist()
    ob['angular_pitch_rad']=pitch
    ob['channel_order']='172 angular sectors • 5 axial rows per sector • 10 circular rings per bore'
    # 上下缘闭合处与铺面共用相同角样本，所有接缝在两组可独立编辑的物体上保持重合。
    q=sides//4
    angle=np.arange(count//rows)[:,None]+.5+.5*np.tan(np.linspace(-np.pi/4,np.pi/4,q+1)[:-1])
    angles=angle.ravel()*pitch
    for obj in s.objects['SpinFL'].children:
        if obj.name.startswith(('Rotor • bevels FL','Rotor • swept face FL')):
            rotor_lips(obj,angles)
    print('MACRO',count,sides,ob['bore_min_mm'],len(ob.data.vertices),len(ob.data.polygons),flush=True)

def rotor_graphite():
    # 材质坐标始终在 SpinFL 子物体本地。轮转不引起纹理滑移，两侧倒边连续接上圆周磨痕。
    mat=b.data.materials['CC • core']
    tree=mat.node_tree
    bs=tree.nodes['Principled BSDF']
    def build(kind,name,x,y):
        n=tree.nodes.new('ShaderNode'+kind)
        n.label=name
        n.location=x,y
        return n
    def link(a,d):
        tree.links.new(a,d)
    def mapped(sock,name,low,high,x,y):
        m=build('MapRange',name,x,y)
        m.inputs[3].default_value=low
        m.inputs[4].default_value=high
        link(sock,m.inputs[0])
        return m.outputs[0]
    coord=build('TexCoord','盘轴局部坐标',-1680,400).outputs['Object']
    def grain(name,freq,octaves,y):
        scale=build('VectorMath',name+' · 尺度',-1440,y)
        scale.operation='MULTIPLY'
        scale.inputs[1].default_value=freq
        link(coord,scale.inputs[0])
        n=build('TexNoise',name,-1210,y)
        n.inputs['Scale'].default_value=1.
        n.inputs['Detail'].default_value=octaves
        n.inputs['Roughness'].default_value=.61
        link(scale.outputs[0],n.inputs['Vector'])
        return n.outputs['Fac']
    dust=grain('碳基颗粒',(4180.,4180.,4180.),2.65,590)
    fine=grain('周向加工纹',(5790.,46.,46.),1.9,215)
    clump=grain('低频斑驳',(376.,376.,376.),3.1,-170)
    def mix(a,z,t,name,x):
        m=build('MixRGB',name,x,374)
        m.inputs[0].default_value=t
        link(a,m.inputs[1])
        link(z,m.inputs[2])
        return m.outputs[0]
    height=mix(dust,fine,.34,'周向纤维',-980)
    level=mix(height,clump,.18,'石墨表面',-757)
    paint=build('MixRGB','石墨明度',-271,567)
    paint.blend_type='MULTIPLY'
    paint.inputs[0].default_value=1.
    paint.inputs[1].default_value=bs.inputs['Base Color'].default_value[:]
    link(mapped(level,'切面明暗',.13,1.75,-510,605),paint.inputs[2])
    link(paint.outputs[0],bs.inputs['Base Color'])
    link(mapped(level,'粗糙度',.638,.414,-505,226),bs.inputs['Roughness'])
    bump=build('Bump','微观磨痕',-246,-118)
    bump.inputs['Strength'].default_value=.35
    bump.inputs['Distance'].default_value=.000082
    link(height,bump.inputs['Height'])
    link(bump.outputs[0],bs.inputs['Normal'])
    # 极窄的暖白掠射条只扫过孔口，展示 0.1 mm 翻边，不改变原机位或景深。
    from mathutils import Vector
    line=b.data.lights.new('Rotor • grazing strip','AREA')
    line.shape='RECTANGLE'
    line.size=.214
    line.size_y=.025
    line.color=(1.,.941,.854)
    line.energy=2.23
    strip=b.data.objects.new(line.name,line)
    s.objects['Horizon • roof'].users_collection[0].objects.link(strip)
    strip.location=(-.405,1.834,.538)
    strip.rotation_euler=(Vector((-.749,1.779,.476))-strip.location).to_track_quat('-Z','Y').to_euler()
    strip.hide_set(True)


def brake_studio():
    # 只保留盘、轴、卡钳、静止盘罩和三台原生摄影机。盘罩与卡钳通过集合复选框控制视口与成图。
    o=s.objects
    root_obj=o['MCL40']
    root_obj['Steer']=0.
    root_obj['Roll']=0.
    root_obj.update_tag()
    b.context.view_layer.update()
    king=o['KingFL']
    king.animation_data_clear()
    for prop in list(root_obj.keys()):
        if prop not in ('Roll','Author','Credit','Units'):
            del root_obj[prop]
    labels=['00  •  轮轴控制   /   Roll','10  •  碳碳制动盘   /   Rotor','11  •  轮毂   /   Hub',
            '12  •  卡钳与轴承   /   Caliper','13  •  静止盘罩   /   Shield',
            '90  •  影棚   /   Stage','91  •  摄影机   /   Cameras']
    old=list(b.data.collections)
    coll=[b.data.collections.new(label) for label in labels]
    for c in coll:
        s.collection.children.link(c)
    keep={root_obj:0,king:0,o['CamberFL']:0,o['SpinFL']:0}
    for x in o['SpinFL'].children:
        if x.type=='MESH':
            keep[x]=1 if x.name.startswith('Rotor • ') else 2
    # 允许罩板和卡钳继续细分，以安装位置和零件名称分类，不限定固定件总数。
    def stationary(x,section=3):
        if x.name.startswith('Shroud • disc '):
            section=4
        elif x.name.startswith('Shroud • ') and section!=4:
            return
        if x.type in ('EMPTY','MESH'):
            keep[x]=section
            for sub in x.children:
                stationary(sub,section)
    for x in o['CamberFL'].children:
        if x!=o['SpinFL']:
            stationary(x)
    for x in list(o):
        if x.type=='CAMERA' and x.name in ('Rotor','Shield','Brake'):
            keep[x]=6
        if x.type=='LIGHT' and x.name.startswith(('Horizon','Contour','Silk','Sill','Tail • kicker',
                                               'Tail • rim','Nose •','Front right','Floor •',
                                               'Papaya','Fill •','Rim •','Front rig •')):
            keep[x]=5
        if x.type=='MESH' and not x.parent:
            keep[x]=5
    for x,i in keep.items():
        coll[i].objects.link(x)
        if i<=4:
            x.hide_render=False
    s.camera=o['Rotor']
    b.data.batch_remove(ids=[x for x in list(o) if x not in keep])
    b.data.batch_remove(ids=old)
    s.name='MCL40    /    FL    •    Carbon brake'
    s.unit_settings.length_unit='MILLIMETERS'
    s['MCL40_BrakeDetail']=True
    s['CaliperCollection']=coll[3].name
    s['ShieldCollection']=coll[4].name
    s['CameraPreset']='Rotor'
    b.context.view_layer.update()
    for x in list(s.objects):
        x.select_set(False)
    root_obj.select_set(True)
    b.context.view_layer.objects.active=root_obj
    for sc in b.data.screens:
        for ar in sc.areas:
            if ar.type=='VIEW_3D':
                view=ar.spaces.active
                view.overlay.show_overlays=False
                view.shading.type='SOLID'
                view.shading.color_type='MATERIAL'
                view.shading.show_cavity=True
                view.clip_start=.0005
                view.clip_end=40.
                view.region_3d.view_location=o['SpinFL'].matrix_world.translation
                view.region_3d.view_distance=.657
                view.region_3d.view_rotation=o['Shield'].rotation_euler.to_quaternion()
                view.region_3d.view_perspective='PERSP'
            if ar.type=='PROPERTIES':
                ar.spaces.active.context='OBJECT'
    note=b.data.texts.get('00 • MCL40 使用说明') or b.data.texts.new('00 • MCL40 使用说明')
    note.name='00 • 左前碳盘检视说明'
    note.clear()
    note.write("""MCL40   /   左前制动总成　2026-12-27 · Codex
根节点 MCL40 的 Roll 为车轮转角，单位为度。盘和轴随 SpinFL 旋转。
打开右上角集合 12 的勾选框以显示卡钳，勾选 13 显示盘罩。二者跟随 CamberFL，不随轮转。
默认摄影机 Rotor 为 66 mm 微距，按 F12 直接成像。另有 Brake 和 Shield 两台摄影机。
五排共 860 条径向通道。每孔内壁为 48 边，孔轴半径 1.381 mm，内外口圆角 0.07、0.10 mm。
盘径、孔位、通风排列和细部为造型设定。摄影副本不作为工程测量依据。作者与许可见 Credits。
""")
    for text in b.data.texts:
        text.use_fake_user=True
    b.data.orphans_purge(do_recursive=True)
    print('BRAKE',len(s.objects),'objects',len(b.data.meshes),'meshes',len(b.data.images),'images',flush=True)


def choose_brake_camera(name,width):
    assert name in ('Rotor','Brake','Shield')
    layer=b.context.view_layer.layer_collection
    layer.children[s['CaliperCollection']].exclude=name=='Rotor'
    layer.children[s['ShieldCollection']].exclude=name!='Shield'
    s['CameraPreset']=name
    s.objects['Rotor • grazing strip'].hide_render=name!='Rotor'
    for obj in s.objects:
        if obj.name.startswith('Front rig •'):
            obj.hide_render=name!='Shield'
    s.objects['Sweep • slate'].hide_render=name=='Shield'
    s.camera=s.objects[name]
    s.render.resolution_x=int(width)
    s.render.resolution_y=round(int(width)/s.camera['ratio'])
    b.context.view_layer.update()


def save_brake_detail(path):
    # 另存的文件固定为便携 CPU 设置。当前批量拍摄仍由外部命令选择采样和设备。
    target=(root/path).resolve()
    assert target!=Path(b.data.filepath).resolve()
    target.parent.mkdir(parents=True,exist_ok=True)
    choose_brake_camera('Rotor',3840)
    b.context.preferences.filepaths.save_version=0
    s.render.filepath='//renders/plates/Rotor.png'
    b.ops.file.pack_all()
    for im in b.data.images:
        if im.source=='FILE' and im.users:
            assert im.packed_file,im.name
            # 双斜线在 Windows Path 中会被当作 UNC 路径，须按 Blender 相对路径拆出文件名。
            im.filepath_raw='//textures/'+b.path.basename(im.filepath)
    attrs=((s.cycles,'device','CPU'),(s.cycles,'samples',96),
           (s.cycles,'adaptive_threshold',.009),(s.cycles,'denoiser','OPENIMAGEDENOISE'),
           (s.cycles,'denoising_use_gpu',False),(s.cycles,'preview_denoising_use_gpu',False),
           (s.render,'use_border',False),(s.render,'use_crop_to_border',False),
           (s.render,'use_persistent_data',False))
    saved=[(o,k,getattr(o,k)) for o,k,v in attrs]
    for o,k,v in attrs:
        setattr(o,k,v)
    b.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False)
    for o,k,v in saved:
        setattr(o,k,v)


# 主动翼四组对照。镜头位置按项目 glTF 坐标，以米为单位。
wing_lenses=[
    ["AeroFront",[-0.143,0.585,-3.43],[-0.368,0.234,-2.405],63,17],
    ["AeroFrontLink",[-0.402,0.287,-2.652],[-0.068,0.259,-2.519],41,24],
    ["AeroRear",[-1.089,1.462,3.37],[-0.01,0.817,2.125],45,16],
    ["AeroRearLink",[-0.451,1.059,2.141],[0,0.878,2.039],47,20]
]


def place_aero_lens(cam,eye,aim,mm,opening):
    from mathutils import Vector
    pos=Vector((eye[0],-eye[2],eye[1]))
    target=Vector((aim[0],-aim[2],aim[1]))
    cam.location=pos
    cam.rotation_euler=(target-pos).to_track_quat('-Z','Y').to_euler()
    cam['ratio']=16/9
    cam.data.sensor_width=36.
    cam.data.lens=mm
    cam.data.clip_start=.008
    cam.data.clip_end=420.
    cam.data.dof.use_dof=True
    cam.data.dof.focus_object=None
    cam.data.dof.focus_distance=(target-pos).length
    cam.data.dof.aperture_fstop=opening
    cam.data.dof.aperture_blades=8
    b.context.view_layer.update()


def wing_timing(car):
    # 每个视角 500 帧。100 fps 慢放时，一帧对应展厅动作的 1 毫秒。
    # 三次贝塞尔的手柄都水平，横坐标在每段的 1/3 与 2/3。
    assert not car.animation_data or not car.animation_data.action
    poses=[(i*500+f,v) for i in range(4)
           for f,v in ((1,0.),(36,0.),(226,1.),(266,1.),(456,0.),(500,0.))]
    for f,value in poses:
        car['Aero']=value
        car.keyframe_insert(data_path='["Aero"]',frame=f,group='Front and rear • 190 ms')
    anim=car.animation_data
    anim.action.name='Aero • 10x slow'
    bag=anim.action.layers[0].strips[0].channelbag(anim.action_slot)
    curve,=bag.fcurves
    assert len(curve.keyframe_points)==len(poses)
    for i,(pt,(f,value)) in enumerate(zip(curve.keyframe_points,poses)):
        pt.interpolation='BEZIER'
        pt.handle_left_type=pt.handle_right_type='FREE'
        prev=poses[i-1][0] if i else f-1
        post=poses[i+1][0] if i<len(poses)-1 else f+1
        pt.handle_left=(f-(f-prev)/3,value)
        pt.handle_right=(f+(post-f)/3,value)
    curve.update()
    errors=[]
    for step in range(4):
        for ms in range(191):
            t=ms/190
            value=t*t*(3-2*t)
            errors.append(abs(curve.evaluate(500*step+36+ms)-value))
            errors.append(abs(curve.evaluate(500*step+266+ms)-(1.-value)))
    print('WING RATE',len(errors),'samples',max(errors),flush=True)
    assert max(errors)<.000003


def save_aero_study(path):
    # 使用整车副本与原灯阵。四台定焦相机各观察同一段开合，前后场景没有切换可见性。
    target=(root/path).resolve()
    assert target!=Path(b.data.filepath).resolve()
    assert not s.timeline_markers and not s.get('MCL40_Aero')
    car=s.objects['MCL40']
    for name in ('FrontFlapL','FrontFlapR','RearFlap'):
        driver=s.objects[name].animation_data.drivers.find('rotation_axis_angle',index=0)
        assert driver and not driver.keyframe_points and driver.driver.is_simple_expression
    for key in ('Steer','Aero','Roll','Brake','Throttle','Upshift','Downshift','Clutch','Service','PitLift'):
        car[key]=0.
    car.update_tag()
    s.render.resolution_x=3840
    s.render.resolution_y=2160
    s.render.resolution_percentage=100
    s.render.fps=100
    s.render.fps_base=1.
    s.frame_start=1
    s.frame_end=2000
    s.render.use_motion_blur=False
    s.render.use_border=s.render.use_crop_to_border=False
    s.render.use_persistent_data=False
    s.cycles.device='CPU'
    s.cycles.samples=128
    s.cycles.adaptive_min_samples=12
    s.cycles.adaptive_threshold=.0085
    s.cycles.denoiser='OPENIMAGEDENOISE'
    s.cycles.denoising_use_gpu=False
    s.cycles.preview_denoising_use_gpu=False
    s.cycles.denoising_quality='HIGH'
    s.cycles.denoising_prefilter='ACCURATE'
    s.sync_mode='FRAME_DROP'
    s.render.filepath='//renders/comparison/Aero-'
    cameras=s.objects['FrontActuator'].users_collection[0]
    photos={}
    wing_timing(car)
    for i,(key,eye,aim,mm,aperture) in enumerate(wing_lenses):
        cam=b.data.objects.new(key,b.data.cameras.new(key))
        cameras.objects.link(cam)
        place_aero_lens(cam,eye,aim,mm,aperture)
        start=1+500*i
        s.timeline_markers.new(key,frame=start).camera=cam
        for dx,description in ((35,'Deploy'),(225,'STR'),(265,'Retract'),(455,'COR')):
            s.timeline_markers.new(f'{i+1} • {description}',frame=start+dx)
        photos[key+'Corner']=[key,start]
        photos[key+'Straight']=[key,start+225]
    s['MCL40_Aero']=json.dumps(photos)
    s['Demo_ms']=190
    s.camera=s.objects[wing_lenses[0][0]]
    s.frame_set(1)
    for ob in s.objects:
        if ob.select_get():ob.select_set(False)
    car.select_set(True)
    b.context.view_layer.objects.active=car
    for screen in b.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                a=area.spaces.active
                a.overlay.show_overlays=False
                a.clip_start=.005
                a.region_3d.view_perspective='CAMERA'
                a.shading.color_type='TEXTURE'
                a.shading.light='FLAT'
    guide=b.data.texts.new('00 • 主动翼慢放')
    guide.write('2026-12-27 · Codex · MCL40 / 1\n'
                '时间轴为展厅设定的十倍慢放，1 帧对应控制时间 1 毫秒，显示为 100 帧每秒。\n'
                '四个机位从第 1、501、1001、1501 帧起，分别为前翼、前推杆、后翼与后推杆。\n'
                '每段先静止 35 帧，用 190 帧切至直道，保持 40 帧，再用 190 帧收回。\n'
                '在第二个机位看前推杆伸长，在第四个机位看后推杆收短。两侧位置共用 Aero 控制。\n'
                '选择根对象 MCL40 编辑曲线。手动控制请在副本中取消该动作。\n'
                '行程与镜头为演示设定。原始模型和改编署名见 Credits。\n')
    b.context.view_layer.update()
    assert not b.data.libraries and 'Credits' in b.data.texts
    assert all(im.packed_file for im in b.data.images if im.source=='FILE' and im.users)
    b.context.preferences.filepaths.save_version=0
    b.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False)
    print('AERO STUDY',target,photos,flush=True)


def wing_still(name,w):
    shot,frame=json.loads(s['MCL40_Aero'])[name]
    s.frame_set(frame)
    b.context.view_layer.update()
    assert s.camera==s.objects[shot] and s.objects['MCL40']['Aero']==float(name.endswith('Straight'))
    s.render.resolution_x=w
    s.render.resolution_y=round(w*9/16)
    s.cycles.adaptive_min_samples=min(12,s.cycles.samples)
    s.render.filepath=str(dest/(name+'.png'))
    started=time.monotonic()
    b.ops.render.render(write_still=True)
    print('FINISHED',name,frame,w,s.render.resolution_y,s.cycles.device,s.cycles.samples,
          round(time.monotonic()-started,2),flush=True)


def save_section(path):
    # 由左前轮原生微距工程建立可编辑的剖视动画，保留盘体、轴承与车轴原点。
    assert s.get('MCL40_BrakeDetail') and not s.get('MCL40_Section')
    from mathutils import Vector
    import math
    import bmesh

    o=s.objects
    view=b.context.view_layer
    for l in view.layer_collection.children:l.exclude=False
    o['Sweep • slate'].hide_render=True
    o['Rotor • grazing strip'].hide_render=True
    view.update()
    base=o['CamberFL'].matrix_world
    at=base@Vector((.036,0,0))
    def point(x,p):
        x.rotation_euler=(Vector(p)-x.location).to_track_quat('-Z','Y').to_euler()
    def light(name,xyz,power,size,minor,color,target=(0,0,0)):
        a=b.data.lights.new(name,'AREA')
        a.energy=power
        a.color=color
        a.shape='RECTANGLE'
        a.size=size
        a.size_y=minor
        z=b.data.objects.new(name,a)
        o['Rotor • grazing strip'].users_collection[0].objects.link(z)
        z.location=at+Vector(xyz)
        point(z,at+Vector(target))
        return z
    cam=o['Shield'].copy()
    cam.data=cam.data.copy()
    cam.name='Exploded • FL'
    cam.data.name=cam.name
    cam['ratio']=16/9
    o['Shield'].users_collection[0].objects.link(cam)
    s.camera=cam
    cam.data.clip_start=.012
    cam.data.clip_end=30.
    cam.data.sensor_fit='HORIZONTAL'
    cam.data.sensor_width=36
    def place(yaw,pitch,distance,lens=76,offset=(0,0,0),shift_y=0):
        a,h=map(math.radians,(yaw,pitch))
        v=Vector((-math.cos(a)*math.cos(h),math.sin(a)*math.cos(h),math.sin(h)))
        aim=at+Vector(offset)
        cam.location=aim+distance*v
        point(cam,aim)
        cam.data.lens=lens
        cam.data.dof.use_dof=True
        cam.data.dof.aperture_fstop=12
        cam.data.dof.focus_object=None
        cam.data.dof.focus_distance=distance-.036
        cam.data.shift_x=0
        cam.data.shift_y=shift_y
        view.update()
    def studio():
        for x in list(o):
            if x.type=='LIGHT':x.hide_render=True
        light('North • silk',(-.31,.12,.61),11.,.55,.32,(1.,.95,.9))
        light('West • edge',(-.13,-.41,.11),6.8,.72,.065,(.63,.80,1.))
        light('North • line',(.29,.22,.36),5.1,.54,.071,(.86,.94,1.))
        light('South • orange',(0,-.26,-.31),1.9,.69,.047,(1.,.27,.045))
        light('Floor • panel',(.18,.52,-.21),8.,.43,.36,(.85,.88,.97))
        light('Card • soft',(-.61,-.04,-.19),2.5,.21,.39,(.78,.85,1.))
        light('Rim • foil',(.49,-.21,-.04),5.5,.34,.24,(1.,.94,.91))
        light('West • lift',(-.28,.49,-.23),1.8,.20,.32,(1.,.83,.72))
        view.update()
    def backdrop():
        # 渐变只对摄影机可见，金属反射由棚灯和原世界照明产生。
        nt=s.world.node_tree
        nodes=nt.nodes
        ln=nt.links.new
        src=nodes.new('ShaderNodeTexCoord')
        src.name='Camera • Coordinates'
        src.location=(-850,-430)
        xy=nodes.new('ShaderNodeVectorMath')
        xy.operation='MULTIPLY'
        xy.inputs[1].default_value=(1.,.5625,0.)
        xy.location=(-635,-430)
        ln(src.outputs['Window'],xy.inputs[0])
        dist=nodes.new('ShaderNodeVectorMath')
        dist.operation='DISTANCE'
        dist.inputs[1].default_value=(.43,.29,0.)
        dist.location=(-420,-430)
        ln(xy.outputs['Vector'],dist.inputs[0])
        ramp=nodes.new('ShaderNodeValToRGB')
        ramp.name='Camera • Backdrop'
        ramp.location=(-190,-460)
        ramp.color_ramp.interpolation='EASE'
        ramp.color_ramp.elements[0].color=(.034,.048,.070,1.)
        ramp.color_ramp.elements[1].color=(.0032,.0047,.0085,1.)
        ramp.color_ramp.elements[1].position=.535
        ln(dist.outputs['Value'],ramp.inputs[0])
        ln(ramp.outputs['Color'],nodes['Background.001'].inputs['Color'])

    studio()
    backdrop()

    light('East • accent',(-.63,-.16,-.38),3.,.36,.09,(.72,.84,1.))
    light('Lower • return',(.19,.28,-.58),1.0,.33,.18,(.93,.96,1.))
    light('Blade • flare',(-.53,-.36,.23),1.78,.46,.056,(.98,.98,1.),(-.28,-.14,-.018))
    light('Floor • ribbon',(-.19,-.21,-.40),0.55,.62,.055,(.65,.84,1.),(.10,.085,-.23))
    light('Inlet • line',(.48,.18,-.31),1.0,.055,.26,(.81,.89,1.),(.32,.084,-.18))
    light('Street • amber',(-.284,.046,-.47),.43,.13,.035,(1.,.24,.026),(-.27,.092,-.235))

    # 仅在独立教学工程上切开环形盘罩。沿现有径向边分片，保留原顶点与每一圈 UV。
    edge=b.data.materials.new('Section • papaya')
    if edge.node_tree is None:edge.use_nodes=True
    edge.diffuse_color=(1.,.19,.023,1.)
    bs=edge.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(.94,.16,.009,1.)
    bs.inputs['Metallic'].default_value=.26
    bs.inputs['Roughness'].default_value=.31
    def split_curve(obj):
        mesh=obj.data
        rows=len(mesh.vertices)//120
        assert rows in (6,31)
        stem=obj.name
        pieces=[]
        for index in (0,1):
            part=obj.copy()
            part.data=mesh.copy()
            part.name=stem+(' • A' if index==0 else ' • B')
            part.data.name=part.name
            obj.users_collection[0].objects.link(part)
            part.data.materials.append(edge)
            bm=bmesh.new()
            bm.from_mesh(mesh)
            bm.verts.ensure_lookup_table()
            cap=[bm.verts[i*120+59] for i in range(rows)]
            drop=[v for v in bm.verts if (v.index%120-59)*(1 if index==0 else -1)>0]
            bmesh.ops.delete(bm,geom=drop,context='VERTS')
            polygons=[[j,j+1,28-j,29-j]for j in range(14)] if rows==31 else [list(range(rows))]
            for poly in polygons:
                border=[cap[i]for i in poly]
                face=bm.faces.new(border[::-1] if index else border)
                face.material_index=len(part.data.materials)-1
                face.smooth=False
            bm.normal_update()
            bm.to_mesh(part.data)
            bm.free()
            part.data.update()
            pieces.append(part)
        assert sum(len(x.data.polygons) for x in pieces)==len(mesh.polygons)+(28 if rows==31 else 2)
        b.data.objects.remove(obj,do_unlink=True)
        return pieces
    for name in ('jacket FL','lip FL','lip FL.001'):
        split_curve(o['Shroud • disc '+name])
    view.update()

    # 黑色导流罩沿双窗间的实心段剖开。剖切后的环口另着色，原生面不换材质。
    def split_duct(obj):
        plane=.039
        xs=[p.co.x for p in obj.data.vertices]
        if max(xs)<plane or min(xs)>plane:
            obj['duct_side']='Inner' if min(xs)>plane else 'Outer'
            return
        for sign,label in ((1,'Inner'),(-1,'Outer')):
            part=obj.copy()
            part.data=obj.data.copy()
            part.name=obj.name+' • '+label
            part.data.name=part.name
            obj.users_collection[0].objects.link(part)
            part['duct_side']=label
            part.data.materials.append(edge)
            bm=bmesh.new()
            bm.from_mesh(obj.data)
            bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                plane_co=Vector((plane,0.,0.)),plane_no=Vector((1.,0.,0.)),dist=1.e-8,
                clear_inner=sign==1,clear_outer=sign==-1)
            cut=[e for e in bm.edges if e.is_boundary and all(abs(v.co.x-plane)<1.e-6 for v in e.verts)]
            caps=bmesh.ops.holes_fill(bm,edges=cut,sides=0)['faces']
            for cap in caps:
                cap.material_index=len(part.data.materials)-1
                cap.smooth=False
            bm.normal_update()
            unfilled=[e for e in cut if e.is_boundary]
            assert caps and not unfilled,part.name
            bm.to_mesh(part.data)
            bm.free()
            part.data.update()
        b.data.objects.remove(obj,do_unlink=True)
    for obj in [v for v in o if v.name.startswith(('Shroud • disc caliper ','Shroud • disc hatch seam '))]:
        split_duct(obj)
    view.update()

    def assembly(name):
        if name.startswith(('Caliper • ','Upright • line ')):return 'Caliper'
        if not name.startswith('Shroud • disc '):return ''
        kind=name[14:]
        if kind.startswith(('caliper ','hatch ')):return o[name]['duct_side']
        if kind in ('ferrule mount FL.002','ferrule mount FL.003'):return 'B'
        if kind.startswith(('jacket','lip ')):return name[-1]
        if kind.startswith(('feed ','braid ','band ','ferrule ')):return 'A'
        if kind.startswith(('hem ','rolled edge ')):return 'B' if '.001' in name else 'A'
        assert kind.startswith(('stay ','socket ','washer ','outer drive ')),kind
        return 'A' if kind.endswith((' FL',' FL.001')) else 'B'
    def outward(theta):
        return Vector((0,-math.sin(theta),math.cos(theta)))
    clusters={}
    for thing in list(o):
        label=assembly(thing.name)
        if not label:continue
        if label not in clusters:
            handle=b.data.objects.new('Cut • '+label,None)
            thing.users_collection[0].objects.link(handle)
            handle.empty_display_type='PLAIN_AXES'
            handle.empty_display_size=.045
            handle.parent=o['CamberFL']
            clusters[label]=handle
        assert thing.parent==o['CamberFL']
        thing.parent=clusters[label]
    view.update()

    car=o['MCL40']
    def lift(start,finish,frame):
        t=min(1.,max(0.,(frame-start)/(finish-start)))
        return t*t*t*(10+t*(6*t-15))
    def move(frame):
        # 先沿弧面半径移出两片，再横向展开。下罩沿轴向避开耳片与油管后才允许下降。
        t=min(frame,360-frame)
        lift_outer=lift(36,68,t)
        split_outer=lift(68,99,t)
        split_black=lift(99,124,t)
        lower=lift(124,139,t)
        caliper=lift(139,157,t)
        clusters['A'].location=outward(-.704)*(.130*lift_outer)+Vector((.330*split_outer,0,0))
        clusters['B'].location=outward(1.89)*(.130*lift_outer)+Vector((-.345*split_outer,0,0))
        clusters['Inner'].location=(.310*split_black,-.007*lower,-.110*lower)
        clusters['Outer'].location=(-.269*split_black,-.007*lower,-.110*lower)
        clusters['Caliper'].location=outward(-2.53)*(.140*caliper)
        # 一圈恰好回到装配姿态。展开时降低转速，便于观察五排孔口。
        theta=math.tau*frame/360
        wave=math.sin(theta)
        amount=.5-.5*math.cos(theta)
        car['Roll']=frame+.70*wave*180/math.pi
        car.update_tag()
        yaw=35+amount*(24-11*wave)
        pitch=-8+amount*(22-6.*wave)
        wide=lift(21,78,t)
        drift=lift(53,150,t)
        distance=1.698+1.010*wide+.125*drift
        place(yaw,pitch,distance,76,(-.008*drift,.009*drift,-.024*drift))
        cam.data.dof.aperture_fstop=12.+9.*wide
        view.update()

    def close_lens(angle=-59,tilt=-21):
        import numpy as np
        cal=clusters['Caliper']
        pts=[x.matrix_world@v.co for x in cal.children for v in x.data.vertices]
        center=sum(pts,Vector())/len(pts)
        place(angle,tilt,1.055,78,center-at)
        inv=cam.matrix_world.inverted()
        p=np.array([tuple(inv@q)for q in pts])
        xy=-p[:,:2]/p[:,2,None]
        radius=np.ptp(xy,axis=0)
        fac=min(.77/radius[0],(.74*9/16)/radius[1])
        off=(xy.max(axis=0)+xy.min(axis=0))*.5*fac
        cam.data.lens=36*fac
        cam.data.shift_x=off[0]
        cam.data.shift_y=off[1]
        cam.data.dof.focus_distance=-np.percentile(p[:,2],60)
        cam.data.dof.aperture_fstop=25.
        print('Caliper',angle,tilt,cam.data.lens,off.tolist(),flush=True)
        view.update()

    # 四张插图与动画共用同一组零件。卡钳特写从相反方向观察。
    main=cam.name
    move(180)
    for lens,yaw,pitch in (('Pads • outboard',-62,-9),('Pads • return',113,34)):
        close_lens(yaw,pitch)
        other=cam.copy()
        other.data=cam.data.copy()
        other.name=other.data.name=lens
        cam.users_collection[0].objects.link(other)
    s.frame_start=1
    s.frame_end=360
    s.render.fps=30
    s.render.fps_base=1
    s.render.resolution_x=3840
    s.render.resolution_y=2160
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.render.image_settings.color_depth='8'
    s.render.film_transparent=False
    s.render.use_motion_blur=True
    s.render.motion_blur_shutter=.32
    s.render.use_sequencer=False
    s.render.use_compositing=False
    s.render.filepath='//renders/brake/frames/'
    s.render.use_border=False
    s.render.use_crop_to_border=False
    s.render.use_persistent_data=False
    s.render.dither_intensity=1.
    s.cycles.samples=96
    s.cycles.adaptive_threshold=.009
    s.cycles.adaptive_min_samples=10
    s.cycles.use_denoising=True
    s.cycles.denoiser='OPENIMAGEDENOISE'
    s.cycles.device='CPU'
    s.cycles.denoising_use_gpu=False
    s.cycles.preview_denoising_use_gpu=False
    s.cycles.denoising_quality='HIGH'
    s.cycles.denoising_prefilter='ACCURATE'
    s.name='MCL40    /    FL   •   Section'
    s.timeline_markers.clear()
    for f,name in [(1,'01   前制动总成'),(37,'02   盘罩剖开'),(100,'03   卡钳导流罩'),(140,'04   钳体与摩擦片'),(158,'05   展开'),(204,'06   复位'),(325,'07   转动')]:
        s.timeline_markers.new(name,frame=f)
    s['MCL40_Section']=main
    s['SectionPlates']=json.dumps({'Closed':[main,1],'Open':[main,181],
        'PadFace':['Pads • outboard',181],'PadFeed':['Pads • return',181]},ensure_ascii=False)
    s['CameraPreset']=main
    s['SectionNote']='Cutaway view for illustration. Splits and travel are not service procedures.'
    # 逐帧设置四个罩件和卡钳。首尾各多一帧，供跨越循环边界的快门求值。
    old=set(b.data.actions)
    for i in range(-1,362):
        move(i)
        for x in clusters.values():
            x.keyframe_insert(data_path='location',frame=i+1)
        for key in ('location','rotation_euler'):
            cam.keyframe_insert(data_path=key,frame=i+1)
        for key in ('focus_distance','aperture_fstop'):
            cam.data.dof.keyframe_insert(data_path=key,frame=i+1)
        car.keyframe_insert(data_path='["Roll"]',frame=i+1)
    for action in set(b.data.actions)-old:
        for layer in action.layers:
            for strip in layer.strips:
                for bank in strip.channelbags:
                    for curve in bank.fcurves:
                        for pt in curve.keyframe_points:pt.interpolation='LINEAR'
                        curve.update()
    s.frame_set(181)
    s.camera=cam
    view.update()
    for screen in b.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                viewport=area.spaces.active
                viewport.camera=cam
                viewport.region_3d.view_perspective='CAMERA'
                viewport.region_3d.view_camera_zoom=10.
            elif area.type=='PROPERTIES':
                area.spaces.active.context='OBJECT'
    for x in list(o):x.select_set(False)
    car.select_set(True)
    view.objects.active=car
    note=b.data.texts['00 • 左前碳盘检视说明']
    note.name='00 • 左前轮剖视与动画'
    note.clear()
    note.write('MCL40　/　左前轮制动剖视　2026-12-27 · Codex\n'
               '按空格播放。1 至 360 帧，30 fps。第 181 帧查看展开姿态。橙色为观察剖面。\n'
               '剖切、衬套、油路和开孔为造型设定。分解动作仅演示装配关系。\n'
               '五个 Cut 空物体分别驱动两组盘罩、两组钳罩与带管钳体。\n'
               'Roll 绕车轴旋转一周，盘体与轮毂一起转，卡钳及两罩不随轴转动。\n'
               '可切换 Pads 摄影机，在第 181 帧查看摩擦片与管座。原作及改作许可见 Credits。')
    target=(root/path).resolve()
    assert target!=Path(b.data.filepath).resolve()
    target.parent.mkdir(parents=True,exist_ok=True)
    b.context.preferences.filepaths.save_version=0
    b.data.orphans_purge(do_recursive=True)
    assert all(x.packed_file for x in b.data.images if x.source=='FILE' and x.users)
    b.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False)
    print('CUTAWAY',target,len(o),{k:len(v.children)for k,v in clusters.items()},flush=True)


def section_frames(entries):
    # 摄影图用单帧静止快门。动画的序列文件以 Blender 帧号减一命名。
    plates=json.loads(s['SectionPlates'])
    w=int(os.getenv('SECTION_WIDTH','3840'))
    s.render.resolution_x=w
    s.render.resolution_y=round(w*9/16)
    s.cycles.adaptive_min_samples=min(10,s.cycles.samples)
    resume=os.getenv('RESUME')=='1'
    def capture(frame,name,view,blur):
        target=dest/(name+'.png')
        if resume and target.is_file():return
        s.camera=s.objects[view]
        s.frame_set(frame)
        s.render.use_motion_blur=blur
        b.context.view_layer.update()
        scratch=target.with_name('part-'+target.name)
        s.render.filepath=str(scratch)
        started=time.monotonic()
        b.ops.render.render(write_still=True)
        os.replace(scratch,target)
        print('SECTION',frame,target.name,view,w,s.render.resolution_y,s.cycles.device,
              s.cycles.samples,round(time.monotonic()-started,2),flush=True)
    for name in entries:
        if name in plates:
            view,frame=plates[name]
            capture(frame,name,view,False)
        else:
            left,_,right=name.partition('-')
            start=int(left)
            end=int(right or left)
            assert 1<=start<=end<=360
            for frame in range(start,end+1):
                capture(frame,f'{frame-1:04d}',s['MCL40_Section'],True)


entries=sys.argv[sys.argv.index('--')+1:]
if os.getenv('SECTION_BLEND'):
    save_section(os.environ['SECTION_BLEND'])
if s.get('MCL40_Section'):
    section_frames(entries)
    entries=[]
if os.getenv('WING_BLEND'):
    save_aero_study(os.environ['WING_BLEND'])
if s.get('MCL40_Aero'):
    for entry in entries:
        name,w=entry.split(':')
        wing_still(name,int(w))
    entries=[]
if not s.get('MCL40_Section') and (os.getenv('ROTOR_MACRO')=='1' or os.getenv('BRAKE_BLEND') or s.get('MCL40_BrakeDetail')):
    if not s.get('MCL40_BrakeDetail'):
        brake_studio()
        rotor_galleries()
        rotor_graphite()
    if os.getenv('BRAKE_BLEND'):
        save_brake_detail(os.environ['BRAKE_BLEND'])
    s.objects['MCL40']['Roll']=float(os.getenv('ROLL','0'))
    s.objects['MCL40'].update_tag()
    for entry in entries:
        name,w=entry.split(':')
        choose_brake_camera(name,w)
        s.render.filepath=str(dest/(os.getenv('PREFIX','')+name+'.png'))
        started=time.monotonic()
        b.ops.render.render(write_still=True)
        print('FINISHED',name,s.render.resolution_x,s.render.resolution_y,
              s.cycles.device,s.cycles.samples,round(time.monotonic()-started,2),flush=True)
    entries=[]

for entry in entries:
    name,w=entry.split(':')
    cam=s.camera=s.objects[name]
    obj=s.objects['MCL40']
    for key in ('Steer','Aero','Roll','Brake','Throttle','Upshift','Downshift','Service'):
        if key in obj:obj[key]=float(os.getenv(key.upper(),'.78' if name=='Service' and key=='Service' else '0'))
    for key in ('RPM','Rain','Clutch','PitLift'):
        if key in obj:
            default={'RPM':11140.,'Rain':.46,'Clutch':0.,'PitLift':1. if name=='PhotoRear' else 0.}[key]
            obj[key]=float(os.getenv(key.upper(),str(default)))
    wheel=set(s.objects['Rack'].children_recursive)
    off=set(s.objects['CarrierFL'].children_recursive)
    off.update(q for q in s.objects['CamberFL'].children if q.name.startswith('Shroud • disc '))
    if name in ('Shield','Rotor','RearBrake'):
        axle=s.objects[{'Shield':'CamberFL','Rotor':'SpinFL','RearBrake':'CamberRL'}[name]]
        display=set(axle.children_recursive).difference(s.objects['CarrierRL' if name=='RearBrake' else 'CarrierFL'].children_recursive)
        display={o for o in display if not o.name.startswith('Shroud • ') or o.name.startswith(('Shroud • disc ','Shroud • rear '))}
    service=name in ('PowerUnit','Headers','Cooling','UpperCooler')
    if service:
        active=set(s.objects['Powertrain'].children_recursive)
        # 进气口导流片已随外罩移开，附属的下侧支撑片也不应单独悬置。
        active.update(x for x in s.objects if x.name.startswith('Cell • monocoque'))
        if name=='Headers':
            for t in ('L','R'):active.difference_update(s.objects['Cooler'+t].children_recursive)
    for o in s.objects:
        if o.name=='Sweep • slate' and not os.getenv('LIGHT'):
            o.hide_render=name=='Underfloor'
            o.location.z=.137 if service else 0.
        if o.type=='LIGHT' and o.name.startswith('Lift •'):o.hide_render=name!='Underfloor'
        if o.type=='LIGHT' and o.name.startswith('Front rig •'):o.hide_render=name!='Shield'
        if o.type=='LIGHT' and o.name.startswith('Brake rig •'):o.hide_render=name!='RearBrake'
        if o.type=='LIGHT' and o.name.startswith('Bench •'):o.hide_render=not service
        if o.type!='MESH' or not o.parent:continue
        if service:o.hide_render=o not in active
        elif name in ('WheelBack','WheelFront','WheelFace') or os.getenv('WHEEL_ONLY'):
            o.hide_render=o not in wheel
        elif name=='Brake':
            o.hide_render=o in off
        elif name in ('Shield','Rotor','RearBrake'):
            o.hide_render=o not in display
        else:o.hide_render=False
    if name in ('RearBrake','Shield'):
        s.objects['Sweep • slate'].hide_render=True
    obj.update_tag()
    b.context.view_layer.update()
    s.render.resolution_x=int(w)
    s.render.resolution_y=round(int(w)/cam['ratio'])
    s.render.filepath=str(dest/(os.getenv('PREFIX','')+name+'.png'))
    t=time.monotonic()
    b.ops.render.render(write_still=True)
    print('FINISHED',name,s.render.resolution_x,s.render.resolution_y,s.cycles.device,s.cycles.samples,round(time.monotonic()-t,2),flush=True)
