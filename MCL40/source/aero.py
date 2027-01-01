"""2026-12-26 · Codex。前后各自的耳座、销轴和可伸缩推杆。尺寸依据原件活动片截面取样。"""
def station(x,y,z):
    # 原件未加车高的测点，毫米。
    return V((x*.001,y*.001+LIFT,z*.001))

def bearing(label,pt,r,w):
    """横向球铰的通销、预紧垫片和六角紧固端。"""
    pt=V(pt)
    vx=V((1,0,0))
    rod(label+' • pin','Steel',pt-vx*w,pt+vx*w,r,24)
    for s in sides:
        d=vx*s
        rod(label+' • washer','Ti oxide',pt+d*(w*.8),pt+d*(w*.96),r*1.35,20)
        rod(label+' • hex','Bare alloy',pt+d*(w*.94),pt+d*(w*1.04),r*.916,6)
        rod(label+' • socket','Black',pt+d*(w*1.03),pt+d*(w*1.048),r*.527,6)

def sleeve_bore(name,mat,pt,lengths,segments=24,axis=2):
    # 带内孔的折返截面，活塞芯与套管保持环隙。
    pts=[]
    for z,r in lengths:
        for i in range(segments):
            a=tau*i/segments
            d=(r*cos(a),r*sin(a),z) if axis==2 else (z,r*cos(a),r*sin(a))
            pts.append(pt+V(d))
    fs=[]
    for j in range(len(lengths)):
        a=j*segments;b=(j+1)%len(lengths)*segments
        for i in range(segments):
            v=(i+1)%segments
            fs.append((a+i,a+v,b+v,b+i))
    return mesh(name,mat,pts,fs)

def link(tag,owner,a,b,barrel,piston,gauge):
    # 固定端和活动端各有位置目标。约束只引用空目标，不让两根杆相互递归求值。
    label='Front' if tag else 'Rear'
    for stem,p,under in (('Ram',a,'Chassis'),('Rod',b,owner)):
        pin=group(label+stem+'Pin'+tag,p,under)
        pin['joint_of']=label+stem+tag
        group(label+stem+tag,p,under)
    for stem,other,p in [('Ram','Rod',a),('Rod','Ram',b)]:
        key=label+stem+tag
        target=label+other+'Pin'+tag
        obj=groups[key]
        obj['track_target']=target
        obj['length_m']=barrel if stem=='Ram' else piston
        obj['track_axis_GLTF']='+Z'
        con=obj.constraints.new('DAMPED_TRACK')
        con.name='Spherical eye'
        con.target=groups[target]
        con.track_axis='TRACK_NEGATIVE_Y'
        z=V((0,0,1));r=gauge
        with attach(key):
            if stem=='Ram':
                sleeve_bore(key+' • pressure sleeve','Gunmetal',p,[
                    (1.35*r,.89*r),(2.2*r,r),(barrel-2*r,r),(barrel-1.46*r,1.086*r),
                    (barrel-.4*r,1.086*r),(barrel-.08*r,.967*r),(barrel,.72*r),
                    (barrel-.12*r,.559*r),(1.38*r,.559*r)])
                sleeve_bore(key+' • packing gland','Ti oxide',p,
                    [(barrel-1.39*r,1.09*r),(barrel-.83*r,1.09*r),(barrel-.8*r,.97*r),(barrel-1.42*r,.97*r)])
                sleeve_bore(key+' • seal','Rubber',p,[(barrel-.15*r,.718*r),(barrel+.28*r,.718*r),
                    (barrel+.397*r,.59*r),(barrel+.397*r,.53*r),(barrel-.15*r,.53*r)])
            else:
                rod(key+' • chrome piston','Bare alloy',p+z*(1.39*r),p+z*piston,.47*r,24)
                rod(key+' • locknut','Steel',p+z*(1.36*r),p+z*(2.47*r),.813*r,6)
                rod(key+' • witness band','Tail gold',p+z*(2.5*r),p+z*(2.85*r),.51*r,18)
            w=r*(.54 if tag else .71)
            sleeve_bore(key+' • eye','Gunmetal',p,[(-w,r*1.245),(-w,r*1.576),
                (-w*.82,r*1.674),(w*.82,r*1.674),(w,r*1.576),(w,r*1.245)],32,0)
    groups[label+'Ram'+tag]['free_length_m']=(a-b).length

def make_actuators():
    section('04B  •  Front flap links')
    for s in sides:
        t=side(s)
        a=station(s*56,331,-2526)
        b=station(s*81,222.5,-2525.4)
        # 连接耳以原鼻锥下表面为上界，下端连接第二层翼片的加强区。
        with attach('Chassis'):
            for side_ear in sides:
                x=a.x+side_ear*.00404
                rod('Front • upper clevis '+t,'Gunmetal',(x,a.y,a.z),(x,a.y+.028,a.z-.002),.00262,14,flat=.442,ref=(1,0,0))
            bearing('Front • upper pivot '+t,a,.00214,.00546)
        with attach('FrontFlap'+t):
            oval('Front • carbon doubler '+t,'Carbon',(b.x,b.y-.008,b.z),(.011,.0028,.0072),20)
            for side_ear in sides:
                x=b.x+side_ear*.00402
                rod('Front • lower fork '+t,'Alloy clevis',(x,b.y-.01,b.z),(x,b.y,b.z),.00282,14,flat=.48,ref=(1,0,0))
            bearing('Front • lower pivot '+t,b,.00215,.00552)
        link(t,'FrontFlap'+t,a,b,.078,.070,.0023)
    section('06B  •  Straight mode linkage')
    a=station(0,955,1992)
    b=station(0,830,2092)
    with attach('Chassis'):
        for s in sides:
            x=s*.0062
            arm=slab('Rear • actuator fork','Alloy clevis',
                [(z*.001,y*.001+LIFT) for y,z in ((925,1951),(963,1954),(969,1971),
                  (961,1994),(956,1999),(950,1995),(942,1978))],x,.0039,0,chamfer=.00088)
            arm['mechanism']='Rear • fixed'
        bearing('Rear • actuator shaft',a,.0045,.00951)
        block('Rear • slot limiter','Gunmetal',station(0,800,2053),(.008,.012,.013),.00235)
    with attach('RearFlap'):
        oval('Rear • load spreader','Carbon',station(0,816.83,2092),(.0182,.0036,.012),28)
        for s in sides:
            x=s*.00578
            slab('Rear • pull ear','Ti oxide',
                 [(z*.001,y*.001+LIFT) for y,z in ((816,2082),(826,2085),(833,2088),
                  (835,2091),(834,2095),(830,2098),(817,2101))],x,.00315,0,chamfer=.00064)
        bearing('Rear • hinge pin',b,.00315,.00894)
    link('','RearFlap',a,b,.0834,.0845,.00392)
material('Alloy clevis','555462',.78,.257)
make_actuators()
bpy.context.view_layer.update()
