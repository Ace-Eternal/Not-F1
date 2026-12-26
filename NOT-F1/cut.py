import cv2 as cv,numpy as np,json,subprocess,bisect
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
D=Path(__file__).resolve().parent;F=D/'rough';P=D.parent/'Pursuit/proxy'
cv.setNumThreads(4)
shots=[0,4,7,11,14,18,21,23,25,27,29,31,34,37,39,41,43,45,47,48,52,56,60,61,65,68,71,73,76,79,82,85,87,90,92,93,97,100,103,105]
ids=json.loads((D/'ids.json').read_text())
files={int(p.stem[1:])-1:p for k in 'hrz' for p in sorted(F.glob('*.jpg')) if p.name.startswith(k)}
for n,i in enumerate(ids):
 path=F/f'm{n+1:04d}.jpg'
 if path.exists():files[i-1]=path
@lru_cache(12)
def read(p):
 im=cv.imread(str(p));assert im is not None,p
 return cv.resize(im,(640,268),interpolation=cv.INTER_AREA)
X,Y=np.meshgrid(np.arange(640,dtype='f'),np.arange(268,dtype='f'))
grid=np.dstack([X,Y]);vignette=np.clip(1.07-.26*((X/320-1)**2+.6*(Y/134-1)**2),0,1)[:,:,None]
dis=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_FAST)
@lru_cache(4)
def flow(a,b):
 return dis.calc(cv.cvtColor(read(a),cv.COLOR_BGR2GRAY),cv.cvtColor(read(b),cv.COLOR_BGR2GRAY),None)
def interp(f,g,u):
 if f==g or u<=0:return read(f)
 def warp(a,b,q):return cv.remap(read(a),grid-float(q)*flow(a,b),None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
 if f.stem[0] in "zrm" and (f.stem.startswith("m") or int(f.stem[1:])<489 or int(f.stem[1:])>=521):
  if u<.5:return warp(f,g,u*.63)
  return warp(g,f,(1-u)*.63)
 return cv.addWeighted(warp(f,g,u),1-u,warp(g,f,1-u),u,0)
def seq(t,a,b):
 keys=sorted(i for i in files if a*8<=i<b*8)
 q=(t-a)/(b-a-1/24)*(keys[-1]-keys[0])+keys[0]
 j=max(0,min(len(keys)-1,bisect.bisect_right(keys,q)-1))
 l=keys[j];h=keys[min(j+1,len(keys)-1)]
 return interp(files[l],files[h],(q-l)/max(1,h-l))
def clip(t,a,b,l,h):
 q=np.clip((t-a)/(b-a-1/24),0,1)*(h-l)+l;i=int(q)
 return interp(P/f'{i:04}.jpg',P/f'{min(i+1,h):04}.jpg',q-i)
title=Image.new('RGB',(1280,536));dr=ImageDraw.Draw(title)
for y,st,ft,size in [(228,'NOT F1','Arial Bold Italic',147),(361,'B O R N   T O   R A C E .','Arial Bold',24)]:
 dr.text((640,y),st,anchor='mm',font=ImageFont.truetype('/System/Library/Fonts/Supplemental/'+ft+'.ttf',size),fill='white')
title=cv.resize(np.asarray(title),(640,268),interpolation=cv.INTER_AREA)
def sm(x):
 x=np.clip(x,0,1);return x*x*(3-2*x)
def get(i):
 t=i/24;a,b=shots[bisect.bisect_right(shots,t)-1:][:2]
 if t>=100:return title if t<103 else np.zeros_like(title)
 gain=1.
 if a==43:im=clip(t,43,45,45,72)
 elif a==45:im=clip(t,45,47,161,181);gain=1-sm((t-46.52)/.31)
 elif a==47:im=clip(t,47,48,392,409);gain=sm((t-47)*5)
 elif a==52:im=read(F/f'a{i-1247:04}.jpg')
 elif a==73 and t>=74:im=clip(t,74,76,217,255)
 elif a==73:im=seq(73+(t-73)*1.45,73,76)
 elif a==68 and t>70.16:im=clip(t,70.16,71,256,276)
 elif a==71 and t>=72:im=clip(t,72,73,392,409)
 elif a==65 and t>67:im=clip(t,67,68,633,662)
 elif a==92:im=clip(t,92,93,663,684);gain=1-sm((t-92.72)/.12)
 elif a==93:im=seq(max(0,3.95-(t-93)*1.04),0,4)
 elif a==97:im=read(files[0]);gain=1-sm((t-98.4)/1.35)
 else:im=seq(t,a,b)
 if a==61:
  im=im.copy();u=(t-61)/4
  for j in range(5):
   x=round(320+(j-2)*(29+5*u));on=t>=61+.75*j
   for y in [round(37-8*u),round(55-8*u)]:
    cv.circle(im,(x,y),8,(14,15,24),-1,cv.LINE_AA)
    if on:cv.circle(im,(x,y),7,(12,25,253),-1,cv.LINE_AA)
  im=cv.addWeighted(im,1,cv.GaussianBlur(im,(0,0),5),.16,0)
 if t<4:gain=sm((t-.16)/3.65)*.88
 if a==4:gain=.85+.15*sm(t-4)
 if a==60:gain=1
 if a in [93,97]:
  mask=np.exp(-((X-317)**2/148**2+(Y-188)**2/56**2))
  gain=gain*(1-sm((t-94)/3)*(1-mask))[:,:,None]
 if a==0:gain=gain*(.28+.72*sm((t-.55-1.4*Y/268)*1.5))[:,:,None]
 if t>=48 and t<93:gain=gain*1.12
 color=np.array([.92,1.015,1.07] if 48<=t<93 else [.975,1,1.015],dtype='f')
 return np.clip((im.astype('f')*1.06-3)*vignette*gain*color,0,255).astype('uint8')
if __name__=='__main__':
 p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','640x268','-r','24','-i','-','-i',str(D/'rough.wav'),'-vf','pad=640:360:0:46','-c:v','libx264','-crf','15','-preset','fast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',str(D/'NOT-F1-Rough-Cut.mp4')],stdin=subprocess.PIPE)
 for i in range(2520):
  if i%120==0:print(i,flush=True)
  im=get(i)
  cv.imwrite(str(D/'edit'/f'{i+1:04}.jpg'),im,[cv.IMWRITE_JPEG_QUALITY,97])
  p.stdin.write(im.tobytes())
 p.stdin.close();assert p.wait()==0
