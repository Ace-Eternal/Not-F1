"""Codex · 2026-12-26。沿用项目 RB20 展开版型生成布料、模压字和仪表的材质通道。"""
from pathlib import Path
import numpy as np
import math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from functools import lru_cache
TEX=Path(__file__).resolve().parents[1]/'textures'
LIME='#e1ff12'
PEARL='#e3e9e7'
JADE='#00d5b6'
INK='#12151a'
PI=math.pi
def save(im,name):
    im.save(TEX/(name+'.png'),compress_level=2)
def raster(v):
    return Image.fromarray(np.clip(np.round(v),0,255).astype('u1'))
def normal(h,w):
    v,u=np.gradient(h)
    a=np.stack([-u*w,v*w,np.ones_like(u)],2)
    return raster(127.5+127.5*a/np.linalg.norm(a,axis=2,keepdims=True))
def mix(a,b,u):return a+(b-a)*u
def ease(x):
    x=np.clip(x,0.,1.)
    return x*x*(3-2*x)
@lru_cache(maxsize=128)
def font(size,slant=False,mono=False):
    for path in ['consolab.ttf' if mono else 'arialbi.ttf' if slant else 'arialbd.ttf',
                 '/System/Library/Fonts/Supplemental/Arial Bold.ttf','DejaVuSans-Bold.ttf']:
        try:return ImageFont.truetype(path,size)
        except OSError:continue
    return ImageFont.load_default(size)
def lettering(im,msg,x,y,size,colour,slant=False,mono=False):
    ImageDraw.Draw(im).text((x,y),msg,font=font(size,slant,mono),anchor='mm',fill=colour)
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
            hem(mov(-11),True)
            hem(mov(58),True)
        left=cubic((246,274),(357,348),(249,648),(366,800))
        binding=cubic((215,756),(238,601),(148,330),(246,274))
        cut(left,-1,[(253,990)]+binding)
        hem(mirror([(x-11,y) for x,y in binding]))
        inner=cubic((928,98),(1037,386),(638,378),(687,715))
        cut(inner,1,[(692,910),(1022,1005),(1023,65)])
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
            lettering(layers[0], '44', 508, 435, 138, LIME, True)
            lettering(layers[0], 'E PERFORMANCE', 505, 540, 24, PEARL)
        for layer,whole in zip(layers,(base,lift,gloss)):whole.paste(layer,(sid*1024,0))
    panel,path,hem=cloth(base,lift,gloss)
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
    save(raster(light*value[:,:,None]),'Glove1')
    save(normal(profile,.93),'Glove1_N')
    save(raster(reflect+thread*8+noise*5).resize((1024,1024),Image.Resampling.LANCZOS).convert('RGB'),'Glove1_R')

def driverAtlas(env):
    globals().update({k:v for k,v in env.items() if not k.startswith('__')})
    ww,hh=1024,2048
    atlas=Image.new('RGB',(2048,2048))
    heights=Image.new('L',(2048,2048))
    for sid in range(2):
        ink='#0b0f12';sea='#00cbbb';light='#23262b';reinforce='#333943'
        sheet=Image.new('RGB',(ww,hh),ink);d=ImageDraw.Draw(sheet)
        high=Image.new('L',(ww,hh),88);e=ImageDraw.Draw(high)
        def patch(pts,colour,h=116):
            d.polygon(pts,fill=colour);e.polygon(pts,fill=h)
        def line(pts,colour,width=5,h=135):
            d.line(pts,fill=colour,width=width,joint='curve')
            e.line(pts,fill=h,width=width,joint='curve')
        def seam(pts,bright=True):
            line(pts,'#939895' if bright else '#0c121a',10,58)
            for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
                n=max(1,round(math.hypot(x1-x0,y1-y0)/12))
                for j in range(n):
                    p=lambda t:(mix(x0,x1,t/n),mix(y0,y1,t/n))
                    line([p(j),p(j+.64)],'#f5f5ef' if bright else '#606771',4,159)
        for y in range(0,1400,19):
            for x in range((y//19%2)*8,1024,16):
                d.ellipse((x,y,x+5,y+6),fill='#090e12');e.ellipse((x,y,x+5,y+6),fill=26)
        patch([(0,1410),(ww,1410),(ww,hh),(0,hh)],light)
        patch([(173,1412),(96,1112),(149,866),(264,745),(202,505),(232,124),(335,0),(697,0),(801,126),(834,454),(744,728),(865,897),(923,1105),(850,1414)],light)
        for sign in (-1,1):
            def mirror(points):return [(512+sign*x,y) for x,y in points]
            wide=mirror([(220,0),(270,180),(232,432),(182,650),(243,902),(265,1090),(194,1370),(207,2048)])
            seam(wide)
            line([(x+sign*12,y) for x,y in wide],sea,12)
            line([(x+sign*25,y) for x,y in wide],ink,8,80)
            line([(x+sign*33,y) for x,y in wide],reinforce,5,145)
            patch(mirror([(172,189),(230,158),(200,476),(129,650),(141,546)]),ink)
            for j in range(5):
                y=213+j*49
                line(mirror([(198-j*8,y),(132-j*6,y+43),(99-j*4,y+53)]),reinforce,17)
                line(mirror([(192-j*8,y-6),(132-j*6,y+36)]),'#49545a',4)
            line(mirror([(93,536),(85,591),(141,674)]),sea,12)
            seam(mirror([(150,1597),(164,1680),(145,1778),(151,2048)]))
            for x in [252,273,295]:
                seam(mirror([(x,1425),(x+28,1708),(x+17,1978)]))
        for y0,y1,hue in [(562,703,ink),(591,614,sea),(632,668,reinforce),(1241,1288,sea),
                          (1289,1360,ink),(1360,1380,'#bcc1c1'),(1395,1422,ink),
                          (1594,1610,sea),(1611,1676,ink)]:
            patch([(0,y0),(1023,y0),(1023,y1),(0,y1)],hue,131)
        for y in [569,695,1300,1347,1410,1620,1666]:seam([(0,y),(1023,y)],False)
        for y in [706,717,1373,1434,1584,1690]:seam([(0,y),(1023,y)])
        for x in range(0,1024,11):
            line([(x,629),(x+5,660)],'#242931',4,73)
        lettering(sheet, '44',512,363,164,LIME,True)
        lettering(sheet, 'AMG',512,868,80,PEARL,True)
        lettering(sheet, 'PETRONAS',512,970,62,PEARL)
        lettering(sheet, '44',512,1106,164,LIME,True)
        lettering(sheet, 'W14   /   44',512,1475,38,PEARL)
        for i in range(4):line([(423+i*44,1522),(444+i*44,1522)],sea,6)
        atlas.paste(sheet,(sid*1024,0));heights.paste(high,(sid*1024,0))
    a=np.asarray(atlas,dtype=np.float32)
    x,y=np.meshgrid(np.arange(2048,dtype='f'),np.arange(2048,dtype='f'))
    noise=np.random.default_rng(1979).standard_normal(x.shape,dtype=np.float32)
    thread=np.sin(x*PI/2)*np.cos(y*PI/3)+.55*np.sin((x+y)*PI/3)
    luma=np.asarray(heights.filter(ImageFilter.GaussianBlur(2.2)),dtype='f')
    shade=np.clip((luma-100)*.002+1,.76,1.035)
    j=np.clip(shade+thread*.042+noise*.025-.032,.64,1.19)
    save(raster(a*j[:,:,None]),'Nomex1')
    save(normal(.021*thread+.007*noise+luma*.0043,.92),'Nomex1_N')
    save(raster(176+thread*6+.54*(luma-95)+noise*4).resize((1024,1024),Image.Resampling.LANCZOS).convert('RGB'),'Nomex1_R')

def carbon_disc():
    # 同心摩擦纹、几组不连续的径向热痕、碳质微孔。圆盘轴向投影使两面转动方向一致。
    size=1536
    y,x=np.mgrid[-1.:1.:complex(size),-1.:1.:complex(size)].astype('f')
    radius=np.hypot(x,y)
    phase=np.arctan2(y,x)
    rng=np.random.default_rng(4416)
    trace=rng.normal(0,1,1800)
    lanes=np.interp(radius*930,np.arange(len(trace)),trace)
    slow=np.interp(radius*56,np.arange(len(trace)),trace[::-1])
    dust=rng.normal(0.,1.,radius.shape)
    streaks=np.sin(radius*617.+.16*np.sin(8*phase))*np.sin(phase*3.7+radius*12)
    grooves=np.where(np.sin(radius*349+.12*np.cos(6*phase))>.992,1.,0.)
    pits=np.minimum(1,np.maximum(-dust-1.89,0.))
    temp=(.62+.38*np.cos(phase*12+.8*np.cos(radius*5)))*ease((radius-.57)/.23)
    surface=72+4*lanes+2.7*slow+dust*3.9+2.2*streaks-12*grooves-13*pits
    color=np.stack([surface+7+temp*6,surface+.4,surface-.8-temp*3],2)
    save(raster(color),'CCRotor')
    save(normal(lanes*.044+streaks*.027-.12*grooves+.033*dust-.15*pits,.97),'CCRotor_N')
    save(raster(136+8*lanes+6.5*slow+3*dust+4*temp+16*grooves).convert('RGB'),'CCRotor_R')

def equipment():
    # 头盔以中央视线为经度零点，后缘合缝。曲线和色带跟随帽壳而非贴一张平面图。
    shell=Image.new('RGB',(2048,1024),LIME)
    d=ImageDraw.Draw(shell)
    for s in (-1,1):
        def points(q):return [(1024+s*x,y) for x,y in q]
        def ribbon(q,w,c):d.line(points(q),fill=c,width=w,joint='curve')
        arc=[(x,166+int(73*math.sin(x*.009)-42*math.sin(x*.017))) for x in range(1025)]
        ribbon(arc,65,'#351454');ribbon(arc,39,'#8432ad');ribbon(arc,4,PEARL)
        d.polygon(points([(100,920),(395,675),(660,622),(1000,420),(1024,434),(1024,927),(290,954)]),fill='#241735')
        for j in range(5):
            ribbon([(126+38*j,908+7*j),(414+31*j,686+32*j),(711+41*j,632+41*j),(1024,480+53*j)],
                    [23,7,38,10,5][j],['#963ac0',PEARL,'#7933a8',JADE,LIME][j])
        for j in range(6):
            ribbon([(355+28*j,386+9*j),(569+36*j,223+11*j),(802+12*j,268+7*j)],5,'#271232')
        lettering(shell,'44',1024+s*646,458,181,'#251838',True)
        lettering(shell,'W 1 4',1024+s*646,564,33,'#40234b')
        ribbon([(40,868),(186,802),(260,693),(406,649)],14,'#331643')
    d.rectangle((0,957,2047,1023),fill='#1e172b')
    d.rectangle((0,965,2047,975),fill=JADE)
    # 根据头盔上盖的经纬展开反算数字投影，避免顶部的字形被经线挤成一条线。
    medallion=Image.new('RGB',(768,768),LIME)
    cap=ImageDraw.Draw(medallion)
    for rr,stroke,width in [(361,'#281934',8),(342,'#692396',23),(324,'#faf5ce',6)]:
        cap.ellipse((384-rr,384-rr,384+rr,384+rr),outline=stroke,width=width)
    cap.text((375,389),'44',font=font(342,True),anchor='mm',fill='#25163b',stroke_width=11,stroke_fill=PEARL)
    for yy in (195,564):
        cap.line((275,yy,477,yy),fill='#511577',width=11)
    # 分离顶部平面投影和帽壳经纬展开，两者在荧光黄纯色区接缝。
    save(medallion,'Pole44')
    save(shell,'Crown')
    band=Image.new('RGB',(1024,128),'#16191f')
    lettering(band,'P E T R O N A S',512,58,73,PEARL)
    dr=ImageDraw.Draw(band);dr.rectangle((0,115,1024,123),fill=JADE)
    save(band,'Brow')
    tag=Image.new('RGB',(512,100),INK)
    lettering(tag,'W14   /   44',256,48,73,PEARL,False,True)
    save(tag,'Identity')
    straps=Image.new('RGB',(256,1024),'#cfa92e')
    d=ImageDraw.Draw(straps)
    for x in range(0,256,4):d.line((x,0,x,1024),fill='#b89026',width=1)
    for x in (8,16,240,248):
        for y in range(0,1024,13):d.line((x,y,x,y+7),fill='#42391d',width=2)
    for j,c in enumerate('Sabelt'):
        lettering(straps,c,128,166+j*135,138,INK,True)
    save(straps,'Webbing')
    dash=Image.new('RGB',(960,512),'#050910')
    t=ImageDraw.Draw(dash)
    t.rectangle((0,1,960,70),fill='#11272b')
    for x,msg in [(140,'P 01'),(476,'W14    44'),(825,'LAP 01')]:lettering(dash,msg,x,34,45,PEARL,False,True)
    for x in (324,636):t.line((x,84,x,406),fill='#497476',width=4)
    lettering(dash,'N',480,240,322,JADE)
    for x,y,txt,size,c in [(166,130,'KM/H',40,JADE),(166,226,'000',113,PEARL),(166,345,'PIT LIM',42,LIME),
                            (798,127,'RPM',40,JADE),(798,212,'4200',87,PEARL),(798,345,'DRS  -',40,PEARL)]:
        lettering(dash,txt,x,y,size,c,False,True)
    lettering(dash,'ERS',84,454,42,PEARL)
    for j in range(20):t.rectangle((155+j*38,432,186+j*38,479),fill=JADE if j<17 else '#243238')
    save(dash,'Telemetry')
if __name__=='__main__':
    gloveAtlas(globals(),['#282b30','#101316',JADE,'#343b43',PEARL,'#515761'])
    driverAtlas(globals())
    equipment()
    carbon_disc()
    print('W14 44 · garment, helmet and steering maps ready')
