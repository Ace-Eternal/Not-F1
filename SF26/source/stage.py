"""A neutral photographic sweep and a set of flagged strip lights."""
import bpy as b
from mathutils import Vector
s=b.context.scene
s.render.engine='CYCLES'
s.render.resolution_percentage=100
s.render.resolution_x=4800;s.render.resolution_y=1600
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.cycles.samples=96;s.cycles.use_denoising=True;s.cycles.max_bounces=7;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=4;s.cycles.transparent_max_bounces=16
s.cycles.adaptive_threshold=.009;s.cycles.sample_clamp_indirect=7
s.render.use_persistent_data=True
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.47
s.world=b.data.worlds.new('Slate • ambient');s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.18,.237,.324,1);bg.inputs[1].default_value=.285
world=s.world.node_tree
eye=world.nodes.new('ShaderNodeLightPath')
sky=world.nodes.new('ShaderNodeBackground');sky.inputs[0].default_value=(.0041,.0046,.0075,1)
sw=world.nodes.new('ShaderNodeMixShader')
world.links.new(eye.outputs['Is Camera Ray'],sw.inputs[0]);world.links.new(bg.outputs[0],sw.inputs[1]);world.links.new(sky.outputs[0],sw.inputs[2])
world.links.new(sw.outputs[0],world.nodes.get('World Output').inputs['Surface'])
def conv(v):return V(convert(v))
def studio_part(o,where):
    collection(where).objects.link(o)
    o.hide_set(True)
    return o
def area(name,pt,target,sizes,power,col,along=(0,0,1),spec=1.):
    d=b.data.lights.new(name,'AREA');d.energy=power;d.color=col;d.shape='RECTANGLE';d.size,d.size_y=sizes
    o=studio_part(b.data.objects.new(name,d),'90  •  Softboxes')
    z=(conv(pt)-conv(target)).normalized();y=z.cross(conv(along)).normalized();x=y.cross(z).normalized()
    o.location=conv(pt);o.rotation_euler=Matrix((x,y,z)).transposed().to_euler()
    return o
ivory=(1,.93,.84);cool=(.665,.8,1);pearl=(.945,.97,1)
area('Sky • closed silk',(-2.15,4.31,1.29),(0,.48,0),(6.58,.61),351,pearl)
area('Highlight • flank',(-3.7,2.28,-2.17),(0,.42,-.34),(5.16,1.6),212,ivory)
area('Blade • far edge',(3.16,1.81,-.79),(0,.51,0),(6.9,.285),228,(.70,.84,1))
area('Line • sill',(-3.87,.618,1.04),(0,.42,-.48),(3.7,.091),23,(.76,.83,1))
area('Tail • edge',(-1.6,3.24,4.93),(0,.53,.69),(4.61,.533),124,(1,.84,.71),(1,0,0))
area('Head • bridge',(-.62,2.13,-4.48),(0,.49,-1.73),(3.1,.764),134,pearl,(1,0,0))
area('Blade • nose',(2.34,1.38,-3.86),(0,.321,-1.91),(2.34,.116),56,ivory,(0,1,0))
area('Inlet • soft fill',(-1.17,2.72,-.46),(-.14,.61,.606),(2.1,1.79),127,pearl)
area('Rear • bounce',(-.61,1.7,5.3),(0,.54,1.84),(3.62,1.91),93,pearl,(1,0,0))
area('Rim • edge',(1.13,2.33,4.96),(0,.49,.3),(3.46,.095),53,(1,.171,.067),(1,0,0))
mat='Basalt / seamless floor'
material(mat,'26272a',.075,.32)
setp(mat,Specular_IOR_Level=.061,Metallic=.05)
tree=mats[mat].node_tree;bs=shader(mat)
def node(kind,x,y):
    n=tree.nodes.new('ShaderNode'+kind);n.location=(x,y);return n
def link(a,ao,b,bi):tree.links.new(a.outputs[ao],b.inputs[bi])
geo=node('NewGeometry',-1200,500)
noise=node('TexNoise',-945,460);noise.inputs['Scale'].default_value=119;noise.inputs['Detail'].default_value=2.5
link(geo,'Position',noise,'Vector')
rough=node('MapRange',-576,409);rough.inputs[3].default_value=.294;rough.inputs[4].default_value=.452
link(noise,'Fac',rough,0);link(rough,0,bs,'Roughness')
bump=node('Bump',-254,-150);bump.inputs['Strength'].default_value=.195;bump.inputs['Distance'].default_value=.00023
link(noise,'Fac',bump,'Height');link(bump,0,bs,'Normal')
rr=node('VectorMath',-917,-420);rr.operation='LENGTH'
link(geo,'Position',rr,0)
fade=node('MapRange',-623,-420);fade.inputs[1].default_value=3.3;fade.inputs[2].default_value=9.8;fade.interpolation_type='SMOOTHERSTEP';link(rr,'Value',fade,0)
shade=node('Emission',200,-415);shade.inputs[0].default_value=(.0041,.0046,.0075,1)
mixnode=node('MixShader',515,153);out=next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL');out.location=(789,120)
link(fade,0,mixnode,0);link(bs,0,mixnode,1);link(shade,0,mixnode,2);link(mixnode,0,out,0)
ground=b.data.meshes.new('Basalt');ground.from_pydata([(-250,-250,-.00021),(250,-250,-.00021),(250,250,-.00021),(-250,250,-.00021)],[],[(0,1,2,3)])
ground.materials.append(mats[mat])
studio_part(b.data.objects.new('Sweep • slate',ground),'92  •  Stage')
shots={}
def lens(name,eye,aim,mm,ratio=2.,aperture=0.,focus=None):
    data=b.data.cameras.new(name);data.lens=mm;data.clip_start=.014;data.clip_end=700
    camera=studio_part(b.data.objects.new(name,data),'91  •  Cameras')
    camera.location=conv(eye);camera.rotation_euler=(conv(aim)-camera.location).to_track_quat('-Z','Y').to_euler()
    data.dof.use_dof=aperture>0;data.dof.aperture_fstop=aperture or 8
    data.dof.focus_distance=(conv(focus or aim)-camera.location).length
    data.dof.aperture_blades=9
    camera['ratio']=ratio;shots[name]=camera
lens('Hero',(-6.41,2.41,-8.32),(0,.441,-.574),65,2.075,14,(-.42,.536,-1.046))
lens('Flank',(-10.75,1.27,-.637),(0,.553,.127),59,2.46)
lens('Ground',(-3.1,.685,-7.52),(0,.457,-.914),61,2.09,10,(-.17,.352,-2.13))
lens('Tail',(5.48,2.16,7.63),(0,.522,.464),60,2.10,11,(.46,.522,1.5))
lens('Inlet',(-3.32,1.39,-1.94),(-.432,.608,.152),59,1.79,9,(-.54,.562,-.046))
lens('Front',(-.644,1.031,-4.88),(0,.324,-2.448),40,2.02,9,(-.174,.307,-2.47))
lens('Rim',(-2.43,.624,-1.874),(-.786,.355,-1.491),45,1.54,10,(-.929,.352,-1.513))
lens('Halo',(-1.59,1.14,-1.536),(-.113,.792,-.209),71,1.98,10,(-.071,.817,-.156))
lens('Helmet',(-.982,1.104,-1.346),(-.048,.853,-.098),75,1.775,7.6,(-.082,.848,-.199))
lens('Rear',(-1.68,1.241,4.995),(0,.711,2.476),55,1.91,12,(0,.621,2.46))
lens('Driver',(0,.876,-.071),(0,.687,-.45),31,1.78)
lens('Deck',(-.04,8.99,-.259),(0,.323,-.041),28,1.65)
lens('Brake',(-2.17,1.49,-3.281),(-1.188,.354,-1.522),47,1.88,14)
lens('Spine',(-2.67,5.8,3.83),(0,.598,.904),68,1.96,10,(0,.895,1.58))
lens('HeadOn',(0,.723,-8.2),(0,.49,-1.606),79,2.08)
lens('Top',(-.002,10,0),(0,.36,-.025),34,1.78)
lens('Sculpt',(-4.8,1,-4.27),(-.33,.59,-.218),82,2.36,6,(-.48,.53,-.421))
lens('Suspension',(-1.517,1.36,-2.343),(-.39,.513,-1.59),58,1.85,11)
lens('Trackside',(-7.05,1.57,-5.86),(0,.512,-.548),55,2.2,12,(-.65,.48,-.445))
lens('Service',(-1.817,.646,-1.986),(-.801,.361,-1.522),60,1.41,14)
lens('Vent',(-1.573,.923,-2.485),(-.791,.391,-1.555),89,1.68,8,(-.802,.432,-1.587))
lens('Lock',(-1.501,.527,-1.794),(-.927,.364,-1.509),81,1.62,6.3,(-.949,.359,-1.531))
lens('Foils',(-.881,.78,-3.226),(-.411,.281,-2.306),59,1.96,7.8,(-.509,.302,-2.24))
lens('HotEnd',(-.591,.794,3.386),(0,.504,2.56),54,1.58,10,(0,.578,2.406))
lens('Onboard',(0,.857,-.082),(0,.841,-2.19),15,2.23)
lens('Rosso',(-8.07,3.91,-7.67),(0,.503,-.396),71,2.20,14,(-.396,.46,-.682))
lens('Pitwall',(6.08,1.97,-7.045),(0,.464,-.496),57,1.97,15)
s.camera=shots['Hero'];s.render.resolution_y=round(s.render.resolution_x/s.camera['ratio'])
s.render.filepath='//previews/Studio.png'
# Camera rays starting inside the driver's head see into the cockpit.
for key in ('Helmet','SuitTorso'):
    variants={}
    for obj in list(groups[key].children):
        if obj.type!='MESH':continue
        src=obj.data.materials[0]
        if src not in variants:
            m=variants[src]=src.copy();m.name='Onboard • '+src.name
            tree=m.node_tree
            bs=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
            output=next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL');output.location=(1250,250)
            rays=node('LightPath',-150,740);dist=node('Math',291,714);dist.operation='LESS_THAN';dist.inputs[1].default_value=.315
            gate=node('Math',536,741);gate.operation='MULTIPLY'
            sw=node('MixShader',909,288);cut=node('BsdfTransparent',592,57)
            link(rays,'Ray Length',dist,0);link(rays,'Is Camera Ray',gate,0);link(dist,0,gate,1);link(gate,0,sw,0);link(bs,0,sw,1);link(cut,0,sw,2);link(sw,0,output,0)
        obj.data.materials[0]=variants[src]
for sc in b.data.screens:
    for ar in sc.areas:
        if ar.type=='VIEW_3D':
            spc=ar.spaces.active;spc.overlay.show_overlays=False
            spc.shading.type='SOLID';spc.shading.color_type='TEXTURE';spc.shading.show_cavity=True
            spc.region_3d.view_location=conv((0,.53,-.272));spc.region_3d.view_distance=6.55;spc.region_3d.view_rotation=s.camera.rotation_euler.to_quaternion()
for m in list(b.data.materials):
    if m.users==0:b.data.materials.remove(m);continue
    if not m.node_tree:continue
    for n in m.node_tree.nodes:
        if n.type=='TEX_IMAGE' and n.image and n.image.colorspace_settings.name=='sRGB':m.node_tree.nodes.active=n
for im in list(b.data.images):
    if im.source=='FILE' and not im.users:b.data.images.remove(im)
for obj in s.objects:obj.select_set(False)
root.select_set(True);b.context.view_layer.objects.active=root
b.context.preferences.filepaths.save_version=0
b.ops.file.pack_all()
b.ops.wm.save_as_mainfile(filepath=str(ROOT/'SF26.blend'),compress=True)
