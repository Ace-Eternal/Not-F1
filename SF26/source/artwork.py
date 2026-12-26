"""Draw the driver's independent #44 colour/normal/roughness UV masters."""
import os,math
from pathlib import Path
import numpy as np
from PIL import Image,ImageFont,ImageDraw,ImageFilter
D=Path(__file__).resolve().parents[1]/'textures'
F=Path(os.environ.get('SF26_FONTS','/System/Library/Fonts/Supplemental'))
red='#ed1426';snow='#fbf9f4';onyx='#0e1016';gold='#ffdc17';green='#07a266'
PI=math.pi
def save(tex,name):
    tex.save(D/(name+'.png'),compress_level=4)
def raster(a):return Image.fromarray(np.clip(a,0,255).astype('uint8'))
def normal(h,k):
    y,x=np.gradient(h)
    v=np.stack([-x*k,y*k,np.ones_like(x)],-1)
    return raster(127.5+127.5*v/np.linalg.norm(v,axis=2,keepdims=True))
def mix(a,b,t):return a+(b-a)*t
def ease(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)
def text(im,x,y,msg,sz,clr=snow,font='Arial Bold Italic',anchor='mm',edge=0,outline=onyx):
    ImageDraw.Draw(im).text((x,y),msg,font=ImageFont.truetype(str(F/(font+'.ttf')),sz),fill=clr,anchor=anchor,stroke_width=edge,stroke_fill=outline)
def flag(canvas,x,y,w,h):
    d=ImageDraw.Draw(canvas)
    for j,c in enumerate([green,snow,red]):d.rectangle([x+w*j/3,y,x+w*(j+1)/3,y+h],fill=c)
def badge(canvas,x,y,scale):
    def p(i,j):return x+i*scale,y+j*scale
    d=ImageDraw.Draw(canvas)
    d.polygon([p(-99,-66),p(111,-66),p(94,64),p(-116,64)],onyx)
    text(canvas,*p(-6,-5),'44',int(122*scale),snow,'Arial Bold Italic')
    flag(canvas,*p(-97,49),181*scale,9*scale)
def masters():
    im=Image.new('RGB',(1024,592),'#02050b');d=ImageDraw.Draw(im)
    aqua='#3ce6ff';yellow='#ffcf21';mint='#17efae'
    d.rectangle((0,0,1023,80),'#a40917')
    text(im,27,40,'SF-26   /   44',48,anchor='lm')
    text(im,513,40,'LAP   01',43,yellow)
    text(im,1000,40,'0:00.000',48,anchor='rm')
    for x in (320,704):d.rectangle([x-1,104,x+1,426],'#394659')
    for x,rows in [(24,[('BBAL','56.0'),('DIFF','05'),('MODE','RACE')]),(730,[('SOC','100%'),('OIL','102'),('H2O','88')])]:
        for i,(a,b) in enumerate(rows):
            text(im,x,153+i*106,a,40,aqua,'Arial Narrow Bold','lm')
            text(im,x+268,153+i*106,b,54,yellow if i==2 else snow,'Arial Bold','rm')
    text(im,510,254,'1',265,snow,'Arial Black')
    text(im,512,402,'0  KM/H',58,mint,'Arial Bold')
    for i in range(32):
        d.rounded_rectangle([26+i*30.5,461,51+i*30.5,516],4,mint if i<9 else '#202936')
    text(im,25,553,'4 000 RPM',34,anchor='lm');text(im,512,553,'AERO  /  CORNER',36,aqua);text(im,999,553,'15 000',34,anchor='rm')
    save(im,'Telemetry')
    im=Image.new('RGB',(1024,180),onyx);flag(im,15,23,112,133)
    text(im,161,90,'SF-26',130,snow,'Arial Bold Italic','lm')
    text(im,1001,90,'N. 44',125,gold,'Arial Bold Italic','rm')
    save(im,'Identity')
    im=Image.new('RGB',(1024,1024),gold);d=ImageDraw.Draw(im)
    for offset,c,width in [(40,onyx,15),(73,red,32),(107,onyx,10)]:
        d.ellipse([offset,offset,1024-offset,1024-offset],outline=c,width=width)
    text(im,492,502,'44',533,onyx,'Arial Bold Italic','mm',9,snow)
    flag(im,302,730,402,29)
    save(im,'Roundel')
    im=Image.new('RGB',(2048,256),'#16151d')
    flag(im,40,56,182,144);flag(im,1826,56,182,144)
    text(im,1024,125,'SCUDERIA  FERRARI',145,snow,'Arial Bold Italic')
    save(im,'VisorTape')
if __name__=='__main__':
    from suit_pattern import driverAtlas
    from glove_pattern import gloveAtlas
    masters()
    driverAtlas(globals())
    gloveAtlas(globals(),('#cb0920','#14151c','#fb2137','#2b2c33','#f2f0ea','#94101b'))
