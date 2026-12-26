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
        turned('Splined tube','Ring satin',[(d+.017,.049),(d+.032,.042),(d+.033,.035),(d+.04,.031),(d+.042,.023),(d+.061,.0224),(d+.063,.0204),(d+.063,.016),(d+.062,.015),(d+.019,.015)][::-1],96)
        # Retain the heat-tinted bearing and through-bore even with the wheel off.
        for j in range(16):
            a=j*pi/8
            rod('Hub • serration','Graphite',pt(d+.033,.0307,a),pt(d+.041,.0267,a),.00265,7)
        def thread(u,v):
            theta=u*6*tau
            return pt(d+.043+u*.016+.00131*(2*v-1),.02245+.00096*sin(v*pi),theta)
        grid('Hub • helical thread '+name,'Nut key',236,3,thread,flip=sign<0)
        for j in range(3):
            a=.33+j*tau/3
            block('Spring • retainer','Vermilion',pt(d+.0607,.019,a),(.0078,.004,.007),.0008,Matrix.Rotation(a,3,'X'))
        for j in range(6):
            a=tau*j/6
            rivet('Drive stud • foot','Gunmetal',d+.02,.053,a,.006,.005)
            rivet('Drive stud • pin','Ti oxide',d+.024,.053,a,.0042,.012)
            rivet('Drive stud • socket','Shadow',d+.036,.053,a,.002,.0001)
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
            block('Caliper • shoulder','Graphite',pt(d,.152,a),(.081,.044,.024),.006,Matrix.Rotation(a,3,'X'))
            rivet('Caliper • bleed','Titanium',d+.039,.158,a,.004,.010)
            rivet('Caliper • cap','Black',d+.048,.158,a,.0035,.004)
            block('Friction pad','Pad',pt(d+h*.021,.125,base),(.009,.035,.066),.003,Matrix.Rotation(base,3,'X'))
        for j in range(-1,2):
            a=base+.216*j
            for off,r0,m,t in [(.041,.0151,'Gunmetal',.002),(.043,.0133,'Ring satin',.0012),(.0442,.012,'Black',.001),(.0452,.0106,'Graphite',.0013)]:
                rivet('Piston • bore',m,d+off,.153,a,r0,t)
            bolt(pt(d+.0467,.153,a),(sign,0,0),.005,'Ti oxide','Piston')
        for j in range(8):
            a=base+.077*(j-3.5)
            block('Caliper • cooling fin','Black',pt(d,.18,a),(.053,.0021,.0044),.0006,Matrix.Rotation(a,3,'X'))
for sign in sides:
    for ft in [True,False]:brakeTrim(sign,ft)
