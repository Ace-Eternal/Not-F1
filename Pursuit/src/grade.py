"""Grade the scene-linear half-float renders. The source EXRs are never changed."""
from pathlib import Path
import time,os,sys,math
import OpenEXR, numpy as np, cv2 as cv, PyOpenColorIO as ocio
from timeline import cuts,track
D=Path(__file__).resolve().parents[1]
cv.setNumThreads(3)
H,W=804,1920
config=ocio.Config.CreateFromFile(os.getenv('BLENDER_OCIO','/Applications/Blender.app/Contents/Resources/5.2/datafiles/colormanagement/config.ocio'))
look=ocio.LookTransform(src='scene_linear',dst='scene_linear',looks='AgX - Medium High Contrast')
view=ocio.DisplayViewTransform(src='scene_linear',display='sRGB',view='AgX')
cpu=config.getProcessor(ocio.GroupTransform(transforms=[look,view])).getDefaultCPUProcessor()
def ramp(f,a,b):
 t=min(1,max(0,(f-a)/(b-a)));return t*t*(3-2*t)
Y,X=np.ogrid[-1:1:H*1j,-1:1:W*1j]
R=(X**2*.69+Y**2*.43).astype('float32')
vig=(1-.254*R-.062*R**2)[:,:,None]
exposures={'weave':-.16,'lock':.055,'ignition':-.15,'shutter':-.37,'escape':-.38,'hub':-.3,'visor':-.16,'forest':-.285,'vanes':-.27,'mercury':-.11,'silver':-.16,'bull':-.21,'tunnel':.01,'gold':.06,'unlimited':-.19,'velocity':-.225,'apex':-.16,'titanium':-.206,'drs':-.26,'das':-.19,'signature':-.12,'aerial':.18,'grid':.21}
def color(im,shot,number):
 if shot!='signature':
  im*=vig
 im*=2**exposures.get(shot,-.12)
 # Halation and lens diffusion: work before the display transform, in scene light.
 if shot!='signature':
  h=cv.resize(im,(W//4,H//4),interpolation=cv.INTER_AREA)
  peak=h.max(axis=2)
  highlights=h*np.clip((peak-.87)/1.8,0,1)[:,:,None]
  np.minimum(highlights,8.0,out=highlights)
  veil=cv.GaussianBlur(highlights,(0,0),2.35)
  halo=cv.GaussianBlur(highlights,(0,0),10.8)
  rays=cv.GaussianBlur(highlights,(0,0),21,sigmaY=.82)
  haze=.061*veil+.048*halo*np.array([1.12,.86,.694],dtype='f')+.019*rays
  im+=cv.resize(haze,(W,H),interpolation=cv.INTER_LINEAR)
 cpu.applyRGB(im)
 if shot!='signature':
  # Cooler neutral shadows, warm but unclipped whites.
  lum=cv.transform(im,np.array([[.2126,.7152,.0722]],dtype='f'))
  y=lum[:,:,None]
  im+=.054*(im-y)
  base=lum*(1-lum)
  shadow=base*(1-lum)
  im[:,:,0]+=.054*base-.128*shadow
  im[:,:,1]+=.016*base
  im[:,:,2]+=.159*shadow-.079*base
  im+=.109*(im-cv.GaussianBlur(im,(0,0),.84))
  grain=np.random.default_rng(32+number).standard_normal((H,W),dtype='f')
  im+=(grain*(.0014+.008*base))[:,:,None]
 if number<10:im*=ramp(number,1,10)
 if number==684:im*=.36
 if number>715:im*=1-ramp(number,715,721)
 if number==685:im*=.775
 np.clip(im,0,1,out=im)
 return im
def render(shot,f,probe=False):
 src=D/'frames'/shot/('%04d.exr'%f)
 out=D/'grade'/('%04d.png'%f)
 out.parent.mkdir(exist_ok=True)
 if not src.exists():return False
 if not probe and out.exists() and out.stat().st_mtime>=max(src.stat().st_mtime,Path(__file__).stat().st_mtime):return True
 im=OpenEXR.File(str(src)).channels()['RGB'].pixels.astype('float32')
 if im.shape==(1608,3840,3):im=cv.resize(im,(W,H),interpolation=cv.INTER_AREA)
 assert im.shape==(H,W,3) and np.isfinite(im).all() and im.max()>.002,(shot,f)
 a=color(im,shot,f)
 if probe:
  cv.imwrite(str(D/'review'/('color-%04d.jpg'%f)),(cv.resize(a,(1344,563),interpolation=cv.INTER_AREA)[:,:,::-1]*255+.5).astype('uint8'),[cv.IMWRITE_JPEG_QUALITY,96])
 else:
  a=np.pad(a,((138,138),(0,0),(0,0)))
  tmp=out.with_suffix('.tmp.png')
  assert cv.imwrite(str(tmp),(a[:,:,::-1]*65535+.5).astype('uint16'),[cv.IMWRITE_PNG_COMPRESSION,1])
  tmp.replace(out)
 print('GRADE',shot,f,round(float(a.mean()),3),round(float(a.std()),3),flush=True)
 return True
if __name__=='__main__':
 numbers=[int(a) for a in sys.argv[1:] if a.isdigit()]
 for name,(car,a,b) in cuts.items():
  for f in range(a,b+1):
   if not numbers or f in numbers:render(name,f,'test' in sys.argv)
