"""Paint master for the MP4-21. Coordinates on side panels and nose are in metres.
Python 3, Pillow, NumPy. All patterns and lettering are drawn here at build time.
"""
import json, math, os
from pathlib import Path
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter, ImageColor

OUT = Path(__file__).resolve().parents[1] / 'textures'
OUT.mkdir(exist_ok=True)
FONTS = Path(os.getenv('MP421_FONTS','/System/Library/Fonts/Supplemental'))
INK='#0b1017'
CFRP='#151821'
SNOW='#fbfcff'
SILVER='#c9d0d5'
AQUA='#ed1722'
RED='#ff0710'
WINE='#690023'
PI=math.pi
sin,cos=math.sin,math.cos
rng=np.random.default_rng(21)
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
    return ImageFont.truetype(str(FONTS/(name+'.ttf')),size)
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
CHROME='#e3e6e9'
SMOKE='#747278'
BLACK='#08090c'
LZ=Image.Resampling.LANCZOS
def field(w,h,col=CHROME):return Image.new('RGB',(w,h),col)
def cut(w,h):return Image.new('RGBA',(w,h))
def star(d,col=INK,halo=None):
    im=cut(800,800);p=ImageDraw.Draw(im)
    p.ellipse((3,3,797,797),fill=halo,outline=col,width=27)
    for i in range(3):
        a=i*2*PI/3
        def pt(x,y):return (400+cos(a)*x-sin(a)*y,400+sin(a)*x+cos(a)*y)
        p.polygon([pt(-54,20),pt(0,-392),pt(54,20),pt(0,67)],fill=col)
        if halo:p.polygon([pt(0,0),pt(0,-360),pt(43,18)],fill='#a6a9ae')
    return im.resize((d,d),LZ)
def mobil(w,h,one=False,below=False):
    a=cut(1470 if one and not below else 1040,640 if below else 320);p=ImageDraw.Draw(a)
    label(a,'M',155,160,303,311,BLACK,'Arial Bold')
    for x in (0,55):
        p.ellipse((328+x,72+x,575-x,319-x),outline=BLACK,width=31)
    label(a,'bil',819,161,444,316,BLACK,'Arial Bold',-9)
    if one:
        x,y=(520,480) if below else (1299,160)
        p.rectangle((x-167,y-158,x+167,y+157),fill=BLACK)
        p.polygon([(x-59,y-109),(x+25,y-133),(x+46,y-133),(x+46,y+131),(x-24,y+131),(x-24,y-69),(x-59,y-63)],SNOW)
    return a.resize((w,h),LZ)
def outlined(im,n,col=BLACK):
    a=ImageOps.expand(im,n)
    mask=a.getchannel('A').filter(ImageFilter.MaxFilter(n*2+1))
    b=Image.new('RGBA',a.size,col);b.putalpha(mask);b.alpha_composite(a)
    return b
def walker(w,h,reverse=False,light=True,hood=False):
    # Contours in the man's own 300 x 520 coordinate space.
    im=cut(1500,540);c=SNOW if light else BLACK
    for i,word in enumerate(('JOHNNIE','WALKER')):
        label(im,word,582+i*22,164+232*i,1150-i*72,183,c,'Arial Bold',2)
    figure=cut(320,540);d=ImageDraw.Draw(figure)
    shapes=[
      [(63,13),(115,4),(144,13),(138,48),(168,57),(158,64),(101,58),(54,70),(44,60),(75,49)],
      [(79,61),(130,63),(140,76),(151,89),(139,92),(141,105),(131,112),(110,108),(104,130),(76,110),(71,88)],
      [(76,104),(106,130),(134,118),(145,146),(131,158),(175,196),(176,221),(155,238),(143,225),(130,254),(109,271),(92,265),(82,278),(48,251),(22,248),(5,236),(45,210),(60,182),(38,169),(55,153),(72,157),(83,133),(52,119),(43,98)],
      [(171,203),(236,187),(248,174),(267,178),(262,199),(243,208),(184,225)],
      [(78,268),(122,279),(149,256),(146,274),(124,298),(95,316),(75,359),(64,359),(32,317),(60,274)],
      [(39,332),(70,370),(42,435),(37,476),(74,484),(78,499),(8,508),(3,485),(16,464),(12,422)],
      [(133,286),(157,278),(183,324),(186,378),(171,406),(156,373),(159,346),(125,309)],
      [(180,392),(199,373),(212,408),(258,448),(283,442),(298,452),(249,481),(224,458),(191,446)],
    ]
    for pts in shapes:d.polygon(pts,c)
    d.line((246,198,46,480),c,7)
    for pts in [[(104,139),(131,158),(131,186)],[(85,70),(100,81),(96,99)],[(75,215),(97,253),(84,243)]]:
        d.polygon(pts,(0,0,0,0))
    if hood:
        im=cut(1110,905)
        paste(im,figure.resize((567,735),LZ),555,370)
        label(im,'JOHNNIE WALKER',555,815,1080,106,c,'Arial Bold',-7)
        return im.resize((w,h),LZ)
    paste(im,figure,1334,269)
    if reverse:
        im=cut(1500,540)
        for i,word in enumerate(('JOHNNIE','WALKER')):
            label(im,word,913-i*21,164+232*i,1150-i*72,183,c,'Arial Bold',2)
        paste(im,ImageOps.mirror(figure),163,269)
    if light:im=outlined(im,6)
    return im.resize((w,h),LZ)
def schueco(w,h):
    im=cut(1110,285)
    label(im,'SCHÜCO',555,141,1090,277,BLACK,'DIN Alternate Bold',14)
    return im.resize((w,h),LZ)
def sap(w,h):
    im=cut(650,320);ImageDraw.Draw(im).polygon([(0,0),(649,0),(316,319),(0,319)],BLACK)
    label(im,'SAP',202,151,355,172,SNOW,'Arial Black',-15)
    return im.resize((w,h),LZ)
def att(w,h):
    # The staggered bands wrap over a sphere. The top and bottom rings
    # taper at the left and right silhouette, with a wider western stroke.
    im=cut(960,1188);d=ImageDraw.Draw(im)
    for j,(latitude,bow,stroke) in enumerate([(-.784,.238,22),(-.546,.282,32),
                 (-.309,.298,41),(-.069,.29,48),(.193,.25,54),(.471,.197,56),(.723,.127,55)]):
        length=math.sqrt(1-latitude**2)
        upper=[];lower=[]
        for k in range(241):
            u=k/120-1
            x=length*u
            y=latitude+bow*(1-u*u)**.635
            a,b=480+410*x,415+409*y
            weight=stroke*(.513-.155*math.sin(2.78*u))*(1-u*u)**.18
            upper.append((a,b-weight));lower.append((a,b+weight))
        d.polygon(upper+lower[::-1],BLACK)
    d.arc((225,12,735,181),177,363,fill=BLACK,width=23)
    d.arc((88,238,872,847),52,128,fill=BLACK,width=19)
    label(im,'at&t',480,1039,902,253,BLACK,'Arial Bold',-3)
    return im.resize((w,h),LZ)
def finish(im,key):
    # Match paint samples to material classes before filtering. Retain the
    # neutral metal response across gaps between markings and under the vinyl.
    save(im,key)
    width,height=im.size
    m=field(width,height);n=field(width,height)
    for y in range(0,height,192):
        y0=max(0,y-4);y1=min(height,y+196)
        b=np.asarray(im.crop((0,y0,width,y1)),dtype='f')
        r,g,v=b.transpose(2,0,1)
        chrome=np.clip(1-np.maximum(abs(r-227),abs(v-233))/14,0,1)
        smoke=np.clip(1-np.maximum(abs(r-116),abs(v-120))/14,0,1)
        pigment=np.clip((r-g-10)/101,0,1)
        metal=.019+.976*chrome+.83*smoke+.04*pigment
        rough=84-63*chrome-51*smoke-23*pigment
        # Fine orange peel, less than one unit of RMS slope on the plated areas.
        hmap=.16*(1-chrome)+.05*pigment+.01*smoke
        hmap=np.asarray(raster(hmap*255).filter(ImageFilter.GaussianBlur(.96)),dtype='f')/255
        dx=(np.roll(hmap,1,1)-np.roll(hmap,-1,1))*96
        dy=(np.roll(hmap,-1,0)-np.roll(hmap,1,0))*96
        sl=slice(y-y0,y-y0+192)
        m.paste(raster(np.stack((r*0+255,rough,metal*255),-1)[sl]),(0,y))
        n.paste(raster(np.stack((128+dx,128+dy,255-(dx*dx+dy*dy)/254),-1)[sl]),(0,y))
    save(m,key+'_MR');save(n,key+'_N')
def flank(s):
    im=field(4096,2048);d=ImageDraw.Draw(im)
    # Side elevation of clamshell and airbox, metres referenced to chassis.
    k=4096/2.2
    def pt(z,y):return round(k*(z+.55 if s<0 else 1.65-z)),round(k*(1.10-y))
    def icon(z,y,obj):paste(im,obj,*pt(z,y))
    def text(t,z,y,w,h,face='Arial Bold',ink=BLACK,space=0):
        icon(z,y,letters(t,w*k,h*k,ink,face,space))
    def line(q,w=2,c='#545960'):d.line([pt(*p) for p in q],c,w,joint='curve')
    # The smoked band drops to the floor upstream of the coke-bottle waist.
    up=[(-.49,.353),(-.481,.46),(-.457,.513),(-.404,.547),(-.34,.559),(-.24,.561),(-.09,.549),(.12,.518),(.39,.484),(.61,.462),(.81,.454),(1.1,.47)]
    lo=[(-.49,.335),(-.449,.232),(-.31,.193),(-.15,.178),(.2,.163),(.43,.173),(.72,.217),(.91,.328),(1.10,.47)]
    import scipy.interpolate as ip
    def spline(q):
        a,b=zip(*q);return list(zip(np.linspace(a[0],a[-1],470),ip.PchipInterpolator(a,b)(np.linspace(a[0],a[-1],470))))
    d.polygon([pt(*p) for p in spline(up)+spline(lo)[::-1]],SMOKE)
    line(spline(up),4,INK)
    icon(-.008,.352,walker(round(.738*k),round(.263*k),s<0))
    icon(.644,.768,mobil(round(.468*k),round(.103*k),True))
    icon(1.026,.655,star(round(.084*k),BLACK))
    text('Mercedes-Benz',.709,.660,.50,.069,'Times New Roman',BLACK,-4)
    icon(.228,.89,walker(round(.333*k),round(.118*k),s<0,False))
    text('BOSS',.060,.718,.133,.034,'Times New Roman Bold')
    text('HUGO BOSS',.06,.693,.128,.013)
    d.ellipse([*pt(.315+.05*s,.79),*pt(.315-.05*s,.684)],outline=RED,width=5)
    text('E',.315,.738,.036,.064,'Arial Bold',RED)
    for z,y in [(-.33,.545),(-.41,.274),(-.105,.196),(.32,.16),(.51,.182),(.425,.632),(.369,.794),(.06,.855),(.073,.946),(.842,.604),(.965,.708)]:
        x,b=pt(z,y)
        d.ellipse((x-6,b-6,x+6,b+6),fill='#838180',outline=INK,width=2)
        d.line((x-3,b+2,x+3,b-2),INK,1)
    line([(-.164,.103),(-.164,.535),(-.16,.567)])
    line([(.391,.823),(.387,.731),(.413,.645),(.436,.61)])
    line([(.043,.822),(.314,.816),(.364,.828),(.406,.99)])
    finish(im,'Body_'+('L' if s<0 else 'R'))
def nose():
    im=field(6144,3072);d=ImageDraw.Draw(im)
    # The flat top uses |a|<.18. Its rolled shoulder and the whole side
    # continue out to |a|=.625, without a seam through the red stripe.
    k=6144/2.5
    def pt(z,a):return round(k*(z+2.7)),round(k*(.625-a))
    for s in (-1,1):
        def line(q,w=2,c='#46494e'):d.line([pt(z,s*a) for z,a in q],c,w,joint='curve')
        for a,col,w in [(.171,INK,130),(.161,'#34343b',94),(.164,RED,44)]:
            line([(-2.7,a),(-2.38,a),(-1.55,a),(-.71,a),(-.50,a),(-.24,a)],w,col)
        line([(-1.19,.22),(-1.04,.252),(-.82,.257),(-.765,.294),(-.76,.476),(-.81,.484),(-.92,.49)])
        line([(-1.629,0),(-1.63,.095),(-1.62,.116),(-1.61,.129),(-1.58,.137),(-1.27,.137),(-1.25,.12),(-1.234,.084),(-1.235,0)])
        line([(-1.66,0),(-1.66,.224),(-1.649,.24),(-1.643,.41),(-1.656,.485),(-1.66,.625)],4)
        line([(-2.464,.189),(-2.465,.4),(-2.46,.625)])
        line([(-.934,0),(-.932,.14),(-.924,.162),(-.872,.193),(-.857,.24)])
        for z,a in [(-1.274,.119),(-1.588,.116),(-1.693,.10),(-1.685,.399),(-1.285,.24),(-.925,.25),(-.941,.095)]:
            x,y=pt(z,s*a)
            d.ellipse((x-6,y-6,x+6,y+6),fill='#938979',outline=INK,width=2)
            d.line((x-3,y+1,x+3,y-1),INK,2)
        logo=letters('SIEMENS',1218,188,BLACK,'Arial Bold',6)
        if s>0:logo=logo.rotate(180)
        paste(im,logo,*pt(-1.038,s*.289))
    def hood(z,obj):paste(im,obj.transpose(Image.Transpose.ROTATE_270),*pt(z,0))
    # Soft transition from red perimeter to the black star backing.
    for i in range(488):
        t=i/487;z=-2.65+.198*t
        half=.148*math.sqrt(max(0,1-(max(0,.224-t)/.084)**2))
        if t<.448:
            for sign in (-1,1):
                d.line([pt(z,sign*(half if t>.14 else 0)),pt(z,sign*(.626-.441*ease((t-.177)/.266)))],RED,3)
        if t>.14:
            val=round(38+188*ease((t-.448)/.552))
            d.line([pt(z,-half),pt(z,half)],(val,val+2,val+6),2)
    hood(-2.555,star(436,'#f3f4f5','#333438').resize((517,255),LZ))
    hood(-2.619,letters('McLaren',168,17,SNOW,'Arial Bold Italic'))
    hood(-2.41,mobil(510,181,True,True))
    hood(-2.195,att(544,495))
    hood(-1.962,letters('SIEMENS',555,81,BLACK,'Arial Bold',5))
    hood(-1.806,sap(329,177))
    hood(-1.466,letters('3',208,298,'#343337','Arial Bold',outline=SNOW,edge=5))
    hood(-1.196,walker(534,467,False,False,True))
    hood(-.998,letters('SIEMENS',524,84,BLACK,'Arial Bold',5))
    for s in (-1,1):
        x,y=pt(-1.467,s*.056)
        d.ellipse((x-19,y-17,x+19,y+17),'#dddddd','#86858c',2)
    x,y=pt(-.848,.038)
    d.ellipse((x-14,y-13,x+14,y+13),RED,'#b3aa8e',4)
    finish(im,'Nose')
def deck():
    # Each half is a plan projection of one radiator cover, looking down.
    im=field(4096,2048);d=ImageDraw.Draw(im)
    k=2048/.82
    def pt(z,x):return round((z+.5)*k),round((.82-x)*k)
    def line(q,c,w=2):d.line([pt(z,x) for z,x in q],c,w,joint='curve')
    import scipy.interpolate as ip
    def curve(q):
        z,x=zip(*q);zz=np.linspace(z[0],z[-1],400)
        return list(zip(zz,ip.PchipInterpolator(z,x)(zz)))
    route=curve([(-.50,.294),(-.366,.316),(-.172,.402),(.02,.465),(.225,.49),(.465,.472),(.65,.437),(.837,.357),(1.14,.228)])
    for col,w in [(INK,112),('#303239',91),(RED,46)]:line(route,col,w)
    for q in [[(-.161,.712),(-.162,.555),(-.183,.52),(-.265,.486),(-.296,.445),(-.302,.307),(-.288,.252)],[(-.43,.288),(-.403,.366),(-.34,.416),(-.335,.593),(-.33,.676)],[(-.079,.256),(.289,.244),(.321,.261),(.345,.345),(.31,.383),(.09,.413),(.046,.398),(-.079,.256)],[(.16,.689),(.334,.63),(.56,.532),(.67,.485),(.697,.432),(.85,.312),(.818,.278),(.62,.328),(.48,.311)]]:
        line(q,'#444850')
    for z,x in [(-.185,.57),(-.199,.644),(-.276,.416),(-.346,.51),(-.077,.347),(.294,.272),(.291,.361),(.434,.564),(.73,.342),(.644,.454)]:
        a,b=pt(z,x);d.ellipse((a-7,b-7,a+7,b+7),'#a29f93',INK,width=2)
        d.line((a-3,b-2,a+3,b+2),INK,3)
    for side in ('L','R'):
        b=im.copy()
        logo=schueco(358,87).rotate(-16,expand=1,resample=Image.Resampling.BICUBIC)
        if side=='R':logo=logo.rotate(180)
        paste(b,logo,*pt(-.059,.365))
        finish(b,'Deck_'+side)
def surfaces():
    import sys,types,rubber,driver_paint,glove_paint
    sys.path.insert(0,str(OUT.parents[1]/'W11/source'))
    import avon
    avon.sidewall(types.SimpleNamespace(**globals()))
    rubber.paintSurfaces(globals())
    globals()['normal']=rubber.normal
    glove_paint.gloveAtlas(globals(),('#e6e5e1','#1a1a1c','#fa1415','#333336','#faf8f4','#98999b'))
    driver_paint.driverAtlas(globals())
def atlas():
    tiles={}
    def tile(key,im):tiles[key]=im
    def airline(w,h,text,offset=0):
        im=field(w,h,RED)
        logo=letters(text,w*(.733 if text=='Emirates' else .783),h*(.625 if offset else .70),
                     '#ededf0','Times New Roman Bold',-8,.105)
        shade=Image.new('RGBA',logo.size,'#42080e');shade.putalpha(logo.getchannel('A'))
        x=w*(.5+offset);y=h*(.449 if offset else .49)
        paste(im,shade,x+6,y+9);paste(im,logo,x,y)
        return im
    tile('Front',airline(1640,336,'Emirates',.058))
    tile('Wing',airline(2350,421,'Fly Emirates'))
    tile('WingBack',airline(1650,271,'Fly Emirates'))
    im=field(1296,485);paste(im,mobil(954,280),650,290)
    for x in (42,1253):
        for y in (69,417):
            ImageDraw.Draw(im).ellipse((x-8,y-8,x+8,y+8),INK)
    tile('End',im)
    for s in (-1,1):
        im=field(1350,1140);d=ImageDraw.Draw(im)
        def xy(x,y):return x if s<0 else 1350-x,y
        def lab(t,x,y,w,h,face='Arial Bold'):
            label(im,t,*xy(x,y),w,h,BLACK,face)
        x,y=xy(574,226)
        d.ellipse((x-338,y-175,x+338,y+175),outline=BLACK,width=19)
        lab('Henkel',574,226,548,127)
        paste(im,schueco(617,162),*xy(968,558))
        lab('Windows + Solar',966,693,604,67,'Arial')
        lab('Hilton',1064,997,386,104,'Times New Roman Bold')
        x,y=xy(1064,864);d.ellipse((x-107,y-75,x+107,y+75),outline=BLACK,width=10)
        lab('H',1064,864,102,106,'Times New Roman Bold Italic')
        x,y=xy(1197,221);d.ellipse((x-85,y-85,x+85,y+85),outline=BLACK,width=6)
        d.polygon([(x-65,y-43),(x-31,y-35),(x-2,y-51),(x+46,y-38),(x+70,y-47),(x+44,y-15),(x+63,y),(x+42,y+1),(x+23,y+38),(x+39,y+52),(x+7,y+42),(x-19,y+12),(x-57,y+31),(x-38,y-10)],INK)
        for x0,y0 in [(313,94),(552,97),(845,72),(1097,427),(1273,982),(821,974)]:
            x,y=xy(x0,y0);d.ellipse((x-7,y-7,x+7,y+7),fill='#808183',outline=INK,width=3)
        tile('Rear'+('L' if s<0 else 'R'),im)
    im=field(1110,156)
    d=ImageDraw.Draw(im)
    # The small wordmark follows the curved, turned lip of the inlet.
    def stroke(*q):d.line(q,BLACK,18,joint='curve')
    d.rounded_rectangle((32,81,157,139),radius=28,outline=BLACK,width=14)
    stroke((150,87),(150,30),(75,30))
    for x in (194,800):
        d.ellipse((x-1,43,x+17,61),BLACK)
        stroke((x+8,80),(x+8,119),(x+16,131),(x+61,131))
    stroke((253,132),(277,132),(290,122),(290,94),(301,85),(390,85))
    stroke((570,35),(446,35),(425,46),(419,61),(433,81),(556,81))
    stroke((449,82),(430,84),(419,103),(427,121),(445,132),(570,132))
    stroke((873,80),(873,118),(885,131),(1023,131),(1041,120),(1041,80))
    for i in range(9):
        for s in (-1,1):
            x=606+i*19;y=81+s*(i-4)*16;r=13-abs(i-4)*1.65
            d.ellipse((x-r,y-r,x+r,y+r),BLACK)
    tile('Intake',im)
    im=field(870,182,BLACK);label(im,'JOHNNIE WALKER',435,90,785,105,SNOW,'Arial Bold',1);tile('Visor',im)
    im=field(620,270,BLACK);label(im,'BOSS',310,109,572,169,SNOW,'Times New Roman Bold');label(im,'HUGO BOSS',310,234,554,41);tile('Boss',im)
    im=field(480,480,'#171717');paste(im,star(390,SNOW),240,240);tile('Horn',im)
    im=field(1120,166,'#1b1917')
    for i,(t,x,w,h) in enumerate([('000',195,302,87),('1',560,77,136),('4850',902,384,86)]):
        label(im,t,x,83,w,h,'#ff5d13','DIN Condensed Bold',24)
    tile('LCD',im)
    im=field(660,168,'#bdbebc');label(im,'McLaren',326,45,244,37,BLACK,'Arial Bold Italic')
    label(im,'MP4-21   •   03',330,112,563,68,BLACK,'Arial Bold');tile('Serial',im)
    im=field(470,90,BLACK);label(im,'TEAM McLAREN MERCEDES',235,45,436,39,SNOW,'Arial Bold Italic');tile('Badge',im)
    im=field(800,800,'#27272b')
    for i in range(2):
        for t,w,phi in [('ENKEI',112,.0),('∞',35,.41),('MP4/21A-03',88,1.57)]:
            a=phi+i*PI
            paste(im,letters(t,w,24,'#d1d0cb','Arial Bold Italic').rotate(-a*180/PI,resample=Image.Resampling.BICUBIC,expand=1),400+370*sin(a),400-370*cos(a))
    tile('Enkei',im)
    for i,tag in enumerate(('TC','DIFF','MIX','BRK','REV','MAP')):
        im=field(292,292,'#18191b');d=ImageDraw.Draw(im)
        for j in range(12):
            a=j*PI/6;d.arc((7,7,285,285),j*30-104,j*30-77,fill=[RED,SNOW,'#057adb','#e06504','#a37bcd','#ffe800'][i],width=7)
            label(im,str(j),146+112*sin(a),146-112*cos(a),16 if j<10 else 31,25)
        label(im,tag,146,146,110,35);tile(tag,im)
    for i,t in enumerate(('PIT','N','RAD','+','OIL','OK','-','X')):
        im=field(156,156,['#fd190b','#f78816','#05af5c','#0049c9','#fc0e10','#f7be04','#ff8005','#f1c400'][i])
        label(im,t,78,77,min(117,41*len(t)),49,BLACK)
        tile('Key'+str(i),im)
    # Place tallest first. Copy a 10 px gutter before generating mipmaps.
    sheet=field(4096,4096,BLACK);table={};rows=[]
    for key,im in sorted(tiles.items(),key=lambda pair:-pair[1].height):
        w,h=im.size
        row=next((r for r in rows if r[0]+w+20<=4096),None)
        if row is None:
            row=[0,sum(r[2] for r in rows),h+20];rows.append(row)
        x,y,_=row;row[0]+=w+20
        assert y+h+20<=4096,(key,y,h,rows)
        sheet.paste(Image.fromarray(np.pad(np.asarray(im),((10,10),(10,10),(0,0)),mode='edge')),(x,y))
        table[key]=[x+10,y+10,w,h]
    (OUT/'layout.json').write_text(json.dumps(table,indent=2))
    finish(sheet,'Markings')
if __name__=='__main__':
    flank(-1);flank(1);nose();deck();atlas();surfaces()
