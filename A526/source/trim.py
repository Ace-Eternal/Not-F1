"""2026-12-26 · Codex。排气热端和环形雨灯按发布照与巴林季前测试机械细节补齐。"""
section('12  •  Tail   /   thermal and optical hardware')
def hot(a,z,r):
    return point(r*cos(a),.551+.089*(z-2.14)+r*sin(a),z-.046)
def hot_turn(name,mat,profile,n=96):
    def contact(u,v):
        z,r=profile[round(v*(len(profile)-1))]
        return hot(u*tau,z,r)
    grid('Exhaust  /  '+name,mat,n,len(profile)-1,contact,
         lambda p,u,v:(2.79*u,8.7*p.z))
for k,m,pr in [
 ('insulator','Dry carbon',[(1.973,.083),(2.03,.076),(2.071,.071),(2.074,.067),(2.073,.067),(2.063,.063),(2.013,.062)]),
 ('neck','Heat blue',[(1.984,.0544),(2.029,.055),(2.077,.0558),(2.094,.055)]),
 ('header','Inconel',[(2.093,.055),(2.131,.0544),(2.206,.0542),(2.261,.0544),(2.279,.0546)]),
 ('folded rim','Ti oxide',[(2.271,.0543),(2.282,.05463),(2.284,.0543),(2.2851,.0539),(2.2857,.0534),(2.2858,.0521),(2.2856,.0513),(2.284,.0508)]),
 ('gas side','Inconel',[(2.2841,.0508),(2.263,.0507),(2.248,.0506),(2.233,.0502)]),
 ('soot','Duct',[(2.234,.0502),(2.126,.0503),(2.03,.0493),(2.,.0388)])]:
    hot_turn(k,m,pr,128)
disk('Exhaust  /  collector','Shadow',(0,.546,1.98),.054,2,n=64)
for i,z in enumerate([2.099,2.139,2.252,2.273]):
    def bead(u,v):
        a=tau*u
        zz=z+(v-.5)*.0036+.00047*sin(76*a+.67*pi*v)
        return hot(a,zz,.0545+.00078*max(0,sin(pi*v))**.76*(1+.21*cos(76*a+tau*v)))
    grid('Exhaust  /  TIG annulus',['Heat blue','Weld','Titanium','Ti oxide'][i],256,6,bead)
    for k in sides:
        edge('Exhaust  /  temper line','Ti oxide',lambda u:hot(tau*u,z+.00253*k,.05462),.000253,119,5)
for s in sides:
    edge('Heat blanket seam','Ti oxide',lambda t:hot(s*.762,2.043+.235*t,.05486),.00057,41,6)
    rod('Tail brace','Carbon',(s*.094,.481,1.967),(s*.056,.408,2.254),.018,16)
    rod('Tail brace  /  insert','Steel',(s*.061,.42,2.215),(s*.053,.403,2.27),.0132,14)
    bolt((s*.047,.438,2.351),(0,0,1),.0043,'Gunmetal','Rear structure')
# 与原车环状阵列对应的 20 个独立反射座、红透镜和点光源。
block('Impact spar  /  lamp seat','Carbon',(0,.391,2.345),(.11,.139,.04),.018)
block('Rain  /  surround','Anodised',(0,.392,2.365),(.093,.116,.009),.004)
def ring_xy(name,mat,p,rx,ry,r):
    return pipe(name,mat,[(p[0]+rx*cos(tau*i/72),p[1]+ry*sin(tau*i/72),p[2]) for i in range(72)],r,9,closed=True)
for w,h,r,m in [(.041,.05,.003,'Gunmetal'),(.037,.046,.0017,'Rain lens'),(.022,.029,.002,'Anodised')]:
    ring_xy('Rain  /  retaining bezel',m,(0,.392,2.369),w,h,r)
for j in range(20):
    t=j*tau/20
    q=point(.03*cos(t),.392+.0384*sin(t),2.37)
    rod('Rain  /  reflector','Bare alloy',q-point(0,0,.0015),q+point(0,0,.0023),.00511,18)
    oval('Rain  /  optic','Rain lens',q+point(0,0,.0026),(.0046,.0046,.0026),16)
    oval('Rain  /  chip','Rain LED',q+point(0,0,.00446),(.00284,.00284,.00119),12)
for s in sides:
    for k in sides:bolt((s*.037,.392+k*.047,2.3692),(0,0,1),.0034,'Steel','Lamp support')
# 里侧与画面背向的标识只在足够的载体宽度内展开。
with attach('RearFlap'):
    stamp('Alpine',lambda u,v:rear(.82*(u-.5),2,.474+.664*(v-.5),-1)+point(0,-.00086,0),(0,-1,.5),62,18,'rear')
section('14  •  Cockpit   /   instruments and fasteners')
# 挡风片与释放钉座。顶边中央在 Halo 背面中断，读数区保持清晰。
material('Smoked screen','bccbd6',.012,.15,None,.22)
shader('Smoked screen').inputs['Alpha'].default_value=.158
mats['Smoked screen'].surface_render_method='BLENDED'
for s in sides:
    def visor(u,v):
        z=-.838+.029*u+.004*v
        x=.197*u
        return nose_top(z,s*x,.0036)+point(0,.026*v*(1-.7*ease((u-.717)/.283)),.0075*v)
    surf('Cockpit  /  windscreen '+side(s),'Smoked screen',29,7,visor,(0,.19,-1),2)
    edge('Windscreen  /  polished rim','Smoked screen',lambda u:visor(u,1),.00072,32,6)
    for k in (.24,.499,.8):
        p=visor(k,.053)
        bolt(p,(0,.55,-.46),.002,'Gunmetal','Screen tab')
    # 衬垫铆接、两侧手柄和座舱小开关。
    for z in [-.767,-.681,-.534,-.387,-.275]:
        p=rail(s,z,.942)
        bolt(p,(0,1,0),.00295,'Anodised','Sill insert')
    for z in [-.755,-.719,-.683,-.647]:
        p=rail(s,z,1)+point(-s*.008,-.042,0)
        rod('Switch  /  shoulder washer','Anodised',p+point(s*.0074,0,0),p-point(s*.003,0,0),.0066,16)
        rod('Switch  /  stem','Gunmetal',p,p-point(s*.007,0,0),.00369,14)
        rod('Switch  /  face','Vermilion' if z<-.73 else 'White' if z<-.68 else 'Cyan',p-point(s*.007,0,0),p-point(s*.008,0,0),.00329,14)
    def inset(z,v):
        p=rail(s,z,1)
        h=.032-.016*v
        off=.00086+.008*sin(pi*h/(p.y-.222))
        return p+point(-s*off,-h,0)
    stamp('FR',lambda u,v:inset(-.418+s*(u-.5)*.025,v),(-s,0,0),8,4,side(s)+' sill')
    # 车手姓名位于驾驶舱内侧，外观发布稿标识维持不变。
    stamp('Gasly',lambda u,v:inset(-.502+s*(u-.5)*.118,v),
          (-s,0,0),24,4,side(s))
