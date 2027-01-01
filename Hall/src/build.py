import bpy as b,sys,os,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from setup import *
from mathutils import Vector,Matrix
b.ops.wm.read_factory_settings(use_empty=True)
b.context.preferences.filepaths.save_version=0
from architecture import build,collection,link,spec
s=b.context.scene
s.render.engine='CYCLES'
s.world=b.data.worlds.new('Nocturne')
s.world.use_nodes=True
bg=s.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.25,.32,.52,1);bg.inputs[1].default_value=.21
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.cycles.max_bounces=6;s.cycles.diffuse_bounces=3;s.cycles.glossy_bounces=4
s.cycles.transparent_max_bounces=14;s.cycles.sample_clamp_indirect=6.0
s.cycles.use_denoising=True
s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_threshold=.026
s.render.resolution_percentage=100
s.render.resolution_x=3840;s.render.resolution_y=2160
s.cycles.samples=96
s.render.image_settings.file_format='PNG';s.render.image_settings.compression=22
s.render.use_persistent_data=True
start=time.time()
shell=build()
print('Architecture',len(shell.objects),time.time()-start,flush=True)
rig=collection('02   /   Photography')
def light(name,loc,target,power,w,h,col=(1,.944,.87),roll=0,spread=135,gloss=True):
    d=b.data.lights.new(name,'AREA')
    d.shape='RECTANGLE';d.size=w;d.size_y=h;d.energy=power;d.color=col;d.spread=radians(spread)
    o=link(b.data.objects.new(name,d),rig)
    o.location=loc
    o.rotation_euler=((Vector(target)-o.location).to_track_quat('-Z','Y').to_matrix()@Matrix.Rotation(radians(roll),3,'Z')).to_euler()
    o.visible_glossy=gloss
    o.hide_set(True)
    return o
ice=(.753,.843,1)
silk=(1,.947,.871)
amber=(1,.57,.259)
for i,c in enumerate(cars):
    def soft(name,loc,target,p,w,h,col=silk,roll=0,spread=98,gloss=True):
        light(c['key']+' • '+name,local(c,*loc),local(c,*target),p*(.287 if i else .33),w,h,col,roll,spread,gloss)
    soft('Linen',(-2.51,.28,3.58),(-.21,.31,.36),348,5.93,.46,silk,0,77)
    soft('Strip',(2.73,-.18,2.98),(.18,-.07,.44),305,5.85,.38,ice,0,78)
    soft('Blade',(.12,-4.28,1.98),(-.10,-.7,.34),133,4.02,.34,ice,0,84)
    soft('Rim',(.25,3.36,2.3),(.1,.27,.48),138,4.62,.21,(1,.836,.651),0,88)
    soft('Top',(.12,.18,5.98),(.12,.1,.3),190,3.42,6.1,(.91,.928,1),0,59,False)
    if not i:
        soft('Copper',(-3.35,1.88,1.18),(.24,.42,.42),117,.224,3.46,(1,.478,.167))
        soft('White line',(3.87,-1.79,1.18),(.24,.42,.42),101,.42,4.6,(1,.956,.849))
        soft('Splitter',(.2,-4.58,.33),(0,-1.74,.17),67,3.79,.145,silk)
for j in range(-4,5):
    a=13.6*j
    light('Bronze wash',radial(a,37.08,7.9),radial(a,38.26,5.36),102,2.95,.18,amber,0,105,False)
    if j<4:
        light('Midnight',radial(a+6.8,37.59,3.73),radial(a+6.8,38.78,6.51),68,5.39,.19,ice,0,114,False)
for j in (-1,0,1):
    light('Fascia',(j*5.62,34.2,12.61),(j*5.62,36,10.31),103,4.42,.32,silk,0,118,False)
for j in (-1,1):
    light('Window',(j*16,16.5,8),(j*8,16.5,1),360,9,2.0,ice,0,125,False)
    light('Night entry',(j*5.3,-.74,4),(j*2.1,-5.68,2),243,3.41,1.25,amber,0,105,False)
    light('Above gallery',(j*9.04,26.3,9),(j*9.12,27.3,13.84),725,9.5,4.1,ice,0,145,False)
for r,z,a,n in [(18.2,1.36,8,5),(27.7,3.16,6.8,6)]:
    for j in range(-n,n+1):
        light('Bounced strip',radial(a*j,r-.41,z-.18),radial(a*j,r+.075,z-.75),8.3,a*pi/180*r,.13,amber,0,133,False)
def cars_in():
    gallery=collection('03   /   The collection')
    for c in cars:
        k=c['key']
        with b.data.libraries.load(str(work/(k+'.blend')),link=False) as (src,dst):
            dst.collections=['CAR · '+k]
        car=dst.collections[0];gallery.children.link(car)
        o=next(o for o in car.objects if not o.parent)
        m=Matrix.LocRotScale(o.location,o.rotation_euler,o.scale)
        o.matrix_world=Matrix.Translation(centre(c))@Matrix.Rotation(radians(c['turn']-c['angle']),4,'Z')@m
        print('PLINTH',k,o.location[:],degrees(o.rotation_euler.z),o.scale[:],flush=True)
        if k=='x01':
            for ob in car.objects:
                if ob.type!='MESH' or not ob.active_material or not ob.active_material.name.startswith('Canopy'):continue
                for n in ob.active_material.node_tree.nodes:
                    if n.type=='MIX_SHADER':n.inputs[0].default_value=.265
                    if n.type=='BSDF_TRANSPARENT':n.inputs[0].default_value=(.74,.78,.86,1)
                    if n.type=='BSDF_PRINCIPLED':
                        n.inputs['Coat Weight'].default_value=.045
                        n.inputs['Roughness'].default_value=.052
        print('Linked',k,len(car.objects),flush=True)
if not os.getenv('SHELL_ONLY'):cars_in()
b.context.view_layer.update()
cameras=collection('04   /   Lenses')
def camera(key,eye,aim,lens,focus=0,fstop=8):
    d=b.data.cameras.new(key);d.lens=lens;d.sensor_width=36;d.sensor_fit='HORIZONTAL';d.clip_start=.017;d.clip_end=350
    o=link(b.data.objects.new(key,d),cameras);o.location=eye
    o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler()
    o.hide_set(True)
    if focus:
        d.dof.use_dof=True;d.dof.focus_distance=focus;d.dof.aperture_fstop=fstop;d.dof.aperture_blades=9
    return o
s.camera=camera('Hall',(0,-1.33,3.62),(0,22,.72),18.4)
camera('Arrival',(0,-1.09,1.77),(0,18.42,1.79),17.75)
camera('Balcony',(0,-1.3,6.51),(0,20.07,.83),20.58)
camera('East',(6.62,6.55,2.16),(-4.15,12.54,1.71),20.4)
camera('West',(-6.62,6.55,2.16),(4.15,12.54,1.71),20.4)
camera('Timeline',(-13.53,15.98,3.18),(-3.16,21.39,2.33),26.4)
camera('Six',(20.76,23.44,5.57),(6.87,32.81,3.65),30.6)
camera('Twins',(0,23.67,4.99),(0,32.31,3.89),23.2)
exec(compile((H/'src/portraits.py').read_text(),'portraits.py','exec'))
b.context.view_layer.update()
exec(compile((H/'src/spatial.py').read_text(),'spatial.py','exec'))
if os.getenv('SAVE'):
    from panels import install
    install()
    for screen in b.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                v=area.spaces.active;v.overlay.show_overlays=False;v.clip_end=500
                v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=6
                v.shading.color_type='TEXTURE';v.shading.light='STUDIO'
    b.ops.wm.save_as_mainfile(filepath=str(Path(os.getenv('SAVE')).resolve()),compress=True)
if '--' in sys.argv and sys.argv[sys.argv.index('--')+1:]:
    exec(compile((H/'src/render.py').read_text(),'render.py','exec'))
