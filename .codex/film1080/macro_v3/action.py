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
    high=0
    for f in range(-2,195):
        t=f/fps
        vel=(onboard(8,t+.01)[0]-onboard(8,t-.01)[0])*180
        j=max(0,min(17,int((vel-202.5)/2.14+.49)))
        if t<3.33:high=max(high,j)
        ix=high if t<3.33 else j
        mp.inputs['Location'].default_value[1]=(17-ix)/18
        k(mp.inputs['Location'],'default_value',f)
        rpm=10342+ix*135-(1680 if ix>=11 else 0)
        for lamp,level in enumerate(bulbs):
            level.default_value=5.76 if rpm>10071+111.4*lamp else .013
            k(level,'default_value',f)
def setcam(s,cam,f,t,tag,poses):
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
        # 车从脚架前经过。整段保持相机、焦点、快门、光圈以及地平线固定。
        loc,ref,mm=tripod()
        eye=at(*loc);target=at(*ref)
        if f==-2:
            aim(cam,f,eye,target,mm,6.3,(target-eye).length-.082,0)
            s.render.motion_blur_shutter=.268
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
    preview=quality=='locked'
    light=quality in ('light','detail','depth','locked')
    meter=quality=='meter'
    if meter:quality='rush'
    if light or meter:os.environ['W14_DEVICE']='CPU'
    b.ops.wm.read_factory_settings(use_empty=True)
    s=b.context.scene;sun=env(s,('03 ','04 ','06 ','07 ','08 ','09 ','10 ','11 ','12 ') if light else ())
    samples={'water':112,'battle':64,'onboard':62,'mirror':64,'win':72}[tag]
    cam=configure(s,quality,samples,'512' if light else 'OFF',8 if tag=='water' else 5)
    s.render.motion_blur_shutter=.455
    s.cycles.adaptive_threshold=.019 if tag=='water' else .025
    if tag=='water':
        s.cycles.transmission_bounces=7
        s.cycles.sample_clamp_indirect=12
    if tag in ['water','mirror','battle','onboard'] and quality in ['film','rush','depth']:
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
        soak(vehicles[7].rig['FR'],False);soak(vehicles[7].rig['RR'],True)
    b.context.view_layer.update()
    if not light:textures([vehicles[i].name for i in order[:(1 if tag=='onboard' else 3)]],True)
    n=round(duration[tag]*fps)
    views=[]
    for f in range(-2,n+2):
        t=f/fps
        poses={i:o.animate(f,t,routes[tag],True) for i,o in vehicles.items()}
        setcam(s,cam,f,t,tag,poses)
        views.append(table(cam))
    layer=('macro_' if preview else 'layout_' if light else '')+tag
    if tag=='water':
        assert np.max(np.ptp(np.asarray(views),axis=0))<1e-7
    output(layer,list(vehicles.values()),views)
    updater=None
    if tag=='water':
        from waterfx import Puddle
        puddle=Puddle(quality)
        updater=puddle.update
    if tag=='mirror':
        from waterfx import RainPass
        slick=RainPass(quality)
        updater=slick.update
    print('SCENE',tag,quality,len(s.objects),flush=True)
    if quality!='check':
        capture(s,layer,frames or range(n),'rush' if quality=='depth' else quality,update=updater)
if __name__=='__main__':
    tag,quality,*fs=args()
    render_action(tag,quality,[int(a) for a in fs])

