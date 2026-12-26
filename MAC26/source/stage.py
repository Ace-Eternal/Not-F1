"""MAC-26 棚拍。用窄条灯、暗旗和双侧补光控制黑白漆面，以不同机位检查车身与机械细节。"""
import bpy as b
from mathutils import Vector
s=b.context.scene
s.render.engine='CYCLES'
s.render.resolution_percentage=100
s.render.resolution_x=4096;s.render.resolution_y=1600
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.cycles.samples=96;s.cycles.use_denoising=True;s.cycles.max_bounces=7;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=4;s.cycles.transparent_max_bounces=16
s.cycles.adaptive_threshold=.013;s.cycles.sample_clamp_indirect=7
s.render.use_persistent_data=True
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=0
s.world=b.data.worlds.new('Slate • ambient');s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.18,.237,.324,1);bg.inputs[1].default_value=.285
world=s.world.node_tree
eye=world.nodes.new('ShaderNodeLightPath')
sky=world.nodes.new('ShaderNodeBackground');sky.inputs[0].default_value=(.0038,.0061,.013,1)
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
area('Horizon • roof',(-1.25,4.5,-.28),(0,.32,0),(6.8,1.26),457,pearl)
area('Contour • opposite rim',(2.45,1.88,-.11),(0,.48,0),(5.76,.413),311,(.7,.85,1))
area('Silk • left side',(-4.4,2.1,-1.51),(0,.43,-.36),(5.85,1.73),208,pearl)
area('Sill • narrow card',(-3.2,.58,.84),(0,.42,-.45),(4.3,.082),38,(.54,.73,1))
area('Tail • kicker',(-.04,2.32,4.16),(0,.55,.39),(3.85,.73),248,(1,.76,.54),(1,0,0))
area('Nose • upper strip',(.25,2.19,-4.6),(0,.47,-1.51),(3.4,.42),197,ivory,(1,0,0))
area('Front right • vertical blade',(2.21,1.29,-3.56),(0,.365,-1.73),(1.85,.219),104,pearl,(0,1,0))
area('Floor • separation',(-.23,3.58,1.4),(-.18,.53,.33),(2.2,2.3),154,pearl)
area('Black side • silk',(4.23,2.38,.72),(0,.47,.36),(4.53,1.29),196,(.78,.88,1))
area('Diffuser • graze',(1.84,.41,4.05),(0,.31,1.98),(2.37,.28),68,ivory,(1,0,0))
flag=b.data.materials.new('Negative fill');flag.use_nodes=True
flag.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.001,.001,.002,1)
for sign in (-1,1):
    card=b.data.meshes.new('Flag')
    card.from_pydata([(sign*3.48,-1.85,.25),(sign*3.48,1.85,.25),(sign*3.48,1.85,.72),(sign*3.48,-1.85,.72)],[],[(0,1,2,3)])
    card.materials.append(flag)
    o=studio_part(b.data.objects.new('Black flag',card),'90  •  Softboxes')
    o.visible_camera=o.visible_shadow=o.visible_diffuse=False
mat='Basalt / seamless floor'
material(mat,'292e36',.18,.288)
setp(mat,Specular_IOR_Level=.158,Metallic=.05)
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
shade=node('Emission',200,-415);shade.inputs[0].default_value=(.0038,.0061,.013,1)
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
lens('Hero',(-6.38,2.56,-7.48),(0,.475,-.592),60,2.045,12,(-.45,.588,-.987))
lens('Flank',(-10.45,1.30,-.84),(0,.535,-.198),59,2.36)
lens('Ground',(-3.06,.765,-7.46),(0,.47,-1.094),59,2.15,7,(-.23,.372,-2.14))
lens('Tail',(4.51,2.08,7.52),(0,.491,.204),57,2.06,9,(.43,.611,1.28))
lens('Inlet',(-3.27,1.325,-1.956),(-.43,.576,.13),65,1.82,6,(-.547,.518,-.164))
lens('Front',(-.81,.804,-4.92),(0,.32,-2.477),39,2.,8,(-.11,.286,-2.62))
lens('Rim',(-2.54,.644,-2.10),(-.801,.354,-1.604),44,1.59,10,(-.932,.351,-1.604))
lens('Halo',(-1.37,1.046,-1.24),(-.076,.811,-.19),69,1.76,10,(-.12,.849,-.215))
lens('Rear',(-1.61,1.17,4.477),(0,.657,2.135),52,1.9,10,(0,.619,2.078))
lens('Driver',(0,.843,-.206),(0,.659,-.521),29,1.78)
lens('Deck',(-.04,8.99,-.259),(0,.323,-.249),29,1.65)
lens('Brake',(-1.44,1.09,-2.776),(-1.003,.333,-1.694),32,1.69)
lens('Spine',(-2.67,5.8,3.83),(0,.478,.72),70,1.96,9,(0,.885,1.53))
lens('HeadOn',(0,.724,-8.2),(0,.522,-1.606),82,2.08)
lens('Top',(-.002,10,0),(0,.36,-.21),48,1.78)
lens('Sculpt',(-4.8,1,-4.27),(-.33,.59,-.218),82,2.36,5.2,(-.48,.53,-.421))
lens('Suspension',(-1.39,1.625,-2.115),(-.458,.46,-1.488),50,1.78,12)
lens('Trackside',(-7.05,1.57,-5.86),(0,.476,-.71),54,2.2,12,(-.65,.48,-.445))
lens('Service',(-1.90,.646,-1.82),(-.79,.357,-1.604),63,1.6,14,(-.804,.36,-1.604))
lens('Right',(6.38,2.56,-7.48),(0,.475,-.592),60,2.045,12,(.45,.588,-.987))
lens('Port',(-10.6,.77,-.17),(0,.57,-.17),60,2.38)
lens('Starboard',(10.6,.77,-.17),(0,.57,-.17),60,2.38)
lens('WheelNut',(-1.55,.447,-1.845),(-.925,.363,-1.609),83,1.58,15)
lens('Carbon',(-2.35,1.02,-.764),(-.57,.575,.155),61,1.73,12)
lens('Exhaust',(-.513,.81,3.063),(0,.51,2.206),68,1.62,14,(0,.55,2.236))
lens('Disc',(-1.409,.503,-2.135),(-.806,.37,-1.623),49,1.61,15,(-.81,.37,-1.61))
lens('Lid',(-.284,1.581,-.529),(-.013,.844,-.175),65,1.65,11,(-.029,.888,-.229))
lens('Release',(-1.42,1.631,-3.821),(-.259,.284,-2.388),56,1.87,14)
lens('TopDeck',(-.001,9.41,-.184),(0,.38,-.184),53.5,2.28)
shots['TopDeck'].rotation_euler.rotate_axis('Z',pi*.5)
lens('FrontLock',(1.957,.606,-1.461),(.884,.352,-1.605),66,1.68,11)
lens('Belt',(-.164,1.112,-.927),(-.014,.581,-.208),77,1.64,12)
lens('Linkage',(.612,1.354,1.282),(.068,.896,2.257),66,1.75,14)
lens('Paddle',(.031,.739,-.912),(.076,.673,-.565),60,1.76,14)
lens('Rain',(1.18,.742,4.93),(0,.589,2.266),58,1.78,12)
s.camera=shots['Hero'];s.render.resolution_y=round(s.render.resolution_x/s.camera['ratio'])
s.render.filepath='//previews/Studio.png'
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
b.ops.wm.save_as_mainfile(filepath=str(ROOT/'MAC26.blend'),compress=True)
