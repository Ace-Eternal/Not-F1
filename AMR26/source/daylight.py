"""Codex 2026-12-26 · 同机位日照对照及车载视点。仅作为检视背景，未写进赛车。"""
import math
def material(name,base,rough,aggregate=0):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    t=m.node_tree
    b=t.nodes.get('Principled BSDF')
    b.inputs[0].default_value=(*base,1)
    b.inputs['Roughness'].default_value=rough
    if aggregate:
        uv=t.nodes.new('ShaderNodeTexCoord')
        noise=t.nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value=aggregate
        noise.inputs['Detail'].default_value=3.1
        noise.inputs['Roughness'].default_value=.61
        t.links.new(uv.outputs['Object'],noise.inputs[0])
        ramp=t.nodes.new('ShaderNodeValToRGB')
        for stop,pos,value in zip(ramp.color_ramp.elements,[.21,.79],[.32,1.67]):
            stop.position=pos
            stop.color=(*(a*value for a in base),1)
        t.links.new(noise.outputs[0],ramp.inputs[0])
        t.links.new(ramp.outputs[0],b.inputs[0])
        bump=t.nodes.new('ShaderNodeBump')
        bump.inputs['Distance'].default_value=.0023
        bump.inputs['Strength'].default_value=.58
        t.links.new(noise.outputs[0],bump.inputs['Height'])
        t.links.new(bump.outputs[0],b.inputs['Normal'])
    return m
def block(name,m,loc,dims,bevel=.0):
    mesh=bpy.data.meshes.new(name)
    x,y,z=(k*.5 for k in dims)
    mesh.from_pydata([(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),
                      (-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],[],
                     [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    mesh.update()
    o=bpy.data.objects.new(name,mesh)
    s.collection.objects.link(o)
    o.location=loc
    o.data.materials.append(m)
    if bevel:
        mod=o.modifiers.new('Edge','BEVEL')
        mod.width=bevel
        mod.segments=3
    return o
track=material('Pit apron',(.115,.113,.111),.76,114)
chalk=material('Chalk',(.65,.636,.59),.67,129)
ochre=material('Pit line',(.82,.464,.027),.68,110)
cement=material('Concrete',(.163,.155,.144),.79,92)
graphite=material('Paddock',(.035,.044,.054),.54)
rail=material('Aluminium',(.35,.393,.44),.31)
bpy.data.objects['Basalt'].data.materials[0]=track
green=material('Pitbox enamel',(.008,.059,.053),.31)
door=material('Shutters',(.084,.097,.109),.39)
darkglass=material('Smoked glazing',(.009,.021,.032),.12)
inlay=material('Recess',(.003,.004,.005),.74)
for i in range(-7,8):
    block('Pitwall',cement,(-4.65,i*2.8,.39),(.45,2.79,.78),.024)
    block('Pitwall skirting',graphite,(-4.418,i*2.8,.067),(.02,2.79,.116),.006)
    block('Pitwall cap',green,(-4.63,i*2.8,.719),(.462,2.79,.098),.012)
    block('Door',graphite,(-8.12,i*3.5,1.8),(.2,3.49,3.6))
    block('Shutter',door,(-7.97,i*3.5,1.22),(.1,3.25,2.44))
    block('Glazing',darkglass,(-7.91,i*3.5,1.89),(.07,3.17,.47),.018)
    for j in range(11):
        block('Louvre',graphite,(-7.90,i*3.5,.75+j*.083),(.045,3.26,.014))
    for j in range(-2,3):
        block('Bay light frame',graphite,(-7.865,i*3.5+j*.618,1.89),(.032,.038,.473))
    block('Frame',rail,(-7.62,i*3.5+1.75,1.75),(.4,.179,3.5),.014)
    block('Bumper',green,(-7.39,i*3.5+1.75,.76),(.1,.221,1.52),.015)
    block('Post',rail,(-4.65,i*2.8,.924),(.04,.038,.29))
    for offset in (-1.16,1.16):
        block('Anchor plate',graphite,(-4.422,i*2.8+offset,.49),(.01,.07,.07),.004)
        block('Anchor',rail,(-4.414,i*2.8+offset,.49),(.01,.035,.035),.002)
for h in (.815,1.06):block('Rail',rail,(-4.65,0,h),(.054,55,.035),.013)
block('Awning',graphite,(-6.15,0,2.56),(4,55,.11),.012)
block('Pit lip',green,(-4.14,0,2.54),(.09,55,.245),.016)
block('Drain',inlay,(-3.96,0,.0001),(.162,55,.0004))
for x in (-4.04,-3.88):block('Drain lip',rail,(x,0,.0002),(.012,55,.0004))
block('Apron',chalk,(-3.43,0,.00022),(.105,60,.00035))
block('Line',ochre,(2.64,0,.00024),(.092,60,.00032))
for y in (-3.21,3.21):
    block('Box',chalk,(0,y,.00018),(2.38,.08,.00028))
    for side in (-1,1):block('Box',chalk,(side*1.15,y-math.copysign(.28,y),.00017),(.08,.49,.00027))
cam=bpy.data.objects['Launch']
cam.data.dof.use_dof=True
cam.data.dof.focus_distance=(cam.location-Vector((.35,-.4,.54))).length
cam.data.dof.aperture_fstop=3.6
sun.energy=5.7
sun.angle=.019
day.rotation_euler=Vector((.41,.72,-1.25)).to_track_quat('-Z','Y').to_euler()
if 'pits' in sys.argv:
    # 用弱漫射补光模拟车手白色装备对仪表的反射，保证逆光下握把和旋钮仍可辨识。
    fill_data=bpy.data.lights.new('Return from cockpit','AREA')
    fill_data.energy=.82
    fill_data.shape='DISK'
    fill_data.size=.28
    fill_data.color=(.94,.98,1)
    fill=bpy.data.objects.new('Return from cockpit',fill_data)
    s.collection.objects.link(fill)
    fill.location=(0,-.096,.774)
    fill.rotation_euler=Vector((0,-.31,-.145)).to_track_quat('-Z','Y').to_euler()
    # 让相机和车漆看见同一个环境，镜面也能读到护栏、路肩和左右不同的标线。
    world=s.world.node_tree
    output=next(n for n in world.nodes if n.type=='OUTPUT_WORLD')
    world.links.new(bg.outputs[0],output.inputs[0])
    for side in (-1,1):
        block('Apron extension',cement,(-4.65,side*69,.39),(.45,96,.78),.022)
        block('Apron cap',green,(-4.65,side*69,.74),(.46,96,.11),.01)
        block('Shutter extension',graphite,(-8.1,side*51,1.5),(.1,50,3))
    for x,y,w in [(3.18,0,.131),(-3.43,0,.106),(15.6,0,.15)]:
        if x==-3.43:
            for d in (-1,1):block('Lane',chalk,(x,d*95,.00018),(w,129,.00028))
        else:block('Lane',chalk,(x,y,.00018),(w,311,.00028))
    for d in (-1,1):
        block('Sideline',graphite,(5.06,d*69,.5),(.22,74,1),.04)
        block('Pit exit',green,(5.05,d*69,.31),(.24,73.95,.36),.01)
    block('Apron main rail',cement,(5.06,0,.436),(.32,64,.872),.027)
    block('Rail trim',green,(5.06,0,.49),(.33,64,.24))
    block('Rail trim',rail,(5.06,0,.927),(.054,65,.061),.02)
    block('Retaining wall',cement,(17.01,0,.54),(.6,326,1.08),.023)
    for y in range(-115,116,4):
        block('Stops',rail,(5.066,y,1.207),(.044,.044,.732))
        block('Pole',rail,(17,y,2),(.09,.09,2.56))
        if y%12==1:
            block('Pole',graphite,(5.06,y,3.1),(.076,.076,4.62))
            block('Housing',graphite,(5.06,y,5.38),(1.24,.346,.15),.032)
            block('Inset',chalk,(5.06,y,5.306),(1.18,.329,.016))
        block('Box chalk',chalk,(-1.35,y,.0001),(1.2,.07,.00019))
    for h in (1.17,1.56):block('Railing',rail,(5.066,0,h),(.039,234,.03))
    for h in (1.27,1.9,2.5,3.18):block('Rail fence',rail,(16.99,0,h),(.024,326,.027))
    for y in (-69,77):
        block('Bridge',green,(4.7,y,5.4),(24,1,2),.13)
        block('Bridge edge',graphite,(4.7,y,4.52),(24.1,1.08,.21))
        for x in (-5.6,15.65):block('Bridge leg',graphite,(x,y,2.49),(.59,.78,5.1))
