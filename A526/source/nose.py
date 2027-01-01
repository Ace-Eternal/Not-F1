"""2026-12-26 · Codex。按发布照断面重建下弯鼻锥、单体壳和检修盖。"""
section('01  •  Survival cell   /   sculpted nose')
# 纵向站位、半宽、冠面、底面、圆角指数、蓝漆下边界。
NOSE=[
 (-2.897,.010,.220,.202,.82,.214),(-2.894,.046,.234,.187,.75,.222),
 (-2.886,.079,.25,.179,.54,.231),(-2.866,.097,.273,.177,.46,.256),
 (-2.830,.106,.296,.181,.48,.269),(-2.766,.109,.333,.186,.47,.302),
 (-2.645,.111,.385,.208,.48,.344),(-2.55,.112,.419,.231,.48,.374),
 (-2.403,.114,.465,.263,.475,.419),(-2.238,.119,.514,.291,.45,.454),
 (-2.035,.126,.563,.321,.445,.489),(-1.88,.140,.593,.333,.44,.512),
 (-1.755,.151,.611,.322,.446,.523),(-1.58,.168,.635,.281,.44,.539),
 (-1.395,.187,.656,.216,.443,.557),(-1.204,.214,.672,.131,.455,.565),
 (-1.08,.228,.684,.086,.434,.565),(-.927,.244,.692,.069,.43,.558),
 (-.856,.253,.694,.067,.416,.554),(-.806,.260,.692,.065,.42,.551)]
def nose_cross(z,t,extra=0.):
    w,top,bottom,k,line=sample(NOSE,z)
    a=.5*(top-bottom)
    return V(((w+extra)*sp(sin(t),k),top-a+(a+extra)*sp(cos(t),k),z))
def nose_top(z,x,extra=0.):
    w,y,b,k,_=sample(NOSE,z)
    f=min(abs(x/w),.999999)
    return V((x,(y+b)/2+((y-b)/2+extra)*max(0,1-f**(2/k))**(k/2),z))
def nose_side(z,y,s,extra=0.):
    w,t,b,k,_=sample(NOSE,z)
    f=sat(abs((y-(t+b)/2)*2/(t-b)))
    return V((s*(w*max(.000001,1-f**(2/k))**(k/2)+extra),y,z))
def body_z(u):
    return lerp(NOSE[0][0],NOSE[-1][0],(.36*u+.64*sine01(u)))
@lru_cache(None)
def section_arc(z):
    # 从正上方的中心线向侧面累计弧长，限制鼻尖和下缘铺层的拉伸。
    stations=[nose_cross(z,pi*i/112) for i in range(113)]
    length=[0.]
    for a,b in zip(stations,stations[1:]):length.append(length[-1]+(b-a).length)
    return length
def shell_uv(p,u,v):
    table=section_arc(p.z)
    t=abs(2*v-1)*112
    k=min(111,int(t))
    return (p.z*7.45,copysign(lerp(table[k],table[k+1],t-k)*7.45,v-.5))
grid('Crash structure  /  diagonal layup','Carbon',steps(238,161,88),steps(112,68,36),
     lambda u,v:nose_cross(body_z(u),pi*(2*v-1)),shell_uv,aim=(0,1,0))
surf('Impact cap','Carbon',24,12,lambda u,v:nose_cross(-2.897,pi*(2*u-1)).lerp(V((0,.211,-2.898)),v*.997),(0,0,-1),2)
def shoulder(z):
    w,t,b,k,line=sample(NOSE,z)
    return acos(sp((line-(t+b)/2)*2/(t-b),1/k))
def blue_surface(u,v):
    z=lerp(-2.816+.116*abs(2*v-1)**1.42,-.806,u)
    return nose_cross(z,shoulder(z)*(v*2-1),.00068)
grid('French racing blue  /  shoulder','Bleu Alpine',steps(192,126,76),steps(76,48,32),blue_surface,aim=(0,1,0))
def pink_width(z):
    return sample([(-2.59,.087),(-2.37,.094),(-2.12,.096),(-1.81,.112),(-1.42,.146),(-1.14,.184),(-.91,.22),(-.80,.233)],z)[0]
def pink_surface(u,v,rim):
    x=2*v-1
    # 前尖为双曲圆弧。弧顶向前越过最下方标识。
    z=lerp(-2.541-rim+.094*(1-sqrt(max(0,1-abs(x)**2.1))),-.806,u)
    return nose_top(z,x*(pink_width(z)+rim),.00133 if rim else .0021)
for rim,mat,label in [(.011,'Carbon','Graphite keyline'),(0,'BWT Pink','Rose field')]:
    surf(label+'  /  nose','Carbon' if rim else mat,steps(180,128,82),steps(66,48,36),lambda u,v:pink_surface(u,v,rim),(0,1,0),1)

def nose_mark(key,z,w,h,front=.00317):
    stamp(key,lambda u,v:nose_top(z+h*(v-.5),(.5-u)*w,front),(0,1,0),26,18,'nose crown')
nose_mark('A',-2.681,.155,.084,.00222)
nose_mark('ENI ink',-2.417,.151,.059)
nose_mark('MSC ink',-2.323,.149,.047)
nose_mark('Pirelli ink',-2.245,.154,.033)
nose_mark('Arctic ink',-2.165,.123,.048)
nose_mark('BWT nose',-2.016,.151,.122)
stamp('Alpine black',lambda u,v:nose_top(lerp(-.991,-1.463,u),(.5-v)*.049,.00358),(0,1,0),42,6,'service panel')
for s in sides:
    stamp('eToro',lambda u,v:nose_side(-2.322-s*(u-.5)*.309,.409+.088*(v-.5)-s*(u-.5)*.062,s,.00114),(s,0,0),46,12,side(s))
    stamp('FIA',lambda u,v:nose_side(-1.991-s*(u-.5)*.112,.399+.081*(v-.5)-s*(u-.5)*.01,s,.00131),(s,0,0),22,12,side(s))
    stamp('Moser',lambda u,v:nose_side(-1.083-s*(u-.5)*.247,.619+.028*(v-.5)-s*(u-.5)*.012,s,.0023),(s,0,0),28,6,side(s))
    stamp('BWT aero',lambda u,v:nose_top(-.858+.048*(v-.5),s*.14+(.5-u)*.092,.0037),(0,1,0),16,6,side(s)+' cockpit')
    # 头部到单体壳的两道拆卸接缝。
for z in (-1.808,-1.404):
    edge('Flush access seam','Shadow',lambda u:nose_cross(z,pi*(u*2-1),.0021 if abs(2*u-1)<.145 else .0005),.00102,124,6)
def lid(z,w,h,r):
    def line(t):
        a=t*tau
        return nose_top(z+.5*h*sp(sin(a),r),w*.5*sp(cos(a),r),.00235)
    edge('Hatch  /  parting','Blue trim',line,.00072,94,6)
    for s in sides:
        for k in sides:
            p=nose_top(z+k*(h*.5-.012),s*(w*.5-.012),.00235)
            bolt(p,(0,1,-.1),.0023,'BWT Pink','Quarter turn')
lid(-1.616,.202,.237,.22)
lid(-1.197,.214,.273,.19)
def scoop(u,v):
    x=(u-.5)*.214
    z=-1.586+.134*v+.007*abs(2*u-1)
    return nose_top(z,x,.00255+.017*cos((v*.5)*pi)**2*max(0,1-abs(2*u-1)**6)**.64)
surf('Pilot cooling NACA lip','BWT Pink',52,16,scoop,(0,1,0),1)
surf('Pilot  /  inlet shadow','Shadow',44,4,lambda u,v:scoop(u,.007).lerp(nose_top(-1.588,(u-.5)*.214,.0023),1-v),(0,0,-1))
for i,(z,h,r) in enumerate([(-1.747,.119,.0032),(-1.058,.032,.0024)]):
    a=nose_top(z,0,.0023)
    rod('Aerial  /  insulator','Gunmetal',a,a+V((0,.009,0)),r*2.05,20)
    rod('Telemetry aerial','Anodised',a+V((0,.006,0)),a+V((0,h,.008)),r,16)
    if i==0:
        p=a+V((0,h,.008))
        rod('Pitot head','Anodised',p+V((0,0,-.036)),p+V((0,0,.006)),.003,16)
        rod('Pressure port','Steel',p+V((0,0,-.036)),p+V((0,0,-.044)),.002,12)
