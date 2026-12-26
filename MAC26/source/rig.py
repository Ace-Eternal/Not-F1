"""使用 Blender 原生属性、简单驱动表达式和形态键，重载无需启动脚本。"""
import importlib.util
root=groups['MAC26']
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
drive('RearFlap','rotation_euler',0,'v*.18326',v='Aero')
drive('AeroButton','location',1,f"{groups['AeroButton'].location.y}+.00123*max(0,(v-.72)/.28)",v='Aero')
drive(shader('Red diode').inputs['Emission Strength'],'default_value',None,'2.4+4.5*v',v='Brake')
spec=importlib.util.spec_from_file_location('driver_arms',SRC/'arms.py')
arms=importlib.util.module_from_spec(spec);spec.loader.exec_module(arms)
for s in sides:
    tag=side(s)
    drive('KingF'+tag,'rotation_euler',2,f'-atan(tan(a*pi/180)/(1-{s}*.772688*tan(a*pi/180)/3.400071))',a='Steer')
    drive('FrontFlap'+tag,'rotation_axis_angle',0,'v*.138754',v='Aero')
    for ax in ['F','R']:
        suf=ax+tag
        collection_name=wheel_section(suf)
        section('00  •  Moving assemblies')
        hub='Carrier'+suf
        group(hub,origins['Spin'+suf],'Spin'+suf)
        for obj in list(collections[collection_name].objects):
            if obj.parent==groups['Spin'+suf]:obj.parent=groups[hub]
        drive('Spin'+suf,'rotation_euler',0,'-v*pi/180',v='Roll')
        drive(hub,'location',0,f'{s}*.67*v',v='Service')
    shift='Upshift' if s>0 else 'Downshift'
    drive('Ankle'+tag,'rotation_euler',0,'-.16*v' if s>0 else '-.178*v',v='Throttle' if s>0 else 'Brake')
    drive('Pedal'+tag,'rotation_euler',0,'-.079*v' if s>0 else '-.089*v',v='Throttle' if s>0 else 'Brake')
    drive('Paddle'+tag,'rotation_euler',1,f'{s}*.23*v',v=shift)
    if os.getenv('RIG','1')=='1':
        arms.install(groups['Sleeve'+tag].children,s,drive)
        grip.install(groups['Hand'+tag].children,s,drive)
for k,v in groups.items():
    if k!='MAC26':v.empty_display_size=.015
for k in ('Aero','Roll','Service','Steer'):
    if k.upper() in os.environ:root[k]=float(os.getenv(k.upper()))
root.update_tag()
bpy.context.view_layer.update()
