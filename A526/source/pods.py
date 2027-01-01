"""2026-12-26 · Codex。侧箱以同一个周向断面连接入口、上平台、收腰、侧板和背部出口。"""
section('04  •  Sidepods   /   radiators')
# z、内侧、高台宽、肩部高、底缘、下收量、内面落差、外侧局部圆角。
PODS=[
 (-.654,.255,.683,.676,.499,.035,.092,.061),
 (-.623,.255,.691,.679,.483,.035,.091,.053),
 (-.475,.273,.702,.682,.474,.032,.106,.042),
 (-.322,.285,.711,.681,.459,.036,.133,.037),
 (-.17,.29,.72,.679,.422,.054,.14,.036),
 (.003,.292,.72,.674,.347,.088,.15,.036),
 (.159,.283,.713,.667,.316,.117,.117,.037),
 (.351,.259,.685,.656,.27,.129,.076,.042),
 (.535,.246,.649,.637,.27,.117,.067,.044),
 (.708,.23,.612,.614,.271,.092,.06,.045),
 (.915,.202,.558,.58,.275,.087,.058,.044),
 (1.065,.186,.50,.556,.259,.086,.053,.038),
 (1.183,.179,.435,.53,.231,.078,.032,.037),
 (1.271,.164,.376,.52,.19,.054,.012,.032),
 (1.341,.154,.278,.509,.196,.039,.010,.026)]
@lru_cache(None)
def pod_const(z):return sample(PODS,z)
def section_x(z,t):
    a,w,h,l,b,d,r=pod_const(z)
    sag=.015*exp(-((z-.04)/.58)**2)
    x,y=sample([(0,a,h+.004),(.38,lerp(a,w,.39),h-sag),(.68,lerp(a,w,.67),h-sag*.46),
            (.895,w-r*1.29,h-.001),(1,w-r*.56,h-.006),
            (1.14,w-r*.19,h-.016),(1.31,w-r*.035,h-.035),
            (1.49,w,lerp(h-.036,l,.164)),
            (1.93,w-.007,lerp(h-.036,l,.574)),
            (2.27,w-b*.28,lerp(h-.036,l,.886)),(2.41,w-b*.49,l+.012),
            (2.54,w-b,l),(2.82,w-b-.035,l-.009),
            (3.14,lerp(w-b,a,.34),l-.022-d*.11),
            (3.55,lerp(w-b,a,.659),l-.022-d*.68),
            (3.76,lerp(w-b,a,.807),l-d-.014),
            (4,a-.026,l-d),(4.41,a-.047,l-d+.071),
            (4.78,a-.01,h-.045),(5,a,h+.004)],t)
    # 从 BWT 下方压出回凹，后段外壳仍顺着收腰圆顺过渡到散热通道。
    groove=ease((z+.1)/.33)*(1-ease((z-.655)/.289))
    recess=ease((.438-y)/.116)*(1-ease((.321-y)/.083))
    return x-.051*groove*recess*(1-ease((t-2.2)/.6)),y
def pod(s,z,t,off=0):
    x,y=section_x(z,t)
    return point(s*(x+off),y,z)
def pod_side(s,z,y,off=.00131):
    # 给浮印取同一曲面的弧度，避免侧箱收腰处离壳。
    lo,hi=.99,2.54
    for _ in range(15):
        mid=(lo+hi)*.5
        if section_x(z,mid)[1]<y:hi=mid
        else:lo=mid
    return pod(s,z,.5*(lo+hi),off)

def boundary(z):
    return .36+.642*(1-ease((z+.483)/.21))+.58*ease((z-.129)/1.07)
def weave_start(z):
    return 2.65-.05*ease((z+.46)/.5)-.17*ease((z-.155)/.19)-.31*ease((z-.9)/.4)
def inlet(s,t,r=0):
    x,y=sample([(0,.263,.626),(.38,.361,.631),(.68,.46,.633),(.895,.512,.631),
        (1,.532,.628),(1.14,.549,.619),(1.31,.558,.607),(1.49,.562,.589),
        (1.93,.558,.539),(2.27,.546,.517),(2.41,.525,.509),
        (2.54,.502,.504),(2.82,.467,.496),(3.14,.42,.478),
        (3.55,.352,.44),(3.76,.317,.43),(4,.277,.43),
        (4.41,.255,.445),(4.78,.253,.598),(5,.267,.626)],t)
    return point(s*x,y,-.672+.023*(.625-y)/.2+r)

for s in sides:
    suf=side(s)
    def pod_strip(u,v,k):
        z=lerp(-.654,1.341,u)
        a,w,h,l,b,d,r=pod_const(z)
        line= .895-.868*(1-ease((z+.511)/.261))+.44*ease((z-.308)/.804)+.4*ease((z-1.074)/.21)
        rear=ease((z-1.119)/.198)
        low=weave_start(z)
        line+=rear*(low-line)*.936
        bands=[0,line,low,4,5]
        return pod(s,z,lerp(bands[k],bands[k+1],v))
    for k,(mat,title,nv,direction) in enumerate([('Carbon','Recessed cooling shelf',28,(0,1,0)),('Bleu Alpine','Rolled shoulder',54,(s,.24,0)),('Carbon','Undercut',26,(0,-1,0)),('Dry carbon','Inboard web',12,(-s,0,0))]):
        # 整体共用法向，接缝处用相邻曲线的割线修正。
        n=steps(154,105,58)
        o=surf(title+' '+suf,mat,n,nv,lambda u,v:pod_strip(u,v,k),direction,1 if k in (0,2) else 0)
        if k<=2:
            normals=[]
            for j in range(nv+1):
                for i in range(n+1):
                    u=i/n;v=j/nv
                    if j not in (0,nv) or j==0 and k==0 or j==nv and k==2:
                        norm=o.data.vertices[j*(n+1)+i].normal
                        normals.append(norm[:])
                        continue
                    dz=pod_strip(min(1,u+.003),v,k)-pod_strip(max(0,u-.003),v,k)
                    a=pod_strip(u,1-.005,k-1) if j==0 else pod_strip(u,v-.005,k)
                    b=pod_strip(u,.005,k+1) if j==nv else pod_strip(u,v+.005,k)
                    normal=dz.cross(b-a).normalized()*s
                    normals.append(convert(normal))
            o.data.normals_split_custom_set_from_vertices(normals)
    def lip(u,v):
        t=5*u
        p=pod(s,-.654,t)
        q=inlet(s,t)
        l=p.lerp(q,sine01(v))
        l.z-=sin(pi*v)*min(.029,.32*(q-p).length)
        return l
    surf('Inlet  /  rolled blue lip '+suf,'Bleu Alpine',156,15,lip,(0,0,-1),2)
    def funnel(u,v):
        p=inlet(s,u*5)
        q=point(s*(.426+(abs(p.x)-.4)*.78),.521+(p.y-.53)*.82,-.353)
        return p.lerp(q,v)+point(0,-.008*sin(pi*v),0)
    grid('Inlet  /  inner carbon wall '+suf,'Dry carbon',156,22,funnel,lambda p,u,v:(u*9.4,v*2.9),aim=(0,1,0))
    edge('Inlet  /  black return','Carbon',lambda u:inlet(s,5*u,-.0013),.0068,156,12)
    centre=point(s*.43,.512,-.345)
    surf('Radiator  /  inner face '+suf,'Shadow',136,6,lambda u,v:funnel(u,1).lerp(centre,v*.999),(0,0,-1),2)
    if DETAIL:
        for i in range(36):
            x=.32+i*.00612
            y=.461+.056*ease((x-.32)/.151)
            rod('Radiator fin','Satin',(s*x,y,-.376),(s*x,.589,-.376),.00081,6)
    # 收腰和底板之间的单独竖向腰板。
    def under(u,v):
        z=lerp(-.465,1.397,u)
        p=pod(s,z,3.041)
        q=point(s*(.285+.038*ease((z+.1)/.4)-.113*ease((z-.75)/.55)),.089+.014*ease(z/1.4),z)
        return q.lerp(p,v)+point(-s*.038*sin(v*pi),0,0)
    surf('Cooler  /  waist infill '+suf,'Dry carbon',87,18,under,(s,0,0))
    surf('Cooler exit '+suf,'Duct',104,3,lambda u,v:pod(s,1.341,5*u).lerp(point(s*.23,.421,1.349),v*.998),(0,0,1),2)
    for z in (-.61,1.227):
        crease(lambda u:pod(s,z,.13+u*3.04,.00049),84,.00113)
    for z in [-.22,.018,.228,.424,.652,.884,1.068,1.193]:
        p=pod(s,z,.155)
        bolt(p,(0,1,.085),.0038,'Aluminium','Top tray')
    def side_mark(key,z,w,high,low,rise=0):
        def at(u,v):
            t=-s*(u-.5)
            q=z+w*t
            h,l=pod_const(q)[2:4]
            upper=min(h-.011,high+rise*t)
            lower=max(l+.009,low+rise*t)
            return pod_side(s,q,lerp(lower,upper,v),.00137)
        stamp(key,at,(s,.04,.13),steps(94,61,38) if w>.45 else 32,38 if w>.45 else 13,suf)
    side_mark('MSC',-.397,.369,.639,.533,-.004)
    side_mark('BWT side',.32,.753,.637,.385,-.008)
    side_mark('Change',.81,.116,.554,.427,-.01)
    side_mark('Windhager',.815,.138,.397,.362,-.008)
    side_mark('ADA',1.02,.136,.439,.363,-.006)
