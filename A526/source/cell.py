"""2026-12-26 · Codex。座舱围边、软质护肩、粉色 Halo 及悬臂式后视镜。"""
section('02  •  Cockpit   /   coaming and mirrors')
# 外壁、上边沿、座舱口和头枕断面。
CELL=[
 (-.823,.257,.692,.143,.647),(-.793,.264,.693,.163,.644),
 (-.717,.273,.69,.179,.647),(-.60,.287,.687,.19,.646),
 (-.47,.302,.684,.198,.645),(-.365,.318,.685,.206,.65),
 (-.314,.321,.705,.209,.656),(-.271,.323,.741,.209,.694),
 (-.222,.323,.795,.209,.746),(-.138,.321,.819,.202,.761),
 (-.025,.313,.829,.176,.775),(.053,.303,.834,.14,.786),
 (.128,.288,.829,.085,.79),(.219,.274,.82,.036,.782),
 (.343,.265,.816,.003,.763),(.457,.257,.797,.003,.733),
 (.525,.243,.768,.003,.710),(.598,.213,.727,.003,.684),
 (.634,.194,.698,.003,.665)]
def rail(s,z,t):
    w,h,a,c=sample(CELL,z)
    lower=.532-.08*ease((z+.8)/.38)+.061*ease((z+.32)/.5)
    # 先从进气道下边缘向上，再扫过头枕顶部至内侧缓冲垫。
    k=sample([(0,w-.064,.066),(.12,w-.027,.224),(.28,w-.009,lower),
              (.42,w-.002,h-.097),(.52,w,h-.062),
              (.61,w-.006,h-.027),(.69,w-.018,h-.009),
              (.77,w-.034,h-.002),(.84,(w+a)*.5,h),
              (.91,a+.012,h-.004),(.97,a+.002,h-.013),(1,a,c)],t)
    return point(s*k[0],k[1],z)
def shoulder_seam(z):
    return .299+.044*exp(-((z+.174)/.119)**2)-.022*exp(-((z-.071)/.09)**2)
def collar_split(z):
    return sample([(-.47,.596),(-.378,.608),(-.316,.637),(-.276,.602),(-.226,.533),
                   (-.157,.504),(-.119,.48),(-.084,.438),(-.025,.410),(.042,.395),
                   (.194,.389),(.355,.381),(.468,.408),(.533,.451),(.58,.461)],z)[0]
for s in sides:
    suf=side(s)
    def flank(u,v):
        z=lerp(-.822,.634,u)
        return rail(s,z,lerp(0,shoulder_seam(z),v))
    def sill(u,v):
        z=lerp(-.822,.634,u)
        return rail(s,z,lerp(shoulder_seam(z),1,v))
    surf('Cell  /  bare flank '+suf,'Carbon',98,17,flank,(s,0,0))
    surf('Detachable collar '+suf,'Bleu Alpine',steps(184,120,72),42,sill,(s,1,0))
    def inside(u,v):
        z=lerp(-.819,.157,u)
        p=rail(s,z,1)
        return point(p.x-s*.008*sin(pi*v),lerp(.222,p.y,v),z)
    surf('Cockpit  /  inset skin '+suf,'Dry carbon',66,12,inside,(-s,0,0))
    edge('Sill  /  neoprene welt','Black',lambda u:rail(s,lerp(-.816,.093,u),.986),.0065,72,12)
    pad=path([(s*.194,.641,-.368),(s*.196,.665,-.292),(s*.192,.714,-.234),
              (s*.179,.739,-.139),(s*.156,.745,-.043),(s*.102,.748,.01),(s*.02,.748,.024)],9)
    pipe('Head surround  /  energy foam '+suf,'Microfibre',pad,.029,24,1.65)
    def linepoint(z):
        return rail(s,z,collar_split(z))+V((s*.00058,.00027,0))
    crease(lambda u:linepoint(lerp(-.447,.577,u)),142,.00103)
    for z in [-.374,-.261,-.155,-.03,.162,.362,.502]:
        t=collar_split(z)-(.031 if z<-.219 else .048 if z<0 else .013)
        p=rail(s,z,t)
        normal=V((s,.34 if t>.515 else .07,0)).normalized()
        bolt(p,normal,.00397,'Aluminium','Dzus  /  collar')
    for z in (-.701,-.388,.517):
        crease(lambda u:rail(s,z,lerp(.35,.95,u)),36,.00088)
    for key,z,w,j,h in [('Castore',-.125,.064,.583,.115),('MODO',.046,.194,.553,.154),('Avature',.339,.259,.558,.098)]:
        stamp(key,lambda u,v:rail(s,z-s*(u-.5)*w,j+(v-.5)*h)+V((s*.00084,.00051,0)),(s,.26,0),32,12,suf)
    stamp('BWT collar',lambda u,v:rail(s,-.284+.079*(v-.5),.81-s*(.5-u)*.171)+V((s*.00045,.00108,0)),(0,1,0),28,28,suf)
    stamp('Mobilize',lambda u,v:rail(s,-.087-s*(u-.5)*.194,.905+(v-.5)*.052)+V((s*.00007,.00085,0)),(0,1,0),32,8,suf)
    # 两面镜壳都保留前缘铭文和背后独立镜面。
    x=s*.611
    z=-.674
    pipe('Mirror  /  horizontal spar','Carbon',[(s*.207,.703,-.741),(s*.352,.702,-.729),(x,.703,z)],.011,16,.37)
    pipe('Mirror  /  stand','Carbon',path([(s*.568,.648,-.622),(s*.571,.704,z),(s*.587,.722,z)]),.011,16,.58,(0,0,1))
    rod('Mirror  /  stake','Anodised',(s*.221,.691,-.739),(s*.221,.726,-.739),.005,16)
    def mirror(u,v):
        a=tau*u
        b=pi*(v-.5)*.999
        return point(x+.091*sp(cos(a),.57)*sp(cos(b),.53),.742+.0351*sp(sin(a),.61)*sp(cos(b),.50),z+.0455*sp(sin(b),.57))
    grid('Mirror housing '+suf,'Carbon',56,26,mirror,lambda p,u,v:(u*3.66,v*1.04),aim=(-1,0,0))
    def glass(u,v):
        a=tau*u
        return point(x+.082*sp(cos(a),.51)*v,.742+.0274*sp(sin(a),.527)*v,z+.0459+.00165*(1-v*v)+.0004*s*v*cos(a))
    surf('Mirror glass '+suf,'Silvered mirror',52,6,lambda u,v:glass(u,.001+.999*v),(0,0,1),2)
    edge('Mirror  /  seal','Anodised',lambda u:glass(u,1),.0027,58,9)
    stamp('R5',lambda u,v:point(x+.129*(.5-u),.740+.010*(v-.5),z-.0461+.0024*(2*u-1)**4),(0,0,-1),20,3,suf)
    stamp('CATO',lambda u,v:point(x+.095*(.5-u),.778-.0010*(2*u-1)**4-.0004*(2*v-1)**2,z+.030*(v-.5)),(0,1,0),16,8,suf)

# 座舱前隔板和底部封板。
block('Instrument bulkhead','Black',(0,.436,-.84),(.453,.476,.047),.022)
surf('Instrument  /  return skin','Dry carbon',76,12,
     lambda u,v:nose_cross(-.807,pi*(2*u-1)).lerp(point(0,.433,-.837),v*.999),(0,0,1),2)
block('Footwell  /  heel plate','Carbon',(0,.209,-.401),(.453,.04,.926),.018)
block('Fuel cell separator','Dry carbon',(0,.439,.104),(.444,.52,.097),.023)
oval('Seat  /  head pad','Microfibre',(0,.695,.011),(.146,.108,.043),48,uv=planeUV(2,10))
surf('Headrest top','Bleu Alpine',36,19,lambda u,v:point((2*u-1)*sample(CELL,.03+v*.32)[2],sample(CELL,.03+v*.32)[1]-.006,.03+.32*v),(0,1,0),1)
section('03  •  Halo   /   titanium and fairing')
# 主支架由中央薄刃扩展到宽弧肩。侧臂在黑色分隔带后转为蓝色。
def pillar(u,v):
    a=tau*u
    p=sample([(0,.039,.057,-.923,.679),(.085,.023,.040,-.892,.71),(.35,.015,.036,-.827,.765),
              (.72,.018,.034,-.742,.844),(.85,.027,.035,-.711,.865),
              (.95,.069,.035,-.683,.884),(1,.103,.032,-.669,.895)],v)
    return point(p[0]*sp(cos(a),.74),p[3]+.016*sp(sin(a),.76),p[2]-p[1]*sp(sin(a),.76))
grid('Halo  /  Y-stem','BWT Pink',48,61,pillar,aim=(-1,0,0))
def hoop(s,t,v):
    (x,y,z,w,h)=sample([(0.,.0,.895,-.67,.035,.027),(.095,.087,.895,-.658,.033,.027),
                         (.214,.181,.89,-.621,.03,.026),(.33,.247,.883,-.566,.028,.025),
                         (.436,.277,.877,-.502,.026,.025),(.56,.283,.864,-.421,.025,.025),
                         (.713,.282,.849,-.305,.028,.026),(.812,.274,.839,-.231,.033,.027),
                         (.876,.274,.83,-.19,.035,.031),(1,.269,.795,-.085,.041,.036)],t)
    yaw=1.57*ease((t-.02)/.51)+.176*ease((t-.68)/.32)
    a=tau*v
    return point(s*(x+w*sin(yaw)*cos(a)),y+h*sin(a),z-w*cos(yaw)*cos(a))
def hoop_cut(v):return .735+.024*sin(v*tau)
def painted_hoop(u,v):
    return hoop(1 if u>.5 else -1,abs(2*u-1)*hoop_cut(v),v)
rim=grid('Halo  /  continuous pink arc','BWT Pink',196,52,painted_hoop,
         lambda p,u,v:(u*12.43,v*1.452),aim=(0,0,1))
rim.data.materials.append(mats['Carbon'])
for poly in rim.data.polygons:
    if 18<=poly.index//196<=39:poly.material_index=1
def hoop_front(u,v):
    t=.103*abs(2*u-1)
    a=.125*(v-.5)+.064
    return hoop(-1 if u<.5 else 1,t,a)+point(0,.00145+.0012*v,-.00146)
stamp('Crest',lambda u,v:hoop_front(.5+.463*(.5-u),v),(0,.34,-1),42,21,'Halo')
for s in sides:
    surf('Halo  /  band '+side(s),'Carbon',6,52,lambda u,v:hoop(s,hoop_cut(v)+.024*u,v),(s*-1,0,1),0)
    surf('Halo  /  cradle '+side(s),'Bleu Alpine',42,52,lambda u,v:hoop(s,lerp(hoop_cut(v)+.024,1,u),v),(s*-1,0,1))
    stamp('Businessolver ink',lambda u,v:hoop(s,.606-s*.232*(u-.5),.002+(v-.5)*.15)+point(s*.00069,.00014,0),(s,0,0),52,12,side(s))
    stamp('Oakberry ink',lambda u,v:pillar((0 if s>0 else .5)+s*(v-.5)*.215,.195-s*(u-.5)*.212)
          +point(s*.00094,0,0),(s,0,0),28,11,side(s))
    # 车手视野里的碳纤内环。内侧字向与车外相反。
    def liner(u,v,t,r,h):
        j=t+s*r*(u-.5)
        a=.5-h*(v-.5)
        p=hoop(s,j,a)
        return p+(p-(hoop(s,j,a+.5)+p)*.5).normalized()*.00059
    stamp('Businessolver',lambda u,v:liner(u,v,.588,.186,.103),(-s,.04,0),42,12,'inner Halo '+side(s))
    stamp('BWT window',lambda u,v:liner(u,v,.319,.127,.154),(-s,.06,.9),32,15,'inner Halo '+side(s))
    edge('Halo  /  rubber collar','Satin',lambda u:hoop(s,.966,u),.0024,50,9)
