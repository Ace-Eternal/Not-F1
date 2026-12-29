"""RB14 wheel. Dimensions read from the author GLB in millimetres.
The grip, carrier and face use the original contour and split normals. Fit separate
PCU-8D glass, plunger caps, detent rollers, selector dials and rear mechanisms.
"""
section("14  •  Steering wheel  /  PCU-8D")
WC=V((0,.573,-.855))
def xy(x,y,d=0):return WC+V((x,y,d))
def mm(x,y,d=0):return xy(x*.001,y*.001,d*.001)

group("SeatFrame",under="Chassis")
group("Rack",WC,"SeatFrame")
group("LCD",WC,"Rack")
controls=json.loads((art/"panels.json").read_text())
def ink(k,u,v):
    x,y,w,h=controls[k]
    return ((x+.5+(w-1)*sat(u))/2048,1-(y+.5+(h-1)*(1-sat(v)))/2048)

def square(k,x,y,z,w,h):
    quad("Silkscreen • "+k,"RB14 controls",
         mm(x-w/2,y-h/2,z),mm(x+w/2,y-h/2,z),
         mm(x+w/2,y+h/2,z),mm(x-w/2,y+h/2,z),
         lambda p,u,v:ink(k,u,v))

def clockface(k,x,y,z,r):
    c=mm(x,y,z)
    disk("Silkscreen • "+k,"RB14 controls",c,r*.001,axis=2,
         uv=lambda p,u,v:ink(k,.5+(p.x-c.x)*500/r,.5+(p.y-c.y)*500/r),
         n=steps(48,25,14))

def revolve(tag,colour,x,y,profile,n=36,flute=0):
    # (depth,radius) from the centreline to the exposed face.
    n=steps(n,max(12,n//2),max(8,n//3));points=[];faces=[]
    for i,(z,r) in enumerate(profile):
        for j in range(n):
            a=j*tau/n
            q=r-flute*(j%2)
            points.append(mm(x+q*cos(a),y+q*sin(a),z))
            if i:
                a=(i-1)*n+j;b=(i-1)*n+(j+1)%n
                faces.append((a,b,b+n,a+n))
    return mesh(tag,colour,points,faces,smooth=not flute)

def head(x,y,d,r=2.5):
    revolve("PCU • countersink","Aluminium",x,y,[(d,r),(d+.3,r),(d+.42,.64*r),(d+.15,.42*r)],20)
    disk("PCU • hex recess","Duct",mm(x,y,d+.17),r*.00049,axis=2,n=6)

def buttons():
    for s in sides:
        for x,y,left,right in [(97.8,68.7,"N","PIT"),(76.8,58.3,"−10","+1"),
                              (66.9,32,"RADIO","FAIL"),(60.3,-4.5,"BB−","BB+"),
                              (60.3,-22.3,"DRINK","REV"),(122.8,48.2,"MARK","PC")]:
            k=left if s<0 else right
            x*=s
            height=26.6 if k in ("PC","MARK") else 22.4
            r=7.6 if k in ("N","PIT") else 6.05 if k in ("PC","MARK") else 6.15
            ring=[(11,r+1.54),(height-4.7,r+1.7),(height-3.92,r+1.39),
                  (height-3.85,r+.71),(height-4.27,r+.25),(height-4.8,r-.15)]
            revolve("Control • "+k+" bezel","Forged",x,y,ring,32)
            mat=("RB14 green" if k=="N" else "White" if k in ("−10","+1") else
                 "RB14 ice" if k in ("BB−","BB+") else "Amber" if k in ("FAIL","REV","DRINK") else "Signal")
            revolve("Control • "+k+" plunger",mat,x,y,[(height-5.2,r),(height-.82,r),(height-.23,r-.26),(height,r-.76)],32)
            clockface(k,x,y,height+.016,r-.66)
        for x,y,h in [(61.8,84.4,14.5),(61.1,15.1,14.5),(77.5,74.6,14.1),(69.4,46.8,14.2)]:
            head(s*x,y,h)
        if s==1:
            square("PULL",85.25,74.67,14.74,9.4,3.7)
            square("PUSH",76.78,47.26,14.83,8.7,3.6)

def thumbrolls():
    for s in sides:
        for x,y,z,left,right in [(81.7,3.8,26.61,"BBAL","MID"),(125.1,68.7,15.3,"DIFF","TORQ")]:
            k=left if s<0 else right
            sign=s if x<100 else -s
            x*=s
            block("Thumbwheel • "+k+" recess","Duct",mm(x,y,z-5),(.013,.028,.007),.003)
            # The end numbers meet at the rear of the barrel, between detents 6 and 7.
            def point(u,v):
                a=tau*(v-.5);rad=7.08+.175*cos(24*a)
                return mm(x+(u-.5)*6.2,y+sin(a)*rad,z-4.2+cos(a)*rad)
            grid("Thumbwheel • "+k,"RB14 controls",2,steps(96,48,24),point,
                 lambda p,u,v:ink("Detent",u,(v+.54166666667)%1),aim=(0,0,1))
            for direction in sides:
                rod("Thumbwheel • bushing","Satin",mm(x+direction*3.05,y,z-4.2),
                    mm(x+direction*4.1,y,z-4.2),.00756,24)
            block("Thumbwheel • "+k+" flank","Satin",mm(x+sign*7.5,y,z-2),(.0066,.023,.004),.0015)
            square(k,x+sign*7.5,y,z+.13,5.0,18.7)
            block("Thumbwheel • index","White",mm(x-sign*6.1,y,z+.36),(.0056,.00135,.00086),.0003)

def selectors():
    for x,y,r,k in [(-27,-19.8,19.3,"TYRE"),(27,-19.8,19.3,"CHARGE"),(-42.2,-57.0,15.9,"FUEL"),
                    (0,-51.4,17.3,"DISP"),(42.2,-56.9,15.9,"MODE")]:
        revolve(k+" • backing","Satin",x,y,[(13.45,r+.15),(14.6,r+.43),(15.04,r)],40)
        clockface(k,x,y,15.09,r+.07)
        rr=8.14 if k in ("TYRE","CHARGE") else 7.03
        revolve(k+" • shaft","Black",x,y,[(15.05,rr+.64),(16.6,rr+.64),(17.28,rr),(18.18,rr+.36)],40)
        revolve(k+" • knurled dial","Graphite",x,y,[(17.48,rr+.5),(18.1,rr+.89),(25.14,rr+.89),(25.58,rr+.55)],80,.66)
        revolve(k+" • index ridge","Satin",x,y,[(25.14,rr+.58),(25.9,rr+.56),(26.08,rr-.01)],48)
        clockface("Cap"+k,x,y,26.14,rr+.07)

def screen():
    # Four seals surround a 95 x 54 mm aperture. The source mesh contains
    # a relieved lip, so the screen can sit behind the brow without clipping.
    block("PCU • display pocket","Duct",mm(0,49.75,15.66),(.1018,.0605,.0037),.0014)
    with attach("LCD"):
        quad("PCU-8D • driver page","Telemetry",mm(-47.5,22.75,17.62),mm(47.5,22.75,17.62),
             mm(47.5,76.75,17.62),mm(-47.5,76.75,17.62),lambda p,u,v:(u,v))
    for s in sides:
        block("PCU • seal","Rubber",mm(s*48.37,49.75,17.91),(.00158,.0557,.001),.00042)
        block("PCU • seal","Rubber",mm(0,49.75+s*27.76,17.94),(.0978,.00136,.001),.00041)
        for i in range(3):
            x=s*(57.38-i*.1);y=63.38+i*5.7
            revolve("PCU • flag housing","Graphite",x,y,[(17,2.41),(19.9,2.41),(20.1,2.17)],20)
            oval("PCU • flag lens",("RB14 ice","Amber","Cobalt")[i],mm(x,y,20),(.00198,.00198,.00105),steps(14,10,6))
    block("PCU • shift-light recess","Duct",mm(0,85.36,16.5),(.0942,.0073,.0048),.002)
    for i in range(15):
        x=(i-7)*6.14;y=85.73-.00046*x*x
        revolve("PCU • shift holder","Black",x,y,[(17.8,2.81),(19.48,2.81),(19.98,2.42)],20)
        key="Rev%02d"%i
        group(key,WC,"Rack")
        light="Shift "+str(i+1).zfill(2)
        material(light,("0ed379" if i<5 else "e81f38" if i<10 else "145ada"),.11,.17,coat=.32,emit=.024)
        if rig:
            drive(shader(light).inputs["Emission Strength"],"default_value",None,
                  f"0.019+3.12*min(1,max(0,(rpm-{9400+i*216})/26))",rpm="RPM")
        with attach(key):
            oval("PCU • shift optic",light,mm(x,y,19.98),(.00226,.00226,.00127),steps(16,10,6))

def back():
    # Rear quick release: black anodised sleeve, polished retaining rings,
    # removable splined connector and pierced circular mounting plate.
    revolve("Boss • taper","Forged",0,0,[(-87,18),(-78,18),(-74,19.55),(-47,19.55),(-46.2,21),(-44.2,21),(-34,14),(-19,20),(-16,27),(-11,28),(-9,23),(-3,23)],64)
    for d,r in [(-83,18.4),(-74.9,19.55),(-72,20.1),(-45.3,21.4)]:
        revolve("Boss • spring keeper","Steel",0,0,[(d-.53,r-.5),(d-.27,r),(d+.27,r),(d+.53,r-.5)],56)
    revolve("Boss • retention flange","Forged",0,0,[(-46.9,18.4),(-46.9,27.65),(-46.5,28.15),(-43.8,28.15),(-43.3,27.53),(-43.3,15.45)],80)
    revolve("Boss • machined bore","Black",0,0,[(-87,18),(-87.4,17.6),(-87.4,15.35),(-86.6,15),(-66,15),(-66,.23)],60)
    for i in range(24):
        a=i*tau/24
        rod("Boss • spline","Steel",mm(14.87*cos(a),14.87*sin(a),-85),mm(14.87*cos(a),14.87*sin(a),-69),.00058,6)
    for j in range(12):
        a=j*tau/12; x=23.84*cos(a);y=23.84*sin(a)
        rod("Boss • raised eye","Forged",mm(x,y,-47),mm(x,y,-44),.00535,18)
        disk("Boss • eye bore","Duct",mm(x,y,-47.1),.00368,axis=2,n=16,sign=-1)
        if j%2==0:
            rod("Boss • shoulder bolt","Steel",mm(x,y,-18.5),mm(x,y,-10),.003,12)
            disk("Boss • socket","Duct",mm(x,y,-18.6),.00152,axis=2,n=6,sign=-1)
    for s in sides:
        block("Clutch • adjustment housing","Satin",mm(s*9.5,-39,-13.8),(.016,.018,.022),.003)
        for j in range(5):
            rod("Clutch • depth groove","Graphite",mm(s*9.5,-39,-36+j*1.2),mm(s*9.5,-39,-35.75+j*1.2),.00654,14)
        block("Clutch • serial block","Black",mm(s*8,-67,-10),(.013,.012,.014),.002)
    # Rear legends are visible when the wheel is removed for inspection.
    quad("Backplate • production code","RB14 controls",mm(15,-73,-17.96),mm(-15,-73,-17.96),
         mm(-15,-63,-17.96),mm(15,-63,-17.96),lambda p,u,v:ink("Serial",u,v))
    block("Backplate • number pad","Black",mm(0,-68,-16),(.031,.0118,.00372),.0014)
    for s in sides:
        tag=side(s);key="Paddle"+tag
        rod("Clutch • adjuster","Aluminium",mm(s*9.5,-39,-36),mm(s*9.5,-39,-20),.0064,20)
        for x,y,z in [(57,23,-31),(53,57,-29),(44,-28,-34)]:
            rod("Switch arm • pedestal","Forged",mm(s*25,y*.68,-2),mm(s*25,y*.68,-13),.0077,18)
            rod("Switch arm • pivot body","Forged",mm(s*25,y*.68,-11),mm(s*x,y,z),.0071,16)
            if DETAIL:
                a=mm(s*(x-11),y+5,z+6)
                b=mm(s*(x-11),y+5,z+34)
                rod("Paddle • return piston","Titanium",a,b,.00189,14)
                coil=[a+V((.00305*cos(t*.48),.00305*sin(t*.48),.0001191*t)) for t in range(114)]
                pipe("Paddle • return spring","Steel",coil,.00045,5)
            rod("Switch arm • pivot dowel","Steel",mm(s*x,y-7.9,z),mm(s*x,y+7.9,z),.0033,12)
            disk("Switch arm • cap","Titanium",mm(s*x,y+7.97,z),.00371,axis=1,n=10)
        group(key,mm(s*57,23,-31),"Rack")
        with attach(key):
            block("Shift • finger blade","Carbon",mm(s*82,23,-40),(.073,.022,.008),.00296,Matrix.Rotation(s*.127,3,'Y'))
            rod("Shift • fulcrum","Black",mm(s*57,23,-31),mm(s*63,23,-39),.0068,14)
            rod("Shift • adjuster","Steel",mm(s*49,23,-39),mm(s*49,23,-43.7),.0032,12)
        group("DRSPaddle"+tag,mm(s*53,57,-29),"Rack")
        with attach("DRSPaddle"+tag):
            profile=[(45,52),(51,49),(79,49),(87,45),(114,48),(118,53),(114,58),(81,58),(71,61),(48,62)]
            slab("DRS • fingertip paddle","Carbon",[(s*x*.001,WC.y+y*.001) for x,y in profile],WC.z-.028,.0041,axis=2,chamfer=.0012)
            rod("DRS • pivot shoulder","Satin",mm(s*53,57,-33.6),mm(s*53,57,-27),.0042,14)
            disk("DRS • circlip","Steel",mm(s*53,57,-33.65),.0028,axis=2,n=10,sign=-1)
        group("Clutch"+tag,mm(s*44,-28,-34),"Rack")
        with attach("Clutch"+tag):
            profile=[(31,-15),(55,-17),(92,-35),(101,-39),(104,-47),(98,-57),(90,-61),(83,-59),(77,-48),(46,-34),(30,-33)]
            slab("Clutch • paddle","Satin",[(s*x*.001,WC.y+y*.001) for x,y in profile],WC.z-.036,.008,axis=2,chamfer=.0024)
            rod("Clutch • spool","Graphite",mm(s*40,-26,-43),mm(s*40,-26,-32),.0079,22)
            disk("Clutch • spool pin","Steel",mm(s*40,-26,-43.1),.0042,axis=2,n=10,sign=-1)
            block("Clutch • finger pocket","Rubber",mm(s*92,-49,-44),(.017,.026,.0098),.004)
            rod("Clutch • return lip","Rubber",mm(s*96,-43,-38),mm(s*104,-38,-32.2),.0047,14)
            oval("Clutch • leather contact","Leather",mm(s*104,-38,-32.2),(.0051,.0057,.00566),16)

def origin_part(island,desc,mat):
    # Preserve the actual ergonomic boundaries of the RB14. A separate UV
    # chart is chosen for each face normal, including the return into a recess.
    triangles=faces[ids==island]
    unique,rev=np.unique(triangles.flatten(),return_inverse=True)
    centers=positions[unique].astype('f')+np.array([.00073,-.590,.624],dtype='f')
    if np.max(abs(centers))>.16:raise ValueError("Mismatched steering island "+str(island))
    obj=mesh(desc,mat,[WC+V(q) for q in centers],rev.reshape(-1,3).tolist())
    obj["driver_source_island"]=island
    obj.data.normals_split_custom_set_from_vertices([convert(n) for n in normals[unique].tolist()])
    f=centers[rev.reshape(-1,3)]
    tri_n=np.abs(np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0]))
    projection=tri_n.argmax(1)
    uv=np.zeros((len(f),3,2),"f")
    if island==753:
        uv=np.array([[ink("AM",.5+x/.1316,.5-(z-.0032)/.0204) for x,y,z in tri] for tri in f],dtype='f')
    else:
        for i,axes in enumerate(((2,1),(0,2),(0,1))):
            q=projection==i
            uv[q]=f[q][:,:,axes]*(10.7 if mat=="Carbon" else 8)
    obj.data.uv_layers.new(name="Weave").uv.foreach_set("vector",np.ascontiguousarray(uv).ravel())

with attach("SeatFrame"):
    rod("Column • splined shaft","Graphite",mm(0,-11,-356),mm(0,0,-74),.0118,steps(28,16,10))
    for d,r in [(-221,24),(-209,20),(-199,17),(-124,14),(-110,15),(-99,14)]:
        rod("Column • collar","Steel" if d==-110 else "Black",mm(0,(d+74)*.039,d),mm(0,(d+84)*.039,d+10),r*.001,24)
with attach("Rack"):
    with np.load(ROOT/"work/body.npz") as srcmesh:
        positions,normals,faces,ids=[srcmesh[k] for k in ("pos","normal","faces","island")]
    for j,name,mat in [(808,"RB14 • carbon housing","Carbon"),(678,"Grip • L","Microfibre"),
                       (679,"Grip • R","Microfibre"),(680,"Control • fascia","Satin"),
                       (753,"Brow • Aston Martin","RB14 controls")]:
        origin_part(j,name,mat)
    buttons()
    thumbrolls()
    selectors()
    screen()
    back()

