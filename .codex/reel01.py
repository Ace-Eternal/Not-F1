from pathlib import Path
import subprocess as sp
D=Path('.codex/reel01');D.mkdir(exist_ok=True)
old='NOT-F1/NOT-F1-Rough-Cut.mp4'
w='W14/previews/W14.mp4'
parts=[];total=0
def ff(*args):
 sp.run(['ffmpeg','-nostdin','-loglevel','error','-y',*map(str,args)],check=True)
def add(f,t,v,ss=0):
 global total
 n=round(t*24);p=D/f'{len(parts):02d}.mp4'
 if len(parts)>=20: ff(*(['-ss',ss] if ss else []),'-i',f,'-an','-vf',v+',setsar=1,format=yuv420p','-frames:v',n,'-c:v','libx264','-crf',15,'-preset','veryfast',p)
 count=int(sp.check_output(['ffprobe','-v','error','-show_entries','stream=nb_frames','-of','csv=p=0',p]))
 assert count==n,(count,n,p)
 total+=n;parts.append("file '"+p.name+"'");print(total/24,f,flush=True)
def still(f,t,z1,z2,x=.5,y=.5,fx='',ending=False):
 n=round(t*24);u=f'min(on/{n-1},1)' if not ending else 'min(on/168,1)'
 if ending:u=f'(1-pow(1-{u},3))'
 z=f'{z1}+({z2-z1})*{u}'
 v=f"scale=3840:1608:force_original_aspect_ratio=increase,crop=3840:1608,format=yuv444p,zoompan=z='{z}':x='(iw-iw/zoom)*{x}':y='(ih-ih/zoom)*{y}':d={n}:s=640x268:fps=24,pad=640:360:0:46"+fx
 add(f,t,v)
def mov(f,ss,t,rate=1,fx=''):
 v='crop=640:268:0:46' if f==old else 'scale=640:360:force_original_aspect_ratio=increase,crop=640:268'
 add(f,t,v+f',setpts=(PTS-STARTPTS)/{rate},fps=24,pad=640:360:0:46'+fx,ss)
def detail(k,*a):still('W14/previews/'+k+'.png',*a)
detail('Carbon',2.5,1.48,1.14,.32,.2,',fade=in:0:43')
mov(w,4.08,1.75,1,',fade=in:0:9')
detail('Suspension',1.25,1.06,1.28,.7)
detail('Hardware',1.5,1.24,1,.26)
detail('Shift',1.5,1.03,1.32,.5,.36,',fade=in:0:12')
mov(w,.08,3.5,1,',fade=in:0:14')
mov('MP421/previews/MP421-studio.mp4',2.18,2)
mov('MP421/previews/MP421-studio.mp4',8.25,1)
still('Hall/Originals/e20_portrait.png',2,1.6,1.24,.36,.59)
mov('W11/previews/W11-360.mp4',.15,1)
detail('Flank',1,1.04,1)
still('W17/previews/Hero.png',1.5,1.1,1)
still('SF26/previews/Foils.png',1,1.06,1.24)
still('SF26/previews/Hero.png',2,1.12,1)
mov('RB20/previews/RB20-360.mp4',.25,1.5)
still('RB22/previews/Hero.png',1.5,1.01,1.12)
still('R26/previews/Stage.png',1.5,1.08,1)
still('R26/previews/27/Stage.png',1.5,1,1.08)
still('MAC26/previews/Hero.png',2,1.28,1,.65)
still('X01/previews/Studio.png',4.5,1.45,1,.42,.48,',fade=in:0:15')
assert total==36*24
still('X01/previews/Canopy.jpg',2,1,1.4,.53,.44)
detail('Hands',1,1.18,1)
mov(w,6.08,1.75)
mov(w,10.15,1.25)
mov(old,43,5)
mov(old,48,9,13/9)
mov(old,61,4)
mov(old,65,10)
mov(w,19.15,3,1,',crop=500:212:70:63,scale=640:268,pad=640:360:0:46')
mov(old,75,18)
assert total==91*24
still('Hall/Gallery.jpg',9,2.55,1,.5,.97,'',True)
assert total==2400
(D/'list.txt').write_text('\n'.join(parts))
ff('-f','concat','-safe',0,'-i',D/'list.txt','-c','copy',D/'video.mp4')



