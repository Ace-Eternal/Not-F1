"""Geometry drivers remain active on opening the native Blender scene."""
import importlib.util
root=groups['SF26']
root.empty_display_size=.37
for key,lo,hi,label in [('Steer',-18,18,'Steering angle, degrees'),('Roll',-36000,36000,'Wheel rotation, degrees'),('Aero',0,1,'Straight mode'),('Brake',0,1,'Brake pedal and rain cluster'),('Throttle',0,1,'Throttle pedal'),('Upshift',0,1,'Right paddle'),('Downshift',0,1,'Left paddle'),('Service',0,1,'Slide wheels outwards to see rotors and calipers')]:
    root[key]=0.
    root.id_properties_ui(key).update(min=float(lo),max=float(hi),description=label)
def drive(node,field,index,expr,**targets):
    target=groups[node] if isinstance(node,str) else node
    driver=(target.driver_add(field,index) if index is not None else target.driver_add(field)).driver
    for symbol,key in targets.items():
        if key=='Rack pull':
            import re
            expr=re.sub(r'\b'+symbol+r'\b','0',expr)
            continue
        var=driver.variables.new();var.name=symbol;var.type='SINGLE_PROP'
        var.targets[0].id=root;var.targets[0].data_path='["'+('Aero' if key=='Flap' else key)+'"]'
    driver.expression=expr
drive('Rack','rotation_euler',1,'1.4*atan(6.57*a*pi/180)',a='Steer')
drive('RearFlap','rotation_euler',0,f'v*{REAR_TRAVEL}',v='Aero')
drive('FrontFlap','rotation_euler',0,f'v*{FRONT_TRAVEL}',v='Aero')
drive('DRSButton','location',1,'-.028+.00021*max(0,(v-.88)/.12)',v='Aero')
drive(shader('Red diode').inputs['Emission Strength'],'default_value',None,'3.1+4.9*v',v='Brake')
# Driver expressions stay within Blender's trusted set. Each slider is
# parametrised along the rest direction of its own parent barrel.
for row in AERO_LINKS:
    A,B=V(row['base']),V(row['tip']);O=origins[row['key']]
    phi=FRONT_TRAVEL if row['key']=='FrontFlap' else REAR_TRAVEL
    dy,dz=(B-O).yz
    ey,ez=(O-A).yz
    y=f'({ey:.8f}+{dy:.8f}*cos({phi:.9f}*v)-{dz:.8f}*sin({phi:.9f}*v))'
    z=f'({ez:.8f}+{dy:.8f}*sin({phi:.9f}*v)+{dz:.8f}*cos({phi:.9f}*v))'
    distance=f'sqrt({y}**2+{z}**2)'
    angle=atan2(A.y-B.y,B.z-A.z)
    drive(row['rail'],'rotation_euler',0,f'atan2(-{y},{z})-{angle:.8f}',v='Aero')
    for axis,coord in [(1,A.z-B.z),(2,B.y-A.y)]:
        drive(row['slide'],'location',axis,f'{coord/(B-A).length:.9f}*{distance}',v='Aero')
spec=importlib.util.spec_from_file_location('driver_arms',SRC/'arms.py')
arms=importlib.util.module_from_spec(spec);spec.loader.exec_module(arms)
for s in sides:
    tag=side(s)
    # Rack-axis offset derived from the hub support and wishbone sweep.
    a=f'atan(tan(a*pi/180)/(1-{s}*{FX}*tan(a*pi/180)/{RZ-FZ}))'
    drive('KingF'+tag,'rotation_euler',2,'-'+a,a='Steer')
    drive('KingF'+tag,'location',0,f'{s*FX}+.081*sin({a})',a='Steer')
    drive('KingF'+tag,'location',1,f'{-FZ}-.081*(1-cos({a}))',a='Steer')
    groups['CamberF'+tag].rotation_euler[1]=-s*CAMBER
    for ax in ['F','R']:
        suf=ax+tag
        drive('Spin'+suf,'rotation_euler',0,'-v*pi/180',v='Roll')
        drive('Carrier'+suf,'location',0,f'{s}*.67*v',v='Service')
    shift='Upshift' if s>0 else 'Downshift'
    drive('Ankle'+tag,'rotation_euler',0,'-.16*v' if s>0 else '-.178*v',v='Throttle' if s>0 else 'Brake')
    drive('Pedal'+tag,'rotation_euler',0,'-.079*v' if s>0 else '-.089*v',v='Throttle' if s>0 else 'Brake')
    drive('Paddle'+tag,'rotation_euler',2,f'{-s}*.141*v',v=shift)
    if os.getenv('RIG','1')=='1':
        arms.install(groups['Sleeve'+tag].children,s,drive)
        grip.install(groups['Hand'+tag].children,s,drive)
for k,v in groups.items():
    if k!='SF26':v.empty_display_size=.015
for k in ('Aero','Roll','Service','Steer','Upshift','Downshift','Throttle','Brake'):
    if k.upper() in os.environ:root[k]=float(os.getenv(k.upper()))
root.update_tag()
bpy.context.view_layer.update()

(ROOT/'work/actuators.json').write_text(json.dumps(dict(links=AERO_LINKS,front=FRONT_TRAVEL,rear=REAR_TRAVEL),indent=2))
(ROOT/'work/sleeves.json').write_text(json.dumps(arms.payload(),separators=(',',':')))
(ROOT/'checks/components.json').write_text(json.dumps(summary,ensure_ascii=False))
