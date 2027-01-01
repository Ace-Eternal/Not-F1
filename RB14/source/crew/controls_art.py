"""Paint lettering into the physical scales and click wheels of the RB14.
The face and reverse are based on Nicolas Carpentiers' 31 October 2018 photographs.
"""
from ink import *

S=2048
sheet=surface(S,S,"#141418")
rects={}
def put(k,x,y,img):
    x+=3;y+=3;w,h=img.size
    assert x+w<=S and y+h<=S,(k,x,y,w,h)
    assert not any(x<a+u and a<x+w and y<b+v and b<y+h for a,b,u,v in rects.values()), k
    rects[k]=[x,y,w,h];paste(sheet,img,x+w/2,y+h/2)

inks=["#149bec","#79e7ff",WHITE,"#ff2d8d","#ffe637"]
names=["TYRE","CHARGE","FUEL","MODE","DISP"]
for i,k in enumerate(names):
    col=inks[i]
    ring=surface(504,504,"#151418");d=ImageDraw.Draw(ring)
    d.ellipse((4,4,499,499),fill="#08080a",outline="#424248",width=4)
    d.ellipse((96,96,408,408),fill=col)
    d.ellipse((130,130,374,374),fill="#141316")
    def at(a,r):
        return (252+r*math.sin(math.radians(a)),252-r*math.cos(math.radians(a)))
    if i==0:
        words=["","1","+","2","+","3","PIT NOW","EXT","BOX","BOX","INT","B","P","O","DRY",""]
        cols=["#294948","#42cc82","#93e993","#f7d738","#fff155","#ffb312","#fa3a31","#4da4d7","#fa3833","#ff4949","#87cbda",WHITE,WHITE,WHITE,"#282a2e","#121618"]
        for j,(name,c) in enumerate(zip(words,cols)):
            a=360*(j+.5)/16-11.25
            d.pieslice((9,9,495,495),a-101.2,a-78.8,fill=c,outline=BLACK,width=2)
            if name:
                label(ring,*at(a,207),65 if len(name)>1 else 30,26 if len(name)>1 else 39,name,BLACK if j in (1,2,3,4,5,11,12,13) else WHITE,NARROW,-a)
        d.ellipse((82,82,422,422),fill=col)
        d.ellipse((131,131,373,373),fill="#212125")
        d.rounded_rectangle((182,17,322,48),3,fill="#0e0f12")
        label(ring,252,32,122,18,"TYRE PHASE",WHITE,NARROW)
    elif i==1:
        for a in (-60,60):
            d.arc((37,37,467,467),min(a,0)-88,max(a,0)-92,fill=WHITE,width=6)
            x,y=at(a,215)
            d.polygon([(x,y),(x+(26 if a<0 else 7),y-15),(x+(8 if a<0 else -26),y-28)],fill=WHITE)
        label(ring,62,161,62,25,"FILL",WHITE,NARROW,22)
        label(ring,432,161,72,25,"DRAIN",WHITE,NARROW,-22)
        label(ring,256,453,129,28,"NORMAL","#2bca94",NARROW)
        for a in range(90,280,30):
            if a!=180:stripe(d,[at(a,196),at(a,226)],WHITE,5)
    elif i==4:
        for j,name in enumerate(("FORM","FUEL","BRAKES","TYRES","SAFE","IN LAP")):
            a=(j-1)*30
            d.pieslice((6,6,498,498),a-104,a-76,fill="#38b577" if j==5 else "#e72532")
            d.ellipse((83,83,421,421),fill=BLACK)
            d.ellipse((98,98,406,406),fill=col)
            label(ring,*at(a,208),87,29,name,WHITE,NARROW,-a)
        for a in range(150,324,30):stripe(d,[at(a,192),at(a,227)],WHITE,5)
    else:
        for j in range(12):
            a=j*30
            stripe(d,[at(a,195),at(a,211)],"#a0a5a7",4)
    # Number flags set in the top half of all five scales.
    d.rounded_rectangle((222,86,282,182),11,fill="#1d1f24",outline="#44444a",width=3)
    label(ring,252,131,38,59,"8",WHITE,NARROW)
    put(k,(i%4)*512,(i//4)*512,ring)
    cap=surface(242,242,"#17171a");d=ImageDraw.Draw(cap)
    d.ellipse((7,7,235,235),fill="#0d0e12",outline="#54545c",width=4)
    label(cap,121,120,193 if i==1 else 172,66,k,WHITE,NARROW)
    put("Cap"+k,512+i*256,512,cap)
buttons=[
    ("N","#009e50",WHITE),("−10",WHITE,BLACK),("RADIO","#fb1430",WHITE),
    ("BB−","#bcf4ff",BLACK),("DRINK","#ffdd18",BLACK),("MARK","#fc311c",WHITE),
    ("PIT","#ec1529",WHITE),("+1",WHITE,BLACK),("FAIL","#ffb113",BLACK),
    ("BB+","#bcf4ff",BLACK),("REV","#f8e31e",BLACK),("PC","#f22925",WHITE)
]
for j,(k,c,fg) in enumerate(buttons):
    b=surface(182,182,c);d=ImageDraw.Draw(b)
    wide={1:108,2:143,3:123,4:141,5:130}.get(len(k),110)
    if k in ("RADIO","PIT"):
        for i,ch in enumerate(k):
            a=(i-(len(k)-1)/2)*(15 if len(k)>3 else 26)
            x=91+math.sin(math.radians(a))*94
            y=170-math.cos(math.radians(a))*94
            label(b,x,y,22 if k=="RADIO" else 30,41,ch,fg,BOLD,-a)
    else:
        label(b,91,89,52 if k=="N" else wide,68 if len(k)<2 else 48,k,fg,BOLD)
    put(k,(j%8)*192,1024+(j//8)*192,b)
# Printed roller and side function legend. The numbers are unwrapped over
# the cylindrical surface, with the detent at position 12 facing the driver.
barrel=surface(248,1784,"#111116");d=ImageDraw.Draw(barrel)
for j in range(12):
    label(barrel,124,74+148*j,112 if j>=9 else 72,112,str(j+1),WHITE,NARROW)
    stripe(d,[(14,147+j*148),(234,147+j*148)],"#50535b",6)
put("Detent",1792,512,barrel.resize((244,1512),LZ))
for j,k in enumerate(("DIFF","TORQ","BBAL","MID")):
    panel=surface(84,297,"#161619")
    for n,ch in enumerate(k):
        label(panel,42,37+72*n+(4-len(k))*36,52,64,ch,WHITE,BOLD)
    put(k,1408+j*94,1332,panel)
for i,k in enumerate(("PULL","PUSH")):
    b=surface(124,48,"#e52c31");label(b,62,24,101,36,k,WHITE,BOLD);put(k,1542,1024+i*60,b)
header=surface(1216,183,"#25262c");logo(header,"aston",608,90,1152,132,tint=WHITE)
put("AM",512,768,header)
serial=surface(417,145,"#0e0f11")
label(serial,209,40,373,54,"RB14-CN-00005",WHITE,NARROW)
label(serial,209,106,153,55,"#102",WHITE,NARROW)
put("Serial",780,1216,serial)
# Inboard power, fire switches, circuit breaker arrow and cockpit data card.
card=surface(788,543,"#f4f4f1");d=ImageDraw.Draw(card)
q=np.asarray(json.loads((SRC/"guide.json").read_text()))
q=q-q.mean(0);axes=np.linalg.eigh(q.T@q)[1][:,::-1];q=q@axes
q=(q-(q.max(0)+q.min(0))/2)*min(710/np.ptp(q[:,0]),407/np.ptp(q[:,1]))+[390,247]
for j,c in enumerate(("#c61132","#1036a1","#c61132")):
    a=j*len(q)//3;b=(j+1)*len(q)//3
    stripe(d,[tuple(p) for p in np.vstack([q[a:b],q[b%len(q)]])],c,9)
for j in range(12):
    x,y=q[j*len(q)//12]
    d.ellipse((x-5,y-5,x+5,y+5),fill=BLACK)
    label(card,x+6,y-18,15 if j<9 else 28,21,str(j+1),BLACK,NARROW)
label(card,185,504,307,36,"VALE DOURADO","#202733",BOLD)
label(card,644,507,203,28,"RB14   2018","#343f4d",NARROW)
put("Track",0,1444,card)
switch=surface(239,569,WHITE);d=ImageDraw.Draw(switch)
d.rectangle((0,0,238,200),fill="#ffdd27");d.rectangle((0,397,238,568),fill="#d91c26")
label(switch,118,51,180,58,"P2    P1",BLACK,BOLD)
label(switch,118,240,193,47,"P1     P0",BLACK,BOLD)
label(switch,118,435,151,45,"FIRE",WHITE,BOLD)
put("Switch",808,1444,switch)
danger=surface(296,368,"#101419");d=ImageDraw.Draw(danger)
d.polygon(((10,18),(285,18),(150,315)),fill=NAVY,outline=WHITE,width=7)
d.polygon(((134,25),(224,25),(144,137),(210,119),(118,310),(150,301),(110,356),(94,283),(108,297),(143,172),(85,190)),fill="#ed1826")
put("Breaker",1086,1574,danger)
for i,k in enumerate(("HARNESS","TETHER")):
    panel=surface(349,106,"#1d2027")
    label(panel,174,53,312,62,"RACING" if i==0 else "HANS",WHITE,ITALIC)
    put(k,1410,1662+i*135,panel)
png(sheet,"RB14-controls")
(OUT/"panels.json").write_text(json.dumps(rects,indent=1,ensure_ascii=False)+"\n")

