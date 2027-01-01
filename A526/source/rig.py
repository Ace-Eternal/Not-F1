"""2026-12-26 · Codex。内置表达式驱动，禁用脚本执行后仍可操作。"""
root=groups['A526']
root.empty_display_size=.33
root['Car']='BWT Alpine Formula One Team | A526 • Pierre Gasly #10'
root['Version']='23 January 2026 • TWJB Photography launch specification'
root['Source']='Dave Love SketchFab (Tyler_Dave) • 2026 Williams FW48 • https://sketchfab.com/3d-models/4efa51e6d64a4192a83418f1b715c671 • CC BY 4.0 https://creativecommons.org/licenses/by/4.0/'
root['Adaptation']='Codex • reconstructed launch surfaces, graphics, controls, hardware, wheels and studio. See CREDITS.md.'
for key,lo,hi,start,label in [
 ('Steer',-18,18,0,'转向，正值向右，单位度'),('Roll',-36000,36000,0,'向前滚动角度'),
 ('Aero',0,1,0,'前后翼联动。0 为弯道位，1 为直道位'),('Brake',0,1,0,'制动警示灯亮度'),
 ('Upshift',0,1,0,'右拨片'),('Downshift',0,1,0,'左拨片'),('Clutch',0,1,0,'左右离合拨片'),
 ('Service',0,1,0,'轮组拆卸展示，保留制动盘和制动钳'),('Display',0,2,1,'方向盘屏幕背光')]:
    root[key]=float(start)
    root.id_properties_ui(key).update(min=float(lo),max=float(hi),default=float(start),description=label)
def drive(obj,field,i,key,expr):
    o=groups[obj] if isinstance(obj,str) else obj
    d=(o.driver_add(field,i) if i is not None else o.driver_add(field)).driver
    var=d.variables.new();var.type='SINGLE_PROP';var.name='v'
    var.targets[0].id=root;var.targets[0].data_path='["'+key+'"]'
    d.expression=expr
for key,meta in MODEL['hinges'].items():
    o=groups[key];o.rotation_mode='AXIS_ANGLE';o.rotation_axis_angle=(0,*convert(meta['axis']))
    if key!='RearRam':
        drive(o,'rotation_axis_angle',0,'Aero',f"v*{radians(meta['degrees']):.12f}")
# 杆端与翼面销共点。角度和伸长量都以同一组几何参数闭合，脚本执行关闭时仍可求值。
def link_ram():
    pin=V(MODEL['hinges']['RearRam']['pin'])
    pivot=origins['RearFlap'];body=origins['RearRam']
    a=pin-pivot;b=pivot-body;d=pin-body
    rad=f"{radians(MODEL['hinges']['RearFlap']['degrees']):.10f}*v"
    y=f"({b.y:.8f}{a.y:+.8f}*cos({rad}){-a.z:+.8f}*sin({rad}))"
    z=f"({b.z:.8f}{a.y:+.8f}*sin({rad}){a.z:+.8f}*cos({rad}))"
    drive('RearRam','rotation_axis_angle',0,'Aero',f"{atan2(d.y,d.z):.10f}-atan2({y},{z})")
    for index,k in enumerate(convert(d)):
        if abs(k)>.00001:
            drive('RamRod','location',index,'Aero',f"{k:.9f}*(sqrt({y}**2+{z}**2)/{d.length:.10f}-1)")
link_ram()
for s in sides:
    suf=side(s)
    drive('KingF'+suf,'rotation_euler',2,'Steer',f'-atan(tan(v*pi/180)/(1-{s*FX:.7f}*tan(v*pi/180)/{RZ-FZ}))')
    for tag in ['F'+suf,'R'+suf]:
        drive('Spin'+tag,'rotation_euler',0,'Roll','-v*pi/180')
        drive('Carrier'+tag,'location',0,'Service',f'{s}*.69*v')
    for prefix in ['Paddle','Clutch']:
        drive(prefix+suf,'rotation_euler',2,'Clutch' if prefix=='Clutch' else ('Upshift' if s>0 else 'Downshift'),f'{-s}*.145*v')
drive('Rack','rotation_euler',1,'Steer','1.4*atan(6.57*v*pi/180)')
drive('AeroButton','location',1,'Aero',f"{groups['AeroButton'].location.y:.9f}+.0016*v")
drive(shader('Rain LED').inputs['Emission Strength'],'default_value',None,'Brake','1.24+6.7*v')
base_glow=shader('Screen').inputs['Emission Strength'].default_value
drive(shader('Screen').inputs['Emission Strength'],'default_value',None,'Display',f'{base_glow}*v')
for k,o in groups.items():
    if k!='A526':o.empty_display_size=.013
root.update_tag()
bpy.context.view_layer.update()
