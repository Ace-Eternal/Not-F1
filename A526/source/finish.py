"""2026-12-26 · Codex。漆面、编织铺层、紧固件、轮胎与独立仪表。"""
def shader(key):
    return mats[key].node_tree.nodes.get('Principled BSDF')

for args in [
    ('Bleu Alpine','0068dc',.723,.217,None,.41),
    ('BWT Pink','ff549e',.133,.272,None,.37),
    ('Blue trim','001456',.295,.305,None,.58),
    ('Vernis','0c1019',.35,.21,None,.8),
    ('Carbon','20222a',.24,.31,'Carbon',.134,'Carbon',.733),
    ('Dry carbon','1b1c23',.14,.44,'Carbon',.033,'Carbon',.52),
    ('Twill','2f3238',.18,.34,'Carbon',.147,'Carbon',.54),
    ('Slick','212325',.012,.52,'Slick',0,'Slick',.76),
    ('Sidewall','252629',.025,.52,'Sidewall',0,'Sidewall',.63),
    ('Microfibre','212327',.04,.77,'Microfibre',0,'Microfibre',.74),
    ('Webbing','191923',.02,.68,'Harness',0,'Microfibre',.48),
    ('Alcantara','181a25',.055,.76),
    ('Transfer','f6f8ff',.041,.38,'Transfers',.116),
    ('Screen','141c31',.05,.242,'Telemetry',.13),
    ('Satin','1e2127',.35,.405),('Graphite','454853',.72,.32),
    ('Shadow','05060a',.027,.91),('Duct','0c0e14',.08,.74),
    ('Black','111217',.19,.531),('Rubber','24252c',.035,.659),
    ('Grip','1c1e25',.042,.6),('Anodised','11151c',.62,.258),
    ('Rim gloss','12151d',.66,.211,None,.46),('Dish','252932',.47,.32,None,.24),
    ('Gunmetal','50535c',.83,.283),('Plank','776547',.06,.54),
    ('Steel','969aa0',.86,.229),('Aluminium','c3c3cf',.77,.266),
    ('Titanium','ada294',.87,.255),('Ti oxide','a08674',.77,.299),
    ('Bare alloy','b3b2ae',.87,.28),('Nut','6c747d',.86,.283),
    ('Brake','494343',.5,.5),('Copper','bf694b',.73,.31),
    ('Inconel','94816e',.85,.26),('Weld','836349',.83,.27),
    ('Heat blue','514a67',.85,.234),('Tail gold','bea06f',.86,.258),
    ('White','f2f3f6',.035,.32),('Vermilion','ee2145',.117,.34),
    ('Cyan','02cfea',.095,.31),('Ice','9ed2ff',.33,.14,None,.41),
    ('Silvered mirror','dce6f1',.99,.042,None,.26),
    ('Rain lens','69050a',.16,.205,None,.6),
    ('Rain LED','ff221a',.14,.25,None,.28,None,1,1.24),
    ('Shift green','33ff76',.035,.225,None,.37,None,1,2.24),
    ('Shift red','ff1529',.035,.225,None,.37,None,1,2.24),
    ('Shift blue','1d49ff',.035,.225,None,.37,None,1,2.34),
    ('LED off','394052',.23,.222,None,.5),
    ('Warning amber','ff9e34',.065,.23,None,.3,None,1,1.2),
]:
    material(*args)
for key in ('Bleu Alpine','BWT Pink','Dish','Grip','Alcantara','Plank','Satin'):
    nt=mats[key].node_tree
    bs=shader(key)
    tex=nt.nodes.new('ShaderNodeTexCoord')
    tex.location=(-1100,-150)
    noise=nt.nodes.new('ShaderNodeTexNoise')
    noise.location=(-830,-140)
    noise.inputs['Scale'].default_value={'Grip':1940,'Alcantara':2680,'Plank':85,'Dish':905}.get(key,1270)
    noise.inputs['Detail'].default_value=2.5
    noise.inputs['Roughness'].default_value=.58
    nt.links.new(tex.outputs['Object'],noise.inputs['Vector'])
    b=nt.nodes.new('ShaderNodeBump')
    b.location=(-273,-210)
    b.inputs['Distance'].default_value=.00006 if key in ('Grip','Alcantara') else .000016
    b.inputs['Strength'].default_value=.38 if key in ('Grip','Alcantara') else .17
    nt.links.new(noise.outputs['Fac'],b.inputs['Height'])
    nt.links.new(b.outputs['Normal'],bs.inputs['Normal'])
    if key=='Bleu Alpine':
        bs.inputs['Coat Roughness'].default_value=.091
        bs.inputs['Coat IOR'].default_value=1.423
    elif key=='BWT Pink':
        bs.inputs['Coat Roughness'].default_value=.118
    elif key in ('Alcantara','Grip'):
        bs.inputs['Sheen Weight'].default_value=.27 if key=='Alcantara' else .093
for k in ('Carbon','Dry carbon','Twill','Slick','Sidewall'):
    bs=shader(k)
    bs.inputs['Coat Roughness'].default_value=.247 if k!='Carbon' else .192
    if k in ('Slick','Sidewall'):
        bs.inputs['Specular IOR Level'].default_value=.34
    else:
        bs.inputs['Specular IOR Level'].default_value=.255
def base_image(k):
    return shader(k).inputs['Base Color'].links[0].from_node
mats['Transfer'].node_tree.links.new(base_image('Transfer').outputs['Alpha'],shader('Transfer').inputs['Alpha'])
mats['Transfer'].surface_render_method='BLENDED'
shader('Transfer').inputs['Specular IOR Level'].default_value=.155
shader('Transfer').inputs['Coat Weight'].default_value=.079
shader('Transfer').inputs['Coat Roughness'].default_value=.31
mats['Screen'].node_tree.links.new(base_image('Screen').outputs[0],shader('Screen').inputs['Emission Color'])
shader('Screen').inputs['Emission Strength'].default_value=.84
