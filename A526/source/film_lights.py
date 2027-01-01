"""2026-12-27 · Codex。补充棚拍的弧形背景、地坪、条形柔光器和反射卡。"""
import bpy
from mathutils import Vector as V, Matrix
from math import pi,cos,sin
from choreography import camera,smooth,mix,ease

UP=V((0,1,0))
def convert(p):
    return V((p[0],-p[2],p[1]))

def look(eye,target,up=(0,1,0)):
    d=convert(V(target)-V(eye)).normalized()
    a=convert(up)
    right=d.cross(a).normalized()
    return Matrix((right,right.cross(d),-d)).transposed().to_quaternion()

def wall_material(bright):
    # 车轮接地处是轻微抛光的树脂地坪，转角之上平滑过渡到高粗糙度墙面。
    m=bpy.data.materials.new('Set • seamless pearl' if bright else 'Set • graphite lacquer')
    m.use_nodes=True
    tree=m.node_tree
    bs=tree.nodes.get('Principled BSDF')
    bs.location=(531,254);tree.nodes.get('Material Output').location=(861,271)
    def new(key,x,y):
        n=tree.nodes.new('ShaderNode'+key);n.location=(x,y);return n
    def bind(src,idx,dst,key):
        tree.links.new(src.outputs[idx],dst.inputs[key])
    pos=new('NewGeometry',-1350,192)
    sep=new('SeparateXYZ',-1125,423);bind(pos,'Position',sep,0)
    wall=new('MapRange',-861,534);wall.interpolation_type='SMOOTHERSTEP'
    wall.inputs[1].default_value=.009;wall.inputs[2].default_value=.961
    bind(sep,'Z',wall,0)
    tone=new('MixRGB',-273,702)
    tone.inputs[1].default_value=(.335,.377,.438,1) if bright else (.013,.019,.029,1)
    tone.inputs[2].default_value=(.502,.564,.649,1) if bright else (.044,.062,.091,1)
    bind(wall,0,tone,0);bind(tone,0,bs,'Base Color')
    noise=new('TexNoise',-930,-17)
    noise.inputs['Scale'].default_value=209
    noise.inputs['Detail'].default_value=1.89
    noise.inputs['Roughness'].default_value=.52
    bind(pos,'Position',noise,'Vector')
    micro=new('MapRange',-613,85)
    micro.inputs[3].default_value=.161 if not bright else .268
    micro.inputs[4].default_value=.342 if not bright else .435
    bind(noise,'Fac',micro,0)
    rough=new('Math',-350,174);rough.operation='MULTIPLY_ADD'
    rough.inputs[1].default_value=.487
    bind(wall,0,rough,0);bind(micro,0,rough,2);bind(rough,0,bs,'Roughness')
    bs.inputs['Specular IOR Level'].default_value=.269
    bump=new('Bump',-65,-124)
    bump.inputs['Strength'].default_value=.135;bump.inputs['Distance'].default_value=.000096
    bind(noise,'Fac',bump,'Height');bind(bump,0,bs,'Normal')
    if not bright:
        # 石墨色地坪由树脂与哑光颗粒共同构成。压住近地掠射的白色反光，保留轮胎倒影。
        base=new('BsdfDiffuse',526,635)
        bind(tone,0,base,'Color');bind(bump,0,base,'Normal')
        satin=new('MixShader',887,420)
        satin.inputs[0].default_value=.462
        bind(base,0,satin,1);bind(bs,0,satin,2)
        out=tree.nodes.get('Material Output');out.location=(1162,420)
        bind(satin,0,out,'Surface')
    return m

def tube_material(name,color):
    mat=bpy.data.materials.new('Set • '+name);mat.use_nodes=True
    if hasattr(mat.cycles,'emission_sampling'):mat.cycles.emission_sampling='NONE'
    tree=mat.node_tree
    e=tree.nodes.new('ShaderNodeEmission')
    e.inputs[0].default_value=(*color,1.)
    e.inputs[1].default_value=2.85
    tree.links.new(e.outputs[0],tree.nodes.get('Material Output').inputs[0])
    return mat

class Stage:
    def __init__(self,scene):
        self.scene=scene
        self.standard={ob:(tuple(ob.data.color),ob.data.energy,ob.location.copy()) for ob in scene.objects if ob.type=='LIGHT' and ob.users_collection[0].name.startswith('90 ')}
        self.world=scene.world.node_tree.nodes.get('Background')
        self.neutral=self.world.inputs[1].default_value
        self.old_floor=next(ob for ob in scene.objects if ob.name.startswith('Slate   /'))
        self.exposure=scene.view_settings.exposure
        self.set=bpy.data.collections.new('97  •  Motion picture / practicals')
        scene.collection.children.link(self.set)
        # 将近景反光卡只关联到车身各组，保留地坪的主光与真实车底倒影。
        self.vehicle=bpy.data.collections.new('A526  /  Light receivers')
        groups={g for ob in scene.objects['A526'].children_recursive if ob.type=='MESH'
                for g in ob.users_collection if not g.name.startswith('9')}
        for group in sorted(groups,key=lambda item:item.name):
            self.vehicle.children.link(group)
        self.materials={'dark':wall_material(False),'light':wall_material(True),
            'rose':tube_material('rose',(.94,.147,.373)),
            'ice':tube_material('ice',(.36,.765,1.)),
            'blue':tube_material('cyan',(.024,.216,1.))}
        self.emitters={}
        self.created=[]
    def object(self,name,points,faces,material):
        mesh=bpy.data.meshes.new('Set • '+name)
        mesh.from_pydata([convert(p) for p in points],[],faces)
        mesh.materials.append(self.materials[material])
        mesh.update()
        ob=bpy.data.objects.new('Set • '+name,mesh)
        self.set.objects.link(ob);self.created.append(ob)
        return ob
    def area(self,name,p,t,w,h,power,col,along=None):
        key='Set • '+name
        light=bpy.data.lights.new(key,'AREA')
        light.shape='RECTANGLE';light.size=w;light.size_y=h;light.energy=power;light.color=col
        ob=bpy.data.objects.new(key,light)
        self.set.objects.link(ob);self.created.append(ob)
        if name in ('rear fill','rear floor','trailing type','rear channels','slider','return',
                    'shaft','fork light','pipe','steel','numerals','dash','grip'):
            ob.light_linking.receiver_collection=self.vehicle
        self.emitters[name]=ob
        self.move(ob,p,t,along)
        return ob
    def move(self,ob,p,t,along=None):
        ob.location=convert(p)
        n=convert(V(p)-V(t)).normalized()
        if along is not None:
            y=n.cross(convert(along)).normalized()
            ob.rotation_euler=Matrix((y.cross(n),y,n)).transposed().to_euler()
        else:
            ob.rotation_euler=(-n).to_track_quat('-Z','Y').to_euler()
    def clear(self):
        for obj in self.created:
            db=bpy.data.lights if obj.type=='LIGHT' else bpy.data.meshes
            data=obj.data
            bpy.data.objects.remove(obj,do_unlink=True)
            if not data.users:db.remove(data)
        self.created=[];self.emitters={}
        for lamp,(col,energy,loc) in self.standard.items():
            lamp.data.color=col;lamp.data.energy=energy;lamp.location=loc
            lamp.hide_render=False
        self.world.inputs[1].default_value=self.neutral
        self.scene.view_settings.exposure=self.exposure
        self.old_floor.hide_render=False
    def xyz(self,x,y,z):
        return self.origin+self.across*x+UP*y+self.ahead*z
    def cyc(self,bright):
        # 无摄影拼接。半径 1.93 米的圆弧将地面从水平转至竖直。
        profile=[(-49.,-.00023)]
        radius=1.93
        for i in range(67):
            a=i*pi/132
            profile.append((4.68+radius*sin(a),radius*(1-cos(a))-.00023))
        profile.append((6.61,32.))
        vertices=[self.xyz(x,y,z) for z,y in profile for x in (-42.,42.)]
        faces=[(j,j+1,j+3,j+2) for j in range(0,2*(len(profile)-1),2)]
        ob=self.object('Cove',vertices,faces,'light' if bright else 'dark')
        for p in ob.data.polygons:p.use_smooth=True
    def blade(self,mat,x,bias,h,w):
        # 布景中的实物透光灯条，斜度呼应车身后罩上的图形。
        points=[self.xyz(x+dx+y*bias,y,6.558) for y in (1.91,h) for dx in (-w*.5,w*.5)]
        ob=self.object('Diffusion strip',points,[(0,1,3,2)],mat)
        ob.visible_shadow=False
        ob.visible_camera=False
    def setup(self,cut):
        self.clear()
        self.cut=cut
        key=cut.name
        mode=cut.rig
        self.mode=mode
        if mode=='silk':
            self.scene.view_settings.exposure=-.076
            if cut.setup=='Tray':
                self.old_floor.hide_render=True
                self.area('nose under',(.268,-1.168,-3.025),(.011,.144,-2.441),
                          2.116,.304,84.63,(.779,.909,1.),(1,0,0))
                self.area('keel seam',(-1.777,-.637,-.204),(.016,.062,-.072),
                          4.523,.111,94.8,(.571,.732,.981),(0,0,1))
                self.area('diffuser',(.141,-.447,3.416),(0,.14,2.12),
                          1.641,.167,36.5,(.943,.925,.944),(1,0,0))
                return
            # 环绕时固定反射卡，掠过车尾仍能分辨翼背字标和竖向扩散器。
            self.area('rear fill',(.066,.479,3.818),(0,.811,2.297),1.762,.221,19.7,
                      (.742,.926,1.),(1,0,0))
            self.area('rear floor',(-1.04,.189,3.642),(.031,.174,2.311),.876,.174,7.47,
                      (.587,.768,.951),(1,0,0))
            return
        c=camera(key,.5)
        d=V(c.target)-V(c.eye);d.y=0
        self.ahead=d.normalized() if d.length>.1 else V((0,0,1))
        self.across=self.ahead.cross(UP).normalized()
        self.origin=V((0,0,-.242))
        bright=mode=='ice'
        self.old_floor.hide_render=True
        self.cyc(bright)
        # 单车使用相同的漆面。明暗和蓝粉对比由光源改变。
        self.world.inputs[1].default_value={'ink':.137,'aurora':.109,'eclipse':.028,'indigo':.141,'ice':.394}[mode]
        self.scene.view_settings.exposure={'ink':-.135,'aurora':-.179,'eclipse':-.102,'indigo':-.107,'ice':-.402}[mode]
        if key in ('Pulse','Cylinder','Rotor','Paddles','VWheel','Panel','Cell'):
            self.scene.view_settings.exposure+=.168
        to=self.xyz
        if bright:
            self.area('wash',to(0,4.781,2.95),to(0,2.85,6.61),11,5.1,2904,(.789,.892,1.),self.across)
            self.area('canopy',(0,4.63,-.212),(0,.05,-.213),7.295,4.8,538,(.974,.982,1.),(0,0,1))
        else:
            left,right={'aurora':((.049,.288,1.),(1.,.058,.324)),
                        'ink':((.105,.428,.89),(.443,.621,1.)),
                        'indigo':((.033,.248,.954),(.126,.498,1)),
                        'eclipse':((.048,.194,.82),(.661,.122,.364))}[mode]
            power={'aurora':737,'ink':136,'indigo':596,'eclipse':84}[mode]
            self.area('wash left',to(-3.847,1.881,4.22),to(-2.23,1.402,6.579),3.365,2.656,power,left,self.across)
            self.area('wash right',to(4.285,2.17,4.525),to(2.728,1.16,6.575),3.036,2.468,.782*power,right,self.across)
            if mode=='aurora':
                self.blade('ice',-5.492,.492,9.1,.046)
                self.blade('blue',-5.674,.492,9.1,.008)
                self.blade('rose',5.33,-.399,9.1,.032)
            if mode=='eclipse':
                self.area('rim',to(-.012,2.93,2.996),to(0,.465,0),4.705,.059,144,(.405,.745,1.),self.across)
            if key in ('Tail','VBack','Revolve','Pulse','Flap','Cylinder'):
                self.area('trailing type',(.051,.462,3.779),(0,.843,2.301),1.86,.181,
                          15.83 if key!='Pulse' else 5.1,(.705,.889,1.),(1,0,0))
                self.area('rear channels',(-1.049,.172,3.393),(.029,.175,2.291),.823,.133,
                          5.07 if key!='Pulse' else 2.,(.459,.695,1.),(1,0,0))
            if key=='Pulse':
                self.area('pipe',(-.328,1.144,2.77),(0,.573,2.188),1.06,.091,7.89,(1,.794,.692),(0,0,1))
                self.area('steel',(.593,.619,2.66),(0,.543,2.215),.397,.045,2.36,(.622,.814,1.),(0,1,0))
            if key=='Cylinder':
                self.area('shaft',(-.386,.655,2.551),(.018,.786,2.136),.241,.108,5.851,(.728,.906,1.),(0,1,0))
                self.area('fork light',(.213,.65,2.196),(.004,.793,2.139),.215,.032,.281,(1.,.687,.785),(0,0,1))
            if key in ('VTen','Numeral'):
                self.area('numerals',(-1.014,2.282,.974),(-.149,.608,1.547),1.72,.2,31.,(.929,.989,1.),(0,0,1))
        self.area('slider',(-3.,1.68,-2.),(0,.41,-.39),2.915,.079,73.,(.672,.832,1.),(0,1,0))
        self.area('return',(2.51,1.535,.694),(0,.453,.36),4.361,.133,82.,(1.,.194,.464),(0,0,1))
        if key in ('Paddles','Panel','Pilot','VWheel','VCap','Cell'):
            self.area('dash',(.234,.793,-.435),(0,.61,-.693),.223,.111,.514,(.251,.658,1.),(0,1,0))
            self.area('grip',(-.248,.755,-.38),(-.038,.593,-.628),.304,.048,.173,(1.,.26,.463),(0,1,0))
    def pose(self,t):
        mode=self.mode;name=self.cut.name
        if mode=='silk':return
        h=ease(t)
        level=1.
        sweep=1.
        if name=='Spark':
            level=.018+.339*smooth(t,.056,.856)
            sweep=.026+.876*smooth(t,.016,.726)
        if name=='Profile':
            level=.792-.272*smooth(t,.12,1)
            sweep=.791
        if name=='Pulse':
            level=.487
        if name=='Tail':
            level=.698
        if name in ('Paddles','Cell','VCap'):
            level=.895
        if name=='Panel':
            level=.332+.568*smooth(t,0,.31)
        for ob,(color,watts,base) in self.standard.items():
            strength={'ice':.791,'ink':.721,'indigo':.746,'aurora':.702,'eclipse':.714}[mode]
            if ob.name in ('Edge  /  left','Edge  /  aft','Flash  /  roof'):
                strength=max(strength,.916)
                if name=='Spark':
                    strength*=1.58
            elif ob.name=='Soft key':
                strength*=.865
            elif ob.name=='Card':
                strength*=.54
            elif ob.name=='Sweep':
                strength*=.39
            ob.data.energy=watts*strength*level
        if name=='Spark':
            self.emitters['rim'].data.energy=24.9+122*smooth(t,.009,.479)
        if name in ('Spark','Profile'):
            for n in ('wash left','wash right'):
                self.emitters[n].data.energy=(.174+.826*sweep)*(109 if n=='wash left' else 71)
        slider=self.emitters['slider']
        self.move(slider,(-3.665,1.665+.669*h,mix(-3.564,2.683,h)),(-.321,.607,mix(-1.621,1.119,h)),(0,1,0))
        slider.data.energy=(55.7 if mode=='ice' else 83.1)*sweep
        returning=self.emitters['return']
        returning.data.energy={'ice':12.,'ink':35.,'indigo':134.,'aurora':163.,'eclipse':104.}[mode]*sweep
        self.move(returning,(2.615,1.092+1.07*h,.354+.682*h),(0,.412,.071),(0,0,1))


# 复用原有七张定妆照片棚里的水泥、地面树脂、金属和灯管。
# 补充六机位在摄影副本上建立，各镜头只引用同一组底层赛车对象。
CAMPAIGN=('Profile','Ten','Bow','Airfoil','Gantry','Collection')

class LaunchBay(Stage):
    def __init__(self,base,key):
        self.key=key
        self.scene=s=bpy.data.scenes.new(f'{8+CAMPAIGN.index(key):02d}  •  Launch   /   '+key)
        s['A526 plate']=key
        for coll in list(base.collection.children):
            if not coll.name.startswith('9'):s.collection.children.link(coll)
        self.cam=cam=next(o for o in base.objects if o.type=='CAMERA' and o.data.name==key)
        s.collection.objects.link(cam)
        s.camera=cam
        self.set=bpy.data.collections.new('96  •  Launch   /   '+key)
        s.collection.children.link(self.set)
        self.vehicle=bpy.data.collections.new('A526   /   '+key+'   /   receivers')
        for coll in list(s.collection.children):
            if coll!=self.set:self.vehicle.children.link(coll)
        self.created=[];self.emitters={}
        self.materials={m.name[8:]:m for m in bpy.data.materials if m.name.startswith('Bay  /  ')}
        s.world=base.world.copy()
        s.world.name='Campaign   /   '+key
        sky=s.world.node_tree.nodes.get('Background')
        sky.inputs[0].default_value=(.081,.116,.175,1)
        sky.inputs[1].default_value={'Profile':.453,'Collection':.343,'Gantry':.097,'Bow':.101,
                                     'Ten':.146,'Airfoil':.141}[key]
        s.unit_settings.system='METRIC'
        s.render.engine='CYCLES'
        s.view_settings.view_transform='Khronos PBR Neutral'
        s.view_settings.exposure={'Profile':-.085,'Gantry':-.235,'Collection':-.15,
                                  'Ten':-.303,'Bow':-.241,'Airfoil':-.276}[key]
        s.render.resolution_x=3840;s.render.resolution_y=2560;s.render.resolution_percentage=100
        s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
        s.render.image_settings.compression=22
        s.render.filepath='//frames/Campaign/'+key+'.png'
        c=s.cycles
        c.max_bounces=5;c.diffuse_bounces=2;c.glossy_bounces=3;c.transparent_max_bounces=16
        c.sample_clamp_indirect=4.7;c.samples=80;c.adaptive_min_samples=12
        c.use_adaptive_sampling=True;c.adaptive_threshold=.013;c.use_denoising=True
        c.seed=526;c.device='CPU'
        def to_car(v):
            return V((v.x,v.z,-v.y))
        mat=cam.rotation_euler.to_matrix()
        self.eye=to_car(cam.location)
        self.z=to_car(mat@V((0,0,-1)))
        self.u=to_car(mat@V((1,0,0)))
        self.v=to_car(mat@V((0,1,0)))
        self.depth=V((self.z.x,0,self.z.z)).normalized()
        self.wall_depth={'Collection':32.31,'Profile':28.27,'Gantry':20.15}.get(key,15.)
        self.tiles={}
        self.floor()
        if key=='Profile':self.side()
        elif key=='Collection':self.doors()
        elif key=='Gantry':self.overhead()
        else:self.close()
        self.optic()
        for (name,material),(vertices,faces) in self.tiles.items():
            self.object(key+'   /   '+name,vertices,faces,material)
        print('Bay',key,len(self.created),'set elements',flush=True)

    def ray(self,x,y):
        # 只将原图上的布景测量点反投影到墙或吊架面，原片不参与任何贴图。
        return self.z+((x-320)*self.u+(640/3-y)*self.v)*(36./self.cam.data.lens/640.)
    def point(self,x,y,front=0.):
        ray=self.ray(x,y)
        return self.eye+ray*((self.wall_depth-front)/ray.dot(self.depth))
    def prism(self,name,mat,pts,normal):
        # 同类型的支架与门窗组批，间隙和厚度仍在几何中保留。
        v,f=self.tiles.setdefault((name,mat),([],[]));i=len(v)
        a,b,c,d=pts
        if (b-a).cross(d-a).dot(normal)>0:b,d=d,b
        v.extend((a,b,c,d,a+normal,b+normal,c+normal,d+normal))
        f.extend(tuple(i+n for n in face) for face in (
            (0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)))
    def panel(self,name,mat,x,y,w,h,front=0.,thick=.039):
        pts=[self.point(u,v,front) for u,v in ((x,y),(x+w,y),(x+w,y+h),(x,y+h))]
        self.prism(name,mat,pts,self.depth*thick)
    def rib(self,name,mat,a,b,w,front,thick=.039):
        d=V((b[1]-a[1],a[0]-b[0])).normalized()*(w/2)
        pts=[self.point(q[0]+s*d.x,q[1]+s*d.y,front) for q,s in [(a,1),(b,1),(b,-1),(a,-1)]]
        self.prism(name,mat,pts,self.depth*thick)
    def beam(self,name,mat,a,b,w,h):
        a=V(a);b=V(b)
        v=(b-a).normalized()
        n=UP if abs(v.y)<.9 else self.depth
        off=v.cross(n).normalized()*w*.5
        normal=off.cross(v).normalized()*h
        self.prism(name,mat,[q+s*off-.5*normal for q,s in [(a,1),(b,1),(b,-1),(a,-1)]],normal)
    def concrete(self,label,colors,scale=(1.,1.,1.)):
        # 沿用车库面层的多频噪声和双凹凸节点，另设偏色与修补斑块大小。
        slab=self.materials['cement'].copy();slab.name='Campaign   /   '+label
        self.materials[label]=slab
        for n in slab.node_tree.nodes:
            if n.type=='VALTORGB':
                for stop,rgb in zip(n.color_ramp.elements,colors):stop.color=(*rgb,1)
            if n.type=='VECT_MATH' and n.operation=='MULTIPLY':
                n.inputs[1].default_value=scale
    def floor(self):
        surface=self.materials['resin'].copy()
        surface.name='Campaign   /   wet concrete '+self.key
        self.materials['cast']=surface
        for n in surface.node_tree.nodes:
            if n.type=='MAP_RANGE':
                n.inputs[3].default_value=.146;n.inputs[4].default_value=.496
        floor=[V((x,-.00021,z)) for x,z in ((-39,-37),(39,-37),(39,42),(-39,42))]
        self.prism('resin slab','cast',floor,-UP*.1)
        for x in (-14.26,-8.93,-3.611,1.702,7.013,12.323):
            self.beam('casting joints','angle',(x,-.000129,-12.5),(x,-.000129,39),.014,.000081)
        for z in (-12.37,-7.31,-2.253,2.8,7.86,12.91,17.97,23.026):
            self.beam('casting joints','paint',(-22.,-.000154,z),(22.,-.000154,z),.01,.000041)
    def flood(self,name,x,y,w,h,level,color,offset=4.2):
        p=self.point(x,y)
        self.area(name,p-self.depth*offset,p,w,h,level,color,self.depth.cross(UP))
    def flags(self,labels,prefixes):
        # 以光源关联模拟遮扉，限制光带到指定部件，保留其它部位的环境反射。
        mask=bpy.data.collections.new('Cut   /   '+self.key+'   /   '+labels[0])
        for group in self.vehicle.children:
            if group.name.startswith(prefixes):mask.children.link(group)
        for label in labels:self.emitters[label].light_linking.receiver_collection=mask

    def side(self):
        # 正侧视图。四跨带磨砂细棱窗的厂房，竖向支撑、腰线和电气管分别有厚度。
        self.concrete('plaster',[(.059,.056,.053),(.098,.096,.094),(.134,.125,.119)],(1.,1.,.8))
        self.concrete('panel ledge',[(.026,.023,.037),(.041,.032,.043),(.051,.041,.058)],(1.,1.,1.))
        self.panel('back wall','plaster',-154,0,959,302)
        self.panel('dado','lower wall',-144,234,953,62,.054)
        self.panel('ceiling shadow','panel ledge',-180,-158,1000,231,.17)
        self.panel('lintel','duct',-161,166,993,3.25,.155)
        self.panel('whaling bar','steel',-170,161,1000,3.66,.162)
        self.panel('ground channel','angle',-170,280,1000,1.9,.211)
        # 窗格发光和照亮地面的区域灯分开，玻璃只直接参与成像与反射。
        mat=tube_material('fluted glass',(.439,.563,.553))
        tex=mat.node_tree.nodes
        glow=next(n for n in tex if n.type=='EMISSION')
        # 摄影棚玻璃的丝印层弱化斜向镜面透射，避免把整个近处地坪灼白。
        ray=tex.new('ShaderNodeLightPath');ray.location=(-661,-386)
        gain=tex.new('ShaderNodeMapRange');gain.location=(-378,-216)
        gain.inputs[3].default_value=2.51;gain.inputs[4].default_value=.061
        mat.node_tree.links.new(ray.outputs['Is Glossy Ray'],gain.inputs[0])
        mat.node_tree.links.new(gain.outputs[0],glow.inputs[1])
        self.materials['flute']=mat
        for i in range(4):
            x=20+144*i
            self.panel('steel frame','angle',x-3,74.4,119,85,.278)
            self.panel('glass','flute',x,78,113,78,.302)
            for j in range(1,53):
                self.panel('glazing detail','shutter',x+113*j/53.,78,.094,78,.31,.007)
            for j in range(4):
                self.panel('stile','angle',x+37.66*j-1.21,76.8,2.37,80.1,.411)
                self.panel('stile highlight','steel',x+37.66*j-.4,76.8,.71,80.1,.432)
                self.panel('glass bar','angle',x-.2,78+26*j-.886,113.94,1.772,.427)
            for x0 in (x-4.8,x+117):
                self.panel('window beam','steel',x0,40,2.11,125,.354)
            lamp=self.point(x+56.5,114,.56)
            light=self.area('arches '+str(i),lamp,(0.,0.,lamp.z),4.75,3.29,845,(.616,.757,.914),(0,0,1))
            light.light_linking.receiver_collection=self.vehicle
        for i in range(-1,5):
            x=6+144*i
            self.panel('columns','steel',x-5.3,-88,10.6,375,.41)
            self.panel('column core','duct',x-2.22,137.,4.44,146,.489)
            for dx in (-6,4.2):
                self.panel('flanges','angle',x+dx,-86,1.61,371,.576)
            self.rib('wall straps','steel',(x,77),(x+53,-2),3.8,.687)
            self.rib('wall straps','steel',(x,77),(x-56,1),3.7,.694)
            self.rib('roof tie','duct',(x-33,5),(x+93,5),1.5,.815)
            self.rib('joists','steel',(x-8,57),(x+47,2),2.6,.319)
            self.rib('joists','steel',(x+8,57),(x-47,2),2.6,.316)
        for x in [33,125,207,294,386,475,588,623]:
            self.panel('switchbox','shutter',x,232,10.7,21,.822)
            self.panel('switch rail','steel',x,237,13.1,1.02,.902)
            self.panel('cable drop','duct',x+2.88,195,1.332,41.4,.825)
        for i,y in enumerate([194.,200.6,204.,214.,219.2,222.]):
            self.panel('conduit','duct' if i in (1,2) else 'angle',-47,y,807,1.438 if i!=3 else 2.442,.803)
            self.panel('conduit highlight','steel',-47,y-.18,807,.29,.834)
        self.rib('diagonal','angle',(584,286),(659,128),5.6,.928)
        self.rib('diagonal','duct',(588,286),(663,128),1.4,.933)
        self.panel('lamp head','daylight',205.6,17.53,5.8,3.24,.776)
        self.flood('factory dusk',239.,237.,15.,3.,1063,(.953,.818,.733),6.45)
        self.flood('factory blue',518.,202.,11.,5.,634,(.718,.827,1.),5.09)
        self.flood('left return',73.,256.,8.,4.5,731,(.576,.751,1.),4.91)
        self.flood('roof interior',259.,57.,19.8,3.59,368,(.967,.615,.513),6.781)
        self.area('upper window',(-.118,6.95,2.871),(0.,.15,-.003),4.81,2.54,453,(.572,.751,1.),(0,0,1))
        self.area('sliding bank',(-3.712,3.03,-1.862),(0.,.351,-.26),5.961,.843,375,(.692,.888,1.),(0,0,1))
        self.area('paint strip',(-2.14,1.314,2.513),(-.375,.369,.228),2.657,.132,44,(.676,.814,1.),(0,0,1))
        self.area('wing face',(-1.98,1.54,-4.421),(-.106,.382,-1.411),2.212,.232,58,(.865,.964,1.),(1,0,0))
        self.area('tire shoulder',(2.649,2.26,.445),(0,.31,-.168),6.109,.911,167,(.478,.715,1.),(0,0,1))
        for name in ('upper window','sliding bank','paint strip','wing face','tire shoulder'):
            self.emitters[name].data.energy*=.621
            self.emitters[name].light_linking.receiver_collection=self.vehicle
        self.area('floor grazing left',(2.63,1.66,-3.92),(.05,0.,-2.62),3.7,1.974,29.8,(.758,.895,1.),(0,0,1))
        self.area('floor grazing right',(2.83,1.729,4.37),(.128,0.,2.71),3.158,1.97,29.19,(.714,.918,1.),(0,0,1))
        self.area('skirt',(1.025,2.02,.333),(-.063,0.,-.04),5.167,2.182,6.817,(.604,.634,.717),(0,0,1))
        self.area('sill bounce',(-2.42,.926,1.417),(-.563,.24,-.122),3.221,.581,
                  45.16,(.951,.854,.834),(0,0,1))
        self.flags(['sill bounce'],('08 ','09 ','09B ','04 '))
        # 堆叠的水平柔光加强侧箱下沿、轮胎和暗色底板的层次。白字蒙版单独受光。
        self.area('bottom panel',(-2.53,.341,-.67),(-.757,.178,-.231),3.49,.272,12.42,
                  (.926,.896,.913),(0,0,1))
        self.flags(['bottom panel'],('04 ','08 ','09B ','10 '))
        self.area('profile decals',(-2.12,1.48,-.18),(-.63,.427,-.164),3.114,.914,41.7,
                  (1.,.986,.987),(0,0,1)).visible_glossy=False
        ink=bpy.data.collections.new('Cut   /   Profile   /   lettering')
        for ob in self.vehicle.all_objects:
            if ob.name.startswith(('Ink  /  BWT','Ink  /  MSC','Ink  /  Delphi','Ink  /  ADA')):
                ink.objects.link(ob)
        self.emitters['profile decals'].light_linking.receiver_collection=ink
        for label in ('floor grazing left','floor grazing right'):
            self.emitters[label].data.energy*=.648
        self.area('ground card',(-2.73,.32,.174),(-4.26,0.,.218),2.596,.286,.573,
                  (.978,.921,.665),(0,0,1))
        # 重建侧影前景两道混凝土伸缩缝及橡胶填条。
        for start,end in [((-1.72,-.000114,-1.614),(-6.82,-.000114,-.603)),
                          ((-1.18,-.000114,1.863),(-6.69,-.000114,1.509))]:
            self.beam('seal channels','angle',start,end,.016,.000108)
        for n in self.materials['cast'].node_tree.nodes:
            if n.type=='MAP_RANGE':n.inputs[3].default_value=.337;n.inputs[4].default_value=.619
            if n.type=='BUMP':n.inputs['Strength'].default_value*=.713

    def weathering(self,name,rects,col,offset,rate,vertical,lo,high):
        # 在钢板表面分布锈水、脱漆和灰泥污迹。局部坐标控制范围，三维噪声控制真实尺度。
        # 遮罩不读取图像。移动或调整相机后，污迹仍附着在门板上。
        mat=bpy.data.materials.new('Hangar   /   '+name)
        mat.use_nodes=True
        nt=mat.node_tree;nodes=nt.nodes
        def node(key,x,y):
            ob=nodes.new('ShaderNode'+key);ob.location=(x,y)
            return ob
        bs=nodes.get('Principled BSDF');bs.location=(88,203)
        bs.inputs['Base Color'].default_value=(*col,1.)
        bs.inputs['Roughness'].default_value=.874
        geom=node('NewGeometry',-1401,301)
        scale=node('VectorMath',-1195,297);scale.operation='MULTIPLY'
        scale.inputs[1].default_value=(1.,1.,vertical)
        nt.links.new(geom.outputs['Position'],scale.inputs[0])
        grain=node('TexNoise',-961,314)
        grain.inputs['Scale'].default_value=rate
        grain.inputs['Detail'].default_value=5.61
        grain.inputs['Roughness'].default_value=.676
        grain.inputs['Distortion'].default_value=.315
        nt.links.new(scale.outputs[0],grain.inputs['Vector'])
        uv=node('TexCoord',-1392,-122)
        dist=node('VectorMath',-1141,-137);dist.operation='DISTANCE'
        dist.inputs[1].default_value=(.5,.5,0)
        nt.links.new(uv.outputs['UV'],dist.inputs[0])
        falloff=node('Math',-695,42);falloff.operation='MULTIPLY_ADD'
        falloff.inputs[1].default_value=-.641
        nt.links.new(dist.outputs['Value'],falloff.inputs[0])
        nt.links.new(grain.outputs['Fac'],falloff.inputs[2])
        fade=node('MapRange',-462,144);fade.interpolation_type='SMOOTHSTEP'
        fade.inputs[1].default_value=lo;fade.inputs[2].default_value=high
        nt.links.new(falloff.outputs[0],fade.inputs[0])
        clear=node('BsdfTransparent',82,423)
        surface=node('MixShader',417,304)
        nt.links.new(fade.outputs[0],surface.inputs[0])
        nt.links.new(clear.outputs[0],surface.inputs[1])
        nt.links.new(bs.outputs[0],surface.inputs[2])
        out=nodes.get('Material Output');out.location=(631,292)
        nt.links.new(surface.outputs[0],out.inputs['Surface'])
        self.materials[name]=mat
        vertices=[];faces=[]
        for i,(x,y,w,h) in enumerate(rects):
            for a,b in ((-1,-1),(1,-1),(1,1),(-1,1)):
                vertices.append(self.point(x+w*a*.5,y+h*b*.5,offset+i*.00046))
            faces.append(tuple(4*i+j for j in range(4)))
        ob=self.object('Surface   /   '+name,vertices,faces,name)
        ob.visible_shadow=False
        uv=ob.data.uv_layers.new(name='Stain')
        for i,loop in enumerate(uv.data):loop.uv=((0,0),(1,0),(1,1),(0,1))[i%4]

    def doors(self):
        # 正面大景仅摆放 10 号车，保留发布合影的门框、格构、锈水痕和地面反光。
        self.concrete('aged coating',[(.211,.208,.192),(.353,.331,.309),(.435,.41,.392)],(1.47,.78,.413))
        self.concrete('aged lintel',[(.062,.054,.041),(.122,.107,.097),(.212,.177,.139)],(1.19,.477,.51))
        self.concrete('painted steel',[(.014,.037,.058),(.032,.075,.109),(.05,.135,.173)],(2.913,.49,.31))
        self.concrete('cross face',[(.046,.045,.034),(.178,.152,.133),(.298,.275,.245)],(1.471,.521,1.2))
        self.concrete('rust',[(.018,.011,.004),(.119,.071,.032),(.363,.202,.066)],(.436,4.89,.263))
        self.concrete('upper track',[(.023,.021,.023),(.063,.055,.056),(.079,.074,.071)],(.789,.532,.716))
        self.concrete('masonry',[(.128,.104,.092),(.197,.176,.164),(.253,.226,.197)],(1.,.9,.521))
        self.panel('rail wall','aged coating',-206,-103,1080,317)
        self.panel('rail shade','upper track',-206,-103,1080,141.2,.226)
        self.panel('upper tone','aged lintel',-136,38.18,983,46.15,.143)
        self.panel('plinth','masonry',-75,177.,835,33,.201)
        self.panel('mortar line','angle',-62,207,780,1.91,.36)
        for k in range(17):
            x=1.84+k*40.05
            self.panel('plinth joint','cement',x,178,.42,28,.26)
            self.panel('bracket seat','cement',x+5.2,183.8,12.43,.654,.284)
            self.rib('bracket seat','cement',(x+5.3,184),(x+5.8,179.1),.447,.284)
            self.rib('bracket seat','cement',(x+17.6,184),(x+14.3,179.),.432,.284)
            self.panel('lock lug','steel',x+5.6,182.76,.58,.62,.324)
            self.panel('lock lug','steel',x+16.7,182.76,.58,.62,.324)
        for k in range(4):
            x=161*k
            self.panel('wheel cover','angle',x-23.6,201.5,47.2,2.14,.495)
            for off in (-17.,-11.,10.,17.):
                self.panel('track wheel','steel',x+off,203.07,2.37,3.52,.547)
        self.panel('blue patch high','painted steel',351.5,39.1,26.12,7.83,.155)
        self.panel('blue patch end','painted steel',562.5,38.2,24.61,44.18,.154)
        self.weathering('chips',[(46,73,30,32),(55,79,22,13),(129,74,32,28),
                                 (199,71,47,34),(203,56,26,40),(276,66,39,53),
                                 (362,55,26,37),(434,61,24,61),(501,61,17,32)],
                        (.006,.004,.008),.17,8.532,.688,.361,.427)
        self.weathering('oxide',[(18+40*i+11.72*cos(i*3.631),60+7*sin(i*5.24),8+(i%4)*2.37,79) for i in range(16)]+
                        [(204,174,21,12),(361,173,20,14),(446,173,19,9),(171,62,26,77)],
                        (.172,.072,.022),.207,8.723,.084,.328,.647)
        self.weathering('plinth dirt',[(8+18.9*i+6.89*cos(8.82*i),202.+3.6*sin(i*2.631),
                         22.12+25.359*cos(2.741*i)**2,10.+17.*cos(2.*i)**2) for i in range(34)]
                         +[(31,187,24,23),(144,182,31,26),(183,186,19,33),(333,185,71,42),
                           (470,188,26,44),(591,182,39,16),(616,188,20,35)],
                        (.037,.028,.021),.315,9.42,.795,.383,.601)
        for j in range(4):
            x=1+160.2*j
            if j!=2:
                self.panel('blue area','painted steel',x+(80 if j==1 else 0),85.43,160 if not j else 80,48.2,.157)
            for k in range(1,4):
                self.panel('ribbed metal','cement',x+40.05*k,37.68,.761,140.1,.233,.013)
                self.panel('rolled edge','cross face',x+40.05*k+.61,37.68,.467,140.1,.256,.017)
                for r in range(19):
                    self.panel('rivet','angle',x+40.05*k-.14,39.71+r*7.491,.571,.719,.297,.012)
            for k in range(14):
                x0=x+((17.453*k+j*12.610)%158.65)
                for y in (38.55,85.4,134.1):
                    h=(2.1+27.8*(.5+.5*sin(41.67*x0+y))**3)
                    self.panel('runoff','rust',x0,y,.13+.724*(.5+.5*cos(27.3*x0)),h,.196,.015)
            for y in (38.,84.9,133.5,176.9):
                self.panel('girt','angle',x-.5,y-1.76,161.9,3.36,.312)
                self.panel('rail','rust',x-.5,y+.876,161.9,.776,.341)
            for dx in [0.,80.34,160.01]:
                self.panel('door rail','steel',x+dx-2.14,-104,4.28,282,.454)
                self.panel('track','cross face',x+dx-.957,-104,1.91,282,.505)
            for y0 in (84.98,133.4):
                if y0<100:
                    for dx,dy in [(-1.,-1.),(-1.,1.),(1.,-1.),(1.,1.)]:
                        a=(x+80.34,y0);b=(x+80.34+dx*79.63,y0+dy*92.26)
                        self.rib('brace edge','angle',a,b,2.931,.617)
                        self.rib('brace','cross face',a,b,1.978,.662)
                self.rib('gusset','steel',(x+76.04,y0-4.3),(x+84.64,y0+4.3),12.163,.716)
                for off in (-4.,4.):
                    self.panel('bolt','duct',x+80.13+off,y0-.37,.69,.74,.756)
                    self.panel('bolt','duct',x+80.13,y0+off-.37,.69,.74,.756)
            self.panel('hinge','angle',x-1.7,137.6,3.4,41.7,.651)
            for dx in (-3.76,76.9,157.3):
                self.panel('old seals','rust',x+dx,36.9,1.178,140.3,.288,.011)
        self.panel('gate jamb','steel',316.1,-26.,7.62,232,.766)
        self.panel('meeting point','angle',319.,47.,3.78,159.91,.817)
        self.panel('opening below','daylight',317.11,206.88,8.,.65,.94)
        self.panel('daylight gap','daylight',320.99,183.,.51,24.73,.975)
        self.flood('centre wall',320.,153.,15.842,6.546,1442,(.899,.89,.897),6.07)
        self.flood('wall left',91.,158.,9.897,6.26,1348,(.911,.917,.998),7.441)
        self.flood('wall right',557.,163.,10.03,8.31,1168,(.925,.885,.824),6.88)
        for i,x in enumerate((-7.61,-4.,0.,4.13,7.66)):
            self.area('portal '+str(i),(x,4.05,9.91),(x/1.79,0,3.96),2.5,3.378,
                      23.1 if i!=2 else 8.7,(.497,.734,1.),(1,0,0))
        self.area('canopy over nose',(-1.2,4.34,-2.496),(0,.293,-.685),3.418,.746,322,(.791,.878,1.),(1,0,0))
        self.area('left line',(2.17,2.671,.454),(0,.496,-.317),4.043,.185,143,(.456,.644,.987),(0,0,1))
        self.area('right line',(-2.479,2.131,.48),(0,.466,-.291),4.73,.169,167,(.739,.851,1.),(0,0,1))
        self.area('front wash',(.084,1.479,-5.948),(0,.386,-1.684),4.353,1.21,152,(.841,.856,.925),(1,0,0))
        for k in ('canopy over nose','left line','right line','front wash'):
            self.emitters[k].light_linking.receiver_collection=self.vehicle
            self.emitters[k].data.energy*=.827
        self.materials['cast'].node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=.17
        for n in self.materials['cast'].node_tree.nodes:
            if n.type=='BUMP':n.inputs['Strength'].default_value*=.246
            if n.type=='MAP_RANGE':n.inputs[3].default_value=.233;n.inputs[4].default_value=.392
            if n.type=='VECT_MATH' and n.operation=='MULTIPLY':
                n.inputs[1].default_value=(.651,.842,1.)
        self.area('crown rim',(0.,3.91,1.836),(0.,.53,-.431),5.81,.51,157.,(.571,.716,1.),(1,0,0)).light_linking.receiver_collection=self.vehicle
        self.area('door reflection',(0.,1.167,9.711),(0.,.016,.328),.085,1.02,.956,(.748,.894,1.),(1,0,0))
        self.area('near floor',(-.441,2.276,.702),(-.244,.02,-2.194),6.799,2.944,27.55,(.92,.778,.689),(1,0,0))
        for i,x in enumerate((-3.43,.051,3.454)):
            self.area('portal light '+str(i),(x,.706,-1.843),(.772*x,.004,-4.215),.873,.912,
                      1.24 if i!=1 else 2.31,(.591,.831,.961),(1,0,0))
        self.area('soft pavement',(.424,1.452,2.48),(.123,.01,1.847),14.29,7.77,
                  51.93,(.929,.859,.811),(1,0,0)).visible_glossy=False
        self.beam('seam floor','angle',(-.699,-.000115,-9.),(-.39,-.000115,11.),.023,.00008)
        self.beam('seam floor','angle',(-12.,-.000114,-4.61),(12.,-.000114,-4.61),.015,.00008)
        self.beam('seam floor','angle',(2.048,-.000119,-7.),(2.294,-.000119,2.889),.019,.00008)

    def overhead(self):
        # 吊灯端点来自同日 launch7。实际灯管处于距地约 3.43 米的水平吊架上。
        self.concrete('far plane',[(.026,.023,.025),(.04,.038,.043),(.056,.053,.058)])
        self.concrete('corner',[(.009,.012,.018),(.02,.021,.027),(.024,.024,.029)])
        self.panel('back','far plane',-140,-165,1040,387)
        self.panel('corner','corner',374.5,-85,438,302,.091)
        self.panel('kick','steel',-159,208.3,1036,14.5,.076)
        self.panel('pier','angle',373.8,-53.,1.704,266.,.19)
        self.panel('conduit','steel',326.,197.,107.,1.327,.342)
        self.panel('ceiling cover','sink',-17.,-150.,720.,173.,.527)
        for x in (44.,156.,263.,339.,427.,515.):
            self.panel('clips','steel',x,195.,1.138,19.,.339)
        self.flood('pool',226.,140.,7.7,4.88,381,(.926,.729,.746),5.27)
        self.flood('rust',342.,204.,5.84,2.974,117,(1.,.525,.363),4.309)
        rows=[
            [(-19,39,6,55),(7,59,16,67)],
            [(89,29,97,39),(92,40,95,50),(95,52,96,59),(96,62,96.5,65.5)],
            [(183,69,190,63),(191.5,62,201,53),(202.5,52,214,46),(215.5,45,230,35)],
            [(248,72,263,66),(267,64,282,59),(286,57,306,47),(311,46,337,39)],
            [(331,76,349,67),(354,65,374,60.5),(381,57,409,53),(415,52,449,41)]]
        def lift(x,y):
            v=self.ray(x,y)
            return self.eye+v*((3.43-self.eye.y)/v.y)
        anchor=[]
        for j,row in enumerate(rows):
            first=lift(*row[0][:2]);last=lift(*row[-1][2:])
            direction=(last-first).normalized()
            ends=[first-.113*direction,last+.117*direction]
            for dh in (.336,.406):
                self.beam('carrier','steel',ends[0]+dh*UP,ends[1]+dh*UP,.033,.028)
            anchor.append([ends[0].lerp(ends[1],v)+.591*UP for v in (.14,.86)])
            for i,(x,y,v,u) in enumerate(row):
                a=lift(x,y);b=lift(v,u);p=(a+b)*.5;d=(b-a).normalized()
                self.beam('strip','LED',a,b,.042,.045)
                for pt in (a,b):
                    self.beam('tube ends','duct',pt-.009*d,pt+.009*d,.049,.047)
                self.beam('drop wire','wire',p+.017*UP,p+.617*UP,.014,.015)
                self.beam('grip','duct',p+.218*UP,p+.29*UP,.047,.037)
                self.beam('clamp','angle',p+.317*UP,p+.431*UP,.065,.042)
                self.area(f'tube {j}.{i}',p-.026*UP,(p.x,.13,p.z),(b-a).length,.087,
                          19.61*(b-a).length,(.523,.801,1.),d)
        for i in range(2):
            a,b=anchor[0][i],anchor[-1][i]
            for h in (0,.204):self.beam('truss rail','steel',a+h*UP,b+h*UP,.056,.041)
            for k in range(33):
                self.beam('lattice','duct',a.lerp(b,k/33)+UP*(.204*(k%2)),
                          a.lerp(b,(k+1)/33)+UP*(.204*((k+1)%2)),.011,.012)
        self.area('top card',(-.835,3.2,-1.283),(0,.27,-.336),3.534,.612,102,(.813,.918,1.),(1,0,0)).visible_glossy=False
        self.area('far card',(2.216,2.138,.518),(.022,.486,-.421),4.083,.172,93,
                  (.497,.719,1.),(0,0,1)).visible_glossy=False
        self.area('ribbon',(-2.671,1.993,1.301),(-.04,.28,.178),3.968,.125,
                  54,(.833,.882,1.),(0,0,1))
        self.area('sunset',(-.014,2.284,4.007),(.077,.516,1.094),2.51,.247,
                  35.2,(.968,.502,.468),(1,0,0))
        for name,light in self.emitters.items():
            if name not in ('pool','rust'):
                light.light_linking.receiver_collection=self.vehicle
            if name.startswith('tube '):light.visible_glossy=False
        # 将细条倒影从粉色鼻段移到蓝色徽标和进气口上，保留轮胎表面漫反射。
        self.area('blue glint',(1.45,1.876,-.535),(-.022,.416,-2.56),1.143,.291,
                  6.39,(.023,.881,.75),(0,0,1)).visible_diffuse=False
        self.flags(['blue glint'],('01 ','02 '))
        self.area('pool on concrete',(-2.,1.981,4.313),(-2.874,.03,3.419),
                  3.84,1.425,8.243,(.913,.679,.594),(1,0,0))
        self.area('blue over floor',(.631,2.518,1.977),(-.638,.07,-.818),
                  5.23,3.761,11.383,(.325,.691,.81),(1,0,0))
        self.flood('rear spill',431.,139.,8.47,4.13,317,(.853,.759,.787),6.61)
        self.area('wall scatter',(-2.121,3.812,1.443),(-2.482,.23,2.319),
                  4.71,2.63,69.165,(.968,.728,.663),(0,0,1)).visible_glossy=False
        self.materials['cast'].node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=.167
        for n in self.materials['cast'].node_tree.nodes:
            if n.type=='BUMP':n.inputs['Strength'].default_value*=.764

    def close(self):
        # 大灯箱负责可读性，窄灯控制漆面高光形状，小型擦光只打在翼缘和胎肩。
        z=-2.04 if self.key=='Bow' else 1.32
        self.area('skylight',(.51,4.67,z-.172),(.037,.436,z),2.925,1.99,139,(.694,.824,1.),(0,0,1))
        if self.key=='Ten':
            self.cam.data.dof.aperture_fstop=1.14
            self.emitters['skylight'].data.energy=13.1
            self.area('main bank',(-1.474,2.934,1.917),(-.333,.507,1.19),2.463,.906,112,(.896,.899,1.),(0,0,1)).visible_glossy=False
            self.area('blue bank',(.356,2.814,-.29),(-.106,.68,.909),1.881,.487,39.2,(.296,.838,.914),(0,0,1))
            cyan=self.area('cyan side',(-2.15,1.637,-.163),(-.069,.623,.815),3.131,1.586,106.5,
                           (.001,.961,.318),(0,0,1))
            reach=self.area('secondary',(.051,3.283,1.206),(-.061,.869,.855),1.036,.793,18.44,
                            (.003,.847,.491),(0,0,1))
            self.area('satellite',(-2.449,.962,.813),(-.54,.434,.869),2.708,.193,21,(.333,.784,.923),(0,0,1))
            self.area('rear fill card',(.691,1.678,2.79),(-.019,.595,1.517),.904,.215,7.9,(.836,.861,1.),(1,0,0))
            self.area('cap fill',(-1.663,1.749,2.662),(-.139,.627,1.609),1.119,.823,13.61,(1.,.919,.918),(1,0,0))
            self.area('wing tangent',(-.739,1.52,1.823),(-.477,.882,2.255),.701,.437,4.86,(.997,.618,.679),(1,0,0))
            self.flags(['main bank','satellite'],('01 ','02 ','03 ','04 ','05 '))
            self.flags(['blue bank','cap fill'],('05 ',))
            # 蓝色车漆专用反光板绕开车号和白色转印，避免白字被染成青绿。
            blue=bpy.data.collections.new('Reflector   /   Alpine blue')
            for group in self.vehicle.children:
                if group.name.startswith(('04 ','05 ')):
                    for ob in group.objects:
                        if ob.type=='MESH' and ob.data.materials.get('Bleu Alpine') and ob.name not in blue.objects:
                            blue.objects.link(ob)
            for ob in (cyan,reach):
                ob.visible_diffuse=False
                ob.light_linking.receiver_collection=blue
            self.area('tire trace',(-1.267,1.122,1.432),(-.904,.334,1.651),1.155,1.,3.767,
                      (.619,.808,1.),(0,0,1))
            self.flags(['tire trace'],('10 ',))
            self.flags(['wing tangent'],('07 ',))
            for i in range(6):
                x=-2.003+.554*i
                self.area(f'roof segment {i}',(x,2.817,-.974),(-.037,.613,.867),.928,.022,
                          5.934,(.227,.916,.889),(0,0,1))
            self.flags([f'roof segment {i}' for i in range(6)],('04 ','05 '))
            # 后罩高光与金属蓝底分开布置。反射架放在左右引擎盖分模线外侧。
            self.area('paint sweep',(-1.357,1.514,.39),(-.19,.696,.688),1.771,.053,
                      7.64,(.169,.954,.872),(-.32,-.244,1.)).visible_diffuse=False
            self.area('side return',(-1.683,.337,.578),(-.563,.547,.721),1.14,.105,
                      9.31,(.187,.767,.987),(0,0,1)).visible_diffuse=False
            self.area('cockpit return',(-.791,1.73,-1.217),(-.22,.73,-.29),1.161,.746,
                      38.6,(.843,.773,.876),(1,0,0))
            self.flags(['cockpit return'],('01 ','02 ','03 '))
            self.area('carbon crescent',(.215,1.697,-.312),(-.431,.622,.508),1.495,.234,
                      3.54,(.834,.89,.936),(0,0,1)).visible_diffuse=False
            self.area('carbon cover',(-1.319,1.32,1.343),(-.218,.574,1.425),1.239,.171,
                      6.48,(1.,.933,.895),(0,0,1)).visible_diffuse=False
            for label in ('paint sweep','side return'):
                self.emitters[label].light_linking.receiver_collection=blue
            carbon=bpy.data.collections.new('Cut   /   Ten   /   carbon')
            for obj in self.vehicle.all_objects:
                if obj.name.startswith(('Recessed cooling shelf','Cowl  /  exposed','Roof  /  blade')):
                    carbon.objects.link(obj)
            for label in ('carbon cover','carbon crescent'):
                self.emitters[label].light_linking.receiver_collection=carbon
        elif self.key=='Bow':
            self.emitters['skylight'].data.energy=7.4
            self.area('warm cement',(-2.428,1.448,-.869),(-1.595,0.,-1.673),1.748,1.12,
                      10.96,(.895,.642,.487),(0,0,1))
            self.area('violet',(-1.365,.966,-.555),(-.539,.286,-2.433),1.246,.27,
                      37,(.055,.169,.972),(1,0,0))
            self.area('white edge',(-1.209,1.438,-1.759),(-.507,.215,-2.54),.971,.058,
                      8.21,(.554,.773,1.),(.07,0,1))
            self.area('nose light',(-.163,2.38,-.155),(.003,.383,-2.218),.927,.103,57,
                      (.879,.812,1.),(.24,0,1))
            self.area('nose ink',(-1.006,1.317,-2.219),(.006,.355,-2.407),1.032,.21,52,
                      (.224,.531,.918),(0,0,1))
            self.area('blades',(.77,1.845,-.929),(.314,.177,-2.599),.667,.09,26.67,
                      (.818,.551,.918),(.37,.12,.824))
            self.area('lip',(-1.986,.626,-2.167),(-.54,.17,-2.469),1.618,.081,
                      14,(.064,.324,.959),(0,0,1))
            self.area('flank',(-1.846,.243,-.817),(-.83,.36,-1.701),1.06,.191,
                      19.33,(.165,.447,1.),(0,1,0))
            self.flags(['nose light','nose ink'],('01 ',))
            self.flags(['blades','lip','white edge'],('06 ',))
            self.emitters['white edge'].data.spread=.645
            self.area('leading strip',(.035,1.412,-3.302),(.05,.17,-2.521),1.716,.219,19.,
                      (.759,.751,1.),(1,0,0)).visible_glossy=False
            self.flags(['leading strip'],('06 ',))
            self.area('under tubes',(-.45,1.717,-1.393),(0,.13,-2.),3.21,.578,9.6,(.519,.783,1.),(1,0,0))
            self.area('concrete edge',(-1.461,1.919,-1.368),(-1.128,0,-2.158),1.073,1.722,61.84,
                      (.612,.742,.937),(1,0,0)).visible_glossy=False
            self.emitters['blades'].data.energy*=.627
            self.emitters['white edge'].data.energy*=.68
            self.emitters['violet'].light_linking.receiver_collection=self.vehicle
            self.emitters['flank'].light_linking.receiver_collection=self.vehicle
            self.emitters['leading strip'].data.energy*=.547
            self.emitters['white edge'].data.energy*=.526
            self.area('edge of tread',(-1.937,1.049,-2.992),(-.882,.491,-1.932),1.117,.348,
                      43.96,(.716,.848,.975),(0,1,.353)).visible_diffuse=False
            self.flags(['edge of tread'],('10 ',))
            self.area('suspension facets',(-.088,1.347,-1.086),(-.31,.344,-1.819),1.448,.293,
                      10.88,(.519,.691,.998),(1,0,0))
            self.flags(['suspension facets'],('09B ','09C '))
            self.area('nose panel',(-.133,1.531,-1.211),(.003,.532,-2.039),.714,.179,
                      1.94,(.743,.939,1.),(.529,0,.78)).visible_diffuse=False
            self.flags(['nose panel'],('01 ',))
            self.area('flap light',(-.589,1.379,-2.013),(-.477,.226,-2.449),.668,.094,
                      2.13,(.769,.927,1.),(.857,-.251,-.394)).visible_diffuse=False
            self.flags(['flap light'],('06 ',))
        else:
            self.emitters['skylight'].data.energy=11.43
            self.area('wing top',(-.151,2.334,1.457),(.043,.884,2.091),1.452,.764,
                      96,(.921,.898,.983),(1,0,0)).visible_glossy=False
            self.area('tip',(-1.637,1.687,1.996),(-.318,.827,2.096),1.75,.191,
                      20.83,(.577,.845,1.),(0,0,1))
            self.area('car number',(.431,1.963,.722),(.133,.669,1.696),1.041,.493,
                      64,(.729,.858,1.),(1,0,0)).visible_glossy=False
            self.area('side stripe',(-2.08,.793,1.709),(-.73,.461,1.668),1.706,.423,
                      26.4,(.642,.838,1.),(0,0,1))
            self.area('floor pool',(-2.653,1.679,4.139),(-1.179,.001,3.404),2.95,1.689,
                      89.1,(.762,.731,.698),(1,0,0)).visible_glossy=False
            self.area('rust reflection',(-2.724,2.412,5.033),(-.833,.02,3.637),4.769,4.852,10.29,
                      (.816,.773,.737),(1,0,0))
            self.area('side lettering',(-.116,1.382,1.486),(-.833,.481,1.672),.62,.64,9.978,
                      (.633,.781,1.),(0,0,1))
            self.area('endplate',(.982,1.166,2.275),(.659,.84,2.165),.636,.287,
                      .483,(.713,.432,.61),(0,0,1))
            self.flags(['wing top','tip','endplate'],('07 ',))
            self.flags(['car number'],('05 ',))
            self.flags(['side stripe','side lettering'],('10 ',))
            # 尾翼前上方留出局部反光。下层灯使驱动轴、悬架和扩散器不并成一团。
            self.emitters['side lettering'].data.energy=5.29
            self.emitters['side stripe'].data.energy=21.6
            self.emitters['endplate'].data.energy=1.038
            self.area('flap wash',(-.857,1.646,2.737),(.122,.86,2.147),.742,.166,
                      1.14,(1.,.894,.948),(1,0,0)).visible_diffuse=False
            self.flags(['flap wash'],('07 ',))
            self.area('outer rim',(-1.671,.936,.828),(-.815,.604,1.531),1.391,.275,
                      11.8,(.722,.855,1.),(0,1,0))
            self.area('near rim',(.098,1.629,2.253),(.691,.621,1.793),1.248,.762,
                      11.37,(.653,.844,1.),(0,0,1))
            self.flags(['outer rim','near rim'],('10 ',))
            self.area('rear detail',(-.571,1.148,2.647),(.151,.442,1.67),1.32,.463,
                      4.28,(.528,.704,.944),(0,0,1))
            self.area('halfshaft',(-.244,.109,.69),(.291,.363,1.72),.72,.144,
                      1.593,(.865,.844,.973),(1,0,0))
            self.flags(['rear detail','halfshaft'],('09 ','09B ','09C ','11C '))

    def optic(self):
        # 参照 source/hangar.py，在镜头前加相机可见的透光片，重现照明反差和镜内散射。
        name='Filter   /   '+self.key
        m=bpy.data.materials.new(name)
        m.use_nodes=True
        if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
        self.materials['filter']=m
        nt=m.node_tree;nt.nodes.clear()
        def node(t,x,y):
            n=nt.nodes.new('ShaderNode'+t);n.location=(x,y);return n
        def wire(from_node,to_node,k):
            nt.links.new(from_node.outputs[0],to_node.inputs[k])
        win=node('TexCoord',-1560,478)
        def distance(x,y,w,h,row):
            p=node('VectorMath',-1329,row);p.operation='SUBTRACT'
            p.inputs[1].default_value=(x/640,1.-y/(640/1.5),0.)
            nt.links.new(win.outputs['Window'],p.inputs[0])
            d=node('VectorMath',-1106,row);d.operation='MULTIPLY';wire(p,d,0)
            d.inputs[1].default_value=(640/w,640/1.5/h,0)
            dot=node('VectorMath',-886,row);dot.operation='DOT_PRODUCT'
            wire(d,dot,0);wire(d,dot,1)
            return dot.outputs['Value']
        dark=node('MapRange',-581,672);dark.interpolation_type='SMOOTHSTEP'
        nt.links.new(distance(327,204,349,289,698),dark.inputs[0])
        dark.inputs[1].default_value=.086;dark.inputs[2].default_value=1.679
        dark.inputs[3].default_value=.995;dark.inputs[4].default_value=.192 if self.key!='Collection' else .327
        trans=node('BsdfTransparent',66,599);wire(dark,trans,0)
        haze=[(320,214,1026,680,(.0017,.0035,.0058))]
        if self.key=='Gantry':
            haze.extend([(x,y,w,h,(1.08,1.239,1.536)) for x,y,w,h in
                         [(94,55,11,21),(205,51,18,18),(279,57,27,20),(352,69,23,19),(2,59,19,19)]])
            haze.extend([(217,97,196,42,(.184,.253,.304)),(214,151,177,69,(.059,.061,.087)),
                         (313,145,102,91,(.056,.046,.052)),(37,70,59,24,(.131,.232,.318)),
                         (178.,228.,123.,50.,(.011,.025,.027)),(330.,249.,79.,45.,(.032,.031,.032)),
                         (241.,329.,257.,119.,(.005,.009,.009))])
        if self.key=='Bow':
            haze.extend([(589,47,91,131,(.019,.042,.074)),(527,199,131,106,(.003,.009,.024)),
                         (464,198,51,29,(.039,.069,.09))])
        if self.key=='Ten':
            haze.extend([(325,188,138,101,(.019,.027,.041)),(208,161,96,128,(.003,.013,.022))])
        if self.key=='Airfoil':
            haze.extend([(613,252,138,127,(.008,.017,.026)),(308,85,429,148,(.009,.014,.014))])
        if self.key=='Profile':
            haze.extend([(297,137,302,59,(.015,.023,.027)),(299,262,357,107,(.009,.014,.023))])
        if self.key=='Studio':
            haze.extend([(154,109,99,39,(.13,.178,.286)),(297,111,124,41,(.226,.283,.411)),
                         (388,88,91,39,(.195,.29,.397)),(518,89,42,39,(.243,.309,.454)),
                         (186,174,126,48,(.047,.044,.069)),(328,178,264,96,(.018,.024,.034)),
                         (345,285,212,84,(.009,.018,.025)),(438,318,86,29,(.012,.008,.009)),
                         (409,201,265,105,(.008,.012,.014)),(279,383,153,31,(.004,.007,.012))])
            haze.extend([(x,y,16,13,(.159,.213,.31)) for x,y in
                         [(170,121),(228,137),(247,111),(281,125),(339,114),(366,118),(415,111),(524,99)]])
        if self.key=='HeadOn':
            haze.extend([(303,38,253,67,(.011,.025,.036)),(319,271,268,52,(.007,.006,.011)),
                         (281,379,496,116,(.009,.011,.009)),(281,174,423,145,(.007,.009,.009))])
            haze.extend([(x,y,23,17,(.092,.137,.19)) for x,y in
                         [(76,6),(183,15),(296,31),(367,43),(444,64),(517,27)]])
        if self.key=='Pink':
            haze.extend([(133,91,113,32,(.623,.002,.695)),(225,108,109,42,(.803,.185,.983)),
                         (309,96,67,33,(1.141,.73,1.125)),(414,101,33,32,(1.038,.918,1.16)),
                         (516,98,27,30,(.89,.916,1.318)),(321,161,218,78,(.261,.088,.277)),
                         (143,165,156,77,(.053,.002,.087)),(398,206,169,94,(.122,.032,.134)),
                         (381,344,219,59,(.014,.013,.018)),(284,317,424,129,(.003,.0077,.01))])
            haze.extend([(x,y,16,16,(.663,.517,.71)) for x,y in
                         [(61,53),(162,78),(211,82),(269,94),(322,85),(355,99),(416,93),(516,90)]])
        if self.key=='Crown':
            haze.extend([(61,42,132,81,(.009,.016,.018)),(237,309,312,37,(.001,.011,.034))])
        if self.key in ('Crown','Halo'):
            x,y=(503,217) if self.key=='Crown' else (532,245)
            haze.extend([(x,y,101,81,(.012,.033,.054)),(x-93,y-89,192,168,(.002,.012,.018))])
        if self.key=='Nose':
            haze.extend([(269,216,542,351,(.004,.005,.006)),(478,171,119,78,(.004,.007,.01))])
        if self.key=='Wake':
            haze.extend([(285,59,137,86,(.053,.041,.032)),(365,127,41,65,(.044,.059,.077)),
                         (219,302,274,177,(.002,.004,.006))])
        total=None
        for i,(x,y,w,h,color) in enumerate(haze):
            y0=228-i*249
            a=node('Math',-663,y0);a.operation='MULTIPLY';a.inputs[1].default_value=-1.
            nt.links.new(distance(x,y,w,h,y0),a.inputs[0])
            b=node('Math',-470,y0);b.operation='EXPONENT';wire(a,b,0)
            n=node('VectorMath',-290,y0);n.operation='SCALE';n.inputs[0].default_value=color
            wire(b,n,'Scale')
            if total is None:total=n
            else:
                ad=node('VectorMath',-38,y0+104);ad.operation='ADD';wire(total,ad,0);wire(n,ad,1)
                total=ad
        glow=node('Emission',192,183);wire(total,glow,0)
        mix=node('AddShader',395,463);wire(glow,mix,0);wire(trans,mix,1)
        out=node('OutputMaterial',632,463);wire(mix,out,0)
        center=self.eye+self.z*.094
        quad=[center+self.u*x+self.v*y for x,y in [(-.19,-.19),(.19,-.19),(.19,.19),(-.19,.19)]]
        pane=self.object(name,quad,[(0,1,2,3)],'filter')
        pane.visible_shadow=pane.visible_diffuse=pane.visible_glossy=pane.visible_transmission=False
        pane.visible_volume_scatter=False;pane.hide_viewport=True


PRIMARY=('Studio','HeadOn','Pink','Nose','Wake','Crown','Halo')

def bloom(s,key):
    # 使用当前 Blender 的合成器，让灯管和车漆反射的实际亮像素产生衍射光晕。
    tree=bpy.data.node_groups.new('Halation   /   '+key,'CompositorNodeTree')
    s.compositing_node_group=tree
    tree.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    src=tree.nodes.new('CompositorNodeRLayers')
    src.scene=s;src.location=(-413,100)
    glow=tree.nodes.new('CompositorNodeGlare');glow.location=(-133,100)
    glow.inputs['Type'].default_value='Fog Glow'
    glow.inputs['Quality'].default_value='High'
    glow.inputs['Threshold'].default_value=.925 if key in ('Pink','Studio','Gantry') else 1.53 if key=='HeadOn' else 1.74
    glow.inputs['Smoothness'].default_value=.31
    glow.inputs['Strength'].default_value={'Studio':2.59,'Gantry':2.36,'HeadOn':1.36,'Pink':2.61,
                                           'Profile':.126,'Crown':.235,'Halo':.293}.get(key,.096)
    glow.inputs['Size'].default_value=.217 if key in ('Studio','HeadOn') else .319 if key=='Gantry' else .258
    end=tree.nodes.new('NodeGroupOutput');end.location=(161,100)
    tree.links.new(src.outputs['Image'],glow.inputs['Image'])
    tree.links.new(glow.outputs['Image'],end.inputs['Image'])
    s.render.use_compositing=True

class PrimeBay(LaunchBay):
    def __init__(self,s,key):
        self.scene=s
        self.key=key
        self.cam=cam=s.camera
        self.set=bpy.data.collections.new('96B  •  Negative fill   /   '+key)
        s.collection.children.link(self.set)
        self.vehicle=bpy.data.collections.new('A526   /   '+key+'   /   receivers')
        for coll in s.collection.children:
            if not coll.name.startswith('9'):self.vehicle.children.link(coll)
        self.created=[];self.emitters={};self.materials={};self.tiles={}
        self.materials={m.name[8:]:m for m in bpy.data.materials if m.name.startswith('Bay  /  ')}
        def to_car(v):return V((v.x,v.z,-v.y))
        self.eye=to_car(cam.location);rot=cam.rotation_euler.to_matrix()
        self.z=to_car(rot@V((0,0,-1)))
        self.u=to_car(rot@V((1,0,0)));self.v=to_car(rot@V((0,1,0)))
        self.depth=V((self.z.x,0,self.z.z)).normalized()
        s.world=s.world.copy()
        s.world.name='Press light   /   '+key
        bg=s.world.node_tree.nodes.get('Background')
        bg.inputs[0].default_value=(.043,.081,.135,1)
        bg.inputs[1].default_value={'Studio':.122,'Pink':.121,'HeadOn':.139,'Nose':.108,'Wake':.087,
                                     'Crown':.071,'Halo':.088}[key]
        s.view_settings.view_transform='Khronos PBR Neutral'
        s.view_settings.exposure={'Studio':-.432,'Pink':-.394,'HeadOn':-.269,'Nose':-.377,'Wake':-.337,
                                  'Crown':-.428,'Halo':-.386}[key]
        s.render.resolution_x=3840;s.render.resolution_y=2560
        s.cycles.samples=80;s.cycles.adaptive_min_samples=12;s.cycles.adaptive_threshold=.013
        s.cycles.seed=526
        for ob in list(s.objects):
            if ob.name.startswith('Optical filter'):ob.hide_render=True
            if ob.type=='LIGHT' and ob.name.startswith('Bay  /  '):self.adjust(ob)
        if key in ('Studio','HeadOn','Pink'):self.wide()
        elif key=='Nose':self.nose()
        elif key=='Wake':self.wake()
        else:self.cockpit()
        self.optic()
        for (name,material),(vertices,faces) in self.tiles.items():
            self.object(key+'   /   '+name,vertices,faces,material)
        print('Press',key,'exposure',round(s.view_settings.exposure,3),'EV',flush=True)

    def adjust(self,ob):
        k=self.key
        name=ob.name[8:].split('.')[0]
        light=ob.data
        wide=k in ('Studio','HeadOn','Pink')
        ambient={'slab at north':.29,'east soft box':.36,'bounce over truss':.139,
                 'door spill':.402,'fog bleed':.481}
        if name in ambient:
            light.energy*=ambient[name] if wide else ambient[name]*.67
            if k!='Pink':light.color=(.466,.728,1.)
            return
        ob.light_linking.receiver_collection=self.vehicle
        if wide:
            power={'main':.246,'ceiling bounce':.147,'soft tube':.527,
                   'back cross':.341,'body edge':.481,'trailing strip':.663,
                   'gels':.721,'frontal lines':.264,'brow':.347}.get(name,.34)
            if k=='HeadOn':
                if name=='soft tube':power=.257
                if name=='main':power=.419
                if name=='body edge':power=.583
                if name=='back cross':ob.visible_glossy=False
            if k=='Pink':
                if name=='gels':
                    power=.471
                    ob.visible_glossy=False
                if name=='trailing strip':power=.354
                if name=='back cross':power=.253
                if name=='body edge':power=.541
            if k!='Pink' and name in ('main','soft tube','body edge'):
                light.color=(.506,.789,1.)
            if name=='soft tube':ob.visible_glossy=False
        elif k=='Wake':
            power={'exhaust reflection':.191,'decal read':.529,'trailing strip':.035,'main':.066,
                   'close softbox':.056,'body edge':.082}.get(name,.039)
        elif k=='Nose':
            power={'main':.078,'body edge':.091,'brow':.203,'close softbox':.061,
                   'back cross':.24,'trailing strip':.22}.get(name,.073)
        else:
            power={'teal strip':.127,'window':.217,'main':.056,'body edge':.12,
                   'close softbox':.019,'trailing strip':.017}.get(name,.021)
        light.energy*=power
        if k=='Studio':light.energy*=1.531

    def wide(self):
        k=self.key
        if k=='HeadOn':
            self.wall_depth=16.916
            self.concrete('stone return',[(.026,.027,.035),(.059,.052,.046),(.128,.127,.117)],(.73,1.117,.88))
            self.concrete('stone pier',[(.034,.024,.026),(.061,.057,.059),(.094,.097,.094)],(1.,1.,.76))
            self.panel('rear wall','stone return',-34,57.21,734,258.)
            self.panel('north bay','stone pier',109.6,57.4,274.2,258.,.134)
            self.panel('joint','angle',382.8,57.2,1.12,244.,.21)
            self.panel('pillar','steel',102.,-10.,5.,336.,.319)
            self.rib('left brace','steel',(-13,49),(79,298),5.31,.758)
            self.rib('left brace','angle',(-5,49),(87,298),2.63,.786)
            self.rib('left cross','steel',(-17,158),(54,184),4.13,.576)
            self.panel('skirting','angle',32.,294.3,667.,1.97,.166)
            self.area('nose mark',(.082,2.953,-2.607),(.002,.32,-1.84),2.67,.213,
                      80.8,(.668,.84,1.),(1,0,0)).visible_glossy=False
            self.flags(['nose mark'],('01 ','06 '))
            self.area('wall blue',(.724,3.546,7.978),(.697,2.476,10.511),7.433,4.876,
                      69,(.378,.537,.695),(1,0,0))
            self.flood('backdrop pool',437.,258.,5.482,3.539,106,(.853,.825,.755),3.8)
            self.flood('stone fill',335.,178.,9.872,4.332,194,(.831,.881,.871),4.97)
            self.area('wing light',(0.,1.412,.457),(0,.789,2.09),1.951,.426,29.3,(.439,.722,1.),(1,0,0))
            self.area('tread fill',(.092,2.033,-2.899),(.004,.416,-1.821),2.877,.462,
                      97,(.559,.736,1.),(1,0,0))
            self.area('blue mark',(0.,1.986,-1.329),(.003,.321,-2.51),.443,.266,
                      27.16,(.199,.83,1.),(1,0,0)).visible_glossy=False
            self.flags(['wing light'],('07 ',))
            self.flags(['tread fill'],('10 ','09B ','03 '))
            self.flags(['blue mark'],('01 ',))
            # 正前方的天空反射落在蓝色鼻尖，粉色面板上的 BWT 避开灯管眩光。
            parts=bpy.data.collections.new('Cut   /   HeadOn   /   tip')
            for ob in self.scene.objects:
                if ob.name.startswith('French racing blue  /'):parts.objects.link(ob)
                if ob.name.startswith('Bay  /  glass'):ob.visible_glossy=False
            strip=self.area('tip fill',(.021,1.792,-1.427),(0,.36,-2.682),1.1,.856,15.56,
                            (.002,.69,.441),(1,0,0))
            strip.light_linking.receiver_collection=parts
            self.area('air inlet wash',(-.021,1.945,.133),(0,.687,-.624),1.126,.526,
                      35.18,(.065,.726,.937),(1,0,0)).visible_diffuse=False
            self.flags(['air inlet wash'],('02 ','04 '))
            level=4.23
        elif k=='Studio':
            self.area('doorwash',(5.336,3.713,-1.795),(8.15,2.313,-.616),4.43,3.4,
                      185.4,(.912,.745,.895),(0,0,1))
            self.area('ink card',(-.643,3.225,-4.379),(0,.353,-1.879),2.375,.096,
                      77,(.318,.818,1.),(1,0,0))
            self.flags(['ink card'],('01 ','06 '))
            self.area('slab light',(2.216,1.053,.913),(.612,.02,.336),2.588,.611,
                      4.427,(.927,.729,.624),(0,0,1))
            self.area('concrete fill',(5.396,2.941,5.051),(8.15,1.919,6.143),5.66,2.851,
                      192.81,(.728,.834,1.),(0,0,1))
            self.area('far floor',(2.286,1.889,4.143),(-.64,0,-1.18),5.013,1.47,
                      1.387,(.822,.823,.901),(1,0,0))
            # 低位柔光箱在车前铺一条掠射光，补出前轮与鼻尖之间的湿地肌理。
            floor=self.area('low floor',(-1.374,.337,-2.134),(-2.683,.004,-3.427),
                            1.719,.23,.597,(.912,.874,.944),(.681,0,-.732))
            receiver=bpy.data.collections.new('Cut   /   Studio   /   floor')
            for ob in self.scene.objects:
                if ob.name.startswith('Bay  /  floor'):receiver.objects.link(ob)
            floor.light_linking.receiver_collection=receiver
            level=27.13
        else:
            self.area('lavender',(-1.874,3.113,-.974),(-.467,.469,-.785),3.324,.39,98,
                      (1.,.062,.796),(0,0,1)).light_linking.receiver_collection=self.vehicle
            self.area('passage',(5.391,2.873,5.282),(8.15,1.919,6.143),5.66,2.851,
                      221.7,(.759,.388,.653),(0,0,1))
            level=24.17
            self.ghosts()
        pink=k=='Pink'
        p=(3.168,1.348,2.831) if k!='HeadOn' else (0.,1.372,3.116)
        self.area('lamp pool',p,(-.396,0.,-.621),5.619,2.14,level,
                  (.819,.247,.603) if pink else (.718,.765,.941),(1,0,0))
        self.area('dark return',(1.696,3.354,-1.891),(.018,.454,-.912),2.963,.177,
                  49.4,(.956,.081,.674) if pink else (.677,.827,1.),(0,0,1)).light_linking.receiver_collection=self.vehicle
        if pink:
            self.area('rose stipple',(2.898,2.914,3.338),(-2.22,0.,-2.21),2.36,.918,
                      17.2,(.828,.309,.722),(.701,0,-.714))
            self.area('blue cowl',(.586,2.387,.912),(.319,.794,-.146),1.661,.157,
                      12.79,(.476,.753,1.),(1,0,0))
            self.flags(['blue cowl'],('02 ','03 ','05 '))
            self.area('rubber edge',(.517,2.024,-.896),(-.468,.61,-1.758),1.33,.35,
                      57.97,(.924,.027,.903),(1,0,0))
            self.flags(['rubber edge'],('10 ',))
            self.area('pink line',(-1.631,1.26,-1.177),(-.17,.832,-.515),1.34,.22,
                      19.4,(.838,.332,.773),(0,0,1))
            self.flags(['pink line'],('03 ',))
            self.area('light under truss',(3.964,2.472,.83),(8.15,2.801,-.995),
                      4.14,2.65,318,(.87,.05,.969),(0,0,1))
    def ghosts(self):
        # 粉雾机位特有的灯管复影。焦平面前的透光棱片对焦外形状产生自然弥散。
        # 只向相机光线叠加光晕，贴图和场景几何完全独立。
        mat=tube_material('magenta flare',(.93,.16,.84));self.materials['ghosts']=mat
        tree=mat.node_tree;nodes=tree.nodes
        emit=next(n for n in nodes if n.type=='EMISSION')
        emit.location=(46,115);emit.inputs[1].default_value=1.88
        attr=nodes.new('ShaderNodeVertexColor');attr.layer_name='Diffusion';attr.location=(-238,98)
        tree.links.new(attr.outputs[0],emit.inputs[0])
        trans=nodes.new('ShaderNodeBsdfTransparent');trans.location=(27,298)
        mix=nodes.new('ShaderNodeAddShader');mix.location=(337,233)
        tree.links.new(trans.outputs[0],mix.inputs[0]);tree.links.new(emit.outputs[0],mix.inputs[1])
        out=nodes.get('Material Output');out.location=(539,222)
        tree.links.new(mix.outputs[0],out.inputs[0])
        points=[];faces=[];colors=[]
        for a,b,c,d,w,h,level in [(14,23,72,39,16,34,1.),(87,44,129,57,9,15,.96),
                  (123,23,174,40,10,21,1.06),(178,41,214,56,3,8,.97),
                  (223,59,247,68,1.8,5,.75),(252,72,271,78,1.2,3,.54),
                  (141,61,171,70,3,8,.338),(179,74,202,82,2,4,.267),
                  (265,21,292,39,2.4,6,.86),(299,41,318,53,1.35,4.4,.6)]:
            start=len(points)
            for v,rgb in [(0.,(.926,.574,1.31)),(.19,(1.03,.69,1.56)),
                          (.28,(.704,.158,.79)),(.78,(.291,.027,.318)),(1.,(.002,0.,.018))]:
                for x,y in ((a,b),(c,d)):
                    points.append(self.eye+self.ray(x+w*v,y+h*v)*2.74)
                    colors.append((*[s*level for s in rgb],1))
            for j in range(0,8,2):
                f=start+j;faces.append((f,f+1,f+3,f+2))
        ob=self.object('Fluorescent reflection',points,faces,'ghosts')
        data=ob.data.color_attributes.new(name='Diffusion',domain='POINT',type='FLOAT_COLOR')
        for slot,col in zip(data.data,colors):slot.color=col
        ob.visible_diffuse=ob.visible_glossy=ob.visible_shadow=ob.visible_transmission=False
        ob.visible_volume_scatter=False;ob.hide_viewport=True
    def nose(self):
        self.area('spine',(.369,2.131,-1.031),(.005,.347,-2.177),1.845,.293,
                  97.3,(.976,.871,1.),(0,0,1)).visible_glossy=False
        self.area('end plates',(-1.476,1.709,-2.475),(-.589,.24,-2.528),1.85,.596,
                  26.31,(.993,.731,.914),(1,0,0)).visible_glossy=False
        self.area('wing colour',(.267,2.274,-2.293),(.048,.161,-2.548),1.763,.558,
                  96.54,(1.,.827,.934),(1,0,0)).visible_glossy=False
        self.area('blue blade',(.74,1.66,.056),(-.096,.353,-1.861),1.861,.072,
                  27.28,(.062,.462,.926),(0,0,1))
        self.flags(['spine'],('01 ',))
        self.flags(['end plates','wing colour'],('06 ',))
        self.flags(['blue blade'],('01 ',))
        self.area('tire ring',(-2.447,2.379,-.013),(-.776,.471,-1.572),1.631,.29,
                  75.51,(.795,.842,1.),(0,0,1))
        self.area('tire top',(.188,2.331,-1.369),(-.268,.379,-1.671),2.914,.833,
                  49.901,(.574,.757,1.),(1,0,0))
        self.area('paint line',(.958,1.243,-1.087),(.03,.396,-2.422),1.41,.092,27.7,
                  (.075,.774,1.),(0,0,1))
        self.area('side mask',(-2.48,1.586,-2.266),(-.431,.531,-.45),2.638,.467,
                  71.18,(.693,.848,.959),(0,0,1)).visible_glossy=False
        self.flags(['tire ring','tire top'],('09B ','10 ','11 ','11B '))
        self.flags(['paint line'],('01 ',))
        self.flags(['side mask'],('01 ','02 ','03 ','04 '))
        self.area('overhang',(.267,3.113,.293),(-.833,0,-2.249),
                  3.411,1.876,11.21,(.631,.705,.91),(1,0,0))
        self.area('edge marking',(-1.389,.963,-1.923),(-.721,.106,-2.38),
                  1.441,.216,2.66,(.679,.673,.773),(0,0,1))
        self.area('nose badge',(.746,1.458,-2.681),(-.021,.36,-2.68),.887,.302,
                  6.83,(.018,.658,.831),(0,0,1))
        self.flags(['nose badge'],('01 ',))
        self.area('floor speckle',(.109,2.08,-1.005),(-.99,0,-2.312),4.21,2.527,
                  22.82,(.926,.839,.815),(1,0,0))
        self.emitters['floor speckle'].visible_glossy=False
        self.area('warm slab',(2.161,2.197,-2.214),(-1.,0,-1.94),2.503,1.769,
                  7.42,(.823,.742,.754),(1,0,0))
        self.area('outwash line',(-.918,1.051,-1.579),(-.923,.11,-2.482),.983,.108,
                  3.54,(.838,.857,.973),(.44,0,1.)).visible_diffuse=False
        lip=bpy.data.collections.new('Cut   /   Nose   /   foot')
        for ob in self.vehicle.all_objects:
            if ob.name.startswith('Outwash  /  footplate L'):lip.objects.link(ob)
        self.emitters['outwash line'].light_linking.receiver_collection=lip
        self.area('floor right',(-1.919,1.648,-2.113),(-1.359,0.,-2.341),1.586,1.835,
                  16.74,(.816,.775,.814),(0,0,1)).visible_glossy=False
        ground=bpy.data.collections.new('Cut   /   Nose   /   floor')
        for ob in self.scene.objects:
            if ob.name.startswith('Bay  /  floor'):ground.objects.link(ob)
        self.emitters['floor right'].light_linking.receiver_collection=ground
    def wake(self):
        self.cam.data.dof.aperture_fstop=1.89
        self.area('upper span',(-.36,2.128,2.688),(.016,.856,2.146),1.58,.746,
                  91.83,(.876,.813,.999),(1,0,0)).visible_glossy=False
        self.area('trailing decal',(-.19,.956,1.341),(.556,.702,2.081),.618,.286,
                  4.23,(.705,.85,1.),(0,1,0)).visible_diffuse=False
        self.area('cylinder tint',(-.548,1.32,1.368),(-.028,.589,2.187),.778,.079,25.48,
                  (.981,.907,.887),(0,0,1))
        self.area('trailing shoulders',(-.637,1.754,.666),(-.164,.69,1.252),1.045,.329,3.85,
                  (.78,.839,1.),(0,0,1))
        self.emitters['trailing shoulders'].data.spread=1.692
        self.area('twill strip',(-1.1,1.483,1.608),(-.084,.401,1.751),1.42,.14,35.4,
                  (.771,.847,1.),(0,0,1))
        self.area('wall of carbon',(-.254,.882,1.367),(.533,.766,2.141),.486,.157,7.68,
                  (.745,.882,1.),(0,0,1)).visible_diffuse=False
        self.flags(['upper span'],('07 ',))
        self.flags(['cylinder tint'],('12 ',))
        self.flags(['trailing shoulders'],('05 ',))
        self.flags(['twill strip'],('09 ','09B ','11 '))
        endplate=bpy.data.collections.new('Cut   /   Wake   /   endplate')
        for ob in self.vehicle.all_objects:
            if ob.name.startswith('Swan  /  endplate'):endplate.objects.link(ob)
        for n in ('wall of carbon','trailing decal'):
            self.emitters[n].light_linking.receiver_collection=endplate
        # 遮扉的受光组包含内侧白字。单列柔光补足碳板高反射处被压暗的字母。
        panel_ink=bpy.data.collections.new('Cut   /   Wake   /   decal')
        for ob in self.vehicle.all_objects:
            if ob.name.startswith(('Ink  /  MSC  ','Ink  /  Eurodatacar')) and ob.name.endswith(' inner'):
                panel_ink.objects.link(ob)
        fill=self.area('letter fill',(.357,.743,1.938),(.593,.692,2.048),.257,.222,
                       1.11,(.749,.87,1.),(0,1,0))
        fill.visible_glossy=False
        fill.light_linking.receiver_collection=panel_ink
        self.area('titanium key',(.412,1.483,1.367),(-.003,.599,2.18),.719,.057,
                  44.91,(.827,.943,.996),(0,0,1))
        self.flags(['titanium key'],('12 ',))
        # 沿尾喉长度布置一道冷光，保留热变色与焊缝处的暖色底。
        self.area('heat tint',(.161,1.256,1.332),(-.023,.606,2.148),1.505,.038,
                  36.9,(.869,.956,1.),(0,0,1))
        self.flags(['heat tint'],('12 ',))
        self.area('gearbox rim',(-.526,1.369,1.088),(-.194,.612,1.776),.931,.049,6.4,
                  (.642,.82,1.),(0,0,1))
        trim=bpy.data.collections.new('Cut   /   Wake   /   top ridge')
        for ob in self.vehicle.all_objects:
            if ob.name.startswith('Cowl  /  exposed'):trim.objects.link(ob)
        self.emitters['gearbox rim'].light_linking.receiver_collection=trim
        self.area('slab behind',(.69,3.116,.055),(.831,0,.374),3.457,1.47,17.6,
                  (.614,.821,.929),(1,0,0)).visible_glossy=False
    def cockpit(self):
        # 窄条柔光箱的方向按右肩与头枕的反射向量摆放。轮廓光只照向进气口前缘。
        near=self.key=='Crown'
        self.scene.view_settings.view_transform='Standard'
        self.scene.view_settings.exposure=-.698 if near else -.571
        # 座舱外的墙面落在景深之外。缩小混凝土色差，去除过强的颗粒反差。
        for ob in self.scene.objects:
            if ob.name.startswith('Bay  /  bay opening'):
                wall=ob.data.materials[0].copy()
                wall.name='Soft concrete   /   '+self.key
                for node in wall.node_tree.nodes:
                    if node.type=='VALTORGB':
                        for e,col in zip(node.color_ramp.elements,((.042,.042,.044),(.074,.07,.066),(.136,.107,.101))):
                            e.color=(*col,1.)
                ob.data.materials[0]=wall
            if ob.name.startswith('Bay  /  fine gap'):
                ob.scale.y*=.539
        self.cam.data.dof.aperture_fstop=2.262 if near else 2.875
        def flag_parts(labels,parts):
            mask=bpy.data.collections.new('Cut   /   '+self.key+'   /   '+labels[0])
            for ob in self.vehicle.all_objects:
                if ob.name.startswith(parts):mask.objects.link(ob)
            for label in labels:self.emitters[label].light_linking.receiver_collection=mask
        self.area('aqua rim',(.967,1.797,-.276),(.273,.726,-.385),1.726,.076,
                  5.21,(.078,.692,1.),(0,0,1))
        self.area('halo ribbon',(.035,2.142,-.399),(.263,.885,-.418),1.81,.241,
                  59.9,(1.,.779,.906),(0,0,1))
        self.area('halo type',(.958,1.277,-.553),(.293,.866,-.368),.738,.232,
                  6.93,(.966,.805,.907),(0,0,1)).visible_glossy=False
        self.area('pink lip',(.43,1.83,.321),(.281,.855,-.298),1.04,.064,
                  17.17,(1.,.863,.982),(0,0,1))
        self.area('rim',(-.515,1.851,-.349),(0,1.018,.089),1.081,.39,
                  112.25,(.929,.915,1.),(1,0,0))
        self.area('rim lower',(-1.13,.621,-.361),(0,.973,.096),1.232,.637,
                  47.53,(.798,.879,1.),(0,1,0))
        self.area('T cap',(-.44,1.496,-.42),(0,1.179,.22),.75,.201,
                  18.66,(.845,.846,.977),(1,0,0))
        self.flags(['halo ribbon','pink lip','halo type'],('03 ',))
        flag_parts(['rim','rim lower'],('Airbox  /  leading','Airbox  /  nickel'))
        flag_parts(['T cap'],('T camera',))
        trim=(.316,.754,-.172)
        broad=(1.479,.772,.395) if near else (1.135,.844,.714)
        self.area('cyan oval',broad,trim,.615 if near else .731,.391 if near else .492,
                  9.21 if near else 13.34,(.001,.716,.378) if near else (.002,.623,.401),
                  (0,1,0)).visible_diffuse=False
        for n,y in enumerate((1.378,1.69)):
            self.area('coaming tube '+str(n),(1.181 if near else 1.082,y,.219 if near else .579),
                      trim,.526,.037,4.91 if near else 5.8,
                      (.006,.803,.464) if near else (.033,.962,.487),(.467,.021,-1)).visible_diffuse=False
        self.area('lettering',(.667,1.431,-.131),(.264,.793,.055),1.033,.369,
                  17.43,(.687,.868,1.),(0,0,1)).visible_glossy=False
        flag_parts(['lettering'],('Ink  /  Avature','Ink  /  MODO','Ink  /  ENI','Ink  /  Castore'))
        flag_parts(['aqua rim','cyan oval','coaming tube 0','coaming tube 1'],('Detachable collar',))
        fg=(.7,.669,-.32) if near else (.49,.678,-.432)
        self.area('foreground',(1.372,1.516,.169) if near else (-.561,.862,.385),fg,.929,.625,
                  19.91 if near else 12.15,(.003,.65,.378) if near else (.003,.514,.448),(0,0,1)).visible_diffuse=False
        self.area('shoulder white',(1.597,1.523,.021) if near else (-.621,.829,.218),
                  fg,.287,.032,1.63,(.087,.942,.691),(0,0,1)).visible_diffuse=False
        self.flags(['foreground','shoulder white'],('04 ',))
        if near:
            self.area('shoulder front',(1.866,1.042,-.153),(.707,.654,-.387),1.18,.667,
                      20.71,(.002,.835,.489),(0,0,1)).visible_diffuse=False
            self.area('tangent',(1.112,1.543,.246),(.709,.662,-.162),1.339,.464,
                      15.91,(.001,.683,.532),(0,0,1)).visible_diffuse=False
            flag_parts(['shoulder front','tangent'],('Rolled shoulder R',))
            # 曲面本身形成反光弧。上下独立两盏灯避免洗掉护颈的分缝与快拆孔。
            self.area('short edge',(1.18,1.164,.133),(.32,.777,-.182),.224,.013,
                      .521,(.063,.941,.951),(.026,.31,-1.)).visible_diffuse=False
            self.area('seam edge',(1.22,.62,.279),(.32,.728,-.165),.215,.013,
                      .385,(.068,.873,.945),(-.18,.08,1.)).visible_diffuse=False
            flag_parts(['short edge','seam edge'],('Detachable collar R',))
        else:
            self.area('opposite strip',(-.742,1.492,-.176),(.261,.72,-.302),.846,.398,
                      7.51,(.027,.917,.612),(0,0,1))
            flag_parts(['opposite strip'],('Detachable collar','Ink  /  BWT collar'))
            self.area('right piping',(1.149,1.128,.467),(.31,.78,-.202),.387,.024,
                      1.17,(.109,.877,.891),(-.267,.042,1.)).visible_diffuse=False
            flag_parts(['right piping'],('Detachable collar R',))
            self.area('mirror top',(.342,1.594,-.282),(.693,.754,-.695),.561,.139,
                      6.89,(.678,.814,.924),(0,0,1))
            flag_parts(['mirror top'],('Mirror housing R',))
            self.area('shoulder reflection',(-.238,.812,.115),(.561,.682,-.437),.463,.083,
                      2.372,(.045,.705,.701),(0,0,1)).visible_diffuse=False
            flag_parts(['shoulder reflection'],('Rolled shoulder R',))
        self.area('seam light',(.468,1.374,-.456),(.306,.731,-.255),.334,.129,
                  4.7,(.996,.946,.962),(0,0,1)).visible_glossy=False
        flag_parts(['seam light'],('Ink  /  BWT collar','Sill  /  neoprene'))
        self.wall_depth=8.781
        self.flood('wall falloff',146,75,3.87,3.63,213. if near else 281.,(.894,.884,.817),2.5)
        self.emitters['wall falloff'].visible_glossy=False

def press_studio(base):
    # 色温和灯光只改摄影副本中的布景材质。主工程、车漆和车贴保持不动。
    # 同日棚拍的雨灯处于熄灭状态，演示片仍可用原始开关点亮。
    led=bpy.data.materials['Rain LED'].node_tree.nodes.get('Principled BSDF')
    led.inputs['Base Color'].default_value=(.086,.003,.004,1.)
    led.inputs['Emission Strength'].driver_remove('default_value')
    channel=led.inputs['Emission Strength'].driver_add('default_value').driver
    source=channel.variables.new();source.type='SINGLE_PROP';source.name='level'
    source.targets[0].id=base.objects['A526'];source.targets[0].data_path='["Brake"]'
    channel.expression='6.7*level'
    # 顶棚灯管提供取景中的发光表面。车身照度由原棚对应的条形光源单独控制。
    for name,strength in (('Bay  /  LED',12.6),('Bay  /  LED pink',11.4)):
        phosphor=bpy.data.materials[name]
        emitter=next(n for n in phosphor.node_tree.nodes if n.type=='EMISSION')
        emitter.inputs['Strength'].default_value=strength
    shared=next(c for c in bpy.data.collections if c.name.startswith('94  •  Launch'))
    surfaces={}
    for ob in shared.objects:
        if ob.type!='MESH' or not ob.data.materials:continue
        mat=ob.data.materials[0]
        if mat.name not in ('Bay  /  resin','Bay  /  lower wall','Bay  /  cement'):continue
        if mat.name not in surfaces:
            layer=mat.copy();layer.name='Press   /   '+mat.name[8:]
            for node in layer.node_tree.nodes:
                if node.type=='BUMP' and mat.name.endswith('resin'):
                    node.inputs['Strength'].default_value*=.797
                if node.type=='VALTORGB':
                    if mat.name.endswith('resin'):
                        palette=[(.003,.005,.009),(.014,.016,.023),(.028,.031,.037)]
                    elif mat.name.endswith('cement'):
                        palette=[(.029,.034,.041),(.063,.062,.061),(.087,.088,.094)]
                    else:
                        palette=[(.012,.014,.019),(.027,.031,.039),(.04,.052,.061)]
                    for e,color in zip(node.color_ramp.elements,palette):e.color=(*color,1.)
            surfaces[mat.name]=layer
        ob.data.materials[0]=surfaces[mat.name]
    for s in list(bpy.data.scenes):
        key=s.get('A526 plate')
        if key in PRIMARY:PrimeBay(s,key)
    for key in CAMPAIGN:
        LaunchBay(base,key)
    for s in bpy.data.scenes:
        if s.get('A526 plate'):
            key=s['A526 plate']
            bloom(s,key)
            width=5376 if key in ('Studio','HeadOn','Pink','Profile','Gantry','Collection') else 4608
            s.render.resolution_x=width
            s.render.resolution_y=round(width/s.camera['Aspect ratio'])
            s.render.resolution_percentage=100
            s.render.filepath='//frames/Studio/'+key+'.png'
            s.cycles.adaptive_threshold=.013
            s.cycles.use_auto_tile=True;s.cycles.tile_size=1920
