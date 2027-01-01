"""2026-12-26 · Codex。根据正面、俯拍与侧影拟合三片式前后翼和独立端板，截面沿用 R26 修正翼型。"""
section('06  •  Front wing   /   mainplane and X-mode')
# 各站位依次记录前缘、前缘高度、三层弦长及各层爬升。
FW=[
 (0,-2.942,.071,.205,.146,.147,.021,.019,.022),
 (.104,-2.924,.084,.216,.143,.136,.022,.020,.022),
 (.168,-2.890,.098,.214,.142,.132,.023,.021,.024),
 (.251,-2.841,.114,.212,.141,.131,.024,.023,.027),
 (.374,-2.780,.133,.209,.141,.131,.025,.025,.028),
 (.502,-2.733,.154,.207,.141,.131,.025,.028,.032),
 (.59,-2.704,.161,.206,.142,.132,.025,.031,.034),
 (.649,-2.688,.163,.205,.142,.132,.025,.030,.034),
 (.730,-2.667,.161,.209,.144,.132,.025,.030,.034)]
def front(x,i,t,face=1):
    z,y,c0,c1,c2,h0,h1,h2=sample(FW,abs(x))
    chord=[c0,c1,c2][i]
    depth=[.0164,.0099,.0094][i]
    b=[0,c0-.023,c0+c1-.047][i]
    rise=[0,h0+.016,h0+h1+.032][i]
    dy=[h0,h1,h2][i]
    bend=[.0129,.0068,.0061][i]
    zv=z+b+chord*t
    q=sat((zv+2.66)/.57)
    if abs(x)>.625:
        limit=.717-.042*q*q-.025*ease((q-.61)/.39)
        x=copysign(lerp(.625,limit,sat((abs(x)-.625)/(.093 if i==0 else .073))),x)
    return point(x,y+rise+dy*(.25*t+.75*t*t)-bend*4*t*(1-t)+face*air_thickness(t,depth),zv)
def endcap(name,fn,side_,material='Carbon'):
    a=[fn(sine01(j/30),1) for j in range(31)]+[fn(sine01(j/30),-1) for j in range(30,-1,-1)]
    n=len(a)
    mid=sum(a,V())/n
    f=[(n,j,(j+1)%n) for j in range(n)]
    p=a+[mid]
    flip=(a[0]-mid).cross(a[1]-mid).x*side_<0
    return mesh(name,material,p,f,[(v.z*7.4,v.y*7.4) for v in p],False,flip)
def element(name,fn,xa,xb,coat,pink_cut=0.,aft=False):
    # 两面有独立铺层，鼻唇和尾缘均保留实际厚度。
    n=steps(84,56,36)
    for sign in (1,-1):
        cuts=[0,1] if not (pink_cut and sign>0) else [0,pink_cut,1]
        for j,(lo,hi) in enumerate(zip(cuts,cuts[1:])):
            mat=(coat if sign>0 and lo>=pink_cut else 'Carbon')
            def section0(u,v):
                t=lerp(lo,hi,sine01(v))
                return fn(lerp(xa,xb,u),t,sign)
            nv=steps(29,18,12) if hi-lo>.5 else 9
            surf(name+('  /  crown' if sign>0 else '  /  suction face')+('  /  paint' if j else ''),mat,n,nv,section0,(0,sign,0),1)
    for t in (0,1):
        surf(name+'  /  lip','Carbon',n,2,lambda u,v:fn(lerp(xa,xb,u),t,2*v-1),(0,0,2*t-1),2)
    for x,d in ((xa,-1),(xb,1)):
        endcap(name+'  /  closeout',lambda t,m:fn(x,t,m),d)
def footplane(s,u,v):
    z=lerp(-2.649,-2.204,u)
    # 弯折的外缘和鞋底以同一连续剖面过渡。
    x,h=sample([(0,.719,.134),(.063,.721,.079),(.135,.726,.053),(.23,.744,.047),
        (.42,.804,.047),(.519,.829,.061),(.642,.863,.095),(.738,.885,.106),
        (.881,.92,.098),(1,.949,.092)],v)
    return point(s*(x-.018*u*u),h-.011*u+.004*sin(u*pi),z+.029*(v-.4))
def front_wall(s,u,v):
    z=lerp(-2.661+.011*v,-2.088-.014*sin(pi*v),u)
    hi=sample([(-2.661,.166),(-2.644,.201),(-2.606,.226),(-2.55,.252),(-2.432,.304),
               (-2.335,.341),(-2.201,.361),(-2.08,.369)],z)[0]
    lo=.054-.009*sin(pi*u)+.012*ease((u-.845)/.13)
    x=.716-.042*u*u-.025*ease((u-.61)/.39)+.008*sin(pi*v)
    return point(s*x,lerp(lo,hi,v),z)

element('01  /  Dipped mainplane',lambda x,t,k:front(x,0,t,k),-.718,.718,'Carbon')
for i in (1,2):
    element('Bridge  /  fixed '+str(i),lambda x,t,k:front(x,i,t,k),-.134,.134,'BWT Pink',.062)
for s in sides:
    suf=side(s)
    # 鼻柱呈上窄下宽的倒 L 形，向下连接主翼。
    def pylon(u,v):
        a=tau*u
        z=-2.824+.072*cos(a)+.037*v
        x=.151-.004*v-.06*v**5
        return point(s*(x+.0048*sp(sin(a),.73)),.089+.117*v,z)
    grid('Nose stay '+suf,'Carbon',44,22,pylon,lambda p,u,v:(u*2.36,v*1.06),aim=(0,0,-1))
    edge('Nose stay  /  arch','Carbon',lambda u:point(s*(.148-.077*ease(u)),.152+.045*sin(u*pi*.692),-2.865+.031*ease(u)),.0077,29,16)
    for key,x,w,h,t in [('Businessolver',.316,.26,.039,.209),('ENI',.524,.117,.04,.214)]:
        stamp(key,lambda u,v:front(s*x-(u-.5)*w,0,t+h/.205*(v-.5))+point(0,.00073,0),(0,1,0),42,10,suf+' front')
    root_pin=front(s*.139,1,.29)
    axis=front(s*.625,1,.29)-root_pin
    hinge('Front'+suf,root_pin,axis,s*8.5)
    with attach('Front'+suf):
        for i in (1,2):
            a,b=sorted([s*.142,s*.622])
            element(f'0{i+1}  /  Flap '+suf,lambda x,t,k:front(x,i,t,k),a,b,'BWT Pink',.106)
            # 以完整双层翼弦为一幅印刷图，黑色前缘打断字样而不改变宽高比。
            def vinyl(u,v):
                x=s*.379-(u-.5)*.465
                t=lerp(.179,.999,v) if i==1 else lerp(.132,.762,v)
                return front(x,i,t)+point(0,.00081,0)
            o=grid('Ink  /  BWT front '+suf+str(i),'Transfer',64,24,vinyl,
                    lambda p,u,v:tile('BWT aero',u,lerp(0,.574,v) if i==1 else lerp(.574,1,v)),aim=(0,1,0))
            o.visible_shadow=False
        for x in (.221,.558):
            p=front(s*x,1,.718)
            q=front(s*x,2,.09)
            block('Flap  /  separator','Carbon',p.lerp(q,.5),(.004,q.y-p.y+.012,.033),.0011)
            for y in (p,q):
                rod('Clevis pin','Steel',y-point(.0037,0,0),y+point(.0037,0,0),.0028,12)
    for i in (1,2):
        a,b=sorted([s*.625,s*.698])
        element('Tip  /  cascade '+suf,lambda x,t,k:front(x,i,t,k),a,b,'Carbon')
    for x in (.139,.625):
        p=front(s*x,1,.29)
        rod('Flap  /  hinge bush','Gunmetal',p-axis.normalized()*.009,p+axis.normalized()*.009,.0067,20)
        block('Flap  /  carbon fence','Carbon',p+point(0,.009,.056),(.0048,.044,.154),.002,Matrix.Rotation(-.166,3,'X'))
    wall=surf('End fence  /  moulding '+suf,'Carbon',76,24,lambda u,v:front_wall(s,u,v),(s,0,0))
    m=wall.modifiers.new('Panel gauge','SOLIDIFY');m.thickness=.0064;m.offset=0
    bevel=wall.modifiers.new('Edge radius','BEVEL');bevel.width=.0024;bevel.segments=3
    def panel(u,v):
        return front_wall(s,.012+.978*u,.048+.929*v)+point(s*.00384,0,0)
    surf('End fence  /  pink face '+suf,'BWT Pink',80,30,panel,(s,0,0))
    stamp('Oakberry',lambda u,v:front_wall(s,.461+s*(u-.5)*.445,.797+.297*(v-.5))+point(-s*.00412,0,0),(-s,0,0),46,14,'inside '+suf)
    shoe=surf('Outwash  /  footplate '+suf,'Carbon',52,57,lambda u,v:footplane(s,u,v),(0,1,0),1)
    shoe.modifiers.new('Laminate','SOLIDIFY').thickness=.0041
    def curl(u,v):
        a=footplane(s,.244+.745*u,.426)
        return a+point(s*.006*v,v*(.037+.069*sine01(u)),0)
    o=surf('Footplate  /  vane '+suf,'Carbon',53,14,curl,(s,0,0))
    o.modifiers.new('Laminate','SOLIDIFY').thickness=.003
    def brace(u,v):
        return front_wall(s,u*.812,0).lerp(footplane(s,u,0),v)
    surf('End fence  /  return '+suf,'Carbon',42,8,brace,(s,0,0))
part('rearwing.py')
