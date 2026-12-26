from PIL import Image,ImageDraw
from pathlib import Path
import sys,math,os
from timeline import cuts
D=Path(__file__).resolve().parents[1]
src=D/'review'
files=[p for name in (sys.argv[1:] or cuts) for p in sorted(src.glob(name+'-*.jpg'))]
w=int(os.getenv('W','480'));h=round(w*1608/3840);n=int(os.getenv('N',3))
if files:
 out=Image.new('RGB',(w*n,(h+18)*math.ceil(len(files)/n)),(21,23,25));box=ImageDraw.Draw(out)
 for j,p in enumerate(files):
  x,y=(j%n)*w,(j//n)*(h+18)
  out.paste(Image.open(p).resize((w,h),Image.Resampling.LANCZOS),(x,y));box.text((x+5,y+h+2),p.stem)
 out.save(src/'sheet.jpg',quality=95)
