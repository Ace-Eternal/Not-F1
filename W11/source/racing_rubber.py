"""Procedural material master for both single-seaters. Heights below have
physical scale. A full revolution has unique shoulder marks, with periodic U.
Run standalone to regenerate just the 6 rubber maps per car.
"""
from pathlib import Path
import importlib.util
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

TAU=math.tau

def ramp(x):
    x=np.clip(x,0,1)
    return x*x*(3-2*x)

def raster(a):
    return Image.fromarray(np.clip(np.rint(a),0,255).astype('uint8'))

def relief(h,dx,dy):
    # Height and sample pitches in mm. OpenGL +V is up the PNG.
    x=(np.roll(h,1,1)-np.roll(h,-1,1))/(2*dx)
    y=(np.roll(h,-1,0)-np.roll(h,1,0))/(2*dy)
    d=127.5/np.sqrt(1+x*x+y*y)
    return raster(np.stack([127.5+x*d,127.5+y*d,127.5+d],axis=-1))

def field(rng,w,h):
    def sample(nx,ny):
        # Extend noise by wrapping complete cells, then crop at a fractional
        # sample position. Both the slope and value agree across the UV seam.
        noise=rng.standard_normal((ny,nx),dtype='f')
        a=Image.fromarray(np.pad(noise,2,mode='wrap'))
        return np.asarray(a.resize((w,h),Image.Resampling.BICUBIC,box=(2,2,nx+2,ny+2)))
    return sample

def contact_band(paint,modern):
    w,h=4096,768
    rng=np.random.default_rng(2441 if modern else 2044)
    noise=field(rng,w,h)
    y,x=np.indices((h,w),dtype='f')
    angle=x*TAU/w
    t=y/h
    cotton=noise(16,32)
    drag=noise(74,209)
    grit=noise(w,h)
    warp=t+.0038*noise(21,31)+.0018*np.sin(6*angle+.4)+.0009*drag
    edge=np.abs(warp-.5)*2
    shoulder=ramp((edge-.54)/.39)
    contact=1-ramp((edge-.62)/.22)
    polish=np.exp(-((edge-.59-.027*cotton)*15)**2)
    brush=noise(55,657)
    torn=noise(229,479)
    fine=noise(543,724)
    film=noise(26,101)
    # Lateral shearing creates wavy streaks and dense bands of rolled rubber.
    wave=np.sin(warp*851+1.4*film+1.7*drag)*.54+np.sin(warp*456+cotton*1.2)*.34
    raised=ramp((.67*torn+.61*fine+.44*film+.35*drag+.22*grit-.94)*1.66)
    rubber=raised*(.42+.83*shoulder+.64*polish)
    void=ramp((-1.39-grit-.64*torn)*1.94)
    # Torn flakes and elongated slivers, scattered sparsely across the central
    # contact patch. A second population collects at the edges of the belt.
    deposits=Image.new('L',(w,h));scratches=deposits.copy()
    A=ImageDraw.Draw(deposits);B=ImageDraw.Draw(scratches)
    for j in range(1690):
        u=rng.uniform(0,w)
        v=rng.uniform(.045,.955) if j%4==0 else .5+rng.choice((-1,1))*np.clip(rng.normal(.368,.049),.185,.474)
        v*=h
        a=rng.normal(0,.37)+np.sign(v-h/2)*.14
        l=min(22.,1.3+rng.lognormal(1.06,.67));r=min(3.6,l*rng.uniform(.107,.41))
        if j%13==0:l*=1.77
        for u0 in (u,u-w if u>w/2 else u+w):
            vertices=[]
            for k in range(11):
                b=k*TAU/11
                dx=l*math.cos(b)*rng.uniform(.65,1.1)
                dy=r*math.sin(b)*rng.uniform(.48,1.2)+.09*dx*dx/l
                vertices.append((u0+dx*math.cos(a)-dy*math.sin(a),v+dx*math.sin(a)+dy*math.cos(a)))
            A.polygon(vertices,fill=int(rng.uniform(71,251)))
    for j in range(870):
        u=rng.uniform(0,w);v=rng.uniform(.045,.955)*h
        dx=rng.uniform(3.,56.)*(2.6 if j%13==1 else 1.)
        dy=dx*rng.normal(0,.155)
        c=int(rng.uniform(68,254))
        for du in (0,-w):
            B.line((u+du,v,u+du+dx*.45,v+dy*.62+rng.uniform(-1,1),u+du+dx,v+dy),fill=c,width=1+j%5//4)
    flakes=np.asarray(deposits.filter(ImageFilter.GaussianBlur(.48)),'f')/255.
    score=np.asarray(scratches.filter(ImageFilter.GaussianBlur(.51)),'f')/255.
    # Minute mould witness lines. No drainage channels on this dry compound.
    joint=0
    for k in [.074,.481,.923]:
        d=t-k-.00113*np.sin(3*angle+k*31)-.00081*np.cos(19*angle+.1)
        joint+=np.exp(-(d*847)**2)
    # Three broad scuffed areas pass the eye in different phases on each corner.
    patches=ramp((noise(8,17)*.83+cotton*.37+film*.27-.2)*.81)
    grain=.71*brush+.51*wave+.36*drag+.46*torn
    albedo=43+grain*4.45+grit*2.83+cotton*1.55+film*2.01-5.7*shoulder+4.4*contact+polish*3.3
    albedo+=patches*5.7-10.5*rubber-12*flakes+score*18-void*13+joint*7
    albedo+=flakes*(grit*4+fine*3)
    if getattr(paint,"SIDEWALL_INK",None):albedo=albedo*.685-14*joint
    paint.save(raster(np.stack([albedo*.969,albedo,albedo*1.047+1.15],axis=-1)),'Slick')
    surface=(.034*grit+.026*fine+.026*brush+.04*drag+.028*wave+.044*film
             +rubber*.248+flakes*(.622+.085*torn)-score*.111-void*.117+joint*.085)
    relief_map=relief(surface,TAU*(360 if modern else 335)/w,354/h)
    paint.save(relief_map,'Slick_N')
    rough=133.+9.3*grain+5.4*grit+6.1*film+7.2*shoulder-16.3*polish-12*contact
    rough+=14*patches+24*rubber+31*flakes+12*void-9.8*score-9*joint
    if getattr(paint,'compoundStencil',None):rough-=16
    paint.save(raster(rough).convert('RGB'),'Slick_R')

def sidewall(paint,modern):
    n=2048
    rng=np.random.default_rng(711 if modern else 441)
    noise=field(rng,n,n)
    y,x=np.indices((n,n),dtype='f')-n*.5
    r=np.hypot(x,y)
    theta=np.arctan2(x,-y)
    start=699 if modern else 552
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
    launch=getattr(paint,'compoundStencil',None) is not None
    if launch:
        ink=paint.compoundStencil(arc)
    else:
        film=Image.new('L',(n,n))
        d=ImageDraw.Draw(film)
        for center in (0,180):
            d.arc((93,93,n-93,n-93),center-44,center+44,fill=255,width=59 if modern else 57)
        ink=np.array(film)
        arc(ink,paint.pirelli(1038 if modern else 1052,149 if modern else 175,'white'),0,886 if modern else 875)
        arc(ink,paint.letters('P ZERO',1122 if modern else 1186,123 if modern else 148,'white','Arial Black',61,.33),math.pi,890 if modern else 873)
    ink=ink.astype('f')/255
    stamp=np.zeros((n,n),'uint8')
    labelR=801 if modern else 736
    for words,phi,rad,width,height in [
        ('P ZERO   •   RADIAL   •   TUBELESS',1.57,labelR,631,22 if modern else 28),
        ('P I R E L L I    •    M O T O R S P O R T',-1.57,labelR,711,21 if modern else 26),
        ('FORMULA 1     •    18"   2024' if modern else 'FORMULA 1     •    13"   2020',0,766 if modern else 709,527,22),
        ('P    C 3    2 0 2 4' if modern else 'P    C 2    2 0 2 0',math.pi,777 if modern else 684,303,20),
        ('R A C I N G',2.353,782 if modern else 698,186,21),
        ('ROTATION',-2.357,782 if modern else 698,172,21),
        ('S L I C K',-.767,789 if modern else 691,136,20)]:
        arc(stamp,paint.letters(words,width,height,'white','Arial Bold',15),phi,rad)
    if not modern:
        arc(stamp,paint.letters('H A R D',208,31,'white','Arial Black',22),1.57,655)
        arc(stamp,paint.letters('R A D I A L   C O N S T R U C T I O N',473,20,'white','Arial Bold',26),-1.57,657)
    stud=Image.new('L',(n,n));d=ImageDraw.Draw(stud)
    def pt(a,b):return (1024+math.sin(a)*b,1024-math.cos(a)*b)
    # Embossed vents, radial hatching at the base and raised registration dots.
    base=747 if modern else 615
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
    if not modern:
        ribs+=.22*np.exp(-((r-760)/2)**2)+.12*np.exp(-((r-628)/1.8)**2)
    fine=noise(n,n);compound=noise(127,127);coarse=noise(17,17)
    ridges=np.sin(r*1.66+.24*compound)*.66+np.cos(r*2.21)*.26
    abrasion=ramp((fine*.74+compound*.34+coarse*.51-1.45)*1.34)
    scrub=ramp((noise(49,49)+.4*compound+.25*fine-.9)*.93)
    albedo=42.5+coarse*2.3+compound*1.45+fine*2.04+1.95*ridges+1.75*np.cos(r*.058)-4.2*scrub
    albedo+=9*ribs+8*hatch+22*typeface-8*np.exp(-((r-(start+21))/11)**2)+3*abrasion
    if launch:albedo*=.83
    col=np.stack((albedo*.95,albedo,albedo*1.046+1.8),axis=-1)
    pigment=np.array(getattr(paint,'SIDEWALL_INK',(254.,32.,52.) if modern else (232.,233.,235.)),dtype='f')
    binder=ink*(1-.21*abrasion-.081*scrub-.021*compound-.018*fine)
    col+=binder[:,:,None]*(pigment-col)
    # A short tyre identification strip lies entirely within the rendered
    # annulus. Reserve a gap between the raised text and the shoulder stripe.
    tag=Image.new('RGBA',(148,36),(211,208,183,254));d=ImageDraw.Draw(tag)
    for i in range(7,141,3):
        d.line((i,4,i,26-int(rng.integers(0,3))),fill='#101318',width=int(rng.integers(1,4)))
    d.line((6,30,142,30),fill='#282826',width=1)
    phi=.828;rad=819 if modern else 790
    good=(np.abs(theta-phi)<.089)&(np.abs(r-rad)<17.6)
    col[good]=np.asarray(tag)[(rad+18-r[good]).astype(int),((theta[good]-phi)*rad+74).astype(int),:3]*.78
    # Balance witness and the paint pencil check at the valve station.
    pen=Image.new('L',(n,n));d=ImageDraw.Draw(pen)
    for angle,ra,rb in [(-.877,944,973),(-.869,948,972),(-.854,947,971),(2.339,810,847)]:
        d.line([pt(angle+rng.normal(0,.0014),k) for k in range(ra,rb,3)],fill=228,width=5)
    pencil=np.asarray(pen,'f')/255.*np.clip(.82-.49*abrasion+.12*fine,0,1)
    col+=pencil[:,:,None]*(np.array([233,215,174],'f')-col)
    for angle,color in [(-.638,[212,164,51]),(2.277,[193,196,184])]:
        col[((theta-angle)*812)**2+(r-(816 if modern else 790))**2<87]=color
    col=41+(col-41)*zone[:,:,None]
    paint.save(raster(col),'Sidewall')
    h=(ribs+.39*typeface+.23*hatch+.063*ink+.011*ridges+.0088*fine+.014*compound-.036*scrub+.055*good)*zone
    # A small gaussian roll-off rounds the mould relief without blurring ink.
    raised=np.asarray(raster((h+.18)*290).filter(ImageFilter.GaussianBlur(.64)),'f')/290
    pitch=(344.5 if modern else 319.5)/1024
    paint.save(relief(raised,pitch,pitch),'Sidewall_N')
    rough=135+zone*(11*ink-13*typeface-19*ribs-9*hatch+8*scrub+5*coarse+3*fine+5*np.cos(r*.063)-17*good)
    paint.save(raster(rough).resize((1024,1024),Image.Resampling.LANCZOS).convert('RGB'),'Sidewall_R')

def make(paint,modern):
    sidewall(paint,modern)
    contact_band(paint,modern)

def paint_module(car):
    import sys
    root=Path(__file__).resolve().parents[2]
    source=root/car/'source'
    sys.path.insert(0,str(source))
    try:
        spec=importlib.util.spec_from_file_location('paint',source/'paint.py')
        paint=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(paint)
        if car=='RB20':
            # Use the same shoulder stencil as a full paint.py rebuild.
            spec=importlib.util.spec_from_file_location('wheel_ink',source/'rubber.py')
            ink=importlib.util.module_from_spec(spec)
            spec.loader.exec_module(ink)
            if hasattr(ink,'compoundStencil'):
                ink.__dict__.update({k:v for k,v in vars(paint).items() if not k.startswith('__')})
                paint.compoundStencil=ink.compoundStencil
        return paint
    finally:
        sys.path.pop(0)

if __name__=='__main__':
    for car in ['RB20','W11']:
        make(paint_module(car),car=='RB20')
