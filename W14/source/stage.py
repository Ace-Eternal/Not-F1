"""Codex · 2026-12-26。复用项目摄影棚，按 W14 实测尺寸布光和构图。"""
import bpy as b
from mathutils import Vector
s=b.context.scene
s.render.engine='CYCLES'
s.render.resolution_percentage=100
s.render.resolution_x=4096;s.render.resolution_y=2048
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
area('Horizon • roof',(-1.25,4.5,-.28),(0,.32,0),(6.72,1.13),437,pearl)
area('Contour • opposite rim',(2.58,2.97,-.19),(0,.48,0),(5.95,.258),123,(.54,.82,1))
area('Silk • left side',(-4.4,2.1,-1.51),(0,.43,-.36),(5.85,1.73),245,pearl)
area('Sill • narrow card',(-3.2,.58,.84),(0,.42,-.45),(4.3,.082),38,(.54,.73,1))
area('Tail • kicker',(-.04,2.32,4.16),(0,.55,.39),(3.71,.455),101,(1,.933,.82),(1,0,0))
area('Nose • upper strip',(.25,2.19,-4.6),(0,.47,-1.51),(3.4,.44),155,ivory,(1,0,0))
area('Front right • vertical blade',(2.21,1.29,-3.56),(0,.365,-1.73),(1.85,.219),65,pearl,(0,1,0))
area('Edge • lower bounce',(3.77,.639,.33),(0,.41,-.51),(5.43,.16),42,(.575,.85,1))
area('Floor • separation',(-.23,3.58,1.4),(-.18,.53,.33),(2.2,2.3),91,pearl)
mat='Basalt / seamless floor'
material(mat,'202630',.118,.321)
setp(mat,Specular_IOR_Level=.117,Metallic=.036)
tree=mats[mat].node_tree;bs=shader(mat)
def node(kind,x,y):
    n=tree.nodes.new('ShaderNode'+kind);n.location=(x,y);return n
def link(a,ao,b,bi):tree.links.new(a.outputs[ao],b.inputs[bi])
geo=node('NewGeometry',-1200,500)
noise=node('TexNoise',-945,460);noise.inputs['Scale'].default_value=119;noise.inputs['Detail'].default_value=2.5
link(geo,'Position',noise,'Vector')
rough=node('MapRange',-576,409);rough.inputs[3].default_value=.338;rough.inputs[4].default_value=.528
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
# 长条灯之间放暗旗，限定车身反射范围，不遮挡镜头与漫反射照明。
material('Gobo • velvet','07090c',0,.98)
def flag(name,x,y,z,h,w):
    data=b.data.meshes.new(name)
    data.from_pydata([conv((x,y+j*h/2,z+i*w/2)) for i,j in ((-1,-1),(-1,1),(1,1),(1,-1))],[],[(0,1,2,3)])
    data.materials.append(mats['Gobo • velvet'])
    obj=studio_part(b.data.objects.new(name,data),'93  •  Negative fill')
    obj.visible_camera=obj.visible_diffuse=obj.visible_shadow=obj.visible_transmission=False
flag('Black card • port',-3.14,.975,-.37,.34,5.4)
flag('Black card • starboard',3.255,1.279,-.853,.448,5.7)
shots={}
def lens(name,eye,aim,mm,ratio=2.,aperture=0.,focus=None):
    data=b.data.cameras.new(name);data.lens=mm;data.clip_start=.014;data.clip_end=700
    camera=studio_part(b.data.objects.new(name,data),'91  •  Cameras')
    camera.location=conv(eye);camera.rotation_euler=(conv(aim)-camera.location).to_track_quat('-Z','Y').to_euler()
    data.dof.use_dof=aperture>0;data.dof.aperture_fstop=aperture or 8
    data.dof.focus_distance=(conv(focus or aim)-camera.location).length
    data.dof.aperture_blades=9
    camera['ratio']=ratio;shots[name]=camera
lens('Hero',(-6.64,2.73,-8.25),(0,.461,-.909),63,2.,11,(-.491,.50,-1.13))
lens('Flank',(-10.56,1.115,-.84),(0,.522,-.514),60,2.36)
lens('Starboard',(10.56,1.115,-.84),(0,.522,-.514),60,2.36)
lens('Ground',(-3.22,.696,-7.73),(0,.468,-1.392),61,2.15,9,(-.23,.372,-2.439))
lens('Tail',(4.53,2.03,7.36),(0,.475,-.055),57,2.06,10,(.43,.611,1.28))
lens('Inlet',(-3.27,1.32,-2.29),(-.43,.532,-.19),65,1.82,7,(-.547,.525,-.416))
lens('Front',(-.81,.824,-5.29),(0,.304,-2.81),39,2.,10,(-.11,.286,-2.91))
lens('Rim',(-2.53,.62,-2.36),(-.853,.357,-1.993),46,1.6,10,(-.978,.363,-1.979))
lens('Halo',(-1.49,1.18,-1.63),(-.072,.723,-.499),66,1.79,9,(-.115,.784,-.536))
lens('Helmet44',(-.504,.893,-1.265),(0,.739,-.505),66,1.56,13,(-.083,.76,-.592))
lens('Rear',(-1.50,1.22,4.19),(0,.622,1.876),52,1.9,10,(0,.632,2.051))
lens('DRS',(1.05,1.24,3.91),(0,.785,2.035),54,1.96,14,(.12,.889,1.991))
lens('Driver',(0,.757,-.486),(0,.565,-.857),29,1.78)
lens('Shift',(.055,.773,-.518),(.006,.537,-.860),32,1.77)
lens('Deck',(0,8.99,-.515),(0,.323,-.515),45,1.65)
shots['Deck'].rotation_euler=(0,0,-pi/2+.263)
lens('Brake',(-1.714,1.21,-3.383),(-1.085,.343,-1.991),32,1.69)
lens('Spine',(-2.67,5.8,3.52),(0,.478,.425),70,1.96,9,(0,.855,1.41))
lens('HeadOn',(0,.774,-8.45),(0,.508,-1.91),82,2.08)
# 车头朝左，正投影的宽度覆盖完整前后悬和轮罩。
lens('Top',(0,10,-.5155455),(0,.36,-.5155455),53,2.35)
shots['Top'].rotation_euler=(0,0,-pi/2)
shots['Top'].data.type='ORTHO'
shots['Top'].data.ortho_scale=6.33
lens('Sculpt',(-4.82,1,-4.61),(-.33,.59,-.49),82,2.36,5.2,(-.48,.53,-.721))
lens('Suspension',(-1.59,1.28,-2.886),(-.389,.501,-1.99),67,1.85,11)
lens('Trackside',(-7.05,1.57,-6.19),(0,.476,-1.01),54,2.2,12,(-.65,.48,-.715))
lens('Service',(-1.951,.669,-2.213),(-.819,.354,-2.002),64,1.59,13)
lens('Rotor',(-1.438,.712,-1.689),(-.848,.369,-1.94),69,1.6,14,(-.82,.397,-1.937))
lens('Axle',(-1.183,.517,-2.56),(-.862,.368,-1.991),59,1.65,17,(-.883,.365,-1.975))
lens('Exhaust',(-.589,.733,3.229),(0,.547,2.063),56,1.62,16,(0,.59,2.097))
lens('Carbon',(-1.58,.93,-.81),(-.617,.54,-.138),68,1.78,9)
lens('Hardware',(-1.712,.496,-3.661),(-.871,.147,-2.951),74,1.82,16)
lens('Crown',(.12,2.012,-.163),(0,.759,-.485),68,1.59,14)
lens('Hands',(-.224,.746,-.542),(-.052,.558,-.834),41,1.59,12)
s.camera=shots['Hero'];s.render.resolution_y=round(s.render.resolution_x/s.camera['ratio'])
s.render.filepath='//previews/Studio.png'
# 仅穿透驾驶视点附近的头部和上身，仍保留车内阴影和外景车手。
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
            spc.region_3d.view_location=conv((0,.53,-.519));spc.region_3d.view_distance=6.55;spc.region_3d.view_rotation=s.camera.rotation_euler.to_quaternion()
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
b.ops.wm.save_as_mainfile(filepath=str(ROOT/'W14.blend'),compress=True)
