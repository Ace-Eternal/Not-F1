"""Art primitives shared by the racewear, helmet and control-panel atlases."""
from pathlib import Path
from functools import lru_cache
import math, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

SRC = Path(__file__).resolve().parent
ROOT = SRC.parents[1]
DATA = ROOT / "crew"
OUT = DATA / "maps"
OUT.mkdir(parents=True,exist_ok=True)
LZ = Image.Resampling.LANCZOS
BI = Image.Resampling.BICUBIC
WHITE = "#f6f6f3"
RED = "#fa2418"
NAVY = "#0b1022"
YELLOW = "#ffce0b"
BLACK = "#0b0b0f"
BOLD = "Arial Bold"
NARROW = "Arial Narrow Bold"
FAT = "Arial Black"
ITALIC = "Arial Bold Italic"

@lru_cache(None)
def font(face,size):
    folder=Path("/System/Library/Fonts/Supplemental")
    path=folder/(face+".ttf")
    if not path.exists():
        path=Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
    return ImageFont.truetype(str(path),round(size))

def surface(w,h,bg=None):
    return Image.new("RGBA",(round(w),round(h)),bg or (0,0,0,0))

def paste(dest,piece,x,y,w=None,h=None,angle=0,mirror=False):
    if w is not None or h is not None:
        if not w:w=piece.width*h/piece.height
        if not h:h=piece.height*w/piece.width
        piece=piece.resize((max(1,round(w)),max(1,round(h))),LZ)
    if mirror: piece=ImageOps.mirror(piece)
    if angle:piece=piece.rotate(angle,resample=BI,expand=True)
    pos=(round(x-piece.width/2),round(y-piece.height/2))
    if dest.mode=="RGBA":dest.alpha_composite(piece,pos)
    else:dest.paste(piece,pos,piece.getchannel("A"))

def label(dest,x,y,w,h,s,colour=WHITE,face=BOLD,angle=0,border=0,stroke=BLACK):
    f=font(face,156)
    box=f.getbbox(str(s),stroke_width=border)
    piece=surface(box[2]-box[0]+10,box[3]-box[1]+10)
    ImageDraw.Draw(piece).text((5-box[0],5-box[1]),str(s),font=f,fill=colour,stroke_width=border,stroke_fill=stroke)
    paste(dest,piece,x,y,w,h,angle)

def rgb(hexcolour):
    return tuple(bytes.fromhex(hexcolour.lstrip("#")))

@lru_cache(None)
def mark(k):
    """Re-use only outlines distributed with the author mesh and project."""
    if k in ("bull","pair","type"):
        return Image.open(DATA/"marks"/(k+".png")).convert("RGBA")
    if k=="esso":
        t=surface(520,330);d=ImageDraw.Draw(t)
        for a,col in ((1,WHITE),(9,"#153e95"),(26,WHITE)):
            d.ellipse([a,a,519-a,329-a],fill=col)
        label(t,260,164,361,153,"Esso","#ee3324",FAT)
        return t
    if k=="mobil-colour":
        t=surface(660,198,WHITE)
        for x,w,s,c in [(122,170,"M","#17306c"),(264,99,"o","#e2221b"),(408,171,"bil","#17306c")]:
            label(t,x,111 if s=="o" else 94,w,98 if s=="o" else 138,s,c,FAT)
        ImageDraw.Draw(t).rectangle([515,20,641,178],fill=BLACK)
        label(t,579,97,78,140,"1",WHITE,FAT)
        return t
    atlas=ImageOps.flip(Image.open(ROOT/"original/maps/25.png").convert("RGBA"))
    # Windows are expressed in the 1536 px survey plate of the 4096 px decal map.
    left,top,right,bottom={
        "aston":(810,900,1419,989),"wing":(489,7,908,112),"tag":(110,449,339,644),
        "tagtype":(940,766,1490,854),"puma":(909,1383,1054,1499),"mobil":(645,231,866,289),
        "citrix":(638,338,873,441),"att":(115,900,297,963),"pirelli":(636,496,878,556),
        "rauch":(387,291,566,367),"wings":(1022,663,1155,728)
    }[k]
    t=atlas.crop(tuple(round(q*atlas.width/1536) for q in (left,top,right,bottom)))
    t=ImageOps.flip(t)
    if k in ("tag","att"):t=t.rotate(180)
    return t.crop(t.getchannel("A").getbbox())

def logo(dest,k,x,y,w,h=None,angle=0,mirror=False,tint=None):
    m=mark(k)
    if tint:
        solid=surface(*m.size,tint);solid.putalpha(m.getchannel("A"))
        if k=="tag":
            a=np.asarray(m)
            solid.putalpha(Image.fromarray(np.where(a[:,:,:3].min(-1)>129,a[:,:,3],0).astype("u1")))
        m=solid
    paste(dest,m,x,y,w,h,angle,mirror)

def stripe(d,pts,c,w):
    d.line([(int(round(x)),int(round(y))) for x,y in pts],fill=c,width=round(w),joint="curve")

def stroke(d,pts,c,w):
    d.polygon([(int(round(x)),int(round(y))) for x,y in pts],fill=c)
    if w:stripe(d,[*pts,pts[0]],c,w)

def blend(a,b,u):
    return tuple(round(x+(y-x)*u) for x,y in zip(rgb(a),rgb(b)))

def cubic(a,b,c,d,n=35):
    p,q,r,s=np.array([a,b,c,d])
    return [tuple(p*(1-u)**3+q*(3*u*(1-u)**2)+r*(3*u*u*(1-u))+s*u**3) for u in np.linspace(0,1,n)]

def normal(height,gain):
    gy,gx=np.gradient(height)
    v=np.stack((-gain*gx,gain*gy,np.ones_like(gx)),axis=-1)
    v/=np.linalg.norm(v,axis=-1,keepdims=True)
    return Image.fromarray(np.rint(v*127.5+127.5).clip(0,255).astype("u1"))

def png(im,file):
    im.convert("RGB").save(OUT/(file+".png"),compress_level=5)

