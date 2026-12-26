"""A neutral photographic sweep and a set of flagged strip lights."""
import bpy as b
from mathutils import Vector
s=b.context.scene
s.render.engine='CYCLES'
s.render.resolution_percentage=100
s.render.resolution_x=3200;s.render.resolution_y=1600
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
area('Horizon • roof',(-1.25,4.5,-.28),(0,.32,0),(6.8,1.26),550,pearl)
area('Contour • opposite rim',(2.45,1.88,-.11),(0,.48,0),(5.76,.413),331,(.55,.73,1))
area('Silk • left side',(-4.4,2.1,-1.51),(0,.43,-.36),(5.85,1.73),245,pearl)
area('Sill • narrow card',(-3.2,.58,.84),(0,.42,-.45),(4.3,.082),38,(.54,.73,1))
area('Tail • kicker',(-.04,2.32,4.16),(0,.55,.39),(3.85,.73),267,(1,.76,.54),(1,0,0))
area('Nose • upper strip',(.25,2.19,-4.6),(0,.47,-1.51),(3.4,.42),197,ivory,(1,0,0))
area('Front right • vertical blade',(2.21,1.29,-3.56),(0,.365,-1.73),(1.85,.219),104,pearl,(0,1,0))
area('Floor • separation',(-.23,3.58,1.4),(-.18,.53,.33),(2.2,2.3),154,pearl)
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
lens('Hero',(-6.64,2.78,-7.56),(0,.467,-.648),63,2.06,12,(-.45,.588,-.987))
lens('Flank',(-10.45,1.30,-.84),(0,.535,-.254),60,2.36)
lens('Ground',(-3.06,.765,-7.46),(0,.47,-1.094),61,2.15,7,(-.23,.372,-2.14))
lens('Tail',(4.51,2.08,7.52),(0,.491,.204),57,2.06,9,(.43,.611,1.28))
lens('Inlet',(-3.27,1.325,-1.956),(-.43,.576,.13),65,1.82,6,(-.547,.518,-.164))
lens('Front',(-.81,.804,-4.92),(0,.32,-2.477),39,2.,8,(-.11,.286,-2.62))
lens('Rim',(-2.52,.62,-2.05),(-.853,.357,-1.615),46,1.6,8,(-.93,.351,-1.693))
lens('Halo',(-1.55,1.05,-1.51),(-.125,.746,-.289),66,1.82,8,(-.12,.81,-.36))
lens('Rear',(-1.61,1.17,4.477),(0,.657,2.135),52,1.9,10,(0,.619,2.078))
lens('Driver',(0,.779,-.264),(0,.610,-.585),29,1.78)
lens('Controls',(0,.708,-.297),(0,.602,-.579),32,1.78)
lens('Left',(-15,.89,-.18),(0,.548,-.175),90,2.42)
lens('Right',(15,.89,-.18),(0,.548,-.175),90,2.42)
lens('HelmetDetail',(-1.015,1.128,-1.144),(-.05,.797,-.257),78,1.74,11)
lens('Tyre',(-1.44,.93,-2.25),(-.733,.53,-1.619),56,1.6,11)
lens('Lock',(-1.353,.445,-1.679),(-.87,.354,-1.615),82,1.58,14)
lens('Outlet',(-.568,.767,3.47),(0,.51,2.282),67,1.78,11)
lens('RearWing',(-.96,1.35,4.274),(0,.916,2.314),50,1.97)
lens('Shoulder',(3.05,1.45,-1.81),(.46,.565,.252),63,1.86)
lens('Deck',(-.04,8.99,-.259),(0,.323,-.249),29,1.65)
lens('Brake',(-1.44,1.09,-2.776),(-1.003,.333,-1.694),32,1.69)
lens('Spine',(-2.67,5.8,3.83),(0,.478,.72),70,1.96,9,(0,.885,1.53))
lens('HeadOn',(0,.724,-8.2),(0,.522,-1.606),82,2.08)
lens('Top',(-.002,10,0),(0,.36,-.21),48,1.78)
lens('Sculpt',(-4.8,1,-4.27),(-.33,.59,-.218),82,2.36,5.2,(-.48,.53,-.421))
lens('Suspension',(-1.83,1.03,-2.516),(-.39,.53,-1.89),70,1.85,11)
lens('Trackside',(-7.05,1.57,-5.86),(0,.476,-.71),54,2.2,12,(-.65,.48,-.445))
lens('Service',(-1.94,.605,-1.78),(-.80,.36,-1.615),67,1.59,12)
# 黑旗仅在镜面反射中形成暗线，车身曲率在银漆的条带中可辨。
material('Black flag','07090a',0,.94)
for j,(pos,aim,width,height) in enumerate([((-2.2,2.75,-.09),(0,.6,0),5.75,.24),((2.46,2.41,.4),(0,.5,.18),5.48,.32)]):
    plane=b.data.meshes.new('Black flag')
    plane.from_pydata([(-width/2,-height/2,0),(width/2,-height/2,0),(width/2,height/2,0),(-width/2,height/2,0)],[],[(0,1,2,3)])
    plane.materials.append(mats['Black flag'])
    flag=studio_part(b.data.objects.new('Negative fill '+str(j),plane),'90  •  Softboxes')
    flag.location=conv(pos)
    n=(conv(pos)-conv(aim)).normalized()
    vertical=n.cross(conv((0,0,1))).normalized()
    flag.rotation_euler=Matrix((vertical.cross(n),vertical,n)).transposed().to_euler()
    flag.visible_camera=flag.visible_shadow=flag.visible_diffuse=False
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
b.ops.wm.save_as_mainfile(filepath=str(ROOT/'W17.blend'),compress=True)
