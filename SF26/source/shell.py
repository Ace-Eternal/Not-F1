"""Original Ferrari skin, separate print carriers and named moving parts.
Y is up in all survey data. Convert *both* positions and split normals to Blender.
"""
import numpy as np
from collections import defaultdict
from mathutils.bvhtree import BVHTree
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
 ('Woven','ffffff',.18,.42,'Carbon',.245,'Carbon',.58),('Twill mist','ffffff',.09,.48,'Carbon',.145,'Carbon',.41),
 ('Resin','ffffff',.22,.343,'Carbon',.37,'Carbon',.62),('Liner','ffffff',.075,.56,'Carbon',.06,'Carbon',.38),
 ('Rose gold','d2a16b',.92,.24),('Bronze','86543e',.83,.32),('Fibre hood','19191d',.22,.29,None,.44),
 ('Yellow lacquer','ffcd03',.23,.203,None,.75),('Porcelain','f5f6f2',.15,.21,None,.65),
 ('Helmet print','ffffff',.22,.23,'VisorTape',.61),('Roundel','ffffff',.24,.219,'Roundel',.765),
 ('Identity','ffffff',.24,.26,'Identity',.51),('Telemetry','ffffff',.018,.316,'Telemetry',.17),
 ('Windscreen','8398a3',.08,.104,None,.38),('Steel braid','6f747a',.84,.331)]:
    material(*spec)
material('Red diode','ff1004',.04,.19,emit=3.17)
material('Green diode','1feb71',.07,.21,emit=2.11)
material('Shift lens','f6f5fa',.05,.22,emit=.24)
material('Amber pilot','ff7906',.05,.22,emit=2.3)
setp('Windscreen',Alpha=.172,IOR=1.52)
setp('Slick',Specular_IOR_Level=.345)
setp('Sidewall',Specular_IOR_Level=.327)
setp('Visor',Base_Color=linear('655868'),Roughness=.067,Coat_Weight=.86,Coat_Roughness=.041)
setp('Glass',Roughness=.033,Metallic=1.)
for k in ['Nomex1','Microfibre','Glove1']:setp(k,Sheen_Weight=.195,Sheen_Roughness=.64)
info=json.loads((ROOT/'work/info.json').read_text())
names={0:'Woven',7:'Steel',8:'Shadow',9:'Green diode',10:'Red lens',11:'Sapphire',12:'Gunmetal',13:'Lens',14:'Black',
       15:'Telemetry',16:'Shift lens',17:'Resin',24:'Twill mist',27:'Resin',28:'Liner',29:'Glass',32:'Windscreen'}
for i,metal,rough,coat,cr in [
 (1,.62,.324,.16,.212),(2,.19,.293,.74,.095),(5,.57,.304,.31,.169),
 (18,.34,.322,.358,.153),(19,.09,.348,.316,.163),(20,.182,.287,.748,.099),
 (21,.015,.732,.0,.20),(22,.514,.201,.827,.088),(23,.18,.295,.744,.098),(25,.49,.25,.59,.122),
 (26,.195,.447,.131,.26),(30,.18,.228,.59,.102),(31,.42,.17,.63,.097)]:
    key=info[str(i)]['name'].split('.')[0]+'_%02d'%i
    names[i]=key
    material(key,'ffffff',metal,rough,key,coat)
    lacquer(key,coat,cr)
    bs=shader(key);tree=mats[key].node_tree
    if i in (2,19,20,23):
        texture=bs.inputs['Base Color'].links[0].from_node
        tree.links.new(texture.outputs['Alpha'],bs.inputs['Alpha'])
        mats[key].surface_render_method='DITHERED'
        mats[key].use_transparency_overlap=False
lcd=shader('Telemetry')
mats['Telemetry'].node_tree.links.new(lcd.inputs['Base Color'].links[0].from_socket,lcd.inputs['Emission Color'])
lcd.inputs['Emission Strength'].default_value=1.14
section('00  •  Moving assemblies')
root=groups['SF26']
root['Author']='Dave Love SketchFab / 1996uno adaptation'
root['Credit']=(ROOT/'CREDITS.md').read_text()
bpy.data.texts.new('Attribution').write(root['Credit'])
for s in sides:
    for ft in (True,False):
        suf=('F' if ft else 'R')+side(s)
        c=(s*(FX if ft else RX),wheel_y(ft),FZ if ft else RZ)
        group('King'+suf,c,'SF26');group('Camber'+suf,c,'King'+suf)
        group('Spin'+suf,c,'Camber'+suf)
        group('Carrier'+suf,c,'Spin'+suf)
group('FrontFlap',(0,.181+LIFT,-2.249),'Chassis')
group('RearFlap',(0,.958+LIFT,2.574),'Chassis')
group('Rack',WC,'Chassis')
group('LCD',WC,'Rack')
for i in range(15):group('Rev%02d'%i,WC,'Rack')
for s in sides:group('Paddle'+side(s),WC+V((s*.065,.021,-.0375)),'Rack')
group('DRSButton',WC+V((.0636,.035,.028)),'Rack')
def classify(k,j,lo,hi,sheet):
    x,y,z=lo;X,Y,Z=hi;ax=max(-x,X);mn=min(abs(x),abs(X))
    tag=side(1 if X>-x else -1);suf=('F' if z+Z<0 else 'R')+tag
    body='Chassis';m=names.get(k,'Black')
    sec='07  •  Fittings';name='Panel insert'
    if k==22:
        sec='01  •  Original paint'
        name='Monocoque • sidepods • cover' if j==0 else 'Mirror support '+tag if 1<=j<=6 else 'Painted fairing'
    if k in (2,20,23):
        sec='02  •  Factory decals';name='Race number 44' if k==20 else 'Sponsor film'
    if k in (0,24,27,28):
        sec='03  •  Exposed composites';name='Laminate'
        if k==0:
            if j==0:name='Floor • tunnels • tail'
            if j==8:name='Nose • keel'
            if j in [22,24,53,54,67,68]:name='Outwash fence '+tag
            if j in [69,70,109,110]:name='Mirror base '+tag
        if k==27:
            name={0:'Survival cell',1:'Halo • titanium arch',2:'Halo fairing',3:'Lower sidepod L',4:'Lower sidepod R',7:'Heat shield'}.get(j,'Halo • trim')
        if k==28:name='Scuttle • glare shield'
    if k==1 and j==0:return '13  •  Thermal protection','Exhaust • header',body,m
    if k in (29,30,31,32) or (k==1 and j>=215):
        return '08  •  Optics',{29:'Mirror '+tag,30:'T-camera • fluoro',31:'Mirror • safety lamp '+tag,32:'Cockpit screen'}.get(k,'T-camera • optics'),body,m
    if k==25:return '12  •  Rain light clusters','Lamp • original substrate',body,m
    if k==21 or k==8 or (k==7 and j<17):
        return '16  •  Seat and harness','Sabelt • webbing' if k==21 else 'Harness • buckle',body,m
    if (k==7 and j==17) or 9<=k<=19 or (k==20 and j in [0,6]):
        sec='14  •  Controls';body='Rack'
        name={7:'Clutch hinge',9:'Energy bank',10:'Charge bar',11:'Discharge bar',12:'Paddle hardware',13:'Light diffuser',14:'Recess',
              15:'Dash • steering display',16:'Light source',17:'Ferrari • backplate',18:'Controls',19:'Screen print',20:'44 • rear badge'}[k]
        if k==15:body='LCD'
        if k==16 and j<15:body='Rev%02d'%j;name='Shift LED %02d'%j
        if k==16 and j>=15:m='Lens'
        if k==18 and j in [0,1]:name='Grip '+tag;m='Microfibre'
        if (k==18 and j==16) or (k==19 and j==12):body='DRSButton'
        return sec,name,body,m
    if k==26:
        sec='16  •  Seat and harness' if Z<.4 else '07  •  Fittings'
        name={0:'Radiators',1:'Gearbox and power unit',2:'Seat • inner shell',9:'Steering column',15:'Skid plank'}.get(j,'Equipment')
    if z>2.04 and Y>.42:
        sec='06  •  Rear wing'
        if k==0:name='Lower mainplane' if j==13 else 'Endplate '+tag
        if ((k==0 and j in (21,23)) or (k==24 and j in (1,2)) or (k==23 and j in (4,5,7,8,12,13))
            or (k==22 and j in [13,15,16,17,19,21,22,24,26,27,28,30])
            or (k==1 and j in [2,5,7,9,11,29,30,45,47,48,51,55,56,59,60])):
            body='RearFlap';name='Rear flap • '+('cover' if k==0 else name)
        if k==0 and j in (93,94,95,96):name='Outer seal '+tag
    if Z< -1.884:
        sec='04  •  Front wing'
        if k==0:name='Front • mainplane and endplates' if j==1 else 'Nose support or tip '+tag
        if (sheet>0 or (k==2 and j in [18,19,44,46]) or (k==0 and j in [63,64]) or (k==1 and j in [4,10,20,21,36,37,39,40,41,42,184,185,190,191])):
            body='FrontFlap';name='Front flap • '+(['link or print','lower airfoil','upper airfoil'][sheet])
    if k in (0,1) and y<.61 and ax>.12 and ((z>1.37 and Z<2.43) or (z>-1.96 and Z< -1.06)):
        sec='05  •  Suspension and ducts';name='Suspension '+suf
        if x*X>0 and ((z<0 and mn>.51) or (k==0 and j in [2,3,45,46])):
            body='King'+suf;name='Cooling and upright '+suf
    return sec,name,body,m
@lru_cache(None)
def original(k):
    return dict(np.load(ROOT/f'work/{k:02d}.npz'))
def world_source(k,j=None):
    d=original(k);pos=d['pos'].copy();pos[:,1]+=LIFT
    tri=d['tri'] if j is None else d['tri'][np.isin(d['index'],j)]
    return pos,tri
def vertices(k,j):
    p,t=world_source(k,j)
    return p[np.unique(t)]
def metric_weave(p,faces,uv,ids,k):
    """Use a single length multiplier for each continuous UV chart.
    Keep the source seams and tangents. Use metric projection only on collapsed sheets.
    """
    edges=p[faces[:,1:]]-p[faces[:,0:1]]
    world=np.linalg.norm(np.cross(edges[:,0],edges[:,1]),axis=1)
    t=uv[faces]
    areas=np.abs(np.linalg.det(t[:,1:]-t[:,0:1]))
    rate=np.sqrt(areas/np.maximum(1e-13,world))
    spacing={0:7.32,24:7.32,27:6.91,17:9.96,28:11.4}[k]
    for j in np.unique(ids):
        sel=ids==j;valid=sel&(rate>1)&(rate<800)&(world>1e-10)
        scale=spacing/(np.median(rate[valid]) if valid.any() else 1)
        vec=t[sel]*scale
        t[sel]=vec-np.floor(np.median(vec,axis=(0,1)))
        fallback=sel&((rate*scale<2.5)|(rate*scale>18)|(np.ptp(t,axis=1).max(1)>16))
        if fallback.any():
            normal=np.abs(np.cross(edges[:,0],edges[:,1])).argmax(1)
            for a in range(3):
                b=fallback&(normal==a)
                if b.any():t[b]=p[faces[b]][:,:,[v for v in range(3) if v!=a]]*spacing
    return t
vectors={}
def import_faces(k,ids,owner,name,m,pos=None,normal=None):
    d=original(k)
    if pos is None:pos=world_source(k)[0]
    if normal is None:normal=d['norm']
    a,inv=np.unique(d['tri'][ids].ravel(),return_inverse=True)
    verts=pos[a];norm=normal[a];tex=d['uv'][a];f=inv.reshape(-1,3)
    islands=d['index'][ids]
    with attach(owner):
        obj=mesh(name,m,verts,f.tolist(),tex.tolist())
    local=np.empty((len(verts),3),'f')
    obj.data.vertices.foreach_get('co',local.ravel())
    vectors[obj.name]=np.c_[local[:,0],local[:,2],-local[:,1],tex*[1,-1]+[0,1],norm]
    obj['source_index']=int(k)
    obj['components']=','.join('%03d'%i for i in np.unique(islands))
    # Preserve the original full-precision split vector independently of
    # Blender's custom-normal encoding at near-zero-area LED fillets.
    obj.data.attributes.new('source_vertex','INT','POINT').data.foreach_set('value',np.asarray(a,dtype='i'))
    obj.data.attributes.new('source_normal','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.ascontiguousarray(np.c_[norm[:,0],-norm[:,2],norm[:,1]],dtype='f').ravel())
    obj.data.normals_split_custom_set_from_vertices(np.c_[norm[:,0],-norm[:,2],norm[:,1]].tolist())
    for key,v in [('source_triangle',ids),('component',islands)]:
        obj.data.attributes.new(key,'INT','FACE').data.foreach_set('value',np.asarray(v,dtype=np.int32))
    layer=obj.data.uv_layers[0];layer.name='UVMap'
    if k in [0,17,24,27,28] or m=='Microfibre' or k==15:
        if k==15:uv=(verts[:,[0,1]]-verts[:,[0,1]].min(0))/np.ptp(verts[:,[0,1]],axis=0);t=(uv[f]-.5)*[1.037,1.0]+.5
        elif m=='Microfibre':t=(tex[f]-np.floor(np.median(tex,axis=0)))*3.67
        else:t=metric_weave(verts,f,tex,islands,k)
        layer.uv.foreach_set('vector',np.ascontiguousarray(t,dtype='f').ravel())
        source=obj.data.uv_layers.new(name='Source UV')
        source.uv.foreach_set('vector',np.ascontiguousarray(tex[f],dtype='f').ravel())
        obj.data.uv_layers.active_index=0;obj.data.uv_layers[0].active_render=True
    return obj
trees={};audit={};summary=[]
front=np.load(ROOT/'work/front.npy')
for k in sorted(set(names)-{5,9,10,11}):
    d=original(k);pos,tri=world_source(k)
    index=d['index']
    if k in (0,1,17,18,22,24,25,26,27,29,30,31):
        trees[k]=BVHTree.FromPolygons(pos.tolist(),tri.tolist(),all_triangles=True)
    if k==0:
        # Source has overlapping outer tip strips. Move the hidden inner lip of
        # each fixed seal back to its stop, keeping the outer edge unchanged.
        seal=np.unique(tri[np.isin(index,[93,94,95,96])]);xx=pos[seal,0]
        pos[seal,0]+=np.sign(xx)*.00382*np.clip((.584-np.abs(xx))/.0105,0,1)
    jobs=defaultdict(list)
    skip={0:[29,30,45,46,136,152,153,154,155],1:[1,3,6,8,12,13,23,24,34,58]}.get(k,[])
    chopped=0
    for j in np.unique(index):
        all_ids=np.flatnonzero(index==j)
        if k==1 and j==0:
            end=d['pos'][tri[all_ids]][:,:,2].max(1)>2.30
            chopped=int(sum(end));all_ids=all_ids[~end]
            summary.append([1,0,0,chopped,'Rebuilt','Hot end','Chassis','Titania'])
        if j in skip:
            summary.append([k,int(j),0,len(all_ids),'Rebuilt','Brake drum' if k==0 and j<50 else 'Actuator or seal','New assembly',''])
            continue
        for sheet in np.unique(front[all_ids]) if k==0 else (0,):
            ids=all_ids[front[all_ids]==sheet] if k==0 else all_ids
            v=d['pos'][tri[ids]].reshape(-1,3)
            dest=classify(k,j,v.min(0),v.max(0),int(sheet))
            jobs[dest].extend(ids)
            summary.append([k,int(j),int(sheet),len(ids),*dest])
    for (chapter,name,owner,mat),ids in jobs.items():
        section(chapter)
        obj=import_faces(k,ids,owner,name,mat,pos)
        audit[k]=audit.get(k,0)+len(ids)
    assert audit[k]==len(tri)-sum(np.isin(index,skip))-chopped
print('Original sheets',audit,flush=True)
