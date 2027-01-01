"""2026-12-26 · Codex。按发布照绘制字标、烤漆分界、车号、轮胎移印、旋钮刻度和仪表。"""
import json
from pathlib import Path
from math import pi, cos, sin
from functools import lru_cache
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter, ImageChops
cv2.setNumThreads(2)

ROOT=Path(__file__).resolve().parents[1]
TEX=ROOT/'textures'
SRC=ROOT/'source/assets/marks'
TEX.mkdir(exist_ok=True)
SRC.mkdir(exist_ok=True)
SS=Image.Resampling.LANCZOS
WHITE='#f9faff'
INK='#090b1c'
NAVY='#091859'
PINK='#ff5198'
BLUE='#006ede'
images={}

def trim(a):
    return a.crop(a.getbbox())

@lru_cache(None)
def mark(i):
    name=SRC/f'{i}.png'
    if name.exists():
        return Image.open(name).convert('L')
    im=Image.open(ROOT/f'work/marks/{i}.img').convert('RGBA')
    if i==0:
        mask=im.getchannel('A')
    else:
        r,g,b,a=im.split()
        mask=ImageChops.multiply(r,a).point(lambda x: min(255,max(0,(x-72)*255/163)))
        mask=mask.crop((320,270,1600,830))
    if i!=0:
        mask=trim(mask)
    mask.save(name)
    return mask

def font(size,face='arialbd'):
    return ImageFont.truetype('C:/Windows/Fonts/'+face+'.ttf',size)

def words(t,face='arialbd',size=160,spacing=0):
    f=font(size,face)
    a=Image.new('L',(int(f.getlength(t)+size*2+abs(spacing)*len(t)),size*2))
    d=ImageDraw.Draw(a)
    x=size/2
    for c in t:
        d.text((x,0),c,255,font=f)
        x+=f.getlength(c)+spacing
    return trim(a)

def fit(m,w,h=None):
    if h is None:h=round(m.height*w/m.width)
    return m.resize((int(w),int(h)),SS)

def rgba(mask,color):
    img=Image.new('RGBA',mask.size,color)
    img.putalpha(mask)
    return img

def graphic(k,m,color=WHITE,w=512,h=None,border=0,stroke=None):
    if w:m=fit(m,w,h)
    if not border: obj=rgba(m,color)
    else:
        m=ImageOps.expand(m,border+2)
        a=cv2.dilate(np.array(m),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*border+1,2*border+1)))
        obj=rgba(Image.fromarray(a),stroke)
        obj.alpha_composite(rgba(m,color))
    images[k]=obj

def combine(a,b,w1,w2,gap=12,h1=None,h2=None):
    a=fit(a,w1,h1);b=fit(b,w2,h2)
    out=Image.new('L',(max(w1,w2),a.height+b.height+gap))
    out.paste(a,((out.width-w1)//2,0))
    out.paste(b,((out.width-w2)//2,a.height+gap))
    return out

def insignia():
    team=mark(0)
    bwt=trim(team.crop((670,245,1310,535)))
    drop=trim(team.crop((407,202,654,550)))
    alpine=trim(team.crop((150,580,1550,736)))
    graphic('BWT side',bwt,PINK,1170,379,18,NAVY)
    graphic('BWT aero',bwt,NAVY,1220,408,19,WHITE)
    graphic('BWT nose',combine(drop,bwt,158,540,13,197,146),NAVY,566,None,10,WHITE)
    graphic('BWT collar',combine(drop,bwt,316,347,9,312,81),PINK,280)
    graphic('BWT',mark(2),WHITE,350)
    graphic('BWT black',bwt,INK,354)
    pink_window=Image.new('RGBA',(660,194),PINK)
    pink_window.alpha_composite(rgba(fit(mark(2),514,154),INK),(73,20))
    images['BWT window']=pink_window
    # 中央护环的小型条纹盾形压印，仅描摹发布原图中可见的轮廓、细条和下缘字形。
    shield=Image.new('L',(736,497))
    pen=ImageDraw.Draw(shield)
    pen.line([(13,13),(723,13),(717,361),(618,411),(378,287),(121,411),(23,350),(13,13)],208,8)
    for j in range(39):
        x=30+j*17.6
        p=abs(x-364)/334
        ymax=122+min(p*281,242)-max(p-.73,0)*330
        pen.line((x,30,x,ymax),192,8)
    pen.line([(96,402),(370,241),(644,402)],199,10)
    for x in [97,632]:
        pen.polygon([(x+37*cos(pi*k/5-1.57)*(1 if k%2==0 else .48),
                      92+37*sin(pi*k/5-1.57)*(1 if k%2==0 else .48)) for k in range(10)],255)
    for x,y,t,sz in [(234,348,'B',112),(403,348,'C',112),(343,376,'✦',60)]:
        shield.paste(fit(words(t,'seguisym' if t=='✦' else 'timesbd'),sz,sz),(x,y))
    graphic('Crest',shield,'#711044',396)
    graphic('Oakberry ink',trim(mark(21).crop((0,0,int(mark(21).width*.421),mark(21).height))),INK,240)
    graphic('Alpine black',alpine,INK,820)
    graphic('Alpine',alpine,WHITE,690)
    graphic('R5',mark(7),WHITE,495)
    graphic('Moser',mark(5),WHITE,524)
    for n,i,w in [('MSC',4,702),('ENI',3,826),('Avature',11,481),('Castore',13,272),('Oakberry',21,475),('Businessolver',12,587),('Eurodatacar',16,642),('Delphi',35,430),('Mission',41,346),('Trak',44,356),('JAAQ',34,231),('Mobilize',18,442),('Pirelli',42,354)]:
        graphic(n,mark(i),WHITE,w)
    for n,i,w in [('ENI',3,620),('MSC',4,460),('Businessolver',12,644),('Arctic',9,434),('Pirelli',42,478)]:
        graphic(n+' ink',mark(i),INK,w)
    graphic('CATO',trim(mark(14).crop((0,0,mark(14).width,192))),WHITE,385)
    seal=mark(23)
    graphic('SEALSQ',combine(trim(seal.crop((0,0,305,seal.height))),trim(seal.crop((327,0,seal.width,145))),139,337,17),WHITE,336)
    # 发布稿 MODO 是两行，使用原星形和上下齐平的斜体字。
    a=Image.new('L',(798,280))
    a.paste(fit(trim(mark(19).crop((0,0,292,mark(19).height))),302,268),(0,4))
    a.paste(fit(words('MODO','arialbi'),408,125),(348,7))
    a.paste(fit(words('CASINO','arialbi'),470,125),(312,146))
    graphic('MODO',a,WHITE,473)
    # 发布车仍然用双角字标，官网后来的尖括号版不挂上鼻锥。
    et=Image.new('L',(968,297))
    pen=ImageDraw.Draw(et)
    pen.polygon([(90,0),(67,69),(69,87),(74,99),(85,109),(112,124),(98,144),(88,168),(86,206),
                 (40,193),(14,175),(4,154),(6,136),(14,117)],fill=255)
    et.paste(ImageOps.mirror(et.crop((0,0,112,218))),(856,0))
    def ring(x,w=167):
        pen.rounded_rectangle((x,83,x+w,294),w*.435,fill=255)
        pen.rounded_rectangle((x+48,124,x+w-48,252),32,fill=0)
    ring(104,169)
    pen.rectangle((140,168,271,202),fill=255)
    pen.rectangle((204,202,276,222),fill=0)
    pen.polygon([(278,96),(313,88),(373,86),(418,94),(420,134),(375,129),
                 (375,292),(325,292),(325,129),(279,134)],fill=255)
    ring(431,166)
    pen.polygon([(615,291),(615,126),(651,94),(686,84),(722,84),(714,129),
                 (693,127),(673,135),(664,148),(664,291)],fill=255)
    ring(724,150)
    graphic('eToro',et,WHITE,728)
    graphic('ADA',combine(words('ADA','timesbd',230,-6),words('COSMETICS','arialbd',110,28),472,455,17,156,55),WHITE,357)
    graphic('Windhager',combine(words('windhager','arialbi'),words('BEST HEATING TECHNOLOGY','arialbd'),426,426,7,82,25),WHITE,290)
    change=Image.new('RGBA',(290,325))
    d=ImageDraw.Draw(change)
    d.ellipse((85,1,205,121),outline=PINK,width=7)
    d.polygon([(96,38),(122,13),(153,9),(140,31),(111,46),(127,74),(139,80),(119,108),(90,78)],PINK)
    d.polygon([(143,50),(167,23),(182,27),(177,45),(201,59),(170,56),(185,84),(146,113),(155,81),(143,76)],PINK)
    for t,y,w,h,c in [('LET US',126,95,21,WHITE),('CHANGE',150,280,55,WHITE),('THE WORLD',210,280,38,WHITE),('sip by sip',256,235,57,PINK)]:
        change.alpha_composite(rgba(fit(words(t,'arialbi' if c==PINK else 'arialbd'),w,h),c),(int((290-w)/2),y))
    images['Change']=change
    # Alpine 闪电 A 基于发布车鼻锥的断点比例，保留尖角和上部负形。
    flash=Image.new('L',(1000,496))
    d=ImageDraw.Draw(flash)
    d.polygon([(0,391),(254,185),(225,296),(374,296),(786,0),(901,0),(805,296),(1000,296),(926,391),(774,391),(734,496),(621,496),(659,391),(409,391),(260,496),(135,496),(272,391)],fill=255)
    d.polygon([(514,296),(761,104),(693,296)],fill=0)
    graphic('A',flash,WHITE,562)
    # 两面 10 号使用同一字形，曲面上的倾斜由贴花投影处理。
    ten=Image.new('L',(560,560))
    d=ImageDraw.Draw(ten)
    d.polygon([(26,0),(177,0),(177,560),(64,560),(64,92),(0,92)],255)
    d.rounded_rectangle((230,0,555,559),129,255)
    d.rounded_rectangle((339,86,446,473),54,0)
    graphic('10',ten,WHITE,472,498)
    badge=Image.new('L',(736,552))
    pen=ImageDraw.Draw(badge)
    for x in [10,207]:
        pen.ellipse((x,26,x+503,529),outline=255,width=12)
    pen.ellipse((139,25,387,529),outline=217,width=7)
    pen.line((262,27,262,529),fill=225,width=9)
    pen.line((16,276,511,276),fill=210,width=7)
    for y in [62,391]:
        pen.arc((94,y,421,y+103),0 if y==62 else 180,180 if y==62 else 360,fill=200,width=7)
    for i in range(21):
        theta=-1.958+i*.195
        pen.polygon([(458+r*cos(theta+a),276+r*sin(theta+a)) for a,r in [(-.083,236),(-.048,272),(.048,272),(.083,236)]],fill=255)
    letters=fit(words('FIA','arialbd',306,-4),563,259)
    badge.paste(letters,(77,144),letters)
    graphic('FIA',badge,'#b8c5d0',451)
    graphic('Gasly',words('P. GASLY','arialbd',118,9),WHITE,380)
    f=Image.new('RGBA',(240,150),'white')
    ImageDraw.Draw(f).rectangle((0,0,79,149),'#0045ba')
    ImageDraw.Draw(f).rectangle((160,0,239,149),'#ef3442')
    images['FR']=f
    # 左后机盖的投影根据正侧和斜后两帧的交点反解。右侧按由前向后翻转的曲面方向单独绘制。
    field=Image.new('RGBA',(2424,2172),PINK)
    d=ImageDraw.Draw(field)
    def field_shape(coords,color=WHITE):
        d.polygon([(round(u*2424),round((1-v)*2172)) for u,v in coords],fill=color)
    field_shape([(-.01,.038),(-.01,.389),(.141,.219),(.294,.303),(.387,.738),(.427,1.02),
                 (.661,1.02),(.867,.455),(1.02,.496),(1.02,-.008),(.992,-.008),(.852,.267),(.565,.154),
                 (.588,-.008),(.408,-.008),(.394,.113)])
    field_shape([(.514,.325),(.518,.753),(.695,.431)],PINK)
    images['A on pink']=field.resize((914,814),SS)
    right=Image.new('RGBA',(914,814),PINK)
    right.alpha_composite(rgba(fit(flash,1318,872),WHITE),(-354,-21))
    images['A on pink R']=right

def save_atlas():
    size=4096
    a=Image.new('RGBA',(size,size))
    x=y=h=0
    meta={}
    for k,im in sorted(images.items(),key=lambda x:-x[1].height):
        if x+im.width+28>size:
            x=0;y+=h+28;h=0
        if y+im.height+28>size:raise RuntimeError(('图集不足',k,y))
        a.paste(im,(x+14,y+14))
        meta[k]=[x+14,y+14,im.width,im.height]
        x+=im.width+28;h=max(h,im.height)
    print('Placements',len(meta),'height',y+h+28)
    # 让透明边缘保留相邻颜色，减轻线性过滤和缩小产生的黑边。
    dat=np.array(a)
    for start in range(0,size,256):
        tile=dat[max(0,start-10):min(size,start+266)].copy()
        cut=min(10,start)
        mask=tile[:,:,3]
        for _ in range(6):
            empty=mask==0
            tile[empty]=cv2.dilate(tile,None)[empty]
        dat[start:start+256,:,:3]=tile[cut:cut+256,:,:3]
    Image.fromarray(dat).save(TEX/'Transfers.png',compress_level=5)
    (TEX/'layout.json').write_text(json.dumps(meta,indent=1),encoding='utf8')
    proof=Image.new('RGB',a.size,'#475364')
    proof.paste(a,mask=a.getchannel('A'))
    proof.thumbnail((1190,1190))
    proof.save(ROOT/'work/atlas.jpg',quality=97)

def rubber():
    # 采用项目标准轮胎底纹，专门校准展示车白字、条码和模线。
    folder=ROOT.parent/'W17/textures'
    if all((TEX/('Sidewall'+suffix+'.png')).exists() for suffix in ('','_N','_R')):return
    if not (folder/'Sidewall.png').exists():raise FileNotFoundError('缺少已有 Sidewall 底纹')
    a=np.asarray(Image.open(folder/'Sidewall.png').convert('RGB')).astype(float)
    m=np.clip((a[:,:,0]-a[:,:,1])/238,0,1)
    a=np.clip(a*(1-m[:,:,None])+np.array([233,240,248])*m[:,:,None],0,255)
    a[m>.31]=np.array([237,244,253])*m[m>.31,None]+np.array([26,26,28])*(1-m[m>.31,None])
    Image.fromarray(a.astype('uint8')).save(TEX/'Sidewall.png',compress_level=4)
    for suffix in ('_N','_R'):
        f='Sidewall'+suffix+'.png'
        (TEX/f).write_bytes((folder/f).read_bytes())

if __name__=='__main__':
    insignia()
    from instruments import labels,display
    labels(images,words,fit,rgba,font)
    save_atlas()
    display(TEX,font)
    rubber()
