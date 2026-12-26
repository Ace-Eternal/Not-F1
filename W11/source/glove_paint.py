"""Two asymmetric backs, a thumb gusset, four rolled fingers and the grip.
One 2K pattern supplies colour, relief and roughness for both hands.
"""
def gloveAtlas(env,team=None):
    globals().update({k:v for k,v in env.items() if not k.startswith('__')})
    snow='#edece7';ink='#182029';sea='#00cdbd';rubber='#333b44';shadow='#30353b'
    white='#f5f6f5';grey='#babdba'
    if team:
        snow,ink,sea,rubber,white,grey=team[:6]
    base=Image.new('RGB',(2048,2048),snow)
    lift=Image.new('L',(2048,2048),117)
    gloss=Image.new('L',(2048,2048),195)
    def cloth(image,height,finish):
        d=ImageDraw.Draw(image);e=ImageDraw.Draw(height);g=ImageDraw.Draw(finish)
        def path(pts,c,w=6,h=118,r=190):
            pts=[(round(x),round(y)) for x,y in pts]
            for pen,col in ((d,c),(e,h),(g,r)):
                pen.line(pts,fill=col,width=w,joint='curve')
        def panel(pts,c,h=134,r=171):
            for pen,col in ((d,c),(e,h),(g,r)):pen.polygon(pts,fill=col)
        def hem(pts,dark=False,spacing=17):
            path(pts,'#141e28' if dark else '#b2b4b1',8,71)
            def knot(u):return (x0+(x1-x0)*u,y0+(y1-y0)*u)
            offset=0
            for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
                length=math.hypot(x1-x0,y1-y0)
                while offset<length:
                    path([knot(offset/length),knot(min(1,(offset+spacing*.68)/length))],
                         '#636b70' if dark else white,4,193)
                    offset+=spacing
                offset-=length
        return panel,path,hem
    def cubic(*points,n=45):
        a,b,c,d=np.asarray(points)
        return [tuple(a*(1-u)**3+b*(3*u*(1-u)**2)+c*(3*u*u*(1-u))+d*u**3) for u in np.linspace(0,1,n)]
    for sid in range(2):
        layers=[m.crop((sid*1024,0,(sid+1)*1024,1010)) for m in (base,lift,gloss)]
        panel,path,hem=cloth(*layers)
        def mirror(pts):
            return [(1024-x,y) for x,y in pts] if sid else pts
        def cut(curve,side,ends):
            def mov(t=0):
                return mirror([(x+side*t,y) for x,y in curve])
            panel(mirror(curve+ends),ink,133,187)
            path(mov(32),rubber,39,138)
            path(mov(9),sea,13,163,147)
            hem(mov(-11))
            hem(mov(58),True)
        # Boundaries of the palm and thumb pads. Continue across the
        # first web space in one piece, with no seam across the pad.
        left=cubic((246,274),(357,348),(249,648),(366,800))
        binding=cubic((215,756),(238,601),(148,330),(246,274))
        cut(left,-1,[(253,990)]+binding)
        hem(mirror([(x-11,y) for x,y in binding]))
        inner=cubic((928,98),(1037,386),(638,378),(687,715))
        cut(inner,1,[(692,910),(1022,1005),(1023,65)])
        # Upper seam under the forefinger. Its side panel follows the arc
        # that closes around the rim, with a turned binding at the joint.
        arch=cubic((248,175),(319,105),(379,212),(527,203))
        pad=cubic((527,203),(425,184),(331,43),(248,175))
        panel(mirror(arch+pad),ink,144,196)
        path(mirror([(x,y-9) for x,y in arch[5:-6]]),sea,13,172,143)
        hem(mirror([(x,y+9) for x,y in arch[1:-1]]))
        for j in range(4):
            y=375+49*j
            for k in (-1,1):
                def branch(q):return mirror([(512+k*w,v) for w,v in q])
                pts=cubic((228-6*j,y),(199-4*j,y+22),(177-5*j,y+30),(145-5*j,y+34),n=19)
                path(branch(pts),ink,14,156,135)
                path(branch([(x,a-5) for x,a in pts]),'#434b51',4,178)
        edge=cubic((258,243),(423,395),(606,300),(696,237))
        hem(mirror(edge))
        for i in range(3):
            fold=[(x,y-21-i*16) for x,y in edge[5+i:39-2*i]]
            path(mirror(fold),grey if team else '#d1d0ca',10,75)
            path(mirror([(x,y-5) for x,y in fold]),white,5,162)
        thumb=cubic((754,166),(791,126),(847,91),(958,213))
        panel(mirror(thumb+cubic((976,189),(852,52),(790,90),(754,166))),ink,154,161)
        hem(mirror([(x,y+9) for x,y in thumb]))
        path(mirror([(x,y-12) for x,y in thumb[9:-3]]),sea,12,163)
        for i in range(4):
            rib=cubic((709-i*5,241+i*16),(751,232+i*14),(821,292+i*15),(840-i*5,333+i*16))
            path(mirror(rib),grey if team else '#c7cac7',7,68)
            path(mirror([(x,y-6) for x,y in rib]),white,5,159)
        if team:
            panel([(371,373),(651,373),(637,509),(357,509)],ink,145,176)
            path([(368,382),(655,382)],sea,7)
            path([(357,503),(634,503)],sea,7)
            label(layers[0],team[6],506,427,235,44,'#f5f1de','Arial Black',1.5,.162)
            label(layers[0],team[7],499,474,108,23,sea,'Arial Black',11)
            for j in range(3):
                path([(472+36*j,532),(451+36*j,557)],sea,21)
        else:
            paste(layers[0],number(246,117,ink,sea,'#31363c'),512,432)
            label(layers[0],'AMG',512,552,184,33,ink,'Arial Black',6,.21)
        for layer,whole in zip(layers,(base,lift,gloss)):whole.paste(layer,(sid*1024,0))
    panel,path,hem=cloth(base,lift,gloss)
    # Rolled suede around the fingertip. A broad contact pad wraps onto the
    # underside. White on white ribs across the PIP and DIP flexion lines.
    for start,end,cap in ((0,1260,1088),(1264,2047,1779)):
        collar=491 if start==0 else 1587
        for k in (-1,1):
            def pos(pts,t=0):return [(x,1422+k*(y+t)) for x,y in pts]
            seam=cubic((collar-76,249),(collar+29,131),(cap-123,117),(cap,111))
            seam+=cubic((cap,111),(cap+52,105),(cap+84,75),(cap+88,0))
            panel(pos(seam+[(end,0),(end,360),(start,360),(start,358),(collar-143,342)]),ink,133,177)
            path(pos(seam,-4),ink,19,166)
            path(pos(seam,-12),sea,10,174,149)
            hem(pos(seam,-26))
            hem(pos(seam,19),True)
            path(pos([(collar-18,225),(collar+47,180),(collar+106,173)]),rubber,9,118)
            # Discontinuous silicone grippers on the facing sides.
            for i in range(collar+159,cap+99,41):
                path(pos([(i,171),(i-21,211),(i-21,290),(i,324)]),'#343b42',12,166,133)
        for axis in ([596,845] if start==0 else []):
            for j in [-2,-1,0,1,2]:
                x=axis+18*j
                f=cubic((x,-77+abs(j)*9),(x+21,-23),(x+15,29),(x,82-abs(j)*11))
                path(pos(f),grey if team else '#c9cbc9',8,52)
                path(pos([(a+7,b) for a,b in f]),white,6,168)
        for i in range(0,3):
            x=cap+106+i*18
            path([(x+6,1373),(x,1422),(x+6,1471)],rubber,9,157)
    panel([(0,1791),(2048,1791),(2048,2048),(0,2048)],'#252d34',110,176)
    for j in range(1822,2048,18):
        for i in range(0,2048,24):
            path([(i,j),(i+6,j+5),(i+12,j)],'#4d545a',5,147,135)
    # Interlaced bias knit. Dark rubber and suede show much less weave.
    y,x=np.indices((2048,2048),dtype='f')
    noise=np.random.default_rng(1914).standard_normal(x.shape,dtype='f')
    weave=np.sin((x+.85*y)*.88)*np.cos((y-x*.76)*1.27)+.28*np.sin(y*2.54)
    height=np.asarray(lift.filter(ImageFilter.GaussianBlur(1.16)),dtype='f')
    reflect=np.asarray(gloss.filter(ImageFilter.GaussianBlur(1.2)),dtype='f')
    light=np.asarray(base,dtype='f')
    knit=ease((light[:,:,0]-95)*.01)
    thread=weave*(.28+.72*knit)
    wrinkle=(np.sin(.12*x+.032*y+1.7*np.sin(.021*y-.031*x))*.82+np.sin(.07*y-.05*x))*.018*knit
    profile=height*.0086+thread*.055+noise*.016+wrinkle
    value=np.clip((height-117)*.0019+thread*.068+noise*.023+wrinkle*.4+.966,.69,1.18)
    if team:return raster(light*value[:,:,None])
    save(raster(light*value[:,:,None]),'Glove44')
    save(normal(profile,.93),'Glove44_N')
    save(raster(reflect+thread*8+noise*5).resize((1024,1024),Image.Resampling.LANCZOS).convert('RGB'),'Glove44_R')
