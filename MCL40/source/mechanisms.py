"""2026-12-26 · Codex。重开的 Blender 场景中测量铰轴、套筒行程、灯、踏板和随动件的刚体一致性。"""
from pathlib import Path
import bpy,math,json
import numpy as np
from mathutils import Vector,Matrix
base=Path(__file__).resolve().parents[1]
o=bpy.context.scene.objects
root=o['MCL40']
axes=json.loads((base/'checks/axes.json').read_text())
mover=['FrontFlapL','FrontFlapR','RearFlap']
def gltf(q):return np.array([q[0],q[2],-q[1]])
def set_controls(**values):
    for k,v in values.items():root[k]=float(v)
    root.update_tag()
    bpy.context.view_layer.update()
def direct(key):return [c for c in o[key].children if c.type=='MESH']
def triangle_centroid(q):
    m=q.data
    return q.matrix_world@m.polygons[0].center
def vertex_at(q,last=True):
    p=np.empty((len(q.data.vertices),3),'f')
    q.data.vertices.foreach_get('co',p.ravel())
    return Vector(p[np.argmin(p[:,1]) if last else np.argmax(p[:,1])])
set_controls(PitLift=0,Aero=0,Steer=0,Upshift=0,Downshift=0,Clutch=0)
def wing(key):
    reference=o[key]
    h=axes['hinges'][key]
    target=h['center']
    labels=[q for q in direct(key) if q.get('source_index')==4 or q.get('printed_on')]
    if key=='RearFlap':assert any(q.get('printed_on')=='01.012' for q in labels)
    assert labels,key
    start=[triangle_centroid(q) for q in labels]
    rear=key=='RearFlap'
    q=next(obj for obj in direct(key) if ('Medium foil' if rear else 'Upper foil') in obj.name)
    v=vertex_at(q,not rear)
    closed=gltf(q.matrix_world@v)
    suffix='' if rear else key[-1]
    a=o[('RearRam' if rear else 'FrontRam')+suffix]
    b=o[('RearRod' if rear else 'FrontRod')+suffix]
    base_pos=reference.matrix_world.copy()
    rows=[]
    for step in range(101):
        t=step/100
        set_controls(Aero=t)
        m=reference.matrix_world
        assert np.max(np.abs(gltf(m.translation)-target))<2e-6
        expected=Matrix.Rotation(math.radians(h['degrees']*t),3,Vector((h['axis'][0],-h['axis'][2],h['axis'][1])))
        assert np.max(abs(np.asarray(m.to_3x3())-np.asarray(expected)))<1.e-6
        delta=m@base_pos.inverted()
        err=max((triangle_centroid(p)-delta@point).length for p,point in zip(labels,start))
        assert err<1.e-6,err
        for part in [a,b]:
            pin=o[part['track_target']]
            first=part.matrix_world.translation
            end=pin.matrix_world.translation
            forward=part.matrix_world.to_3x3()@Vector((0,-1,0))
            assert (end-first).normalized().dot(forward)>.999998
        length=(a.matrix_world.translation-b.matrix_world.translation).length
        gap=a['length_m']+b['length_m']-length
        margin=length-max(a['length_m'],b['length_m'])
        assert min(gap,margin)>.004,(key,t,gap,margin)
        rows.append([1000*length,1000*gap,1000*margin,err*1e6])
    travel=1000*(gltf(q.matrix_world@v)-closed)
    set_controls(Aero=0.)
    result=dict(poses=len(rows),rotation_degrees=h['degrees'],labels=[q.name for q in labels],
                extremity_delta_mm=travel.round(3).tolist(),min_overlap_mm=round(min(a[1] for a in rows),4),
                endpoint_distances_mm=np.round([rows[0][0],rows[-1][0]],4).tolist(),
                min_free_length_mm=round(min(a[2] for a in rows),4),max_label_error_um=round(max(a[3] for a in rows),4))
    print(key,result)
    return result
report={k:wing(k) for k in mover}
lights={}
for rpm,n in [(0,0),(9299,0),(9300,1),(11140,10),(12099,14),(12100,15),(15000,15)]:
    set_controls(RPM=rpm)
    count=0
    for i in range(15):
        q=next(q for q in o['Rev%02d'%i].children if 'diode' in q.name)
        m=q.data.materials[0]
        bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        count+=bs.inputs['Emission Strength'].default_value>1
    assert count==n,(rpm,count)
    lights[rpm]=count
report['light_count']=lights
set_controls(RPM=11140)
for s in [-18,0,18]:
    set_controls(Steer=s,Upshift=1,Downshift=1,Throttle=1,Brake=1,Clutch=1)
    assert abs(o['Rack'].rotation_euler.y-o['Column'].rotation_euler.y)<1.e-6
    assert abs(o['Rack'].rotation_euler.y-1.4*math.atan(6.57*math.radians(s)))<1.e-6
    for t in ('L','R'):
        assert abs(o['Pedal'+t].rotation_euler.x)>.07
        for stem in ('Paddle','Clutch'):
            c=o[stem+t]
            assert abs(c.rotation_euler.z-c['travel_rad'])<1.e-6,(stem,t,c.rotation_euler.z,c['travel_rad'])
report['steer_limits']=[-18,18]
report['full_paddle_stroke_rad']={stem+t:round(o[stem+t].rotation_euler.z,5) for t in ('L','R') for stem in ('Paddle','Clutch')}
(base/'checks/mechanisms.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print('MCL40 • pose tests passed')
