"""Vector artwork for the 03 cockpit display and small chassis plaques."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
D=Path(__file__).resolve().parents[1]/'textures'
def card(name,w,h,color):
    global im,g
    im=Image.new('RGB',(w,h),color);g=ImageDraw.Draw(im)
def mark(x,y,s,size,clr='#f3f5ff',style='Arial Bold',anchor='mm',border=0):
    font=ImageFont.truetype('/System/Library/Fonts/Supplemental/'+style+'.ttf',size)
    g.text((x,y),s,font=font,fill=clr,anchor=anchor,stroke_width=border,stroke_fill='#f6f7ff')
card('RB22',1024,528,'#070b12')
red='#ff2241';aqua='#5ce5ff';amber='#ffbd00';white='#f9fcff';green='#31f6ae'
g.rectangle([0,0,1023,78],fill='#10273b')
mark(28,39,'RB22   /   03',48,white,'Arial Bold Italic','lm')
mark(512,39,'PIT  LIMIT',42,amber)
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
mark(74,131,'RB22',156,white,'Arial Black','lm');mark(946,131,'03',165,red,'Arial Black','rm')
im.save(D/'Identity.png')
card('Lid',512,512,'#0a1430')
g.ellipse((6,6,506,506),outline=white,width=10);g.ellipse((24,24,488,488),outline=amber,width=4)
mark(246,241,'3',345,red,'Arial Bold Italic','mm',8);mark(256,417,'RACING',37,white,'Arial Bold Italic')
im.save(D/'Roundel.png')
