"""Rack, levers, foot controls, shift lights, elbows and right-hand DRS reach.
The arm pose tables come from the common Vale Dourado driver's fixture.
Only the fixed-column bank applies to the 2018 steering gear.
"""
import importlib.util

def articulate():
    drive("Rack","rotation_euler",1,"1.4*atan(6.57*a*pi/180)",a="Steer")
    drive("DRSPaddleR","rotation_euler",2,"-.18*v",v="Aero")
    drive("Helmet","rotation_euler",2,"-.38*a*pi/180",a="Steer")
    spec=importlib.util.spec_from_file_location("rb14_limbs",ROOT.parent/"RB22/source/arms.py")
    arms=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(arms)
    table=arms.poses()[0]
    step=radians(arms.STEP)

    def add_shape(obj,title,pos,expr,**params):
        k=obj.shape_key_add(name=title,from_mix=False)
        k.data.foreach_set("co",np.ascontiguousarray(pos,dtype='f').ravel())
        drive(k,"value",-1,expr,**params)

    def arms_for(obj,s):
        neutral=np.empty((len(obj.data.vertices),3),"f")
        obj.data.vertices.foreach_get("co",neutral.ravel())
        rest=neutral[:,[0,2,1]]*[s,1,-1]
        positions=np.column_stack((rest,np.ones(len(rest))))
        index,t=arms.binding(rest)
        obj.shape_key_add(name="Rest")
        for j in range(-arms.COUNT,arms.COUNT+1):
            if not j:continue
            pose=table[j+arms.COUNT]
            start=pose[index]
            result=start+(pose[index+1]-start)*t[:,None,None]
            heading=np.einsum("nij,nj->ni",result,positions)
            coords=heading[:,[0,2,1]]*[s,-1,1]
            phase=f"({s}*1.4*atan(6.57*a*pi/180)/{step:.12f})"
            add_shape(obj,f"Elbow {j*arms.STEP:+04d}°",coords,
                      f"max(0,1-abs({phase}-({j})))",a="Steer")

    def hand_for(obj,s):
        q=np.empty((len(obj.data.vertices),3),'f')
        obj.data.vertices.foreach_get("co",q.ravel())
        p=q[:,[0,2,1]]*[s,1,-1]*1000.
        obj.shape_key_add(name="Grip")
        def morph(name,delta,expr,**params):
            add_shape(obj,name,(p+delta)[:,[0,2,1]]*[s,-1,1]*.001,expr,**params)
        shift="Upshift" if s>0 else "Downshift"
        a,b=grip.displacements(p,s)[:2]
        morph("Index • shift",a,"v",v=shift)
        morph("Index • shift arc",b,"4*v*(1-v)",v=shift)
        if s<0:return
        x,y,z=p.T
        tip=grip.ease((y-18.75)/1.4)*grip.ease((-z-2)/49)
        reach=np.column_stack((np.zeros_like(x),30*tip,26.6*tip*tip))
        # Sweep around the outer edge of the shifter before the fingertip
        # reaches the upper paddle. The 6 mm peak occurs halfway through.
        arc=np.column_stack((6*tip,np.zeros_like(x),-13*tip*tip))
        morph("Index • upper DRS paddle",reach,"d*(1-v)",d="Aero",v=shift)
        morph("Index • clear shifter",arc,"4*d*(1-v)*(1-d*(1-v))",d="Aero",v=shift)

    for s in sides:
        tag=side(s)
        drive("Paddle"+tag,"rotation_euler",2,f"{-s}*.23*v",v="Upshift" if s>0 else "Downshift")
        drive("Clutch"+tag,"rotation_euler",2,f"{-s}*.13*v",v="Clutch")
        drive("Pedal"+tag,"rotation_euler",0,"-.079*v" if s>0 else "-.089*v",v="Throttle" if s>0 else "Brake")
        drive("Ankle"+tag,"rotation_euler",0,"-.16*v" if s>0 else "-.178*v",v="Throttle" if s>0 else "Brake")
        if rig:
            for obj in groups["Sleeve"+tag].children:arms_for(obj,s)
            for obj in groups["Hand"+tag].children:hand_for(obj,s)
articulate()

