from pathlib import Path
import bpy,sys,os,math,json,random,time
from math import sin,cos,radians,pi,sqrt,atan2,tan
from mathutils import Vector as V,Matrix,Euler,Quaternion
import numpy as np
D=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(D/'src'))
from timeline import *
def setupgpu():
 p=bpy.context.preferences.addons['cycles'].preferences
 p.compute_device_type='METAL';p.refresh_devices()
 for d in p.devices:d.use=d.type=='METAL'
 bpy.context.scene.cycles.device='GPU'
def clamp(v):return max(0,min(1,v))
def sm(x):
 t=clamp(x);return t*t*(3-2*t)
def step(x,a,b):return sm((x-a)/(b-a))
def lerp(a,b,t):return a+(b-a)*t
def mix(a,b,t):return V(a).lerp(V(b),t)
def k(ob,prop,f):ob.keyframe_insert(data_path=prop,frame=f)
def put(ob,xyz,orient=None,f=None):
 ob.location=xyz
 if orient is not None:
  if isinstance(orient,Quaternion):
   ob.rotation_mode='QUATERNION'
   if ob.rotation_quaternion.dot(orient)<0:orient.negate()
   ob.rotation_quaternion=orient
  else:
   ob.rotation_mode='XYZ';ob.rotation_euler=orient
 if f is not None:
  k(ob,'location',f)
  if orient is not None:k(ob,'rotation_quaternion' if ob.rotation_mode=='QUATERNION' else 'rotation_euler',f)
def obj(name,data=None):
 o=bpy.data.objects.new(name,data);s.collection.objects.link(o);return o
def paint(name,col,rough=.4,metal=0,emit=0):
 m=bpy.data.materials.new(name);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*col,1)
 bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
 if emit:
  bs.inputs['Emission Color'].default_value=(*col,1);bs.inputs['Emission Strength'].default_value=emit
 return m
def cube(name,p,size,mat,bevel=0):
 mesh=bpy.data.meshes.new(name)
 pts=[(x*size[0]/2,y*size[1]/2,z*size[2]/2) for z in (-1,1) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 mesh.from_pydata(pts,[],[(0,3,2,1),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)])
 o=obj(name,mesh);o.location=p;mesh.materials.append(mat)
 if bevel:
  md=o.modifiers.new('Machined edge','BEVEL');md.width=bevel;md.segments=3;md.harden_normals=True
 return o
def area(name,p,target,w,h,energy,col=(1,1,1),spread=165,typ='AREA'):
 l=bpy.data.lights.new(name,typ);l.color=col;l.energy=energy
 if typ=='AREA':l.shape='RECTANGLE';l.size=w;l.size_y=h;l.spread=radians(spread)
 o=obj(name,l);put(o,p,(V(target)-V(p)).to_track_quat('-Z','Y'));return o
def aim(p,t,lens,fstop,f,roll=0,focus=None):
 v=V(t)-V(p);q=v.to_track_quat('-Z','Y')@Quaternion((0,0,1),radians(roll))
 put(cam,p,q,f)
 c=cam.data;c.lens=lens;c.dof.use_dof=bool(fstop);c.dof.aperture_fstop=fstop or 5.6;c.dof.aperture_blades=9;c.dof.aperture_ratio=1.35
 c.dof.focus_distance=v.length if focus is None else ((V(focus)-V(p)).dot(v.normalized()) if not isinstance(focus,(float,int)) else focus)
 k(c,'lens',f);k(c.dof,'focus_distance',f)
def active(o):
 o.hide_render=False;o.hide_viewport=False
def init():
 global s,cam,root,rig
 if model=='title':
  bpy.ops.wm.read_factory_settings(use_empty=True)
 else:
  path={'serra':'assets/serra.blend','veloce':'assets/veloce.blend','f97':'assets/f97.blend','W11':'../W11/W11.blend','MP421':'../MP421/MP421.blend','RB20':'../RB20/RB20.blend','X01':'../X01/UNO-X01.blend'}[model]
  bpy.ops.wm.open_mainfile(filepath=str((D/path).resolve()))
 s=bpy.context.scene;s.name='1996 UNO  /  '+shot.upper()
 if model!='title':
  root=bpy.data.objects[{'serra':'Hero','f97':'Hero','veloce':'Hero','X01':'UNO X-01 Unlimited • 01'}.get(model,model)]
  rig={o.name:o for o in [root]+list(root.children_recursive)}
  gone={o for o in list(s.objects) if o.name not in rig or o.type in ('CAMERA','LIGHT') or (o.parent==root and o.type=='MESH' and o.data and len(o.data.polygons)==2)}
  bpy.data.batch_remove(gone)
  for o in list(s.objects):
   if o.animation_data:o.animation_data_clear()
  if model in ('serra','veloce','f97'):
   for m in bpy.data.materials:
    if m.name=='Window glass' and model!='f97':
     bs=m.node_tree.nodes.get('Principled BSDF')
     if bs:
      bs.inputs['Alpha'].default_value=.55;bs.inputs['Metallic'].default_value=.23
      bs.inputs['Coat Weight'].default_value=.9;bs.inputs['Coat Roughness'].default_value=.055
      bs.inputs['Roughness'].default_value=.057
  if model=='X01':
   for m in bpy.data.materials:
    if m.name.startswith('Crimson / woven carbon / f4f9ff') or m.name.startswith('Crimson / woven carbon / ff1d0c'):
     bs=m.node_tree.nodes.get('Principled BSDF');front=m.name.endswith('f4f9ff')
     bs.inputs['Emission Color'].default_value=(.76,.88,1,1) if front else (1,.013,.002,1)
     bs.inputs['Emission Strength'].default_value=5 if front else 3.5
 bpy.context.preferences.filepaths.save_version=0
 s.render.engine='CYCLES';s.render.use_compositing=False;s.render.use_sequencer=False
 s.render.resolution_percentage=100;s.render.resolution_x=1920;s.render.resolution_y=804;s.render.fps=24;s.render.fps_base=1
 s.render.use_persistent_data=True;s.render.film_transparent=False;s.render.use_motion_blur=True;s.render.motion_blur_shutter=.42
 s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_depth='16';s.render.image_settings.color_mode='RGB';s.render.image_settings.exr_codec='ZIP'
 s.render.filepath='//../frames/'+shot+'/';s.frame_start=A;s.frame_end=B;s.frame_step=1
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=0;s.view_settings.gamma=1
 cy=s.cycles;cy.samples=128;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.072;cy.adaptive_min_samples=4;cy.use_denoising=True;cy.use_animated_seed=False;cy.seed=41;cy.max_bounces=4;cy.glossy_bounces=3;cy.diffuse_bounces=1;cy.transmission_bounces=3;cy.transparent_max_bounces=12;cy.sample_clamp_indirect=4;cy.blur_glossy=.66
 cy.use_light_tree=True
 s.world=bpy.data.worlds.new('The Pursuit • environment');s.world.use_nodes=True
 s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.024,.029,.041,1)
 cam=obj('A CAM / '+shot.upper(),bpy.data.cameras.new('Scope 35'));cam.data.clip_start=.008;cam.data.clip_end=4000;cam.data.sensor_width=36;s.camera=cam
 setupgpu()
def frames():
 for f in range(A-1,B+2):yield f,(f-A)/(B-A)
def lamps():
 for i in range(15):
  target=rig['Rev%02d'%i].children[0]
  col=(.012,1,.36) if i<5 else (1,.016,.002) if i<10 else (.05,.23,1)
  mat=paint('Shift %02d'%i,tuple(.12*x for x in col),.2,.1)
  target.data=target.data.copy();target.data.materials.clear();target.data.materials.append(mat)
  bs=mat.node_tree.nodes.get('Principled BSDF')
  bs.inputs['Emission Color'].default_value=(*col,1)
  e=bs.inputs['Emission Strength']
  for f,u in frames():
   if shot=='ignition':v=step(u,.12+i*.045,.18+i*.045)
   else:v=step(u,.02+(i-8)*.058,.1+(i-8)*.058)*(1-step(u,.62,.7))+step(u,.72+i*.034,.78+i*.034)
   e.default_value=.07+v*9;k(e,'default_value',f)
def driver():
 for ob in [rig['Helmet']]+list(rig['Helmet'].children_recursive):ob.hide_render=True
 lamps()
 for f,u in frames():
  das=step(u,.23,.75) if shot=='das' else 0
  rack=rig['Rack'];put(rack,(0,.855-.027*das,.573+.004*das),(0,.017*sin(u*5)-.011,0),f)
  for side in ['L','R']:
   ob=rig.get('Thumb'+side)
   if ob:ob.rotation_euler.y=.059*(das if side=='L' else sm(u));k(ob,'rotation_euler',f)
  for prop,value in [('Rack pull',das),('Steer',.09*sin(u*5)),('Upshift',.8*step(u,.02,.39)*(1-step(u,.53,.8))),('Flap',step(u,.12,.65) if shot=='das' else 0)]:
   root[prop]=value;k(root,'["'+prop+'"]',f)
def studio():
 s.render.motion_blur_shutter=.23
 if shot=='weave':exec((D/'src/weave.py').read_text(),globals())
 s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.002,.0027,.0045,1)
 golden=shot in ['weave','gold','unlimited'];close=shot in ['weave','lock','ignition']
 cool=(.65,.81,1);warm=(1,.64,.36);white=(1,.965,.906)
 floor=paint('Obsidian • epoxy',(.004,.0046,.0062),.279,.69)
 floor.node_tree.nodes.get('Principled BSDF').inputs['IOR'].default_value=1.12
 stage=cube('Reflection platform',(0,0,-.055),(65,65,.1),floor)
 if model=='serra':stage.location.z=-.05
 key=area('Left silk',(-3.5,.6,3.75),(0,0,.45),7,.84,490,cool)
 edge=area('Right blade',(3.6,-.5,1.52),(0,0,.52),7,.43,650,warm if golden else white)
 roof=area('Ceiling rail',(.4,.1,4.9),(0,0,.28),8.7,1.8,510,white)
 back=area('Horizon strip',(0,-4.9,1.55),(0,.4,.5),6,.34,620,warm if golden else cool)
 bounce=area('Lens fill',(-.1,5.8,2.65),(0,.1,.34),4.8,2.4,148,white)
 kicker=area('Profile line',(-3.2,-2.1,.61),(0,.1,.44),.21,2.8,94,warm)
 if close:
  if shot=='weave':spot=area('Glint',(.2,-1.38,1.38),(-.45,-2.05,1),1.3,.052,3.7,white)
  if shot=='lock':spot=area('Glint',(-1.23,2.46,.62),(-.98,2,.34),.15,.52,9,white)
  if shot=='ignition':
   driver();spot=area('Glint',(-.16,.59,.867),(0,.84,.594),.29,.12,.92,cool)
 if shot in ['bull','tunnel']:
  area('Logo fill',(-2,-.58,1.72),(0,-.6,.59),2,1,39,white)
 if shot in ['gold','unlimited','silver','mercury','visor']:
  mat=paint('Warm ribbon' if golden else 'Cold ribbon',warm if golden else cool,.39,0,2.4)
  geo=bpy.data.meshes.new('Cove')
  pts=[(8*sin(i*pi/144),8*cos(i*pi/144),.082+j*.012) for i in range(288) for j in [0,1]]
  geo.from_pydata(pts,[],[(i,(i+2)%576,(i+3)%576,i+1) for i in range(0,576,2)])
  bar=obj('Horizon • luminous seam',geo);bar.data.materials.append(mat)
  area('Horizon wash',(0,-6.8,1.63),(0,-5,0),12,.6,23,warm if golden else cool,105)
 if shot in ['gold','unlimited']:
  for m in bpy.data.materials:
   if m.name.startswith('Crimson / woven carbon / f4f9ff'):
    pin=m.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength']
    for f,u in frames():
     pin.default_value=(.025+step(u,.62,.79)*9) if shot=='gold' else 9;k(pin,'default_value',f)
 for f,u in frames():
  z=.5*u+.5*sm(u)
  if shot=='weave':
   aim((-.82+.32*z,-2.39,1.26),(-.56+.34*z,-2.044,1.016),85,9,f,-10)
   spot.location.x=-.85+1.1*z;k(spot,'location',f)
  if shot=='lock':aim((-1.55+.13*z,2.23-.23*z,.43),(-.98,2,.335),68,6.3,f,9-12*z)
  if shot=='ignition':aim((-.062+.081*z,.56+.046*z,.705),(0,.837,.607+.018*z),26,4.2,f,1-2*z)
  if shot=='hub':aim((-1.36-.581*z,1.64+.263*z,.42+.064*z),(-.87,1.68,.33),43,4.4,f,3-3*z)
  if shot=='visor':
   aim((-.75+.57*z,1.04+.17*z,.85-.069*z),(-.038+.051*z,.34,.692),76+12*z,5.2,f,4-5*z,(-.03,.387,.697))
   helmet=rig['Helmet'];helmet.rotation_euler.z=.113*(1-step(u,.05,.76));helmet.rotation_euler.x=-.047*sin(u*pi);k(helmet,'rotation_euler',f)
  if shot=='vanes':aim((-1.15+.77*z,3.96,.44+.28*z),(-.46+.32*z,2.43,.219),56,4.8,f,6-4*z)
  if shot=='mercury':
   a=.27+.61*z;r=7.75+1.15*z;aim((-r*sin(a),r*cos(a),.72+1.11*z),(0,.99-.49*z,.47),49,6.3,f,1-z)
  if shot=='silver':aim((-.14+.14*z,6.62-.73*z,.39+.14*z),(0,1.29,.405),47,8,f)
  if shot=='bull':aim((-2.41,-.21-.9*z,1.24),(-.134,-.47-.4*z,.907),54,4.5,f,-11+6*z)
  if shot=='tunnel':aim((-1.73+.49*z,1.05-1.55*z,.36-.18*z),(-.52,.29-1.38*z,.265),24,4.5,f,-5-6*z)
  if shot=='gold':aim((-.66+.66*z,3.38+.72*z,.42),(-.25+.25*z,2.21,.298),38,4.8,f)
  if shot=='unlimited':
   a=.86*z;r=4.1+3.85*z;aim((-r*sin(a),r*cos(a),.42+1.15*z),(0,2.21-1.85*step(z,0,.48),.298+.132*step(z,0,.79)),38+4*sm(z),6.3,f)
  for light,val in zip([key,edge,roof,back,bounce,kicker],[490,650,510,620,148,94]):
   mult=1
   if shot=='weave':mult=.082
   if shot=='lock':mult=.42
   if shot=='ignition':mult=.123
   if shot=='gold':mult=.035+.34*step(u,.24,1)
   if shot=='silver':mult=.055+step(u,0,.42) if light in [key,edge,roof,bounce] else 1
   if shot=='unlimited':mult=.375+.69*step(u,0,.42)
   if shot=='mercury':mult=.61
   if shot in ['tunnel','bull','visor','vanes']:mult=.49
   if shot=='hub':mult=.61
   if shot=='bull':mult=.31
   light.data.energy=val*mult;k(light.data,'energy',f)
  put(key,(-3.8+1.4*z,1.2-1.5*z,3.75),(V((0,.2,.5))-V((-3.8+1.4*z,1.2-1.5*z,3.75))).to_track_quat('-Z','Y'),f)
  put(roof,(1.65-3.5*z,.01,4.9),Euler((0,0,.07)),f)
def finish():
 from hd import hd
 hd(s,shot)
 s.frame_set((A+B)//2)
 for screen in bpy.data.screens:
  for a in screen.areas:
   if a.type=='VIEW_3D':
    v=a.spaces.active;v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=12;v.overlay.show_overlays=False;v.camera=cam
 if 'save' in options:
  bpy.ops.wm.save_as_mainfile(filepath=str(D/'shots'/(shot+'.blend')),compress=True)
 if 'test' in options:
  s.render.resolution_percentage=int(os.getenv('SCALE','25'));s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96
  s.cycles.samples=int(os.getenv('SPP','8'));s.cycles.adaptive_min_samples=2;s.cycles.adaptive_threshold=.12
  for t in os.getenv('AT','.5').split(','):
   frame=round(A+(B-A)*float(t));s.frame_set(frame)
   s.render.filepath=str(D/'review'/('%s-%03d.jpg'%(shot,frame)))
   bpy.ops.render.render(write_still=True)
if __name__=='__main__':
 options=sys.argv[sys.argv.index('--')+1:]
 for shot in options:
  if shot not in cuts:continue
  model,A,B=cuts[shot];init()
  if shot in track:exec((D/'src/track.py').read_text())
  elif shot in ('shutter','escape'):exec((D/'src/garage.py').read_text())
  elif model=='title':exec((D/'src/title.py').read_text())
  else:studio()
  finish()
