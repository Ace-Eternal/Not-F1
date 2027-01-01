"""2026-12-26 · Codex。沿用 SF26 的分层材质，对照上海站色块校准。"""
def shader(key):return next(n for n in mats[key].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def setp(key,**kw):
    for n,val in kw.items():shader(key).inputs[n.replace('_',' ')].default_value=val
def lacquer(key,strength,r,ior=1.49):
    setp(key,Coat_Weight=strength,Coat_Roughness=r,Coat_IOR=ior)
for spec in [
 ('Black','16171b',.22,.38),('Forged','242427',.6,.31,None,.34),('Bead','edb20e',.46,.25,None,.54),
 ('Ti oxide','a98c78',.83,.248),('Safety latch','e1fc22',.33,.24,None,.39),
 ('Heat','514279',.77,.31),('Heat blue','38475c',.82,.28),('Red lens','870815',.22,.157,None,.66),
 ('Lens','131b2a',.62,.103,None,.42),('Bare alloy','c1c9ce',.9,.236),('Honeycomb','333236',.63,.47),
 ('Aramid','c3a15c',.45,.439),('Gunmetal','474850',.74,.24),('Rim gloss','19191d',.44,.205,None,.51),
 ('Tint','615487',.74,.09,None,.73),('Sapphire','102034',.4,.214,None,.617),('Vermilion','e30d20',.32,.22,None,.66),
 ('Piping','e8e6df',.46,.247),('Tail gold','bf9149',.88,.277),('Panel','1b1c21',.21,.42),
 ('Woven','ffffff',.18,.42,'Carbon',.193,'Carbon',.52),('Twill mist','ffffff',.09,.48,'Carbon',.079,'Carbon',.33),
 ('Resin','ffffff',.22,.343,'Carbon',.25,'Carbon',.49),('Liner','ffffff',.075,.56,'Carbon',.043,'Carbon',.34),
 ('Rose gold','d2a16b',.92,.24),('Bronze','86543e',.83,.32),('Fibre hood','19191d',.22,.29,None,.44),
 ('Yellow lacquer','ffcd03',.23,.203,None,.75),('Porcelain','f5f6f2',.15,.21,None,.65),
 ('Windscreen','8398a3',.08,.104,None,.38),('Steel braid','6f747a',.84,.331)]:
    material(*spec)
material('Red diode','ff1004',.04,.19,emit=3.17)
material('Green diode','1feb71',.07,.21,emit=2.11)
material('Shift lens','f6f5fa',.05,.22,emit=.24)
material('Amber pilot','ff7906',.05,.22,emit=2.3)
setp('Windscreen',Alpha=.205,IOR=1.52)
setp('Visor',Base_Color=linear('655868'),Roughness=.067,Coat_Weight=.86,Coat_Roughness=.041)
setp('Glass',Roughness=.033,Metallic=1.)
for k in ['Microfibre']:setp(k,Sheen_Weight=.087,Sheen_Roughness=.72)

def decal(key):
    bs=shader(key)
    tree=mats[key].node_tree
    texture=bs.inputs['Base Color'].links[0].from_node
    tree.links.new(texture.outputs['Alpha'],bs.inputs['Alpha'])
    mats[key].surface_render_method='DITHERED'
    mats[key].use_transparency_overlap=False

# 所有纹理仍使用原 UV。颜色贴图由 Blender 按 sRGB 解释。
info=json.loads((ROOT/'work/info.json').read_text(encoding='utf8'))
names={0:'Woven',3:'Carbon',11:'Steel',13:'Windscreen',14:'Mirror L',16:'Camera yellow',17:'Black',22:'Carbon'}
for k in (2,4,8,9,10,12,15,18,19,20,21,23,24,25,26,1):
    key='Source%02d'%k
    tex=key
    if k==1:
        key='Papaya • anthracite • teal'
        tex='Papaya'
    if k==4:key='McLaren • livery film'
    if k==15:key='Norris • lettering'
    if k==23:key='Steering • legends'
    if k==10:key='Harness • seat webbing'
    if k==8:key='McLaren • wheel disk'
    metal,rough,coat,cr={
        1:(.04,.395,.073,.301),2:(.58,.305,.11,.232),4:(.018,.435,.024,.296),
        8:(.55,.272,.52,.123),9:(.41,.211,.48,.16),10:(.018,.69,.0,.32),
        12:(.197,.496,.12,.226),15:(.018,.425,.024,.296),20:(.21,.384,.154,.18),
        23:(.061,.39,.202,.198)}.get(k,(.08,.34,.19,.21))
    names[k]=key
    material(key,'ffffff',metal,rough,tex,coat)
    lacquer(key,coat,cr)
    if k in (4,15,23):decal(key)
    if k in (1,4,15):setp(key,Specular_IOR_Level=.249 if k==1 else .112)
material('Camera yellow','d6fa2f',.06,.29,coat=.425)
material('Papaya','ff7703',.04,.395,coat=.073)
setp('Papaya',Specular_IOR_Level=.249,Coat_Roughness=.301)
material('Anthracite','14171b',.25,.28,coat=.53)
material('Seal','101116',.04,.81)
material('Mirror L','dee5eb',1.,.026,coat=.11)
material('Mirror R','dee5eb',1.,.026,coat=.11)
material('Papaya seam','742e0f',.05,.43)
material('Matte composite','171b20',.2,.45,coat=.093)
finish_colors=('Navy','Papaya','Teal','Anthracite')
for tone,hexval in zip(finish_colors,('1d1d3a','ff7703','005669','111318')):
    k='MCL40 • '+tone
    material(k,hexval,.04,.395,None,.073,'Lacquer',.179)
    setp(k,Specular_IOR_Level=.249,Coat_Roughness=.301)
setp(names[10],Sheen_Weight=.22)
for key in ('LN1','ShanghaiSide','ShanghaiNose','ShanghaiAllwyn','ShanghaiCard','HaloClub','HaloWork','HaloCat','ShanghaiArrow','ShanghaiWing'):
    material(key,'ffffff',.018,.435,key,.024)
    lacquer(key,.024,.296)
    setp(key,Specular_IOR_Level=.112)
    decal(key)
