import subprocess,cv2 as cv,numpy as np
from pathlib import Path
from timeline import cuts
D=Path(__file__).resolve().parents[1]
files=D/'edit'
w,h=768,322
out=D/'The-Pursuit-Storyboard.mp4'
cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x432','-r','24','-i','-','-i',str(D/'audio/Mix.wav'),'-c:v','libx264','-crf','16','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','224k','-movflags','+faststart','-t','30',str(out)]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
for name,(_,a,b) in cuts.items():
 frames={j:cv.imread(str(files/f'{j:04d}.png')) for j in sorted(set([a+1,round((a+b)*.5),b-1]))}
 assert frames,name
 for i in range(a,b+1):
  nearest=min(frames,key=lambda j:abs(i-j))
  im=frames[nearest]
  gain=1
  if gain<1:im=cv.convertScaleAbs(im,alpha=gain)
  p.stdin.write(cv.copyMakeBorder(im,55,55,0,0,cv.BORDER_CONSTANT).tobytes())
p.stdin.close()
assert p.wait()==0
