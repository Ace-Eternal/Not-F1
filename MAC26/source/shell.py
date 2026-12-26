"""逐片导入原车，保留车漆、贴花、车号与轮圈。每个原始三角形都有归属。"""
import numpy as np
from collections import defaultdict
from mathutils.bvhtree import BVHTree
import csv
def shader(key):
    return next(n for n in mats[key].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def setp(key,**kw):
    bs=shader(key)
    for n,val in kw.items():bs.inputs[n.replace('_',' ')].default_value=val
def lacquer(key,strength,r,ior=1.49):
    setp(key,Coat_Weight=strength,Coat_Roughness=r,Coat_IOR=ior)
material('Black','13171c',.35,.34)
material('Forged','1f2026',.66,.262,coat=.35)
material('Bead','d2d4d5',.41,.264,coat=.67)
material('Ti oxide','b3a196',.84,.24)
material('Safety latch','dfef48',.41,.275,coat=.38)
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
material('Sapphire','10141a',.385,.218,coat=.697)
material('Vermilion','f20e2b',.22,.274,coat=.68)
material('Piping','c8d8ef',.493,.24)
material('Woven','ffffff',.21,.42,'Carbon',.275,'Carbon',.64)
material('Panel','1c1f27',.29,.39)
material('Tail gold','c19753',.87,.26)
setp('Slick',Specular_IOR_Level=.36)
setp('Sidewall',Specular_IOR_Level=.305)
setp('Visor',Base_Color=linear('123661'),Roughness=.057,Coat_Weight=.75,Coat_Roughness=.053)
setp('Glass',Roughness=.034,Metallic=1.)
for k in ['Nomex1','Microfibre','Glove1']:setp(k,Sheen_Weight=.17,Sheen_Roughness=.66)

info=json.loads((ROOT/'work/info.json').read_text(encoding='utf8'))
names={0:'Red lens',1:'Woven',2:'Woven',5:'Glass',6:'Woven',9:'Windscreen',10:'Glass',
       16:'Steel',17:'Black',18:'Woven',20:'Lens',21:'Lens',28:'T camera'}
material('Windscreen','8495ab',.18,.125,coat=.45)
setp('Windscreen',Alpha=.36)
material('T camera','e6f65a',.16,.26,coat=.57)
material('Telemetry','ffffff',.02,.38,'Telemetry',.09)
lcd=shader('Telemetry')
mats['Telemetry'].node_tree.links.new(lcd.inputs['Base Color'].links[0].from_socket,lcd.inputs['Emission Color'])
lcd.inputs['Emission Strength'].default_value=1.12
for badge in ('Roundel','Band','Cheek','Identity'):
    material(badge,'ffffff',.19,.267,badge,.57)
material('Electrostatic green','13775a',.54,.28,coat=.42)
material('Pearl white','d4d8de',.34,.23,coat=.51)
setp('Steel',Anisotropic=.27)
setp('Inconel',Anisotropic=.41)
setp('Woven',Specular_IOR_Level=.325)
for k,mi,mt,rough,coat,cr in [
 (3,2,.285,.273,.79,.105),(4,3,.176,.323,.54,.126),(7,6,.186,.32,.56,.125),
 (8,7,.537,.297,.21,.19),(11,10,.262,.412,.17,.19),(12,11,.357,.257,.625,.135),
 (19,18,.12,.373,.19,.26),(23,22,.088,.389,.25,.19),(27,26,.015,.67,.05,.22)]:
    key=info[str(mi)]['name'].split('.')[0]+'_%02d'%mi
    names[k]=key
    material(key,'ffffff',mt,rough,key,coat)
    lacquer(key,coat,cr)
    bs=shader(key);tree=mats[key].node_tree
    if mi in (3,22):
        tex=bs.inputs['Base Color'].links[0].from_node
        tree.links.new(tex.outputs['Alpha'],bs.inputs['Alpha'])
        mats[key].surface_render_method='DITHERED'
    if mi==26:
        tex=tree.nodes.new('ShaderNodeTexImage');tex.location=(-670,-120)
        tex.image=bpy.data.images.load(str(TEX/'normal26.png'));tex.image.colorspace_settings.name='Non-Color'
        detail=tree.nodes.new('ShaderNodeNormalMap');detail.location=(-220,-100);detail.inputs['Strength'].default_value=.76
        tree.links.new(tex.outputs[0],detail.inputs['Color']);tree.links.new(detail.outputs[0],bs.inputs['Normal'])
        setp(key,Sheen_Weight=.23)
section('00  •  Moving assemblies')
def wheel_section(t):return '10  •  Wheel assembly    /    '+t
def brake_cover(t):return '11b  •  Brake fairing    /    '+t
def lifted(p):return V((p[0],p[1]+LIFT,p[2]))
for sign in sides:
    tag=side(sign)
    for front in (True,False):
        t=('F' if front else 'R')+tag
        c=(sign*(FX if front else RX),RAD,FZ if front else RZ)
        group('King'+t,c,'MAC26')
        cant=group('Camber'+t,c,'King'+t)
        if front:cant.rotation_euler.y=-AXLES[t]['angle']
        group('Spin'+t,c,'Camber'+t)
        group('Fairing'+t,c,'King'+t)
    fp=lifted(CAL['fore']['pivot']);fp.x*=sign
    g=group('FrontFlap'+tag,fp,'Chassis')
    ax,ay,az=CAL['fore']['axis']
    g.rotation_mode='AXIS_ANGLE'
    g.rotation_axis_angle=(0,ax,-sign*az,sign*ay)
group('RearFlap',lifted(CAL['aft']['pivot']),'Chassis')
# 手臂求解使用座椅局部坐标。方向盘按 19 号握把中心和实际转向柱就位。
WC=V((0,.573,-.855))
STEERING=lifted((0,*CAL['grips']['R'][1:]))
SEAT=STEERING-WC
station=group('SeatFrame',(0,0,0),'Chassis')
station.location=convert(SEAT)
group('Rack',WC,'SeatFrame')
group('LCD',WC,'Rack')
def xy(x,y,d=0):return WC+V((x,y,d))
for sign in sides:
    group('Paddle'+side(sign),xy(sign*.0615,.026,-.041),'Rack')
group('AeroButton',lifted((.062138,.615817,-.509519))-SEAT,'Rack')
groups['MAC26']['Author']='Dave Love SketchFab / Not-F1 / Codex'
groups['MAC26']['Credit']=(ROOT/'CREDITS.md').read_text(encoding='utf8')
bpy.data.texts.new('Credits').write(groups['MAC26']['Credit'])
def classify(k,j,lo,hi,sub):
    x,y,z=lo;X,Y,Z=hi;tag=side(1 if X>-x else -1)
    t=('F' if z+Z<0 else 'R')+tag
    p='Chassis';sec='07  •  Mechanical fittings';name='Hardware'
    if k==0:return '12  •  Rain light clusters','Tail optic' if j<3 else 'Mirror repeater '+tag,p
    if k in (5,10):return '08  •  Optics','Mirror '+tag,p
    if k==9:return '08  •  Optics','Windscreen' if j==0 else 'Mirror cover '+tag,p
    if k==28:return '08  •  Optics','T camera',p
    if k==12:return wheel_section(t),'Open spokes '+t if j<4 else 'Pearl ring '+t,'Spin'+t
    if k==27 or k in (16,17):return '16  •  Cockpit and trim','Harness webbing' if k==27 else 'Belt fitting',p
    if k in (18,19,20,21,23):
        p='Rack'
        if (k,j) in [(19,28),(23,1)]:p='AeroButton'
        if k==19 and j in (0,1):name='Grip '+tag
        elif k==18:name='Wheel carbon plate'
        elif k==23:name='Switch legends'
        elif k in (20,21):name='Indicator bed'
        elif k==19 and j in (7,8):name='Lower clutch '+tag
        else:name='Multifunction controls'
        return '14  •  Steering wheel and displays',name,p
    if k==3:sec='01  •  Original paint';name='Asymmetric lacquer'
    if k in (4,7):sec='02  •  Factory decals';name='Race number 11' if k==7 else 'Sponsor film'
    if k in (1,2,6):sec='03  •  Exposed composite';name='Composite'
    if k==3 and j==0:return sec,'Monocoque • sidepods • nose',p
    if k==11:sec='16  •  Cockpit and trim';name='Interior and inserts'
    if k==2 or (k==1 and j==13):return '06  •  Rear wing','Fixed actuator fairing',p
    if k==8 and j==2:return '13  •  Thermal protection','Exhaust primary',p
    if k==1 and j==0 and not sub:return sec,'Floor • intake • nose • fixed planes',p
    if k==1 and j in (2,3,4,5):
        return brake_cover(t),'Carbon duct and drum '+t,'Fairing'+t
    if k==1 and j in (28,29,125,126,129,130,135,136,137,138,139,140,143,144,145,146):
        return '05  •  Suspension and uprights','Turning vane '+t,'King'+t
    if (k==1 and j in (32,33)) or (k==3 and j in (14,28)) or (k==4 and j in (8,15)) or (k==8 and j in (9,10,11,12,13,48,156,255,256,257,258,259,260,261,262,263,264,265,266,272,277)):
        return '06  •  Rear wing',('Aft sponsor film' if k==4 else 'Rear upper aerofoils'),'RearFlap'
    # 50/51 与 53/54 是前襟翼内外连接片的上半部。随翼面开合，底座留在车身。
    if (k==1 and sub) or (k==3 and j in (24,25)) or (k==8 and j in (14,15,38,39,50,51,53,54,63,68,246,247)):
        return '04  •  Front wing','Movable blade '+tag,'FrontFlap'+tag
    if z>1.79 and y>.53:
        return '06  •  Rear wing','Endplate film' if k==4 else 'Rear endplate and lower wing',p
    if Z< -1.975:
        return '04  •  Front wing','Fixed cascade '+tag,p
    if y<.60 and max(abs(x),abs(X))>.123 and ((z>1.08 and Z<2.10) or (z> -2 and Z< -1.02)):
        sec='05  •  Suspension and uprights';name='Wishbone '+t
    if k==8 and j>=69 and j<=245:name='Panel locator'
    return sec,name,p
trees={};audit={};assignments=[];front_parts=np.load(ROOT/'work/front.npy')
# 使用缓存中真实的材质索引。网格 01、02 指向同一材质，但后翼架固定。
def corner_tag(lo,hi):return ('F' if lo[2]+hi[2]<0 else 'R')+side(1 if hi[0]>-lo[0] else -1)
for k in range(29):
    d=np.load(ROOT/f'work/{k:02d}.npz')
    raw=d['pos'];pos=raw.copy();pos[:,1]+=LIFT
    normal,uv,tri,index=d['norm'],d['uv'],d['tri'],d['index']
    if k in (0,1,3,6,8,19):trees[k]=BVHTree.FromPolygons(pos.tolist(),tri.tolist(),all_triangles=True)
    jobs=defaultdict(list)
    for j in np.unique(index):
        ids=np.flatnonzero(index==j)
        for sub in ((0,-1,1) if k==1 and j==0 else (0,)):
            ii=ids[front_parts[ids]==sub] if k==1 else ids
            v=raw[tri[ii]].reshape(-1,3);lo=v.min(0);hi=v.max(0)
            t=corner_tag(lo,hi)
            mi=k if k<2 else k-1
            keep=k in names and not (k==12 and j>=8)
            if keep:
                chapter,name,owner=classify(k,int(j),lo,hi,sub)
                jobs[chapter,name,owner].extend(ii)
            elif k in (12,13,14,15):
                name={12:'中心锁和气门',13:'通风碳盘',14:'胎面',15:'胎侧'}[k]
                owner='Spin'+t
            elif k in (22,24,25):
                name='动态液晶仪表';owner='LCD'
            else:
                assert k==26
                name='转速灯';owner=f'Rev{int(j):02d}'
            actual=owner.replace('Spin','Carrier') if k in (12,14,15) else owner
            pivot=origins.get(owner,WC if k==26 else V((0,0,0))).copy()
            if owner in ('Rack','LCD','AeroButton') or k==26:pivot+=SEAT
            assignments.append([k,int(j),sub,mi,info[str(mi)]['name'],len(ii),*np.rint(np.r_[lo,hi]*1000).astype(int),name,actual,
                                *[round(v,7) for v in pivot],'保留' if keep else '重建'])
    for (chapter,name,owner),ids in jobs.items():
        section(chapter)
        with attach(owner):
            a,inv=np.unique(tri[ids].ravel(),return_inverse=True)
            verts=pos[a].astype(float);norm=normal[a].astype(float);tex=uv[a]
            f=inv.reshape(-1,3)
            if k==12:
                t=owner[-2:];measured=AXLES[t]
                transform=np.array(Matrix.Rotation(measured['angle'] if t[0]=='F' else 0,3,'Z'))
                verts=(raw[a]-measured['center'])@transform+np.array(origins[owner])
                norm=norm@transform
            if owner in ('Rack','AeroButton'):verts-=np.array(SEAT)
            obj=mesh(name,names[k],verts,f.tolist(),tex.tolist())
            obj['source_index']=k
            obj['source_material']=k if k<2 else k-1
            obj.data.normals_split_custom_set_from_vertices((norm[:,[0,2,1]]*[1,-1,1]).tolist())
            if k in (1,2,6,18):
                # 四片原碳板的 UV 全为零。沿面法线主轴投影成固定物理尺度的织纹。
                assert not np.any(tex)
                vals=verts[f];norms=np.abs(norm[f].mean(axis=1)).argmax(axis=1)
                mapped=np.empty((len(f),3,2),dtype='f')
                for axis,axes in enumerate(((2,1),(0,2),(0,1))):
                    mapped[norms==axis]=vals[norms==axis][:,:,axes]*8.22
                obj.data.uv_layers[0].uv.foreach_set('vector',mapped.ravel())
            audit[k]=audit.get(k,0)+len(ids)
print('Preserved source triangles by primitive:',audit,flush=True)
assert sum(row[5] for row in assignments)==259715
