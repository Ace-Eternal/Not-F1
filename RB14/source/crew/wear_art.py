"""Puma 2018 woven panels. Follow the five labels on the exposed side
of the glove and the red-orange piping visible at Silverstone. Suit paint
coordinates correspond to the chest and sleeve seams, not to the car UVs.
"""
from ink import *

INK="#101325"
GAUNTLET="#12152b"
INLAY="#201f29"
ORANGE="#fc4218"
DARK="#070a12"
CORD="#404355"
SILVER="#8d95a9"

def stitch(d,points,col=CORD,spacing=13,fine=3):
    stripe(d,points,DARK,fine+3)
    carry=0
    for (x1,y1),(x2,y2) in zip(points,points[1:]):
        length=math.hypot(x2-x1,y2-y1)
        if length==0:continue
        t=lambda u:(x1+(x2-x1)*u/length, y1+(y2-y1)*u/length)
        while carry<length:
            stripe(d,[t(carry),t(min(length,carry+.62*spacing))],col,fine)
            carry+=spacing
        carry-=length

def knit(im,file):
    # Deterministic interlock ridges. The low-frequency changes are folds in the
    # mesh; this map concerns only the warp and weft and rubber screen printing.
    y,x=np.indices((2048,2048),dtype="f")
    a=np.asarray(im.convert("RGB"),dtype="f")
    fibre=np.sin((x-.75*y)*1.64)*np.cos((x+.78*y)*.982)+.4*np.sin(2.12*y+.44*x)
    knit=np.sin(.073*x+np.sin(.38*y))*.27+.48*np.sin(1.8*x+np.cos(1.1*y))
    marks=(np.max(a,axis=2)>113)*1.
    bump=np.asarray(Image.fromarray(np.uint8(marks*255)).filter(ImageFilter.GaussianBlur(1.52)),dtype="f")/255
    thread=(1-.68*bump)*(.77*fibre+.59*knit+.37*np.sin(.32*x-.425*y))
    texture=a*(.961+.158*thread[:,:,None])+.74*thread[:,:,None]
    png(Image.fromarray(np.rint(texture).clip(0,255).astype("u1")),file)
    rel=.72*bump+.098*thread+.013*np.cos(.617*x-.21*y)
    # Reserve full relief for the knuckles nearest the driver.
    norm=normal(rel,.91) if file=="Glove" else normal(rel,.99).resize((1024,1024),LZ)
    png(norm,file+"_N")
    gloss=np.rint(193+thread*5.78-62*bump).clip(0,255).astype("u1")
    png(Image.fromarray(gloss).resize((512,512),LZ),file+"_R")

def gloves():
    im=surface(2048,2048,INK);d=ImageDraw.Draw(im)
    for side in (-1,1):
        c=512+(side>0)*1024
        def shape(pts):return [(c+side*x,y) for x,y in pts]
        a=cubic((244,139),(311,319),(242,548),(242,765))
        b=cubic((267,138),(305,307),(244,597),(241,806))
        stripe(d,shape(a),ORANGE,34)
        stitch(d,shape([(x+34,y) for x,y in a]),CORD)
        stitch(d,shape(cubic((-211,150),(-142,302),(-299,404),(-229,744))))
        upper=cubic((-186,199),(-56,261),(91,287),(204,223))
        for j in range(3):
            stripe(d,shape([(x,y+j*9) for x,y in upper]),"#292d40" if j%2 else "#080b14",6)
        logo(im,"tag",c,348,228,187)
        logo(im,"puma",c+side*2,523,163,94,mirror=side>0,tint=WHITE)
        logo(im,"puma",c-side*316,344,84,54,angle=side*70,tint=WHITE)
        seam=cubic((-438,291),(-379,227),(-312,191),(-226,265))
        stitch(d,shape(seam),"#363b51",12,4)
        stitch(d,shape(cubic((-258,186),(-318,281),(-372,353),(-293,443))),"#42475b",12,4)
        for n in range(4):
            stripe(d,shape([(221,395+54*n),(183,413+54*n)]),"#161a30",6)
    # Rolled index and thumb. Panels meet beneath the grip with an overlocked seam.
    for start,end in [(0,1262),(1267,2047)]:
        d.rectangle((start,1036,end,1791),fill=INK)
        for q in (-1,1):
            pts=[(start+19,1422+q*144),(end-181,1422+q*158),(end-57,1422+q*100),(end-21,1422+q*12)]
            stitch(d,pts,"#343849",12,4)
            if start==0:
                for j,(x,w) in enumerate(((287,91),(398,54),(489,66),(589,142),(802,66),(903,51),(980,170))):
                    d.rounded_rectangle((x,1422+q*218-58,x+w,1422+q*218+58),13,fill="#242432")
            if start==0:stripe(d,[(826,1422+q*146),(1105,1422+q*114)],"#2a2b37",8)
        if start!=0:
            logo(im,"puma",1768,1422,126,87,angle=90,tint=WHITE)
        else:
            logo(im,"puma",1022,1422,88,60,angle=90,tint=WHITE)
    d.rectangle((0,1792,2047,2047),fill=DARK)
    for j in range(6):
        d.rounded_rectangle((17+j*336,1810,307+j*336,2011),21,fill="#252733")
    for x in (497,1169):
        logo(im,"puma",x,1909,184,132,tint=DARK)
    knit(im,"Glove")

def camo(pen,origin,scale,mask):
    # Tabulated patches and negative spaces observed in the February driver
    # portrait. Each entry gives a colour and a series of one-square row runs.
    ox,oy=origin
    colors=["#394353","#2b3648","#202c42","#11192b","#515d6c"]
    for colour,x,y,rows in mask:
        for dy,row in enumerate(rows.split("/")):
            for dx,letter in enumerate(row):
                if letter!="1":continue
                px=round(ox+scale*(x+dx));py=round(oy+scale*(y+dy))
                pen.rectangle((px,py,round(px+scale),round(py+scale)),fill=colors[colour])

def suit(wet):
    im=surface(2048,2048,"#141c2b" if wet else INK);d=ImageDraw.Draw(im)
    panel=[
        (1,4,0,"01110/11100/01011/01001"),(0,8,1,"011/001/001"),(3,20,2,"0111/0101/1111/0011"),
        (1,24,0,"11/11/01/01"),(2,27,1,"00111/00111/10100/11110/11110/11100"),
        (0,18,6,"000111/000110/01011/111111/10101/11110/111000/100000/11110/00110"),
        (4,21,10,"010/011/01"),(1,22,6,"010/110/011/0111/0011"),
        (0,10,10,"0010/0111/1111/1110/1111/0101"),(1,13,12,"0111/0111/1110/0011"),
        (1,2,9,"0110/1111/1010/1010/1100/0100"),(2,4,16,"1101/1111/0110/0010"),
        (4,7,17,"01/11/11/10"),(3,23,11,"1010/1110/1111/1111"),
        (2,29,8,"0111/11110/00110/0001"),(1,34,9,"010/011/011/0011"),
        (0,32,13,"01/11/10/11"),(1,36,18,"11/11/01/011/0111/1110"),
        (0,7,23,"111/011/001/0111/1101"),(2,13,19,"011/111/111/110/101/001"),
        (0,19,21,"11/10/110/101/101"),(3,25,19,"0001/0001/1111/1111/0110/0011"),
        (1,27,24,"011/1111/1011/1101/01"),(0,34,24,"11/110/011/0110"),(2,41,22,"11/11/11/10"),
    ]
    if wet:
        camo(d,(22,6),19,panel)
    # Torso, close-to-seat back, then independent sleeves and gauntlets.
    seamcolour="#3a4455" if wet else "#252a3e"
    for x in (498,523):stitch(d,[(x,13),(x,519)],seamcolour,13,3)
    logo(im,"tag",318,102,121,96,tint=WHITE if wet else None)
    logo(im,"wing",319,167,161,37,tint=WHITE)
    logo(im,"aston",319,202,166,17,tint=WHITE)
    logo(im,"rauch",718,102,163,60,tint=WHITE if wet else None)
    logo(im,"mobil",718,184,174,42,tint=WHITE)
    if wet:
        d.ellipse((406,221,616,399),outline=WHITE,width=6)
        # The suits had the white outline around the sun, with a clear centre.
        logo(im,"bull",399,310,212,114,mirror=True,tint=WHITE)
        logo(im,"bull",623,310,212,114,tint=WHITE)
    else:logo(im,"pair",511,309,457,174)
    logo(im,"type",511,454,388,95,tint=WHITE if wet else RED)
    for s in sides:
        x=512+s*352
        logo(im,"puma",x,63,99,55,mirror=s>0,tint=WHITE)
    logo(im,"pair",1548,218,401,153,tint=WHITE if wet else None)
    logo(im,"type",1548,369,355,87,tint=WHITE if wet else RED)
    for side in (-1,1):
        c=512+(side>0)*1024
        if wet:
            camo(d,(c-453,1466),19,panel[9:]+panel[:9] if side<0 else panel)
        for sign in (-1,1):
            line=[(c+sign*x,y) for x,y in [(223,1441),(202,1675),(226,1859),(219,2048)]]
            stripe(d,line,seamcolour,12)
            stitch(d,line,"#707988" if wet else "#484d65")
        if side<0:
            logo(im,"citrix",c,1740,192,78,tint=WHITE)
            logo(im,"att",c,1863,205,64,tint=WHITE)
        else:
            logo(im,"pirelli",c,1711,201,53,tint=WHITE if wet else YELLOW)
            logo(im,"rauch",c,1831,198,74,tint=WHITE if wet else None)
        logo(im,"puma",c,1971,156,101,mirror=side>0,tint=WHITE)
        # Sleeve termination, fireproof tag, contrasting piping and a flared cuff.
        d.rectangle((c-512,568,c+511,1435),fill=GAUNTLET)
        stitch(d,[(c-511,608),(c+511,608)],"#222536",13,3)
        stitch(d,[(c-511,1387),(c+511,1387)],"#636c7c",13,4)
        stripe(d,[(c-511,1420),(c+511,1420)],DARK,19)
        for q in (-1,1):
            stitch(d,[(c+q*295,642),(c+q*292,1076),(c+q*313,1410)],"#313648")
        stripe(d,[(c+side*171,575),(c+side*184,797),(c+side*168,866)],ORANGE,25)
        logo(im,"esso",c,775,217,121)
        logo(im,"pair",c,960,288,126)
        logo(im,"type",c,1112,302,84,tint="#fa4624")
        cx=c-side*385
        d.rectangle((cx-67,1048,cx+67,1190),fill=RED,outline=WHITE,width=4)
        label(im,cx,1086,111,33,"FIA  8856-2000",WHITE,NARROW)
        logo(im,"puma",cx,1128,51,28,tint=WHITE)
        label(im,cx,1166,83,22,"2018",WHITE,BOLD)
    knit(im,"Suit-"+("03" if wet else "33"))

sides=(-1,1)
gloves()
suit(False)
suit(True)

