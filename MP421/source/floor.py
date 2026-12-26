section('05  •  Floor, diffuser and bargeboards')
tray=[(.105,-1.198),(.17,-1.048),(.245,-.71),(.413,-.577),(.669,-.456),(.697,-.418),(.703,-.345),(.703,.954),(.694,1.057),(.534,1.118),(.466,1.152),(.439,1.32),(.378,1.43),(.25,1.53)]
slab('Stepped floor • outer shell','Carbon',tray+[(-x,z) for x,z in tray[::-1]],.079,.029,1,chamfer=.006)
slab('Reference plane','Carbon',[(-.153,-1.24),(.153,-1.24),(.156,1.485),(-.156,1.485)],.055,.033,1,chamfer=.006)
slab('Jabroc wear plank','Plank',[(-.132,-1.179),(-.11,-1.254),(.11,-1.254),(.132,-1.179),(.132,1.48),(-.132,1.48)],.034,.01,1,chamfer=.003)
slab('Front splitter • keel','Carbon',[(-1.18,.06),(-1.05,.162),(-.813,.161),(-.653,.06)],0,.041,chamfer=.004)
for z in [-1.12,-.84,-.152,.626,1.355]:
    disk('Skid • titanium','Titanium',(0,.0287,z),.045,axis=1,sign=-1)
for s in sides:
    seam('Floor • plate edge','Graphite',[(s*x,.09,z) for x,z in tray],.0035)
    def board(u,v):
        z=-1.184+.702*u+.034*v
        y=.096+(.20-.031*u-.118*ease((u-.657)/.32))*v
        return V((s*(.322+.339*u+.057*sin(pi*u)+.006*v),y,z))
    grid('Bargeboard • waisted turning vane','Silver',steps(64,39,22),steps(20,12,6),board,aim=(s,0,0))
    for v in (0,1):
        pipe('Bargeboard • folded radius','Silver',[board(i/40,v) for i in range(41)],.0043,7)
    for u in (0,1):
        rod('Bargeboard • end','Steel',board(u,0),board(u,1),.003,7)
    grid('Bargeboard • foot','Carbon',40,6,lambda u,v:board(u,0)+V((s*(v-.5)*.096,.008*v*v,0)),aim=(0,1,0))
    for u in (.179,.678):
        p=board(u,.388)
        rod('Bargeboard • mounting pin','Graphite',(s*.178,p.y,p.z),p,.008,7);rivet(p,0,s)
    for j in range(2):
        grid('Front • turning cascade','Carbon',24,9,lambda u,v:(s*(.216+.062*j+.077*u*u),.074+.183*v,-1.293+.358*u+.047*j),aim=(s,0,0))
    for z in (-.303,.041,.468,.722,.988):rivet((s*.675,.094,z),r=.0043)
    # Centre expansion channel and two lateral tunnels each side.
    def ramp(u,v):
        return V((s*u*(.409+.077*v),.079+.134*v**1.56+.043*(1-ease((u-.24)/.098))*v,1.197+.672*v))
    grid('Diffuser • kick','Carbon',steps(51,29,15),24,ramp,aim=(0,1,0))
    for u in (.276,.623,.993):
        grid('Diffuser • strake','Carbon',28,6,lambda a,v:ramp(u,a).lerp(V((s*u*(.409+.077*a),.044+.061*a*(u>.3),1.197+.672*a)),v),aim=(s,0,0))
        pipe('Diffuser • edge','Satin',[ramp(u,i/32) for i in range(33)],.0042,7)
    grid('Diffuser • roof trailing edge','Carbon',43,5,lambda u,v:ramp(u,1)+V((0,.017*v,.015*v)),aim=(0,1,0))
section('08  •  Gearcase and rear impact structure')
case=[(.808,.232,.38,.1),(1.19,.184,.429,.116),(1.382,.128,.497,.142),(1.52,.119,.442,.166),(1.724,.079,.4,.218),(1.918,.05,.348,.248)]
def crash(u,v):
    z=.808+u*1.11;w,t,b=sample(case,z)
    return (w*sp(cos(v*tau),.62),(t+b)*.5+(t-b)*.5*sp(sin(v*tau),.6),z)
grid('Gearbox • carbon shroud','Carbon',steps(68,45,19),steps(48,32,16),crash,planeUV(0),aim=(-1,0,0))
block('Rain light • cast surround','Satin',(0,.299,1.928),(.109,.16,.044),.01)
block('Rain light • reflector','Ruby',(0,.299,1.95),(.091,.135,.014),.006)
for i in range(3):
    for j in range(5):
        p=((i-1)*.027,.246+.026*j,1.959)
        oval('Rain • lens','Rain',p,(.0119,.0119,.007),steps(16,10,6))
for s in sides:
    rivet((s*.044,.371,1.953),2);rivet((s*.044,.231,1.953),2)
    for i in range(2):
        a=V((s*.048,.364,1.468+.143*i));b=V((s*.217,.47,1.464+.097*i))
        rod('Rear • damper','Steel',a,b,.015,12)
        rod('Rear • damper barrel','Graphite',a,a.lerp(b,.64),.024,14)
        if DETAIL:
            for j in range(7):rod('Damper • thread','Titanium',a.lerp(b,j*.05),a.lerp(b,.032+j*.05),.025,12)
pipe('Jack lug • red handle','Signal',path([(-.028,.34,1.945),(-.017,.416,1.942),(0,.433,1.939),(.017,.416,1.942),(.028,.34,1.945)]),.005)
