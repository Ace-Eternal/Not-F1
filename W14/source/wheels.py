"""Codex · 2026-12-26。封闭轮罩沿用 VTX 外表面，锁紧螺母随轮离开，花键轴留车。"""
part('tyre_profile.py')
def bolt(p,axis=(0,1,0),r=.0037,mat='Steel',label='Flush fastener'):
    a=V(axis).normalized();p=V(p)
    rod(label+' • recess', 'Black',p-a*r*.29,p+a*r*.07,r*1.15,16)
    rod(label+' • bevel',mat,p+a*r*.045,p+a*r*.15,[r*1.035,r*.92],16)
    rod(label+' • hex socket','Duct',p+a*r*.142,p+a*r*.165,r*.498,6)
def polar(tag):
    x,y,z=CORNERS[tag]['center'];s=copysign(1,x)
    def at(d,r,a):return (x+s*d,y+r*cos(a),z+r*sin(a))
    def barrel(name,mat,profile,n=112,uv=None):
        def coords(u,v):
            d,h=profile[round(v*(len(profile)-1))]
            return at(d,h,u*tau)
        return grid(name+' '+tag,mat,n,len(profile)-1,coords,uv,flip=s>0)
    def ring(name,mat,d,r,t,n=96,m=6):
        return barrel(name,mat,[(d+t*cos(b*tau/m),r+t*sin(b*tau/m)) for b in range(m+1)],n)
    return at,barrel,ring
def corner(tag):
    front=tag[0]=='F';s=-1 if tag[1]=='L' else 1
    w={'FL':.1783,'FR':.17945,'RL':.22857,'RR':.22857}[tag]
    section('10  •  Wheel assembly    /    '+tag)
    at,barrel,ring=polar(tag)
    depth=w-.0082
    hub=CORNERS[tag]['cover_max']-(.046 if front else .0802)
    with attach('Carrier'+tag):
        racing_slick(s,front,w,tag,at,barrel)
        # 内外胎唇、轮辋退槽、密封环与车轮外罩的承托面。
        barrel('Drop centre','Forged',[(-w+.009,.238),(-w+.006,.234),(-w+.009,.23),(-w+.017,.226),
          (-.058,.226),(-.043,.219),(-.021,.219),(.009,.226),(depth-.028,.226),(depth-.01,.221),
          (depth-.006,.215),(depth,.216),(depth+.002,.219),(depth+.003,.233),(depth+.001,.238),
          (depth-.013,.241),(-w+.009,.238)],176)
        barrel('Bead seat • oxide','Bead',[(depth+.0025,.218),(depth+.0037,.219),(depth+.0039,.222),
                                         (depth+.0039,.232),(depth+.003,.234)],160)
        ring('Machined lip','Gunmetal',depth+.002,.235,.00091,144)
        ring('Bond line','Black',depth+.004,.219,.00077,144)
        ring('Retaining bead','Gunmetal',-w+.007,.234,.0011,144)
        barrel('Carrier • reverse web','Rim gloss',[(hub-.058,.036),(hub-.057,.065),(hub-.047,.079),
            (hub-.034,.111),(depth-.055,.166),(depth-.039,.203),(depth-.03,.226),
            (depth-.016,.224),(depth-.034,.177),(hub-.023,.105),(hub-.03,.065),(hub-.03,.04),
            (hub-.058,.036)],112)
        barrel('Disc seal • inboard','Satin',[(depth-.025,.193),(depth-.023,.208),
                         (depth-.02,.223),(depth+.001,.222),(depth,.205),(depth-.025,.193)])
        for j in range(12):
            a=j*tau/12
            rail=[at(hub-.055,.052,a),at(hub-.038,.098,a+.036),at(depth-.054,.157,a+.052),at(depth-.039,.212,a+.09)]
            pipe('Wheel • inner reinforcing rib','Graphite',path(rail,3),.0054,7,flat=.61)
        # 螺母和保留环由测得的轮罩沉孔深度定位，不覆盖封闭轮罩的曲面。
        barrel('Centre lock • shoulder','Black',[(hub-.056,.026),(hub-.023,.023),(hub+.001,.029),
          (hub+.0006,.0505),(hub-.0005,.054),(hub-.015,.058),(hub-.043,.063),(hub-.056,.026)],112)
        barrel('Captive nut • witness ring','Safety latch',[(hub-.0002,.037),(hub+.0012,.038),
          (hub+.0015,.0495),(hub+.0008,.051),(hub-.002,.0512)],128)
        ring('Centre lock • undercut','Gunmetal',hub+.0011,.0368,.0012)
        barrel('Twelve point • collar','Ti oxide',[(hub-.024,.0225),(hub+.011,.0225),(hub+.014,.024),
          (hub+.014,.030),(hub+.011,.032),(hub+.002,.035),(hub-.021,.035),(hub-.024,.0225)],112)
        for j in range(12):
            a=j*tau/12
            block('Lock • drive tooth','Bare alloy',at(hub+.012,.0315,a),(.015,.0087,.0092),
                  .0015,Matrix.Rotation(a,3,'X'))
            block('Lock • relief','Duct',at(hub+.013,.029,a+pi/12),(.004,.0048,.006),
                  .0006,Matrix.Rotation(a+pi/12,3,'X'))
        for j in (0,1):
            a=pi*j+.31
            rod('Retention • spring clip','Amber',at(hub+.006,.024,a),at(hub+.017,.024,a),.00232,10)
        # 气门和盖板紧固点在外罩周边，短管伸过外缘。
        mount=depth+(.0002 if front else -.004)
        r0=.2265 if front else .2215
        for j in range(8):
            a=(j+.5)*tau/8
            bolt(at(mount+.00412,r0,a),(s,0,0),.00269,'Ti oxide','Cover • captive screw')
        a=-.196 if front else .61
        rod('Valve • grommet','Rubber',at(mount-.006,r0,a),at(mount+.0055,r0,a),.00625,18)
        rod('Valve • stem','Steel',at(mount+.005,r0,a),at(mount+.0115,r0,a),.00365,12)
        rod('Valve • hex cap','Gunmetal',at(mount+.011,r0,a),at(mount+.017,r0,a),.00468,6)
        ring('Disc cover • perimeter','Black',mount+.003,r0+.005,.00115,140)
        for j in range(3):
            a0=.24+tau*j/3
            rod('Lock • locating dowel','Gunmetal',at(hub,.0431,a0),at(hub+.00217,.0431,a0),.0027,16)
            rod('Lock • locating socket','Black',at(hub+.00217,.0431,a0),at(hub+.0025,.0431,a0),.00138,6)
        for j in range(2):
            a0=.28+j*pi
            block('Lock • torque witness','White',at(hub+.00167,.04315,a0),(.00068,.0091,.00198),.00027,
                  Matrix.Rotation(a0,3,'X'))
        for k in range(3):
            disk0=mount+.008+.00121*k
            rod('Valve • ferrule','Titanium',at(disk0,r0,a),at(disk0+.00041,r0,a),.00407,18)
    CORNERS[tag]['halfwidth']=w
    CORNERS[tag]['lock_depth']=hub
for wheel_tag in CORNERS:corner(wheel_tag)
(ROOT/'checks/wheels.json').write_text(json.dumps(CORNERS,indent=2))
