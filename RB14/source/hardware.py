"""Suspension, brake hardware, rear light, exhaust and hydraulic linkage."""
import json
material('Anodised','262832',.77,.255,coat=.12)
material('Inconel straw','a99267',.79,.33)
material('Hot oxide','5b507d',.86,.285)

material('Dark lens','420b15',.23,.23,coat=.32)
links=json.loads((SRC/'links.json').read_text())
def bolt(p,axis=(0,1,0),r=.0037,mat='Steel',label='Titanium fastener'):
    p=V(p);a=V(axis).normalized()
    rod(label+' | collar','Black',p-a*r*.32,p+a*r*.09,r*1.25,16)
    rod(label+' | cap',mat,p+a*r*.08,p+a*r*.2,r,16)
    rod(label+' | hex','Duct',p+a*r*.195,p+a*r*.21,r*.52,6)
def joint(pt,axis,r):
    a=V(axis).normalized()
    oval('Rose joint • spherical bearing','Graphite',pt,(r,r,r),14)
    rod('Rod end • captive stud','Titanium',pt-a*r,pt+a*r,r*.6,14)
    bolt(pt+a*r,a,r*.54)
def motion(o,A,B,key):
    # Native-scene endpoint deformation. The same pickups drive the in-game arms.
    if os.getenv('RIG','1')!='1' or key.startswith('KingR'):return
    o.shape_key_add(name='Basis')
    shaft=B-A
    axis=origins[key]
    if key=='RearFlap':
        expr='.625*v';params={'v':'Aero'};rot='X'
    else:
        expr='-atan(tan(v*pi/180)/(1-('+str(float(axis.x))+')*tan(v*pi/180)/3.55))';params={'v':'Steer'};rot='Y'
    for label,trig,angle in [('Sine','sin',pi/2),('Cosine','cos',pi)]:
        k=o.shape_key_add(name=label);k.slider_min=-1;k.slider_max=2
        basis=B-axis;delta=Matrix.Rotation(angle,3,rot)@basis-basis
        if label=='Sine':delta-=.5*(Matrix.Rotation(pi,3,rot)@basis-basis)
        for v in k.data:
            q=V((v.co.x,v.co.z,-v.co.y));u=sat((q-A).dot(shaft)/shaft.length_squared)
            v.co+=V(convert(delta))*u
        drive(k,'value',None,('sin('+expr+')' if label=='Sine' else '.5*(1-cos('+expr+'))'),**params)
for label,(a,b,end) in links.items():
    A,B=V(a),V(b);axis=(B-A).normalized();drs=end=='RearFlap'
    section('12  •  Hydraulic actuator' if drs else '11  •  Suspension   /   '+end[-2:])
    group(label,under='Chassis')
    with attach(label):
        if drs:
            pieces=[rod('DRS • cylinder','Anodised',A,A.lerp(B,.585),.0089,24),
                    rod('DRS • piston','Steel',A.lerp(B,.54),B,.0042,24)]
            for u in [.092,.147,.435,.515,.565]:
                pieces.append(rod('DRS • wiper ring','Titanium',A.lerp(B,u),A.lerp(B,u+.021),.0093,24))
        else:
            i=int(label[-2:])
            radius=[.024,.023,.028,.025,.012,.015,.015][i-1]
            pieces=[pipe(['Upper wishbone • leading','Upper wishbone • trailing','Lower wishbone • leading','Lower wishbone • trailing','Push / pull rod','Toe link','Driveshaft'][i-1],'Carbon',
                    [A.lerp(B,t) for t in [0,.028,.09,.48,.86,.955,1]],[radius*x for x in [.55,.83,1,1.02,1,.81,.55]],20,flat=[.345,.35,.325,.35,.74,.55,1][i-1])]
            for st in [.015,.943]:
                if i>=5:
                    pieces.append(rod('Shaft • swaged sleeve','Anodised',A.lerp(B,st),A.lerp(B,st+.043),radius*.92,18))
                    pieces.append(rod('Shaft • locking nut','Titanium',A.lerp(B,st+.011),A.lerp(B,st+.025),radius*.98,6))
        for piece in pieces:motion(piece,A,B,end)
    joint(A,(1,0,0) if drs else (0,1,0),.009 if drs else .013)
    with attach(end):
        joint(B,(1,0,0) if drs else (0,1,0),.008 if drs else .013)
        if drs:
            for sign in sides:
                rod('DRS • clevis','Anodised',(sign*.006,.91,2.167),(sign*.006,.894,2.194),.007,14)
        else:
            centre=origins[end];s=1 if centre.x>0 else -1
            target=V((centre.x-s*(.169 if end[4]=='F' else .219),max(.27,min(.455,B.y)),centre.z))
            rod('Upright • lug','Graphite',B,target,.012,14)
section('12  •  Rear wing and hinges')
for sign in sides:
    rod('DRS • hinge','Anodised',(sign*.445,.9598,2.239),(sign*.464,.9598,2.239),.008,24)
    bolt((sign*.464,.9598,2.239),(sign,0,0),.0054)
    for tip in [.142,.146,.150]:
        rod('DRS • bearing sleeve','Graphite',(sign*(.30+tip),.9598,2.239),(sign*(.303+tip),.9598,2.239),.009,20)
section('13  •  Stop lamp and lens array')
block('Rain • carrier','Anodised',(0,.48,2.368),(.074,.109,.012),.004)
block('Rain • reflector','Dark lens',(0,.48,2.375),(.067,.1,.003),.001)
for j in range(5):
    for i in range(3):
        x,y=(i-1)*.0205,.48+(j-2)*.0195
        rod('Rain • bezel','Graphite',(x,y,2.376),(x,y,2.378),.009,20)
        oval('Rain • Fresnel lens','Ruby',(x,y,2.378),(.0083,.0083,.003),16)
        oval('Rain • LED','Rain',(x,y,2.3795),(.0059,.0059,.0028),16)
for sign in sides:
    for v in [-1,1]:bolt((sign*.033,.48+v*.05,2.375),(0,0,1),.0022)
drive(shader('Rain').inputs['Emission Strength'],'default_value',None,'.25+7*v',v='Brake')
section('14  •  Rotor cooling and caliper clamps')
for s in sides:
    for front in [True,False]:
        tag=('F' if front else 'R')+side(s)
        c=origins['Spin'+tag];w=.1525 if front else .2025;b=w-.095
        def pt(d,r,a):return c+V((s*d,r*cos(a),r*sin(a)))
        with attach('Spin'+tag):
            def rotor(u,v):
                d,r=[(b-.022,.128),(b-.022,.136),(b-.021,.139),(b-.018,.1395),(b+.008,.1395),(b+.011,.137),(b+.011,.132)][round(v*6)]
                return pt(d,r,u*tau)
            grid('Rotor • carbon ceramic shoulder','Brake',112,6,rotor,flip=s>0)
            for j in range(72):
                a=j*tau/72
                for k in [-1,1]:
                    p=pt(b-.005+k*.006,.1397,a+.014*k)
                    normal=V((0,cos(a+.014*k),sin(a+.014*k)))
                    rod('Rotor • cooling bore','Shadow',p-normal*.001,p,.0033,7)
            for j in range(10):
                a=j*tau/10
                bolt(pt(b+.011,.071,a),(s,0,0),.0042)
        with attach('King'+tag):
            for k in [-1,0,1]:
                y=k*.027
                rod('Caliper • piston','Anodised',c+V((s*(b+.025),y,.108)),c+V((s*(b+.036),y,.108)),.013,20)
                bolt(c+V((s*(b+.036),y,.108)),(s,0,0),.004)
            for i in [0,1]:
                pathpts=[c+V((s*(b-.025),.053,.106+i*.009)),c+V((s*(b-.053),.068,.094+i*.008)),c+V((-s*w,.081,.027+i*.009)),c+V((-s*(w+.02),.086,.004))]
                pipe('Brake • braided line','Satin',path(pathpts,6),.0029,10)
section('15  •  Machined bells and stub axles')
for sign in sides:
    for front in [True,False]:
        tag=('F' if front else 'R')+side(sign);w=.1525 if front else .2025
        hub=origins['Spin'+tag];d=w-.095
        def point(ax,r,a):return hub+V((sign*ax,r*cos(a),r*sin(a)))
        def turned(title,key,profile,n=88):
            def samplepoint(u,v):
                offset,r=profile[round(v*(len(profile)-1))]
                return point(d+offset,r,tau*u)
            return grid(title+' '+tag,key,n,len(profile)-1,samplepoint,flip=sign>0)
        with attach('Spin'+tag):
            turned('Hub • ventilated bell','Graphite',[(-.027,.036),(-.018,.061),(.005,.078),(.012,.078),(.016,.072),(.018,.061),(.028,.052),(.032,.046),(.033,.037),(.025,.034),(.018,.022),(.008,.019),(-.027,.036)][::-1])
            turned('Stub axle • spindle','Steel',[(.013,.034),(.032,.033),(.037,.028),(.042,.023),(.066,.021),(.069,.019),(.069,.014),(.067,.013),(.01,.013)][::-1])
            turned('Rotor • centre pilot','Titanium',[(.032,.033),(.034,.036),(.034,.042),(.032,.045)])
            turned('Bell • locating shoulder','Black',[(.014,.068),(.017,.071),(.016,.074)])
            for j in range(12):
                a=tau*j/12
                rod('Bell • cooling rib','Anodised',point(d+.031,.043,a),point(d+.016,.065,a+.055),.0037,9)
                rod('Bell • retaining screw','Steel',point(d+.015,.068,a),point(d+.019,.068,a),.0042,12)
                rod('Bell • keyway','Black',point(d+.019,.068,a),point(d+.0194,.068,a),.0022,6)
            for j in range(6):
                a=tau*(j+.5)/6
                rod('Wheel • drive bush','Titanium',point(d+.027,.045,a),point(d+.048,.045,a),.0054,18)
                rod('Wheel • drive key','Shadow',point(d+.048,.045,a),point(d+.0483,.045,a),.003,8)
            def screw(u,v):return point(d+.043+u*.021+.00145*(v-.5),.0219+.0011*sin(v*pi),u*tau*8)
            grid('Axle • rolled thread','Titanium',320,4,screw,flip=sign<0)
            disk('Axle • centre','Duct',point(d+.012,0,0),.014,axis=0,n=36,sign=sign)
        with attach('Carrier'+tag):
            for j in range(9):
                a=tau*j/9
                p0=point(w-.043,.051,a)
                for sg in sides:
                    pipe('OZ • spoke fillet','Graphite',[p0,point(w-.041,.057,a+.13*sg),point(w-.039,.064,a+.18*sg),point(w-.038,.067,a+.29*sg)],[.009,.007,.005,.002],10)
                rod('OZ • spoke spine','Graphite',point(w-.031,.095,a),point(w-.022,.153,a),.0042,10,flat=.73,ref=(0,-sin(a),cos(a)))
section('16  •  Exhaust system')
for s in [-1,0,1]:
    centre=V((s*.07798,.592 if s else .61995,1.9895 if s else 2.0052))
    rr=.02024 if s else .0509
    def tube(offset,r,a):return centre+V((r*sin(a),r*cos(a)+offset*.146,offset-.151*r*cos(a)))
    for start,finish,metal in [(-.101,-.066,'Inconel'),(-.066,-.047,'Hot oxide'),(-.047,-.028,'Inconel straw'),(-.028,-.009,'Inconel'),(-.009,-.004,'Titanium'),(-.004,.001,'Steel')]:
        grid('Wastegate • tempered steel' if s else 'Exhaust • heat band',metal,80,2,lambda u,v:tube(lerp(start,finish,v),rr+.00068,tau*u),flip=True)
    grid('Exhaust • rolled lip','Titanium',80,9,lambda u,v:tube(.0006+.00135*sin(tau*v),rr+.00115*cos(tau*v),tau*u))
    grid('Exhaust • bore','Duct',80,3,lambda u,v:tube(-.122*v,rr-.0011,tau*u))
    for i in range(2):
        grid('Exhaust • weld seam','Inconel straw',96,6,lambda u,v:tube(-.068-.023*i+.0012*sin(tau*v),rr+.001+.00064*cos(tau*v)+.00016*sin(32*tau*u),tau*u))
section('17  •  Broadcast and telemetry')
for s in sides:
    front=s<0;z=.101 if front else .203
    n=V((0,0,-1 if front else 1))
    eye=V((s*.107,1.132,z))
    for r,off,mt in [(.014,.003,'Anodised'),(.011,.0036,'Steel'),(.010,.004,'Black'),(.0083,.0044,'Glass'),(.0075,.0047,'Violet')]:
        rod('FOM • optics',mt,eye,eye+n*off,r,32)
    for dx in [-1,1]:
        bolt(eye+V((dx*.015,0,0)),n,.00165)
    for j in range(3):
        bolt((s*(.391+j*.062),.811,-.542),(0,1,0),.002)
if disrupt:
    section('13  •  Silverstone rain light surround')
    for s in sides:
        block('Rain • fluorescent surround','Beacon',(s*.039,.48,2.374),(.006,.105,.016),.001)
    block('Rain • fluorescent base','Beacon',(0,.426,2.374),(.083,.006,.016),.001)
    section('18  •  Silverstone upper mirror feet')
    for s in sides:
        # The launch bracket is secured to the upper tub surface. The race
        # variant retains the side-mounted foot of the season mesh.
        block('Mirror • top plate','Carbon',(s*.248,.676,-.545),(.031,.007,.081),.0027)
        for z in [-.574,-.516]:
            bolt((s*.238,.680,z),r=.00235)
