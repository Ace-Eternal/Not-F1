"""Codex 2026-12-26 · 使用已打包的 AMR26 工程进行低机位条光摄影。"""
import bpy,sys
from mathutils import Vector,Matrix
from pathlib import Path
root=Path(__file__).resolve().parents[1]
s=bpy.context.scene
takes,w,spp,folder=sys.argv[sys.argv.index('--')+1:][:4]
s.cycles.samples=int(spp)
s.render.resolution_x=int(w)
s.render.resolution_y=round(int(w)*9/16)
s.cycles.adaptive_threshold=.011
s.render.resolution_percentage=100
s.cycles.use_denoising=True
s.camera=bpy.data.objects['Apex']
cam=s.camera
car=bpy.data.objects['AMR26']
car['RPM']=3500.0
car['Rain']=.13
car.update_tag()
lights=[o for o in s.objects if o.type=='LIGHT']
for ob in lights:ob.hide_render=True
receivers=bpy.data.collections.new('Vehicle light')
for obj in car.children_recursive:
    if obj.type=='MESH':receivers.objects.link(obj)
bg=s.world.node_tree.nodes['Background']
bg.inputs[0].default_value=(.075,.108,.122,1)
bg.inputs[1].default_value=.145
s.world.node_tree.nodes['Seamless'].inputs[0].default_value=(.003,.005,.0068,1)
tree=bpy.data.materials['Smoked slate'].node_tree
gb=tree.nodes.get('Principled BSDF')
gb.inputs[0].default_value=(.022,.029,.036,1)
gb.inputs['Specular IOR Level'].default_value=.195
# 地面在远端平滑衰减到背景同色，避免低机位看见摄影台边线。
link=tree.links.new
position=tree.nodes.new('ShaderNodeNewGeometry').outputs['Position']
rad=tree.nodes.new('ShaderNodeVectorMath')
rad.operation='LENGTH'
link(position,rad.inputs[0])
fade=tree.nodes.new('ShaderNodeMapRange')
fade.interpolation_type='SMOOTHERSTEP'
fade.inputs['From Min'].default_value=3.05
fade.inputs['From Max'].default_value=13
link(rad.outputs['Value'],fade.inputs['Value'])
black=tree.nodes.new('ShaderNodeEmission')
black.inputs[0].default_value=(.003,.005,.0068,1)
merge=tree.nodes.new('ShaderNodeMixShader')
link(fade.outputs[0],merge.inputs[0])
link(gb.outputs[0],merge.inputs[1])
link(black.outputs[0],merge.inputs[2])
link(merge.outputs[0],tree.nodes.get('Material Output').inputs[0])
# 钨丝暖边、冷白背光和无色测光卡，保留原漆面材质。
white=(1.,.985,.947)
pearl=(.86,.963,1.)
aqua=(.37,.84,.94)
warm=(1.,.74,.53)
def strip(i,p,t,l,h,power,color,along=(0,1,0)):
    o=lights[i]
    o.hide_render=False
    o.location=p
    z=(Vector(p)-Vector(t)).normalized()
    y=z.cross(Vector(along)).normalized()
    x=y.cross(z).normalized()
    o.rotation_euler=Matrix((x,y,z)).transposed().to_euler()
    d=o.data
    d.shape='RECTANGLE'
    d.size=l
    d.size_y=h
    d.color=color
    d.energy=power

def lens(pos,aim,f,focus,stop=5.6):
    cam.location=pos
    cam.rotation_euler=(Vector(aim)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=f
    cam.data.dof.use_dof=True
    cam.data.dof.aperture_blades=9
    cam.data.dof.aperture_fstop=stop
    cam.data.dof.focus_distance=(cam.location-Vector(focus)).length

# 从低机位与条光试片中保留 14、18、20 三组，分别突出车体比例、车号与侧箱下切。
shots={
    'Profile':((9.75,-4.27,1.16),(0,-.09,.434),60,(.42,-.47,.54),6.3),
    'Number':((1.14,-2.412,1.528),(.073,-1.408,.59),60,(.071,-1.435,.572),4.5),
    'Cutback':((2.103,-1.55,1.069),(.41,.36,.62),64,(.548,-.129,.591),4.)
}
# 轮廓灯只照车身，避免摄影台上留下两块白色光斑。
for j in (0,4):lights[j].light_linking.receiver_collection=receivers
strip(4,(.33,4.33,1.88),(.03,1.125,.44),3.19,.152,72,warm,(1,0,0))
strip(5,(-1.28,-4.29,1.25),(.21,-1.44,.4),3.33,.27,70,pearl,(0,0,1))
strip(6,(1.97,-4.39,2.59),(.26,-1.69,.41),3.85,.72,81,pearl,(1,0,0))
s.view_settings.exposure=.1
for name in takes.split(','):
    lens(*shots[name])
    if name=='Profile':
        gb.inputs['Roughness'].default_value=.183
        strip(0,(-2.88,1.35,1.53),(.13,.257,.47),6.87,.25,179,pearl)
        strip(1,(-.15,-1.44,4.41),(0,-.01,.47),5.67,.77,174,pearl)
        strip(2,(3.71,-.2,1.47),(.45,.34,.65),6.67,.53,177,pearl)
        strip(3,(3.65,-.53,.69),(.33,-.15,.47),6.66,.11,43,pearl)
        strip(7,(-2.67,1.8,3.875),(0,.67,.216),6.46,2.76,82,(.6,.803,.874))
    else:
        gb.inputs['Roughness'].default_value=.258
        if name=='Number':
            strip(0,(-2.28,-.83,1.67),(.13,.257,.47),6.57,.22,161,pearl)
        else:
            strip(0,(-2.25,-1.05,2.51),(.16,-1.59,.57),5.28,.34,188,pearl)
        strip(1,(.69,-.09,4.29),(.25,-.42,.69),6.1,.74,116,pearl)
        strip(2,(3.93,-1.1,1.13),(.17,-.11,.5),6.68,.305,125,white)
        strip(3,(3.22,-.53,.77),(.38,-.15,.47),6.69,.13,29,aqua)
        strip(7,(-2.67,1.8,3.875),(0,.67,.216),6.46,1.4,39,(.6,.803,.874))
    print('Shot',name,flush=True)
    s.render.filepath=str(root/folder/(name+'.png'))
    bpy.ops.render.render(write_still=True)
