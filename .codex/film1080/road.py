# 2026-12-26 Codex。复用 Pursuit 的赛道表面和运动学，按四个接地点积分行程。
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cine import *
from blocking import *
import numpy as np
from functools import lru_cache
surface=np.load(R/'Pursuit/assets/surface.npy').astype('float64')
@lru_cache(maxsize=65536)
def pos(st):
    a=st*len(surface)/3134.008;j=math.floor(a);v=a-j
    return surface[j%len(surface)]*(1-v)+surface[(j+1)%len(surface)]*v
@lru_cache(maxsize=32768)
def road(st):
    l,c,rr=map(V,pos(st))
    y=V(pos(st+1.62)[1]-pos(st-1.62)[1]).normalized()
    z=(rr-l).cross(y).normalized()
    x=y.cross(z).normalized()
    return c,Matrix((x,y,z)).transposed().to_quaternion()
def at(st,x=0,h=0):
    p,q=road(st)
    return p+q@V((x,0,h))
def env(s,hide=()):
    with b.data.libraries.load(str(R/'Circuit/ValeDourado.blend'),link=True) as (src,dst):
        dst.collections=[x for x in src.collections if x.startswith('03  •  Vale Dourado')]
        dst.worlds=[x for x in src.worlds if x.startswith('Vale /')]
    world=dst.collections[0];s.collection.children.link(world);s.world=dst.worlds[0].copy()
    s.world.node_tree.nodes.get('Background').inputs[1].default_value=1.59
    layer=b.context.view_layer.layer_collection.children[world.name]
    for c in layer.children:
        if c.name.startswith(hide):c.exclude=True
    light=b.data.lights.new('Late amber','SUN')
    light.energy=6.45;light.color=(1,.765,.503);light.angle=.024
    sun=b.data.objects.new('Sun',light);s.collection.objects.link(sun)
    sun.rotation_euler=V((-.108,-.942,-.327)).to_track_quat('-Z','Y').to_euler()
    return sun
def textures(priority=(),close=False):
    # 沥青的 UV 沿整圈展开，必须给路面、标线和看台原分辨率。
    # 根据镜头远近分配其他纹理预算，车手内衬和微表面低于主体涂装。
    high=set(priority)
    keep=set()
    for o in b.context.scene.objects:
        if o.type!='MESH' or o.name.split(' / ')[0] not in high:continue
        for m in o.data.materials:
            if m and m.node_tree:
                keep.update(a.image for a in m.node_tree.nodes if a.type=='TEX_IMAGE' and a.image)
    total=0
    for im in list(b.data.images):
        if not im.users or im.source!='FILE':continue
        w,h=im.size
        if min(w,h)<2:continue
        key=im.name.lower()
        if key.startswith('vd / '):
            limit=8192 if any(z in key for z in ('tar.webp','asphalt','signage')) else 2048
        else:
            limit=1560 if im in keep else 896
            if any(z in key for z in ('_n.','_mr.','_r.','nomex','glove','suit','webbing','strap','brake','cockpit','helmet','slick_')):
                limit=768 if im in keep else 448
            if 'sidewall.' in key:limit=1536 if im in keep else 896
            if close and im in keep:
                limit=4096 if not any(z in key for z in ('_n.','_mr.','_r.','webbing','strap')) else 2048
            if 'telemetry.png' in key:limit=9216
        scale=min(limit/max(w,h),1.)
        if scale<1:
            im.scale(max(2,round(w*scale)),max(2,round(h*scale)))
        total+=im.size[0]*im.size[1]*(16 if im.is_float else 4)
    print('MAPS',round(total/2**20),'MiB',flush=True)
def gridcam(cam,t,f,take):
    loc,target,mm,roll=take(t)
    e,l=at(*loc),at(*target)
    if take==flycam:
        a=sm(t,4.18,6.41)
        focus=mix(clamp(loc[0]-leader(t)+8,10,184),max(1.03,(at(leader(t)-21,5.1,.42)-e).length-.74),a)
        focus=mix(focus,(l-e).length-1.2,sm(t,8.61,10.6))
        ap=6.7-2.45*sm(t,4.66,6.45)+2.65*sm(t,7,9)
    else:focus=(l-e).length;ap=7.1
    aim(cam,f,e,l,mm,ap,focus,roll)
    return e,l
sides=['FL','FR','RL','RR']
class Vehicle:
    def __init__(self,i):
        self.i=i
        self.name=names[ids[i]]
        self.rig=vehicle(self.name)
        self.base=self.rig['Base'];self.base.rotation_mode='QUATERNION'
        self.wheels=[self.rig[k] for k in sides]
        self.axes=[w.location.copy() for w in self.wheels]
        self.cambers=[w.rotation_euler.copy() for w in self.wheels]
        self.radius=[w['radius'] for w in self.wheels]
        self.wheelbase=self.axes[0].y-self.axes[2].y
        self.prev=None;self.distance=[0.,0.,0.,0.]
        for w in self.wheels:w.cycles.motion_steps=3
        self.history=[]
    def animate(self,f,t,route,tail=False):
        i=self.i
        st,x=route(i,t)
        dt=1/fps
        a,ax=route(i,t-dt);c,cx=route(i,t+dt)
        p=at(st,x);q=road(st)[1]
        psi=atan2(cx-ax,c-a) if abs(c-a)>1.e-6 else 0.
        q=q@Quaternion((0,0,1),-psi)
        if tail:
            # 轮胎特写需要考虑偏离赛道中心后，横坡变化带来的额外俯仰。
            sf,sr=self.axes[0].y,self.axes[2].y
            u1=at(st+sf,x+sf*math.tan(psi));u0=at(st+sr,x+sr*math.tan(psi))
            up=q@V((0,0,1));along=(u1-u0).normalized()
            across=along.cross(up).normalized();up=across.cross(along).normalized()
            q=Matrix((across,along,up)).transposed().to_quaternion()
            p+=up*((u0+(u1-u0)*(-sr/(sf-sr))-p).dot(up)-.00125-getattr(self,'compression',0.))
        speed=(c-a)/(dt*2)
        # 由前后采样求曲率，停车时回正，避免极小位移导致转向跳变。
        left,lx=route(i,t-.0833);right,rx=route(i,t+.0833)
        u=at(left,lx);v=at(right,rx)
        curve=0.
        if speed>2 and (v-u).length>.25:
            d1=p-u;d2=v-p
            curve=2*d2.cross(d1).dot(q@V((0,0,1)))/max(d1.length*d2.length*(v-u).length,.002)
            curve=clamp(curve,-.086,.086)
        steer=-math.atan(self.wheelbase*curve)
        # 只在远处的直道下沉；抵达起点线后全程在真实沥青曲面上。
        down=1.54*clamp(-st/92)**1.4 if route==rise else 0.
        p.z-=down
        strength=clamp(speed/38)
        # 微量悬挂行程和弯道外倾只施加于簧上质量。
        heave=strength*(.0013*sin(f*.671+i*1.645)+.0009*sin(f*.431+1.53*i))
        xform(self.base,p,q,f)
        body=self.rig['Body'];body.location.z=heave
        body.rotation_euler.y=-clamp(curve*speed*speed*.00038,-.011,.011)
        k(body,'rotation_euler',f);k(body,'location',f)
        points=[p+q@axis for axis in self.axes]
        for j,w in enumerate(self.wheels):
            if self.prev is not None:self.distance[j]+=(points[j]-self.prev[j]).length
            w.rotation_euler.x=self.cambers[j].x-self.distance[j]/self.radius[j]
            w.rotation_euler.z=self.cambers[j].z+(steer if j<2 else 0)
            k(w,'rotation_euler',f)
        self.prev=points
        for label in ['Rack','UNOwheel','Gloves']:
            part=self.rig.get(label)
            if part:
                part.rotation_euler.y=clamp(curve*21.5,-.93,.93)
                k(part,'rotation_euler',f)
        head=self.rig.get('Helmet')
        if head:
            head.rotation_euler.y=strength*(.0062*sin(f*.39+i)+body.rotation_euler.y)
            head.rotation_euler.z=-3.68*curve+.011*cos(f*.19+i)*strength
            k(head,'rotation_euler',f)
        for side in [-1,1]:
            fan=self.rig.get('Extractor '+str(side))
            if fan:
                fan.rotation_euler.y=-side*1.931*self.distance[0];k(fan,'rotation_euler',f)
        self.history.append([f,st,x,speed,steer,*[float(a) for a in self.distance],*[float(w.rotation_euler.x) for w in self.wheels]])
        return p,q
def table(cam):
    return [*cam.location,*cam.rotation_quaternion,cam.data.lens,cam.data.dof.focus_distance]
def output(tag,vehicles,views):
    np.savez(D/(tag+'-motion.npz'),views=np.array(views),cars=np.array([a.history for a in vehicles]),radius=np.array([a.radius for a in vehicles]))
def render_grid(tag,quality,points,tex='1024'):
    b.ops.wm.read_factory_settings(use_empty=True)
    s=b.context.scene
    depth=quality=='depth'
    if depth:
        # 从原镜位单独输出赛车遮挡。仅在当前内存场景移除材质，原模型和正片的线性底片保持原样。
        assert tag=='start'
        os.environ['W14_DEVICE']='CPU'
    else:env(s,('08 ',) if tag=='lineup' else ())
    cam=configure(s,'rush' if depth else quality,56 if tag=='fly' else 44,tex,4)
    s.render.motion_blur_shutter=.49
    s.cycles.adaptive_threshold=.029
    if tag=='start' and not depth:
        from signals import gantry,tower
        gantry()
        tower()
    if depth or (quality in ('film','rush') and tag=='fly'):
        s.view_layers[0].use_pass_z=True
        s.render.image_settings.media_type='MULTI_LAYER_IMAGE'
        s.render.image_settings.file_format='OPEN_EXR_MULTILAYER'
        s.render.image_settings.color_depth='16';s.render.image_settings.exr_codec='PIZ'
    print('TRACK',len(s.objects),flush=True)
    vehicles=[Vehicle(j) for j in range(12)]
    b.context.view_layer.update()
    if depth:
        s.cycles.device='CPU';s.cycles.samples=1
        s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=False
        s.render.use_motion_blur=False;s.render.film_transparent=True
        cam.data.dof.use_dof=False
        mask=b.data.materials.new('发车遮挡');mask.use_nodes=True
        nodes=mask.node_tree.nodes
        ink=nodes.new('ShaderNodeEmission');ink.inputs[1].default_value=0.
        mask.node_tree.links.new(ink.outputs[0],nodes.get('Material Output').inputs[0])
        for obj in s.objects:
            if obj.type=='MESH':
                obj.data.materials.clear()
                obj.data.materials.append(mask)
        s.view_layers[0].material_override=mask
    elif tex=='OFF':textures(('W14','RB20','UNO-X01','SF26','W17') if tag=='fly' else ('UNO-X01','SF26','W17'))
    print('CARS',len(s.objects),len(b.data.images),len(b.data.meshes),flush=True)
    isfly=tag=='fly'
    route=rise if isfly else lineup
    camera=flycam if isfly else lineupcam
    n=648 if isfly else 672
    if tag=='start':
        n=1104
        route=launch
        camera=startcam
    views=[]
    for f in range(-2,n+2):
        t=f/fps
        eye,look=gridcam(cam,t,f,camera)
        if tag=='start':
            # 红灯和首排车同时在焦内，横梁近过时将焦点留在赛车上。
            ap=7.1+4.6*sm(t,12.27,14.2)-5.7*sm(t,18.18,20.44)
            cam.data.dof.aperture_fstop=ap;k(cam.data.dof,'aperture_fstop',f)
        if isfly:
            # 贴近轮胎的短暂一刻缩小快门角，保留轮廓，避免把字样拉成黄块。
            s.render.motion_blur_shutter=.51-.215*math.exp(-((t-6.60)/.29)**2)
            k(s.render,'motion_blur_shutter',f)
        views.append(table(cam))
        for o in vehicles:o.animate(f,t,route)
        if f%120==0:print('POSE',f,flush=True)
    if depth:
        ref=np.load(D/(tag+'-motion.npz'))
        np.testing.assert_allclose(ref['views'],views,atol=1.e-5)
        np.testing.assert_allclose(ref['cars'],[car.history for car in vehicles],atol=1.e-5)
        seq=points or dict.fromkeys((944,957,988,1030,1087,1103,1049,1053,1070,0,29,66,95,111,139,172,180,237,267,*range(314),*range(920,n)))
        capture(s,'depth_start',[f for f in seq if not (D/'tests/depth_start'/f'{f:05d}.exr').exists()],'rush')
        return
    output(tag,vehicles,views)
    if not points:
        points=[*range(235,403),*range(235),*range(403,n)] if isfly else range(n)
    if quality!='check':capture(s,tag,points,quality)
if __name__=='__main__':
    tag,quality,tex,*fs=args()
    render_grid(tag,quality,[int(f) for f in fs],tex)

