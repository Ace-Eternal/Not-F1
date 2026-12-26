"""Finish the carbon brake hat, spindle, lock, cooling vanes and caliper castings."""
material('Oxide grey','535357',.52,.44)
material('Stud','77685a',.7,.32)
material('Ring satin','737177',.88,.292)
material('Pad','34302b',.27,.57)
material('Nut key','bfc9db',.94,.255)
def brakeTrim(sign,ft):
    x,z=(FX,FZ) if ft else (RX,RZ)
    name=('F' if ft else 'R')+side(sign)
    section('11  •  Carbon brakes    /    '+name)
    d=-.003 if ft else -.030
    def pt(off,r,t):return (sign*(x+off),wheel_y(ft)+r*cos(t),z+r*sin(t))
    def turned(n,m,profile,N=84):
        return grid(n+' '+name,m,N,len(profile)-1,lambda u,v:pt(*profile[round(v*(len(profile)-1))],u*tau),flip=sign>0)
    def rivet(n,m,off,r,t,size,l):
        rod(n,m,pt(off,r,t),pt(off+l,r,t),size,12)
    with attach('Spin'+name):
        # Free-floating drive tabs between the hat and disc.
        for j in range(12):
            a=(j+.5)*tau/12
            block('Hat • drive tab','Gunmetal',pt(d+.017,.077,a),(.006,.026,.015),.0022,Matrix.Rotation(a,3,'X'))
            rivet('Hat • heat shield','Stud',d+.02,.082,a,.0054,.002)
            rivet('Hat • drive bush','Black',d+.022,.082,a,.0025,.0004)
            rivet('Hat • torx','Ti oxide',d+.020,.072,a,.0027,.0014)
            # Radial fin under the domed bell.
            rod('Bell • vane','Graphite',pt(d+.020,.046,a+.054),pt(d+.02,.068,a),.0023,8)
        for r0,m in [(.045,'Bare alloy'),(.052,'Gunmetal'),(.061,'Stud'),(.089,'Graphite')]:
            b=d+(.020 if r0<.062 else .0145)
            turned('Hat • step',m,[(b-.001,r0-.0019),(b+.0006,r0-.001),(b+.001,r0+.0005),(b-.0004,r0+.0012)])
        # The axle is a hollow spindle with a keyway, coarse threads and a retaining latch.
        extent=.103 if ft else .116
        turned('Splined tube','Ring satin',[(d+.017,.049),(d+.032,.042),(d+.033,.035),(d+.04,.031),(d+.042,.023),(d+extent-.022,.023),(d+extent-.021,.0224),(d+extent-.002,.0224),(d+extent,.0204),(d+extent,.016),(d+extent-.001,.015),(d+.019,.015)][::-1],96)
        # Retain the heat-tinted bearing and through-bore even with the wheel off.
        for j in range(16):
            a=j*pi/8
            rod('Hub • serration','Graphite',pt(d+.033,.0307,a),pt(d+.041,.0267,a),.00265,7)
        def thread(u,v):
            theta=u*6*tau
            return pt(d+extent-.019+u*.016+.00131*(2*v-1),.02245+.00096*sin(v*pi),theta)
        grid('Hub • helical thread '+name,'Nut key',236,3,thread,flip=sign<0)
        for j in range(3):
            a=.33+j*tau/3
            block('Spring • retainer','Vermilion',pt(d+extent-.002,.019,a),(.0078,.004,.007),.0008,Matrix.Rotation(a,3,'X'))
        for j in range(6):
            a=tau*j/6
            rivet('Drive stud • foot','Gunmetal',d+.02,.053,a,.006,.005)
            rivet('Drive stud • pin','Ti oxide',d+.024,.053,a,.0042,.009)
            rivet('Drive stud • socket','Shadow',d+.033,.053,a,.002,.0001)
        for r0 in (.102,.111,.1218,.133,.1407):
            turned('Rotor • swept edge','Oxide grey',[(d+.01604,r0-.00022),(d+.0161,r0),(d+.01604,r0+.00022)],128)
    with attach('Camber'+name):
        base=pi/2 if ft else -pi/2
        def cast(u,v):
            a=base+.79*(u-.5)
            x0,r0=[(-.039,.133),(-.042,.137),(-.041,.166),(-.035,.177),(-.027,.18),(.028,.18),(.037,.175),(.042,.167),(.042,.139),(.039,.132),(.032,.129)][round(v*10)]
            return pt(d+x0,r0-.007*abs(2*u-1)**4,a)
        grid('Caliper • machined bridge '+name,'Graphite',42,10,cast,flip=sign<0)
        for h in (-1,1):
            a=base+.35*h
            block('Caliper • shoulder','Graphite',pt(d,.164,a),(.081,.023,.021),.0045,Matrix.Rotation(a,3,'X'))
            rivet('Caliper • bleed','Titanium',d+.039,.158,a,.004,.010)
            rivet('Caliper • cap','Black',d+.048,.158,a,.0035,.004)
            block('Friction pad','Pad',pt(d+h*.0212,.125,base),(.009,.035,.084),.003,Matrix.Rotation(base,3,'X'))
            # Plunger galleries on either side leave a 33.4 mm slot for the disc.
            for r in [.134,.15]:
                for k in [-1,0,1]:
                    ang=base+.227*k
                    block('Caliper • plunger rail','Graphite',pt(d+h*.033,r,ang),(.018,.028,.037),.005,Matrix.Rotation(ang,3,'X'))
            for k in [-1,0,1]:
                ang=base+.222*k
                for off,rad,finish in [(.025,.0126,'Rose gold'),(.0265,.0136,'Steel'),(.0276,.0118,'Black')]:
                    rivet('Plunger • seal',finish,d+h*off,.124,ang,rad,.0015*h)
        for j in range(-1,2):
            a=base+.216*j
            for off,r0,m,t in [(.041,.0151,'Gunmetal',.002),(.043,.0133,'Ring satin',.0012),(.0442,.012,'Black',.001),(.0452,.0106,'Graphite',.0013)]:
                rivet('Piston • bore',m,d+off,.134,a,r0,t)
            bolt(pt(d+.0467,.134,a),(sign,0,0),.005,'Ti oxide','Piston')
        for j in range(8):
            a=base+.077*(j-3.5)
            block('Caliper • cooling fin','Black',pt(d,.18,a),(.053,.0021,.0044),.0006,Matrix.Rotation(a,3,'X'))
for sign in sides:
    for ft in [True,False]:brakeTrim(sign,ft)
def drum(s,front):
    # Split shroud around the steering knuckle. The windows are open all
    # the way through. The invisible coarse original bowl has been removed.
    tag=('F' if front else 'R')+side(s)
    section('11  •  Carbon brakes    /    '+tag)
    out=.019 if front else -.009
    base=(-.152 if front else -.192)
    c=origins['Camber'+tag]
    def pt(d,r,t):return c+V((s*d,r*cos(t),r*sin(t)))
    with attach('Camber'+tag):
        for j in range(6):
            begin=tau*j/6+.019;end=tau*(j+1)/6-.019
            profile=[(base,.192),(base+.005,.196),(base+.013,.197),(base+.043,.1975),
                     (out-.037,.1975),(out-.012,.1971),(out,.1945),(out+.003,.192),(out+.003,.187),
                     (out+.001,.187),(out-.002,.192),(out-.012,.1945),(base+.012,.1945),(base+.003,.191),(base,.192)]
            def point(u,v):return pt(*profile[round(v*(len(profile)-1))],lerp(begin,end,u))
            grid('Shroud • vented sector '+tag,'Woven',28,len(profile)-1,point,lambda p,u,v:(u*1.51,v*2.824),flip=s>0)
            for a in [begin+.022,end-.022]:
                bolt(pt(out+.003,.19,a),(s,0,0),.00215,'Ti oxide','Shroud • button')
            for a in (begin+.009,end-.009):
                pipe('Shroud • rolled hem','Black',[pt(d,r,a) for d,r in profile[:9]],.0011,7)
        # Twin heat screens fastened at the back, clear of the moving bell.
        for k in (0,1):
            delta=base+.007*k
            grid('Shroud • back plate','Carbon',96,2,lambda u,v:pt(delta-.018*(1-v),.106+.086*v,tau*u),
                 lambda p,u,v:(u*6.19,v*.598),flip=s<0)
for s in sides:
    for ft in (True,False):drum(s,ft)
