"""Codex · 2026-12-26。普通属性驱动器和形态键，重开工程不需运行外部脚本。"""
import importlib.util
root=groups['W14'];root.empty_display_size=.32
for key,lo,hi,label in [
 ('Steer',-18,18,'转向指令，单位为度'),('Roll',-36000,36000,'滚转角度'),
 ('DRS',0,1,'打开后翼上片，制动优先'),('Brake',0,1,'制动踏板、尾灯、关闭 DRS'),
 ('Throttle',0,1,'油门踏板'),('Upshift',0,1,'右手升挡'),('Downshift',0,1,'左手降挡'),
 ('Service',0,1,'沿轮轴滑出车轮。制动器留在车上')]:
    root[key]=0.
    root.id_properties_ui(key).update(min=float(lo),max=float(hi),description=label)
def drive(node,field,index,expr,**targets):
    target=groups[node] if isinstance(node,str) else node
    driver=(target.driver_add(field,index) if index is not None else target.driver_add(field)).driver
    for symbol,key in targets.items():
        var=driver.variables.new();var.name=symbol;var.type='SINGLE_PROP'
        var.targets[0].id=root;var.targets[0].data_path='["'+key+'"]'
    driver.expression=expr
def link_drs(node,field,index,expr):
    drive(node,field,index,expr.replace('@','(v*max(0,1-b*40))'),v='DRS',b='Brake')
drive('Rack','rotation_euler',1,'1.4*atan(6.57*a*pi/180)',a='Steer')
angle='(.523598776*@)'
link_drs('RearFlap','rotation_euler',0,angle)
# 原件铰轴处侧缘间隙为零。开翼初段预留每侧 0.26 毫米轴向装配游隙。
link_drs('RearFlap','scale',0,'1-.00050*min(1,80*@)')
link_drs('DRSButton','location',1,'-.02723+.00095*max(0,(@-.68)/.32)')
drive(shader('Red diode').inputs['Emission Strength'],'default_value',None,'1.65+5.45*v',v='Brake')
h=V(CAL['hinge']);A=origins['Actuator'];end=V((0,.932,2.075))
dy=h.y-end.y;dz=h.z-end.z
y=f'({dy:.8f}*(1-cos(a))+{dz:.8f}*sin(a))'
z=f'({h.z-A.z:.8f}-{dz:.8f}*cos(a)-{dy:.8f}*sin(a))'
# 用普通物体的转角作为从动变量，避免依赖自动执行和表达式长度限制。
def hydraulic(key,field,expr):
    d=groups[key].driver_add(field,0 if field=='rotation_euler' else 1).driver
    v=d.variables.new();v.name='a';v.type='SINGLE_PROP'
    v.targets[0].id=groups['RearFlap'];v.targets[0].data_path='rotation_euler[0]'
    d.expression=expr
for node0 in ('Actuator','HydraulicDRS'):
    hydraulic(node0,'rotation_euler',f'-atan2({y},{z})')
hydraulic('Actuator','scale',f'sqrt({y}**2+{z}**2)/.096')
spec=importlib.util.spec_from_file_location('driver_arms',SRC/'arms.py')
arms=importlib.util.module_from_spec(spec);spec.loader.exec_module(arms)
for s in sides:
    tag=side(s)
    drive('Steer'+tag,'rotation_euler',2,f'-atan(tan(a*pi/180)/(1-{s}*{FX}*tan(a*pi/180)/{BASE}))',a='Steer')
    for ax in 'FR':
        suf=ax+tag
        drive('Spin'+suf,'rotation_euler',0,'-v*pi/180',v='Roll')
        drive('Carrier'+suf,'location',0,f'{s}*.71*v',v='Service')
    shift='Upshift' if s>0 else 'Downshift'
    drive('Ankle'+tag,'rotation_euler',0,'-.16*v' if s>0 else '-.178*v',v='Throttle' if s>0 else 'Brake')
    drive('Pedal'+tag,'rotation_euler',0,'-.079*v' if s>0 else '-.089*v',v='Throttle' if s>0 else 'Brake')
    drive('Paddle'+tag,'rotation_euler',2,f'{-s}*.154*v',v=shift)
    if os.getenv('RIG','1')=='1':
        arms.install(groups['Sleeve'+tag].children,s,drive)
        grip.install(groups['Hand'+tag].children,s,drive)
for k,v in groups.items():
    if k!='W14':v.empty_display_size=.013
for k in ('DRS','Roll','Service','Steer','Brake','Throttle','Downshift','Upshift'):
    if k.upper() in os.environ:root[k]=float(os.getenv(k.upper()))
root.update_tag()
bpy.context.view_layer.update()
