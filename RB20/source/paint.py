"""Paint master for the RB20. Coordinates on side panels and nose are in metres.
Python 3, Pillow, NumPy. All patterns and lettering are drawn here at build time.
"""
import json, math, os
import laminate
from pathlib import Path
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter, ImageColor

OUT = Path(__file__).resolve().parents[1] / 'textures'
OUT.mkdir(exist_ok=True)
FONTS = Path(os.getenv('RB20_FONTS','/System/Library/Fonts/Supplemental'))
INK='#0b1017'
CFRP='#151821'
SNOW='#fbfcff'
SILVER='#c9d0d5'
# Dashboard accents
AQUA='#ffb81c'
RED='#f20a24'
WINE='#690023'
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
NAVY='#141c31'
SIDEWALL_INK=(255.,222.,2.)
INDIGO='#151e3d'
BLACK='#0b0e18'
YELLOW='#ffc402'
LZ=Image.Resampling.LANCZOS
field=lambda w,h,c=NAVY:Image.new('RGB',(w,h),c)
@lru_cache(None)
def emblem(k):
    return Image.open(Path(__file__).parent/'emblems'/(k+'.png')).convert('RGBA')
def brand(k,w,h):
    return emblem(k).resize((round(w),round(h)),LZ)
def oracle(w,h):
    src=brand('oracle',w,h)
    layer=Image.new('RGBA',src.size,SNOW);layer.putalpha(src.getchannel('A'))
    return layer
def outlined(img,stroke=5,c=BLACK):
    out=Image.new('RGBA',(img.width+stroke*2,img.height+stroke*2),c)
    a=Image.new('L',out.size)
    a.paste(img.getchannel('A'),(stroke,stroke))
    out.putalpha(a.filter(ImageFilter.MaxFilter(stroke*2+1)))
    out.alpha_composite(img,(stroke,stroke))
    return out
def number(w,h):
    im=Image.new('RGBA',(400,520))
    ImageDraw.Draw(im).polygon([(0,79),(146,9),(392,9),(392,510),(130,510),(130,184),(99,206)],fill='#ff0e0b')
    return im.resize((w,h),LZ)
def bybit(w,h,front=False):
    im=Image.new('RGBA',(1100,310))
    label(im,'BYB',397,160,776,226,SNOW,'Arial Bold',5)
    label(im,'T',988,160,209,219,SNOW,'Arial Bold')
    bar=(814,0,867,306) if front else (803,0,878,306)
    ImageDraw.Draw(im).rectangle(bar,fill='#ffce06')
    return im.resize((w,h),LZ)
def rauch(w,h):
    im=Image.new('RGBA',(680,255))
    d=ImageDraw.Draw(im)
    for a,c in [(0,'#e54216'),(8,'#ffcb18'),(14,'#b55017'),(19,'#ffda0c')]:
        d.ellipse((a,a,679-a,254-a),fill=c)
    d.ellipse((81,88,161,169),fill=RED)
    d.polygon([(112,87),(118,49),(133,75),(145,54),(141,98)],fill='#26652a')
    label(im,'RAUCH',376,128,400,108,'#172018','Arial Bold',-6,.11)
    return im.resize((w,h),LZ)
def castore(w,h):
    im=Image.new('RGBA',(500,296))
    d=ImageDraw.Draw(im)
    for s in (-1,1):
        for j in range(4):
            d.polygon([(250+s*x,y) for x,y in [(6+j*14,185),(15+j*32,91+j*30),(101+j*23,8+j*35),(242-j*18,3+j*33),(180-j*9,34+j*33),(80+j*7,153+j*9)]],SNOW)
    label(im,'CASTORE',250,250,373,61,SNOW,'Arial Bold',19)
    return im.resize((w,h),LZ)
def heuer(w,h):
    im=Image.new('RGBA',(600,542));d=ImageDraw.Draw(im)
    d.polygon([(0,0),(599,0),(599,386),(300,541),(0,386)],SNOW)
    d.rectangle((16,17,583,201),fill='#006247')
    d.polygon([(16,215),(583,215),(583,376),(300,522),(16,376)],'#dc2019')
    label(im,'TAG',300,106,515,135,SNOW,'Arial Black',-8)
    for j,c in enumerate('HEUER'):
        dh=[119,165,221,165,119][j];label(im,c,88+j*106,238+dh/2,85,dh,SNOW,'Arial Black')
    return im.resize((w,h),LZ)
def finish(im,name):
    save(im,name)
    # One UV-matched set per panel. A film edge stands slightly proud of
    # painted surfaces. The exposed lower return carries a twill relief.
    a=np.asarray(im.resize((im.width//2,im.height//2),LZ))
    r,g,b=a.astype(np.float32).transpose(2,0,1)
    ink=ease((np.maximum(r,g)-60)/66)
    white=ease((np.minimum(np.minimum(r,g),b)-97)/100)
    satin=ease((35-b)/9)*(1-ink)
    y,x=np.indices(ink.shape,dtype=np.float32)
    # A bevel of about one texel at the sponsor edges, no baked highlights.
    height=.065*ink+.085*white
    # Repeating sub-millimetre paint grain keeps the lossless package small.
    seed={'Nose':17,'Body_L':23,'Body_R':37,'Markings':41}[name]
    grain=np.tile(np.random.default_rng(seed).standard_normal((64,128),dtype=np.float32),
                  (ink.shape[0]//64,ink.shape[1]//128))
    height+=grain*(.0105-.0051*ink)
    rough=100-11*ink-5*white-10*satin+grain*1.38
    metal=46-34*ink+20*satin
    if name=='Markings':
        table=json.loads((OUT/'layout.json').read_text())
        for key,(xx,yy,w,h) in table.items():
            if not key.startswith(('FrontMobil','Claro','Mobil','DRS','Chase','Rock','FloorFence','RearBase')):continue
            ri=slice(yy//2,(yy+h)//2)
            ci=slice(xx//2,(xx+w)//2)
            vv,uu=np.indices(ink[ri,ci].shape,dtype='f')
            pitch=2234/1936 if key.startswith('FloorFence') else 970/1260 if key=='Rock' else 1.06
            _,weft,gloss=laminate.bias((uu+.5)*pitch,(vv+.5)*pitch)
            bare=1-ink[ri,ci]
            height[ri,ci]+=bare*weft*.157
            rough[ri,ci]=mix(rough[ri,ci],gloss+4.,bare)
            metal[ri,ci]=mix(metal[ri,ci],67.,bare)
    if name.startswith('Body_'):
        # The exposed fabric follows the contour of the undercut, aligned
        # to the colour pass. The twill changes handedness on the other side.
        undercut=ease((y-823)/39)*(1-ink)
        u=(x if name=='Body_L' else 2047-x)
        warp=(u+y)/5.3
        weft=(y-u)/5.3
        over=((np.floor(warp)+np.floor(weft))%4)<2
        cord=np.sqrt(np.maximum(0,np.sin(PI*(np.where(over,warp,weft)%1))))
        height+=undercut*cord*.134
        rough=mix(rough,98-14*cord+grain*1.8+5*over,undercut)
        metal=mix(metal,75+cord*9,undercut)
    raw=np.full(a.shape,255,dtype='uint8')
    raw[:,:,1]=np.clip(rough,0,255).astype('uint8')
    raw[:,:,2]=np.clip(metal,0,255).astype('uint8')
    save(Image.fromarray(raw),name+'_MR')
    nx=(np.roll(height,1,1)-np.roll(height,-1,1))*.68
    ny=(np.roll(height,-1,0)-np.roll(height,1,0))*.68
    length=np.sqrt(1+nx*nx+ny*ny)
    save(raster(np.stack([127.5*(1+nx/length),127.5*(1+ny/length),127.5*(1+1/length)],axis=-1)),name+'_N')
def flanks(right):
    # Two bands. Project the airbox onto a vertical plane. Wrap the second
    # band over the lip of the sidepod, along the flank and into its undercut.
    engine=field(4096,1024)
    d=ImageDraw.Draw(engine)
    d.ellipse((178,-267,1489,387),fill=YELLOW)
    d.rectangle((0,0,670,344),fill=YELLOW)
    # Tail-less long bull. Stretch the back across the fin, pitch the rear
    # hooves down along the slope of the cover; preserve the yellow keyline.
    bull=brand('bull',1900,640)
    bd=ImageDraw.Draw(bull)
    bd.polygon([(1350,0),(1900,0),(1900,348),(1570,355),(1350,231)],fill=(0,0,0,0))
    bd.polygon([(1350,202),(1560,288),(1640,400),(1548,400),(1510,334),(1350,268)],YELLOW)
    bd.polygon([(1310,211),(1546,299),(1611,386),(1560,386),(1522,319),(1310,253)],RED)
    bull=bull.resize((1900,420),LZ).transform((1900,540),Image.Transform.AFFINE,(1,0,0,-.057,1,0),Image.Resampling.BICUBIC)
    paste(engine,bull,1912,247)
    d=ImageDraw.Draw(engine)
    # The two yellow outlines turn back towards the centre of the spine.
    # Red bridge over the intake. Its leading edge rolls back into the head.
    d.polygon([(1112,0),(1118,46),(1138,68),(1171,84),(1219,102),
               (1255,121),(1384,84),(1535,81),(1637,0)],fill=RED)
    ridge=[(1400,50),(1454,90),(1579,125),(1726,154),(1878,188),(1995,225),(2056,235),(2195,181)]
    d.polygon([(1400,0),*ridge,(2195,0)],fill=NAVY)
    d.line(ridge,fill=YELLOW,width=15,joint='curve')
    # A red 1 follows the tapered dorsal surface on either side.
    d.polygon([(2929,448),(3029,415),(3111,432),(3084,562),(2998,542),(3012,474),(2958,483)],fill='#ff251f')
    # The graphic continues through both cooling shoulders.
    if right:engine=ImageOps.mirror(engine)
    def at(x):return 4096-x if right else x
    # Letter baseline follows the shoulder crease and lifts towards Honda.
    script=brand('type',835,185)
    rise=67
    slope=rise/script.width*(1 if not right else -1)
    script=script.transform((script.width,script.height+rise),Image.Transform.AFFINE,
                            (1,0,0,slope,1,-rise if not right else 0),Image.Resampling.BICUBIC)
    paste(engine,script,at(2016),656)
    label(engine,'HONDA',at(2845),663,414,62,SNOW,'Times New Roman Bold',3)

    label(engine,'E',at(1006),601,46,48,RED)
    ImageDraw.Draw(engine).ellipse((at(1006)-36,565,at(1006)+36,637),outline=SNOW,width=3)
    pod=field(4096,1024)
    d=ImageDraw.Draw(pod)
    # Fine scarlet pinstripe at the top of the downwash surface, rising
    # towards the charging bull on the engine shoulder.
    d.polygon([(285,170),(316,153),(448,148),(846,146),(1292,138),(1830,132),(2219,127),
               (2291,109),(2335,71),(2301,134),(2237,142),(1825,146),(1290,150),
               (843,160),(453,162),(315,176),(285,190)],fill='#f21d1a')
    if right:pod=ImageOps.mirror(pod)
    paste(pod,outlined(oracle(1860,182),4),at(1592),457)
    label(pod,'SIEMENS',at(1755),626,296,39,SNOW,'Arial Bold',5)
    # Honda Formula Dream Project • linked H/F/D monogram.
    hfd=Image.new('RGBA',(600,218));pen=ImageDraw.Draw(hfd)
    pen.rounded_rectangle((138,5,584,208),radius=62,fill=SNOW)
    pen.rounded_rectangle((107,56,511,163),radius=27,fill=(0,0,0,0))
    pen.rectangle((108,136,354,218),fill=(0,0,0,0))
    for x in (8,162):pen.rectangle((x,5,x+55,209),fill=SNOW)
    pen.rectangle((24,87,430,131),fill=SNOW)
    paste(pod,hfd.resize((133,45),LZ),at(2170),626)
    for j,word in enumerate(['Honda','FORMULA','DREAM','PROJECT']):
        width=[55,79,61,72][j]
        label(pod,word,at(2170)+77+width/2,604+j*14,width,11)
    # Only the lower lip transitions to exposed composite.
    for j in range(621,1024):
        t=ease((j-621)/76)
        row=np.array(pod.crop((0,j,4096,j+1)),dtype='f')
        q=np.arange(4096,dtype='f')
        a=(q if not right else (4095-q))
        warp=(a+j)/10.6;weft=(j-a)/10.6
        over=((np.floor(warp)+np.floor(weft))%4)<2
        twill=np.maximum(0,np.sin(PI*(np.where(over,warp,weft)%1)))
        f=14+(6+8*over)*twill**.5+1.7*np.cos(a*2.4+j*1.7)
        row=mix(row,np.stack([f,f+3,f+8],axis=-1),t*(1-ease((np.max(row,axis=2)[:,:,None]-110)/120)))
        pod.paste(raster(row),(0,j))
    result=field(4096,2048);result.paste(engine);result.paste(pod,(0,1024))
    finish(result,'Body_R' if right else 'Body_L')
def sponsors():
    # Readable sponsor train on the upper crash structure.
    im=Image.new('RGBA',(900,1660))
    d=ImageDraw.Draw(im)
    label(im,'VISA',450,114,680,189,SNOW,'Arial Black',-14,.266)
    d.arc((105,246,797,461),201,521,fill=SNOW,width=33)
    d.rectangle((67,258,631,409),fill=(0,0,0,0))
    label(im,'CDW',387,337,533,142,SNOW,'Arial Black',-5,.33)
    label(im,'zoom',450,577,714,145,SNOW,'Arial Bold',-9)
    d.polygon([(83,919),(231,699),(262,699),(361,842),(324,842),(255,779),(166,919)],SNOW)
    d.polygon([(240,804),(376,906),(313,914)],SNOW)
    label(im,'ARCTIC',591,757,394,87,SNOW,'Arial Black',4)
    label(im,'WOLF',557,868,336,84,SNOW,'Arial Bold',1)
    paste(im,pirelli(709,166),450,1060)
    label(im,'infinitum',450,1273,695,135,SNOW,'Arial Black',-4,.065)
    label(im,'Mobil',351,1485,530,163,SNOW,'Arial Bold')
    d.rectangle((641,1397,811,1574),outline=SNOW,width=11)
    label(im,'1',722,1484,86,139,SNOW,'Arial Black')
    return im.resize((982,1348),LZ)
def nose():
    # U is longitudinal. V is continuous around the crown so the bull wraps
    # between the upper face and the two vertical cheeks without mirroring text.
    im=field(6144,3072)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((-680,67,1646,3004),729,fill=YELLOW)
    d.rectangle((0,0,769,3072),fill=YELLOW)
    for s in [-1,1]:
        # The back of the bull wraps onto the upper shoulder while the
        # tail stays on the side, clear of the Mobil 1 badge on the crown.
        figure=brand('bull',1202,860)
        b=figure.transform((1202,1096),Image.Transform.AFFINE,
              (1,0,0,-.182,1,-8.6),Image.Resampling.BICUBIC)
        paste(im,b if s==1 else ImageOps.flip(b),1688,1536+s*795)
        v=1536+s*661
        # Single scarlet chevron below BYBIT, with a break under the word.
        for a,end in ((3410,4540),(5764,6133)):
            d.polygon([(a+40,v+s*92),(end,v+s*92),(end-45,v+s*157),(a,v+s*157)],'#ee1114')
        logo=outlined(bybit(1136,277),11)
        paste(im,logo if s>0 else logo.rotate(180),5198,v-11*s)
        # Overlapping FIA emblems on the lower side of the nose.
        v+=s*282
        for dx in (-48,47):
            d.ellipse((2520,v-69+dx,2659,v+69+dx),outline=SNOW,width=7)
        for j in range(3):
            d.ellipse((2531,v-90+j*12,2648,v-4-j*12),outline=SNOW,width=3)
        logo=letters('FIA',102,59,SNOW,'Arial Black',0,.12)
        paste(im,logo if s>0 else logo.rotate(180),2587,v+s*43)
    def top(obj,x,off=0,reverse=False):paste(im,obj.transpose(Image.Transpose.ROTATE_90 if reverse else Image.Transpose.ROTATE_270),x,1536+off)
    # Honda Racing lockup and the small oval team seal on the tip.
    top(letters('HRC',547,59,'#152348','Arial Black',-18,.33),500)
    top(letters('Honda RACING',531,19,'#384367','Arial Bold',6,.22),446)
    seal=Image.new('RGBA',(418,214))
    ImageDraw.Draw(seal).ellipse((4,3,414,212),fill='#172952',outline='#b4a88c',width=8)
    paste(seal,brand('pair',173,52),210,65)
    label(seal,'Red Bull',208,116,244,40,'#f73325','Arial Bold',1)
    label(seal,'R A C I N G',209,159,175,20,'#e9eef2')
    top(seal.resize((424,94),LZ),287)
    top(sponsors(),2667)
    # Locator ring for the nose release.
    for s in [-1,1]:
        v=1536+s*628
        d.ellipse((2485,v-27,2541,v+27),outline='#fe4225',width=7)
    top(number(438,472),3657)
    top(outlined(heuer(621,379),6),4786)
    top(oracle(799,101),5093)
    top(brand('pair',677,234),5497,reverse=True)
    top(brand('type',608,139),5755,reverse=True)
    for s in (-1,1):top(castore(114,71),5770,s*388,True)
    top(letters('N',68,68,SNOW,'Arial Bold',0,.21),5595,-455)
    d.ellipse((5538,1023,5652,1139),outline='#ff5361',width=6)
    finish(im,'Nose')
def atlas():
    tiles={}
    def tile(key,img):tiles[key]=img.convert('RGB')
    def sponsor(key,stamp,w,h,bg=NAVY):
        im=laminate.fabric(w,h,.53) if key in ('DRS','Chase') else field(w,h,bg)
        paste(im,stamp,w/2,h/2);tile(key,im)
    # BYBIT is split between the fixed rear mainplane and the moving flap.
    # The aft face of the flap retains its separate ORACLE wordmark.
    rear=laminate.fabric(1980,772,.53)
    paste(rear,bybit(1768,702),990,397)
    tile('DRS',rear.crop((58,0,1922,359)))
    tile('RearBase',rear.crop((0,359,1980,772)))
    sponsor('Chase',oracle(1820,207),1952,352,BLACK)
    back=laminate.fabric(864,806,.53)
    d=ImageDraw.Draw(back)
    d.polygon([(52,77),(416,78),(438,354),(518,741),(232,468)],'#102044')
    d.polygon([(435,80),(834,87),(613,521),(522,751),(459,313)],'#90121b')
    d.line([(421,106),(442,371),(525,718)],fill='#65b3ce',width=13)
    paste(back,letters('Hard Rock',283,85,SNOW,'Brush Script').rotate(70,expand=True),293,273)
    paste(back,laminate.claro(letters).resize((274,126),LZ).rotate(64,expand=True),616,281)
    tile('BackInner',back)
    # The inner and outer faces of the front endplates have separate artwork.
    for right in (0,1):
        k='R' if right else 'L'
        im=laminate.fabric(1050,850,.53)
        x=346 if right else 704
        paste(im,laminate.mobil(letters).resize((703,171),LZ),x,220)
        paste(im,laminate.pegasus(right).resize((265,151),LZ),184 if right else 866,681)
        tile('FrontMobil'+k,im)
        im=laminate.fabric(1060,887,.53)
        # Dark composite registration panel at the forward edge.
        x0=734 if right else 218
        d=ImageDraw.Draw(im)
        d.rectangle((x0,129,x0+108,262),fill='#25252b',outline='#373739',width=3)
        x=478 if right else 582
        label(im,'M',x-237,208,169,166)
        label(im,'o',x-95,226,111,126,RED,'Arial Bold',0,0,BLACK,15)
        label(im,'bil',x+49,208,161,165)
        d.rectangle((x+145,115,x+327,301),outline=SNOW,width=11)
        label(im,'1',x+235,205,87,137,SNOW,'Arial Black')
        playerX=530
        label(im,'Player',playerX,522,434,117,SNOW,'Times New Roman Bold',-6,0,BLACK,6)
        for j in range(5):
            y=482+j*15
            d.polygon([(playerX+220,y),(playerX+408,y+3),(playerX+408,y+5),(playerX+220,y+9)],SNOW)
        for dx in (-38,38):
            d.rounded_rectangle((playerX+dx-32,592,playerX+dx+32,692),28,fill=BLACK,outline=SNOW,width=3)
            d.rounded_rectangle((playerX+dx-26,598,playerX+dx+26,686),22,outline=SNOW,width=12)
        d.ellipse((playerX-5,679,playerX+5,689),fill=SNOW)
        d.line((playerX-168,642,playerX-83,642),fill=SNOW,width=6)
        d.line((playerX+83,642,playerX+168,642),fill=SNOW,width=6)
        tile('Mobil'+k,im)
        im=field(1112,263)
        label(im,'PEPE JEANS',550,161,456,46,SNOW,'Arial Black',4)
        tile('Lip'+k,im.rotate(180))
    im=laminate.fabric(1050,850,.53)
    paste(im,laminate.claro(letters).resize((721,290),LZ),560,281)
    tile('Claro',im)
    # Map the whole inner wheel deflector, right through the turn under
    # the eyebrow. Keep the artwork centred on its original physical patch.
    im=Image.new('RGBA',(720,354))
    d=ImageDraw.Draw(im);d.ellipse((211,11,516,332),outline=SNOW,width=13)
    d.rectangle((188,112,537,234),fill=BLACK)
    label(im,'Hard Rock',359,172,594,155,SNOW,'Brush Script',0,.05)
    label(im,'CAFE',365,264,91,28)
    shield=laminate.fabric(1260,757,485/1260)
    paste(shield,im.resize((522,270),LZ),630,337)
    tile('Rock',shield)
    sponsor('Mirror',rauch(339,141),500,180)
    # The curved outer fence has a dedicated stencil on each side.
    # Print into the skin so that raised geometry cannot clip the ends.
    for right in (False,True):
        unit=1936/1.117
        fence=laminate.fabric(1936,524,1000/unit)
        for shape,z0,z1,y0,y1 in [(rauch,-1.156,-.861,.108,.221),(castore,-.815,-.708,.113,.183)]:
            c=(1.192+.5*(z0+z1))*unit
            paste(fence,shape(round((z1-z0)*unit),round((y1-y0)*unit)),1936-c if right else c,
                  524-(.5*(y0+y1)-.033)*unit)
        tile('FloorFence'+('R' if right else 'L'),fence)
    sponsor('Social',letters('@REDBULLRACING',480,55,SNOW,'Arial Bold'),569,85)
    sponsor('TAG',heuer(122,114),182,132)
    # Outboard bracket labels and technical identifiers.
    sponsor('Serial',letters('RB20',246,63,SNOW,'Arial Black',-3,.1),309,88)
    sponsor('Safety',letters('RB20   •   01    2024',389,44,SNOW,'Arial Bold',15),421,74)
    im=field(304,98,BLACK)
    draw=ImageDraw.Draw(im)
    for x in range(11,293,6):
        draw.rectangle((x,7,x+int((x*13)%4),57),fill=SNOW)
    label(im,'RB20-2024-01',152,74,216,18)
    tile('Barcode',im)
    # Small emblems inside the cockpit, between the mirror stays.
    im=field(310,348)
    d=ImageDraw.Draw(im)
    d.polygon([(132,21),(132,198),(52,110)],SNOW)
    d.polygon([(179,21),(179,198),(257,110)],SNOW)
    label(im,'inter.mx',155,243,241,51,SNOW,'Arial Bold',-8)
    foot=field(562,628)
    paste(foot,im,281,293)
    tile('Inter',foot)
    sponsor('Sill',laminate.mobil(letters).resize((296,80),LZ),376,116)
    sponsor('HaloWord',letters('Red Bull',302,53,SNOW,'Arial Bold',1),357,82)
    sponsor('PitTag',heuer(156,127),212,159)
    sponsor('ROKT',letters('ROKT',395,86,SNOW,'Arial Black',-6),512,174)
    sponsor('Visor',oracle(551,81),768,188,BLACK)
    sponsor('Plaque',brand('pair',160,65),384,96,BLACK)
    im=field(446,163)
    label(im,'Sui',284,82,218,106,SNOW,'Arial')
    pt=[(93,15),(56,70),(53,98),(65,124),(87,135),(115,131),(135,111),(138,88),(127,63),(93,15)]
    d=ImageDraw.Draw(im);d.line(pt,SNOW,8,joint='curve');d.line([(69,54),(76,74),(104,91),(118,118)],SNOW,7)
    tile('Sui',im)
    im=field(800,800,BLACK)
    d=ImageDraw.Draw(im)
    for i,c in [(10,'#16161b'),(27,'#101014'),(40,'#1a1a1c'),(69,'#161619'),(95,'#242427'),(252,'#1a1a1b'),(278,'#111112')]:
        d.ellipse((i,i,800-i,800-i),fill=c)
    for i in range(3):
        a=i*PI*2/3+.14
        x=400+243*cos(a);y=400+243*sin(a)
        d.ellipse((x-27,y-27,x+27,y+27),fill='#222832')
        d.ellipse((x-23,y-23,x+23,y+23),fill='#080a10')
        d.arc((x-22,y-22,x+22,y+22),26,124,fill='#444650',width=3)
    for i in range(6):
        a=i*PI/3
        x=400+286*cos(a);y=400+286*sin(a)
        d.ellipse((x-5,y-5,x+5,y+5),fill='#424352')
    label(im,'BBS',400,164,109,37,'#666b72','Arial Black',-10,.23)
    tile('Cover',im)
    im=field(512,264,'#09101a')
    d=ImageDraw.Draw(im)
    d.rectangle((6,2,506,47),fill='#0d373d')
    label(im,'MODE    1      0    KM/H       4000',255,25,468,24,SNOW,'Arial Bold',5)
    label(im,'1',256,151,86,174,SNOW,'Arial Black')
    for j,(l,right) in enumerate([('BB  55.8','PIT  OFF'),('LAP   1','DRS  –'),('SOC 100','ENG  1')]):
        label(im,l,91,85+j*60,126,31,AQUA)
        label(im,right,418,85+j*60,134,31,'#f4c944')
    tile('LCD',im)
    for i,txt in enumerate(['PL','N','+1','-1','PC','OT','DRS','BB','TALK','OK','X','M']):
        im=field(96,96,['#1261cc','#dd1023','#f7b409','#0a985e','#46454b','#e95014'][i%6])
        label(im,txt,48,48,min(76,36*len(txt)),35,SNOW,'Arial Bold')
        tile('Key'+str(i),im)
    for col,tag in [(AQUA,'Mode'),('#dd175e','Menu'),('#f9b706','SOC')]:
        im=field(298,298,'#151921')
        d=ImageDraw.Draw(im)
        for j in range(12):
            a=j*PI/6
            d.arc((10,10,288,288),j*30-104,j*30-77,fill=col if j%4 else SNOW,width=9)
            label(im,str(j+1),149+110*sin(a),149-110*cos(a),16 if j<9 else 31,24)
        label(im,tag.upper(),149,149,129,35,col)
        tile(tag,im)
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
    laminate.front_sheet(globals(),table)
    (OUT/'layout.json').write_text(json.dumps(table,indent=2))
    finish(sheet,'Markings')
if __name__=='__main__':
    import rubber,driver_paint,glove_paint
    for right in (False,True):flanks(right)
    nose();atlas()
    rubber.paintSurfaces(globals())
    normal=rubber.normal
    glove_paint.gloveAtlas(globals(),('#202847','#101225','#f81028','#242837','#fff6ed','#f5b82e'))
    driver_paint.driverAtlas(globals())
