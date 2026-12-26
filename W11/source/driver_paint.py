"""Original glove cut patterns. The inner seam lies at the two atlas edges."""
def driverAtlas(env):
    globals().update({k:v for k,v in env.items() if not k.startswith('__')})
    ww,hh=1024,2048
    atlas=Image.new('RGB',(2048,2048))
    heights=Image.new('L',(2048,2048))
    for sid in range(2):
        ink='#141c23';sea='#00cec1';light='#e7e8e5';reinforce='#333943'
        sheet=Image.new('RGB',(ww,hh),ink);d=ImageDraw.Draw(sheet)
        high=Image.new('L',(ww,hh),88);e=ImageDraw.Draw(high)
        def patch(pts,colour,h=116):
            d.polygon(pts,fill=colour);e.polygon(pts,fill=h)
        def line(pts,colour,width=5,h=135):
            d.line(pts,fill=colour,width=width,joint='curve')
            e.line(pts,fill=h,width=width,joint='curve')
        def seam(pts,bright=True):
            line(pts,'#939895' if bright else '#0c121a',10,58)
            for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
                n=max(1,round(math.hypot(x1-x0,y1-y0)/12))
                for j in range(n):
                    p=lambda t:(mix(x0,x1,t/n),mix(y0,y1,t/n))
                    line([p(j),p(j+.64)],'#f5f5ef' if bright else '#606771',4,159)
        # Reinforced back and sidewalls. Perforated suede on the palm.
        for y in range(0,1400,19):
            for x in range((y//19%2)*8,1024,16):
                d.ellipse((x,y,x+5,y+6),fill='#090e12');e.ellipse((x,y,x+5,y+6),fill=26)
        patch([(0,1410),(ww,1410),(ww,hh),(0,hh)],light)
        patch([(173,1412),(96,1112),(149,866),(264,745),(202,505),(232,124),(335,0),(697,0),(801,126),(834,454),(744,728),(865,897),(923,1105),(850,1414)],light)
        for sign in (-1,1):
            def mirror(points):return [(512+sign*x,y) for x,y in points]
            wide=mirror([(220,0),(270,180),(232,432),(182,650),(243,902),(265,1090),(194,1370),(207,2048)])
            seam(wide)
            line([(x+sign*12,y) for x,y in wide],sea,12)
            line([(x+sign*25,y) for x,y in wide],ink,8,80)
            line([(x+sign*33,y) for x,y in wide],reinforce,5,145)
            # Stacked flex strips, widening under the metacarpals.
            patch(mirror([(172,189),(230,158),(200,476),(129,650),(141,546)]),ink)
            for j in range(5):
                y=213+j*49
                line(mirror([(198-j*8,y),(132-j*6,y+43),(99-j*4,y+53)]),reinforce,17)
                line(mirror([(192-j*8,y-6),(132-j*6,y+36)]),'#49545a',4)
            line(mirror([(93,536),(85,591),(141,674)]),sea,12)
            seam(mirror([(150,1597),(164,1680),(145,1778),(151,2048)]))
            for x in [252,273,295]:
                seam(mirror([(x,1425),(x+28,1708),(x+17,1978)]))
        # Neoprene wrist and gauntlet opening, with raised binding.
        for y0,y1,hue in [(562,703,ink),(591,614,sea),(632,668,reinforce),(1241,1288,sea),
                          (1289,1360,ink),(1360,1380,'#bcc1c1'),(1395,1422,ink),
                          (1594,1610,sea),(1611,1676,ink)]:
            patch([(0,y0),(1023,y0),(1023,y1),(0,y1)],hue,131)
        for y in [569,695,1300,1347,1410,1620,1666]:seam([(0,y),(1023,y)],False)
        for y in [706,717,1373,1434,1584,1690]:seam([(0,y),(1023,y)])
        for x in range(0,1024,11):
            line([(x,629),(x+5,660)],'#242931',4,73)
        # Woven label at the knuckles. No portrait or likeness is used.
        paste(sheet,number(148,110,ink,sea,'#354248'),512,352)
        label(sheet,'AMG',512,464,108,25,ink,'Arial Black',4,.19)
        if not sid:
            # A printed chronograph, under the yarn texture.
            patch([(0,916),(1023,916),(1023,1046),(0,1046)],ink,118)
            for y in [927,1039]:seam([(0,y),(1024,y)],False)
            for x in range(28,1010,33):
                line([(x,940),(x-9,971),(x,1023)],'#242931',13,122)
            wt=Image.new('RGBA',(630,630));pen=ImageDraw.Draw(wt)
            for y in [197,383]:
                pen.rounded_rectangle((510,y,596,y+40),8,fill='#576170',outline='#12171c',width=6)
            pen.rounded_rectangle((537,275,615,347),12,fill='#41474d',outline=ink,width=5)
            for i in range(8):
                pen.line((564+i*6,282,565+i*6,340),fill='#aeb4bd',width=2)
            for r,col in [(267,ink),(256,'#5b6268'),(249,'#a9acad'),(243,'#292f36'),(235,'#0d151d'),(217,'#141f2a')]:
                pen.ellipse((305-r,312-r,305+r,312+r),fill=col)
            def at(a,t,cx=305,cy=312):return cx+t*sin(a),cy-t*cos(a)
            for j in range(60):
                a=j*PI/30
                pen.line((at(a,196 if j%5==0 else 211),at(a,226)),fill='#f0f4ec',width=10 if j%5==0 else 4)
                if not j%5 and j not in (0,15,30,45):
                    label(wt,str(j//5),*at(a,168),27 if j<50 else 47,38,SNOW)
            for x,y in [(305,192),(187,312),(305,428)]:
                pen.ellipse((x-54,y-54,x+54,y+54),fill='#172334',outline='#c1c5c9',width=5)
                for j in range(20):
                    pen.line((at(j*PI/10,40,x,y),at(j*PI/10,49,x,y)),fill=SNOW,width=3)
                pen.line((x,y,x-14,y-33),fill='#ff3846',width=7)
            label(wt,'IWC',422,291,114,44,SNOW,'Times New Roman',6)
            label(wt,'SCHAFFHAUSEN',422,332,127,11,SNOW)
            for a,l,w,c in [(-1.12,119,16,SNOW),(.96,177,11,SNOW),(2.83,186,5,'#e73549')]:
                pen.line((at(a,-18),at(a,l)),fill=c,width=w)
            pen.ellipse((294,301,316,323),fill=SNOW)
            paste(sheet,wt.resize((234,337),Image.Resampling.LANCZOS),512,983)
        else:
            badge(d,512,902,77,ink,True,'#969fa3')
            paste(sheet,amg(295,59),512,1045)
            label(sheet,'PETRONAS',512,1116,289,51,ink,'Arial Black',8)
        label(sheet,'P  /  44',512,1475,166,37,'#3e4146','Arial Black',5)
        for i in range(4):line([(423+i*44,1522),(444+i*44,1522)],sea,6)
        atlas.paste(sheet,(sid*1024,0));heights.paste(high,(sid*1024,0))
    a=np.asarray(atlas,dtype=np.float32)
    x,y=np.meshgrid(np.arange(2048,dtype='f'),np.arange(2048,dtype='f'))
    noise=np.random.default_rng(1979).standard_normal(x.shape,dtype=np.float32)
    thread=np.sin(x*PI/2)*np.cos(y*PI/3)+.55*np.sin((x+y)*PI/3)
    luma=np.asarray(heights.filter(ImageFilter.GaussianBlur(2.2)),dtype='f')
    shade=np.clip((luma-100)*.002+1,.76,1.035)
    j=np.clip(shade+thread*.042+noise*.025-.032,.64,1.19)
    save(raster(a*j[:,:,None]),'Nomex44')
    save(normal(.021*thread+.007*noise+luma*.0043,.92),'Nomex44_N')
    save(raster(176+thread*6+.54*(luma-95)+noise*4).resize((1024,1024),Image.Resampling.LANCZOS).convert('RGB'),'Nomex44_R')
    # Alcantara side pads use a short, irregular nap.
    y,x=np.indices((512,512),dtype='f')
    p=np.random.default_rng(8).standard_normal(x.shape,dtype=np.float32)
    k=p*4.6+.86*np.roll(p,1,0)+np.sin((x-y)*PI/2)
    save(raster(np.stack([k+36,k+38,k+44],axis=2)),'Microfibre')
    save(normal(p*.12,.44),'Microfibre_N')
    save(raster(k*1.2+193).convert('RGB'),'Microfibre_R')
