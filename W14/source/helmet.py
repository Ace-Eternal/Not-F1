"""Codex · 2026-12-26。44 号全罩头盔、护目镜锁座及左右头靠。"""
section('15  •  Driver  |  optional')
with attach('Helmet'):
    shell=[(.618,.072,.114,-.505),(.632,.099,.138,-.505),(.673,.117,.153,-.503),
           (.72,.122,.148,-.496),(.756,.123,.142,-.488),(.788,.119,.136,-.483),
           (.811,.114,.129,-.482),(.838,.10,.114,-.48),(.855,.083,.095,-.479),
           (.875,.051,.06,-.478),(.881,.031,.036,-.478),(.884,.001,.001,-.478)]
    def helmet(a,y,d=0):
        x,z,cz=sample(shell,y)
        return V(((x+d)*sin(a),y,cz-(z+d)*cos(a)))
    def hatUV(p,u,v):return (u,v)
    capmesh=grid('Helmet • shell','Helmet paint',124,78,lambda u,v:helmet((u-.5)*tau,.618+.266*v),
         hatUV,aim=(0,0,-1))
    material('Top 44','ffffff',.19,.287,'Pole44',.32)
    capmesh.data.materials.append(mats['Top 44'])
    layer=capmesh.data.uv_layers[0]
    for f in capmesh.data.polygons:
        if f.center.z<.868-origins['Helmet'].y:continue
        f.material_index=1
        for li in f.loop_indices:
            v=capmesh.data.vertices[capmesh.data.loops[li].vertex_index].co
            layer.uv[li].vector=(sat(.5+v.x/.106),sat(.5+(v.y+.002)/.106))
    disk('Helmet • crown plug','Top 44',(0,.884,-.478),.00115,1,
         uv=lambda p,u,v:(.5+p[0]/.106,.5-(p[2]+.478)/.106),n=20)
    for y,h,mat in [(.617,.012,'Leather'),(.63,.0044,'Satin'),(.635,.0027,'Teal'),(.638,.0032,'Violet')]:
        grid('Helmet • fire seal',mat,84,4,lambda u,v:helmet(u*tau,y+h*v,.00083),aim=(0,0,1))
    def shieldPoint(u,v,d):
        a=lerp(-1.43,1.43,u)
        limit=(a/1.43)**2
        return helmet(a,lerp(.706+.046*limit*limit,.806-.01*limit,v),d)
    grid('Visor • gasket','Enamel',84,16,lambda u,v:shieldPoint(u,v,.0037),aim=(0,0,-1))
    grid('Visor • iridium','Visor',84,24,lambda u,v:shieldPoint(.014+.972*u,.045+.931*v,.0053),aim=(0,0,-1))
    grid('Visor • header','Visor film',64,6,lambda u,v:shieldPoint(.156+.688*u,.728+.252*v,.00654),
         lambda p,u,v:(1-u,v),aim=(0,0,-1))
    for v,mat in ((.063,'Heat'),(.091,'Tint'),(.704,'Sapphire')):
        pipe('Visor • laminate edge',mat,[shieldPoint(.022+.956*t/72,v,.00568) for t in range(73)],.00061,7)
    for s in sides:
        p=helmet(s*1.415,.766,.0035)
        oval('Visor • pivot housing','Satin',p,(.008,.0196,.0212),26)
        for i,r,mat in [(0,.012,'Gunmetal'),(1,.009,'Satin'),(2,.006,'Titanium')]:
            rod('Visor • pivot ring',mat,p+V((s*(.006+i*.001),0,0)),p+V((s*(.0072+i*.001),0,0)),r,24)
        bolt(p+V((s*.0093,0,0)),(s,0,0),.0039,'Steel','Visor • pivot')
        pad=helmet(s*1.056,.747,.006)
        n=V((s*.88,0,-.47))
        rod('Visor • tear-off post','Steel',pad,pad+n*.006,.0042,18)
        rod('Visor • release','Graphite',pad+n*.004,pad+n*.008,.0059,24)
        bolt(pad+n*.008,n,.003,'Steel','Visor')
        for j in range(3):
            a=s*(.55+.186*j)
            block('Crown • inlet','Enamel',helmet(a,.821,.0019),(.012,.0043,.008),.00173,Matrix.Rotation(-a,3,'Y'))
            p=helmet(s*(.106+.119*j),.685,.0025)
            oval('Chin • vent','Satin',p,(.0059,.0088,.0046),16)
            oval('Chin • mesh','Duct',p+V((s*.001,0,-.002)),(.004,.0072,.0032),12)
        rail=[helmet(s*(1.36+i*.014),.68+.053*sin(.017*i),.0017) for i in range(104)]
        pipe('Shell • graphic edge','Violet',rail,.00105,6)
        rail=[helmet(s*(1.27+.017*i),.796+.04*sin(i*.027),.00083) for i in range(110)]
        pipe('Shell • pinstripe','Teal',rail,.0013,6)
        rod('Spoiler • mount','Satin',(s*.082,.777,-.383),(s*.082,.781,-.346),.0051,12,flat=.61)
        bolt((s*.082,.781,-.346),(0,0,1),.0026,'Steel','Spoiler')
    grid('Helmet • rear spoiler','Carbon',38,8,
         lambda u,v:((u-.5)*.197,.772+.021*v,.033*sin(u*pi)-.377+.018*v),planeUV(1),aim=(0,1,0))
    for j in range(6):
        y=.659+j*.00337
        pipe('Chin • intake slat','Black',[helmet(.019*i,y,.0016) for i in range(-6,7)],.00116,6)
    block('Visor • latch','Satin',helmet(-.163,.707,.004),(.018,.012,.005),.0017)
    bolt(helmet(-.162,.707,.007),(-.16,0,-1),.0029,'Graphite','Latch')
section('16  •  Headrest')
block('Headrest • centre join','Microfibre',(0,.721,-.218),(.052,.055,.043),.011)
pipe('Headrest • centre welt','Leather',[(-.025,.742,-.231),(0,.7426,-.231),(.025,.742,-.231)],.00153,8)
for s in sides:
    knots=[(s*.198,.606,-.703),(s*.194,.617,-.566),(s*.185,.648,-.459),
           (s*.181,.689,-.382),(s*.167,.696,-.302),(s*.122,.708,-.237),(s*.002,.721,-.218)]
    rail=path(knots,10)
    oval('Headrest • forward roll','Microfibre',rail[0],(.021,.027,.021),24,uv=planeUV(0,7.2))
    pipe('Headrest • bolster','Microfibre',rail,.021,24,flat=1.32,uv=lambda p,u,v:(u*4,v))
    pipe('Cockpit • welt','Leather',[p+V((-s*.014,.019,0)) for p in rail],.00157,8)
    for j in range(38):
        p,q=cat(knots,j*.156),cat(knots,j*.156+.078)
        off=V((-s*.013,.0205,0))
        rod('Headrest • stitch','Graphite',p+off,q+off,.00067,5)
    block('Harness • shoulder anchor','Satin',(s*.092,.622,-.28),(.069,.045,.051),.01)
    for j in (-1,1):bolt((s*.092+j*.020,.645,-.284),(0,1,0),.0037,'Ti oxide','Seat • tab')
