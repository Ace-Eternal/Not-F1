"""2026-12-26 · Codex。发布车三层尾翼、内外标志、双梁、液压整流罩及作动连杆。"""
section('07  •  Rear wing   /   actuator')
RW=.608
def rear(x,i,t,face=1):
    d=abs(x)/RW
    arch=.0441*ease((d-.13)/.865)
    y=.808+arch
    z=1.934+.019*ease(d)
    c=(.217,.173,.157)[i]
    h=(.022,.032,.037)[i]
    off=(0,.19,.341)[i]
    l=(0,.041,.09)[i]
    # 越过中心时微微下沉，靠端板爬升，与三片冠面的字标同形。
    bend=(.016,.014,.012)[i]
    return point(x,y+l+h*(t*.33+.67*t*t)-bend*4*t*(1-t)+face*air_thickness(t,(.016,.013,.011)[i]),z+off+c*t)
def rw_wall(s,u,v,off=0):
    y=.407+.573*v
    zmin=sample([(.407,2.095),(.43,2.086),(.508,2.04),(.596,1.993),
                 (.673,1.956),(.745,1.931),(.80,1.926),(.88,1.929),(.923,1.94),
                 (.95,1.957),(.965,1.977),(.976,2.),(.98,2.025)],y)[0]
    zmax=sample([(.407,2.301),(.458,2.321),(.586,2.389),(.692,2.445),
                 (.76,2.46),(.98,2.458)],y)[0]
    x=.613-.187*ease((.742-y)/.412)
    return point(s*(x+off),y,lerp(zmin,zmax,u))
def rwpt(s,z,h,off=0):
    return point(s*(.613-.187*ease((.742-h)/.412)+off),h,z)
hinge('RearFlap',(0,.853,2.184),(1,0,0),15.5)
for i in range(3):
    with attach('RearFlap' if i else 'Chassis'):
        element(['Swan  /  primary','Launch  /  middle flap','Launch  /  upper flap'][i],
                lambda x,t,k:rear(x,i,t,k),-RW,RW,'BWT Pink',.067 if not i else .123,True)
        def logo(u,v):
            t=[(.209,.998),(.129,.998),(.128,.809)][i]
            return rear(.994*(.5-u),i,lerp(*t,v))+point(0,.00094,0)
        o=grid('Ink  /  BWT tail '+str(i+1),'Transfer',96,29,logo,lambda p,u,v:tile('BWT aero',u,
               lerp(*[(0,.388),(.388,.738),(.738,1)][i],v)),aim=(0,1,0))
        o.visible_shadow=False
        if i==2:
            for x in (-.518,-.085,.085,.518):
                p=rear(x,1,.699);q=rear(x,2,.13,-1)
                pipe('Upper flap  /  bridge','Carbon',path([p,p.lerp(q,.55)+point(0,0,-.004),q],5),.0033,10,1.68,(0,0,1))
                rod('Bridge anchor','Steel',q-point(.005,0,0),q+point(.005,0,0),.0023,14)
            for s in sides:
                p=rear(s*.596,1,.343)
                rod('X-mode  /  spindle','Gunmetal',p-point(.018,0,0),p+point(.018,0,0),.0071,24)
for s in sides:
    suf=side(s)
    wall=surf('Swan  /  endplate '+suf,'Carbon',20,90,lambda u,v:rw_wall(s,u,v),(s,0,0))
    m=wall.modifiers.new('Laminate','SOLIDIFY');m.thickness=.009;m.offset=.0
    b=wall.modifiers.new('Radius','BEVEL');b.width=.002;b.segments=3
    def patch(u,v):
        q=.465+.244*u**1.13
        return rw_wall(s,.014+.971*u,lerp(q,.986,v),.00555)
    surf('Swan  /  ENI field '+suf,'BWT Pink',42,58,patch,(s,0,0))
    stamp('ENI ink',lambda u,v:rwpt(s,2.193-s*(u-.5)*.388,.889+.144*(v-.5),.00665),(s,0,0),52,24,suf+' outer')
    stamp('MSC',lambda u,v:rwpt(s,2.178+s*(u-.5)*.365,.671+.114*(v-.5),-.0064),(-s,.21,0),48,26,suf+' inner')
    stamp('Eurodatacar',lambda u,v:rwpt(s,2.188+s*(u-.5)*.309,.56+.027*(v-.5),-.00667),(-s,.28,0),48,9,suf+' inner')
    for z in [2.046,2.126,2.331]:
        bolt(rwpt(s,z,.764,.00483),(s,0,0),.0031,'Anodised','Endplate')
    # 后翼支撑柱由传动壳上缘向后倾斜，头部略向车头反卷。
    def stay(u,v):
        a=u*tau
        z,y=sample([(0,1.711,.538),(.29,1.811,.652),(.84,1.968,.778),
                    (.934,1.996,.801),(1.,2.036,.807)],v)
        return point(s*.069+.0061*sp(cos(a),.68),y-.022*sin(a),z+.062*sp(sin(a),.85))
    grid('Twin strut '+suf,'Carbon',30,46,stay,lambda p,u,v:(2.1*u,4.02*v),aim=(-1,0,0))
    # 端板垂直警示灯及其内置透镜。
    p0=rw_wall(s,1,.127);p1=rw_wall(s,1,.433)
    pipe('Endplate  /  loom','Anodised',[rw_wall(s,1,.127+.306*i/48) for i in range(49)],.0108,12,.78,(0,0,1))
    for j in range(12):
        p=rw_wall(s,1,.154+.0241*j)+point(0,0,.0075)
        oval('Endplate  /  lamp','Rain lens',p,(.0096,.0076,.0057),14)
        oval('Endplate  /  SMD','Rain LED',p+point(0,0,.0041),(.0042,.0044,.0024),12)
# 流线作动器壳，跟随上翼片的油缸杆独立成组。
def servo(u,v):
    t=u*tau
    z=lerp(1.939,2.134,v)
    y,r,h=sample([(0,.895,.003,.005),(.064,.9,.015,.017),(.27,.911,.023,.032),
                   (.56,.914,.025,.041),(.87,.916,.024,.042),(.974,.916,.023,.039),
                   (1.,.916,.018,.032)],v)
    return point(r*sp(cos(t),.611),y+h*sp(sin(t),.6),z)
grid('Actuator  /  full fairing','Carbon',36,40,servo,lambda p,u,v:(1.4*u,1.72*v),aim=(-1,0,0))
surf('Actuator  /  end cap','Dry carbon',48,7,lambda u,v:servo(u,1).lerp(point(0,.916,2.1346),.999*v),(0,0,1),2)
slab('Actuator  /  root','Carbon',[(1.974,.801),(2.01,.889),(2.072,.893),(2.074,.799)],0,.024,0,chamfer=.004)
# 整流罩下的短活塞通过翼片底面的摇臂驱动，顶面保留发布版连续图形。
p=point(0,.78,2.062);q=point(0,.823,2.216)
slab('Actuator  /  clevis mount','Carbon',[(2.036,.803),(2.04,.762),(2.066,.757),(2.09,.81)],0,.019,0,chamfer=.002)
def rear_ram_length(k):
    hinge_pin=origins['RearFlap']
    return hinge_pin+Matrix.Rotation(radians(k*MODEL['hinges']['RearFlap']['degrees']),3,'X')@(q-hinge_pin)-p
start=rear_ram_length(0);end=rear_ram_length(1)
hinge('RearRam',p,(1,0,0),degrees(atan2(start.y,start.z)-atan2(end.y,end.z)))
MODEL['hinges']['RearRam']['pin']=list(q)
group('RamRod',p,'RearRam')
with attach('RearRam'):
    rod('Hydraulic cylinder','Graphite',p,p.lerp(q,.495),.0101,22)
    rod('Hydraulic  /  collar','Titanium',p.lerp(q,.47),p.lerp(q,.512),.0113,20)
with attach('RamRod'):
    rod('Hydraulic  /  piston','Steel',p.lerp(q,.465),q,.0054,18)
    rod('Hydraulic  /  fork','Gunmetal',q-point(.018,0,0),q+point(.018,0,0),.0085,20)
with attach('RearFlap'):
    for s in sides:
        slab('Hydraulic  /  bell crank','Carbon',[(2.18,.842),(2.208,.811),(2.232,.815),(2.238,.852)],s*.014,.006,0,chamfer=.0016)
