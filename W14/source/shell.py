"""2026-12-26 · Codex。车壳保留原始 UV，织物和树脂微表面另用米制坐标。"""
import numpy as np
from mathutils.bvhtree import BVHTree
def shader(key):
    return next(n for n in mats[key].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def setp(key,**kw):
    bs=shader(key)
    for n,val in kw.items():bs.inputs[n.replace('_',' ')].default_value=val
def lacquer(key,strength,r,ior=1.49):
    setp(key,Coat_Weight=strength,Coat_Roughness=r,Coat_IOR=ior)
material('Black','13171c',.35,.34)
material('Forged','1f2026',.66,.262,coat=.35)
material('Bead','242828',.41,.264,coat=.67)
material('Ti oxide','b3a196',.84,.24)
material('Safety latch','15bb46',.41,.275,coat=.38)
material('Heat','554878',.75,.3)
material('Red lens','9e0a0f',.265,.184,coat=.765)
material('Red diode','ff1405',.05,.23,emit=4.4)
material('Green diode','0bff96',.1,.25,emit=2.4)
material('Lens','0c1021',.61,.1,coat=.5)
material('Bare alloy','aab4c0',.93,.24)
material('Honeycomb','343338',.77,.425)
material('Aramid','cda44f',.61,.366)
material('Gunmetal','424349',.73,.24)
material('Rim gloss','151717',.46,.216,coat=.51)
material('Tint','1e72cb',.745,.128,coat=.65)
material('Sapphire','080f25',.385,.218,coat=.697)
material('Vermilion','f20e2b',.22,.274,coat=.68)
material('Piping','c8d8ef',.493,.24)
material('Woven','ffffff',.21,.42,'Carbon',.275,'Carbon',.64)
material('Panel','1c1f27',.29,.39)
material('Tail gold','c19753',.87,.26)
setp('Slick',Specular_IOR_Level=.36)
setp('Sidewall',Specular_IOR_Level=.305)
setp('Visor',Base_Color=linear('391b5f'),Roughness=.057,Coat_Weight=.75,Coat_Roughness=.053)
setp('Glass',Roughness=.034,Metallic=1.)
for k in ['Nomex1','Microfibre','Glove1']:setp(k,Sheen_Weight=.17,Sheen_Roughness=.66)
material('Telemetry','ffffff',.02,.35,'Telemetry',.08)
lcd=shader('Telemetry')
mats['Telemetry'].node_tree.links.new(lcd.inputs['Base Color'].links[0].from_socket,lcd.inputs['Emission Color'])
lcd.inputs['Emission Strength'].default_value=.88
material('Helmet paint','ffffff',.24,.252,'Crown',.58)
material('Suit webbing','ffffff',.03,.64,'Webbing',0,'Nomex1',.51)
material('Visor film','ffffff',.26,.27,'Brow',.38)
material('Race ID','ffffff',.28,.29,'Identity',.24)
info=json.loads((ROOT/'work/info.json').read_text(encoding='utf-8'))
def original(k):
    d=np.load(ROOT/f'work/{k:02}.npz')
    pos=d['pos'].astype('d')*CAL['scale']+CAL['offset']
    return d,pos
# 源文件用 36 号材质模拟黑色液晶表底，1、2、24 各有自己的底色或印刷膜。
properties={
    0:(.41,.44,.05),1:(.29,.304,.37),2:(.09,.38,.26),3:(.11,.37,.16),
    5:(.25,.37,.29),7:(.2,.48,.14),8:(.3,.36,.15),9:(.73,.29,.08),
    15:(.55,.33,.11),16:(.03,.74,0),17:(.08,.4,.08),19:(.2,.43,.14),
    20:(.72,.29,.07),21:(.26,.38,.18),23:(.23,.36,.25),24:(.04,.35,.24),
    26:(.28,.37,.25),32:(.84,.32,.05),33:(.21,.102,.43),34:(.3,.34,.16),
    36:(.16,.295,.52),38:(.75,.25,.13),39:(.1,.37,.1),41:(.21,.39,.19),
    42:(.18,.39,.12),43:(.08,.36,.29),44:(.12,.36,.12),45:(.16,.39,.12),
    49:(.79,.31,.09)}
names={10:'Rubber',11:'Black',12:'Steel',13:'Signal',14:'Woven',18:'Woven',
       46:'Gunmetal',47:'Glass',48:'Duct'}
weave={1,23,26}
def image_source(tree,key,x,y):
    n=tree.nodes.new('ShaderNodeTexImage')
    n.location=(x,y);n.image=bpy.data.images.load(str(TEX/(key+'.png')),check_existing=True)
    n.image.colorspace_settings.name='Non-Color'
    return n
def micro(key,texture,weight,grain=False):
    tree=mats[key].node_tree;bs=shader(key)
    norm=tree.nodes.new('ShaderNodeNormalMap');norm.location=(-240,-220)
    norm.inputs['Strength'].default_value=weight
    im=image_source(tree,texture,-580,-200)
    if grain:
        uv=tree.nodes.new('ShaderNodeUVMap');uv.uv_map='Twill';uv.location=(-870,-160)
        tree.links.new(uv.outputs['UV'],im.inputs['Vector']);norm.uv_map='Twill'
    tree.links.new(im.outputs['Color'],norm.inputs['Color'])
    tree.links.new(norm.outputs['Normal'],bs.inputs['Normal'])
for mi in sorted(set(d[3] for d in CAL['parts'].values() if d[2]=='保留')):
    if mi in names:continue
    data=info[str(mi)]
    tex=next(TEX.glob(f'*_{mi:02d}.png')).stem
    key=names[mi]=tex
    metal,rough,coat=properties.get(mi,(.09,.42,.115))
    material(key,'ffffff',metal,rough,tex,coat)
    lacquer(key,coat,.152 if mi in (1,2,24,32) else .232)
    mat=mats[key];tree=mat.node_tree;bs=shader(key)
    if data.get('alphaMode')=='BLEND':
        tree.links.new(bs.inputs['Base Color'].links[0].from_node.outputs['Alpha'],bs.inputs['Alpha'])
        mat.surface_render_method='DITHERED'
    if mi in weave:
        micro(key,'Carbon_N',.49 if mi==1 else .82,True)
        setp(key,Specular_IOR_Level=.325)
    elif mi in (7,8,9,15,17,19,34,41,42):
        micro(key,f'normal{mi:02d}',.65)
    if mi==16:setp(key,Sheen_Weight=.17)
micro('Sidewall','normal28',.61)
setp('Sidewall',Roughness=.58)
def grain_layer(obj,xyz,f,normal,mi):
    # 按每面主法线选择连续投影平面；原颜色层绝不平移、重排或放大。
    dominant=np.argmax(abs(normal[f].mean(1)),axis=1)
    tex=np.empty((len(f),3,2),'f')
    for q,pair in enumerate(((2,1),(0,2),(0,1))):
        hit=dominant==q
        tex[hit]=xyz[f[hit]][:,:,pair]*(7.9 if mi==1 else 8.25)
    layer=obj.data.uv_layers.new(name='Twill')
    layer.uv.foreach_set('vector',tex.ravel())
    obj.data.uv_layers.active_index=0;obj.data.uv_layers[0].active_render=True
section('00  •  Moving assemblies')
for tag,corner in CORNERS.items():
    c=corner['center']
    # 转向主销取上下悬臂外端。King 和 Axle 均落在轮辋中心。
    if tag[0]=='F':
        group('Steer'+tag[1],(copysign(.655,c[0]),c[1],-1.971),'W14')
    group('King'+tag,c,'Steer'+tag[1] if tag[0]=='F' else 'W14')
    axle=group('Axle'+tag,c,'King'+tag)
    axle.rotation_euler.y=-copysign(radians(corner['camber_deg']),c[0])
    group('Spin'+tag,c,'Axle'+tag)
    group('Carrier'+tag,c,'Spin'+tag)
group('RearFlap',CAL['hinge'],'Chassis')
group('Actuator',CAL['origins']['Actuator'],'Chassis')
group('Rack',WC,'Chassis')
group('LCD',WC,'Rack')
# 空座时束带平摊在座椅上。独立结点收拢并后移卡扣，子网格使用原始车身坐标。
belt=group('Harness',(0,0,0),'Chassis')
belt.location=convert(CAL['seat_fit']['translation'])
belt.scale=CAL['seat_fit']['scale']
for seat,fit in CAL['stop_seats'].items():
    stop=group(seat,fit['center'],'Chassis')
    stop.location=convert(CAL['origins'][seat])
    stop['Seat displacement XYZ (m)']=fit['translation']
for key,loc in CAL['origins'].items():
    if key.startswith(('Paddle','Rev')):group(key,loc,'Rack')
root=groups['W14']
root['Credit']=(ROOT/'CREDITS.md').read_text(encoding='utf-8')
root['Source scale applied']=CAL['scale']
root['Wheelbase m']=BASE
root['Vehicle']='W14 E PERFORMANCE | 44 | 2023'
bpy.data.texts.new('Credits').write(root['Credit'])
def chapter(k,mi,owner):
    if owner.startswith('Carrier'):return '10  •  Wheel assembly    /    '+owner[-2:]
    if owner.startswith('King'):return '05  •  Uprights and fences    /    '+owner[-2:]
    if owner.startswith(('Rev','Paddle','Rack')):return '14  •  Steering wheel and displays'
    if k in (95,97,98,99,102):return '06  •  Rear wing'
    if 175<=k<=177:return '04  •  Fixed front wing'
    if 75<=k<=86:return '05  •  Suspension'
    if mi in (2,24):return '02  •  Original decals and 44'
    if k in (7,100,101):return '12  •  Rain light clusters'
    if k==94:return '13  •  Thermal protection'
    if 19<=k<=49 or k in (162,172,173):return '03  •  Original cockpit'
    if mi in (47,5,6,33,34) or k in (164,166):return '08  •  Optics'
    return '01  •  VTX bodywork'
trees={};source_objects={};preserved=0
for nk,(label,owner,action,mi) in CAL['parts'].items():
    if action!='保留':continue
    k=int(nk)
    d,pos=original(k)
    tri,norm,uv=d['tri'],d['norm'],d['uv']
    if k in (1,2,3,6,18,51,62,68,87,95,98,99,107,158,164,166,173,176,179) or 75<=k<=86:
        trees[k]=BVHTree.FromPolygons(pos.tolist(),tri.tolist(),all_triangles=True)
    if owner.startswith('Carrier'):
        # 原封闭罩已有外倾，先投回轮轴局部空间，节点变换精确还原。
        angle=groups['Axle'+owner[-2:]].rotation_euler.y
        inv=np.asarray(Matrix.Rotation(angle,3,'Z'),dtype='d')
        center=np.array(CORNERS[owner[-2:]]['center'])
        pos=(pos-center)@inv.T+center
        norm=norm@inv.T
    section(chapter(k,mi,owner))
    pieces={owner:tri}
    if k==99:
        # 只提取完整连通体，不在翼型或贴花上切缝。
        region=d['index']
        pieces[owner]=tri[~np.isin(region,[fit['island'] for fit in CAL['stop_seats'].values()])]
        for seat,fit in CAL['stop_seats'].items():
            pieces[seat]=tri[region==fit['island']]
    for group_name,faces in pieces.items():
        if k==99:
            ids,local=np.unique(faces.flatten(),return_inverse=True)
            pts,ns,tex,f=pos[ids],norm[ids],uv[ids],local.reshape(-1,3)
        else:
            pts,ns,tex,f=pos,norm,uv,tri
        with attach(group_name):
            title=f'{k:03d} | {label}'
            if mi==47:title='Mirror '+('L' if k==165 else 'R')
            if group_name!=owner:title='099 | DRS 固定限位块 '+group_name[-1]
            obj=mesh(title,names[mi],pts,f.tolist(),tex.tolist())
            obj.data.normals_split_custom_set_from_vertices([convert(n) for n in ns])
            obj['source_index']=k;obj['source_material']=mi;obj['part']=label
            if group_name!=owner:obj['source_island']=CAL['stop_seats'][group_name]['island']
            if mi in weave:grain_layer(obj,pts,f,ns,mi)
            if group_name==owner:source_objects[k]=obj
    preserved+=len(tri)
assert preserved==CAL['retained']
print('VTX',len(source_objects),'primitives',preserved,'triangles',flush=True)
