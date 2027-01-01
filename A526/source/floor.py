"""2026-12-26 · Codex。底板沿用授权原车连续区域，以发布版平面和侧视断面校正并重做外缘、扩散段。"""
section('08  •  Floor   /   keel and fences')
def remap_floor(xyz):
    # 先收窄通用模型的前外角，给轮胎的扫掠范围留量。车尾收敛至新扩散器入口。
    x,y,z=xyz.T
    x*=np.interp(z,[-1.46,-1.11,-.63,-.32,.05,1.04,1.31,1.64,1.985],[1,.931,.982,.982,.987,.979,.964,1,1.049])
    z+=np.clip((abs(x)-.46)/.32,0,1)*np.interp(z,[-1.34,-1.11,-.905,-.64,.967,1.332],[.084,.079,.043,0,0,-.045])
    y+=np.interp(z,[-1.455,-.94,-.31,.0,.47,1.1,1.67,2],[.008,.009,.006,.006,.004,.004,.003,.008])
    y-=np.maximum(y-.069,0)*np.clip((abs(x)-.31)/.17,0,1)*np.interp(z,[-.5,-.24,.03,.41,1.05,1.34],[0,.22,.47,.55,.51,0])
    return xyz
def floor_select(tris):
    p=tris.mean(1)
    return ~((abs(p[:,2]-1.551)<.027)&(p[:,1]>.222))
original(16,'Moulded tray  /  FW48 remapped','Carbon',[0],remap_floor,planeUV(1,8.8),True,floor_select)
# 前端浅槽与承载鼻锥的桥接件。弦线贴合底模鱼腹曲线。
for s in sides:
    def floor_fence(u,v):
        z=lerp(-1.037,-.34,u)
        top=sample([(-1.037,.367),(-.84,.386),(-.81,.284),(-.764,.257),(-.334,.234)],z)[0]
        x=sample([(-1.037,.891),(-.847,.876),(-.722,.86),(-.534,.829),(-.33,.814)],z)[0]
        return point(s*(x+.009*(v-.5)-.008*sin(pi*v)),lerp(.074+.009*u,top,v),z)
    a=surf('Floor  /  tyre wake fence '+side(s),'Carbon',60,15,floor_fence,(s,0,0))
    p=a.modifiers.new('Outer skin','SOLIDIFY');p.thickness=.006
    edge('Floor  /  fence hem','Carbon',lambda u:floor_fence(u,1),.00292,64)
    def flick(u,v):
        z=lerp(-.893,-.288,u)
        x=lerp(.880,.823,u)
        return point(s*(x+.011*v+.018*u),lerp(.101,.221+.007*u,v),z)
    a=surf('Floor  /  lateral strake '+side(s),'Carbon',32,8,flick,(s,0,0))
    a.modifiers.new('Gauge','SOLIDIFY').thickness=.0052
    for index in range(3):
        x=.224+.093*index
        def vane(u,v):
            return point(s*(x+.147*u+.023*v),lerp(.057,.132+.104*sin(u*pi),v),lerp(-.905,-.459,u))
        a=surf('Floor  /  flow splitter '+side(s),'Carbon',28,8,vane,(s,0,0))
        a.modifiers.new('Laminate','SOLIDIFY').thickness=.0041
    # 薄边与后轮前的上翘段。
    def edge_p(u,v):
        z=lerp(-.435,1.266,u)
        x=sample([(-.435,.809),(-.204,.871),(.04,.889),(.94,.882),(1.178,.865),(1.268,.837)],z)[0]
        y=sample([(-.435,.063),(-.216,.054),(.061,.042),(.976,.044),(1.18,.046),(1.28,.067)],z)[0]
        return point(s*(x-.035+.045*v),y+.0027*sin(pi*v)+.0018*cos(tau*u),z)
    o=surf('Floor  /  scrolled edge '+side(s),'Carbon',108,12,edge_p,(0,1,0),1)
    o.modifiers.new('Laminate','SOLIDIFY').thickness=.004
    edge('Floor  /  return line','Anodised',lambda u:edge_p(u,1),.00169,100)
    for z in (.191,.269,.733,.791,1.15):
        u=(z+.435)/1.701
        bolt(edge_p(u,.40),(0,1,0),.0033,'Ti oxide','Floor attachment')
    # 左右斜侧裙上沿在侧箱最低处后抬，承载下排小标。
    SKIRT=[(-.637,.308,.146,.486),(-.52,.447,.145,.481),(-.328,.584,.142,.467),(-.184,.608,.137,.435),(-.077,.632,.119,.406),
           (.101,.63,.113,.387),(.215,.617,.086,.318),(.306,.601,.081,.285),
           (.592,.563,.082,.274),(.794,.498,.109,.264),
           (.967,.451,.118,.25),(1.108,.386,.129,.246),(1.32,.335,.139,.222)]
    def sk(z,t,off=0):
        x,bot,top=sample(SKIRT,z)
        return point(s*(x+.023*t-.014*sin(pi*t)+off),lerp(bot,top,t),z)
    surf('Keel  /  waist panel '+side(s),'Dry carbon',115,27,
         lambda u,v:sk(lerp(-.637,1.32,u),v),(s,.15,0),0,9.1)
    def ledge(u,v):
        p=sk(lerp(-.637,1.32,u),0)
        return p+point(s*(.071+.074*ease(u/.3))*v,-.029*sine01(v),.048*v)
    surf('Keel  /  return '+side(s),'Carbon',110,15,ledge,(0,1,0),1)
    edge('Keel  /  rolled edge','Carbon',lambda u:ledge(u,.085),.00724,86,12)
    for key,z,w,y,h in [('Delphi',.337,.208,.197,.061),('Mission',.581,.139,.191,.025),
                         ('Trak',.766,.144,.194,.024),('JAAQ',.937,.101,.193,.023)]:
        def label(u,v):
            k=z-s*(u-.5)*w
            x,lo,hi=sample(SKIRT,k)
            return sk(k,(y+h*(v-.5)-lo)/(hi-lo),.00136)
        stamp(key,label,(s,0,.24),32,9,side(s)+' lower sill')
    for z in [-.063,.174,.304,.432,.617,.792,1.202]:
        bolt(sk(z,.083),(s,.12,.17),.0031,'Titanium','Lower stay')
    # 后鞋板背面的小标沿轮胎前缘逐渐外偏。
    def rail_tail(u,v):
        z=.751+.558*u
        return point(s*(.644+.159*u-.04*v),.068+.016*u+v*(.061+.037*u),z)
    o=surf('Floor  /  heel vane '+side(s),'Carbon',44,10,rail_tail,(s,.3,0))
    o.modifiers.new('Laminate','SOLIDIFY').thickness=.004
    stamp('Businessolver',lambda u,v:rail_tail(.717-s*(u-.5)*.427,.555+.403*(v-.5))+point(s*.00093,.00027,0),(s,.4,0),34,8,'floor '+side(s))

# 中央磨耗板，镶入单独的滑块和钛质紧固件。
skid=[(-.031,-1.384),(.031,-1.384),(.09,-1.221),(.121,-.88),(.141,.35),(.124,1.158),(.073,1.566),(-.073,1.566),(-.124,1.158),(-.141,.35),(-.121,-.88),(-.09,-1.221)]
slab('Keel  /  wear plank','Plank',skid,.035,.0115,1,chamfer=.003)
for j,z in enumerate((-1.207,-.834,-.391,.067,.629,1.128,1.361)):
    w=.053 if j in (0,6) else .089
    block('Skid  /  wear plate','Ti oxide',(0,.0287,z),(w*2,.0048,.056),.0022)
    for s in sides:
        bolt((s*w*.728,.0261,z),(0,-1,0),.0077,'Bare alloy','Skid block')
for j in range(5):
    edge('Wear lines','Ti oxide',lambda u:point(-.038+.019*j,.029,-1.245+2.57*u),.00034,30,5)

section('09  •  Floor   /   diffuser and impact structure')
def diffuser(s,u,v):
    # 喉部与末端不同展宽，保留真实厚度和单独的纵向导流板。
    z=lerp(1.628,2.35-.038*v,u)
    w=sample([(1.6,.389),(1.90,.398),(2.04,.413),(2.238,.457),(2.35,.479)],z)[0]
    h=sample([(1.6,.088),(1.829,.151),(1.976,.196),(2.124,.243),(2.32,.306),(2.35,.312)],z)[0]
    return point(s*v*w,h-.02*ease(v*.927)-.031*ease((v-.815)/.182),z)
for s in sides:
    o=surf('Diffuser  /  exit ramp '+side(s),'Carbon',88,56,lambda u,v:diffuser(s,u,v),(0,-1,0),1)
    o.modifiers.new('Core','SOLIDIFY').thickness=.0088
    edge('Diffuser  /  rolled lip','Carbon',lambda u:diffuser(s,1,u),.00431,56,9)
    for j,t in enumerate((.22,.558,.828,1.)):
        def strake(u,v):
            a=diffuser(s,u,t)
            return point(a.x*(1+.01*(1-v)),lerp(.049+.022*u+.061*ease((u-.78)/.22),a.y+.003,v),a.z-.007*(1-v))
        o=surf('Diffuser  /  channel '+side(s)+' '+str(j+1),'Dry carbon',51,14,strake,(s,0,0),0)
        o.modifiers.new('Web','SOLIDIFY').thickness=.0051
        edge('Diffuser  /  lower lip','Carbon',lambda u:strake(u,0),.00247,50,7)
    def beam(u,v):
        x=lerp(.028,.472,u)
        return point(s*x,.373+.027*sine01(u)+.023*v-.008*sin(pi*v),2.088+.149*v+.042*u)
    a=surf('Beam  /  lower support '+side(s),'Carbon',57,18,beam,(0,1,0),1)
    a.modifiers.new('Spar','SOLIDIFY').thickness=.0097
    edge('Beam  /  root','Carbon',lambda t:beam(1.,t),.0069,25,9)
    # 将端板下端固定到横梁。
    aero_arm('Beam  /  fillet',beam(1,.456),rw_wall(s,.73,.019),.084,.009)
    stamp('SEALSQ',lambda u,v:point(s*.334+(u-.5)*.104,.353+.048*(v-.5),2.259),(0,0,1),14,7,'beam '+side(s))
    block('Beam  /  gurney','Carbon',(s*.337,.35,2.255),(.135,.071,.006),.002)
def aft_member(a):
    a=a*[1,.982,.979]+[0,.023,.008]
    a[:,1]-=.043*np.clip((a[:,2]-1.69)/.34,0,1)*np.clip((a[:,1]-.309)/.16,0,1)
    return a
original(31,'Rear crash member  /  FW48','Dry carbon',[0],aft_member,planeUV(0),True)
# 补封后壳，使排气、尾灯托架与变速箱连续。
surf('Bellhousing  /  aft web','Carbon',44,24,lambda u,v:point((u-.5)*(.228-.049*v),.209+.345*v,2.018-.008*(2*u-1)**2),(0,0,1),2)
oval('Hot outlet  /  blanket','Shadow',(0,.518,2.009),(.102,.095,.031),40)
