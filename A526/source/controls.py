"""2026-12-26 · Codex。A526 方向盘、快拆、拨片、座椅和安全带。局部轮体尺寸以毫米记录。"""

def build_instruments():
    # 图像测量以方向盘握把最大宽度约 280 mm 为基准。所有前面控件均在同一斜面中。
    section('00  •  Moving assemblies')
    group('WheelIncline',WC,'Chassis').rotation_euler.x=radians(-16)
    group('Rack',WC,'WheelIncline')
    MODEL['wheelIncline']=-16
    MODEL['rackCenter']=list(WC)

    def wp(x,y,d):
        return point(x*.001,WC.y+y*.001,WC.z+d*.001)

    material('Wheel  /  satin vinyl','12131c',.045,.454)
    material('Wheel  /  gloveside','151720',.016,.494,None,0,'Microfibre',.826)
    material('Wheel  /  ceramic black','0d0f16',.42,.228,None,.134)
    material('Wheel  /  printed cap','f6f6ff',.008,.242,'Transfers',.051)
    material('Wheel  /  dial ground','11131c',.041,.38,None,.079)
    shader('Wheel  /  dial ground').inputs['Specular IOR Level'].default_value=.155
    shader('Wheel  /  dial ground').inputs['Coat Roughness'].default_value=.31
    material('Wheel  /  milled housing','171923',.61,.269,None,.19)
    material('Wheel  /  stencil yellow','d6e01b',.15,.288)
    material('Wheel  /  lens mask','070910',.15,.27,None,.12)
    material('Wheel  /  clutch face','171a1f',.12,.417)
    material('Wheel  /  graphite badge','333545',.37,.36)
    material('Wheel  /  satin carbon','26262f',.26,.39,'Carbon',.077,'Carbon',.254)
    for key,rough in [('Wheel  /  gloveside',.494),('Wheel  /  satin carbon',.412)]:
        tree=mats[key].node_tree
        dst=shader(key).inputs['Roughness']
        for link in list(dst.links):tree.links.remove(link)
        dst.default_value=rough
    shader('Wheel  /  gloveside').inputs['Sheen Weight'].default_value=.031
    for suffix,level in [('gloveside',.229),('satin vinyl',.245),('satin carbon',.266),('printed cap',.204)]:
        shader('Wheel  /  '+suffix).inputs['Specular IOR Level'].default_value=level
    shader('Screen').inputs['Coat Weight'].default_value=.019
    shader('Screen').inputs['Specular IOR Level'].default_value=.072
    shader('Screen').inputs['Roughness'].default_value=.324
    shader('Screen').inputs['Metallic'].default_value=.015
    shader('Screen').inputs['Emission Strength'].default_value=.586
    vinyl='Wheel  /  satin vinyl'
    mould='Wheel  /  gloveside'
    ceramic='Wheel  /  ceramic black'
    anod='Wheel  /  milled housing'
    mask='Wheel  /  lens mask'
    woven='Wheel  /  satin carbon'

    def smooth_loop(points,div=None):
        div=div or steps(3,2,1)
        q=[V((x,y)) for x,y in points]
        c=[q[-1]]+q+q[:2]
        return [cat(c,1+i/div) for i in range(len(q)*div)]

    def half(points):
        return points+[(-x,y) for x,y in reversed(points) if x>0]

    def laminate(name,mat,outline,d,t,r,curve=True,twill=0):
        # 壳体边缘另展纹理，避免侧边碳纹挤成一条线。
        contour=smooth_loop(outline) if curve else outline
        p=[(x*.001,WC.y+y*.001) for x,y in contour]
        obj=slab(name,mat,p,WC.z+d*.001,t*.001,axis=2,chamfer=r*.001)
        meshdata=obj.data
        if mat in (woven,'Dry carbon'):
            uv=meshdata.uv_layers.new(name='UVMap')
            scale=twill or 8.22
            for poly in meshdata.polygons[:2]:
                for li in poly.loop_indices:
                    i=meshdata.loops[li].vertex_index%len(p)
                    x,y=p[i]
                    if twill:x,y=(x+y)*.70710678,(y-x)*.70710678
                    uv.uv[li].vector=(x*scale,y*scale)
            length=0
            for i,poly in enumerate(meshdata.polygons[2:]):
                end=length+dist(p[i],p[(i+1)%len(p)])
                for li in poly.loop_indices:
                    k=meshdata.loops[li].vertex_index
                    uv.uv[li].vector=(scale*(length if k%len(p)==i else end),scale*t*.001*(k//len(p)))
                length=end
        if obj.modifiers:
            obj.modifiers[0].harden_normals=True
            obj.modifiers[0].segments=steps(4,2,1)
            # 层压件外侧保留宽圆角，长边中点不产生细碎折线。
            obj.modifiers[0].angle_limit=.42
        return obj

    def disc(title,mat,x,y,d,r,key=None,n=None,turn=0):
        n=n or steps(48,28,16)
        co=cos(turn);si=sin(turn)
        def uv(p,u,v):
            a=(p[0]*1000-x)/r
            b=((p[1]-WC.y)*1000-y)/r
            s=.5+.5*(a*co+b*si)
            t=.5+.5*(b*co-a*si)
            return tile(key,s,t) if key else (s,t)
        ob=disk(title,mat,wp(x,y,d),r*.001,axis=2,uv=uv if key else None,n=n)
        if key:ob['Transfer']=key;ob.visible_shadow=False
        return ob

    def spin(title,mat,x,y,profile,n=None,cap=False):
        # 纵剖面为半径和深度对。轮轴朝车手，倒角和沟槽在所有视角都为实体。
        n=n or steps(40,24,14)
        pts=[]
        faces=[]
        for j,(r,d) in enumerate(profile):
            for i in range(n):
                a=tau*i/n
                pts.append(wp(x+r*cos(a),y+r*sin(a),d))
                if j:
                    k=(j-1)*n+i
                    l=(j-1)*n+(i+1)%n
                    faces.append((k,l,l+n,k+n))
        if cap:
            faces.extend([tuple(range(n))[::-1],tuple(range(len(pts)-n,len(pts)))])
        ob=mesh(title,mat,pts,faces)
        if cap:
            for f in ob.data.polygons[-2:]:f.use_smooth=False
        return ob

    def vent(title,mat,x,y,d,w,h,t,r):
        return block(title,mat,wp(x,y,d),(w*.001,h*.001,t*.001),r*.001)

    def retainer(x,y,d,r=1.8,title='Panel'):
        bolt(wp(x,y,d),(0,0,1),r*.001,'Nut' if title in ('Pod','Index pod') else 'Titanium',title)

    def case():
        section('12  •  Steering   /   laminated chassis')
        shell=half([(0,87.2),(43,86.5),(65,84.7),(85,78.2),(100,69.8),
                    (111.5,59.4),(118.2,51),(119,39),(110.8,29.5),(96.3,30.1),
                    (87.4,31.9),(80,27.1),(76.8,20.8),(77.1,14.7),(80.2,9.5),
                    (94,9.4),(105,13),(112,13.3),(116,4),(115,-12),(108.7,-17.9),
                    (90.2,-17.5),(82.4,-20.6),(77.1,-28.2),(76.4,-43.6),
                    (80.3,-54.6),(90.2,-60.8),(101.1,-61.1),(106,-67.4),
                    (100,-81.8),(90.5,-86),(72,-80.3),(50,-75.5),(25,-72.6),(0,-71.4)])
        laminate('Wheel  /  monolithic yoke','Carbon',shell,-5,28,3.35)
        electronics=half([(0,81),(54,80),(73,73),(79,60),(66,18),(60,-41),(50,-57),(0,-61)])
        laminate('Electronics  /  rear capsule','Dry carbon',electronics,-20.8,12,3.65)
        fascia=half([(0,85.8),(56,85.5),(64.8,84.1),(64.5,78.5),(61.8,75.4),(61.8,50.8),
                     (59.8,47.3),(55,44),(53.5,35.5),(53.3,8.3),(51.6,-36),(53.4,-45.4),
                     (62.3,-55.1),(61,-60.5),(47.5,-65.4),(0,-66.9)])
        laminate('SECU  /  checker weave fascia',woven,fascia,9.27,3.22,.9,twill=8.84)
        for s in sides:
            bank=[(x*s,y) for x,y in [(64.7,82.6),(75,80.6),(87.3,75.1),(92,69.3),(90.9,55.2),
                                       (83.1,31.7),(75.5,12.3),(73.1,-12),(71.6,-41.4),(68.2,-51.1),
                                       (64,-56.4),(54.1,-45),(52,-38.8),(53.6,17.5),(54.4,42.7),
                                       (61.4,48.8),(62.3,56.4),(62.6,76.5)]]
            laminate('Switch island  /  '+side(s),vinyl,bank,10.18,5,.91)
            retainer(66*s,72.4,12.78,1.43,'Switch panel')
            retainer(57*s,41.5,12.78,1.31,'Switch panel')
            retainer(91*s,39.5,11.23,2.28,'Index pod')
        # 上缘字标向上倾斜，驾驶位能看见金属压边和背侧品牌。
        top=half([(0,91.6),(46,90.5),(62,88.3),(65,86.6),(64.6,81.9),(58.2,81),(0,81.6)])
        laminate('SECU  /  upper nameplate',woven,top,-1.3,25.5,1.15,twill=8.84)
        plate('BWT',wp(0,86.31,11.63),.0198,.00515,label='upper ridge')
        for s in sides:plate('Alpine',wp(41.4*s,85.27,11.63),.034,.00288,label='upper ridge')
        # 独立图层可在游戏内换成实时仪表，曲面胶圈与倒角玻璃独立于发光面。
        vent('SECU  /  matte surround',mask,0,45.4,11.3,100.6,54.3,3.3,1.62)
        vent('SECU  /  smoked bevel',anod,0,45.4,12.38,98.5,52.25,2.52,1.19)
        vent('SECU  /  gasket','Shadow',0,45.4,13.59,96.25,50.38,1.19,.52)
        def display(u,v):
            return wp((u-.5)*94,(v-.5)*49.1+45.4,14.35)
        lcd=grid('Telemetry','Screen',1,1,display,lambda p,u,v:(u,v),aim=(0,0,1))
        lcd['Surface']='1280 x 704'
        # 15 颗换挡指示灯和左右三联列灯，各自有独立灯座和折射罩。
        vent('Shift  /  binnacle',mask,0,76.39,11.35,97.3,8.56,3.45,1.68)
        for i in range(15):
            x=6.165*(i-7)
            spin('Shift  /  optic cup',anod,x,76.46,[(2.405,12.61),(2.42,13.08),(2.15,13.49),(1.91,13.45),(1.8,13.11)],steps(24,18,12))
            key=['Shift green','Shift red','Shift blue'][i//5] if i<13 else 'LED off'
            bulb=oval(f'Shift {i+1:02d}',key,wp(x,76.46,13.34),(.00181,.00181,.00081),steps(22,14,10))
            bulb['LED']=i
        for s in sides:
            vent('Marshal  /  mask '+side(s),mask,55.72*s,63.67,11.75,7.22,19.81,3.59,1.79)
            for j in range(3):
                y=69.49-5.79*j
                spin('Marshal  /  socket',ceramic,55.72*s,y,[(2.52,13.15),(2.52,13.5),(2.26,13.81),(1.89,13.81),(1.89,13.44)],steps(24,16,12))
                oval('Marshal  /  '+side(s)+str(j),'LED off',wp(55.72*s,y,13.81),(.00179,.00179,.00075),steps(18,12,10))

    def switchbank():
        section('13  •  Steering   /   tactile controls')
        banks=[['N','B','+10 -1','CLOSE','A','HPP'],['PIT','R','+1','OPEN','OK','BOX']]
        positions=[(80.43,63.47),(73.61,43.35),(65.98,24.01),(62.35,2.72),(61.71,-18.04),(60.24,-39.1)]
        for k,s in enumerate(sides):
            for j,(x0,y) in enumerate(positions):
                x=x0*s
                name=banks[k][j]
                if name=='N':
                    spin('Neutral safety bezel',vinyl,x,y,[(10.9,12),(11,13.41),(10.55,14.27),(9.86,14.52),(9.35,13.88),(9.35,12.23)])
                spin('Button  /  neck '+name,'Shadow',x,y,[(7.38,12.12),(7.3,13.24),(6.95,13.91),(6.29,14.26),(5.93,14.06),(5.89,12.7)])
                spin('Button  /  seal '+name,ceramic,x,y,[(5.83,12.55),(6.13,14.36),(6.07,15.17),(5.88,15.58),(5.74,15.43),(5.70,14.05)])
                key=f'Button {k}{j}'
                if name=='OPEN':group('AeroButton',wp(x,y,16.1),'Rack')
                with attach('AeroButton' if name=='OPEN' else 'Rack'):
                    # 键帽和字符同一 UV 岛，自身带软边，不会有方形贴纸露出。
                    def button(u,v):
                        d,r=sample([(0,14.47,5.45),(.29,16.4,5.57),(.46,17.36,5.09),(.59,17.96,4.05),(.76,18.33,2.64),(1,18.49,.017)],v)
                        return wp(x+r*cos(u*tau),y+r*sin(u*tau),d)
                    def tex(p,u,v):
                        return tile(key,.5+(p.x*1000-x)/14.26,.5+((p.y-WC.y)*1000-y)/14.26)
                    cap=grid('Button  /  '+name,'Wheel  /  printed cap',steps(32,24,16),steps(12,8,6),button,tex,aim=(0,0,1))
                    cap['Transfer']=key
                if 1<=j<5:
                    nx,ny=positions[j+1]
                    cx,cy=(x0+nx)*.5,(y+ny)*.5
                    profile=[(s*(cx+a),cy+b-(x0-nx)*a/20.) for a,b in [
                        (-7.4,-1.6),(-7.25,2.67),(-4.38,1.52),(0,.32),(4.25,1.48),(7.25,2.52),
                        (7.2,-1.97),(3.3,-1.65),(0,-1.02),(-3.58,-1.5)]]
                    laminate('Button  /  finger stop',vinyl,profile,13.11,3.34,.67)

    def selectors():
        section('13  •  Steering   /   tactile controls')
        # 四个刻度盘的正上方读数不同。沿用图集中已绘制的正立数字，逐字排版；
        # 铭牌在拨柄后被遮挡的位置按同一 14 位字盘补全。
        def legend(key,x,y,r):
            first={'STRAT':6,'HPP':1,'EXIT':3,'HS':13.5}[key]
            disc('Selector  /  hairline '+key,'Nut',x,y,11.747,r-.1)
            disc('Selector  /  legend base '+key,'Wheel  /  dial ground',x,y,11.76,r-.26)
            points=[];quads=[];uv=[]
            for digit in range(1,15):
                src=tau*(digit-2.5)/14
                dst=tau*(digit-first)/14
                x0=x+(r-2.54)*sin(dst)
                y0=y+(r-2.54)*cos(dst)
                w=19.74 if digit>=10 else 11.81
                i=len(points)
                for dx,dy in ((-w,-16.2),(w,-16.2),(w,16.2),(-w,16.2)):
                    points.append(wp(x0+dx*.0965,y0+dy*.0965,11.801))
                    u=134*sin(src)+dx
                    v=134*cos(src)+dy
                    k=min(1.,156.5/hypot(u,v))
                    uv.append(tile('Dial 0',.5+k*u/322,.5+k*v/322))
                quads.append((i,i+1,i+2,i+3))
            face=mesh('Selector  /  '+key+' legend','Transfer',points,quads,uv,False)
            face.visible_shadow=False
            face['Transfer']='Dial 0'
        # 字盘固定在面板，旋柄单独绕中心轴运动。指针对应照片中的静止设置。
        slots=[('STRAT',-36.1,-8.4,14.27,66),('HPP',36.1,-8.4,14.27,1.5),
               ('EXIT',-34.89,-42.85,14.37,14),('HS',34.89,-42.85,14.37,-33),
               ('Multifunction',0,-22.46,23.84,0)]
        for i,(key,x,y,r,angle) in enumerate(slots):
            center=i==4
            spin('Selector  /  face seat '+key,'Anodised',x,y,[(r+.17,10.68),(r+.18,11.31),(r-.06,11.68),(r-.19,11.71)],steps(68,44,24))
            if center:
                disc('Selector  /  '+key+' legend','Transfer',x,y,11.76,r-.12,'Multifunction',steps(88,60,28))
            else:
                legend(key,x,y,r)
                plate(key,wp(x,y+18.28,11.1),.01677,.00534)
            hub=group('Dial'+key,wp(x,y,12),'Rack')
            hub.rotation_euler.y=radians(angle)
            with attach(hub.name):
                r0=11.73 if center else 7.72
                spin('Selector  /  shoulder '+key,ceramic,x,y,[(r0-.67,11.74),(r0,12.17),(r0,13.44),
                      (r0-.42,14.11),(r0-1.08,14.74),(r0-1.66,14.84)],steps(48,32,16),True)
                if center:
                    for j in range(21):
                        a=tau*j/21
                        ax=x+cos(a)*9.86;ay=y+sin(a)*9.86
                        rod('Selector  /  serration',anod,wp(ax,ay,14.42),wp(ax,ay,15.66),.00087,9)
                    spin('Multi  /  drive',anod,x,y,[(9,14.35),(9.68,15.61),(9.34,17.86),(8.59,18.03)],48,True)
                    # 中轴主旋柄是防滑的直立长柄，有明确指向、平底和双侧拇指凹槽。
                    profile=half([(0,11.7),(2.8,11),(3.65,9.2),(3.63,4.1),(5.19,2.13),
                                  (5.25,-1.83),(3.84,-4.1),(3.79,-10.11),(3.05,-11.65),(0,-12.05)])
                    laminate('Multi  /  bridge '+key,ceramic,[(x+u,y+v) for u,v in profile],20.28,9.58,1.57)
                    vent('Multi  /  index','White',x,y+8.22,25.16,1.3,4.46,.27,.12)
                    for j in range(4):
                        vent('Multi  /  grip',vinyl,x,y-5.25-j*1.38,25.03,5.6,.43,.35,.14)
                    spin('Multi  /  pivot',anod,x,y,[(3.21,24.81),(3.26,25.32),(2.98,25.81),(2.43,25.8),(2.27,25.24)],32)
                    disc('Multi  /  pivot cap',vinyl,x,y,25.29,2.52)
                else:
                    profile=half([(0,12.93),(2.71,12.71),(3.97,11.91),(3.68,7.65),(3.03,3.81),
                                  (3.62,1.38),(4.67,-1.61),(4.51,-5.61),(3.63,-10.34),
                                  (2.58,-11.73),(0,-12.14)])
                    laminate('Selector  /  toggle '+key,ceramic,[(x+u,y+v) for u,v in profile],17.26,7.51,1.44)
                    spin('Selector  /  collar '+key,anod,x,y-2.97,[(3.72,20.69),(3.59,21.34),(3.08,21.69),(2.82,21.37)],steps(36,24,14))
                    disc('Selector  /  inset '+key,vinyl,x,y-2.97,21.42,2.89)
                    vent('Selector  /  index '+key,'Nut',x,y+9.94,21.11,.58,2.79,.25,.08)

    def thumbs():
        section('13  •  Steering   /   tactile controls')
        # 左右各有制动或差速调节滚轮。侧向滚轮轴为 X，肩部滚轮轴向手柄外侧倾斜。
        for s in sides:
            for shoulder in (True,False):
                label=('ENTRY' if s<0 else 'MID') if shoulder else ('BSHAPE' if s<0 else 'TORQUE')
                x,y=(s*107.42,43.1) if shoulder else (s*82.26,-4.72)
                roll=Matrix.Rotation(radians(s*28.5 if shoulder else 0),3,'Z')
                uvec=roll@V((1,0,0))
                vvec=roll@V((0,1,0))
                normal=V((0,0,1))
                hub=wp(x,y,10.94)
                def local(a,b,c):return hub+(uvec*a+vvec*b+normal*c)*.001
                if shoulder:
                    profile=[(s*(108.7+u),42.5+v) for u,v in [
                        (-19.52,5.05),(-16.27,13.3),(-11.48,19.68),(-6.35,22.71),
                        (1.5,19.71),(10.66,9.67),(17.07,.37),(20.29,-5.41),
                        (17.16,-9.64),(10.35,-13.31),(4.72,-15.59),(-5.23,-18.78),(-10.64,-15.94)]]
                    laminate('Thumb  /  shoulder pod '+side(s),anod,profile,5.25,15.3,2.03)
                    retainer(s*104.2,59.39,13.07,2.28,'Pod')
                    block('Thumb  /  upper guide',mask,local(0,1,-.37),(.0225,.0167,.0053),.0021,roll)
                    oval('Thumb  /  brow',ceramic,local(0,7.68,3.65),(.0119,.00643,.00605),steps(36,24,16),roll)
                    block('Thumb  /  embossed plaque',anod,local(0,-11.37,3.34),(.0194,.01061,.00616),.00239,roll)
                    rod('Thumb  /  painted fiducial','Wheel  /  stencil yellow',local(0,-16.27,6.39),local(0,-6.66,6.39),.00062,8)
                    plate(label,local(0,-11.19,7.09),.0149,.00478,uvec,vvec)
                else:
                    vent('Thumb  /  spoke support '+side(s),anod,x,y,8.12,18.72,22.81,9.3,1.71)
                    vent('Thumb  /  inset',mask,x,y,12.7,14.79,19.91,1.54,.76)
                    vent('Thumb  /  side cheek',anod,x+s*8.74,y,15.07,4.92,20.06,8.12,1.16)
                    plate(label,wp(x+s*8.92,y,19.27),.00315,.01735,label=side(s))
                spindle=vvec if shoulder else uvec
                radial=uvec if shoulder else vvec
                width,r=(11.38,10.64) if shoulder else (11.99,9.51)
                def rpm(t,h,radius):
                    return hub+.001*(radial*(radius*sin(t))+normal*(radius*cos(t))+spindle*h)
                drum=group('Thumb'+label,hub,'Rack')
                with attach(drum.name):
                    grid('Scroll  /  '+label,ceramic,steps(48,36,24),1,lambda u,v:rpm((u-.5)*tau,(v-.5)*width,r),aim=normal)
                    for a in (-1,1):
                        rod('Scroll  /  end cap',anod,hub+spindle*a*(width*.5-.41)*.001,
                            hub+spindle*a*(width*.5+.33)*.001,r*.00102,32)
                    for j in range(20):
                        theta=(j-1)*pi/10
                        w=(.42 if j%2==0 else .28)
                        rod('Scroll  /  rib',vinyl,rpm(theta,-width*.46,r+.08),rpm(theta,width*.46,r+.08),.00036,6)
                        p0=(.14 if shoulder else -.19)*width
                        p1=(.48 if shoulder else -.47)*width
                        rod('Scroll  /  tick','Aluminium',rpm(theta,p0,r+.44),rpm(theta,p1,r+.44),w*.001,6)
                    # 数字逐位包覆滚筒，防止整张横向标贴发生弯折或镜像。
                    for j in range(-5,5):
                        index=((3 if shoulder or s<0 else 8)+j)%10
                        phase=j*tau/10
                        def digit(u,v):
                            scale=1.24 if index==9 else 1.
                            if shoulder:return rpm(phase+(u-.5)*.451*scale,(v-.5)*5.68-1.04,r+.73)
                            return rpm(-phase+(v-.5)*.502,(u-.5)*4.35*scale+1.88,r+.73)
                        def uv(p,u,v):
                            if index==9:
                                # 第十档使用字盘上的双位字形，避免在 9 之后直接跳回 1。
                                a=7.5*tau/14
                                return tile('Dial 0',.5+(134*sin(a)+43*(u-.5))/322,.5+(134*cos(a)+36*(v-.5))/322)
                            return tile('Scroll',(12+index*73+54*(u-.5))/608,(110+68*(v-.5))/166)
                        ob=grid('Scroll digit  /  '+label,'Transfer',6 if shoulder else 1,1 if shoulder else 6,digit,uv,aim=normal*cos(phase)+radial*sin(phase if shoulder else -phase))
                        ob.visible_shadow=False

    def grips():
        section('12  •  Steering   /   laminated chassis')
        # 每个握把用变化截面连续包覆，掌根外张，内侧随无名指和小指收窄。
        # 外弧与内弧分别取样，内弧在掌根转折时不会因半径过小自交。
        profile=[(0,116.8,56.4,105.1,33.1,-2.1,9.6),
                 (.071,127.6,44.4,102.5,24.8,-1.9,13.8),
                 (.167,134.7,28.4,107.51,17.8,-.38,15.7),
                 (.294,139.59,7.4,111.6,7.3,1.14,18.17),
                 (.429,139.7,-14.6,111.1,-12.1,1.89,18.67),
                 (.54,137.96,-33.3,109.33,-27.81,2.24,18.18),
                 (.66,132.6,-55.73,104.68,-44.7,1.61,17.69),
                 (.795,123.4,-80.33,99.14,-55.16,.07,17.62),
                 (.875,114.66,-93.11,94.23,-59.36,-1,17.36),
                 (.931,102.87,-99.35,89.4,-60.4,-1.52,15.21),
                 (.965,93.6,-98.67,85.91,-60.2,-2.11,14.89),
                 (1,72.95,-86.54,80.9,-58.2,-2.66,13.72)]
        for s in sides:
            def grip(t,a,off=0):
                xo,yo,xi,yi,z,depth=sample(profile,t)
                pad=.61*sin(pi*t)**2*(.54+.46*cos(tau*t*6.3))*(1-cos(a))*(1-sin(a))
                f=.5+.5*sp(cos(a),.84)*(1+(off-pad)/15)
                return wp(s*lerp(xi,xo,f),lerp(yi,yo,f),z+(depth+off-pad)*sp(sin(a),.82))
            obj=grid('Grip  /  polyurethane '+side(s),mould,steps(96,60,34),steps(44,28,16),
                 lambda u,v:grip(u,v*tau),lambda p,u,v:(u*1.75,v*1.24),aim=(-s,0,0))
            for t in (0,1):
                edge('Grip  /  parting band',vinyl,lambda u:grip(t,tau*u),.00058,44,7)
                centre=grip(t,0).lerp(grip(t,pi),.5)
                surf('Grip  /  closed end',vinyl,42,5,lambda u,v:centre.lerp(grip(t,u*tau),.001+v*.999),(s,1,0))
            # 拇指内托圆角过渡到中央滚筒。
            def bridge(u,v):
                a=tau*v
                y=-4.23+u*.35+sp(cos(a),.68)*(11.41+10.4*ease(u))
                z=-1.32+sp(sin(a),.69)*(13.58+2.24*u)
                return wp(s*(91.4+26.8*u),y,z)
            grid('Grip  /  thumb web '+side(s),mould,24,32,bridge,lambda p,u,v:(u*.27,v*.92),aim=(0,-1,0))
            edge('Grip  /  mould seam',vinyl,lambda u:grip(.12+.838*u,2.38,.012),.00034,69,6)

    def paddles():
        section('14  •  Steering   /   transmission')
        # 换挡拨片和离合指片采用不同转轴，背侧留出快拆与回位弹簧的空间。
        for s in sides:
            a=side(s)
            for shift in (True,False):
                key=('Paddle' if shift else 'Clutch')+a
                x,y,z=(43.5*s,7.72,-37.7) if shift else (30.1*s,-47.5,-38.7)
                w=8.67 if shift else 7.8
                group(key,wp(x,y,z),'Rack')
                vent(key+'  /  sensor',anod,x,y,-27.71,13.8,25.7,5.01,1.62)
                for j in sides:
                    vent(key+'  /  clevis',ceramic,x,y+j*(w+1.72),-33.16,10.5,3.41,15.8,1.14)
                    bolt(wp(x,y+j*(w+3.5),z),(0,j,0),.0023,'Aluminium',key)
                rod(key+'  /  pivot','Steel',wp(x,y-w-3.6,z),wp(x,y+w+3.6,z),.00171,16)
                spring=[wp(x+2.76*cos(q*.31),y-3.28+q*.052,z+2.76*sin(q*.31)) for q in range(127)]
                if DETAIL:pipe(key+'  /  spring','Titanium',spring,.00041,steps(7,5,4))
                rod(key+'  /  pickup','Vermilion' if shift else 'Cyan',wp(x-6.5*s,y,-30.7),wp(x-6.5*s,y,-32.6),.00157,15)
                with attach(key):
                    for j in sides:
                        # 空心轴套绕销轴转动。中段轴向空隙给扭簧，支耳和销轴不穿过碳片。
                        b0=y+j*5.62
                        tube=[(1.96,-1.44),(2.08,-1.63),(3.22,-1.63),(3.44,-1.41),(3.44,1.41),
                              (3.22,1.63),(2.08,1.63),(1.96,1.44),(1.96,-1.44)]
                        def sleeve(u,v):
                            rad,h=tube[round(v*8)]
                            return wp(x+rad*cos(u*tau),b0+h,z+rad*sin(u*tau))
                        grid(key+'  /  hinge bush','Gunmetal',steps(32,24,16),8,sleeve,aim=(-1,0,0))
                        vent(key+'  /  pivot ear','Gunmetal',x+5.32*s,b0,z,5.15,2.78,2.86,.52)
                    if shift:
                        contour=[(49.65,12.88),(50.77,15.07),(55.9,18.8),(70.55,21.22),
                            (87.95,27.4),(103.4,31.6),(111.92,30.7),(116.17,25.5),(118.32,7.82),
                            (116.88,-14.9),(111.27,-41.31),(106.42,-47.47),(98.76,-46.54),(93.74,-37.8),
                            (90.23,-16.73),(87.14,-7.18),(80.38,-3.62),(61.35,-1.77),(50.17,1.56)]
                    else:
                        contour=[(36.76,-42.16),(39.53,-40.74),(50.83,-43.56),(67.42,-43.86),(78.11,-42.64),
                            (88.2,-44.45),(90.45,-52.36),(86.03,-61.86),(78.3,-67.52),(66.11,-65.09),
                            (49.27,-58.04),(39.62,-55.36),(36.68,-52.89)]
                    # 纤维连续穿过各个曲面，长片轻微后掠，朝手指一侧有弧形凹面。
                    outline=[(s*u,v) for u,v in contour]
                    leaf=laminate(key+'  /  curved carbon blade','Carbon',outline,z,3.16,.66)
                    def bend(q,r):
                        t=sat((q*s-abs(x))/(68 if shift else 49))
                        return (9.4 if shift else 10.5)*ease(t)+2.14*sin(t*pi)-1.28*t*(abs((r-y)/51))**2
                    for v in leaf.data.vertices:
                        v.co.y+=.001*bend(v.co.x*1000+x,v.co.z*1000+y)
                    if shift:
                        xs=105*s;ys=-2.
                        profile=[(s*u,v) for u,v in [(96,19.1),(107.6,22.04),(112.5,17.95),
                            (112.6,-1.43),(108.44,-27.1),(103.7,-30.79),(99.69,-25.55),(94.6,1.91)]]
                    else:
                        xs=73*s;ys=-54.
                        profile=[(s*u,v) for u,v in [(64,-48),(76,-46),(81,-47.8),(77.6,-62.76),(64.5,-60.2)]]
                    pad=laminate(key+'  /  finger pad','Wheel  /  clutch face',profile,z-1.9,1.22,.47)
                    for v in pad.data.vertices:v.co.y+=.001*bend(v.co.x*1000+x,v.co.z*1000+y)
                    count=13 if shift else 5
                    for n in range(count):
                        yy=ys+(n-.5*(count-1))*(3.22 if shift else 2.23)
                        xx=xs+s*(.115*yy if shift else 0)
                        edge(key+'  /  grip rib','Rubber',lambda u:wp(xx+(u-.5)*9,yy+.53*sin(pi*u),z-2.51-bend(xx+(u-.5)*9,yy)),.00036,5,6)
                    for j in sides:
                        p=wp(x+9.31*s,y+j*4.11,z-1.64-bend(x+9.31*s,y+j*4.11))
                        bolt(p,(0,0,-1),.00178,'Aluminium',key)
            pipe('Switch  /  signal lead '+a,'Rubber',path([wp(40*s,-44,-28.03),
                wp(47*s,-31,-29.1),wp(47*s,-20,-30.8),wp(41*s,-13.62,-31.23),
                wp(37*s,-4,-29.7)],6),.00136,10)

    def column():
        section('14  •  Steering   /   transmission')
        # 从通用原件分离锁环和快拆内管，保留原边界法向，重新加工与轮背对接的法兰。
        def fit_qr(pts):
            pts+=np.array([0.,WC.y-.62698,WC.z+.721])
            return pts
        original(101,'Boss  /  quick release ring','Gunmetal',fn=fit_qr,keep=True)
        original(105,'Boss  /  coupler','Steel',fn=fit_qr,keep=True)
        spin('Boss  /  base flange',anod,0,0,[(22,-39),(26,-38.1),(29,-35.1),(32.1,-30.2),
            (32.1,-27.66),(31.3,-26.18),(26,-25.46)],steps(64,40,24))
        spin('Boss  /  drive bell',ceramic,0,0,[(18,-76),(21,-74),(22,-71.6),(22.04,-62),
            (23.22,-56.7),(23.47,-48.7),(22.26,-43.1),(24.5,-37.61),(24.2,-36.3)],steps(64,40,24))
        for j in range(6):
            a=tau*(j+.5)/6
            x,y=cos(a),sin(a)
            bolt(wp(x*27.7,y*27.7,-35.14),(0,0,-1),.00222,'Titanium','Bell')
            rod('Boss  /  milled rib',anod,wp(x*24,y*24,-40),wp(x*22.6,y*22.6,-58),.00189,8)
        for d in (-53.8,-49.03):
            spin('Boss  /  machined rim','Titanium',0,0,[(23.09,d-1),(23.9,d-.55),(23.97,d+.53),(23.04,d+.97)])
        spin('QR  /  telltale','Vermilion',0,0,[(21,-71.84),(22.65,-71.07),(22.69,-69.65),(21.85,-69.42)])
        spin('QR  /  keyway','Steel',0,0,[(13.79,-99),(18.65,-98.33),(19.4,-96.8),(19.4,-91.38),(18.65,-89.5)])
        spin('Column  /  rotating shaft','Gunmetal',0,0,[(10.87,-146),(10.87,-139),(11.14,-133),
                (11.14,-122),(11.97,-113.1),(12.47,-108.2),(13.76,-101),(13.73,-90.91)],steps(44,32,18))
        for j in range(13):
            a=tau*j/13
            rod('QR  /  contact pin','Tail gold',wp(8.19*cos(a),8.19*sin(a),-96.35),
                wp(8.19*cos(a),8.19*sin(a),-98.28),.00073,9)
        disc('QR  /  contact block','Duct',0,0,-96.27,12.94)
        vent('QR  /  locking tab','Vermilion',0,42.78,-45.39,10.1,5.62,6.29,1.95)
        for s in sides:
            for x,y in [(51.1,61.4),(48.9,-40.6),(10,71.63),(60,35.17)]:
                bolt(wp(s*x,y,-26.91),(0,0,-1),.00192,'Steel','Electronics')
            vent('Electronics  /  plug',ceramic,s*37.4,48.07,-29.63,13.62,8.77,7.1,1.36)
            for n in range(3):
                r0=path([wp(s*(34+n*2.67),47.7,-33.1),wp(s*(33+n*2.61),42,-35.8),
                     wp(s*(36+n*2.89),36,-36.8),wp(s*(43+n*2.74),31,-34.5),wp(s*(46+n*2.23),24.09,-29.55)],5)
                pipe('Electronics  /  wiring',['Rubber','Anodised','Rubber'][n],r0,.00109,8)
            for i in range(4):
                vent('Electronics  /  strain relief','Black',s*(32.41+3.04*i),48.13,-33.16,1.83,8.46,.68,.23)
        with attach('WheelIncline'):
            spin('Column  /  bearing',anod,0,0,[(28.31,-182),(28.13,-153),(23.11,-140),
                (18.6,-135.44),(18.57,-128.2),(17.84,-127.14),(12.48,-126.92),(11.7,-128)])
            spin('Column  /  retainer','Ti oxide',0,0,[(18.4,-134.26),(18.93,-134),(18.89,-131.77),(18.4,-131.54)])
            vent('Column  /  clamp','Graphite',0,0,-162.6,88,71,22,6.61)
            for s in sides:
                for v in sides:retainer(33*s,25*v,-151.43,2.97,'Column clamp')
    with attach('Rack'):
        case()
        switchbank()
        selectors()
        thumbs()
        grips()
        paddles()
        column()

def build_seat():
    section('15  •  Cockpit   /   seat and harness')
    # 以 FW48 第 9 号原件的桶身长度、两端高度为初值。逐断面采样第 0–5 号
    # 安全带和带扣下包络，压低坐垫，在腰带出口放宽侧翼并预留肩带上端空间。
    # 纵向、中心高度、半宽、横向弧高、侧垫高度、内沿半宽均为米。
    profile=[
        (-.791,.393,.147,.047,.033,.111),(-.745,.375,.156,.048,.046,.117),
        (-.704,.333,.162,.051,.067,.123),(-.67,.289,.164,.052,.081,.128),
        (-.65,.262,.166,.049,.092,.126),(-.626,.255,.167,.044,.092,.127),
        (-.589,.252,.169,.034,.087,.129),(-.565,.251,.17,.021,.087,.141),
        (-.545,.25,.171,.014,.083,.146),(-.504,.257,.174,.014,.085,.145),
        (-.483,.264,.176,.014,.085,.144),(-.45,.282,.178,.026,.083,.131),
        (-.411,.309,.18,.036,.084,.126),(-.373,.334,.181,.037,.084,.126),
        (-.35,.344,.182,.039,.091,.127),(-.331,.358,.183,.039,.101,.127),
        (-.313,.373,.183,.038,.111,.129),(-.274,.398,.184,.036,.114,.132),
        (-.236,.419,.184,.033,.126,.133),(-.204,.441,.184,.031,.13,.135),
        (-.18,.458,.182,.031,.119,.136),(-.158,.478,.181,.033,.106,.135),
        (-.136,.507,.178,.033,.097,.134),(-.119,.545,.175,.032,.057,.135),
        (-.105,.588,.171,.026,.038,.137),(-.089,.639,.168,.017,.008,.139),
        (-.073,.663,.164,.009,.002,.14),(-.058,.672,.158,.006,.002,.142),
        (-.041,.679,.149,.004,.001,.141),(-.028,.679,.142,.004,.001,.136)]
    def contour(x,z):
        center,w,arc,lift,base=sample(profile,z)
        t=sat((abs(x)-base)/(w-base))
        return point(x,center+arc*(x/.14)**2+lift*t**2.25,z)
    def upholstery(u,v):
        z=lerp(profile[0][0],profile[-1][0],v)
        return contour((2*u-1)*sample(profile,z)[1],z)
    seat=grid('Seat  /  bucket mould','Microfibre',steps(56,38,28),steps(106,78,54),
              upholstery,lambda p,u,v:(p.x*9.61,(p.z+.50*p.y)*9.61),aim=(0,1,-1))
    wall=seat.modifiers.new('Seat wall','SOLIDIFY')
    wall.thickness=.007
    wall.offset=-1
    wall.use_even_offset=False
    radius=seat.modifiers.new('Seat rolled edge','BEVEL')
    radius.width=.0029
    radius.segments=steps(4,3,1)
    radius.angle_limit=1.03
    for s in sides:
        a=side(s)
        def crown(u):
            z=lerp(-.788,-.037,u)
            return contour(s*sample(profile,z)[1],z)
        def seam(u):
            z=lerp(-.78,-.048,u)
            return contour(s*(sample(profile,z)[4]-.004),z)
        edge('Seat  /  edge welt '+a,'Microfibre',crown,.0054,steps(94,63,45),steps(12,9,6))
        edge('Seat  /  seam '+a,'Rubber',seam,.00134,steps(94,63,45),steps(10,7,5))
        for z in (-.707,-.402,-.262):
            p=contour(s*sample(profile,z)[1],z)
            rod('Seat  /  eyelet '+a,'Gunmetal',p+point(0,.001,0),p+point(0,.0056,0),.0077,18)
            bolt(p+point(0,.0056,0),(0,1,0),.00355,'Steel','Seat mount')
    # 将原件中错开的带扣、肩带和腰带一起归中，保留织物纹理和微小的左右差异。
    def webfit(p):
        p[:,0]-=.01194
        p[:,2]+=.122
        # 肩端随车身上窄下宽的护颈泡棉内收，调整量在背部自然消失。
        t=np.clip((p[:,2]+.159)/.101,0,1)
        p[:,0]-=np.sign(p[:,0])*.020*t*t*(3-2*t)
        return p
    # FW48 的原始网格包含两种装配状态。这里只采用未坐入车手的六点式安全带。
    for i,(name,material0) in enumerate([
        ('Belts  /  six point webbing','Webbing'),
        ('Belts  /  adjuster sleeve','Webbing'),
        ('Belts  /  rotary release','Titanium'),
        ('Belts  /  latch tongues','Bare alloy'),
        ('Belts  /  tang','Gunmetal'),
        ('Belts  /  adjusters','Aluminium')]):
        original(i,name,material0,fn=webfit,keep=True)
    if DETAIL:
        # 按网格岛独立求出带宽，以正交射线把缝合线落到真实布面。
        # 上肩带沿斜向采样，避免陡峭处把针脚投到背面。
        from mathutils.bvhtree import BVHTree
        material('Harness  /  thread','535456',.0,.716)
        with np.load(ROOT/'work/parts/000.npz') as webbing:
            positions=webfit(webbing['xyz'].copy())
            triangles=webbing['faces']
            islands=webbing['index']
        def topstitch(i,travel,span,normal,start,end):
            tri=triangles[islands==i]
            bvh=BVHTree.FromPolygons(positions.tolist(),tri.tolist(),all_triangles=True)
            axes=np.array((travel,span))
            uv=positions@axes.T
            edges=np.vstack((tri[:,[0,1]],tri[:,[0,2]],tri[:,[1,2]]))
            a,b=uv[edges[:,0]],uv[edges[:,1]]
            def stitch(p,q):
                # 每隔一针略微埋入槽中。数字为实际毫米级偏移，不能随模型缩放漂移。
                steps_count=2*max(5,round(hypot(p[0]-q[0],.054*(p[1]-q[1]))/.0047))
                stations=[]
                for k in range(steps_count+1):
                    f=k/steps_count
                    t=lerp(p[0],q[0],f)
                    use=(a[:,0]<t)!=(b[:,0]<t)
                    if not np.any(use):continue
                    c,d=a[use],b[use]
                    cross=c[:,1]+(d[:,1]-c[:,1])*(t-c[:,0])/(d[:,0]-c[:,0])
                    width=lerp(cross.min()+.0034,cross.max()-.0034,lerp(p[1],q[1],f))
                    stations.append((t,width))
                line=[]
                for k,(t,width) in enumerate(stations):
                    # 折回带的上下层宽度不同。以邻近五针平滑突变，再逐针落到真实表面。
                    if 1<k<len(stations)-2:
                        width=sum(stations[k+l][1]*w for l,w in zip(range(-2,3),(1,2,3,2,1)))/9
                    hit,_,_,_=bvh.ray_cast(travel*t+span*width+normal,-normal,1.6)
                    if hit is not None:
                        line.append(hit+normal*(.000202 if k%2 else -.000253))
                if len(line)>2:
                    pipe('Thread  /  stitch '+side(2*(i%2)-1),'Harness  /  thread',line,.00031,steps(5,4,3),.84,normal)
            for edgepos in (0,1):
                stitch((start,edgepos),(end,edgepos))
            if i>=2:
                inner=start+(end-start)*.42
                for u in (0,1):
                    stitch((start,u),(inner,1-u))
                for u in (start,inner):
                    stitch((u,.01),(u,.99))
        for j,s in enumerate(sides):
            x=point(1,0,0)
            y=point(0,1,0)
            z=point(0,0,1)
            topstitch(j,(y+z).normalized(),x,(y-z).normalized(),.064,.464)
            topstitch(2+j,x*s,z,y,.058,.128)
            topstitch(4+j,-z,x,y,.559,.65)
            topstitch(6+j,y*.5+z*.8660254,x,y*.8660254-z*.5,-.225,-.146)
    for s in sides:
        block('Belts  /  upper anchor '+side(s),'Anodised',(s*.084,.696,-.037),(.079,.023,.009),.003)
        for x in (.052,.116):
            bolt((s*x,.695,-.0413),(0,0,-1),.00247,'Titanium','Strap anchor')
        # 带端折回穿过独立槽座。固定件与压板伸进衬里，正面只露扣眼。
        block('Mount  /  lap slot '+side(s),'Black',(s*.113,.267,-.509),(.037,.013,.071),.0057,Matrix.Rotation(-.188,3,'X'))
        block('Mount  /  lap tongue '+side(s),'Gunmetal',(s*.113,.27,-.509),(.026,.009,.067),.0035,Matrix.Rotation(-.188,3,'X'))
        rod('Mount  /  anti-sub pin '+side(s),'Gunmetal',(s*.004,.273,-.646),(s*.047,.285,-.651),.0042,20)
        block('Mount  /  anti-sub slot '+side(s),'Black',(s*.025,.2695,-.647),(.047,.018,.026),.0055,Matrix.Rotation(.716,3,'X'))
    # 织带端部的端盖、旋转释放手柄和阳极氧化外环独立建模。
    release=point(0,.3119,-.4988)
    axis=V((0,.967,-.255)).normalized()
    def at(h):return release+axis*h
    for a,b,r,m in [(-.006,.0004,.0231,'Anodised'),(.0004,.0018,.0227,'Titanium'),
                    (.0018,.0038,.0194,'Vermilion'),(.0038,.0043,.0154,'Gunmetal')]:
        rod('Harness  /  twist lock',m,at(a),at(b),r,steps(54,32,18))
    block('Harness  /  release lever','Vermilion',at(.0068),(.043,.006,.011),.0025,Matrix.Rotation(-.258,3,'X'))
    for i in sides:
        bolt(at(.00984)+point(i*.012,0,0),axis,.00165,'Nut','Cam plate')
    # 扣面沿带扣法线放置，示意快速解脱的旋转方向。
    across=point(1,0,0)
    along=across.cross(axis)
    def orbit(a,r,h):return at(h)+(across*cos(a)+along*sin(a))*r
    for j in range(2):
        def trace(u,v):
            return orbit(pi*j+1.02+1.025*u,.011+.0011*v,.00449)
        grid('Cam plate  /  direction','White',16,1,trace,aim=axis)
        pts=[orbit(pi*j+t,r,.00449) for t,r in ((2.00,.0093),(2.34,.0117),(2.00,.01391))]
        mesh('Cam plate  /  arrow','White',pts,[(0,1,2)],smooth=False,flip=True)
    for j in range(5):
        u=across*((j-2)*.00241)
        rod('Cam plate  /  knurl','Vermilion',at(.00976)+u-.00324*along,at(.00976)+u+.00324*along,.00052,8)

build_instruments()
build_seat()
