import bpy as b,numpy as np,math
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from collections import Counter
o=b.context.scene.objects;r=o['SF26']
def pose(**kwargs):
 for key,value in kwargs.items():r[key]=float(value)
 r.update_tag();b.context.view_layer.update()
def select(*groups):
 return [item for g in groups for item in o[g].children if item.type=='MESH']
def tree(obs):
 verts=[];faces=[];names=[];dep=b.context.evaluated_depsgraph_get()
 t=0
 for item in obs:
    obj=item.evaluated_get(dep)
    m=obj.data
    xyz=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',xyz.ravel())
    mat=np.array(obj.matrix_world)
    tri=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',tri.ravel())
    verts.append(xyz@mat[:3,:3].T+mat[:3,3])
    faces.append(tri+t);t+=len(xyz)
    names.extend([item.name+':'+str(item.get('source_index','-'))]*len(tri))
 return BVHTree.FromPolygons(np.vstack(verts).tolist(),np.vstack(faces).tolist(),all_triangles=True),names
def hit(o1,o2):
 a,n=o1;c,m=o2
 return Counter((n[j],m[k]) for j,k in a.overlap(c))
from pathlib import Path
import json,itertools
from math import sin,cos,radians
base=Path(__file__).resolve().parents[1]
prefix=('Steer','Roll','Aero','Brake','Throttle','Upshift','Downshift','Service')
assert all(name in r for name in prefix)
def reset():pose(**dict.fromkeys(prefix,0))
def gap(item,collider,condition=None):
    item=item.evaluated_get(b.context.evaluated_depsgraph_get())
    world=item.matrix_world
    return min(collider[0].find_nearest(world@v.co)[3] for v in item.data.vertices if condition is None or condition(v.co))
def mm(d):return round(float(d)*1000.,6)
def origin(k):return o[k].matrix_world.translation
def vec(p):return V((p[0],-p[2],p[1]))
stage=b.context.scene
reset()
images=[i for i in b.data.images if i.type=='IMAGE' and i.source=='FILE' and i.users]
assert all(i.packed_file for i in images)
tracking=dict(version=b.app.version_string,controllers=list(prefix),active=r.name,images={i.name:[*i.size,i.colorspace_settings.name] for i in images},
              render_engine=stage.render.engine,cameras=[i.data.name for i in o if i.type=='CAMERA'],
              packed=len(images),meshes=sum(i.type=='MESH' and i.parent is not None for i in o))
assert stage.camera.name=='Hero' and b.context.view_layer.objects.active==r
for i in images:
    if i.name.endswith(('_R.png','_N.png','_MR.png')):assert i.colorspace_settings.name=='Non-Color'
for k in ('sf25_decals2_02','sf25_paints_22','sf25_decals_23'):
    assert tracking['images'][k+'.png']==[4096,4096,'sRGB']
controls=json.loads((base/'work/actuators.json').read_text())
reports={};overlaps={}
def require_clear(section,step,g1,g2):
    paths=hit(g1,g2)
    if paths:
        for key,count in paths.items():
            overlaps.setdefault(section+' / '+' + '.join(key),[]).append([float(step),int(count)])
def save():
    (base/'checks/blend.json').write_text(json.dumps(tracking,indent=1,ensure_ascii=False))
    (base/'checks/clearance.json').write_text(json.dumps(dict(method='Blender evaluated triangle BVH; neutral source frame. Units mm unless specified.',tests=reports,unexpected_overlaps=overlaps),indent=1,ensure_ascii=False))
print('Native',tracking['meshes'],tracking['packed'],flush=True)
# Trace all load-bearing foil surfaces and their backing sheets against the
# stationary mainplanes, hard endplates, fixed seals and the nose supports.
stationary=tree([v for v in select('Chassis') if v.get('source_index') in [0,22,24]])
flapreport=[]
for j in range(81):
    step=j/80;pose(Aero=step)
    errors=[];strokes=[]
    for row in controls['links']:
        flap=o[row['key']]
        target=flap.matrix_world@(vec(row['tip'])-flap.location)
        pin=origin(row['slide'])
        errors.append(mm((target-pin).length))
        d=(origin(row['rail'])-pin).length
        d0=(vec(row['base'])-vec(row['tip'])).length
        strokes.append(d/d0)
        assert .693<d/d0<1.34
    assert max(errors)<.002,(step,errors)
    for name in ['FrontFlap','RearFlap']:
        moving=tree([v for v in select(name) if v.get('source_index') in [0,24]])
        require_clear(name,step,moving,stationary)
    flapreport.append([step,round(math.degrees(o['FrontFlap'].rotation_euler.x),6),round(math.degrees(o['RearFlap'].rotation_euler.x),6),max(errors),round(max(strokes),6)])
reports['aero']=dict(columns=['command','front_deg','rear_deg','max_pin_error_mm','max_stroke_ratio'],samples=flapreport)
print('Aero OK',flapreport[-1],len(overlaps),flush=True)
reset();save()
# Sweep the actual arm shapes, not their undeformed cage. The rotating quick
# release and column form a coaxial joint; they are not a clearance pair.
cell=tree([v for v in select('Chassis') if v.get('source_index') in [0,22,26,27,28,32] and not v.name.startswith('Steering column')])
head=tree(select('Helmet'));legs=tree(select('Footwell'))
require_clear('Helmet and Halo',0,head,cell)
require_clear('Footwell',0,legs,cell)
def lowest(tag):
    p=origin('King'+tag)
    bottom=99.
    for item in select('Carrier'+tag):
        if not item.name.startswith(('P Zero','Tyre')):continue
        v=np.empty((len(item.data.vertices),3),'f');item.data.vertices.foreach_get('co',v.ravel())
        z=np.asarray(item.matrix_world)[2]
        bottom=min(bottom,(v@z[:3]+z[3]).min())
    return mm(bottom)
steering=[]
for n in range(-36,37):
    angle=n/2
    pose(Steer=angle,Roll=0)
    minY=[lowest('F'+tag) for tag in 'LR']
    for tag in 'LR':
        wh=tree([m for m in select('CarrierF'+tag) if m.name.startswith(('Tyre','P Zero','Forging','Ferrari','Rim','Mould','Valve'))])
        require_clear('Front tyre and rim',angle,wh,stationary)
        assert (origin('Rack')-origin('Hand'+tag)).length<.000001
        assert abs(o['Rack'].rotation_euler.y-1.4*math.atan(6.57*math.radians(angle)))<.000001
    armsTree=tree(select('SleeveL','SleeveR'))
    handsTree=tree(select('HandL','HandR'))
    wheel=tree(select('Rack','LCD','PaddleL','PaddleR','DRSButton'))
    for label,moving in [('Arms',armsTree),('Gloves',handsTree),('Control wheel',wheel)]:
        for title,t in [('tub',cell),('helmet',head),('legs',legs)]:
            require_clear(label+' vs '+title,angle,moving,t)
    assert max(map(abs,minY))<.003,minY
    steering.append([angle,*[round(math.degrees(o['KingF'+t].rotation_euler.z),6) for t in 'LR'],
          round(math.degrees(o['Rack'].rotation_euler.y),6),*minY])
    if n%12==0:print('Steering',angle,len(overlaps),flush=True)
reports['steering']=dict(columns=['input_deg','left_deg','right_deg','rack_deg','left_lowest_mm','right_lowest_mm'],samples=steering)
reset();save()
# Simultaneous left and right shifts exercise both rigs. All separate blade,
# dash, thumb switch, grip, pedal and ankle controls remain independently driven.
gripFixed={tag:tree([o['Grip '+tag]]) for tag in 'LR'}
digits=[]
for j in range(21):
    v=j*.05;pose(Aero=v,Upshift=v,Downshift=v,Brake=v,Throttle=v)
    for tag in 'LR':
        h=select('Hand'+tag)[0]
        sole=next(q for q in select('Ankle'+tag) if 'grip sole' in q.name)
        hand=tree([h]);lever=tree([o['Gear paddle '+tag]])
        baseShoe=tree(select('Ankle'+tag));pedal=tree(select('Pedal'+tag))
        button=tree(select('DRSButton'))
        require_clear('Hand '+tag,v,hand,tree(select('Rack','Paddle'+tag,'DRSButton')))
        require_clear('Boot '+tag,v,baseShoe,cell)
        require_clear('Sole '+tag,v,baseShoe,pedal)
        require_clear('Pedal '+tag,v,pedal,cell)
        assert abs(o['Paddle'+tag].rotation_euler.z)>.0001 or j==0
        assert abs(o['Ankle'+tag].rotation_euler.x)>.0001 or j==0
        assert abs(o['Pedal'+tag].rotation_euler.x)>.0001 or j==0
        if j%5==0:
            leverDistance=gap(h,lever,lambda p:p.y>.02 and p.z>.001)
            buttonDistance=gap(h,button,lambda p:p.x<.096 and p.z>0) if tag=='R' else None
            digits.append([v,tag,mm(gap(h,gripFixed[tag])),mm(leverDistance),mm(gap(sole,pedal)),None if buttonDistance is None else mm(buttonDistance)])
reports['controls']=dict(sweep=21,columns=['command','side','glove_grip_min_mm','index_paddle_min_mm','shoe_pedal_min_mm','thumb_switch_min_mm'],sample_gaps=digits)
reset()
pose(Upshift=1,Throttle=1)
for pair,axis in [('Paddle','z'),('Ankle','x'),('Pedal','x')]:
    assert getattr(o[pair+'R'].rotation_euler,axis)!=0 and getattr(o[pair+'L'].rotation_euler,axis)==0
pose(Upshift=0,Throttle=0,Downshift=1,Brake=1)
for pair,axis in [('Paddle','z'),('Ankle','x'),('Pedal','x')]:
    assert getattr(o[pair+'L'].rotation_euler,axis)!=0 and getattr(o[pair+'R'].rotation_euler,axis)==0
reset()
print('Control sweep',digits[-2:],len(overlaps),flush=True)
save()
# Wheel / brake separation is checked at multiple relative azimuths. Knuckle
# joints intended to touch within a single rigid assembly are excluded.
wheelStats={}
for tag in ['FL','FR','RL','RR']:
    fixedRotor=tree(select('Camber'+tag))
    duct=tree(select('King'+tag))
    ys=[]
    for a in (0,1.25,20.625,46.875,78.1,90,140,180,247,312.43):
        pose(Roll=a)
        ys.append(lowest(tag))
        hub=tree(select('Carrier'+tag))
        rotor=tree(select('Spin'+tag))
        require_clear('Wheel/duct '+tag,a,hub,duct)
        require_clear('Wheel/caliper '+tag,a,hub,fixedRotor)
        require_clear('Disc/caliper '+tag,a,rotor,fixedRotor)
        require_clear('Disc/duct '+tag,a,rotor,duct)
        require_clear('Wheel/disc '+tag,a,hub,rotor)
        assert abs(o['Spin'+tag].rotation_euler.x+radians(a))<.00001
    reset()
    p=origin('Spin'+tag)
    assert (origin('Carrier'+tag)-p).length<1.e-6
    assert max(map(abs,ys))<.030 and abs(ys[0])<.002,ys
    for dist in [0,.025,.12,.33,.7,1.]:
        pose(Service=dist)
        assert (origin('Spin'+tag)-p).length<1.e-6
        assert abs((origin('Carrier'+tag)-p).length-.67*dist)<1.e-6
    wheelStats[tag]=dict(ground_min_mm=min(ys),ground_max_mm=max(ys),neutral_mm=ys[0],relative_angles_tested=len(ys),service_positions=6)
    reset();print(tag,wheelStats[tag],len(overlaps),flush=True)
reports['wheels']=wheelStats
drivers=[(target,curve) for target in [*o,*b.data.shape_keys]+[m.node_tree for m in b.data.materials if m.node_tree] if target.animation_data for curve in target.animation_data.drivers]
tracking['drivers']=len(drivers)
tracking['invalid_drivers']=[(t.name,d.data_path) for t,d in drivers if not d.driver.is_valid]
tracking['passed']=not overlaps and not tracking['invalid_drivers']
save()
print('Overlaps',[(k,len(v)) for k,v in overlaps.items()][:30])
assert tracking['passed']
