"""Paint master for the W11. Coordinates on side panels and nose are in metres.
Python 3, Pillow, NumPy. All patterns and lettering are drawn here at build time.
"""
import json, math, os
from pathlib import Path
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter, ImageColor

OUT = Path(__file__).resolve().parents[1] / 'textures'
OUT.mkdir(exist_ok=True)
FONTS = Path(os.getenv('W11_FONTS','/System/Library/Fonts/Supplemental'))
INK='#0b1017'
CFRP='#151821'
SNOW='#fbfcff'
SILVER='#c9d0d5'
AQUA='#00d4c7'
RED='#89062e'
WINE='#690023'
PI=math.pi
sin,cos=math.sin,math.cos
rng=np.random.default_rng(44)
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
def badge(d,x,y,r,c=SNOW,ring=False,shade=None):
    if ring:
        for t,col in [(1.0,INK),(.977,SNOW),(.944,'#747d8a'),(.918,'#222730')]:
            d.ellipse((x-r*t,y-r*t,x+r*t,y+r*t),outline=col,width=max(1,round(r*.033)))
        r*=.955
    def xy(a,t):return x+r*t*sin(a),y-r*t*cos(a)
    for a in [0,PI*2/3,PI*4/3]:
        tip=xy(a,1); l=xy(a-PI/3,.155); b=xy(a+PI/3,.155)
        d.polygon([tip,l,(x,y),b],fill=c)
        if shade:
            d.polygon([tip,l,(x,y)],fill=shade)
            d.line([l,tip,b],fill=INK,width=max(1,int(r*.022)))
def drop(size,inner=AQUA,bg=SNOW):
    im=Image.new('RGBA',(880,1000))
    d=ImageDraw.Draw(im)
    # Concentric droplet, hollow upper triangle and detached inner disc.
    d.ellipse((12,258,744,990),fill=bg)
    d.polygon([(62,440),(317,4),(870,4),(654,382),(716,489)],fill=bg)
    d.ellipse((47,293,709,955),fill=inner)
    d.polygon([(92,457),(336,39),(808,39),(615,381),(676,475)],fill=inner)
    d.polygon([(421,123),(660,123),(541,332)],fill=bg)
    d.ellipse((135,381,621,867),fill=bg)
    d.polygon([(167,504),(376,143),(589,504)],fill=bg)
    d.ellipse((214,460,542,788),fill=inner)
    return im.resize(size,Image.Resampling.LANCZOS)
def number(w,h,fg=SNOW,outer=INK,stroke='#cbd5d7'):
    im=Image.new('RGBA',(1060,630))
    d=ImageDraw.Draw(im)
    for dx in [20,527]:
        pts=[(298,22),(457,22),(401,372),(480,372),(461,479),(384,479),(361,608),(233,608),(257,479),(0,479),(18,374)]
        poly=[(x+dx,y) for x,y in pts]
        for col,r in [(outer,21),(stroke,13),(fg,4)]:
            d.line(poly+[poly[0]],fill=col,width=r,joint='curve')
        d.polygon(poly,fill=fg)
        hole=[(dx+147,372),(dx+303,181),(dx+272,372)]
        d.polygon(hole,fill=(0,0,0,0))
        d.line(hole+[hole[0]],fill=stroke,width=10)
        d.line(hole+[hole[0]],fill=outer,width=4)
    return im.resize((int(w),int(h)),Image.Resampling.LANCZOS)
def amg(w,h):
    im=Image.new('RGBA',(1200,220))
    d=ImageDraw.Draw(im)
    x=0
    for l in (106,77,54,36,20):
        d.polygon([(x,216),(x+112,4),(x+112+l,4),(x+l,216)],fill=INK);x+=l+24
    label(im,'AMG',822,111,750,210,INK,'Arial Bold',-6,0,edge=5)
    return im.resize((int(w),int(h)),Image.Resampling.LANCZOS)
def amd(w,h):
    im=Image.new('RGBA',(1000,246))
    label(im,'AMD',358,122,704,223,INK,'Arial Bold',-6,edge=6)
    d=ImageDraw.Draw(im)
    d.polygon([(752,3),(994,3),(994,240),(921,173),(921,73),(820,73)],fill=INK)
    d.polygon([(760,160),(827,94),(827,166),(898,166),(835,231),(760,231)],fill=INK)
    return im.resize((int(w),int(h)),Image.Resampling.LANCZOS)
def pirelli(w,h,fg=SNOW):
    im=Image.new('RGBA',(1300,350))
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((4,8,1295,120),52,fill=fg)
    d.rectangle((4,9,127,346),fill=fg)
    d.rounded_rectangle((121,51,1170,74),11,fill=(0,0,0,0))
    label(im,'IRELLI',740,250,1080,190,fg,'Arial Black',14)
    return im.resize((int(w),int(h)),Image.Resampling.LANCZOS)
def syntium(w,h):
    im=Image.new('RGBA',(1000,360))
    label(im,'PETRONAS',500,67,953,123,INK,'Arial Black',3)
    label(im,'SYNTIUM',500,259,998,202,INK,'Impact',11,.32)
    return im.resize((int(w),int(h)),Image.Resampling.LANCZOS)
def paint_side(right):
    # View from the left. The badges are painted individually for the right side.
    w,h=4096,1024
    k=w/4.4
    X=lambda z:(z+2.45)*k
    Y=lambda y:h-y*k
    z=np.arange(w,dtype=np.float32)[None,:]/k-2.45
    y=(h-np.arange(h,dtype=np.float32)[:,None])/k
    # High silver shoulders, charcoal gradient below the constellation.
    f=ease((z-.22+.21*(.56-y)+.048*np.sin(y*12))/1.13)
    a=mix(rgb('#d3dade'),rgb('#1b1c23'),f[:,:,None])
    a+=((ease((y-.33)/.4)-.5)*9)[:,:,None]
    # Curved belt of visible composite under the turquoise pinstripe.
    stripe=.469-.312*ease((z+1.42)/1.39)+.086*ease((z-.045)/1.23)-.079*ease((-z-1.44)/.58)
    stripe+=.018*np.exp(-((z-.89)/.48)**2)
    t=.029*(.86+.73*np.exp(-((z+.71)/.5)**2))*(1-ease((z-.2)/.52))
    gap=y-stripe
    weave=3*np.cos((y+z*1.2)*705)+1.7*np.cos((z-y)*735)
    a=mix(a,rgb('#11141a')+weave[:,:,None],(ease((.045-gap)/.011)*ease((z+2.17)/.153))[:,:,None])
    a=mix(a,rgb(AQUA),(ease((t*.5-np.abs(gap))/.0016)*ease((z+2.01)/.36))[:,:,None])
    im=raster(a)
    composite=ease((.044-gap)/.008)*ease((z+2.17)/.153)
    layer=Image.new('RGBA',im.size)
    d=ImageDraw.Draw(layer)
    for row in range(14):
        y=.264+row*.0515
        for j in range(27):
            z=-.57+j*.103+(row%2)*.0515
            if z<-.55 or y<.216+.079*ease((z-.28)/.54):continue
            rad=.029*(.65+.44*ease((z+.55)/1.1))
            lum=32+216*ease((z+.18)/.94)
            alpha=int((65+159*ease((z+.12)/.9))*ease((z+.57)/.45))
            color=(int(lum),int(lum+2),int(lum+5),alpha)
            if row==5 and j==14:color=(221,7,45,255)
            badge(d,X(z),Y(y),k*rad,color)
    im.paste(layer,(0,0),layer)
    d=ImageDraw.Draw(im)
    # Panel seam, flush fasteners, scrutineering labels.
    for z0,y0,z1,y1 in [(-1.79,.25,-1.76,.71),(-1.006,.27,-1.006,.619),(-.31,.145,-.22,.35),(.04,.595,.43,.785),(.25,.276,.66,.43),(.66,.43,.84,.565)]:
        d.line((X(z0),Y(y0),X(z1),Y(y1)),fill='#646871',width=1)
        for i in (0,.27,.73,1):
            x=X(mix(z0,z1,i));y=Y(mix(y0,y1,i))
            d.ellipse((x-2,y-2,x+2,y+2),fill='#53565b',outline='#bfc2c5')
    if right:
        im=ImageOps.mirror(im)
        X=lambda z:w-(z+2.45)*k
    label(im,'PETRONAS',X(-.152),Y(.35),.656*k,.081*k,INK,'Arial Black',2)
    paste(im,amg(.217*k,.038*k),X(-1.139),Y(.552))
    paste(im,number(.354*k,.223*k,fg='#f3f5f7',outer='#24262a',stroke='#a6a8aa'),X(1.204),Y(.619))
    label(im,'PETRONAS',X(.942),Y(.362),.19*k,.029*k,SNOW,'Arial Black',2)
    label(im,'PRIMAX',X(.942),Y(.32),.19*k,.033*k,SNOW,'Arial Black',-4,.28)
    d=ImageDraw.Draw(im)
    for z,y in [(.011,.668)]:
        x=X(z);y=Y(y);r=.022*k
        d.ellipse((x-r,y-r,x+r,y+r),outline='#ae0b26',width=2)
        label(im,'E',x,y,k*.021,k*.028,'#b10526')
    tag='Body_R' if right else 'Body_L'
    save(im,tag)
    # glTF-compatible packed metallic/roughness. The printed markings are
    # dielectric; the silver particles and the exposed carbon remain distinct.
    if right:composite=np.fliplr(composite)
    ink=np.array(im)
    decal=(ink[:,:,1]>222)|(ink[:,:,0]<9)|((ink[:,:,1].astype(int)-ink[:,:,0])>80)
    decal|=(ink[:,:,0]<22)&(composite<.5)
    rough=np.where(decal,84,67+composite*22)
    metal=np.where(decal,24,165-95*composite)
    save(raster(np.stack([np.full_like(metal,255),rough,metal],axis=2)),tag+'_MR')
def nose():
    # .75 m across and 3.0 m along the chassis. z = -3.15 at image bottom.
    w,h=2048,8192
    k=w/.75
    im=Image.new('RGB',(w,h),'#d3dade')
    d=ImageDraw.Draw(im)
    y=lambda z:(-.15-z)*k
    x=w/2
    badge(d,x,y(-2.872),k*.079,'#ffffff',True,'#8894a5')
    paste(im,pirelli(k*.161,k*.041,INK),x,y(-2.716))
    for i,col in enumerate(('#132e64','#fcfdff','#132e64')):
        t=y(-2.563)+(i-1)*.039*k
        d.rectangle((x-k*.079,t-.0197*k,x+k*.079,t+.0197*k),fill=col)
        if i==1:d.rectangle((x,t-.0197*k,x+.075*k,t+.0197*k),fill='#d6002c')
    label(im,'T O M M Y',x,y(-2.563)-.039*k,.136*k,.022*k,SNOW)
    label(im,'H I L F I G E R',x,y(-2.563)+.039*k,.136*k,.022*k,SNOW)
    paste(im,drop((int(k*.17),int(k*.196))),x,y(-2.337))
    paste(im,number(k*.234,k*.145,INK,SNOW,SILVER),x,y(-1.782))
    paste(im,syntium(k*.307,k*.118),x,y(-1.284))
    for z,wid in [(-2.69,.101),(-1.66,.179),(-1.449,.195),(-1.17,.201)]:
        d.line((x-k*wid,y(z),x+k*wid,y(z)),fill='#898f98',width=2)
        for s in (-1,1):
            u=x+s*k*(wid-.022);v=y(z)+12
            d.ellipse((u-4,v-4,u+4,v+4),fill='#676d78',outline='#353644')
    u=x+.056*k;v=y(-1.154)
    d.ellipse((u-.023*k,v-.023*k,u+.023*k,v+.023*k),outline='#a50125',width=4)
    label(im,'E',u,v,k*.023,k*.03,'#b10526')
    save(im,'Nose')
    a=np.array(im.resize((1024,4096),Image.Resampling.LANCZOS))
    paint=np.max(abs(a.astype('int16')-np.array([211,218,222],dtype='int16')),axis=2)>11
    metal=np.where(paint,24,165)
    rough=np.where(paint,85,68)
    save(raster(np.stack([np.full_like(metal,255),rough,metal],axis=2)),'Nose_MR')
def atlas():
    sheet=Image.new('RGB',(4096,4096),INK)
    table={}
    x=y=r=0
    def tile(name,im):
        nonlocal x,y,r
        w,h=im.size
        if x+w+24>4096:x=0;y+=r;r=0
        assert y+h+24<=4096,(name,y+h)
        # Extruded border keeps lower mip levels free of adjacent lettering.
        sheet.paste(Image.fromarray(np.pad(np.asarray(im),((12,12),(12,12),(0,0)),mode='edge')),(x,y))
        table[name]=[x+12,y+12,w,h]
        x+=w+24;r=max(r,h+24)
    def field(w,h,c):return Image.new('RGB',(w,h),c)
    def weave(w,h,c=20):
        v,u=np.indices((h,w))
        l=(c+3*np.sin((u+v)*.7)+2*np.cos((u-v)*.43)).astype('uint8')
        return Image.fromarray(np.stack([l,l+4,l+10],axis=-1))
    for tag,color in [('DRS',AQUA),('Chase',INK)]:
        im=field(1920,288,color)
        label(im,'PETRONAS',960,144,1782,196,SNOW,'Arial Black',5)
        tile(tag,im)
    for side in ('L','R'):
        im=weave(1090,606)
        d=ImageDraw.Draw(im)
        # Endplate on the front wing, viewed from outside.
        label(im,'IWC',530,226,370,156,SNOW,'Times New Roman',7)
        label(im,'SCHAFFHAUSEN',530,388,570,60,SNOW,'Arial Bold',23)
        tile('IWC'+side,im)
        im=weave(1420,696,29)
        d=ImageDraw.Draw(im)
        pts=[(15,229),(316,0),(907,0),(1394,425),(1394,603),(14,624)]
        if side=='R':pts=[(1420-x,y) for x,y in pts]
        d.polygon(pts,fill='#242732')
        label(im,'EPSON',648,268,796,178,SNOW,'Arial Bold',0,edge=5)
        label(im,'CROWDSTRIKE',623 if side=='L' else 797,508,979,109,SNOW,'Arial Black',-7,slant=.04)
        tile('Epson'+side,im)
        im=weave(1180,268)
        d=ImageDraw.Draw(im)
        sign=1 if side=='L' else -1
        def px(z):return z if sign==1 else 1180-z
        d.polygon([(px(i),j) for i,j in [(0,0),(1179,0),(1179,268),(147,268),(0,220)]],fill=RED)
        label(im,'INEOS',600,137,833,182,SNOW,'Times New Roman',8)
        tile('Inner'+side,im)
    for side in ('L','R'):
        im=field(1320,384,RED)
        d=ImageDraw.Draw(im)
        def p(u):return u if side=='L' else 1320-u
        d.polygon([(p(x),y) for x,y in [(665,0),(1320,0),(1320,384),(1025,384)]],fill='#171721')
        d.polygon([(p(x),y) for x,y in [(510,0),(831,0),(1065,384),(911,384)]],fill='#530d26')
        cx=844 if side=='L' else 476
        label(im,'INEOS',cx,191,749,202,SNOW,'Times New Roman',6)
        q=cx+161
        d.ellipse((q-70,114,q+68,278),outline=SNOW,width=4)
        for a in range(-52,53,13):
            d.arc((q-70,143+a*.57,q+68,234+a*.57),22,157,fill=SNOW,width=3)
        tile('Air'+side,im)
        im=weave(404,884)
        d=ImageDraw.Draw(im)
        d.polygon([(x if side=='L' else 404-x,y) for x,y in [(0,545),(404,723),(404,813),(0,652)]],fill=AQUA)
        paste(im,drop((324,445)),201,314)
        tile('Blade'+side,im)
    # The two lines are printed on separate leaves. Leave enough space
    # forward of the type for the overlap under the preceding flap.
    im=field(1024,200,'#d3dade')
    label(im,'PETRONAS',512,70,579,76,INK,'Arial Black',3)
    tile('WingPetronas',im)
    im=field(1024,200,'#d3dade')
    label(im,'SYNTIUM',512,72,611,88,INK,'Impact',11,.32)
    tile('WingSyntium',im)
    im=field(520,180,'#d3dade')
    paste(im,amd(385,96),262,92)
    tile('AMD',im)
    im=weave(1072,180)
    label(im,'EQ',131,98,172,102,'#00abc5','Arial',6,.18)
    label(im,'PERFORMANCE',644,94,771,87,'#e8f8ff','Arial Bold',9,.14)
    tile('EQ',im)
    im=weave(606,463)
    d=ImageDraw.Draw(im)
    for j in range(6):
        off=j*33
        d.polygon([(63+off,398-off*.2),(132+off,205+off*.12),(535,17+off*.67),(357,161+off*.83),(173+off*.7,290+off*.12)],fill=SNOW)
        d.line([(82+off,373-off*.2),(150+off,208+off*.09),(535,13+off*.67)],fill=INK,width=8)
    d.polygon([(145,319),(51,356),(0,354),(47,317),(151,299)],fill=SNOW)
    tile('Falcon',im)
    im=field(356,300,'#d3dade')
    badge(ImageDraw.Draw(im),178,150,134,SNOW,True,'#697786')
    tile('Star',im)
    im=field(512,180,AQUA)
    label(im,'PETRONAS',256,90,451,80,SNOW,'Arial Black')
    tile('Mirror',im)
    im=field(640,170,INK)
    label(im,'P ZERO',319,83,535,100,SNOW,'Arial Black',24,.21)
    tile('Pzero',im)
    im=field(768,188,'#171920')
    label(im,'AMG',213,94,284,96,SNOW,'Arial Bold',0,.18)
    label(im,'PETRONAS',548,95,339,61,AQUA,'Arial Black')
    tile('Visor',im)
    im=field(384,96,'#152031')
    label(im,'W11  •  44',192,48,263,53,SNOW,'Arial Bold',10)
    tile('Plaque',im)
    im=weave(480,120)
    label(im,'F1 W11',240,60,336,74,SNOW,'Arial Black',13,.21)
    tile('Code',im)
    im=field(240,120,'#171b1f')
    for i in range(28):
        u=12+float(rng.random())*213
        ImageDraw.Draw(im).line((u,16,u,72),fill='#dae0e6',width=int(rng.integers(1,7)))
    label(im,'A 11  044  20',120,93,189,22)
    tile('Serial',im)
    im=field(128,128,INK)
    d=ImageDraw.Draw(im)
    d.polygon([(64,6),(123,112),(5,112)],fill='#fac716')
    d.polygon([(68,26),(41,78),(64,73),(58,99),(89,54),(64,57)],fill=INK)
    tile('HV',im)
    im=field(512,264,'#09101a')
    d=ImageDraw.Draw(im)
    d.rectangle((6,2,506,47),fill='#0d373d')
    label(im,'STRAT   7      0    KM/H       3800',255,25,468,24,SNOW,'Arial Bold',5)
    label(im,'1',256,151,86,174,SNOW,'Arial Black')
    for j,(l,right) in enumerate([('BB  55.8','PIT  OFF'),('LAP   1','DRS  –'),('SOC 100','ENG  1')]):
        label(im,l,91,85+j*60,126,31,AQUA)
        label(im,right,418,85+j*60,134,31,'#f4c944')
    tile('LCD',im)
    for i,txt in enumerate(['PL','N','+1','-1','PC','OT','DRS','BB','TALK','OK','X','M']):
        im=field(96,96,['#1261cc','#dd1023','#f7b409','#0a985e','#46454b','#e95014'][i%6])
        label(im,txt,48,48,min(76,36*len(txt)),35,SNOW,'Arial Bold')
        tile('Key'+str(i),im)
    for col,tag in [(AQUA,'Strat'),('#dd175e','Menu'),('#f9b706','Hpp')]:
        im=field(298,298,'#151921')
        d=ImageDraw.Draw(im)
        for j in range(12):
            a=j*PI/6
            d.arc((10,10,288,288),j*30-104,j*30-77,fill=col if j%4 else SNOW,width=9)
            label(im,str(j+1),149+110*sin(a),149-110*cos(a),16 if j<9 else 31,24)
        label(im,tag.upper(),149,149,129,35,col)
        tile(tag,im)
    (OUT/'layout.json').write_text(json.dumps(table,indent=2))
    save(sheet,'Markings')
    a=np.array(sheet.resize((2048,2048),Image.Resampling.LANCZOS))
    neutral=np.max(a,axis=2)-np.min(a,axis=2)<28
    metal=np.where(neutral&(a[:,:,1]>170)&(a[:,:,1]<232),160,np.where(neutral&(a[:,:,1]<65),69,22))
    rough=np.where(neutral&(a[:,:,1]<65),92,np.where(metal>140,68,80))
    save(raster(np.stack([np.full_like(metal,255),rough,metal],axis=2)),'Markings_MR')

def normal(height,gain):
    x=(np.roll(height,1,1)-np.roll(height,-1,1))*gain
    y=(np.roll(height,-1,0)-np.roll(height,1,0))*gain
    n=np.sqrt(1+x*x+y*y)
    return raster(np.stack([127.5*(1+x/n),127.5*(1+y/n),127.5*(1+1/n)],axis=-1))
def maps():
    n=512
    v,u=np.indices((n,n),dtype=np.float32)
    a=(u+v)/32;b=(v-u)/32
    over=((np.floor(a)+np.floor(b)).astype(int)%4<2)
    warp=np.where(over,a,b)
    weft=np.where(over,b,a)
    thread=np.sin(warp*PI*22)+.4*np.cos(warp*PI*14)
    sheen=np.sin((warp%1)*PI)**.5
    warpHeight=sheen*(.95+.17*np.cos(weft*PI+.4))+.035*thread
    color=13+sheen*np.where(over,17,7)+thread*2+np.sin(weft*PI)*1.7
    save(raster(np.stack((color,color+3,color+9),axis=-1)),'Carbon')
    save(normal(warpHeight,.32),'Carbon_N')
    save(raster(85-16*sheen+thread*4+np.where(over,0,9)).convert('RGB'),'Carbon_R')
    # The silver paint used to share a generator with the tyre. Resume at
    # the original flake pass so every existing fleck stays at its UV.
    source=np.random.PCG64(44)
    start=source.state
    start['state']['state']=146011893555182808672478589725554785978
    source.state=start
    flakes=np.random.Generator(source).standard_normal((1024,1024)).astype('f')
    save(normal(flakes,.010),'Flake_N')

if __name__=='__main__':
    for right in (False,True):paint_side(right)
    nose();atlas();maps()
    import sys, racing_rubber
    racing_rubber.make(sys.modules[__name__],False)
    from driver_paint import driverAtlas
    from glove_paint import gloveAtlas
    gloveAtlas(globals())
    driverAtlas(globals())
