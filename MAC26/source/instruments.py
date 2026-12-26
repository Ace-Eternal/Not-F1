"""以本项目织物裁片为基础生成 11 号手套、服装、仪表及头盔图案。"""
import json, math, os
import shutil
from pathlib import Path
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter, ImageColor

OUT = Path(__file__).resolve().parents[1] / 'textures'
OUT.mkdir(exist_ok=True)
FONTS = Path(os.getenv('MAC26_FONTS','C:/Windows/Fonts'))
INK='#0b1017'
CFRP='#151821'
SNOW='#fbfcff'
SILVER='#c9d0d5'
PI=math.pi
sin,cos=math.sin,math.cos
rng=np.random.default_rng(20)
def rgb(c):return np.array(ImageColor.getrgb(c),dtype=np.float32)
def save(im,name):
    im.save(OUT/(name+'.png'),compress_level=6)
    print(name,im.size,flush=True)
def mix(a,b,t):return a+(b-a)*t
def ease(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)
def raster(a):return Image.fromarray(np.clip(a,0,255).astype('uint8'))
def paste(im,obj,x,y):
    im.paste(obj,(round(x-obj.width/2),round(y-obj.height/2)),obj if obj.mode=='RGBA' else None)
@lru_cache(None)
def font(name,size=300):
    face={'Arial Black':'ariblk','Arial Bold':'arialbd','Arial Bold Italic':'arialbi'}.get(name,'arialbd')
    choices=[FONTS/(v+'.ttf') for v in (face,name,'arialbd')]+[Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')]
    return ImageFont.truetype(str(next(p for p in choices if p.exists())),size)
def letters(txt,w,h,ink=SNOW,face='Arial Bold',track=0,slant=0,outline=None,edge=0):
    f=font(face)
    width=round(sum(f.getlength(c)+track for c in txt))+120
    im=Image.new('RGBA',(width,540))
    d=ImageDraw.Draw(im)
    x=55
    for c in txt:
        d.text((x,10),c,font=f,fill=ink,stroke_width=edge,stroke_fill=outline or ink)
        x+=f.getlength(c)+track
    im=im.crop(im.getbbox())
    if slant:
        dx=slant*im.height
        im=im.transform((im.width+round(dx),im.height),Image.Transform.AFFINE,(1,slant,-dx,0,1,0),Image.Resampling.BICUBIC)
    return im.resize((max(1,round(w)),max(1,round(h))),Image.Resampling.LANCZOS)
def label(im,txt,x,y,w,h,*args,**kw):paste(im,letters(txt,w,h,*args,**kw),x,y)

def normal(z,gain):
    dy,dx=np.gradient(z*gain)
    n=np.dstack((-dx,dy,np.ones_like(dx)))
    return raster((n/np.linalg.norm(n,axis=-1,keepdims=True)+1)*127.5)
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
            label(layers[0],'11',504,442,143,87,white,'Arial Bold Italic')
            label(layers[0],'CADILLAC',503,548,226,30,white)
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
        ink='#15171c';sea='#c8ec29';light='#23252a';reinforce='#545965'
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
        label(sheet,'11',512,338,238,165,SNOW,'Arial Bold Italic')
        label(sheet,'MAC-26',512,473,288,45,SNOW)
        label(sheet,'C A D I L L A C',512,864,408,48,SNOW)
        label(sheet,'11',512,1030,238,172,'#eff3f8','Arial Bold Italic')
        label(sheet,'R A C I N G',512,1174,246,28,SNOW)
        label(sheet,'MAC-26   /   11',512,1475,244,33,SNOW,'Arial Black',5)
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
    y,x=np.indices((512,512),dtype='f')
    p=np.random.default_rng(8).standard_normal(x.shape,dtype=np.float32)
    k=p*4.6+.86*np.roll(p,1,0)+np.sin((x-y)*PI/2)
    save(raster(np.stack([k+36,k+38,k+44],axis=2)),'Microfibre')
    save(normal(p*.12,.44),'Microfibre_N')
    save(raster(k*1.2+193).convert('RGB'),'Microfibre_R')

D=OUT
def card(name,w,h,color):
    global im,g
    im=Image.new('RGB',(w,h),color);g=ImageDraw.Draw(im)
def mark(x,y,s,size,clr='#f3f5ff',style='Arial Bold',anchor='mm',border=0):
    face=font(style,size)
    g.text((x,y),s,font=face,fill=clr,anchor=anchor,stroke_width=border,stroke_fill='#f6f7ff')
card('MAC-26',1024,528,'#070b12')
red='#cbed2d';aqua='#5ce5ff';amber='#ffbd00';white='#f9fcff';green='#31f6ae'
g.rectangle([0,0,1023,78],fill='#1c232a')
mark(28,39,'MAC-26   /   11',48,white,'Arial Bold Italic','lm')
mark(532,39,'READY',42,amber)
mark(994,39,'0:00.000',48,white,'Arial Bold','rm')
for x in [334,686]:g.rectangle([x-2,98,x+2,403],fill='#26465d')
for x,rows in [(30,[('BBAL','56.0'),('DIFF','05'),('MODE','RACE')]),(716,[('SOC','100%'),('OIL','102'),('H2O','88')])]:
    for j,(title,value) in enumerate(rows):
        mark(x,145+100*j,title,39,aqua,'Arial Narrow Bold','lm')
        mark(x+275,145+100*j,value,53,amber if j==2 else white,'Arial Bold','rm')
mark(512,226,'1',257,white,'Arial Black');mark(512,373,'0  KM/H',48,green)
for j in range(32):
    g.rounded_rectangle((26+j*30.5,434,51+j*30.5,475),3,fill=green if j<9 else '#203145')
mark(26,501,'4000 RPM',27,white,'Arial Bold','lm');mark(512,501,'AERO   /   CORNER',27,aqua);mark(996,501,'15 000',27,white,'Arial Bold','rm')
im.save(D/'Telemetry.png')
card('Serial',1024,256,'#111827');g.rectangle((0,0,20,255),fill=red)
mark(74,131,'MAC-26',132,white,'Arial Black','lm');mark(946,131,'11',165,red,'Arial Black','rm')
im.save(D/'Identity.png')

card('Crown',1024,1024,'#15171c')
for d,color,w in [(14,'#e7ff20',16),(48,'#e7ebf5',6),(65,'#424854',6)]:
    g.ellipse((d,d,1024-d,1024-d),outline=color,width=w)
label(im,'11',512,455,538,449,'#dbfa22','Arial Bold Italic')
label(im,'M E X',512,768,280,61,SNOW,'Arial Black')
for i,c in enumerate(('#00a168','#eeeeeb','#e43937')):
    g.rectangle((385+i*86,843,470+i*86,858),fill=c)
save(im,'Roundel')
card('Band',2048,304,'#111319')
g.rectangle((0,273,2048,303),fill='#d5f525')
label(im,'C A D I L L A C',1024,137,1400,153,SNOW)
save(im,'Band')
card('Cheek',1024,384,'#15171b')
label(im,'11',232,195,278,209,'#e3f925','Arial Bold Italic')
label(im,'MAC-26',685,164,460,94,SNOW)
for i,c in enumerate(('#009768','#eeeeeb','#e43937')):
    g.rectangle((455+i*153,254,607+i*153,282),fill=c)
save(im,'Cheek')
driverAtlas(globals())
gloveAtlas(globals(),('#2e3238','#15181d','#cde92b','#414851','#f4f6f7','#969b9f'))
for base in ('Slick','Carbon'):
    for ext in ('','_N','_R'):
        path=Path(base+ext+'.png')
        if not (OUT/path).exists():shutil.copyfile(OUT.parents[1]/'RB22/textures'/path,OUT/path)
