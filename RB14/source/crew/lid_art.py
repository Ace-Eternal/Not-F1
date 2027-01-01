"""Arai GP-6 era shell artwork. No photograph is used as a texture.
The long island is a 360 degree wrap, seam at the rear, nose at 0 degrees.
A separate planar crown avoids compressing the crest at the top pole.
"""
from ink import *
BLUE="#0c1120"
DARKBLUE="#090d18"
SLIVER="#d3d6df"
SUN="#ffce00"
SKY="#008cd9"
LIME="#c9ff08"
CARMINE="#fc2116"
CHEEK="#051331"
ANG=4096/360
def X(deg):return 2048+ANG*deg
def Y(h):return 1160-5*h

def base33(crown):
    # Trace the angular lion and MV monogram in the top view of the 2018 gallery.
    d=ImageDraw.Draw(crown)
    for s in (-1,1):
        def pts(seq):
            return [(476+s*3.16*x,455+2.77*(y-9)) for x,y in seq]
        # Measured on the overhead gallery plate, relative to the vertical axis.
        for p in [
             [(0,-100),(14,-96),(21,-86),(30,-60),(38,-33),(53,-21),(38,-27),(30,-44),(21,-74),(12,-90),(0,-94)],
             [(0,-94),(6,-91),(2,-83),(0,-85)],
             [(19,-96),(36,-93),(56,-80),(74,-58),(82,-39),(77,-29),(67,-25),(74,-36),(69,-51),(50,-75),(33,-90)],
             [(64,-63),(55,-46),(43,-41),(46,-36),(59,-42)],
             [(79,-32),(72,-26),(69,-19),(78,-2),(81,13),(75,27),(60,36),(47,39),(43,31),(52,32),(67,26),(74,15),(72,-4),(64,-21)],
             [(80,22),(80,33),(71,49),(59,56),(45,54),(54,59),(59,62),(46,78),(19,91),(42,86),(63,65),(66,57),(80,47),(85,31)],
             [(24,-49),(13,-39),(5,-30),(0,-28),(0,-18),(12,-25),(20,-36),(26,-41),(28,-28),(20,-23),(30,-23),(31,-12),(24,-7),(30,-7),(25,4),(18,12),(27,8),(34,-1),(37,-21),(31,-38)],
             [(0,-9),(6,-7),(14,0),(14,8),(4,2),(0,1)],
             [(14,48),(20,62),(23,70),(29,78),(18,81),(7,83),(0,83),(0,78),(22,74),(10,51)]
        ]:d.polygon(pts(p), fill=CARMINE)
        for p in [[(0,15),(8,23),(38,47),(18,47),(0,32)],[(19,20),(39,20),(30,30)]]:
            d.polygon(pts(p),fill=WHITE)

def aussie(crown):
    # The Silverstone and Melbourne helmets share an outlined white crown
    # and an azure field. Letterforms near the highest point are reconstructed.
    W,H=crown.size
    overlay=surface(W,H)
    od=ImageDraw.Draw(overlay)
    for y in range(H):
        t=max(0,min(1,(y-66)/568))
        od.line((0,y,W,y),fill=blend("#9fe8ff","#006fcf",t))
    # Tightly-set script in the outline of Australia. Words and fine spacing
    # of the partly concealed upper and side lettering are illustrative.
    words=[
        (432,124,117,29,"crikey!",22),(568,139,116,25,"ripper",72),(430,153,146,27,"good on ya",10),
        (550,177,117,25,"bloody oath",65),(361,193,134,30,"beauty",19),(455,206,116,29,"arvo",-18),
        (612,200,108,24,"mate",74),(401,237,160,27,"fair dinkum",4),(583,254,142,27,"bonza",31),
        (324,219,89,24,"you",30),(272,259,96,27,"little",21),(378,280,162,43,"Aussie",-18),
        (518,275,108,25,"oi oi oi",9),(658,260,114,29,"strewth",61),(255,286,82,27,"too right",24),
        (270,321,135,29,"g'day!",15),(421,322,163,31,"no worries",3),(557,315,117,34,"Straya",-4),
        (669,319,82,36,"MATE",8),(236,365,110,34,"yeah nah",88),(347,362,132,30,"cuppa",12),
        (474,360,124,28,"true blue",-7),(581,360,82,23,"cobber",32),(665,374,133,30,"bloody oath",19),
        (306,399,103,27,"rock on",11),(413,400,110,26,"cracker",7),(529,397,99,30,"larrikin",13),
        (643,416,133,32,"too easy",19),(341,429,140,32,"yewww!",4),(503,438,115,31,"howzat",-21),
        (602,460,110,28,"legend",-12),(569,493,138,27,"barbie",-18),(618,523,80,19,"yep",4),
        (571,548,64,18,"tassie",8)
    ]
    for i,(x,y,w,h,s,a) in enumerate(words):
        label(overlay,x,y,w,h,s,WHITE,("Bradley Hand Bold","Brush Script",NARROW)[i%3],a)
    for x,y,r in [(282,193,15),(344,157,16),(380,87,11),(655,164,12),(718,234,17),(724,366,12),(457,250,19)]:
        od.ellipse((x-r,y-r,x+r,y+r),fill=WHITE)
    mask=Image.new("L",(W,H),0);md=ImageDraw.Draw(mask)
    md.ellipse((134,98,818,733),fill=255)
    # Outer pinstripe, white band and thin red coach line around the letters.
    d=ImageDraw.Draw(crown)
    d.ellipse((119,84,834,746),outline=RED,width=6)
    crown.paste(overlay,(0,0),mask)
    for s in (-1,1):
        d.polygon([(476,2),(476+s*177,2),(476+s*185,94),(476+s*172,151),(476+s*149,113),
                   (476+s*81,106),(476,97)],fill=BLUE)

def number_3(img,cx,cy,scale):
    side=surface(450,225)
    d=ImageDraw.Draw(side)
    points=[(52,64),(80,14),(114,4),(373,4),(409,17),(418,41),(400,77),(377,91),
            (395,107),(396,129),(360,189),(336,201),(45,201),(17,189),(10,172),(37,125),
            (115,125),(109,144),(274,144),(287,119),(145,119),(162,87),(303,87),(318,62),
            (137,62),(129,73),(49,73)]
    for col,width in [(BLACK,28),(RED,19),(WHITE,1)]:
        d.polygon(points,fill=col)
        stripe(d,[*points,points[0]],col,width)
    paste(img,side,cx,cy,414*scale,143*scale)

def badger(dest,cx,cy):
    # Dark nap, a white head stripe, silver chin clasp. A drawn badge is used
    # for the photographed honey badger on the lower rear shell.
    base=surface(378,412)
    d=ImageDraw.Draw(base)
    for s in (-1,1):
        p=lambda seq:[(188+s*x,y) for x,y in seq]
        d.polygon(p([(0,8),(42,13),(91,29),(131,62),(142,94),(137,166),(165,215),
                     (178,296),(176,408),(0,408)]),WHITE)
        d.polygon(p([(0,95),(50,81),(117,80),(126,116),(135,188),(153,230),(165,353),(158,408),(0,408)]),"#111b2a")
        for j in range(52):
            u=j/52.
            x=134*math.sin(u*math.pi*.485)
            y=18+64*u*u
            stripe(d,p([(x,y),(x+9,y+55),(x+5,y+67+(j%3)*4)]),blend("#f8fafa","#c5dbec",u),3)
        d.polygon(p([(30,121),(68,101),(102,111),(91,133),(57,140)]),"#03101f")
        d.ellipse((188+65*s-6,114,188+65*s+6,127),fill=WHITE)
        d.polygon(p([(0,184),(28,178),(75,203),(63,240),(29,257),(0,259)]),"#45617a")
        for i in range(250):
            u=(i+.5)/250
            y=104+242*u
            x=96*math.sin(187*u+3)*math.cos(171*u-4)
            x=18+abs(x)
            a=2.7*math.sin(23*u+4)
            c=blend("#293a47","#657788",.5+.5*math.sin(i*57))
            stripe(d,p([(x,y),(x+12+a,y+8),(x+18+a,y+19)]),c,1)
        for j in range(41):
            x=8+j*2.8
            h=78+14*math.cos(j*.82)
            stripe(d,p([(x,h),(x-2,h+11),(x-12,h+17)]),"#b3c4ca",1)
        d.polygon(p([(0,151),(36,155),(51,168),(46,190),(0,194)]),BLACK)
        stripe(d,p([(3,158),(24,159),(37,165)]),"#304055",4)
        d.ellipse((188+s*87-4,122,188+s*87+4,129),fill=BLACK)
        stripe(d,p([(2,206),(36,220),(64,222)]),DARKBLUE,5)
        for j in range(9):stripe(d,p([(65+j,238),(102+j*4,295+6*j)]),"#283546",3)
    paste(dest,base,cx,cy,360,374)

def graphics(special):
    charcoal=BLUE if special else "#0d1020"
    wrap=surface(4096,1176,charcoal);d=ImageDraw.Draw(wrap)
    def wall(a,h):return (X(a),Y(h))
    def dashed(pts,c,w=1):stripe(d,[wall(*p) for p in pts],c,5*w)
    def fill(pts,c):d.polygon([wall(*p) for p in pts],fill=c)
    def signlogo(s,key,a,h,span,ht,tilt=0,mirror=False,tint=None):
        logo(wrap,key,*wall(s*a,h),span*ANG,ht*5,s*tilt,mirror,tint)
    def lettering(s,a,h,w,size,word,c=WHITE,face=BOLD,tilt=0):
        label(wrap,*wall(s*a,h),w*ANG,size*5,word,c,face,s*tilt)
    if special:
        d.rectangle((0,0,4095,Y(195)),fill=WHITE)
        d.rectangle((0,Y(56),4095,1175),fill=WHITE)
        for h1,h2,col in [(196,197,RED),(201,202,SLIVER)]:
            d.rectangle((0,Y(h2),4095,Y(h1)),fill=col)
    else:
        for sign in (-1,1):dashed([(sign*71,38),(sign*114,51),(sign*168,60),(sign*180,61)],SLIVER,1.2)
        for t in range(121):
            h=194+t/5
            d.line([(0,Y(h)),(4096,Y(h))],fill=blend("#9f886a","#f7f8ef",t/121))
        d.rectangle((0,0,4095,Y(215)),fill=charcoal)
    for s in (-1,1):
        def poly(pts,col):fill([(s*a,h) for a,h in pts],col)
        def trim(pts,col,width):dashed([(s*a,h) for a,h in pts],col,width)
        if special:
            poly([(0,227),(30,227),(34,197),(60,196),(57,208),(34,214),(23,226)],WHITE)
            poly([(0,106),(18,86),(51,88),(64,71),(45,54),(0,40)],WHITE)
            poly([(0,111),(14,104),(42,97),(37,88),(20,81),(0,75)],SKY)
            for j,(a,h,line) in enumerate([(9,97,"Straya"),(10,89,"g'day"),(20,91,"crikey"),(27,94,"mate"),(35,92,"cobber")]):
                lettering(s,a,h,7,4.5,line,WHITE,"Bradley Hand Bold",13*(j%2))
            poly([(4,72),(25,84),(74,92),(40,74),(18,74),(45,55),(27,63),(11,65)],BLUE)
            poly([(10,75),(46,90),(21,81),(33,83),(53,86),(25,78)],LIME)
            poly([(20,75),(33,80),(52,81),(29,77)],RED)
            poly([(29,59),(49,67),(63,83),(98,57),(78,51),(48,53)],BLUE)
            poly([(63,55),(90,40),(122,51),(139,62),(163,68),(180,70),(180,45),(145,39),(106,21),(70,23)],WHITE)
            poly([(103,37),(152,62),(180,65),(180,60),(123,45)],BLUE)
            trim([(107,33),(138,49),(160,56),(180,59)],RED,1.7)
            poly([(99,10),(122,20),(150,32),(180,39),(180,0),(99,0)],"#0a7dcb")
            trim([(99,12),(122,21),(150,32),(180,39)],LIME,2.4)
            for j,(a,h,line) in enumerate([(121,15,"G'day"),(132,17,"Straya"),(144,24,"mate!"),(149,17,"bonza"),(156,29,"oi oi oi")]):
                lettering(s,a,h,9,4.5,line,WHITE,"Bradley Hand Bold",29)
            signlogo(s,"puma",36,35,13,24,mirror=s>0,tint=BLUE)
            lettering(s,61,36,23,4.8,"✕  R I C C I A R D O",BLUE,BOLD,-11)
        else:
            poly([(12,100),(26,94),(29,85),(47,44),(61,39),(80,36),(77,33),(37,34),(23,48)],RED)
            poly([(15,98),(21,87),(34,49),(43,42),(65,41),(71,49),(77,32),(41,29),(28,35),(17,60)],"#b30a14")
            trim([(7,94),(18,90),(29,46),(36,35),(63,35),(82,31),(103,20)],WHITE,1.42)
            poly([(58,35),(72,62),(90,64),(77,33),(66,30)],charcoal)
            poly([(72,12),(84,37),(107,53),(131,57),(176,60),(111,52),(99,16)],SLIVER)
            poly([(112,11),(119,38),(125,45),(138,43),(173,49),(140,40),(124,33)],RED)
            trim([(113,49),(141,49),(178,52)],RED,1.4)
            poly([(114,202),(140,211),(157,213),(180,213),(180,185),(116,184)],charcoal)
            trim([(102,211),(129,214),(180,215)],WHITE,1.5)
            signlogo(s,"puma",32,60,15,24,mirror=s<0,tint=WHITE)
            lettering(s,55,24,20,5.2,"MAX VERSTAPPEN",WHITE,ITALIC,-5)
        # Main side marks measured on opposing elevations and the rear view.
        a=74.9 if special else 76.8
        x,y=wall(s*a,153 if special else 157)
        d.ellipse((x-218,y-239,x+218,y+239),fill=SUN)
        if special:
            d.rectangle((x-256,0,x+255,Y(195)),fill=WHITE)
            trim([(57,197),(107,197)],RED,1)
        signlogo(s,"bull",120.2,158.1 if special else 163.4,75.6,79.9,4.5,s<0)
        signlogo(s,"type",97.35,91.2 if special else 90.7,87.55,52.2,10.0,False,CARMINE)
        # The tall wordmark is cut back by the chin bar.
        if special:
            poly([(30,64),(50,63),(71,39),(97,37),(116,44),(136,52),(137,47),(90,24),(63,26),(36,42)],WHITE)
            trim([(101,33),(139,50),(168,57),(180,59)],RED,1)
            lettering(s,61,35,23,4.8,"x  R I C C I A R D O",BLUE,BOLD,-10)
        else:
            poly([(71,32),(81,40),(89,42),(117,55),(132,57),(103,45),(93,10),(73,11)],SLIVER)
        # Arai panel, signature, visor fastener vicinity.
        badge=surface(330,142,WHITE)
        bd=ImageDraw.Draw(badge)
        bd.ellipse((5,3,325,138),outline=BLACK,width=10,fill=WHITE)
        label(badge,164,56,229,73,"Arai",BLACK,ITALIC)
        label(badge,158,104,124,16,"HELMET",BLACK,BOLD)
        mask=Image.new("L",badge.size,0);ImageDraw.Draw(mask).ellipse((4,3,326,139),fill=255);badge.putalpha(mask)
        paste(wrap,badge,*wall(s*87,26 if special else 23),224,100,s*5)
        signlogo(s,"citrix",53,188.9 if special else 186.5,13.9,7.4,tint=WHITE)
        lettering(s,48,109,11,4.9,"D I T A",WHITE,BOLD,5)
        # The sponsor panel remains upright on both sides.
    if special:
        label(wrap,*wall(0,90),127,30,"GoPro",BLUE,FAT)
        for j,col in enumerate(["#36d6ff","#168be0","#165bcc",WHITE]):
            x,y=wall(0,85);d.rectangle((x-54+j*28,y,x-30+j*28,y+12),fill=col)
    else:
        label(wrap,*wall(0,58.4),328,98,"exact",WHITE,BOLD)
        label(wrap,*wall(0,91),130,32,"JUMBO","#ffc329",FAT)
    # Forehead and rear wrap. Draw rear inscriptions across the UV seam.
    d.polygon([wall(*p) for p in [(-33,217),(-25,233),(0,233),(25,233),(33,217),(25,187),(0,183),(-25,187)]],fill=charcoal)
    logo(wrap,"pair",*wall(0,206.9),412,109)
    for x in (0,4096):
        if special:
            number_3(wrap,x,Y(218.1),.79)
            label(wrap,x,Y(102),301,42,"Straya mate",WHITE,ITALIC)
            badger(wrap,x,Y(44))
        else:
            for offset in (-81,81):
                glyph=[(-63,-34),(-42,-64),(69,-64),(76,-48),(55,-11),(40,-2),
                       (49,12),(25,58),(10,67),(-96,67),(-101,48),(-89,25),
                       (-45,25),(-45,33),(1,33),(10,13),(-30,13),(-16,-14),
                       (24,-14),(33,-32),(-13,-32),(-18,-23),(-66,-23)]
                d.polygon([(x+offset+13+q*.94,Y(187)+v) for q,v in glyph],fill=RED)
            points=[(x+v,Y(h)) for v,h in [(-172,103),(0,65),(172,103),(0,39)]]
            d.polygon(points,fill=WHITE)
            d.polygon([(x+v,Y(h)) for v,h in [(-91,72),(-38,72),(0,62),(38,72),(86,72),(0,51)]],fill=charcoal)
    board=surface(4096,2048,charcoal)
    paste(board,wrap,2048,588)
    crown=surface(952,849,WHITE if special else charcoal)
    if special:aussie(crown)
    else:base33(crown)
    paste(board,crown,480,1612)
    # Visor top tape, tear-off lower border and drink tube label.
    brow=surface(3000,430,"#0e101b")
    logo(brow,"type",1500,133,976,165,tint=CARMINE)
    logo(brow,"aston",1500,311,1541,146,tint=WHITE)
    for s in (-1,1):
        logo(brow,"mobil-colour",1500+s*1092,308,496,187)
    paste(board,brow,2550,1421)
    lip=surface(3000,147,"#0d0f17")
    for s in (-1,1):
        logo(lip,"tag",1500+764*s-215,74,89,87)
        logo(lip,"tagtype",1500+764*s+48,73,411,83,tint=WHITE)
        label(lip,1500+s*1172,75,243,64,"D I T A",SLIVER,BOLD)
    paste(board,lip,2550,1753)
    png(board,"Arai-"+("03" if special else "33"))

for special in (False,True):graphics(special)

