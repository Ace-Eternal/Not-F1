"""Codex · 2026-12-26。原曲面射线定位、翼片连接、镜壳包边、线夹及热端细节。"""
seats=[]
def surface(k,point,axis,travel=.09):
    a=V(axis).normalized()
    p,n,face,dist0=trees[k].ray_cast(V(point)+a*travel,-a,travel*2)
    if p is None:return None
    if n.dot(a)<0:n=-n
    return p,n,face
def insert(k,point,axis,r=.0032,label='Panel • quarter turn',travel=.09,mat='Ti oxide'):
    hit=surface(k,point,axis,travel)
    if not hit:return
    p,n,face=hit
    bolt(p,n,r,mat,label)
    seats.append(dict(mesh=k,face=face,label=label,p=list(p),n=list(n),radius=r))
def outline(k):
    # 镜面原有四十条独立边，按拓扑顺序走完一周。
    d,p=original(k);tri=d['tri']
    edges=np.sort(np.stack([tri,np.roll(tri,1,axis=1)],2).reshape(-1,2),1)
    pairs,count=np.unique(edges,axis=0,return_counts=True)
    chain={}
    for a,b in pairs[count==1]:
        chain.setdefault(a,[]).append(b)
        chain.setdefault(b,[]).append(a)
    current=min(chain);ring=[current]
    while len(ring)<len(chain):
        current=next(e for e in chain[current] if e not in ring)
        ring.append(current)
    return p[ring]
def ferrule(name,p,q,r=.004):
    p,q=V(p),V(q)
    rod(name+' • braid','Black',p,q,r,10)
    for u,v in ((.19,.34),(.38,.64),(.68,.81)):
        rod(name+' • crimp','Steel' if u!=.38 else 'Gunmetal',p.lerp(q,u),p.lerp(q,v),r*1.21,12)
def bodywork():
    for s in sides:
        tag=side(s)
        section('09  •  Bodywork hardware')
        # 整流罩与鼻锥顶缘的四分之一转紧固件，按实测法线沉入树脂层。
        for x,z in ((.101,-1.872),(.123,-1.663),(.135,-1.485),(.158,-1.312),
                    (.172,-1.165),(.256,-.822),(.45,-.298),(.575,-.049),(.558,.244),
                    (.453,.512),(.426,.692),(.35,.884),(.266,1.193),(.243,1.374)):
            insert(1,(s*x,.54,z),(0,1,0),.00312,'Body • Dzus',.45)
        for x,y,z in [(.294,.642,-.48),(.312,.574,-.253),(.655,.434,.012),
                (.641,.409,.312),(.514,.369,.638),(.44,.29,1.024),(.292,.346,1.28)]:
            insert(1,(s*x,y,z),(s,0,0),.00347,'Cowling • seat',.22,'Gunmetal')
        for y,z in ((.777,-.741),(.869,-.658),(.853,-.71)):
            insert(3,(s*.259,y,z),(s,0,0),.0031,'Halo • screw',.121)
        # 连接缝按曲面重新投影，遇到进气口、凹部或跨缝时断开。
        for z,x0,x1 in ((-1.72,.034,.134),(-1.438,.022,.143),(.927,.3,.51)):
            row=[]
            for x in np.linspace(x0,x1,28):
                hit=surface(1,(s*x,.484,z-.08*(x-x0)),(0,1,0),.394)
                if not hit or (row and (row[-1]-hit[0]).length>.018):break
                row.append(hit[0]+hit[1]*.00008)
            if len(row)>4:pipe('Joint • panel gap','Duct',row,.00054,5)
        section('04  •  Fixed front wing')
        # VTX 网格 176 的槽缝支柱本身保留。按支柱两端配置销、夹板与锁紧机构。
        data,p=original(176)
        for j in (20,21,22,23,24,25,26) if s>0 else (19,18,17,16,15,14,13):
            v=p[data['tri'][data['index']==j].reshape(-1)]
            for k in (0,1):
                idx=np.argmin(v[:,2]) if not k else np.argmax(v[:,2])
                t=V(v[idx]);t.x=s*abs(v[:,0]).mean()
                insert(176,t,(0,1,0),.00242,'Slot • captive pin',.021,'Gunmetal')
        for x,z in ((.191,-2.915),(.305,-2.941),(.533,-2.848),(.69,-2.731),
                    (.816,-2.656),(.852,-2.608),(.839,-2.559),(.093,-2.995),(.092,-2.745)):
            insert(176,(s*x,.262,z),(0,1,0),.00254,'Foil • insert',.138,'Graphite')
        for y,z in [(.20,-2.843),(.19,-2.709),(.213,-2.557),(.281,-2.507),(.318,-2.536)]:
            insert(176,(s*.966,y,z),(s,0,0),.0031,'Endplate • clamp',.039,'Ti oxide')
        # 螺纹调节位位于原前翼外侧夹片，仅机械展示，不绑定 DRS。
        a=surface(176,(s*.862,.206,-2.62),(0,1,0),.08)
        b=surface(176,(s*.861,.23,-2.536),(0,1,0),.1)
        if a and b:
            p=a[0]+a[1]*.0032;q=b[0]+b[1]*.0035
            rod('Flap • stay','Graphite',p,q,.0027,10)
            rod('Flap • turnbuckle','Ti oxide',p.lerp(q,.26),p.lerp(q,.61),.0041,6)
            for t in (.28,.61):rod('Turnbuckle • lock','Gunmetal',p.lerp(q,t-.031),p.lerp(q,t+.038),.005,6)
            for pt in (p,q):
                rod('Front • clevis','Titanium',pt-V((.005,0,0)),pt+V((.005,0,0)),.0056,12)
                bolt(pt+V((s*.005,0,0)),(s,0,0),.0028,'Steel','Link • pin')
        section('05  •  Suspension')
        for m in ((79,80,81,82,75,76) if s>0 else (83,85,86,84,77,78)):
            d,p=original(m)
            for end in [False,True]:
                x=abs(p[:,0]);q=p[x>(x.max()-.012)] if end else p[x<(x.min()+.01)]
                c=V(q.mean(0));n=V((s,0,0))
                if not end and abs(c.x)<.05:continue
                # 悬架端耳和销套共用原杆端部轴心。
                rod('Wishbone • bush','Gunmetal',c-n*.009,c+n*.009,.0104,18)
                for side0 in [-1,1]:
                    bolt(c+n*.009*side0,n*side0,.0049,'Titanium','Wishbone • journal')
                insert(m,(s*min(x.max()-.021,max(x.min()+.016,abs(c.x))),c.y,c.z),
                       (0,1,0),.00287,'Suspension • keeper',.032,'Graphite')
        with attach('KingF'+tag):
            for z,y in [(-2.21,.469),(-2.123,.619),(-2.085,.678),(-1.847,.516),(-1.927,.35)]:
                insert(51 if s<0 else 62,(s*.638,y,z),(-s,0,0),.0034,'Fence • anchor',.098)
        section('08  •  Optics')
        arc=outline(165 if s<0 else 163)
        pipe('Mirror • rubber edge '+tag,'Rubber',arc,.00175,8,closed=True)
        pipe('Mirror • polished bevel '+tag,'Graphite',[V(p)+V((0,0,.001)) for p in arc],.00094,7,closed=True)
        for x,z in ((.54,-.875),(.683,-.89)):
            insert(166 if s<0 else 164,(s*x,.742,z),(0,1,0),.00203,'Mirror • retainer',.038,'Gunmetal')
        for y,z in ((1.095,-.119),(1.05,-.119),(1.112,.018)):
            insert(18,(s*.046,y,z),(s,0,0),.00311,'Camera • screw',.116)
        section('06  •  Rear wing')
        h=V(CAL['hinge'])
        h.x=s*.5197
        rod('DRS • trunnion','Gunmetal',h-V((s*.006,0,0)),h+V((s*.009,0,0)),.00645,22)
        bolt(h+V((s*.009,0,0)),(s,0,0),.004,'Titanium','DRS • shaft cap')
        for y,z in ((.69,2.064),(.754,2.127),(.831,2.165),(.855,2.209)):
            insert(99,(s*.61,y,z),(s,0,0),.0029,'Tail • lock',.118,'Gunmetal')
        with attach('RearFlap'):
            for x,z in ((.507,2.111),(.493,2.056),(.022,2.096)):
                insert(98,(s*x,.96,z),(0,1,0),.00221,'DRS • link fastener',.076,'Graphite')
        section('12  •  Rain light clusters')
        # 侧向灯带沿 W14 后翼端板曲线取样，不使用直立 2026 灯带。
        lamp=original(100)[1];lamp=lamp[lamp[:,0]*s>0]
        for j,y in enumerate(np.linspace(.719,.858,12)):
            q=lamp[abs(lamp[:,1]-y).argsort()[:12]]
            n=V((s*np.interp(y,[.711,.741,.775,.815,.85,.866],[.531,.543,.562,.592,.623,.635]),y,q[:,2].max()+.0013))
            # 灯珠长边沿边板切线。
            angle=-s*atan(lerp(.46,.861,j/11))
            for label,mat,r0,depth in [('reflector','Gunmetal',.006,0),('optic','Red lens',.0049,.0013),('LED','Red diode',.0028,.0024)]:
                block('Tail • '+label,mat,n+V((0,0,depth)),(r0*1.23,r0*1.84,.0016),.00049,Matrix.Rotation(angle,3,'Z'))
    section('06  •  Rear wing')
    # 液压作动器两端铰接。驱动器依据同一活动片角度实时求方向与长度。
    P=V(CAL['origins']['Actuator']);Q=V((0,.932,2.075))
    group('HydraulicDRS',P,'Chassis')
    with attach('HydraulicDRS'):
        rod('DRS • cylinder','Graphite',P,P.lerp(Q,.46),.0059,22)
        rod('DRS • seal','Ti oxide',P.lerp(Q,.42),P.lerp(Q,.485),.0069,22)
    with attach('Actuator'):
        rod('DRS • piston','Steel',P.lerp(Q,.246),Q,.00362,20)
    for owner,c in (('Chassis',P),('RearFlap',Q)):
        with attach(owner):
            rod('DRS • pin','Gunmetal',c-V((.009,0,0)),c+V((.009,0,0)),.0064,18)
            for s in sides:bolt(c+V((s*.009,0,0)),(s,0,0),.0039,'Ti oxide','DRS • shoulder')
    section('12  •  Rain light clusters')
    d,q=original(7)
    for j in np.unique(d['index']):
        x,y,z=q[d['tri'][d['index']==j].ravel()].mean(0)
        rod('Rain • cup','Gunmetal',(x,y,z+.00048),(x,y,z+.0021),[.0101,.00945],20)
        rod('Rain • metallized reflector','Bare alloy',(x,y,z+.0021),(x,y,z+.00246),.00851,20)
        oval('Rain • ruby lens','Red lens',(x,y,z+.00273),(.0079,.0079,.0026),16)
        disk('Rain • die','Red diode',(x,y,z+.00542),.00465,2,n=16)
    for s in sides:
        for y in (.357,.482):bolt((s*.036,y,2.193),(0,0,1),.00245,'Graphite','Lamp • retainer')
    section('08  •  Optics')
    for z,rad,mat in [(-.146,.0091,'Black'),(-.1498,.0075,'Graphite'),(-.151,.0058,'Lens')]:
        rod('Camera • optics',mat,(0,1.009,z),(0,1.009,z-.0021),rad,28)
    section('03  •  Original cockpit')
    for k in (23,33):
        d,p=original(k)
        for z in ([-.86,-.746,-.571,-.398] if k==23 else [-.697,-.596,-.511,-.446]):
            near=p[abs(p[:,2]-z).argsort()[:11]]
            c=V(near.mean(0));a=V((0,0,1))
            if k==33 and z>-.6:a=V((0,-.48,.88))
            rod('Loom • clip','Satin',c-a*.0043,c+a*.0043,.009,14)
            rod('Loom • stripe','Titanium',c-a*.001,c+a*.001,.00928,14)
    ferrule('Loom • strain relief',(.233,.469,-.705),(.253,.469,-.724),.00538)
    (ROOT/'checks/fasteners.json').write_text(json.dumps(seats,indent=1))
    print('Surface seats',len(seats))
def outlet():
    section('13  •  Thermal protection')
    # 用 94 号排气管末端截面的斜率建立局部管轴与径向基。
    n=V((0,.201,.97959)).normalized();b=V((0,n.z,-n.y));a=V((1,0,0))
    c=V((.000794,.61481,2.0515))
    def at(t,r,z):return c+n*z+(a*sin(t)+b*cos(t))*r
    for label,mat,pr in [
        ('Band','Inconel',[(-.098,.0463),(-.08,.04669),(-.063,.04678)]),
        ('Straw oxide','Tail gold',[(-.063,.04678),(-.057,.04684),(-.048,.04684)]),
        ('Blue oxide','Heat',[(-.048,.04684),(-.041,.04684),(-.032,.04682)]),
        ('Diffusion','Inconel',[(-.032,.04682),(-.02,.04676),(-.012,.04676)]),
        ('Lip','Ti oxide',[(-.012,.04676),(-.003,.0468),(.00052,.0466),(.0011,.04644),
                           (.0015,.04576),(.00161,.0447),(.00155,.0429),(.00089,.0415),(-.0006,.04104)]),
        ('Inner wall','Duct',[(-.0006,.04104),(-.021,.04098),(-.046,.0409),(-.097,.04038)])]:
        def pt(u,v):
            z,r=pr[round(v*(len(pr)-1))]
            return at(tau*u,r,z)
        grid('Turbo • '+label,mat,112,len(pr)-1,pt,flip=True)
    for j,z in enumerate((-.061,-.032,-.011)):
        pipe('Exhaust • stacked weld','Titanium' if j!=1 else 'Inconel',
              [at(tau*i/192,.04684+.00023*cos(i*pi/2),z+.00013*sin(i*pi/2)) for i in range(192)],
              .00084,7,closed=True)
    grid('Turbo • baffle','Shadow',64,1,lambda u,v:at(tau*u,.0405*max(.001,v),-.093))
bodywork()
outlet()
