"""Launch RB20 • fabric and vinyl artwork. All input dimensions are millimetres.
The two upper and the two lower elements have independent, continuous printing
coordinates. Island borders are dilated for the mip chain of the in-game mesh.
"""
import math
import numpy as np
from PIL import Image,ImageDraw,ImageFilter

def weave(u,v):
    """2-over-2 twill. Narrow bundles alternate direction under a resin skin."""
    a=(u+v)/3.80
    b=(v-u)/3.80
    group=(np.floor(a)+np.floor(b))%4
    top=group<2
    warp=np.where(top,a,b)
    weft=np.where(top,b,a)
    t=warp-np.floor(warp)
    z=weft-np.floor(weft)
    cross=np.where(group%2==0,z,1-z)
    arch=np.maximum(0,np.sin(np.pi*t))**.41
    crossover=.5-.5*np.cos(np.pi*cross)
    micro=.62*np.cos(t*math.tau*4)+.38*np.cos(t*math.tau*6)
    # Different tow orientations reflect at different angles. No light source
    # or painted white reflection is present in the colour pass.
    value=8.+arch*(12.+34.*top+7.2*crossover+micro*3.8)
    height=arch*(.67+.31*crossover)+.028*micro
    rough=81.-27.*top+14.*(1-arch)+3.5*micro-3.*crossover
    return value,height,rough

def bias(u,v):
    # Bias-cut fabric. Rotate the twill run by 45 degrees to the chord.
    return weave((u+v)*.70710678,(v-u)*.70710678)

def fabric(w,h,mm,sign=1):
    raw=np.empty((h,w,3),dtype=np.uint8)
    for j in range(0,h,128):
        y,x=np.indices((min(h-j,128),w),dtype='f')
        f=bias((x+.5)*mm*sign,(y+j+.5)*mm)[0]
        for i in range(3):raw[j:j+128,:,i]=np.clip(f+i*.62,0,255)
    return Image.fromarray(raw)

def ply_maps(canvas,regions,name,save,raster):
    save(canvas,name)
    size=tuple(s//2 for s in canvas.size)
    channels=np.asarray(canvas.resize(size,Image.Resampling.LANCZOS),dtype=np.float32)
    ink=np.clip((np.max(channels,axis=2)-54)/126,0,1)
    light=np.clip((np.min(channels,axis=2)-62)/135,0,1)
    relief=ink*.078
    rough=93.-10.*ink-6.*light
    metal=49.-36.*ink
    for x,y,w,h,step,sign in regions:
        # Sample the textile at the centres of the normal-map texels.
        j=slice(y//2-4,(y+h)//2+4)
        i=slice(x//2-4,(x+w)//2+4)
        v,u=np.indices(rough[j,i].shape,dtype='f')
        _,warp,fresnel=bias((u-3.5)*2*step*sign,(v-3.5)*2*step)
        mask=1-ink[j,i]
        relief[j,i]+=warp*(.197*mask+.012)
        rough[j,i]=fresnel*mask+(100.-11.*light[j,i])*ink[j,i]
        metal[j,i]=9.+60.*mask
        # Narrow, resin-rich leading radius below the film. The lower
        # roughness reflects the environment instead of baking an edge.
        chord=((v-3.5)*4/h)%1
        edge=np.exp(-((1-chord)/.042)**2)
        rough[j,i]=np.maximum(39,rough[j,i]-edge*30.)
        relief[j,i]*=1.-.42*edge
    save(raster(np.stack([np.full(ink.shape,255,dtype='f'),rough,metal],axis=2)),name+'_MR')
    x=(np.roll(relief,1,1)-np.roll(relief,-1,1))*.76
    y=(np.roll(relief,-1,0)-np.roll(relief,1,0))*.76
    length=np.sqrt(1+x*x+y*y)
    save(raster(np.stack([127.5*(1+x/length),127.5*(1+y/length),127.5*(1+1/length)],axis=2)),name+'_N')

def front_sheet(env,table):
    name='FrontWing'
    bybit,emblem=env['bybit'],env['emblem']
    sheet=Image.new('RGB',(4096,4096),'#19191a')
    regions=[]
    mask=emblem('type').getchannel('A')
    for index,(suffix,word,upper) in enumerate([
            ('R','Red',False),('L','Bull',False),('R','BYBIT',True),('L','BYBIT',True)]):
        sign=1 if suffix=='L' else -1
        w,h=(3656,876) if upper else (3952,1104)
        x=72;y=(24,1160,2296,3204)[index]
        physical=914 if upper else 988
        step=physical/w
        # Narrower tows laid on the swept elements than on the undertray.
        ply_step=step*1.237
        foil=fabric(w,h,ply_step,sign)
        if upper:
            glyph=bybit(1246,645,front=True)
            center=.465
            shear=.081
            mid=.454
        else:
            alpha=mask.crop((0,0,1510,mask.height) if word=='Red' else (1510,0,mask.width,mask.height))
            alpha=alpha.crop(alpha.getbbox())
            glyph=Image.new('RGBA',((1998 if word=='Red' else 2030),988),'#fc100b')
            glyph.putalpha(alpha.resize(glyph.size,Image.Resampling.LANCZOS))
            center=.622 if word=="Red" else .646
            shear=.133 if word=="Red" else .130
            mid=.524 if word=="Red" else .497
        # The slant follows the swept chord. Map each letter continuously
        # through the slots instead of repeating it on every individual flap.
        cx=(.988-center)*1000/step if suffix=='R' else (center-(.074 if upper else 0))*1000/step
        cy=mid*h
        dx=shear*1000/step*sign
        ink=glyph.transform((w,h),Image.Transform.AFFINE,
            (1,-dx/h,glyph.width*.5-cx+dx*.5,0,1,glyph.height*.5-cy),
            Image.Resampling.BICUBIC)
        # The ascender of the lowercase d runs past the second slot.
        # The extension has its own island on the BYBIT element, just inside
        # the central flap bridge. No mirrored letters on the opposite side.
        if suffix=='R' and upper:
            def point(x,v):return (round((.988-x)*1000/step),round(h*(1-v)))
            ImageDraw.Draw(ink).polygon([point(.361,.009),point(.311,.009),point(.284,.244),
                                         point(.327,.27)],fill='#fc100b')
        if suffix=='R' and not upper:
            # Follow the same projected stem right up to the rear edge.
            ImageDraw.Draw(ink).polygon([(2539,0),(2729,0),(2622,225),(2432,225)],fill='#fc100b')
        if not upper:
            # The second element has a steeper chord than the mainplane.
            # Allow more of the small letters to land on this element so
            # the rounded bowls are not hidden in the slot at the joint.
            cuts=[]
            for k in range(49):
                y0=round(k*h/48)
                r=max(0,(y0/h-.054)/.946)
                pull=h*(.094 if word=='Red' else .073)*math.sin(math.pi*r**.80)**2
                cuts.append((y0,y0+pull,dx*pull/h))
            segments=[]
            for (a,aa,xa),(b,bb,xb) in zip(cuts,cuts[1:]):
                segments.append(((0,a,w,b),(xa,aa,xb,bb,w+xb,bb,w+xa,aa)))
            ink=ink.transform((w,h),Image.Transform.MESH,segments,Image.Resampling.BICUBIC)
        # A thin unpainted leading radius separates the bands of text.
        # The split follows the real shingled joint along the span.
        for edge in (h//2,h):
            ImageDraw.Draw(ink).rectangle((0,edge-round((.014 if upper else .008)*h),w,edge-1),fill=(0,0,0,0))
        foil.paste(ink,mask=ink)
        table[('Foil' if upper else 'Main')+suffix]=[x,y,w,h]
        padded=np.pad(np.asarray(foil),((12,12),(12,12),(0,0)),mode='edge')
        sheet.paste(Image.fromarray(padded),(x-12,y-12))
        regions.append((x,y,w,h,ply_step,sign))
    ply_maps(sheet,regions,name,env['save'],env['raster'])

def claro(letters):
    src=Image.new('RGBA',(960,436))
    src.alpha_composite(letters('Claro',796,236,'#f9f9f7','Arial Bold',-11),(8,130))
    d=ImageDraw.Draw(src)
    for a,b in [((675,118),(675,20)),((760,145),(834,54)),((815,212),(937,212))]:
        d.line((a,b),width=38,fill='#f9f9f7')
    return src

def mobil(letters):
    src=Image.new('RGBA',(1320,380))
    for x,y,s,w,h,col in [(4,27,'M',336,332,'#ffffff'),(367,108,'o',278,252,'#ed120e'),
                          (680,25,'bil',616,334,'#ffffff')]:
        src.alpha_composite(letters(s,w,h,col,'Arial Bold',2),(x,y))
    return src

def pegasus(flip):
    # Small flying horse on the outer foot of each endplate.
    art=Image.new('RGBA',(640,418))
    d=ImageDraw.Draw(art)
    for pts in [
        [(166,231),(216,142),(259,110),(290,99),(286,64),(308,94),(336,96),(363,82),(349,110),
         (286,151),(305,172),(441,175),(484,237),(479,251),(426,243),(392,224),(347,226),
         (302,216),(251,249),(206,237),(143,236),(91,275),(28,350),(37,314),(84,252),(143,224)],
        [(237,190),(321,90),(396,31),(362,95),(512,24),(435,99),(626,46),(514,135),(381,175)],
        [(340,170),(469,132),(635,126),(571,158),(384,184)],
        [(390,213),(457,244),(506,287),(563,303),(519,311),(427,274)],
        [(370,218),(432,289),(484,300),(525,361),(496,361),(469,317),(395,301),(336,216)],
        [(171,222),(160,268),(200,296),(194,315),(143,273),(144,219)],
        [(432,180),(497,184),(540,215),(612,215),(582,243),(539,231),(495,207),(463,201)]]:
        d.polygon(pts,fill='#eb1111')
    return art.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if flip else art
