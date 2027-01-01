"""2026-12-26 · Codex。原生工程重开检查、毫米间隙、活动翼和车身印花的逐面抽样。"""
import os,sys,bpy,json,time
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

folder=Path(bpy.data.filepath).parent
reports=folder/'checks'
reports.mkdir(exist_ok=True)
root=bpy.data.objects['A526']
scene=bpy.context.scene
car=[o for o in root.children_recursive if o.type=='MESH']
api=bpy.context.view_layer

def flush():
    root.update_tag()
    api.update()
    return bpy.context.evaluated_depsgraph_get()
dg=flush()
def tree(o):
    obj=o.evaluated_get(dg)
    mesh=obj.data
    m=obj.matrix_world
    return BVHTree.FromPolygons([m@v.co for v in mesh.vertices],[p.vertices[:] for p in mesh.polygons])
info={}
info['file']=str(Path(bpy.data.filepath).name)
info['geometry']=len(car)
info['collections']=len(bpy.data.collections)
info['cameras']=len(bpy.data.cameras)
info['packed']=[im.name for im in bpy.data.images if im.source=='FILE' and im.packed_file]
info['external']=[im.name for im in bpy.data.images if im.source=='FILE' and not im.packed_file]
info['libraries']=[l.name for l in bpy.data.libraries]
assert not info['external']+info['libraries']
info['zeroMeshes']=[o.name for o in car if not (o.data.vertices and o.data.polygons)]
assert not info['zeroMeshes']
bad=[]
for x in [*bpy.data.objects]+[m.node_tree for m in bpy.data.materials if m.use_nodes]:
    if not x or not x.animation_data:continue
    for d in x.animation_data.drivers:
        if not d.driver.is_valid:bad.append((x.name,d.data_path))
info['badDrivers']=bad
assert not bad
def set_controls(pos):
    for k,v in pos.items():root[k]=float(v)
    flush()
controls={}
for probe in [-18,0,18]:
    u=(probe+18)/36
    set_controls({'Steer':probe,'Roll':probe*13,'Service':u,'Aero':u,'Upshift':u,
                 'Downshift':u,'Clutch':u,'Display':2*u,'Brake':u})
    props={}
    for name,index,field in [('KingFL',2,'rotation_euler'),('KingFR',2,'rotation_euler'),
         ('Rack',1,'rotation_euler'),('PaddleL',2,'rotation_euler'),('PaddleR',2,'rotation_euler'),
         ('ClutchL',2,'rotation_euler'),('ClutchR',2,'rotation_euler'),
         ('AeroButton',1,'location'),('CarrierFL',0,'location'),('CarrierRR',0,'location'),
         ('SpinFL',0,'rotation_euler'),('FrontL',0,'rotation_axis_angle'),
         ('FrontR',0,'rotation_axis_angle'),('RearFlap',0,'rotation_axis_angle'),
         ('RearRam',0,'rotation_axis_angle')]:
        props[name]=round(float(getattr(scene.objects[name].evaluated_get(dg),field)[index]),7)
    for m in ['Rain LED','Screen']:
        props[m]=float(bpy.data.materials[m].node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value)
    controls[probe]=props
info['extremes']=controls
print('DRIVES',controls[18])
assert abs(controls[18]['Rack'])>1 and abs(controls[0]['Rack'])<.001
assert abs(controls[18]['CarrierFL']+.69)<.0001
assert abs(controls[18]['PaddleL']-.145)<.0001
assert controls[18]['Rain LED']>controls[-18]['Rain LED']
assert controls[18]['FrontL'] <0<controls[18]['RearFlap']
set_controls({'Steer':0,'Roll':0,'Service':0,'Aero':0,'Upshift':0,'Downshift':0,
             'Clutch':0,'Brake':0,'Display':1})
# 固定叶面和活动叶面在 0 至 100% 行程中逐档检查三角形穿插，五金作为连接件单列。
aero=[o for o in car if o.users_collection[0].name.startswith(('06 ','07 '))]
base=[o for o in aero if o.parent.name=='Chassis' and o.name.startswith(('01  /','Swan  /  primary','Swan  /  endplate','Tip  /  cascade','Bridge  /  fixed','Twin strut','Actuator  /  full','End fence  /  moulding'))]
moving=[o for o in aero if o.parent.name.startswith(('Front','RearFlap')) and o.name.startswith(('02  /','03  /','Launch  /'))]
def bb(obj):
    ww=obj.evaluated_get(dg)
    a=np.array([ww.matrix_world@Vector(x) for x in ww.bound_box])
    return a.min(0),a.max(0)
bvh={o:tree(o) for o in base}
boxes={o:bb(o) for o in base}
contacts={}
model=json.loads((folder/'game/model.json').read_text(encoding='utf8'))
def conv(v):return Vector((v[0],-v[2],v[1]))
pin=conv(model['hinges']['RearRam']['pin'])
local_slide=pin-conv(model['hinges']['RearRam']['pivot'])
local_flap=pin-conv(model['hinges']['RearFlap']['pivot'])
pinerror=[]
for u in np.linspace(0.,1.,9):
    set_controls({'Aero':u})
    end1=scene.objects['RamRod'].evaluated_get(dg).matrix_world@local_slide
    end2=scene.objects['RearFlap'].evaluated_get(dg).matrix_world@local_flap
    pinerror.append(float((end1-end2).length*1000))
    overlap=[]
    for o in moving:
        l,h=bb(o)
        candidates=[s for s,(lo,hi) in boxes.items() if (lo<=h).all() and (l<=hi).all()]
        if not candidates:continue
        mov=tree(o)
        for s in candidates:
            count=len(mov.overlap(bvh[s]))
            if count:overlap.append((o.name,s.name,count))
    contacts[round(float(u),4)]=overlap
info['foilContacts']=contacts
info['hydraulicPinErrorMm']=pinerror
print('RAM worst end error mm',max(pinerror))
print('AERO',len(moving),len(base),[len(x) for x in contacts.values()],'pairs at 100%',contacts[1.][:6])
set_controls({'Aero':0})
stack=[]
for first,second in [('Launch  /  upper flap','Launch  /  middle flap'),
                    ('03  /  Flap L','02  /  Flap L'),('03  /  Flap R','02  /  Flap R')]:
    a={o:tree(o) for o in moving if o.name.startswith(first)}
    b={o:tree(o) for o in moving if o.name.startswith(second)}
    assert len(a) and len(b)
    for ob,b1 in a.items():
        for ref,b2 in b.items():
            events=b1.overlap(b2)
            if events:stack.append((ob.name,ref.name,len(events)))
info['adjacentFlaps']=stack
print('STACK',stack[:5])
# 使用三角形中心和图集实际透明度，不把透明外框计为字迹。
palette=bpy.data.materials['Transfer'].node_tree.nodes
atlas=next(n.image for n in palette if n.type=='TEX_IMAGE' and n.image.name.startswith('Transfers'))
pix=np.empty(atlas.size[0]*atlas.size[1]*4,dtype=np.float32)
atlas.pixels.foreach_get(pix)
alpha=pix[3::4].reshape(atlas.size[1],atlas.size[0]).copy()
del pix
def anchor(o):
    name=o.name
    return o.users_collection[0].name.startswith(('01 ','02 ','03 ','04 ','05 ','06 ','07 ','08 ','09 ','09B ','12 ','14 ')) and not name.startswith(('Ink','Windscreen','Upper flap  /  bridge'))
def decals():
    inks=[o for o in car if o.data.materials and o.data.materials[0].name=='Transfer' and o.name.startswith('Ink') and 'Steering' not in o.users_collection[0].name and not o.users_collection[0].name.startswith(('10 ','11 ','15 '))]
    bs=[o for o in car if anchor(o)]
    holders={o:bb(o) for o in bs}
    cache={}
    measurements={}
    for o in inks:
        m=o.data
        uv=m.uv_layers.active
        l,h=bb(o)
        near=[s for s,(lo,hi) in holders.items() if s!=o and (lo<=h+.008).all() and (l<=hi+.008).all()]
        for s in near:
            if s not in cache:cache[s]=tree(s)
        samples=[];off=0;under=0;hosts=Counter()
        for fi in range(0,len(m.polygons),max(1,len(m.polygons)//545)):
            f=m.polygons[fi]
            u,v=np.array([uv.uv[i].vector for i in f.loop_indices]).mean(0)
            if alpha[int((v%1)*len(alpha)),int((u%1)*alpha.shape[1])]<.4:continue
            pt=o.matrix_world@f.center
            n=o.matrix_world.to_3x3()@f.normal
            distances=[]
            for s in near:
                hit,no,idx,d=cache[s].find_nearest(pt,.01)
                if hit is not None:distances.append((d,s.name,(pt-hit).dot(n)))
            if not distances:off+=1;continue
            d,name,sgn=min(distances)
            samples.append(d*1000)
            hosts[name]+=1
            if sgn<-.000025:under+=1
        if samples:
            values=np.round(np.percentile(samples,[.5,50,99.5]),3).tolist()
            measurements[o.name]=[len(samples),off,under,*values,hosts.most_common(2)]
        else:measurements[o.name]=[0,off,0,0,0,0,[]]
    return measurements
if not os.getenv('SKIP_INK'):
    info['decals']=decals()
    print('DECALS',len(info['decals']))
    for name,r in info['decals'].items():
        if r[1] or r[2]>.08*r[0] or r[5]>3.5:print(name,r[:6],r[6][:1])
(reports/'blender.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf8')
assert all(not c for c in contacts.values()) and not stack
assert max(pinerror)<.001
print('BLEND OK',len(car),len(info['packed']))
