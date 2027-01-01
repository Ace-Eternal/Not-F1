"""2026-12-26 · Codex。摄影机使用物理焦距，画幅横向固定 36 mm。"""
CAMERAS={}
def camera(key,p,t,f=60,ratio=1.777778,ortho=0,up=None,aperture=0,near=.008):
    data=bpy.data.cameras.new(key)
    o=bpy.data.objects.new(key,data)
    collection('91  •  Photography   /   cameras').objects.link(o)
    o.location=convert(p)
    data.lens=f;data.sensor_fit='HORIZONTAL';data.sensor_width=36
    data.display_size=.105
    data.clip_start=near;data.clip_end=180
    d=V(convert(V(t)-V(p))).normalized()
    if up is not None:
        y=V(convert(up)).normalized()
        y=(y-d*y.dot(d)).normalized()
        o.rotation_euler=Matrix((d.cross(y),y,-d)).transposed().to_euler()
    else:o.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    if ortho:data.type='ORTHO';data.ortho_scale=ortho
    if aperture:
        data.dof.use_dof=True
        data.dof.focus_distance=dist(p,t);data.dof.aperture_fstop=aperture;data.dof.aperture_blades=9
    o['Aspect ratio']=ratio
    o['Aim']=list(t)
    o.hide_set(True)
    CAMERAS[key]=o
    return o

def studio_light(key,p,t,w,h,power,rgb=(1,1,1),coll='90  •  Photography   /   silk',along=None):
    data=bpy.data.lights.new(key,'AREA')
    data.shape='RECTANGLE';data.size=w;data.size_y=h;data.energy=power;data.color=rgb
    ob=bpy.data.objects.new(key,data)
    collection(coll).objects.link(ob)
    ob.location=convert(p)
    ob.rotation_euler=V(convert(V(t)-V(p))).to_track_quat('-Z','Y').to_euler()
    if along:
        z=V(convert(V(p)-V(t))).normalized()
        y=z.cross(V(convert(along))).normalized()
        ob.rotation_euler=Matrix((y.cross(z),y,z)).transposed().to_euler()
    ob.hide_set(True)
    return ob
world=bpy.data.worlds.new('Studio  /  midnight')
world.use_nodes=True
bg=world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.087,.113,.177,1)
bg.inputs[1].default_value=.31
scene.world=world
def silk(name,pt,target,w,h,power,rgb,along=(0,0,1)):
    studio_light(name,pt,target,w,h,power,rgb,along=along)
silk('Soft key',(-2.87,4.1,-1.47),(0,.36,-.21),6.1,1.31,353,(.87,.957,1))
silk('Flash  /  roof',(.39,3.54,-1.17),(.08,.46,-.12),3.126,.17,79,(.67,.85,1))
silk('Edge  /  left',(2.78,2.13,-.7),(0,.5,-.62),5.58,.328,276,(.547,.829,1))
silk('Edge  /  aft',(1.6,2.91,3.94),(0,.37,.7),3.65,.783,231,(.952,.857,1),(1,0,0))
silk('Nose',(-.409,2.37,-4.45),(0,.41,-1.56),2.581,.531,119,(.77,.918,1),(1,0,0))
silk('Sweep',(-3.8,1.6,.74),(0,.46,.62),4.81,.115,85,(.69,.845,1))
silk('Slit',(-2.54,.94,2.15),(-.1,.4,.51),.31,.056,7,(.95,.49,.615),(0,1,0))
silk('Cockpit roof',(-.11,3.66,.2),(0,.58,-.41),2.52,1.247,132,(1,.979,.97))
silk('Card',(-2.341,.63,-1.57),(-.59,.21,-1.61),1.932,.61,20,(.77,.831,1))
def portrait_light(shot,*args):
    o=studio_light(*args,coll='93  •  Photography   /   inserts')
    o['Insert']=shot
    o.hide_render=True
portrait_light('OnboardDetail','Glass reflection',(.105,.708,-.328),(0,.638,-.637),.082,.26,.79,(.48,.247,1))
portrait_light('OnboardDetail','Blue rim',(.346,.733,-.649),(0,.638,-.637),.05,.16,.66,(.16,.52,1))
portrait_light('OnboardDetail','Pink rim',(-.38,.666,-.511),(0,.61,-.637),.08,.23,.36,(1,.3,.47))
portrait_light('OnboardDetail','Warm header',(.02,.944,-.745),(0,.641,-.66),.24,.052,2.14,(1,.85,.51))
portrait_light('Panel Pilot Harness SeatTop Dashboard Cockpit','Cockpit test',(-.1,.794,-.141),(0,.58,-.65),.36,.17,1.39,(.79,.91,1))
portrait_light('Paddles','Rear test',(-.227,.751,-1.35),(0,.58,-.65),.43,.26,3,(.87,.93,1))
portrait_light('Harness SeatTop Cockpit','Seat fill',(-.055,1.025,-.34),(0,.33,-.493),.332,.41,7,(.82,.91,1))
portrait_light('Tray','Barge light',(-1.08,-2.771,.31),(0,.09,.22),4.813,1.95,386,(.69,.79,1))
portrait_light('Tray','Trailing edge',(2.8,-.473,.45),(0,.09,.06),5.43,.319,204,(.91,.96,1))
portrait_light('Service Section','Brakes fill',(-1.596,.57,-1.31),(-.712,.38,-1.7),.337,.351,11,(.82,.92,1))
material('Test glass','101022',.415,.132,None,.42)
mats['Test glass'].use_fake_user=True
scene.render.engine='CYCLES'
scene.cycles.max_bounces=5
scene.cycles.diffuse_bounces=2
scene.cycles.glossy_bounces=3
scene.cycles.transparent_max_bounces=16
scene.cycles.sample_clamp_indirect=6
scene.cycles.use_denoising=True;scene.cycles.samples=64
scene.render.resolution_x=3840
scene.render.resolution_y=2160
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.render.image_settings.compression=22
scene.view_settings.view_transform='Khronos PBR Neutral'
scene.view_settings.exposure=.09
material('Studio slate','202731',.061,.398)
shader('Studio slate').inputs['Specular IOR Level'].default_value=.195
part('silk.py')
data=bpy.data.meshes.new('Floor')
data.from_pydata([(-90,-90,-.00025),(90,-90,-.00025),(90,90,-.00025),(-90,90,-.00025)],[],[(0,1,2,3)])
floor=bpy.data.objects.new('Slate   /   sweep',data)
collection('92  •  Photography   /   stage').objects.link(floor)
data.materials.append(mats['Studio slate']);floor.hide_set(True)
camera('Hero',(-5.17,2.51,-7.64),(0,.45,-.28),58,1.93)
camera('Aft',(4.2,2.92,5.83),(0,.55,-.02),44,1.9)
camera('Side',(-7.1,.56,-.21),(0,.606,-.21),60,3.0,5.93)
camera('Plan',(0,8,-.24),(0,0,-.24),55,2.26,5.97,(1,0,0))
camera('Face',(0,.654,-7.7),(0,.587,-.66),80,1.65)
camera('Rear',(-.001,.55,7.3),(0,.609,.85),84,1.8)
camera('Pod',(-2.32,1.313,-2.41),(-.41,.516,-.278),56,1.77)
camera('Shoulder',(-1.48,1.18,.88),(-.213,.743,.06),58,1.77)
camera('Cockpit',(-.531,1.266,.154),(0,.527,-.431),43,1.6)
camera('Panel',(0,.73,-.241),(0,.601,-.662),46,1.53)
camera('Pilot',(0,.796,-.14),(0,.636,-1.21),16.7,1.93)
camera('Paddles',(.237,.52,-1.035),(0,.594,-.683),44,1.6)
camera('Harness',(-.107,1.176,-.4),(0,.357,-.399),44,1.43)
camera('Blade',(-1.4,1.01,-3.81),(-.092,.33,-2.315),44,1.8)
camera('Rim',(-2.38,.55,-2.22),(-.84,.35792,-1.70),49,1.3)
camera('CentreLock',(-1.607,.47,-1.938),(-.875,.361,-1.695),66,1.52)
camera('Service',(-1.69,.542,-2.13),(-.792,.35,-1.686),53,1.55)
camera('Diffuser',(-1.44,.408,3.879),(0,.27,1.817),46,1.72)
camera('Aero',(-1.828,1.56,3.432),(0,.784,1.978),51,1.73)
camera('Tray',(-2.6,-2.11,3.34),(0,.188,.49),32,1.78)
camera('SeatTop',(0,1.34,-.344),(0,.449,-.334),34,.87)
camera('OnboardDetail',(-.341429332,1.695557855,1.57344279),(-.019540473,.595969411,-.662339158),245,1600/900,up=(.065172496,.89912248,-.432817873),near=.005)
camera('Dashboard',(-.075,.792,-.116),(.022,.582,-.699),32,1.75)
camera('Section',(-5.58,3.29,-6.291),(0,.543,-.213),46,1.84)
camera('XMode',(1.832,1.646,3.937),(0,.739,2.113),55,1.79)
fitfile=SRC/'cameras.json'
if not fitfile.exists():fitfile=ROOT/'work/fit.json'
if fitfile.exists():
    for k,info in json.loads(fitfile.read_text(encoding='utf8')).items():
        pos=V(info['position']);t=pos+V(info['forward'])*info.get('distance',1)
        o=camera(k,pos,t,info['lens'],info['aspect'],up=info['up'],aperture=info.get('aperture',0))
        o['Source']=info['file']+'.jpg'
scene.camera=CAMERAS['Hero']
scene.render.resolution_y=round(scene.render.resolution_x/scene.camera['Aspect ratio'])
part('hangar.py')
