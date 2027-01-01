# 2026-12-26 Codex。正赛五个长镜头，共用赛道、光照、车轮、底盘和全局色彩设置。
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from road import *
from race import *
def panel(v):
    # 直接映射原车方向盘面板，在赛道速度改变时切换 Pursuit 的同一组转速与挡位。
    rig=v.rig
    rig['Helmet'].hide_render=True
    dash=rig['Rack'].data
    ix=next(i for i,m in enumerate(dash.materials) if m and 'LCD' in m.name)
    mat=dash.materials[ix];tree=mat.node_tree
    shader=next(x for x in tree.nodes if x.type=='BSDF_PRINCIPLED')
    uv=dash.uv_layers.active
    for poly in dash.polygons:
        if poly.material_index!=ix:continue
        for k0 in poly.loop_indices:
            loc=dash.vertices[dash.loops[k0].vertex_index].co
            uv.data[k0].uv=(.005+.99*(loc.x+.062)/.124,.0004+.0547*(loc.z+.006)/.064)
    tx=tree.nodes.new('ShaderNodeTexImage');tx.image=b.data.images.load(str(R/'Pursuit/assets/telemetry.png'))
    mp=tree.nodes.new('ShaderNodeMapping')
    tc=tree.nodes.new('ShaderNodeTexCoord')
    tree.links.new(tc.outputs['UV'],mp.inputs[0]);tree.links.new(mp.outputs[0],tx.inputs[0])
    tree.links.new(tx.outputs[0],shader.inputs['Base Color']);tree.links.new(tx.outputs[0],shader.inputs['Emission Color'])
    shader.inputs['Emission Strength'].default_value=1.39
    shader.inputs['Roughness'].default_value=.285
    # 复用 cockpit.py 中的 15 个换挡灯，按 LCD 图集的转速从左到右点亮。
    bulbs=[];hits=[0]*15
    ins=[]
    for poly in dash.polygons:
        if dash.materials[poly.material_index].name.split('.')[0] not in ('Teal','Rain','Blue'):continue
        x,y,z=poly.center
        j=round(x/.0085)+7
        if 0<=j<15 and abs(y+.017)<.0039 and abs(z-.074)<.0039 and abs(x-(j-7)*.0085)<.0035:
            ins.append((poly.index,j));hits[j]+=1
    print('SHIFT LIGHTS',hits,flush=True)
    assert min(hits)>0
    first=len(dash.materials)
    for i in range(15):
        m=b.data.materials.new('RPM strip '+str(i));m.use_nodes=True
        bs=m.node_tree.nodes.get('Principled BSDF')
        hue=(.014,.92,.37) if i<5 else (1,.021,.006) if i<10 else (.064,.226,1)
        bs.inputs['Base Color'].default_value=(*[v*.095 for v in hue],1)
        bs.inputs['Emission Color'].default_value=(*hue,1)
        bs.inputs['Roughness'].default_value=.175
        bulbs.append(bs.inputs['Emission Strength'])
        dash.materials.append(m)
    for index,j in ins:dash.polygons[index].material_index=first+j
    for f,ix,rpm in w11_readings():
        mp.inputs['Location'].default_value[1]=(17-ix)/18
        k(mp.inputs['Location'],'default_value',f)
        for lamp,level in enumerate(bulbs):
            level.default_value=5.76 if rpm>10071+111.4*lamp else .013
            k(level,'default_value',f)
def setcam(s,cam,f,t,tag,poses,detail=False):
    stamp=f
    if detail:f=splash_clock(f)
    p,q=poses[cars_for[tag][0]]
    to=lambda x:p+q@V(x)
    vib=.002*sin(.867*f)+.00144*cos(.716*f)
    roll=0.
    if tag=='onboard':
        drift=sm(t,.48,3.21)
        eye=to((-.032+.012*drift,.531,.781+vib))
        st,x=onboard(8,t)
        ray=at(st+14,x,.77)-at(st,x,.77)
        ray.normalize()
        target=eye+ray*6.7+q@V((.036+.114*drift,0,-1.37+vib*2.7))
        aim(cam,f,eye,target,14.34,14.8,.94,.23*sin(.37*f)+.71*drift)
    elif tag=='mirror':
        a=sm(t,-.15,4.2)
        eye=to((-.19-.47*a,.12,1.354-.236*a+vib*.68))
        p2,rot=poses[0]
        target=p2+rot@V((.0,-.48,.461))
        target+=q@V((.65*(1-a),-.63*a,-.245*(1-a)))
        aim(cam,f,eye,target,23.95-6.77*a,7.3,(target-eye).length-.25,-.91-1.27*a+.18*sin(.68*f))
    elif tag=='water':
        loc,near,far,mm=waterside(t)
        eye=at(*loc)
        transfer=sm(f,118,139)
        motion=1-sm(f,38,71)+sm(f,124,141)
        eye.z+=vib*motion
        a=at(*near)-eye;c=at(*far)-eye
        # 以视线夹角插值，在轮胎掠过时平稳甩向前方，避免直接插值注视点导致回头。
        ray=a.normalized().slerp(c.normalized(),transfer)
        # 广角展开时多留半个胎宽给侧箱，已经离场的前胎不能从右缘二次入画。
        settle=sm(f,106,122)*(1.-sm(f,122,132))
        if settle:ray=Quaternion((0,0,1),radians(7.9*settle))@ray
        distance=mix(a.length,c.length,sm(f,126,139))
        focus=distance-.072-.51*sm(f,126,139)
        aperture=5.14+1.41*sm(f,29,69)+1.84*sm(f,110,126)-2.74*sm(f,136,166)
        roll=-1.13*(1-sm(f,0,71))+1.41*sm(f,119,136)-1.54*sm(f,135,181)+vib*36*motion
        if detail:
            # 收一点光圈，让贴地水冠的前缘和侧壁字样一起落在清晰范围内。
            weight=sm(f,84,96)*(1.-sm(f,112,121))
            aperture+=3.32*weight
            focus-=.074*weight
        aim(cam,stamp,eye,eye+ray*distance,mm,aperture,focus,roll)
        s.render.motion_blur_shutter=spray_shutter(f)
        k(s.render,'motion_blur_shutter',stamp)
    else:
        take=trackside if tag=='battle' else chequered
        loc,ref,mm,roll=take(t)
        eye=at(*loc);target=at(*ref)
        eye.z+=vib*.83
        focus=(target-eye).length-(.33 if tag=='battle' else .12)
        aim(cam,f,eye,target,mm,4.64 if tag=='battle' else 4.37,focus,roll+vib*40)
        if tag=='win':
            s.render.motion_blur_shutter=.454-.16*sm(t,3.36,3.92)
            k(s.render,'motion_blur_shutter',f)
def render_action(tag,quality,frames):
    detail=quality in ('slowstudy','slowfilm','slowcheck')
    dense=quality=='slowfilm'
    study=quality=='slowstudy'
    if detail:
        assert tag=='water'
        quality='film' if dense else 'rush' if study else 'check'
    retake=quality=='pulse_fix'
    if retake:quality='pulse'
    preview=quality=='pulse'
    light=quality in ('light','detail','depth','pulse')
    meter=quality=='meter'
    if meter:quality='rush'
    if light or meter:os.environ['W14_DEVICE']='CPU'
    b.ops.wm.read_factory_settings(use_empty=True)
    # 运镜试片也保留原赛道森林、围网、看台和环境光，确保背景与正片一致。
    s=b.context.scene;sun=env(s,('03 ','04 ','06 ','07 ','08 ','09 ','10 ','11 ','12 ') if light and not preview else ())
    samples={'water':112,'battle':64,'onboard':62,'mirror':64,'win':72}[tag]
    cam=configure(s,quality,samples,'512' if light else 'OFF',8 if tag=='water' else 5)
    s.render.motion_blur_shutter=.455
    s.cycles.adaptive_threshold=.019 if tag=='water' else .025
    if tag=='water':
        s.cycles.transmission_bounces=7
        s.cycles.sample_clamp_indirect=12
    if tag in ['water','mirror','battle','onboard'] and quality in ['film','rush','depth','pulse']:
        s.view_layers[0].use_pass_z=True
        s.render.image_settings.media_type='MULTI_LAYER_IMAGE'
        s.render.image_settings.file_format='OPEN_EXR_MULTILAYER'
        s.render.image_settings.color_depth='16';s.render.image_settings.exr_codec='PIZ'
    if light:
        s.cycles.device='CPU';s.cycles.denoiser='OPENIMAGEDENOISE'
        s.cycles.denoising_use_gpu=False;s.cycles.samples=4;s.cycles.adaptive_min_samples=4
        s.render.resolution_percentage=35;s.render.use_motion_blur=False
        if quality in ('detail','depth'):
            # 流体小样采用全粒子和真实快门。只暂时省去远处的建筑和植被。
            s.render.resolution_percentage=50;s.render.use_motion_blur=True
            s.cycles.samples=16;s.cycles.adaptive_min_samples=8;s.cycles.texture_limit_render='1024'
    if meter:
        # 在显卡还在绘制上一组镜头时，用 CPU 核实完整背景、景深、过水反射和原始深度。
        s.cycles.device='CPU';s.cycles.denoiser='OPENIMAGEDENOISE'
        s.cycles.denoising_use_gpu=False;s.cycles.samples=48;s.cycles.adaptive_min_samples=8
        s.cycles.adaptive_threshold=.027
    if preview:
        s.render.resolution_percentage=30
        s.cycles.samples=5;s.cycles.adaptive_min_samples=3
        s.cycles.max_bounces=4;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=2
        s.cycles.transmission_bounces=4;s.render.use_motion_blur=True
        s.cycles.texture_limit_render='1024'
    if study:
        # 节奏试片仍用原始车身、积水和相机逐帧绘制，正式版替换为 2880 Hz 液面。
        s.render.resolution_percentage=50
        s.cycles.samples=16;s.cycles.adaptive_min_samples=6
        s.cycles.adaptive_threshold=.036
        if s.cycles.device=='CPU':
            # 显存繁忙时只让节奏样片在 CPU 计算，避免降噪器再次申请显存。
            s.cycles.denoiser='OPENIMAGEDENOISE'
            s.cycles.denoising_use_gpu=False
    if dense:
        s.cycles.samples=144;s.cycles.adaptive_threshold=.016
    order=cars_for[tag]
    if light and tag=='onboard':order=order[:3]
    vehicles={i:Vehicle(i) for i in order}
    if tag=='onboard':panel(vehicles[8])
    if tag=='battle':
        from skid import scrape
        scrape()
    if tag=='water':
        from waterfx import soak,contact
        contact(vehicles[7])
        soak(vehicles[7].rig['FR'],False,detail);soak(vehicles[7].rig['RR'],True,detail)
    b.context.view_layer.update()
    if not light:textures([vehicles[i].name for i in order[:(1 if tag=='onboard' else 3)]],True)
    n=round(duration[tag]*fps)+(extra_water if detail else 0)
    views=[]
    for f in range(-2,n+2):
        t=(splash_clock(f) if detail else f)/fps
        poses={i:o.animate(f,t,routes[tag],True) for i,o in vehicles.items()}
        setcam(s,cam,f,t,tag,poses,detail)
        views.append(table(cam))
    layer=('pulse_fix_' if retake else 'pulse_' if preview else 'layout_' if light else '')+tag
    if detail:
        layer='detail_water'
        if not frames:frames=range(83,172)
        assert all(83<=j<172 for j in frames)
    output(layer,list(vehicles.values()),views)
    updater=None
    if tag=='water':
        from waterfx import Puddle
        puddle=Puddle(quality,detail,dense)
        updater=puddle.update
    if tag=='mirror':
        from waterfx import RainPass
        slick=RainPass(quality)
        updater=slick.update
    print('SCENE',tag,quality,len(s.objects),flush=True)
    if quality!='check':
        capture(s,layer,frames or range(n),'rush' if quality in ('depth','pulse') else quality,update=updater)
def canopy_pass(tag):
    # 只绘制 X01 座舱罩的投影轮廓，让调色时能保留漆面细线和车身文字。
    from studio import move
    b.ops.wm.read_factory_settings(use_empty=True)
    vehicle=Vehicle(0)
    body=vehicle.rig['Body']
    mesh=body.data
    m=next(j for j,x in enumerate(mesh.materials) if x and x.name.startswith('Canopy'))
    ids=sorted({v for p in mesh.polygons if p.material_index==m for v in p.vertices})
    points=np.array([mesh.vertices[i].co[:] for i in ids])
    frames={}
    if tag=='studio':
        camera=b.data.objects.new('Lens',b.data.cameras.new('Film'))
        camera.rotation_mode='QUATERNION'
        a,z=1704,2016
    else:
        source=np.load(D/(tag+'-motion.npz'))['views'][2:-2]
        a,z=(930 if tag=='start' else 0),len(source)
    for f in range(a,z):
        if tag=='studio':
            move('unlimited',camera,f,(f-a)/(z-a),vehicle.rig)
            eye,orient,lens=camera.location,camera.rotation_quaternion,camera.data.lens
            offset,rotation=V((0,0,0)),Quaternion()
        else:
            view=source[f]
            eye,orient,lens=V(view[:3]),Quaternion(view[3:7]),view[7]
            pos,rot=vehicle.animate(f,f/fps,launch if tag=='start' else routes[tag],tag!='start')
            offset=pos+rot@body.location
            rotation=rot@body.rotation_euler.to_quaternion()
        q=orient.inverted()
        p=points@np.array((q@rotation).to_matrix()).T+np.array(q@(offset-eye))
        poly=hull(p,lens)
        if poly:frames[f]=poly
    (D/('canopy-'+tag+'.json')).write_text(json.dumps(frames,separators=(',',':')),encoding='utf8')
    print('X01',tag,'canopy',len(ids),'points',len(frames),'frames',flush=True)
if __name__=='__main__':
    tag,quality,*fs=args()
    if quality=='canopy':canopy_pass(tag)
    else:render_action(tag,quality,[int(a) for a in fs])

