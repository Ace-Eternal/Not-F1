"""保持原有控制面板、标字和轮廓，在对应的实测位置叠加可活动件。"""
section('14  •  Steering wheel and displays')
with attach('Rack'):
    block('Display • gasket','Black',(0,.62,-.5708),(.098,.058,.0034),.0016)
with attach('LCD'):
    quad('W17 • live screen','Telemetry',(-.042,.5919,-.56834),(.042,.5919,-.56834),
         (.042,.64903,-.56724),(-.042,.64903,-.56724),lambda p,u,v:(u,v))
with attach('Rack'):
    led=np.load(ROOT/'work/28.npz')
    for i in range(15):
        v=led['pos'][np.unique(led['tri'][led['index']==i])]
        p=V((v.min(0)+v.max(0))*.5)+V((0,LIFT,.0007))
        rod('Shift • lens seat','Black',p-V((0,0,.0015)),p,.0028,16)
        with attach(f'Rev{i:02}'):
            oval('Shift • lens','Mint' if i<5 else 'Rain' if i<10 else 'Tint',p,(.00219,.00219,.00161),14)
    for j in range(3):
        x=.0382*(j-1)
        for k in range(20):
            a=tau*k/20
            p=V((x+.00826*sin(a),.558+.00826*cos(a),-.5655))
            rod('Rotary • knurl',['Tail gold','Teal','Steel'][j],p,p+V((0,0,.005)),.00048,6)
        bolt((x,.558,-.5603),(0,0,1),.0013,'Steel','Rotary • axle')
    for s in sides:
        point=xy(s*.06885,.022,-.03129)
        rod('Paddle • pivot','Titanium',point+V((0,-.014,0)),point+V((0,.014,0)),.00365,16)
        with attach('Paddle'+side(s)):
            block('Shift • blade','Carbon',xy(s*.090,.022,-.0384),(.062,.019,.0048),.00185,Matrix.Rotation(s*.17,3,'Y'))
            rod('Shift • linkage','Gunmetal',point,xy(s*.080,.022,-.036),.0038,14)
            for i in range(7):
                x=.096+.003*i
                rod('Shift • traction','Rubber',xy(s*x,.016,-.0415-.17*(x-.09)),xy(s*x,.028,-.0415-.17*(x-.09)),.00069,7)
        for y in (.593,.638):
            hit=surface(21,(s*.056,y,-.574),(0,0,1))
            if hit:bolt(hit[0],hit[1],.0016,'Gunmetal','Dash • captive screw')
    p=xy(.089,.037,.024)
    group('AeroButton',p,'Rack')
    rod('Aero • socket','Black',p-V((0,0,.012)),p-V((0,0,.002)),.0085,26)
    with attach('AeroButton'):
        rod('Aero • thumb switch','Teal',p-V((0,0,.005)),p,.0068,26)
        disk('Aero • contact','Enamel',p+V((0,0,.0001)),.0039,axis=2,n=24)
    for s in sides:
        for j in range(2):
            plug=V((s*(.034+j*.012),.565,-.658))
            route=[plug,(s*.056,.550,-.678),(s*.043,.531,-.691),(s*.027,.556,-.706)]
            pipe('Quick release • CAN loom','Enamel' if j else 'Teal',path(route,5),.0025,10)
            rod('Loom • ferrule','Titanium',plug,plug+V((0,0,.016)),.0041,12)
            for a in range(3):
                rod('Loom • strain relief','Rubber',plug+V((0,0,.002+a*.003)),plug+V((0,0,.003+a*.003)),.00451,12)
