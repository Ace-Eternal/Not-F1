"""2026-12-26 · Codex。按 A526 早季照片排列实体旋钮图样、背光按键，驾舱 LCD 为展示自拟数据。"""
from math import pi,sin,cos
from PIL import Image,ImageDraw

BUTTONS=[['N','B','+10\n-1','CLOSE','A','HPP'],['PIT','R','+1','OPEN','OK','BOX']]
COLORS=[['59cdfc','fa177e','ff881a','165cd7','edf0ff','f41a7c'],['ffdb08','f32a21','ff7822','46e94f','f6f6fa','f87717']]
DIALS=[('STRAT','#f81d83'),('HPP','#e1e9fb'),('EXIT','#00be8a'),('HS','#1fd4a1')]
def labels(images,words,fit,rgba,font):
    for i,chain in enumerate(BUTTONS):
        for j,t in enumerate(chain):
            col='#'+COLORS[i][j]
            im=Image.new('RGBA',(168,168),col)
            d=ImageDraw.Draw(im)
            ink='#101523' if t not in ('N','B','CLOSE','R','HPP') else '#fcfcfe'
            if t=='N':ink='#062d79'
            for k,row in enumerate(t.splitlines()):
                h=54 if len(t)==1 else 29 if len(t)>3 else 40
                ty=57+37*k if '\n' in t else 82
                d.text((84,ty),row,font=font(h),anchor='mm',fill=ink)
            images['Button '+str(i)+str(j)]=im
    for label,bg in DIALS+[('ENTRY','#00b777'),('MID','#04c37f')]:
        im=Image.new('RGBA',(267,82))
        d=ImageDraw.Draw(im)
        d.rounded_rectangle((0,0,266,81),21,bg)
        d.text((133,41),label,fill='#111320' if label=='HPP' else 'white',font=font(53),anchor='mm')
        images[label]=im
    for ix,t in enumerate(['BSHAPE','TORQUE']):
        im=Image.new('RGBA',(60,300))
        d=ImageDraw.Draw(im)
        for i,ch in enumerate(t):
            d.text((30,25+i*49),ch,font=font(46),fill='white',anchor='mm')
        images[t]=im
    for i in range(3):
        im=Image.new('RGBA',(322,322))
        d=ImageDraw.Draw(im)
        d.ellipse((1,1,321,321),fill='#11131c',outline='#737784',width=2)
        if i==0:
            for j in range(14):
                a=(j-1.5)*2*pi/14
                d.text((161+134*sin(a),161-134*cos(a)),str(j+1),font=font(35,'arial'),fill='#f3f3ff',anchor='mm')
        else:
            for j in range(16):
                a=j*pi/8
                d.line((161+104*sin(a),161-104*cos(a),161+146*sin(a),161-146*cos(a)),fill='white',width=4 if j%4==0 else 2)
        images['Dial '+str(i)]=im
    im=Image.new('RGBA',(622,622))
    d=ImageDraw.Draw(im)
    rim=[('TYRE','15121e'),('FAIL B','ef1f20'),('REV','ff2789'),('CLUTCH','fefdff'),('PHASE','ffec00'),
         ('DISP','45e747'),('MODE','effbfc'),('VOL','f7ed29'),('GAIN','1d1626'),('DAMP','e6eefa'),
         ('AERO','48d6ff'),('SLIP','0c63f4'),('SHIFT','efeffa'),('FAIL A','ff821a')]
    for i,(name,h) in enumerate(rim):
        a=2*pi*i/len(rim)
        ang=a*180/pi-90
        d.pieslice((2,2,619,619),ang-180/len(rim),ang+180/len(rim),'#'+h,outline='#0d1018',width=2)
        color='white' if i in (0,1,2,8,11) else '#13121e'
        for j,r in enumerate(name.split()):
            d.text((311+239*sin(a),311-239*cos(a)+(j-.5)*29*(' ' in name)),r,font=font(26 if len(r)>5 else 30),anchor='mm',fill=color)
    d.ellipse((137,137,485,485),fill='#0d101a',outline='#272a33',width=6)
    images['Multifunction']=im
    im=Image.new('RGBA',(608,166),'#121420')
    d=ImageDraw.Draw(im)
    for i in range(9):
        x=12+i*73
        d.text((x,56),str(i+1),font=font(56,'arial'),anchor='mm',fill='white')
        d.line((x,98,x,162),fill='white',width=3)
        d.line((x+36,116,x+36,162),fill='white',width=2)
    images['Scroll']=im

def display(folder,font):
    im=Image.new('RGB',(1280,704),'#050916')
    d=ImageDraw.Draw(im)
    cyan='#28e6fb';white='#f6fcff';green='#35ff9a';magenta='#ff4694'
    def txt(x,y,t,size,color=white,a='lm',family='consolab'):
        d.text((x,y),t,font=font(size,family),fill=color,anchor=a)
    d.rectangle((0,0,1280,81),'#102353')
    d.rectangle((0,0,211,81),magenta)
    txt(26,39,'GAS 10',49,'#080e20')
    txt(246,39,'LAP   08',48)
    txt(618,39,'P  03',49)
    txt(1242,39,'1:27.346',55,white,'rm')
    for i in range(49):
        x=25+i*25
        color=(green if i<21 else '#ff3741' if i<36 else '#5284ff') if i<42 else '#1a2844'
        d.rounded_rectangle((x,98,x+19,144),3,color)
    d.rounded_rectangle((440,163,835,517),18,'#09132a',outline='#558bdb',width=5)
    txt(639,326,'6',404,white,'mm','arialbd')
    txt(223,212,'SPEED  km/h',44,cyan,'mm')
    txt(220,310,'247',154,white,'mm')
    txt(222,451,'-0.231',94,green,'mm')
    txt(1055,210,'RPM',44,cyan,'mm')
    txt(1057,294,'11462',98,white,'mm')
    txt(1057,398,'BBAL',39,cyan,'mm')
    txt(1057,475,'55.5',91,white,'mm')
    d.line((24,537,1250,537),fill='#2f567f',width=4)
    txt(28,584,'SOC  78%',54,green)
    for i in range(30):
        x=294+i*19
        d.rectangle((x,565,x+13,605),green if i<=22 else '#1d3041')
    txt(1244,583,'STRAT  4',50,white,'rm')
    d.rectangle((0,638,1280,703),'#142041')
    txt(24,669,'HPP  2',43,white)
    txt(630,669,'RACE',44,cyan,'mm')
    txt(1255,669,'AERO  C',43,white,'rm')
    im.save(folder/'Telemetry.png')
