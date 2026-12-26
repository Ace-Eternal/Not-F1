"""Retain exactly the donor shell's material boundaries, positions and UV artwork.
Work in ISO-sized metres: x lateral, y height, z toward tail. Road at y=0.
"""
import numpy as np
from collections import defaultdict
from mathutils.bvhtree import BVHTree
LIFT=.032
def shader(key):
    return next(n for n in mats[key].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def setp(key,**kw):
    bs=shader(key)
    for n,val in kw.items():bs.inputs[n.replace('_',' ')].default_value=val
def lacquer(key,strength,r,ior=1.49):
    setp(key,Coat_Weight=strength,Coat_Roughness=r,Coat_IOR=ior)
material('Black','13171c',.35,.34)
material('Forged','1f2026',.66,.262,coat=.35)
material('Bead','182960',.41,.264,coat=.67)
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
setp('Visor',Base_Color=linear('26305a'),Roughness=.057,Coat_Weight=.75,Coat_Roughness=.053)
setp('Glass',Roughness=.034,Metallic=1.)
for k in ['Nomex1','Microfibre','Glove1']:setp(k,Sheen_Weight=.17,Sheen_Roughness=.66)
info=json.loads((ROOT/'work/info.json').read_text())
names={0:'Woven',3:'Woven',4:'Woven',16:'Glass',25:'Glass'}
for i,mi,metal,rough,coat,cr in [
 (1,1,.55,.295,.195,.21),(2,3,.35,.395,.19,.18),(5,6,.417,.252,.875,.088),
 (15,7,.27,.305,.743,.093),(17,10,.148,.329,.67,.103),(20,16,.14,.34,.54,.122)]:
    key=info[str(mi)]['name'].split('.')[0]+'_%02d'%mi
    names[i]=key
    material(key,'ffffff',metal,rough,key,coat)
    lacquer(key,coat,cr)
    bs=shader(key);tree=mats[key].node_tree
    if i in (15,17):
        tex=bs.inputs['Base Color'].links[0].from_node
        tree.links.new(tex.outputs['Alpha'],bs.inputs['Alpha'])
        mats[key].surface_render_method='DITHERED'
# The decal layer retains its own carrier film. A small roughness difference
# separates the screen print from the gloss of the navy paint at grazing angles.
section('00  •  Moving assemblies')
for s in sides:
    for ft in (True,False):
        suf=('F' if ft else 'R')+side(s)
        c=(s*(FX if ft else RX),RAD,FZ if ft else RZ)
        group('King'+suf,c,'RB22');group('Spin'+suf,c,'King'+suf)
    group('FrontFlap'+side(s),(s*.31,.234+LIFT,-2.529),'Chassis')
group('RearFlap',(0,.818+LIFT,2.179),'Chassis')
groups['RB22']['Author']='Dave Love SketchFab / 1996uno adaptation'
groups['RB22']['Credit']=(ROOT/'CREDITS.md').read_text()
bpy.data.texts.new('Credits').write(groups['RB22']['Credit'])
def classify(k,j,lo,hi):
    x,y,z=lo;X,Y,Z=hi;ax=max(-x,X);inn=min(abs(x),abs(X));mean=(Z+z)/2
    tag=side(1 if X>-x else -1);suf=('F' if mean<0 else 'R')+tag
    p='Chassis';sec='07  •  Mechanical fittings';name='Fastening'
    if k==5:sec='01  •  Original paint';name='RB22 / fairing'
    if k in (15,17):sec='02  •  Factory decals';name='Race number 03' if k==15 else 'Sponsor film'
    if k in (0,3,4):sec='03  •  Exposed composite';name='Composite'
    if k in (16,25):return '08  •  Optics','Mirror '+tag,p
    if k==20:return '08  •  Optics','T camera',p
    if k==2:sec='07  •  Mechanical fittings';name='Cockpit and inserts'
    if k==5 and j==0:return sec,'Monocoque • sidepods • engine cover',p
    if k==4 and j==0:return sec,'Diffuser • underfloor',p
    if z>1.79 and y>.68:
        sec='06  •  Rear wing';name='Endplate or mainplane'
        if (k==4 and j in (17,30)) or (k==5 and j in (2,3,22)) or (k==17 and j in (11,13,14,23)) or (k==1 and z>2.16 and ax<.54 and y>.835):
            p='RearFlap';name='Rear upper aerofoils'
    if Z< -2.01:
        sec='04  •  Front wing';name='Mainplane or cascade '+tag
        if (k==4 and j in (22,23)) or (k==5 and j in (13,14,18,19,26,27)) or (k==17 and j in (15,16)) or (k==1 and ax<.563 and z> -2.518 and y>.199 and Y>.24 and inn>.18):
            p='FrontFlap'+tag;name='Movable aerofoil '+tag
    if y<.6 and ax>.12 and ((z>1.10 and Z<2.07) or (z> -2.05 and Z< -1.1)):
        sec='05  •  Suspension and uprights';name='Wishbone '+suf
        if inn>.476 and x*X>0 and ax<.86 and (mean<-1.39 or mean>1.39):
            p='King'+suf;name='Cooling and upright '+suf
    if k==4 and j in (3,4):p="King"+suf
    if k==0 and j in (15,16):p='King'+suf
    if k==1 and j==1:name='Hot end'
    return sec,name,p
trees={}
audit={}
for k in names:
    d=np.load(ROOT/f'work/{k:02d}.npz')
    pos=d['pos'].copy();pos[:,1]+=LIFT
    normal,uv,tri,index=d['norm'],d['uv'],d['tri'],d['index']
    if k in (0,3,4,5,1):trees[k]=BVHTree.FromPolygons(pos.tolist(),tri.tolist(),all_triangles=True)
    jobs=defaultdict(list)
    for j in np.unique(index):
        ids=np.flatnonzero(index==j)
        v=pos[tri[ids]].reshape(-1,3)
        lo=v.min(0);hi=v.max(0);lo[1]-=LIFT;hi[1]-=LIFT
        jobs[classify(k,j,lo,hi)].extend(ids)
    for (chapter,name,owner),ids in jobs.items():
        section(chapter)
        with attach(owner):
            a,inv=np.unique(tri[ids].ravel(),return_inverse=True)
            verts=pos[a];norm=normal[a];tex=uv[a]
            f=inv.reshape(-1,3)
            # Tangent-aligned replacement twill with metric sampling rather than
            # the source's unbounded repeats (millions on some wishbones).
            if k in (0,3,4):
                tex*=.125 if k!=3 else .0011
                tex-=np.floor(np.median(tex,0))
            obj=mesh(name,names[k],verts,f.tolist(),tex.tolist())
            obj['source_index']=k
            obj.data.normals_split_custom_set_from_vertices(norm.tolist())
            if k in (0,3,4):
                vals=np.array(tex[f]);bad=(np.abs(vals).max((1,2))>90)|(np.ptp(vals,axis=1).max(1)>4.5)
                if bad.any():
                    for ax in range(3):
                        ii=bad&(np.abs(norm[f[:,0]]).argmax(1)==ax)
                        if ii.any():vals[ii]=verts[f[ii]][:,:,[v for v in range(3) if v!=ax]]*8.2
                    obj.data.uv_layers[0].uv.foreach_set('vector',vals.astype('f').ravel())
            audit[k]=audit.get(k,0)+len(ids)
    assert audit[k]==len(tri)
print('Preserved source triangles by primitive:',audit)
material('Telemetry','ffffff',.02,.38,'Telemetry',.09)
lcd=shader('Telemetry')
mats['Telemetry'].node_tree.links.new(lcd.inputs['Base Color'].links[0].from_socket,lcd.inputs['Emission Color'])
lcd.inputs['Emission Strength'].default_value=1.22
material('Identity','ffffff',.28,.275,'Identity',.45)
material('Roundel','ffffff',.242,.224,'Roundel',.82)
