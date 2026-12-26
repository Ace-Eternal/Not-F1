"""Finish the native 24 fps proxy with the stereo edit. No interpolated images."""
import cv2 as cv,numpy as np,sys,os,subprocess,json
from pathlib import Path
from timeline import cuts,track
D=Path(__file__).resolve().parents[1];H,W=322,768
cv.setNumThreads(2)
Y,X=np.ogrid[-1:1:H*1j,-1:1:W*1j]
R=(X**2*.7+Y**2*.44).astype('float32')
shade=(1-.106*R-.045*R**2)[:,:,None]
def smooth(t):
 t=min(1,max(0,t));return t*t*(3-2*t)
def develop(raw,name,f):
 im=raw.astype('f')/255
 if name!='signature':
  im*=shade
  y=cv.transform(im,np.array([[.0722,.7152,.2126]],dtype='f'))
  bias=y*(1-y)
  im+=.081*(im-y[:,:,None])
  im[:,:,2]+=bias*(.061-.138*(1-y))
  im[:,:,1]+=.008*bias
  im[:,:,0]+=bias*(.13*(1-y)-.087)
  peak=np.maximum(im.max(axis=2)-.762,0)
  glint=im*peak[:,:,None]
  bloom=.34*cv.GaussianBlur(glint,(0,0),2.9)+.18*cv.GaussianBlur(glint,(0,0),11.5,sigmaY=1.2)
  if name in ('ignition','titanium','gold','das'):bloom*=1.72
  im+=bloom
  im+=.154*(im-cv.GaussianBlur(im,(0,0),.94))
  im+=np.random.default_rng(1986+f).standard_normal((H,W),dtype='f')[:,:,None]*.0036
 if f<9:im*=smooth((f-1)/8)
 if f==684:im*=.4
 if f>715:im*=1-smooth((f-715)/5)
 if f==685:im*=.855
 return np.clip(im*255+.5,0,255).astype('uint8')
def output():
 out=D/'The-Pursuit-Preview.mp4';temp=D/'review'/'assembled.mp4'
 p=subprocess.Popen(['ffmpeg','-hide_banner','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','768x322','-framerate','24','-i','-','-i',str(D/'audio/Mix.wav'),'-map','0:v:0','-map','1:a:0','-vf','pad=768:432:0:55:black,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:v','libx264','-preset','medium','-crf','15','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart','-metadata','title=1996 UNO  /  The Pursuit of Speed','-metadata','comment=Blender Cycles • 24 fps preview','-t','30',str(temp)],stdin=subprocess.PIPE)
 report={}
 for name,(_,a,b) in cuts.items():
  info=[]
  for f in range(a,b+1):
   raw=cv.imread(str(D/'proxy'/f'{f:04}.jpg'))
   assert raw is not None and raw.shape==(322,768,3),f
   im=develop(raw,name,f)
   p.stdin.write(im.tobytes())
   info.append([f,float(raw.mean()),float(raw.std()),float(cv.absdiff(raw,prev).mean()) if f>a else None])
   prev=raw
  report[name]=info
  print(name,'(%d-%d)'%(a,b), 'min sd %.1f max delta %.1f'%(min(v[2] for v in info),max(v[3] for v in info[1:])),flush=True)
 p.stdin.close();assert p.wait()==0
 (D/'logs/proxy-qc.json').write_text(json.dumps(report))
 temp.replace(out)
if __name__=='__main__':output()
