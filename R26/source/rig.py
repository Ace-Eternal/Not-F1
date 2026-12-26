"""Portable Blender drivers. Only safe arithmetic, no auto-executing scripts."""
root=groups['R26']
root.empty_display_size=.286
for prop,minimum,maximum,value,description in [
 ('Steer',-18.,18.,0.,'Steering angle in degrees, positive right'),
 ('Roll',-36000.,36000.,0.,'Forward tyre rotation in degrees'),
 ('Aero',0.,1.,0.,'Display pose • front and rear flap travel, corner to straight'),
 ('Rain',0.,1.,1.,'Rear safety LED intensity'),
 ('Display',0.,1.,1.,'Dash backlight intensity')]:
    root[prop]=value;root.id_properties_ui(prop).update(min=minimum,max=maximum,default=value,description=description)
def linkprop(target,field,idx,key,expr):
    driver=(target.driver_add(field,idx) if idx is not None else target.driver_add(field)).driver
    var=driver.variables.new();var.name='value';var.type='SINGLE_PROP'
    var.targets[0].id=root;var.targets[0].data_path='["'+key+'"]'
    driver.expression=expr
for s in sides:
    arm='KingF'+side(s)
    linkprop(groups[arm],'rotation_euler',2,'Steer','-value*0.01745329252*(1+value*'+str(.00392*s)+')')
    for axle in ['F','R']:
        linkprop(groups['Spin'+axle+side(s)],'rotation_euler',0,'Roll','-value*0.01745329252')
    linkprop(groups['Front flap '+side(s)],'rotation_euler',0,'Aero','value*'+('0.08726646' if RACE else '0.1841329'))
linkprop(groups['Rear flap'],'rotation_euler',0,'Aero','value*0.211184')
linkprop(groups['Steering'],'rotation_euler',1,'Steer','value*0.182387')
for mat,key,power in [('Lamp','Rain',3.8),('LCD','Display',1.465)]:
    val=next(n for n in mats[mat].node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength']
    linkprop(val,'default_value',None,key,'value*'+str(power))
for prop,id in [('Steer','STEER'),('Roll','ROLL'),('Aero','AERO')]:
    if id in os.environ:root[prop]=float(os.getenv(id))
root.update_tag();bpy.context.view_layer.update()
for g in groups.values():
    if g!=root:g.empty_display_size=.025
for key in groups:
    ob=groups[key]
    print('Pivot',key,len(ob.children),flush=True)
bpy.data.texts.new('01   •   R26  |  Read me').write("""Audi R26    /    1996uno

Select R26 in 00 • Moving assemblies, then Object Properties → Custom Properties.
Steer  front wheels and steering wheel, degrees
Roll  wheel travel, degrees
Aero  presentation poses for front and rear flaps
Rain  intensity of the tail lamps
Display  backlight of the static instrument display

All values may be keyframed. Rates and travel are artistic approximations.
Choose a camera in collection 91 and use Ctrl + Numpad 0.
Press F12 for a Cycles studio rendering. Hide collections 90–92 for the car alone.
Geometry derived from 2026 Audi R26 by Dave Love SketchFab, CC BY 4.0.
See 02 • Attribution.md for credits. Independent replica, no Audi CAD.
""")
