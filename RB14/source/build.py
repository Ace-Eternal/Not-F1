"""RB14, centimetre-scale fit from measured author mesh. All positions in metres."""
from pathlib import Path
import numpy as np
exec((Path(__file__).parent/'base.py').read_text(),globals())
sys.path.insert(0,str(SRC))
variant=os.getenv('CAR','RB14')
assert variant in ('RB14','RB14D')
disrupt=variant=='RB14D'
scene.name=variant+'  •  '+('Silverstone 19.02.2018  /  Daniel Ricciardo' if disrupt else '2018   /   Max Verstappen')
def texture(key,path,alpha=False,normal=None,rough=None,gain=1):
    tree=mats[key].node_tree;bs=shader(key)
    def source(file,dy):
        t=tree.nodes.new('ShaderNodeTexImage');t.location=(-680,dy)
        t.image=bpy.data.images.load(str(file),check_existing=True)
        if dy!=350:t.image.colorspace_settings.name='Non-Color'
        return t
    def wire(a,b):
        for link in list(b.links):tree.links.remove(link)
        tree.links.new(a,b)
    t=source(path,350)
    wire(t.outputs[0],bs.inputs['Base Color'])
    if alpha:
        wire(t.outputs[1],bs.inputs['Alpha'])
        mats[key].surface_render_method='DITHERED'
        mats[key]['alphaMode']='MASK'
    if normal:
        n=tree.nodes.new('ShaderNodeNormalMap');n.location=(-260,-280);n.inputs[0].default_value=gain
        wire(source(normal,-320).outputs[0],n.inputs[1]);wire(n.outputs[0],bs.inputs['Normal'])
    if rough:wire(source(rough,20).outputs[0],bs.inputs['Roughness'])
    tree.nodes.active=t
for key in ['Sidewall','Slick']:
    loc=ROOT/'textures'/('white' if disrupt else 'soft')
    if key=='Slick':loc=ROOT.parent/'W11/textures'
    m=mats[key];m.node_tree.nodes.clear()
    bs=m.node_tree.nodes.new('ShaderNodeBsdfPrincipled');out=m.node_tree.nodes.new('ShaderNodeOutputMaterial');out.location=(400,0);m.node_tree.links.new(bs.outputs[0],out.inputs[0])
    texture(key,loc/(key+'.png'),normal=loc/(key+'_N.png'),rough=loc/(key+'_R.png'),gain=.88)
    setp(key,Specular_IOR_Level=.36 if key=='Slick' else .29)
part('wheels.py')
for sign in sides:
    for front in [True,False]:wheel(sign,front)
section('00  •  Moving assemblies')
group('RearFlap',(0,.9598,2.239),'Chassis')
drive('RearFlap','rotation_euler',0,'v*.625',v='Aero')
for sign in sides:
    tag=side(sign)
    drive('KingF'+tag,'rotation_euler',2,f'-atan(tan(a*pi/180)/(1-{sign}*.8475*tan(a*pi/180)/3.55))',a='Steer')
    for axle in 'FR':
        drive('Spin'+axle+tag,'rotation_euler',0,'-v*pi/180',v='Roll')
        drive('Carrier'+axle+tag,'location',0,f'{sign}*.68*v',v='Service')
material('Beacon','dbf423',.075,.415)
part('shell.py')
part('hardware.py')
if not os.getenv('NO_CREW'):
    from crew import build as build_crew
    build_crew(globals(),variant=variant,wheel=(0,.590,-.634),rig=os.getenv('RIG','1')=='1')
for k,obj in groups.items():
    if k!='RB14':obj.empty_display_size=.013
root.update_tag()
bpy.context.view_layer.update()
print('ASSEMBLY',variant,len(scene.objects),sum(len(obj.data.loop_triangles) for obj in scene.objects if obj.type=='MESH'),flush=True)
if os.getenv('EXPORT'):
    for obj in list(scene.objects):
        if obj.type=='MESH' and obj.data.uv_layers and any(poly.loop_total>4 for poly in obj.data.polygons):
            obj.modifiers.new('Tangent triangulation','TRIANGULATE')
    bpy.ops.export_scene.gltf(filepath=str(ROOT/(variant+'.glb')),export_format='GLB',export_apply=True,export_yup=True,export_animations=False,export_tangents=True,export_cameras=False,export_lights=False,export_extras=True,export_image_format='AUTO')
if os.getenv('SAVE'):part('stage.py')
