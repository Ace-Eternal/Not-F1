# 2026-12-26 Codex。实体轮胎切过薄层积水，在 Blender Mantaflow 里烘焙 FLIP 与自由表面。
import bpy as b,sys,os,math,time
from pathlib import Path
from math import sin,cos,pi
from mathutils import Vector as V
sys.path.insert(0,str(Path(__file__).resolve().parent))
from data import *
name,res,end,frate,deep,velocity=args()
res=int(res);end=int(end);frate=int(frate);deep=float(deep);velocity=float(velocity)
work=D/'fluid'/name;work.mkdir(parents=True,exist_ok=True)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;s.render.fps=frate;s.render.fps_base=1
s.frame_start=1;s.frame_end=end
s.render.threads_mode='FIXED';s.render.threads=5
b.context.preferences.filepaths.save_version=0
def box(label,size,location):
    b.ops.mesh.primitive_cube_add(size=1,location=location)
    obj=b.context.object;obj.name=label;obj.scale=size
    b.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return obj
def fluid(obj,role):
    m=obj.modifiers.new('Liquid '+role,'FLUID')
    m.fluid_type=role
    b.context.view_layer.update()
    return m
# 地面积水边界采用不规则等深线，前缘低，进入主体时达到最大水深。
width=1.67;length=5.35;top=.91
delta=length/res
bottom=-3*delta
tank=box('FLIP volume',(width,length,top-bottom),(.452,1.885,(top+bottom)/2))
domain=fluid(tank,'DOMAIN').domain_settings
domain.domain_type='LIQUID'
domain.resolution_max=res;domain.time_scale=1
domain.timesteps_min=2;domain.timesteps_max=12;domain.cfl_condition=3.
domain.simulation_method='FLIP';domain.flip_ratio=.968
domain.particle_number=2;domain.particle_randomness=.29
domain.particle_min=8;domain.particle_max=16
domain.use_flip_particles=True
domain.cache_type='ALL';domain.cache_frame_start=1;domain.cache_frame_end=end
domain.cache_directory=str(work/'cache')
domain.cache_mesh_format='BOBJECT'
domain.use_mesh=True;domain.mesh_scale=1 if res<300 else 2
domain.mesh_particle_radius=1.54;domain.mesh_smoothen_pos=1;domain.mesh_smoothen_neg=1
domain.cache_resumable=False
for face in ['left','right','front','back','top','bottom']:setattr(domain,'use_collision_border_'+face,True)
# 投入真实横截面形状的浅水体。位置为空间米制，以接触点下方为零高程。
vv=[];ff=[];n=68;m=6
for level in [0,1]:
    for i in range(n):
        x=-.36+1.598*i/(n-1)
        y0=.15+.145*sin(x*8.14)+.049*cos(x*17.31)+.025*cos(x*32)+.36*x*x
        for j in range(m):
            y=y0+(4.52-y0)*j/(m-1)
            z=-2.67*delta if not level else deep*(.92+.056*sin(14*x+4*y)+.05*sin(7*x+3*y))
            vv.append((x,y,z))
stride=n*m
for i in range(n-1):
    for j in range(m-1):
        a=i*m+j
        ff.extend([(a,a+1,a+m+1,a+m),(a+stride,a+stride+m,a+stride+m+1,a+stride+1)])
for i in range(n-1):
    a=i*m;b0=a+m
    ff.extend([(a,b0,b0+stride,a+stride),(a+m-1,a+m-1+stride,b0+m-1+stride,b0+m-1)])
for j in range(m-1):
    a=j;b0=(n-1)*m+j
    ff.extend([(a,a+stride,a+stride+1,a+1),(b0,b0+1,b0+1+stride,b0+stride)])
mesh=b.data.meshes.new('Standing water');mesh.from_pydata(vv,[],ff);mesh.update()
pool=b.data.objects.new('Standing water',mesh);s.collection.objects.link(pool)
fs=fluid(pool,'FLOW').flow_settings
fs.flow_type='LIQUID';fs.flow_behavior='GEOMETRY';fs.surface_distance=0.;fs.use_plane_init=False
# 轮胎圆肩和胎冠作为真实碰撞边界。朝正 Y 方向行驶，绕局部 X 轴负转。
vv=[];ff=[]
cross=[(-.152,.18),(-.152,.315),(-.149,.333),(-.142,.345),(-.131,.354),(-.11,.358),(0,.36),(.11,.358),(.131,.354),(.142,.345),(.149,.333),(.152,.315),(.152,.18)]
for j,(x,r) in enumerate(cross):
    for i in range(96):
        a=math.tau*i/96;vv.append((x,r*cos(a),r*sin(a)))
        if j==len(cross)-1:continue
        l=96*j+i;rr=96*j+(i+1)%96;ff.append((l,rr,rr+96,l+96))
ff.extend([tuple(reversed(range(96))),tuple(range((len(cross)-1)*96,len(cross)*96))])
me=b.data.meshes.new('Tread');me.from_pydata(vv,[],ff);me.update()
tyre=b.data.objects.new('Contact patch',me);s.collection.objects.link(tyre)
eff=fluid(tyre,'EFFECTOR').effector_settings;eff.effector_type='COLLISION';eff.subframes=3
eff.surface_distance=0.;eff.velocity_factor=1.
for f in range(0,end+2):
    d=velocity*(f-1)/frate
    tyre.location=(0,-.493+d,.352)
    tyre.rotation_euler.x=-d/.36
    tyre.keyframe_insert(data_path='location',frame=f)
    tyre.keyframe_insert(data_path='rotation_euler',frame=f)
if name!='poolA':
    # 光头胎肩部挤水射流。液片的横向流速和方向随胎面压力而变。
    for j in range(2):
        jet=box('Shoulder '+str(j),(max(.023,2.36*delta),.109 if j==0 else .074,max(.025,2.58*delta)),(.179,0,.042))
        flow=fluid(jet,'FLOW').flow_settings
        flow.flow_type='LIQUID';flow.flow_behavior='INFLOW';flow.use_initial_velocity=True
        flow.velocity_factor=0.;flow.velocity_normal=0.;flow.velocity_random=1.2;flow.surface_distance=.15;flow.subframes=3
        for f in range(1,end+1):
            t=(f-1)/frate;d=velocity*t
            jet.location=(.172+.003*sin(10.5*d),-.493+d+(.046 if j==0 else -.063),deep*1.01+delta*.69+.004*sin(16.2*d+j))
            jet.keyframe_insert(data_path='location',frame=f)
            flow.velocity_coord=(27.5+4.08*cos(d*17.27+j)+3.17*sin(3.37*d)-9*j,8.2-7.7*j,6.47+1.69*sin(d*9.8+j)+1.62*j+.77*cos(d*32+j))
            flow.keyframe_insert(data_path='velocity_coord',frame=f)
            flow.use_inflow=(.725+j*.105)<d<4.89;flow.keyframe_insert(data_path='use_inflow',frame=f)
s.frame_set(1)
b.ops.object.select_all(action='DESELECT')
tank.select_set(True);b.context.view_layer.objects.active=tank
b.context.view_layer.update()
b.ops.wm.save_as_mainfile(filepath=str(work/'Water.blend'))
print('FLIP',name,res,end,delta,domain.domain_resolution[:],flush=True)
t=time.monotonic()
print(b.ops.fluid.bake_all(),flush=True)
print('Baked',time.monotonic()-t,flush=True)
b.ops.wm.save_as_mainfile(filepath=str(work/'Water.blend'))

