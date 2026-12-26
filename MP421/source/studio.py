"""Black studio with white cyclorama falloff and strips for the MP4-21."""
import bpy
from mathutils import Vector
from math import radians
def room(scene,rig,paper):
    # The direct softboxes light the rubber and printed artwork. Their
    # reflection flags can be moved independently in the editable file.
    world=next(n for n in scene.world.node_tree.nodes if n.type=='BACKGROUND')
    world.inputs[0].default_value=(.081,.077,.079,1)
    world.inputs[1].default_value=1.09
    scene.view_settings.exposure=-.61
    for obj in rig.objects:
        if obj.type=='LIGHT':
            obj.visible_glossy=False
            obj.data.specular_factor=.17
            obj.data.energy*=.31
            obj.data.color=(1,.967,.966)
    def box(name,p,target,w,h,energy,light=False):
        p=Vector((p[0],-p[2],p[1]))
        centre=Vector((target[0],-target[2],target[1]))
        if light:
            data=bpy.data.lights.new(name,'AREA');data.energy=energy
            data.shape='RECTANGLE';data.size=w;data.size_y=h
            data.color=(1,.94,.92);data.specular_factor=.081
        else:
            data=bpy.data.meshes.new(name)
            data.from_pydata([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[],[(0,1,2,3)])
            m=bpy.data.materials.new(name);m.use_nodes=True
            nodes=m.node_tree.nodes;e=nodes.new('ShaderNodeEmission')
            e.inputs[0].default_value=(1,.94,.965,1)
            e.inputs[1].default_value=energy
            m.node_tree.links.new(e.outputs[0],next(n for n in nodes if n.type=='OUTPUT_MATERIAL').inputs['Surface'])
            data.materials.append(m)
        obj=bpy.data.objects.new(name,data);rig.objects.link(obj)
        obj.location=p;obj.rotation_euler=(centre-p).to_track_quat('-Z','Y').to_euler()
        if not light:
            obj.visible_diffuse=False;obj.visible_camera=False;obj.visible_shadow=False;obj.visible_transmission=False
        obj.hide_set(True)
    for sign in (-1,1):
        box('Side • white bank',(sign*3.1,1.05,-.8),(0,.52,-.79),6.2,1.41,.985)
        box('Upper edge • fluorescent strip',(sign*2.3,2.92,-.9),(0,.54,-.9),7,.4,3.35)
        box('Low • kicker',(sign*3.3,.36,-.3),(0,.28,-.31),6.8,.12,.72)
        box('Vertical strip',(sign*2.98,1.67,-4.4),(0,.31,-.48),.64,2.93,4.75)
        box('Horizon return',(sign*1.82,1.12,3.18),(0,.38,0),.48,1.9,1.57)
        box('Lower side • silk',(sign*2.67,.205,-.85),(0,.225,-.64),6.8,.531,.907)
        box('Front • edge card',(sign*2.14,.685,1.85),(0,.53,-1.87),3.95,.86,.695)
        box('Fairing • low fill',(sign*2.62,.59,-1.55),(0,.27,-1.61),2.68,1.13,46,True)
        box('Rear wheel • low fill',(sign*2.77,.82,1.49),(0,.32,1.51),2.54,1.06,56,True)
        box('Front contour',(sign*2.18,2.45,-3.5),(0,.25,-1.5),2.4,2.5,108,True)
    box('Ceiling • neutral satin',(0,4.46,-.32),(0,0,-.32),8.2,6.85,1.02)
    box('Ceiling • far flag',(0,3.68,3.62),(0,.5,-.45),6.4,1.4,.087)
    box('Shoulder • flag',(0,1.76,2.46),(0,.72,.26),3.06,.463,.382)
    box('Back • low cyclorama',(0,.95,4.52),(0,.65,-.27),6.06,1.05,.18)
    box('Rim white',(0,2.4,2.93),(0,.1,.16),4.5,1.48,75,True)
    # A seamless, spatially varying paper floor. The floor receives the
    # natural shadows of wings, tyres and skid plank.
    m=paper.data.materials[0];tree=m.node_tree;nodes=tree.nodes;links=tree.links
    bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Roughness'].default_value=.76
    bs.inputs['Specular IOR Level'].default_value=.087
    loc=nodes.new('ShaderNodeNewGeometry');loc.location=(-1000,0)
    scale=nodes.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.location=(-800,0)
    scale.inputs[1].default_value=(.30,.19,1.18)
    links.new(loc.outputs['Position'],scale.inputs[0])
    length=nodes.new('ShaderNodeVectorMath');length.operation='LENGTH';length.location=(-620,0)
    links.new(scale.outputs[0],length.inputs[0])
    fall=nodes.new('ShaderNodeValToRGB');fall.location=(-430,0)
    links.new(length.outputs['Value'],fall.inputs[0])
    ramp=fall.color_ramp;ramp.interpolation='EASE'
    ramp.elements[0].color=(.265,.242,.243,1)
    ramp.elements[1].color=(.001,.001,.001,1)
    ramp.elements.new(.48).color=(.275,.268,.268,1)
    ramp.elements.new(.755).color=(.035,.03,.034,1)
    links.new(fall.outputs[0],bs.inputs['Base Color'])
