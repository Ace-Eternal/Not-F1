"""2026-12-26 · Codex。采用 W17 的近景实体地台与远景渐隐，远端连到同色背景。"""
def blend_stage():
    nt=mats['Studio slate'].node_tree
    bs=shader('Studio slate')
    def node(kind,x,y):
        n=nt.nodes.new('ShaderNode'+kind);n.location=(x,y);return n
    def wire(a,ao,b,bi):nt.links.new(a.outputs[ao],b.inputs[bi])
    pos=node('NewGeometry',-1462,418)
    fine=node('TexNoise',-1145,316)
    fine.inputs['Scale'].default_value=167
    fine.inputs['Detail'].default_value=1.72
    wire(pos,'Position',fine,'Vector')
    rough=node('MapRange',-652,305)
    rough.inputs[3].default_value=.289;rough.inputs[4].default_value=.49
    wire(fine,'Fac',rough,0);wire(rough,0,bs,'Roughness')
    bump=node('Bump',-319,-81)
    bump.inputs['Strength'].default_value=.119;bump.inputs['Distance'].default_value=.00018
    wire(fine,'Fac',bump,'Height');wire(bump,0,bs,'Normal')
    r=node('VectorMath',-975,-313);r.operation='LENGTH';wire(pos,'Position',r,0)
    fade=node('MapRange',-673,-393);fade.inputs[1].default_value=3.3;fade.inputs[2].default_value=10.
    fade.interpolation_type='SMOOTHERSTEP';wire(r,'Value',fade,0)
    surf=node('Emission',185,-481);surf.inputs[0].default_value=(.014,.024,.044,1)
    mix=node('MixShader',486,215)
    out=nt.nodes.get('Material Output');out.location=(778,235)
    wire(fade,0,mix,0);wire(bs,0,mix,1);wire(surf,0,mix,2);wire(mix,0,out,0)
    tree=scene.world.node_tree
    ray=tree.nodes.new('ShaderNodeLightPath');ray.location=(-330,225)
    colour=tree.nodes.new('ShaderNodeBackground');colour.location=(-159,-316)
    colour.inputs[0].default_value=surf.inputs[0].default_value
    btn=tree.nodes.new('ShaderNodeMixShader');btn.location=(210,64)
    out=tree.nodes.get('World Output');out.location=(462,72)
    tree.links.new(ray.outputs['Is Camera Ray'],btn.inputs[0])
    tree.links.new(bg.outputs[0],btn.inputs[1])
    tree.links.new(colour.outputs[0],btn.inputs[2])
    tree.links.new(btn.outputs[0],out.inputs[0])
blend_stage()
