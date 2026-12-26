from math import tau as TAU
from racing_rubber import field,ramp,raster,relief
import numpy as np, math
from PIL import Image,ImageDraw,ImageFilter
def sidewall(paint):
    n=2048
    rng=np.random.default_rng(421)
    noise=field(rng,n,n)
    y,x=np.indices((n,n),dtype='f')-n*.5
    r=np.hypot(x,y)
    theta=np.arctan2(x,-y)
    start=520
    zone=ramp((r-start+14)/8)*(1-ramp((r-986)/15))
    def arc(layer,mask,phi,rad):
        """Wrap the ink and raised mould text with identical polar sampling."""
        src=np.asarray(mask.getchannel('A'))
        h,w=src.shape
        delta=(theta-phi+math.pi)%TAU-math.pi
        a=delta*rad+w*.5;b=rad+h*.5-r
        good=(a>=0)&(a<w)&(b>=0)&(b<h)
        v=src[b[good].astype(int),a[good].astype(int)]
        layer[good]=np.maximum(layer[good],v)
    ink=np.zeros((n,n),'uint8')
    edge=ink.copy()
    mask=paint.letters('AVON',865,174,'white','Arial Black',18,.095)
    arc(ink,mask,math.pi/2,805)
    arc(edge,paint.outlined(mask,7,'white'),math.pi/2,805)
    ink=ink.astype('f')/255
    stamp=np.zeros((n,n),'uint8')
    for words,phi,rad,width,height in [
        ('AVON  RACING   •   MADE IN ENGLAND',-1.62,757,574,18),
        ('FOR COMPETITION USE ONLY',-1.62,729,524,17),
        ('RADIAL    •    TUBELESS',-1.62,701,391,16),
        ('ROTATION  ›››',.743,688,201,17),
        ('E N G L A N D',-.369,699,174,18)]:
        arc(stamp,paint.letters(words,width,height,'white','Arial Bold',15),phi,rad)
    stud=Image.new('L',(n,n));d=ImageDraw.Draw(stud)
    def pt(a,b):return (1024+math.sin(a)*b,1024-math.cos(a)*b)
    # Embossed vents, radial hatching at the base and raised registration dots.
    base=588
    for i in range(456):
        a=i*TAU/456
        d.line((pt(a,base-13),pt(a+.006,base+4+(i%12==1)*6)),fill=159 if i%3 else 202,width=2)
    for i in range(72):
        a=i*TAU/72+.02
        for rad in (966,base-19):
            cx,cy=pt(a,rad);d.ellipse((cx-2,cy-2,cx+2,cy+2),fill=233)
    typeface=stamp.astype('f')/255
    hatch=np.asarray(stud,'f')/255
    ribs=np.zeros_like(r)
    for radius,ht,spread in [(start+10,.5,2.4),(base-24,.33,1.9),(base+7,.37,1.75),
                            (base+11,.15,1.),(951,.16,1.1),(958,.22,1.6),(978,.31,1.51)]:
        ribs+=ht*np.exp(-((r-radius)/spread)**2)
    ribs+=.22*np.exp(-((r-760)/2)**2)+.12*np.exp(-((r-628)/1.8)**2)
    fine=noise(n,n);compound=noise(127,127);coarse=noise(17,17)
    ridges=np.sin(r*1.66+.24*compound)*.66+np.cos(r*2.21)*.26
    abrasion=ramp((fine*.74+compound*.34+coarse*.51-1.45)*1.34)
    scrub=ramp((noise(49,49)+.4*compound+.25*fine-.9)*.93)
    albedo=42.5+coarse*2.3+compound*1.45+fine*2.04+1.95*ridges+1.75*np.cos(r*.058)-4.2*scrub
    albedo+=9*ribs+8*hatch+22*typeface-8*np.exp(-((r-(start+21))/11)**2)+3*abrasion
    col=np.stack((albedo*.95,albedo,albedo*1.046+1.8),axis=-1)
    col[edge>0]=col[edge>0]*.35+np.array([196.,181.,155.])
    pigment=np.array([127.,32.,24.],dtype='f')
    binder=ink*(1-.21*abrasion-.081*scrub-.021*compound-.018*fine)
    col+=binder[:,:,None]*(pigment-col)
    # A short tyre identification strip lies entirely within the rendered
    # annulus. Reserve a gap between the raised text and the shoulder stripe.
    tag=Image.new('RGBA',(148,36),(211,208,183,254));d=ImageDraw.Draw(tag)
    for i in range(7,141,3):
        d.line((i,4,i,26-int(rng.integers(0,3))),fill='#101318',width=int(rng.integers(1,4)))
    d.line((6,30,142,30),fill='#282826',width=1)
    phi=.828;rad=748
    good=(np.abs(theta-phi)<.089)&(np.abs(r-rad)<17.6)
    col[good]=np.asarray(tag)[(rad+18-r[good]).astype(int),((theta[good]-phi)*rad+74).astype(int),:3]*.78
    # Balance witness and the paint pencil check at the valve station.
    pen=Image.new('L',(n,n));d=ImageDraw.Draw(pen)
    for angle,ra,rb in [(-.877,944,973),(-.869,948,972),(-.854,947,971),(2.339,810,847)]:
        d.line([pt(angle+rng.normal(0,.0014),k) for k in range(ra,rb,3)],fill=228,width=5)
    pencil=np.asarray(pen,'f')/255.*np.clip(.82-.49*abrasion+.12*fine,0,1)
    col+=pencil[:,:,None]*(np.array([233,215,174],'f')-col)
    for angle,color in [(-.638,[212,164,51]),(2.277,[193,196,184])]:
        col[((theta-angle)*812)**2+(r-(790))**2<87]=color
    col=41+(col-41)*zone[:,:,None]
    inner=r<481
    col[inner]=np.stack((albedo*.94,albedo*.96,albedo),-1)[inner]
    zone=np.where(inner,1,zone)
    paint.save(raster(col),'Sidewall')
    h=(ribs+.39*typeface+.23*hatch+.063*ink+.011*ridges+.0088*fine+.014*compound-.036*scrub+.055*good)*zone
    # A small gaussian roll-off rounds the mould relief without blurring ink.
    raised=np.asarray(raster((h+.18)*290).filter(ImageFilter.GaussianBlur(.64)),'f')/290
    pitch=(339)/1024
    paint.save(relief(raised,pitch,pitch),'Sidewall_N')
    rough=135+zone*(11*ink-13*typeface-19*ribs-9*hatch+8*scrub+5*coarse+3*fine+5*np.cos(r*.063)-17*good)
    paint.save(raster(rough).resize((1024,1024),Image.Resampling.LANCZOS).convert('RGB'),'Sidewall_R')

