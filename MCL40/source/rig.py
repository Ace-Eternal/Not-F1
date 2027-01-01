"""2026-12-26 · Codex。W17 运动链。所有驱动仅依赖原生表达式，不要求执行脚本。"""
root=groups['MCL40']
labels={
    'Steer':'转向输入角度，正值向右','Roll':'滚动角度，正值向前','Aero':'弯道 0，直道 1',
    'Brake':'左脚制动','Throttle':'右脚油门','Upshift':'右手升挡','Downshift':'左手降挡',
    'Clutch':'离合拨片','Service':'沿轮轴移出轮组，露出制动器',
    'Rain':'尾灯亮度','RPM':'演示转速，每 200 转点亮一颗换挡灯'}
defaults={'RPM':11140.,'Rain':.46}
for key,limits in MODEL['controls'].items():
    root[key]=defaults.get(key,0.)
    root.id_properties_ui(key).update(min=float(limits[0]),max=float(limits[1]),description=labels[key],default=root[key])
def drive(node,field,index,expr,**targets):
    target=groups[node] if isinstance(node,str) else node
    curve=target.driver_add(field,index) if index is not None else target.driver_add(field)
    driver=curve.driver
    for symbol,key in targets.items():
        var=driver.variables.new();var.name=symbol;var.type='SINGLE_PROP'
        var.targets[0].id=root;var.targets[0].data_path='["'+key+'"]'
    driver.expression=expr
    return curve
for key in ('Rack','Column'):
    drive(key,'rotation_euler',1,'1.4*atan(6.57*a*pi/180)',a='Steer')
for key,hinge in MODEL['hinges'].items():
    flap=groups[key]
    flap.rotation_mode='AXIS_ANGLE'
    flap.rotation_axis_angle=(0,*convert(hinge['axis']))
    curve=drive(key,'rotation_axis_angle',0,f"v*{radians(hinge['degrees']):.12f}",v='Aero')
    # 角度已是弧度。默认的两个恒等映射点会把接近 0 的输出吸附到零位。
    curve.keyframe_points.clear()
    curve.update()
for sign in sides:
    tag=side(sign)
    # 内外前轮按阿克曼几何求角。主销偏置与拖距同时计入轮心位移。
    angle=f'atan(tan(a*pi/180)/(1-({sign*FX})*tan(a*pi/180)/{BASE}))'
    drive('KingF'+tag,'rotation_euler',2,'-'+angle,a='Steer')
    dx=MODEL['kingpin_inset']*sign
    trail=MODEL['kingpin_trail']
    drive('KingF'+tag,'location',0,f'{sign*FX-dx}+({dx})*cos({angle})+{trail}*sin({angle})',a='Steer')
    drive('KingF'+tag,'location',1,f'{-FZ-trail}-({dx})*sin({angle})+{trail}*cos({angle})',a='Steer')
    for ax in ('F','R'):
        suf=ax+tag
        drive('Spin'+suf,'rotation_euler',0,'-v*pi/180',v='Roll')
        drive('Carrier'+suf,'location',0,f"{sign*MODEL['service']}*v",v='Service')
    drive('Pedal'+tag,'rotation_euler',0,'-.079*v' if sign>0 else '-.089*v',v='Throttle' if sign>0 else 'Brake')
    drive('Paddle'+tag,'rotation_euler',2,f'{-sign}*.04*v',v='Upshift' if sign>0 else 'Downshift')
    drive('Clutch'+tag,'rotation_euler',2,f'{-sign}*.14*v',v='Clutch')
for i in range(15):
    diode='SW • Rev %02d '%i+('Green' if i<5 else 'Red' if i<10 else 'Blue')
    if diode in mats:
        strength=(2.7,2.9,3.1)[i//5]
        drive(shader(diode).inputs['Emission Strength'],'default_value',None,
              f'{strength} if v>={9300+200*i} else .22',v='RPM')
drive(shader('Red diode').inputs['Emission Strength'],'default_value',None,'.115+5.35*v',v='Rain')
for key,node_obj in groups.items():
    node_obj.empty_display_size=.37 if key=='MCL40' else .012
    node_obj.hide_render=False
root.update_tag()
bpy.context.view_layer.update()
if 'pit_offsets' in globals() and (SRC/'wheel_links.py').is_file() and not os.getenv('NO_LINKS'):
    part('wheel_links.py')
