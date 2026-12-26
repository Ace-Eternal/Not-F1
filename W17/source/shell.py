import numpy as np
from collections import defaultdict
from mathutils.bvhtree import BVHTree
LIFT=MODEL['lift']
def shader(key):
    return next(n for n in mats[key].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def setp(key,**kw):
    bs=shader(key)
    for n,val in kw.items():bs.inputs[n.replace('_',' ')].default_value=val
def lacquer(key,strength,r,ior=1.49):
    setp(key,Coat_Weight=strength,Coat_Roughness=r,Coat_IOR=ior)
material('Black','13171c',.35,.34)
material('Forged','1f2026',.66,.262,coat=.35)
material('Bead','17242b',.41,.264,coat=.67)
material('Ti oxide','b3a196',.84,.24)
material('Safety latch','f3f227',.41,.275,coat=.38)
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
setp('Visor',Base_Color=linear('24689e'),Roughness=.084,Coat_Weight=.75,Coat_Roughness=.053)
setp('Glass',Roughness=.034,Metallic=1.)
for k in ['Nomex1','Microfibre','Glove1']:setp(k,Sheen_Weight=.17,Sheen_Roughness=.66)
info=json.loads((ROOT/'work/info.json').read_text())
material('Telemetry','ffffff',.02,.38,'Telemetry',.09)
lcd=shader('Telemetry')
mats['Telemetry'].node_tree.links.new(lcd.inputs['Base Color'].links[0].from_socket,lcd.inputs['Emission Color'])
lcd.inputs['Emission Strength'].default_value=1.22

material('Roundel','ffffff',.242,.224,'Roundel',.82)

import csv
material('Checkered','191c21',.49,.31)
material('Pearl','b6e1ed',.62,.221,coat=.66)
material('Cyan','71cffa',.38,.226,coat=.64)
material('Soft black','151b21',.08,.72)
material('Mint','05dcba',.24,.32,emit=1.5)
names={2:'Woven',4:'Carbon',18:'Woven',21:'Carbon',22:'Lens',23:'Satin',25:'Ruby',26:'Mint',27:'White'}
for key in ('Mirror L','Mirror R'):
    material(key,'d5e3e9',1,.031,coat=.23)
names.update({7:'Mirror L',10:'Mirror R'})
for i,metal,rough,coat,cr in [
 (0,.32,.335,.18,.18),(1,.12,.32,.56,.134),(3,.52,.305,.27,.18),(5,.21,.285,.52,.166),
 (6,.19,.308,.66,.11),(8,.54,.322,.68,.125),(9,.45,.28,.72,.109),
 (11,.64,.285,.37,.157),(15,.87,.18,.32,.11),(16,.015,.76,.03,.35),
 (17,.235,.294,.61,.16),(19,.097,.454,.09,.29),(20,.14,.362,.41,.162)]:
    key=info[str(i)]['name'].split('.')[0]+'_%02d'%i
    names[i]=key
    material(key,'ffffff',metal,rough,key,coat)
    lacquer(key,coat,cr)
    if i in (1,6,20):
        bs=shader(key)
        tree=mats[key].node_tree
        tex=bs.inputs['Base Color'].links[0].from_node
        tree.links.new(tex.outputs['Alpha'],bs.inputs['Alpha'])
        mats[key].surface_render_method='DITHERED'
setp(names[16],Sheen_Weight=.23)
section('00  •  Moving assemblies')
for s in sides:
    for ft in (True,False):
        suf=('F' if ft else 'R')+side(s)
        center=(s*(FX if ft else RX),RAD,FZ if ft else RZ)
        group('King'+suf,center,'W17')
        tilt=group('Incline'+suf,center,'King'+suf)
        tilt.rotation_euler.y=-s*CAMBER if ft else 0
        group('Spin'+suf,center,'Incline'+suf)
        group('Carrier'+suf,center,'Spin'+suf)
group('AeroLink',(0,.974,2.152),'Chassis')
for key,hinge in MODEL['hinges'].items():
    group(key,hinge['center'],'Chassis')
# 原网格中的柱管穿过仪表正面，整体退至快拆盘背面。保留可逆变换。
group('Column',(0,0,0),'Chassis').location=convert((0,-.042,-.145))
WC=V(MODEL['rack'])
group('Rack',WC,'Chassis')
group('LCD',WC,'Rack')
for s in sides:
    group('Paddle'+side(s),(s*.06885,.619,-.61629),'Rack')
for j in range(15):group(f'Rev{j:02}',WC,'Rack')
groups['W17']['Author']='Dave Love SketchFab / Not-F1 / 63'
groups['W17']['Credit']=(ROOT/'CREDITS.md').read_text(encoding='utf-8')
bpy.data.texts.new('Credits').write(groups['W17']['Credit'])
trees={}
audit={}
ownership=defaultdict(list)
with open(ROOT/'work/ownership.csv',encoding='utf-8') as inp:
    for row in csv.reader(inp):ownership[int(row[0])].append(row)

def chapter(k,owner,label):
    if owner.startswith('Carrier'):return '10  •  Wheel assembly    /    '+owner[-2:]
    if label.startswith('Brake shroud'):return '11B  •  Brake shields    /    '+owner[-2:]
    if k>=19:return '14  •  Steering wheel and displays'
    if k in (15,16,18):return '16  •  Cockpit and trim'
    if k in (7,10,17):return '08  •  Optics'
    if k==5:return '12  •  Rain light clusters'
    if k in (1,6):return '02  •  Factory decals'
    if label.startswith('Front'):return '04  •  Front wing'
    if label.startswith('Rear'):return '06  •  Rear wing'
    if label.startswith('Suspension'):return '05  •  Suspension and uprights'
    if k in (8,9):return '01  •  Original paint'
    if k in (2,4):return '03  •  Exposed composite'
    return '07  •  Mechanical fittings'

def laminate(obj,v,f,uv):
    # 车身裸碳原文件没有展开坐标。按三角形主平面建立实际尺度的织纹，并单独存档原坐标。
    raw=obj.data.uv_layers.new(name='Archive UV')
    raw.uv.foreach_set('vector',np.ascontiguousarray(uv[f],dtype='f').ravel())
    obj.data.uv_layers.active_index=0
    q=v[f]
    axis=np.abs(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])).argmax(1)
    tex=np.empty_like(uv[f])
    for i,dim in enumerate(((2,1),(0,2),(0,1))):
        mask=axis==i
        tex[mask]=q[mask][:,:,dim]*7.6
    obj.data.uv_layers[0].uv.foreach_set('vector',np.ascontiguousarray(tex,dtype='f').ravel())

for k in names:
    d=np.load(ROOT/f'work/{k:02d}.npz')
    pos=d['pos'].astype(float)
    pos[:,1]+=LIFT
    normal,uv,tri,index=d['norm'],d['uv'],d['tri'],d['index']
    if k in (0,1,2,3,4,5,8,9,19,21):trees[k]=BVHTree.FromPolygons(pos.tolist(),tri.tolist(),all_triangles=True)
    jobs=defaultdict(list)
    for _,j,material_name,count,owner,label in ownership[k]:
        if label.startswith('Rebuilt'):continue
        ids=np.flatnonzero(index==int(j))
        assert len(ids)==int(count)
        jobs[(owner,label)].extend(ids)
    for (owner,label),ids in jobs.items():
        section(chapter(k,owner,label))
        with attach(owner):
            a,inv=np.unique(tri[ids].ravel(),return_inverse=True)
            verts=pos[a];norm=normal[a].astype(float);tex=uv[a]
            f=inv.reshape(-1,3)
            if owner.startswith('Carrier'):
                # 轮圈先逆变换至零外倾，父轴负责倾角。保留源几何的左右微小差别。
                rim=MODEL['rims'][owner[-2:]]
                rot=np.array(Matrix.Rotation(-rim['angle'],3,'Z'))
                verts=(verts-rim['center']-[0,LIFT,0])@rot.T+np.array(origins[owner])
                norm=norm@rot.T
            # 仅两个原始碳件含完全相同索引的重复面。展开共享索引，防止 Blender 自动合并。
            if k in (2,4):
                _,unique=np.unique(np.sort(f,axis=1),axis=0,return_index=True)
                duplicate=np.setdiff1d(np.arange(len(f)),unique)
                if len(duplicate):
                    extra=f[duplicate].ravel()
                    f[duplicate]=np.arange(len(verts),len(verts)+len(extra)).reshape(-1,3)
                    verts=np.vstack((verts,verts[extra]))
                    norm=np.vstack((norm,norm[extra]))
                    tex=np.vstack((tex,tex[extra]))
            obj=mesh(label,names[k],verts,f.tolist(),tex.tolist())
            obj['source_index']=k
            if k in (2,4,18,21):laminate(obj,verts,f,tex)
            obj.data.normals_split_custom_set_from_vertices((norm[:,[0,2,1]]*[1,-1,1]).tolist())
            audit[k]=audit.get(k,0)+len(ids)
    assert audit[k]==len(tri) or k==11
print('W17 / source',audit,flush=True)
