"""Codex 2026-12-26 · 在交付工程内逐帧操纵机械与镜头，原始工程保持静态。"""
from pathlib import Path
import sys,math

root=Path(__file__).resolve().parents[1]
# 每段保留固定帧数，避免断点继续渲染时改变相机曲线及机械相位。
shots=[
    ('Nose',72,(1.14,-9.62,1.26),(5.32,-7.81,2.99),(0,-.64,.47),(0,-.31,.46),86,61,6.3),
    ('Pushrod',60,(1.71,-3.13,1.01),(2.24,-2.55,.86),(.26,-1.57,.436),(.628,-1.46,.39),51,49,6.3),
    ('Joint',60,(.548,-2.235,.351),(.509,-2.144,.302),(.197,-2.30,.197),(.197,-2.303,.202),39,43,12),
    ('Pod',54,(1.99,-1.62,1.16),(2.45,.75,.99),(.45,-.18,.618),(.443,.753,.636),54,50,4.5),
    ('Beam',60,(-.544,2.058,1.097),(-.45,2.007,1.046),(0,2.398,.935),(0,2.366,.963),52,55,13),
    ('Paddles',42,(.148,-.896,.678),(-.052,-.899,.622),(0,-.462,.637),(0,-.449,.636),38,39,10),
    ('Dial',66,(-.029,-.099,.739),(.022,-.083,.678),(0,-.412,.641),(0,-.418,.639),24,30,9),
    ('Hero',66,(8.15,-4.7,1.94),(6.6,-6.9,3.69),(0,-.07,.47),(0,-.19,.46),53,62,6.3),
]
length=sum(row[1] for row in shots)
assert length==480
def smooth(x,a=0,b=1):
    v=min(1,max(0,(x-a)/(b-a)))
    return v*v*(3-2*v)
def dial(t):
    # 与预览的升挡阈值、轮速慢放和灯数一致，仪表为台架示例。
    limits=[0,99,134,171,205,240,272,299,340]
    speed=round(147+170*(.55*t+.45*smooth(t)))
    gear=next(i for i,k in enumerate(limits) if speed<=k)
    rpm=round(3500+9000*speed/limits[gear])
    return speed,rpm,gear,round(100*smooth(t,.52,.92))
if 'bpy' not in sys.modules:
    sys.path.insert(0,str(root/'interior'))
    from lcd import display
    dest=root/'work/display'
    dest.mkdir(parents=True,exist_ok=True)
    for j in range(66):
        display(dest/f'{j:03}.png',*dial(j/65))
    print('Dial frames ready',dial(0),dial(1))
    sys.exit(0)

import bpy
import numpy as np
from mathutils import Vector
s=bpy.context.scene
argv=sys.argv[sys.argv.index('--')+1:]
target,width,samples,folder=argv[:4]
folder=root/folder
folder.mkdir(parents=True,exist_ok=True)
if 'gpu' in argv:
    pref=bpy.context.preferences.addons['cycles'].preferences
    pref.compute_device_type='OPTIX'
    pref.refresh_devices()
    for d in pref.devices:d.use=d.type=='OPTIX'
    if any(d.use for d in pref.devices):s.cycles.device='GPU'
r=s.render
r.resolution_percentage=100
r.resolution_x=int(width)
r.resolution_y=int(width)*9//16
r.fps=24
r.image_settings.file_format='PNG'
r.image_settings.compression=15
s.cycles.samples=int(samples)
s.cycles.use_adaptive_sampling=False
s.cycles.use_animated_seed=False
s.cycles.seed=14
s.cycles.max_bounces=5
s.cycles.use_denoising=True
s.frame_start=1
s.frame_end=length
cam=s.camera
cam.data.dof.use_dof=True
cam.data.dof.aperture_blades=9
cam.data.dof.aperture_ratio=1.
car=bpy.data.objects['AMR26']
parts=set(bpy.data.objects['steering_wheel'].children_recursive)
other=[o for o in car.children_recursive if o.type=='MESH' and o not in parts and not o.animation_data]
if target=='sample':
    selected=set()
    base=1
    for name,count,*rest in shots:
        selected.update([base,base+count//2,base+count-1])
        base+=count
elif ':' in target:
    start,end=map(int,target.split(':'))
    selected=set(range(start,end+1))
else:
    selected=set(map(int,target.split(',')))
assert selected and min(selected)>0 and max(selected)<=length
# 使用渲染副本的材质链接，主工程三种静态显示不受影响。
lcd=bpy.data.materials['LCD_14'].node_tree
principled=next(n for n in lcd.nodes if n.type=='BSDF_PRINCIPLED')
source=principled.inputs['Base Color'].links[0].from_socket
monitor=lcd.nodes.new('ShaderNodeTexImage')
fill=bpy.data.objects.new('Driver reflection',bpy.data.lights.new('Driver reflection','AREA'))
fill.data.shape='DISK'
fill.data.size=.265
fill.data.color=(.90,.96,1.)
fill.data.energy=.68
fill.location=(0,-.096,.774)
fill.rotation_euler=Vector((0,-.31,-.145)).to_track_quat('-Z','Y').to_euler()
s.collection.objects.link(fill)
def position(name,j,t,d):
    travel=smooth(t,.145,.85)
    steer,roll,aero,rpm,rain=0.,0.,0.,11838.,.68
    if name=='Pushrod':
        steer=11-21*smooth(t,.06,.94)
        roll=152*(.6*t+.4*smooth(t))
    if name=='Joint':aero=travel
    if name=='Beam':aero=travel
    if name=='Paddles':steer=2.4-4.8*smooth(t)
    fill.hide_render=name!='Dial'
    if name=='Dial':
        speed,rpm,gear,percent=dial(t)
        steer=-2.25+3.1*smooth(t,0,.55)-.85*smooth(t,.55,1.)
        aero=percent*.01
        if monitor.image:
            prev=monitor.image
            monitor.image=None
            bpy.data.images.remove(prev)
        monitor.image=bpy.data.images.load(str(root/'work/display'/f'{j:03}.png'))
        d=monitor.outputs[0]
    if name=='Hero':
        aero=1-smooth(t,.05,.69)
        steer=-2.1*(1-smooth(t,.05,.73))
    for label in ('Base Color','Emission Color'):
        if principled.inputs[label].links[0].from_socket!=d:
            lcd.links.new(d,principled.inputs[label])
    for prop,v in [('Steer',steer),('Aero',aero),('Roll',roll),('Rain',rain),('RPM',rpm),('Service',float(name=='Paddles'))]:
        car[prop]=float(v)
    for o in other:o.hide_render=name=='Paddles'
    car.update_tag()
    bpy.context.view_layer.update()
    return [round(v,4) for v in (steer,aero,roll,rpm)]
f=0
if 'project' in argv:
    local=[]
    for ob in parts:
        if ob.type!='MESH':continue
        coords=np.ones((len(ob.data.vertices),4),dtype='f')
        xyz=np.empty((len(coords),3),dtype='f')
        ob.data.vertices.foreach_get('co',xyz.ravel())
        coords[:,:3]=xyz
        matrix=bpy.data.objects['steering_wheel'].matrix_world.inverted()@ob.matrix_world
        local.append(coords@np.array(matrix).T)
    vertices=np.vstack(local)
    projected=[]
for name,count,c0,c1,a0,a1,l0,l1,aperture in shots:
    for j in range(count):
        f+=1
        if f not in selected:continue
        outfile=folder/f'{f:04}.png'
        if 'resume' in argv and outfile.is_file() and outfile.stat().st_size>30000:continue
        s.frame_set(f)
        t=j/(count-1)
        u=(.65*t+.35*smooth(t)) if name not in ('Nose','Hero') else (.26*t+.74*smooth(t))
        cam.location=Vector(c0).lerp(Vector(c1),u)
        aim=Vector(a0).lerp(Vector(a1),u)
        if name in ('Nose','Hero'):
            cam.location.xy*=((1-u)*Vector(c0).xy.length+u*Vector(c1).xy.length)/cam.location.xy.length
        cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler()
        cam.data.lens=l0*(1-u)+l1*u
        cam.data.dof.focus_distance=(cam.location-aim).length
        cam.data.dof.aperture_fstop=aperture
        pose=position(name,j,t,source)
        print('FRAME',f,name,pose,flush=True)
        if 'project' in argv:
            proj=cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=r.resolution_x,y=r.resolution_y)
            matrix=proj@cam.matrix_world.inverted()@bpy.data.objects['steering_wheel'].matrix_world
            clip=vertices@np.array(matrix).T
            xy=clip[:,:2]/clip[:,3,None]
            projected.append([f,*xy.min(0),*xy.max(0)])
            continue
        r.filepath=str(outfile)
        bpy.ops.render.render(write_still=True)
if 'project' in argv:
    a=np.array(projected)
    np.savetxt(root/'checks/motion-projection.csv',a,fmt='%.6f',delimiter=',',header='frame,min_x,min_y,max_x,max_y')
    for name,mask in [('Paddles',a[:,0]<349),('Dial',a[:,0]>=349)]:
        print(name,'NDC min / max',a[mask,1:3].min(0),a[mask,3:].max(0))
    assert np.abs(a[:,1:]).max()<1.
print('PASS',len(selected),'frames',r.resolution_x,r.resolution_y,flush=True)
