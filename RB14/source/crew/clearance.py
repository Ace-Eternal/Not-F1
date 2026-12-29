"""Evaluate real displaced coordinates in the driver's seat, not bind-pose AABBs.
Call from survey.py with BODY=1 RIG=1 CHECK=1. No live session is touched.
"""
from mathutils.bvhtree import BVHTree
from collections import defaultdict

def test_crew():
    saved={k:root[k] for k in ("Steer","Brake","Throttle","Aero","Upshift","Downshift","Clutch","RPM")}
    dev=bpy.context.evaluated_depsgraph_get()
    full=os.getenv("CHECK")=="full"
    report={"car":variant,"source":bpy.data.filepath.split("/")[-1] or "builder",
            "blender":bpy.app.version_string,"sampled_controls":[],"actuation":[],
            "intersections":{},"rig_errors":[]}
    def globs(prefix):
        return [o for o in scene.objects if o.type=="MESH" and o.name.startswith(prefix)]
    def direct(*names):
        return [o for k in names for o in groups[k].children if o.type=="MESH"]
    def tree(objs):
        P=[];F=[];tags=[]
        for item in objs:
            q=item.evaluated_get(dev);d=q.data;m=q.matrix_world
            off=len(P)
            P.extend([m@v.co for v in d.vertices])
            F.extend(tuple(off+k for k in f.vertices) for f in d.polygons)
            tags.extend([item.name]*len(d.polygons))
        return (BVHTree.FromPolygons(P,F),tags)
    def test(label,left,right,pose):
        a,b=left;c,d=right
        if not b or not d:return
        pairs=a.overlap(c)
        if pairs:
            count=defaultdict(int)
            for i,j in pairs:count[(b[i],d[j])]+=1
            for (n,k),value in sorted(count.items(),key=lambda p:-p[1]):
                key=label+"  /  "+n+"  /  "+k
                report["intersections"].setdefault(key,[]).append([pose,value])
    def pose(steer=0,shift=0,drs=0,clutch=0,rpm=3800):
        for k,v in dict(Steer=steer,Upshift=shift,Downshift=shift,Aero=drs,Clutch=clutch,RPM=rpm,Brake=.8,Throttle=.7).items():
            root[k]=float(v)
        root.update_tag()
        bpy.context.view_layer.update()
    pose()
    def cloud(names):
        coords=[]
        for obj in names:
            q=obj.evaluated_get(dev);m=q.matrix_world
            coords.extend(m@v.co for v in q.data.vertices)
        return coords
    def samples(L,R,lim=0.001):
        surface,_=tree(R);pairs=[]
        for p in cloud(L):
            q,n,_,d=surface.find_nearest(p,.03)
            if q is not None:
                pairs.append([p.x,p.z,-p.y,(p-q).dot(n),d])
        if not pairs:return
        p=np.array(pairs);p=p[p[:,4]<lim]
        if len(p) and "Clutch" in R[0].name:
            v=p[p[:,4].argmin()]
            near,n,idx,d=surface.find_nearest(V(convert(v[:3])))
            print("CLUTCH NEAREST",np.round(v*1000,3), near, n)
        if len(p):print("SENSOR",R[0].name, len(p),
                  "span mm",np.round(p[:,:3].min(0)*1000,1),np.round(p[:,:3].max(0)*1000,1),
                  "signed",np.round(np.quantile(p[:,3],[.01,.5,.99])*1000,2),
                  "min d",round(p[:,4].min()*1000,4),flush=True)
    def smallest_gap(parts,targets):
        plane,_=tree(targets)
        nearest=min((plane.find_nearest(p,.035)[3] or .035 for p in cloud(parts)),default=.035)
        return round(nearest*1000,4)
    # Rigid clearance envelope and separate soft-contact reports.
    body=tree([o for o in direct("Chassis") if o.get("source_index",-1) in [0,38,247,640,642,673,495,675]
               or (0<o.get("source_index",-1)<495 and o.name.startswith("Racing blue"))])
    lining=tree(globs(("Headrest • bolster","Headrest • rear","Tub • woven","Power •","Fire •","Driver • printed","Tub • isolation")))
    knees=tree(globs("Suit • quilted"))
    desk=tree(direct("Rack"))
    for steer in (range(-18,19) if full else (-18,-12,-6,-3,0,3,6,12,18)):
        pose(steer)
        tag=str(steer)
        if os.getenv("REPORT") and steer in (0,-18):
            print("STEER",steer)
            for r in ("Headrest • bolster.001","Racing blue  |  247","Ceramic twill  |  038","Tub • woven liner.001"):
                samples(direct("SleeveR"),globs(r),.003)
            for r in ("Grip • R","RB14 • carbon housing"):
                samples(direct("HandR"),globs(r),.003)
        lid=tree(direct("Helmet"))
        test("helmet to shell",lid,body,tag)
        test("helmet to trim",lid,lining,tag)
        left=tree(direct("HandL"));right=tree(direct("HandR"))
        gloves=tree(direct("HandL","HandR"))
        test("hands to helmet",gloves,lid,tag)
        test("hands to shell",gloves,body,tag)
        test("hands to trim",gloves,lining,tag)
        test("hands to knees",gloves,knees,tag)
        arms=tree(direct("SleeveL","SleeveR"))
        test("sleeves to shell",arms,body,tag)
        test("sleeves to trim",arms,lining,tag)
        test("sleeves to knees",arms,knees,tag)
        test("sleeves to head",arms,lid,tag)
        test("sleeves to each other",tree(direct("SleeveL")),tree(direct("SleeveR")),tag)
        rack=tree(direct("Rack"))
        test("wheel to shell",rack,body,tag)
        test("wheel to trim",rack,lining,tag)
        test("wheel to knees",rack,knees,tag)
        test("wheel to sleeves",rack,arms,tag)
        for side_tag,hand in [("L",left),("R",right)]:
            if not hand[0].overlap(tree(direct("Sleeve"+side_tag))[0]):
                report["rig_errors"].append(f"Floating {side_tag} cuff at {steer}")
        angle=groups["Rack"].rotation_euler.y
        err=abs(angle-1.4*atan(6.57*radians(steer)))
        assert err<1.e-6,(angle,steer)
        report["sampled_controls"].append({"command_deg":steer,"rack_deg":round(degrees(angle),4)})
    strokes=[(0,0,0),(.5,0,0),(1,0,0),(0,.5,0),(0,1,0),(1,1,0),(0,0,1)]
    if full:
        # Gear change with the DRS command held, plus all isolated controls.
        strokes=[(0,0,0)]
        for i in range(1,11):
            q=i/10
            strokes.extend([(q,0,0),(0,q,0),(0,0,q),(q,1,0)])
    for shift,drs,clutch in strokes:
        pose(0,shift,drs,clutch,13000)
        if os.getenv("REPORT"):
            print("STROKE",shift,drs,clutch)
            for r in ("PaddleR","DRSPaddleR","ClutchR"):
                samples(direct("HandR"),direct(r),.011)
        entry={"shift":shift,"drs":drs,"clutch":clutch}
        for k in ("L","R"):
            hand=tree(direct("Hand"+k))
            test("hand "+k+" to controls",hand,desk,f"shift {shift}, DRS {drs}, clutch {clutch}")
            test("hand "+k+" to blades",hand,tree(direct("Paddle"+k,"DRSPaddle"+k,"Clutch"+k)),f"shift {shift}, DRS {drs}, clutch {clutch}")
            if shift==1 or (shift,drs,clutch)==(0,0,0):
                entry["shift_gap_"+k+"_mm"]=smallest_gap(direct("Hand"+k),direct("Paddle"+k))
            if clutch==1:
                entry["clutch_gap_"+k+"_mm"]=smallest_gap(direct("Hand"+k),direct("Clutch"+k))
            if k=="R" and drs==1 and shift==0:
                entry["drs_gap_R_mm"]=smallest_gap(direct("HandR"),direct("DRSPaddleR"))
        report["actuation"].append(entry)
        assert abs(groups["PaddleR"].rotation_euler.z+.23*shift)<1e-6
        assert abs(groups["DRSPaddleR"].rotation_euler.z+.18*drs)<1e-6
        assert abs(groups["ClutchR"].rotation_euler.z+.13*clutch)<1e-6
        assert abs(groups["AnkleL"].rotation_euler.x+.178*.8)<1e-6
        assert abs(groups["PedalR"].rotation_euler.x+.079*.7)<1e-6
    for rpm in (3800,9400,9800,11000,11800,13000):
        pose(rpm=rpm)
        n=sum(shader("Shift "+str(i+1).zfill(2)).inputs["Emission Strength"].default_value>1 for i in range(15))
        report.setdefault("shift_lamps",[]).append([rpm,n])
    for q in [*scene.objects,*bpy.data.shape_keys]+[m.node_tree for m in bpy.data.materials if m.node_tree]:
        if q.animation_data:
            for driver in q.animation_data.drivers:
                if not driver.driver.is_valid:report["rig_errors"].append(q.name+" : "+driver.data_path)
    for k,v in saved.items():root[k]=v
    root.update_tag();bpy.context.view_layer.update()
    path=ROOT/"crew"/"checks"/(variant+"-clearance.json")
    path.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n")
    print("DRIVER CHECK",path,report["rig_errors"],len(report["intersections"]),flush=True)
    assert not report["rig_errors"],report["rig_errors"]
    if os.environ.get("STRICT"):assert not report["intersections"],report["intersections"]
test_crew()

