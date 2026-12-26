"""从 08 号面板标记发射射线，沿实际曲面的法线布置接头、螺钉、灯具和焊道。"""
def surface(k,p,axis):
    axis=V(axis).normalized()
    hit,n,_,dist=trees[k].ray_cast(V(p)+axis*.04,-axis,.08)
    if hit is None:return None
    if n.dot(axis)<0:n=-n
    return hit,n
def bridge(name,a,b,s,rad):
    a,b=V(a),V(b);d=(b-a).normalized()
    rod(name+' • sleeve','Graphite',a,a.lerp(b,.58),rad*1.3,18)
    rod(name+' • shaft','Steel',a.lerp(b,.5),b,rad,16)
    rod(name+' • stop','Ti oxide',a.lerp(b,.46),a.lerp(b,.54),rad*1.5,12)
    for p in [a,b]:
        rod(name+' • journal','Graphite',p-V((rad*1.6,0,0)),p+V((rad*1.6,0,0)),rad*2,18)
        for h in (-1,1):
            bolt(p+V((h*rad*1.61,0,0)),(h,0,0),rad*1.25,'Bare alloy',name+' • clevis')

def fittings():
    section('09  •  Bodywork hardware')
    d=np.load(ROOT/'work/08.npz')
    pos=d['pos'].copy();pos[:,1]+=LIFT
    report=[]
    for j in np.unique(d['index']):
        tri=d['tri'][d['index']==j];q=pos[tri].reshape(-1,3)
        dims=np.sort(np.ptp(q,0));p=(q.max(0)+q.min(0))*.5
        if not (10<=len(tri)<=19 and .0058<dims[2]<.013 and dims[1]>.004 and dims[0]<.0058 and abs(p[2])<2.04):continue
        normal=V(np.mean(d['norm'][tri].reshape(-1,3),0))
        if normal.length<.45:continue
        normal.normalize()
        if normal.dot(V((p[0],p[1]-.38,0)))<0:normal=-normal
        hits=[]
        for k in (3,1,6):
            hit=surface(k,p,normal)
            if hit and (hit[0]-V(p)).length<.0045:hits.append(hit)
        if not hits:continue
        hit,n=min(hits,key=lambda h:(h[0]-V(p)).length)
        seat=V(p)+n*.000041 if n.dot(V(p)-hit)>0 else hit
        bolt(seat,n,float(dims[2])*.429,'Ti oxide' if j%3==0 else 'Gunmetal','Quarter turn')
        report.append([int(j),*seat,*n])
    (ROOT/'checks/seats.json').write_text(json.dumps(report,indent=1))
    print('Panel • ray-cast fasteners',len(report),flush=True)
fittings()
for s in sides:
    tag=side(s)
    section('04  •  Front wing')
    for x in (.207,.398,.525):
        # 用同一横剖面的两个真实交点确定翼片接头，避免悬空。
        h=.173+.216*x+LIFT
        z0=-2.54+.485*x
        a=surface(1,(s*x,h-.018,z0-.028),(0,1,0))
        b=surface(1,(s*x,h+.009,z0+.051),(0,1,0))
        if a and b:
            p,q=a[0]+a[1]*.001,b[0]+b[1]*.001
            bridge('Front slot • adjuster',p,q,s,.0024)
        with attach('FrontFlap'+tag):
            hit=surface(3,(s*x,h+.031,z0+.083),(0,1,0))
            if hit:bolt(*hit,.0028,'Ti oxide','Blade • fastener')
        for z,y in ((-2.837+.43*x,.131+.22*x),(-2.675+.39*x,.126+.22*x),(-2.58+.395*x,.136+.22*x)):
            hit=surface(3,(s*x,y+LIFT,z),(0,1,0))
            if hit:bolt(*hit,.0026,'Gunmetal','Plane • insert')
    section('05  •  Suspension and uprights')
    for x,y,z in [(.182,.37,-1.456),(.192,.359,-1.257),(.17,.412,-1.564),(.154,.594,-1.631),(.226,.32,1.37),(.126,.483,1.807),(.13,.369,1.936)]:
        hit=surface(3,lifted((s*x,y,z)),(s,0,0)) or surface(1,lifted((s*x,y,z)),(s,0,0))
        if not hit:continue
        pt,n=hit
        rod('Suspension • joint seat','Graphite',pt-n*.002,pt+n*.0021,.0091,21)
        bolt(pt+n*.0021,n,.0053,'Ti oxide','Suspension • inboard')
    for ft in (True,False):
        t=('F' if ft else 'R')+tag
        # 从上叉臂定位传感器线、护套和推杆端头。
        spec=[(.204,.59,-1.608),(.385,.541,-1.625),(.532,.498,-1.649)] if ft else [(.19,.481,1.799),(.326,.481,1.752),(.48,.481,1.725)]
        points=[]
        for x,y,z in spec:
            hit=surface(1,lifted((s*x,y,z)),(0,1,0))
            if hit:
                pos,n=hit;points.append(pos+n*.001)
                bolt(pos,n,.0026,'Graphite','Pickup • cap')
        if len(points)>1:
            pipe('Pickup • sensor lead','Black',path(points,7),.00177,8)
            for i in range(len(points)-1):
                rod('Sensor • heat shrink','Graphite',points[i].lerp(points[i+1],.45),points[i].lerp(points[i+1],.52),.00263,9)
        with attach('King'+t):
            for x,y,z in ([(.57,.435,-1.523),(.571,.371,-1.441),(.556,.288,-1.544),(.598,.152,-1.49)] if ft else [(.513,.396,1.944),(.512,.368,1.883),(.511,.481,1.79)]):
                hit=surface(1,lifted((s*x,y,z)),(s,0,0))
                if hit:
                    off=V((-s*.176,0,.042)) if ft else V((0,0,0))
                    bolt(hit[0]-off,hit[1],.0041,'Ti oxide','Upright • joint')
    section('06  •  Rear wing')
    pt=(s*.524,.896,2.184)
    rod('Rear hinge • ferrule','Graphite',pt,(s*.547,.896,2.184),.0092,28)
    bolt((s*.547,.896,2.184),(s,0,0),.0055,'Steel','Aero pivot')
    with attach('RearFlap'):
        for x in (.086,.263,.487):
            hit=surface(3,lifted((s*x,.841+.055*x,2.349)),(0,1,0))
            if hit:bolt(*hit,.0028,'Ti oxide','Tail • insert')
    section('08  •  Optics')
    # 左、右镜片的法线分别拟合，镜缘压条贴合原片边界。
    spec=CAL['mirrors'][tag];center=lifted(spec['center']);n=V(spec['normal'])
    data=np.load(ROOT/('work/05.npz' if s<0 else 'work/10.npz'))
    points=[lifted(p) for p in np.unique(data['pos'].round(6),axis=0)]
    points=[p for p in points if abs(p.x-center.x)>.089 or abs(p.y-center.y)>.021]
    points.sort(key=lambda p:atan2((p.y-center.y)/.026,(p.x-center.x)/.096))
    pipe('Mirror • EPDM seal '+tag,'Black',[p+n*.00062 for p in points],.00126,8,closed=True)
    for point in (min(points,key=lambda p:p.x),max(points,key=lambda p:p.x)):
        bolt(point+n*.00083,n,.00165,'Gunmetal','Mirror • retainer')
    for j in range(2):
        hit=surface(3,lifted((s*.592,.755,-.55+.073*j)),(0,1,0))
        if hit:bolt(*hit,.0022,'Gunmetal','Mirror • shell insert')
    section('12  •  Rain light clusters')
    for j in range(12):
        p=(s*.568,.828+.01268*j,2.5373)
        block('Vertical lamp • gasket','Black',p,(.0108,.012,.002),.0012)
        block('Vertical lamp • optic','Red lens',V(p)+V((0,0,.0013)),(.0094,.0109,.0024),.0012)
        block('Vertical lamp • emitter','Red diode',V(p)+V((0,0,.00252)),(.0058,.0056,.00073),.00032)
section('08  •  Optics')
lens=surface(3,(0,1.143,.245),(0,0,-1))
if lens:
    pt,n=lens
    for a,b,r0,mat in ((0,.0035,.014,'Black'),(.0034,.005,.011,'Graphite'),(.0049,.0056,.00873,'Lens')):
        rod('T-camera • optical cell',mat,pt+n*a,pt+n*b,r0,36)
section('12  •  Rain light clusters')
for z0,r0,mat in [(2.5345,.0414,'Shadow'),(2.5356,.0399,'Graphite'),(2.5366,.0385,'Enamel')]:
    rod('ERS • waterproof bezel',mat,(0,.40285,z0-.003),(0,.40285,z0),r0,96)
for k,(count,rad) in enumerate([(20,.033),(14,.0226),(8,.012)]):
    for j in range(count):
        t=tau*(j+k*.5)/count;x=rad*cos(t);y=.40285+rad*sin(t)
        rod('ERS • reflector cup','Bare alloy',(x,y,2.5366),(x,y,2.5382),.0045,12)
        oval('ERS • lens','Red lens',(x,y,2.5387),(.0041,.0041,.0021),12)
        disk('ERS • emitter','Red diode',(x,y,2.5408),.00247,2,n=14)
for x in (-.022,.022):
    for y in (.36,.446):bolt((x,y,2.5345),(0,0,1),.00235,'Steel','Rain housing')
section('13  •  Thermal protection')
material('Straw oxide','b2906d',.84,.31)
material('Oxide blue','5b6482',.82,.293)
material('Soot','1a1716',.43,.55)
def outlet():
    # 08.002 出口半径 46.087 毫米。焊道由沿圆周重叠的斜纹构成。
    def pt(a,d,rad):
        return (rad*sin(a),.56946+rad*cos(a)-.00152*d,2.19396+d)
    for name,mat,prof in [
        ('Annealed','Oxide blue',[(-.142,.04621),(-.096,.04623),(-.08,.04625)]),
        ('Tint','Heat',[(-.08,.04625),(-.065,.04628),(-.057,.04631)]),
        ('Weld land','Straw oxide',[(-.057,.04631),(-.049,.04632),(-.04,.0463)]),
        ('Pipe','Inconel',[(-.04,.0463),(-.016,.04629),(-.011,.04627)]),
        ('Lip','Ti oxide',[(-.011,.04627),(-.005,.04632),(.001,.0465),(.002,.0462),(.0028,.0455),(.0024,.0447),(.0008,.0444)]),
        ('Inner wall','Soot',[(.0008,.0444),(-.024,.044),(-.12,.0436)])]:
        grid('Exhaust • '+name,mat,160,len(prof)-1,lambda u,v:pt(tau*u,*prof[round(v*(len(prof)-1))]),flip=True)
    for d in (-.055,-.012):
        pipe('TIG • weld bead','Titanium',[pt(tau*j/160,d,.04653) for j in range(160)],.00091,8,closed=True)
        for j in range(93):
            angle=j*tau/93
            pipe('TIG • ripple','Ti oxide',[pt(angle+.017*sin(pi*i/6),d+(i-3)*.00038,.0467+.00076*sin(pi*i/6)) for i in range(7)],.00023,5)
    disk('Exhaust • bore','Duct',pt(0,-.119,0),.0437,axis=2,n=96)
outlet()
