"""2026-12-26 · Codex。重开成品后把求值顶点逐个投进实际镜头，并验证剪裁面。"""
from pathlib import Path
import os,json,bpy
import numpy as np
root=Path(__file__).resolve().parents[1]
s=bpy.context.scene
dep=bpy.context.evaluated_depsgraph_get()
o=s.objects
car=o['MCL40']
def branch(*nodes):
    return {x for k in nodes for x in o[k].children_recursive if x.type=='MESH'}
all_parts=branch('MCL40')
rack=branch('Rack')
mirrors={v for v in branch('MirrorL','MirrorR') if v.get('source_index')==14}
pedals=branch('PedalL','PedalR')
front=branch('FrontFlapL','FrontFlapR')
rear=branch('RearFlap')
tcam={v for v in all_parts if v.name.startswith('T-cam •')}
engine=branch('Powertrain')|{v for v in all_parts if v.name.startswith('Cell • monocoque')}
headers=branch('ManifoldL')
assert tcam and headers and engine
assert len(mirrors)==2 and rack and pedals and rear and front
def evaluated_point_sets():
    positions={}
    for original in all_parts:
        obj=original.evaluated_get(dep)
        p=np.empty((len(obj.data.vertices),3),'f')
        obj.data.vertices.foreach_get('co',p.ravel())
        m=np.asarray(obj.matrix_world,dtype='f')
        positions[original]=p@m[:3,:3].T+m[:3,3]
    return positions
def points(selection):
    return np.concatenate([positions[k] for k in selection])
def coverage(key,vtx):
    cam=o[key]
    w=4096
    h=round(w/cam['ratio'])
    proj=cam.calc_matrix_camera(dep,x=w,y=h)
    transform=np.asarray(proj@cam.matrix_world.inverted(),dtype='f')
    q=vtx@transform[:,:3].T+transform[:,3]
    ndc=q[:,:3]/q[:,3,None]
    lo,hi=ndc.min(0),ndc.max(0)
    span=np.r_[(1+lo[:2])*.5,(1+hi[:2])*.5]
    margin=float(np.minimum(span[:2],1.-span[2:]).min())
    ok=lo[2]>-1. and hi[2]<1. and margin>=.003 and np.all(q[:,3]>0)
    return dict(visible=bool(ok),vertices=len(vtx),rect=span.round(6).tolist(),margin_pct=round(100*margin,3))
records={}
errors=[]
for label,pose in {
    'Studio':(0.,0.,0.,0.,0.),'Left':(-18.,1.,117.,1.,0.),'Right':(18.,.5,253.,0.,0.),
    'Open':(0.,1.,0.,0.,0.),'Pit':(0.,0.,0.,0.,1.),
    'Service78':(0.,0.,0.,0.,0.),'Service100':(0.,0.,0.,0.,0.)
}.items():
    car['Service']={'Service78':.78,'Service100':1.}.get(label,0.)
    for name,value in zip(['Steer','Aero','Roll','Throttle','PitLift'],pose):car[name]=value
    for name in ('Brake','Clutch','Upshift','Downshift'):car[name]=pose[3]
    car.update_tag()
    bpy.context.view_layer.update()
    positions=evaluated_point_sets()
    frame=records[label]={}
    car_pts=points(all_parts)
    jobs={}
    if label=='Pit':
        jobs['PhotoRear']=car_pts
    elif label.startswith('Service'):
        jobs['Service']=car_pts
    else:
        for key in ('Hero','Low','Front','Side','Right','Rear','Tail','Top','RearQuarter','PhotoFP1','PhotoQ','Underfloor'):
            jobs[key]=car_pts
        jobs['Driver']=points(rack|mirrors)
        jobs['Pedals']=points(pedals)
        jobs['FrontWing']=points(front)
        jobs['RearWing']=points(rear)
        jobs['FrontActuator']=points(branch('FrontRamL','FrontRodL'))
        jobs['RearActuator']=points(branch('RearRam','RearRod'))
        if label=='Studio':
            for key in ('WheelFront','WheelBack','WheelFace'):jobs[key]=points(rack)
            jobs['Mirror']=points(mirrors&branch('MirrorL'))
            jobs['Tcam']=points(tcam)
            jobs['Airbox']=points(tcam)
            jobs['PowerUnit']=points(engine)
            jobs['Headers']=points(headers)
            jobs['Cooling']=points(branch('CoolerL'))
            jobs['UpperCooler']=points(branch('CoolerCentre'))
            for key,tag in [('RearBrake','RL'),('Shield','FL')]:
                parts=branch('Camber'+tag)-branch('Carrier'+tag)
                jobs[key]=points({v for v in parts if not v.name.startswith('Shroud • ') or
                                  v.name.startswith(('Shroud • rear ','Shroud • disc '))})
    for key,verts in jobs.items():
        stats=coverage(key,verts)
        frame[key]=stats
        if not stats['visible']:
            print(label,key,stats['margin_pct'],np.round(stats['rect'],4),flush=True)
            errors.append((label,key))
    print('FRAMING',label,len(frame),'subjects, minimum margin',min(d['margin_pct'] for d in frame.values()),flush=True)
report=dict(poses=records,failed=errors,tests=sum(len(x) for x in records.values()))
(root/'checks'/os.getenv('REPORT','framing.json')).write_text(json.dumps(report,indent=2),encoding='utf8')
assert not errors,errors
