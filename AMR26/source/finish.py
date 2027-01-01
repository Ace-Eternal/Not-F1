"""Codex 2026-12-26 · 共享 Blender 与 glTF 的金属度-粗糙度链路。"""
def finish(i,m):
    nodes=m.node_tree.nodes
    link=m.node_tree.links.new
    bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    base=bs.inputs['Base Color'].links[0].from_node
    original=base.image
    m['map_source']=original.name
    nm=next((n for n in nodes if n.type=='NORMAL_MAP'),None)
    if nm:
        if i in [0,13,14,16]:
            nm.inputs['Strength'].default_value={0:.35,13:.32,14:.27,16:.55}[i]
        else:
            nodes.remove(nm.inputs['Color'].links[0].from_node)
            nodes.remove(nm)
    def tex(name,slot=None,data=True,y=0):
        n=slot if slot else nodes.new('ShaderNodeTexImage')
        n.image=bpy.data.images.load(str(root/'work'/(name+'.png')),check_existing=True)
        if data:n.image.colorspace_settings.name='Non-Color'
        n.location=(-1000,y)
        return n
    def normal(name,scale,uv=False):
        t=tex(name,y=-640)
        if uv:
            coord=nodes.new('ShaderNodeUVMap')
            coord.uv_map='Grain'
            coord.location=(-1230,-680)
            link(coord.outputs[0],t.inputs[0])
        n=nodes.new('ShaderNodeNormalMap')
        if uv:n.uv_map='Grain'
        n.location=(-440,-540)
        n.inputs['Strength'].default_value=scale
        link(t.outputs[0],n.inputs['Color'])
        link(n.outputs[0],bs.inputs['Normal'])
    def orm(name):
        n=nodes.new('ShaderNodeSeparateColor')
        n.location=(-480,-160)
        link(tex(name,y=-240).outputs[0],n.inputs[0])
        link(n.outputs[1],bs.inputs['Roughness'])
        link(n.outputs[2],bs.inputs['Metallic'])
        if name=='Lacquer':link(n.outputs[0],bs.inputs['Coat Weight'])
    def response(metal,rough,coat=0,cr=.16,spec=.48):
        for k,v in zip(('Metallic','Roughness','Coat Weight','Coat Roughness','Specular IOR Level'),(metal,rough,coat,cr,spec)):
            bs.inputs[k].default_value=v
    response(*{0:(.12,.22,.8),3:(.6,.34),4:(.07,.31,.53),5:(1,.04),6:(.65,.36),
        9:(.04,.1,.62),10:(.04,.34,.31),11:(.67,.42),12:(.69,.32,.24),
        13:(.0,.62,0,.1,.29),14:(.0,.56,0,.1,.33),15:(.96,.19),16:(0,.72),
        17:(.05,.29,.75),19:(.23,.4),23:(.02,.34,.14)}.get(i,(.05,.4)))
    if i in [4,9,10,23]:
        link(base.outputs['Alpha'],bs.inputs['Alpha'])
        m.surface_render_method='BLENDED' if i==9 else 'DITHERED'
        m.use_transparency_overlap=False
    if i==7:
        tex('Silverstone',base,False,280)
        response(.66,.24,.74,.085,.38)
        orm('Lacquer')
        normal('Mica',.72,True)
    if i==4:tex('Fernando',base,False,240)
    if i==10:tex('Shanghai',base,False,240)
    if i in [1,2,8,18]:
        response(.13,.37,{1:.22,2:.49,8:.32,18:.47}[i],.205)
        tex('Twill',base,False,250)
        orm('Resin')
        normal('TwillNormal',.46)
    if i in [13,14]:tex('Soft',base,False,260)
    if i==4:
        response(.025,.38,.15,.22,.28)
        link(base.outputs[0],bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value=.14
    if i==16:bs.inputs['Sheen Weight'].default_value=.23
    if i==0:
        link(base.outputs[0],bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value=.25
for i,m in enumerate(mats):finish(i,m)
