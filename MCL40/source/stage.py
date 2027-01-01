"""2026-12-26 · Codex。以 W17 灯阵为基础，增加暖侧光和反射切线。"""
import bpy as b
from mathutils import Vector
s=b.context.scene
s.render.engine='CYCLES'
s.render.resolution_percentage=100
s.render.resolution_x=4096;s.render.resolution_y=1600
s.render.image_settings.file_format='PNG';s.render.image_settings.compression=24;s.render.image_settings.color_mode='RGB'
s.cycles.samples=64;s.cycles.use_denoising=True;s.cycles.max_bounces=7;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=4;s.cycles.transparent_max_bounces=16
s.cycles.adaptive_threshold=.012;s.cycles.sample_clamp_indirect=7
s.render.use_persistent_data=False
s.view_settings.view_transform='Khronos PBR Neutral';s.view_settings.look='None';s.view_settings.exposure=-.565
s.world=b.data.worlds.new('Slate • ambient');s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.18,.237,.324,1);bg.inputs[1].default_value=.285
world=s.world.node_tree
eye=world.nodes.new('ShaderNodeLightPath')
sky=world.nodes.new('ShaderNodeBackground');sky.inputs[0].default_value=(.005,.007,.011,1)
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
    o.visible_glossy=bool(spec)
    return o
ivory=(1,.93,.84);cool=(.665,.8,1);pearl=(.945,.97,1)
area('Horizon • roof',(.34,4.5,-.28),(0,.32,0),(6.8,1.26),244,pearl)
area('Contour • opposite rim',(2.45,1.88,-.11),(0,.48,0),(5.76,.48),115,(.78,.884,1),spec=0)
area('Contour • fine edge',(2.50,2.55,-.07),(0,.71,0),(5.1,.172),38,(.78,.89,1))
area('Silk • left side',(-4.4,2.1,-1.51),(0,.43,-.36),(5.85,1.73),307,pearl)
area('Sill • narrow card',(-3.2,.58,.84),(0,.42,-.45),(4.3,.082),38,(.54,.73,1))
area('Tail • kicker',(-.04,2.32,4.16),(0,.55,.39),(3.85,.73),106,(1,.816,.66),(1,0,0),spec=0)
area('Tail • rim',(-1.47,2.84,4.05),(0,.59,.59),(2.28,.18),36,(1,.79,.596),(1,0,0))
area('Nose • upper strip',(.25,2.19,-4.6),(0,.47,-1.51),(3.4,.42),67,ivory,(1,0,0))
area('Front right • vertical blade',(2.21,1.29,-3.56),(0,.365,-1.73),(1.85,.219),46,pearl,(0,1,0))
area('Floor • separation',(-.23,3.58,1.4),(-.18,.53,.33),(2.2,2.3),92,pearl)
mat='Basalt / seamless floor'
material(mat,'252831',.135,.315)
setp(mat,Specular_IOR_Level=.112,Metallic=.033)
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
shade=node('Emission',200,-415);shade.inputs[0].default_value=(.005,.007,.011,1)
mixnode=node('MixShader',515,153);out=next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL');out.location=(789,120)
link(fade,0,mixnode,0);link(bs,0,mixnode,1);link(shade,0,mixnode,2);link(mixnode,0,out,0)
ground=b.data.meshes.new('Basalt');ground.from_pydata([(-250,-250,-.00021),(250,-250,-.00021),(250,250,-.00021),(-250,250,-.00021)],[],[(0,1,2,3)])
ground.materials.append(mats[mat])
studio_part(b.data.objects.new('Sweep • slate',ground),'92  •  Stage')
shots={}
def lens(name,eye,aim,mm,ratio=2.,aperture=0.,focus=None):
    # 车身特写随下沉量修正眼位。轮端与摄影测量机位保持世界坐标。
    if name=='Driver':
        aim=(aim[0],aim[1]-RIDE,aim[2])
    elif name not in ('Rim','Lock','Brake','Top','Hero','Low','Front','Side','Right','Rear','Tail','Spine','RearQuarter') and not name.startswith('Photo'):
        dy=0 if os.getenv('MCL_REFERENCE') else RIDE
        eye,aim=[(p[0],p[1]-dy,p[2]) for p in (eye,aim)]
        if focus:focus=(focus[0],focus[1]-dy,focus[2])
    data=b.data.cameras.new(name);data.lens=mm;data.clip_start=.014;data.clip_end=700
    camera=studio_part(b.data.objects.new(name,data),'91  •  Cameras')
    camera.location=conv(eye);camera.rotation_euler=(conv(aim)-camera.location).to_track_quat('-Z','Y').to_euler()
    data.dof.use_dof=aperture>0;data.dof.aperture_fstop=aperture or 8
    data.dof.focus_distance=(conv(focus or aim)-camera.location).length
    data.dof.aperture_blades=9
    camera['ratio']=ratio;shots[name]=camera
    angles[name]=dict(eye=eye,aim=aim,mm=mm,ratio=ratio)
angles={}
area('Papaya • edge',(-2.44,1.05,2.95),(0,.48,.47),(2.31,.22),32,(1,.73,.56),(0,1,0),spec=0)
area('Fill • broad right',(4.0,2.35,-.99),(0,.523,-.36),(5.8,1.48),205,(.91,.947,1))
area('Rim • stripe',(.835,4.44,.26),(0,.62,.02),(6.18,.207),64,pearl)
area('Cockpit • bounced light',(0,.954,-.221),(0,.558,-.648),(.325,.256),3.85,pearl,(1,0,0),spec=0)
area('Seat • fill',(-.041,.823,-.475),(0,.316,-.215),(.232,.205),3.31,(.99,.972,.953),(1,0,0),spec=0)
area('Seat • side card',(.159,.569,-.293),(-.078,.317,-.293),(.219,.113),.372,(.78,.872,1))
area('Column • strip',(-.09,.634,-.762),(.02,.547,-.721),(.095,.039),.149,(.859,.922,1))
area('Pedals • inspection',(.051,.506,-1.203),(0,.518,-1.33),(.165,.132),1.45,pearl,(1,0,0))
area('Pedals • bounce',(-.115,.567,-1.248),(0,.46,-1.304),(.132,.061),.542,ivory,(0,1,0))
area('Front • cylinder reveal',(-.211,.279,-2.586),(-.056,.241,-2.513),(.128,.063),.416,pearl,(0,1,0))
area('Tail • undercut',(-.647,.416,3.849),(0,.22,1.874),(1.948,.344),31,(.749,.872,1),(1,0,0))
area('Tail • right return',(.912,.879,3.107),(.11,.401,1.984),(.842,.237),23,ivory,(1,0,0))
# 掠射光只照亮底部叶片，避免大功率灯板反在地坪和雨灯上。
threshold=b.data.collections.new('Diffuser • receivers')
for item in list(s.objects):
    if item.type!='MESH':continue
    if item.get('assembly')==3 or 'Crash structure' in item.name or os.getenv('MCL_REFERENCE') and item.parent:
        threshold.objects.link(item)
for key,at,aim,width,power,color in (
    ('Tunnel',(-.283,.064,2.774),(0,.175,1.877),.989,15.7,(.759,.846,1)),
    ('Vanes',(.716,.115,2.547),(-.187,.19,1.83),.445,7.31,ivory)):
    light=area('Diffuser • '+key,at,aim,(width,.095),power,color,(1,0,0))
    light.light_linking.receiver_collection=threshold
lens('Hero',(-6.35,2.68,-7.42),(0,.46,-.673),64,2.05,16,(-.4,.558,-.942))
lens('Low',(-3.475,.86,-7.14),(0,.477,-1.056),60,2.18,12,(-.25,.38,-2.067))
lens('Front',(0,1.17,-8.72),(0,.485,-1.462),88,1.865)
lens('Side',(-21.3,1.17,-.29),(0,.533,-.304),127,2.493)
lens('Right',(21.3,1.17,-.29),(0,.533,-.304),127,2.493)
lens('Rear',(0,.766,7.38),(0,.505,1.175),76,1.974)
lens('Tail',(4.89,2.12,7.37),(0,.49,.156),59,2.07,15,(.416,.56,1.36))
lens('Top',(0,10,-.31),(0,.375,-.31),51,2.43)
shots['Top'].rotation_euler=(0,0,-pi/2)
shots['Top'].data.type='ORTHO'
shots['Top'].data.ortho_scale=5.95
angles['Top'].update(ortho=5.95,up=[1,0,0])
lens('Spine',(-2.84,6.2,4.52),(0,.437,.578),50,1.82,15,(0,.75,.74))
lens('FrontWing',(-1.46,.851,-4.21),(-.119,.318,-2.54),40,1.969,13,(-.21,.253,-2.55))
lens('FrontActuator',(-.408,.342,-2.636),(-.071,.305,-2.526),41,1.649,23,(-.074,.292,-2.53))
lens('RearActuator',(-.391,1.148,2.371),(0,.926,2.047),52,1.759,21,(0,.918,2.043))
lens('Nose',(-.883,2.22,-3.35),(-.047,.59,-1.668),46,1.638,16,(-.02,.69,-1.72))
lens('RearWing',(.948,1.51,4.02),(0,.831,2.066),51,1.869,14,(.28,.881,2.196))
lens('Diffuser',(-.495,.351,3.865),(0,.322,2.021),48,1.952,18,(0,.392,2.19))
lens('Exhaust',(-.35,.792,3.127),(0,.496,2.072),70,1.799,18,(0,.504,2.172))
lens('Sidepod',(-3.15,1.374,-2.02),(-.429,.623,.062),51,1.86,18,(-.513,.573,-.289))
lens('Suspension',(-1.033,1.594,-2.79),(-.395,.506,-1.615),55,1.77,22,(-.467,.51,-1.579))
lens('Rim',(-2.44,.776,-2.256),(-.832,.349,-1.656),52,1.51,16,(-.94,.355,-1.66))
lens('Lock',(-1.335,.432,-1.757),(-.863,.35,-1.644),67,1.51,20,(-.93,.355,-1.666))
lens('Brake',(-1.88,.635,-2.06),(-.76,.355,-1.666),56,1.58,15,(-.761,.344,-1.662))
# 发布拆件与贴花相机，便于从 Cycles 图片回到实时对应位置。保留轮端原有分组。
lens('Shield',(-1.245487,.290009,-2.469641),(-.761389,.402213,-1.707641),42.6986,1.64)
# 近摄时以窄条侧光照出黑色导风罩的织纹与翻边。三个整车摄影棚都保持这组灯关闭。
shield_target=(-.750249,.240151,-1.786641)
area('Front rig • vent return',(-1.140249,.096151,-2.286641),shield_target,(.19,.61),9.,(1,1,1),(0,1,0)).hide_render=True
area('Front rig • edge key',(-.270249,.284151,-2.176641),shield_target,(.56,.13),16.,(1,1,1),(0,1,0)).hide_render=True
lens('RearBrake',(-1.042,.259,2.38),(-.706,.399,1.605),50.5,1.62,26,(-.702,.358,1.729))
area('Brake rig • needle return',(-.898,.118,1.893),(-.69,.232,1.666),(.236,.034),1.34,(.783,.862,1),(1,0,0)).hide_render=True
area('Brake rig • lip light',(-.197,.733,1.965),(-.646,.319,1.64),(.076,.44),3.1,(.97,.913,.814),(1,0,0)).hide_render=True
lens('Rotor',(-.901,.663,-2.022),(-.746,.521,-1.775),66,1.72,24,(-.742,.524,-1.783))
lens('ClubProof',(1.387,.712,-.499),(.674,.603,-.318),69,2.47)
lens('HaloProof',(-.026,1.044,-.268),(.209,.909,-.465),106,2.4)
lens('Cockpit',(-.601,1.628,.342),(0,.618,-.355),50,1.55,19,(0,.61,-.627))
lens('Driver',tuple(MODEL['eye']),(0,.722,-.645),12.65,1.874)
lens('Onboard',(-.102,1.148,.064),(0,.849,-1.081),13.4,1.78)
lens('Crown',(-.318,1.667,-.093),(0,.873,-.403),47,1.57,16)
lens('FrontDetail',(-.244,.598,-3.428),(0,.342,-2.871),56,1.78,16)
lens('CockpitRear',(.225,1.299,-.884),(0,.66,-.135),41,1.475,18)
lens('ColumnDetail',(-.133,.662,-.763),(.008,.608,-.742),25,1.562,24)
shots['ColumnDetail'].data.clip_start=.004
lens('Backrest',(-.057,1.126,-.439),(0,.456,-.165),45,1.231,22)
lens('Buckle',(-.027,.764,-.339),(0,.24,-.433),54,1.368,22)
lens('Pedals',(-.003,.547,-1.188),(0,.56,-1.321),13.4,1.20,22)
lens('WheelFront',(0,.627,-.282),(0,.615,-.641),37,1.608)
lens('WheelBack',(.126,.7,-1.048),(0,.607,-.667),40,1.58,24,(0,.611,-.686))
lens('WheelFace',(-.089,.718,-.291),(0,.61,-.639),37,1.626,18,(-.066,.634,-.62))
lens('CockpitTop',(0,1.959,-.372),(0,.581,-.372),46,1.53)
shots['CockpitTop'].rotation_euler=(0,0,0)
lens('Halo',(-1.521,1.287,-1.557),(-.127,.775,-.302),66,1.838,13,(-.165,.843,-.387))
lens('Inlet',(-1.32,.724,-1.327),(-.48,.617,-.55),50,1.878,19,(-.537,.635,-.586))
lens('Tcam',(-.281,1.307,-.421),(0,1.103,.117),47,1.78,25,(0,1.135,.092))
lens('Pitot',(-.594,1.006,-2.334),(0,.795,-1.718),56,1.514,25,(0,.821,-1.812))
lens('RearQuarter',(-4.5,1.25,4.65),(0,.49,.385),45,2.2,15)
lens('Harness',(-.032,1.147,-.381),(0,.329,-.303),42,1.12,20)
lens('Mirror',(-1.124,.924,-.065),(-.552,.78,-.663),72,1.943,18)
lens('Airbox',(.41,1.442,-.753),(0,1.044,.096),52,1.65,21,(0,.987,.083))
lens('PowerUnit',(-3.688,1.831,2.311),(0,.526,.716),48,1.991,21,(-.22,.525,.729))
lens('Headers',(-1.339,.681,1.077),(-.197,.394,.733),63,1.626,26,(-.255,.335,.693))
lens('Cooling',(-1.382,1.373,.983),(-.384,.439,.185),38.3,1.774,22,(-.514,.503,-.052))
lens('UpperCooler',(-1.372,1.495,1.415),(0,.783,.797),49,1.691,19,(-.087,.798,.833))
lens('Rake',(-1.433,1.341,2.206),(0,.653,1.199),51,1.784,19,(0,.682,1.229))
lens('Service',(-4.948,4.587,-5.637),(0,.505,-.644),43,1.851,18,(-.7,.43,-1.1))
lens('Underfloor',(0,-7.36,-.31),(0,.274,-.31),56,2.38)
shots['Underfloor'].rotation_euler=(pi,0,-pi/2)
shots['Underfloor'].data.type='ORTHO'
shots['Underfloor'].data.ortho_scale=5.91
angles['Underfloor'].update(ortho=5.91,up=[-1,0,0])
area('Lift • broad',(-.36,-2.51,-.36),(0,0,-.26),(5.24,1.09),182,pearl).hide_render=True
area('Lift • edge',(1.18,-2.09,.475),(0,.11,.43),(4.78,.411),97,cool).hide_render=True
area('Lift • warm',(-1.384,-1.231,.711),(0,.13,.611),(4.27,.221),63,ivory).hide_render=True
area('Bench • rake',(-1.412,.688,.232),(-.172,.372,1.194),(.106,.962),7.87,pearl,(0,1,0)).hide_render=True
area('Bench • return',(.812,.989,1.644),(0,.399,.59),(1.087,.169),8.29,ivory).hide_render=True
if (ROOT/'checks/photo-cameras.json').exists():
    for cam_name,cfg in json.loads((ROOT/'checks/photo-cameras.json').read_text()).items():
        lens(cam_name,cfg['eye'],cfg['aim'],cfg['mm'],cfg['ratio'])
        shots[cam_name].data.clip_end=1200
        shots[cam_name].data.shift_x=cfg.get('shift_x',0)
        shots[cam_name].data.shift_y=cfg.get('shift_y',0)
        shots[cam_name].rotation_euler.rotate_axis('Z',cfg.get('roll',0))
        angles[cam_name]=cfg
if not os.getenv('MCL_REFERENCE'):
    (ROOT/'checks/cameras.json').write_text(json.dumps(angles,indent=2),encoding='utf8')
# 黑旗仅在镜面反射中形成暗线，车身曲率在车漆的条带中可辨。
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
s.render.filepath='//renders/Studio.png'

s.render.resolution_y=round(s.render.resolution_x/s.camera['ratio'])
