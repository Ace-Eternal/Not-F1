"""2026-12-26 Codex。由本地字体生成 LCD 静态示例贴图。"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

base = Path(__file__).resolve().parent
screen = Image.new("RGB", (1024, 576), "#060c10")
draw = ImageDraw.Draw(screen)
light, mint, lime, amber = "#f2fafc", "#85dbcb", "#bbee41", "#ffc245"
wire = "#264043"
def label(x,y,string,size,color=light,font="consolab"):
    face=ImageFont.truetype("C:/Windows/Fonts/"+font+".ttf",size)
    x1,y1,x2,y2=face.getbbox(string)
    draw.text((x-(x1+x2)/2,y-(y1+y2)/2),string,color,font=face)

draw.rectangle((386,22,638,264), fill="#102325", outline="#487778",width=4)
for y in (282,426):
    draw.line((18,y,1006,y),fill=wire,width=4)
for x in (357,665):
    draw.line((x,301,x,408),fill=wire,width=3)
frame=screen.copy()
def display(path,speed,rpm,gear,aero):
    global screen,draw
    screen=frame.copy()
    draw=ImageDraw.Draw(screen)
    pit=not speed
    label(512,144,"N" if pit else str(gear),320,light)
    for x,c,v in [(197,"SPEED",str(speed)),(826,"RPM",str(rpm))]:
        label(x,52,c,52,mint)
        label(x,157,v,157 if x<300 else 113,light)
    label(197,244,"KM/H",44)
    for i in range(15):
        x=684+i*19
        lamp=("#43dd8c","#ff4840","#559aff")[i//5]
        active=rpm>=8500+(i+1)*265
        draw.rectangle((x,226,x+15,252),fill=lamp if active else "#273543")
    for x,c,v,col in [(188,"BB","55.7%",light),(512,"SOC",str(94-round(.07*speed))+"%",lime),(844,"LAP","14/56",light)]:
        label(x,320,c,43,mint)
        label(x,381,v,78,col)
    draw.rectangle((23,450,280,553),fill="#30260e")
    label(153,502,"PIT" if pit else "STR 4",66,amber)
    label(495,503,"0.000" if pit else f"{-.00042*speed:.3f}",93,lime)
    draw.rectangle((708,450,1001,553),fill="#005c4e" if aero else "#254246")
    label(856,481,"AERO",47,light)
    label(856,530,"OPEN" if aero==100 else f"{aero}%" if aero else "CLOSED",49,lime)
    screen.save(path)

if __name__=='__main__':
    display(base/'lcd14.png',315,11838,8,0)
    display(base/'lcd_open.png',315,11838,8,100)
    display(base/'lcd_pit.png',0,3500,0,0)

