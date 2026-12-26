"""R26 Berlin / metric projections, cut vinyl, sidewall transfers and cockpit legends."""
import json,math,os,sys
from pathlib import Path
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
OUT=Path(__file__).resolve().parents[1]/'textures'
FONTS=Path(os.getenv('R26_FONTS','/System/Library/Fonts/Supplemental'))
SNOW='#f4f4f1';INK='#101214';RED='#ff3609';LZ=Image.Resampling.LANCZOS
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
def pirelli(w,h,fg=SNOW):
    im=Image.new('RGBA',(1300,350))
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((4,8,1295,120),52,fill=fg)
    d.rectangle((4,9,127,346),fill=fg)
    d.rounded_rectangle((121,51,1170,74),11,fill=(0,0,0,0))
    label(im,'IRELLI',740,250,1080,190,fg,'Arial Black',14)
    return im.resize((int(w),int(h)),Image.Resampling.LANCZOS)
# Brand silhouettes are kept separate from the UV layouts; see ../README.md.
SIDEWALL_INK=(248.,248.,244.)
def save(im,name):im.save(OUT/(name+'.png'),compress_level=4)
def compoundStencil(arc):
    # White launch set. The double racing chequer and F1 mark are diametrically opposed.
    ink=np.zeros((2048,2048),'uint8')
    arc(ink,pirelli(553,137,'white'),0,884)
    arc(ink,letters('P ZERO',1078,116,'white','Arial Black',30,.32),math.pi,881)
    for a in (math.pi/2,-math.pi/2):
        mark=Image.new('RGBA',(1390,100));d=ImageDraw.Draw(mark)
        d.line((0,5,1320,5),width=8,fill='white')
        d.line((0,12,670,12),width=10,fill='white')
        d.polygon([(80,23),(253,23),(178,92),(5,92)],fill='white')
        d.polygon([(320,23),(484,23),(409,92),(245,92)],fill='white')
        d.polygon([(550,23),(711,23),(636,92),(475,92)],fill='white')
        for i in range(10):
            p=734+i*54;y=18+i%2*41
            d.polygon([(p,y),(p+54,y),(p+16,y+41),(p-38,y+41)],fill='white')
        d.line([(1290,57),(1310,77),(1345,28),(1360,18),(1379,29),(1376,48),(1389,67),(1371,74),(1359,72),(1359,97),(1340,97),(1340,72),(1320,70)],width=6,fill='white')
        arc(ink,mark,a,894)
    return ink
if 'rubber' in sys.argv:
    import rubber
    rubber.sidewall(sys.modules[__name__],True)
    SIDEWALL_INK=(255.,43.,30.)
    def save(im,name):
        if name=='Sidewall':im.save(OUT/'SoftSidewall.png',compress_level=4)
    rubber.sidewall(sys.modules[__name__],True)
    sys.exit()
def rings(w,h,c=RED):
    a=Image.new('RGBA',(2000,702));d=ImageDraw.Draw(a)
    for j in range(4):d.ellipse((1+433*j,1,699+433*j,699),outline=c,width=59)
    return a.resize((int(w),int(h)),LZ)
def rev(w,h,c=INK,full=True):
    im=Image.new('RGBA',(3300 if full else 732,760));d=ImageDraw.Draw(im)
    d.rectangle((8,205,157,750),fill=c)
    d.rounded_rectangle((8,5,663,470),230,fill=c)
    d.rounded_rectangle((0,134,515,340),102,fill=(0,0,0,0))
    d.rectangle((0,134,215,340),fill=(0,0,0,0))
    d.rectangle((0,340,210,475),fill=(0,0,0,0))
    d.rectangle((8,206,157,750),fill=c)
    d.polygon([(211,340),(370,340),(729,750),(537,750),(211,447)],fill=c)
    if full:
        label(im,'evolut',2016,382,2541,749,c,'Arial',-9,edge=7)
    return im.resize((round(w),round(h)),LZ)
def qatar(w,h,c=INK):
    im=Image.new('RGBA',(1000,545))
    label(im,'visit',500,126,693,251,c,'Arial',44,edge=5)
    label(im,'QATAR',500,404,997,276,c,'Times New Roman Bold',-5)
    return im.resize((round(w),round(h)),LZ)
def castrol(w,h,c=INK):
    im=Image.new('RGBA',(1200,220));d=ImageDraw.Draw(im)
    d.ellipse((4,5,214,215),outline=c,width=28);d.polygon([(10,156),(207,66),(201,121),(22,188)],fill=c)
    label(im,'Castrol',716,106,939,184,c,'Arial Bold',-6,.07)
    return im.resize((round(w),round(h)),LZ)
def nexo(w,h):
    im=Image.new('RGBA',(1500,300));d=ImageDraw.Draw(im)
    for j in range(23):
        k=j/22
        d.line((25+k*347,280-273*math.sin(math.pi*k/2)**2,25+k*347,280-273*math.cos(math.pi*k/2)**2),width=7,fill=INK)
    d.line([(22,277),(33,32),(44,20),(60,23),(334,269),(354,275),(362,246),(366,16)],width=21,joint='curve',fill=INK)
    label(im,'NEXO',990,154,1000,187,INK,'Arial',6,edge=3)
    return im.resize((w,h),LZ)
def camozzi(w,h):
    im=Image.new('RGBA',(980,432));d=ImageDraw.Draw(im)
    for i in (0,1):
        d.arc((315+i*127,10,530+i*127,208),-40+180*i,218+180*i,INK,59)
    label(im,'CAMOZZI',490,310,972,141,INK,'Arial Black',18)
    d.rectangle((10,403,972,424),fill=INK)
    return im.resize((w,h),LZ)
def adidas(w,h):
    im=Image.new('RGBA',(600,450));d=ImageDraw.Draw(im)
    for i in range(3):
        x=79+123*i;y=216-106*i
        d.polygon([(x-73,y+60),(x+15,y+4),(x+15+(442-y-4)*.58,442),(x-73+(442-y-60)*.58,442)],fill=INK)
    return im.resize((w,h),LZ)
def libertex(w,h):
    im=Image.new('RGBA',(1400,194));d=ImageDraw.Draw(im)
    for j in range(3):
        k=9+j*48
        d.polygon([(4,k+46),(42,k),(110,k),(186,k-40),(186,k+4),(131,k+46)],fill=INK)
    label(im,'Libertex',845,99,1080,185,INK,'Arial',3,edge=3)
    return im.resize((w,h),LZ)
def bp(w,h):
    im=Image.new('RGBA',(1100,540));d=ImageDraw.Draw(im)
    for j,(r,c) in enumerate([(261,'#00a056'),(219,'#94d334'),(170,'#ffdd04'),(116,'white')]):
        pts=[]
        for i in range(36):
            t=math.pi*i/18;rr=r*(.69 if i%2 else 1)
            pts.append((270+rr*math.cos(t),270+rr*math.sin(t)))
        d.polygon(pts,fill=c)
    label(im,'bp',831,231,477,431,'#8bd34d','Arial')
    return im.resize((w,h),LZ)
layout={}
def start():
    global canvas
    canvas=Image.new('RGBA',(4096,4096))
def put(key,x,y,im):
    assert x+im.width<=4096 and y+im.height<=4096,key
    layout[key]=[x,y,im.width,im.height];canvas.paste(im,(x,y))
def box(key,x,y,w,h,art,wx=.89,hy=.72):
    im=Image.new('RGBA',(w,h))
    paste(im,art(round(w*wx),round(h*hy)),w/2,h/2)
    put(key,x,y,im)
def finish(name,rgb,rough,metal):
    # The polymer film has a different IOR / roughness from the metal below.
    fg=np.asarray(canvas)
    c=Image.new('RGB',canvas.size,rgb)
    if name=='Deco':
        tw=Image.open(OUT/'Carbon.png').convert('RGB').resize((256,256))
        for i in range(16):
            for j in range(16):c.paste(tw,(256*i,256*j))
    c.paste(canvas,(0,0),canvas)
    save(c,name)
    mask=canvas.getchannel('A')
    mr=Image.new('RGB',canvas.size,(255,rough,metal))
    mr.paste((255,91,33),(0,0,4096,4096),mask)
    save(mr,name+'_MR')
    # Physical relief of die-cut lettering and 2/2 twill under clear resin.
    a=np.asarray(mask.filter(ImageFilter.GaussianBlur(1.1)),dtype='f')/255
    dx=(np.roll(a,1,1)-np.roll(a,-1,1))*45
    dy=(np.roll(a,-1,0)-np.roll(a,1,0))*45
    n=np.empty((4096,4096,3),dtype='uint8')
    n[:,:,0]=128+dx;n[:,:,1]=128+dy;n[:,:,2]=np.maximum(232,255-(dx*dx+dy*dy)/244)
    im=Image.fromarray(n)
    if name=='Deco':
        tile=Image.open(OUT/'Carbon_N.png').resize((256,256))
        background=Image.new('RGB',canvas.size)
        for i in range(16):
            for j in range(16):background.paste(tile,(256*i,256*j))
        background.paste(im,(0,0),mask.filter(ImageFilter.MaxFilter(3)))
        im=background
    save(im,name+'_N')
def transparent(w,h):return Image.new('RGBA',(w,h))
start()
# Nose, x = +/- .30m, z = -.64 to -2.94m. Store transposed.
nose=transparent(960,3680)
def stripe(fn,z,w,h,x=0):
    paste(nose,fn(round(1600*w),round(1600*h)),480-x*1600,(-z-.64)*1600)
stripe(rings,-2.71,.148,.059)
stripe(lambda w,h:rev(w,h,INK,False),-2.495,.093,.123)
stripe(libertex,-2.276,.169,.027)
stripe(qatar,-2.132,.139,.085)
stripe(lambda w,h:pirelli(w,h,INK),-2.008,.161,.043)
stripe(lambda w,h:letters('R26',w,h,RED,'Arial Bold',-14,edge=3),-1.882,.235,.110)
stripe(lambda w,h:letters('perk',w,h,INK,'Arial',-3,edge=7),-1.513,.133,.058,.011)
stripe(lambda w,h:letters('+',w,h,INK,'Arial Bold'),-1.485,.039,.035,-.082)
stripe(adidas,-1.34,.129,.086)
for d in (-1,1):stripe(nexo,-.887,.114,.030,.142*d)
put('Dorsal',8,8,nose.transpose(Image.Transpose.ROTATE_90))
# Shared horizontal projections for the two flanks.
im=transparent(3340,870)
def flank(fn,z,y,w,h,z0=-2.94,z1=-.64,y0=.16,y1=.76):
    a=im.width/(z1-z0);b=im.height/(y1-y0)
    paste(im,fn(round(w*a),round(h*b)),(z-z0)*a,(y1-y)*b)
flank(nexo,-1.034,.57,.371,.068)
flank(lambda w,h:letters('FIA',w,h,INK,'Arial Black',-15),-2.105,.399,.069,.038)
d=ImageDraw.Draw(im);d.ellipse((1145,484,1280,564),outline=INK,width=4)
put('Nose side',8,994,im)
im=transparent(2304,916)
flank(rev,.016,.485,.617,.134,-.85,.4,.18,.677)
put('Sidepod',8,1880,im)
box('Flap',8,2812,1856,504,rev,.86,.71)
box('Halo',8,3332,1884,260,lambda w,h:letters('WORLD OF HYATT',w,h,INK,'Arial Bold',33),.82,.55)
box('Gillette',8,3610,1072,265,lambda w,h:letters('Gillette',w,h,INK,'Arial Black',-17,.235),.83,.55)
box('Nacelle',1099,3610,1048,304,rev,.74,.56)
box('Shoulder',2326,1880,1100,475,castrol,.75,.34)
box('Camozzi',2326,2376,1008,411,camozzi,.74,.79)
box('Visit',2326,2804,942,641,qatar,.66,.55)
box('Halo rings',2180,3470,812,354,rings,.79,.7)
box('Halo R',3446,1870,611,617,lambda w,h:rev(w,h,INK,False),.69,.72)
box('Headrest',2304,3850,1130,218,lambda w,h:letters('HÜLKENBERG',w,h,INK,'Arial Bold',24),.8,.52)
box('Harness',3420,2502,662,193,lambda w,h:letters('BORToLETO'.upper(),w,h,INK,'Arial Bold',28),.78,.44)
box('Aleph',3377,2830,644,246,lambda w,h:letters('Aleph',w,h,INK,'Arial',-3),.76,.66)
box('Halo inner',3390,3210,673,231,rev,.82,.61)
finish('Alloy',(206,204,199),78,207)
start()
# Woven carbon and unpainted sections.
box('Tail rings',8,8,2672,945,rings,.736,.71)
box('Wing back',8,975,2682,511,lambda w,h:rev(w,h,SNOW),.53,.68)
im=transparent(2100,700)
flank(rings,.627,.873,.285,.099,.395,1.96,.615,1.135)
flank(bp,1.464,.834,.202,.091,.395,1.96,.615,1.135)
put('Fin',8,1512,im)
box('Qatar',2708,8,1368,775,lambda w,h:qatar(w,h,SNOW),.625,.544)
box('Ninja',2214,1520,1834,600,lambda w,h:letters('ninjaOne',w,h,SNOW,'Arial Bold',-14),.76,.52)
box('Extreme',2706,796,1350,369,lambda w,h:letters('E  Extreme',w,h,SNOW,'Arial Bold',-9),.84,.60)
box('Revolut',10,2260,1282,336,lambda w,h:rev(w,h,SNOW),.81,.61)
box('team',8,2610,1360,216,lambda w,h:letters('Audi Revolut F1 Team',w,h,SNOW,'Arial Bold',-10),.87,.47)
box('rings',8,2844,812,295,lambda w,h:rings(w,h,SNOW),.88,.82)
box('floor',8,3180,1500,284,lambda w,h:letters('R26    /    AUDI FORMULA RACING    •    NEUBURG',w,h,SNOW,'Arial',26),.9,.4)
finish('Deco',(23,24,27),84,80)
(OUT/'layout.json').write_text(json.dumps(layout,indent=1))
