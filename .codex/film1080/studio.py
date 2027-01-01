# 2026-12-26 Codex。摄影棚使用实际轨道运动和动态条形灯，胶片时间与原 V4 同步。
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cine import *
from blocking import extractor
# 起止时间、车型、运镜。相邻世代的旋转角和高度在接点对齐。
shots=[
('weave',0,3.25,4),('wing',3.25,7.25,4),('silver',7.25,12,4),
('chrome',12,15,1),('gold',15,17.5,2),('eq',17.5,19,3),('star',19,20.5,6),
('rosso',20.5,24,7),('bull',24,25.5,5),('blue',25.5,27,10),
('berlin',27,28.5,8),('twentyseven',28.5,30,9),('monochrome',30,32.5,11),
('turbine',32.5,35.5,0),('unlimited',35.5,42,0),('ignite',42,44.5,3),('visor',44.5,47,1)]
def dashboard(s,A,B):
    # 本车的 LCD 是独立网格，替换显示内容后仍由实体面板接受灯光和反射。
    panel=s.objects['LCD'].children[0]
    mesh=panel.data
    mat=panel.active_material
    uv=mesh.uv_layers.active
    for i,loop in enumerate(mesh.loops):
        v=mesh.vertices[loop.vertex_index].co
        uv.data[i].uv=((.004+.992*(v.x+.062)/.124)/8,(.005+.99*(v.z+.006)/.064)/5)
    tree=mat.node_tree
    bs=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
    tx=tree.nodes.new('ShaderNodeTexImage')
    tx.image=b.data.images.load(str(D/'models/starter.png'))
    mapping=tree.nodes.new('ShaderNodeMapping');tc=tree.nodes.new('ShaderNodeTexCoord')
    tree.links.new(tc.outputs['UV'],mapping.inputs['Vector'])
    tree.links.new(mapping.outputs['Vector'],tx.inputs['Vector'])
    tree.links.new(tx.outputs['Color'],bs.inputs['Base Color'])
    tree.links.new(tx.outputs['Color'],bs.inputs['Emission Color'])
    for f in range(A-2,B+2):
        i,rpm,gear,_=ignition(f-A)
        location=mapping.inputs['Location']
        location.default_value=((i%8)/8,(4-i//8)/5,0)
        k(location,'default_value',f)
        power=bs.inputs['Emission Strength']
        power.default_value=.021+1.42*sm(f-A,3,9)
        k(power,'default_value',f)
    print('STARTER',panel.name,tx.image.size[:],flush=True)
def lamps(s,A,B):
    dashboard(s,A,B)
    for j in range(15):
        node=s.objects[f'Rev{j:02}']
        col=(.015,.92,.38) if j<5 else (1,.032,.008) if j<10 else (.064,.27,1)
        mat=b.data.materials.new('RPM '+str(j));mat.use_nodes=True
        for ob in node.children_recursive:
            if ob.type=='MESH':
                ob.data=ob.data.copy();ob.data.materials.clear();ob.data.materials.append(mat)
        bs=mat.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Base Color'].default_value=(*[c*.115 for c in col],1)
        bs.inputs['Roughness'].default_value=.21;bs.inputs['Emission Color'].default_value=(*col,1)
        e=bs.inputs['Emission Strength']
        for f in range(A-1,B+2):
            _,_,_,lit=ignition(f-A)
            e.default_value=.032+sm(lit,j,j+1)*10.5
            k(e,'default_value',f)
def move(name,cam,f,u,rig):
    z=.6*u+.4*sm(u)
    def shot(e,l,mm,ap=7.1,focus=None,roll=0):aim(cam,f,e,l,mm,ap,focus,roll)
    def orbit(a,h,r,mm,cy=.3,cz=.5,ap=8,roll=0,shift=.54):
        a=radians(a)
        p=V((sin(a)*r,cos(a)*r+cy,h));look=V((0,cy,cz))
        shot(p,look,mm,ap,(p-look).length-shift,roll)
    if name=='weave':
        # 先贴近碳纤维和侧箱，用窄条灯揭开涂装。
        shot((-1.37-.21*z,.92-.9*z,1.158+.08*z),(-.54-.026*z,.072-.151*z,.598-.023*z),139-9*z,12.3,None,-5+5*z)
    if name=='wing':
        a=radians(-75+56*z)
        p=(-.77+sin(a)*(1.44+.91*z),2.01+cos(a)*(1.44+.91*z),.53-.136*z)
        l=(-.84+.62*z,2.03+1*z,.365-.155*z)
        shot(p,l,49-15*z,10.8,(-.985+.695*z,2.07+1.025*z,.354-.132*z),2.3-3*z)
    if name=='silver':
        orbit(-20-54*z,.92+1.58*z,8.45+1.9*z,51+3*z,1.23-.71*z,.438+.09*z,9.8,-1.2+1.2*z,.99)
    if name=='chrome':orbit(44-48*z,.83+.34*z,7.85-.37*z,52+6*z,.86+.25*z,.464,8,-.5+z,.9)
    if name=='gold':orbit(147-43*z,1.27+.16*z,8.66,53-.5*z,-.7+.82*z,.5,7.8,1-z,.55)
    if name=='eq':orbit(104-23*z,1.43-.35*z,9.45,49,.248,.506,7.8)
    if name=='star':orbit(81-23*z,1.08-.35*z,9.45-.29*z,49+1*z,.248+.41*z,.506,7.8)
    if name=='rosso':orbit(29-64*z,.65+1.58*z,8.12+.55*z,55-3.5*z,1.03-.33*z,.471,9,-1.7+3.15*z,.92)
    if name=='bull':orbit(-35-24*z,2.23-.5*z,9.13+.57*z,52,.846-.24*z,.49,8,1.45-.8*z)
    if name=='blue':orbit(-59-24*z,1.73-.5*z,9.70,52,.606-.39*z,.49,8,.65-.65*z)
    if name=='berlin':orbit(-139+21*z,.87+.46*z,8.98+.16*z,52,-.52+.38*z,.5,7.5)
    if name=='twentyseven':orbit(-118+21*z,1.33+.46*z,9.14+.16*z,52,-.14+.24*z,.5,7.5)
    if name=='monochrome':orbit(-35+58*z,1.76-.9*z,8.03-.31*z,53.5,.92,.48,8.2,1.15-1.6*z,.8)
    if name in ('turbine','unlimited'):
        # 车尾特写和整车环绕共用同一绝对时间轴。只让原模型的叶轮转，风道、中心轴和尾灯保持固定。
        for side in (-1,1):
            rotor=rig['Extractor '+str(side)]
            rotor.rotation_euler.y=-side*extractor(f)
            k(rotor,'rotation_euler',f)
    if name=='turbine':
        a=radians(-16+47*z)
        shot((2.55*sin(a),-1.86-2.55*cos(a),.395+.41*z),(0,-1.98,.51+.152*z),52-4*z,7.1,(0,-2.12,.46+.25*z),-2+2.6*z)
    if name=='unlimited':
        orbit(123-99*z,1.22+.69*sin(z*pi)-.49*z,8.66+.57*sin(pi*z)-1.07*z,53.5+.5*z,-.105+.836*z,.502,8.5,.8-1.52*z,.52)
    if name=='ignite':
        shot((-.054+.079*z,.534+.058*z,.709),(0,.84,.607+.008*z),26-1*z,8.8,None,1-2*z)
        for label in ['Rack','Gloves']:
            ob=rig.get(label)
            if ob is not None:
                ob.rotation_euler.y=.014*sin(z*4.8)-.006;k(ob,'rotation_euler',f)
    if name=='visor':
        shot((-.71+.55*z,1.054+.17*z,.82-.094*z),(-.037+.048*z,.315,.7),73+9*z,7.3,(-.024,.369,.702),3-4*z)
        helmet=rig['Helmet'];helmet.rotation_euler.z=.13*(1-sm(z,.05,.73));helmet.rotation_euler.x=-.057*sin(z*pi);k(helmet,'rotation_euler',f)
def iridium(helmet):
    # 原 MP421 面罩在顺光时只有灰色镜面。采用实物薄膜干涉，让反光随观察角自然改变。
    m=next(m for m in helmet.data.materials if m and 'Visor' in m.name)
    bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    for key,value in [('Metallic',.69),('Base Color',(.016,.035,.067,1.)),('Roughness',.083),
                      ('Thin Film Thickness',331.),('Thin Film IOR',1.48),('Coat Weight',.408),
                      ('Coat Roughness',.128),('Coat Tint',(.90,.96,1.,1.))]:
        bs.inputs[key].default_value=value
def setup(label,A,B,i,quality):
    native=label=='ignite'
    b.ops.wm.open_mainfile(filepath=str(library('W11' if native else 'W14')),use_scripts=False,load_ui=False)
    s=b.context.scene
    if native:
        rig=s.objects
        for o in [rig['Helmet'],*rig['Helmet'].children_recursive]:o.hide_render=True
        lamps(s,A,B)
    elif i==4:rig=s.objects
    else:
        old=s.objects['W14']
        b.data.batch_remove(ids=[old,*old.children_recursive])
        rig=vehicle(names[i])
    if i==1:iridium(rig['Helmet'])
    cam=configure(s,quality,64 if label in ('weave','wing','visor','ignite','turbine') else 56)
    s.render.motion_blur_shutter=.55 if label in ('turbine','unlimited') else .44
    if label in ('turbine','unlimited'):
        for side in (-1,1):rig['Extractor '+str(side)].cycles.motion_steps=4
    # 使用原始影棚的暗旗与反光板，再以窄缝扫过漆面和头盔。
    # 单独渲染各灯组后校准。白色鼻翼主要反射顶灯，方向盘后方的高亮则来自车鼻补光。
    trim={
        'chrome':{'Horizon':.61,'Tail':.58,'Floor':.65,'Warm return':.42},
        'eq':{'Horizon':.44,'Floor':.68,'Warm return':.60},
        'monochrome':{'Horizon':.21,'Floor':.39,'Nose':.71,'Warm return':.68},
        'turbine':{'Nose':.8},
        'unlimited':{'Horizon':.78,'Tail':.82},
        'ignite':{'Nose':.176},
        'visor':{'Horizon':.63,'Floor':.71,'Warm return':.282}
    }.get(label,{})
    lights=[(o,o.data.energy*trim.get(o.name.split(' • ')[0],1.)) for o in s.objects if o.type=='LIGHT']
    blade=strip(s,'Moving silk',(.22,4.4),132,(.69,.86,1))
    streak=strip(s,'Warm return',(3.3,.13),85,(1,.87,.7))
    for f in range(A-2,B+2):
        u=(f-A)/(B-A)
        move(label,cam,f,u,rig)
        v=clamp(.65*u+.35*sm(u))
        ls=.52+.48*sm(u,.04,.85) if label=='weave' else 1
        for light,power in lights:
            scale={'weave':.49,'wing':.83,'visor':.72,'turbine':.77,'ignite':.65}.get(label,.94)
            light.data.energy=power*ls*scale;k(light.data,'energy',f)
        for light,xyz,target,energy in [
           (blade,(-3.88,4.95-9.45*v,1.42+1.2*sin(v*pi)),(-.6,.06,.58),182),
           (streak,(3.6*sin((v-.5)*pi),-4.06+8.45*v,3.73),(0,.18,.37),138)]:
            ray=V(target)-V(xyz)
            xform(light,V(xyz),ray.to_track_quat('-Z','Y'),f)
            light.data.energy=energy*trim.get(light.name,1.)*(.57+.43*sin(pi*v))*(.4 if native else 1.12);k(light.data,'energy',f)
    return s
if __name__=='__main__':
    quality,*tags=args()
    proof=quality=='panel'
    meter=quality=='meter'
    if proof or meter:os.environ['W14_DEVICE']='CPU'
    if meter:
        # 正赛渲染期间并行检查棚拍的原始像素，优先核对车漆、高光、车手和座舱面板。
        selected=[int(f) for f in tags]
        quality='rush'
        tags=[]
    for label,a,e,i in shots:
        if tags and label not in tags and 'all' not in tags:continue
        A,B=round(a*fps),round(e*fps)
        if meter:
            tests=[f for f in selected if A<=f<B]
            if not tests:continue
        if (D/'stop_studio').exists():break
        if quality=='film' and all((D/'render'/'studio'/f'{f:05d}.exr').exists() for f in range(A,B)):continue
        print('SHOT',label,A,B,flush=True)
        s=setup(label,A,B,i,quality)
        frames=range(A,B) if quality=='film' else [A,(A+B)//2,B-1]
        if meter:
            s.cycles.device='CPU';s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_use_gpu=False
            s.cycles.samples=28;s.cycles.adaptive_min_samples=8
            frames=tests
        if proof:
            # 仅以 CPU 检查自检、起动、挂挡和转速数字。单独目录保存，避免覆盖此前选帧。
            s.cycles.device='CPU';s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_use_gpu=False
            s.render.resolution_percentage=50;s.cycles.samples=8
            s.cycles.adaptive_min_samples=4
            frames=[A+v for v in (0,24,43,60,77,86,90,119)]
        capture(s,'ignition' if proof else 'studio',frames,quality)

