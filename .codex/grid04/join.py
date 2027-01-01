from pathlib import Path
import subprocess as sp
D=Path('.codex/grid04')
def ff(*args):sp.run(['ffmpeg','-y','-v','error',*map(str,args)],check=True)
assert len(list(D.glob('f????.jpg')))==672
ff('-framerate',48,'-i',D/'f%04d.jpg','-vf','scale=768:322:out_range=tv,format=yuv420p','-c:v','libx264','-preset','fast','-crf',16,D/'return.mp4')
(D/'join.txt').write_text("file '../../NOT-F1/Grid-v3-Low.mp4'\nfile 'return.mp4'\n")
ff('-f','concat','-safe',0,'-i',D/'join.txt','-i','.codex/grid03/sound.wav','-i',D/'sound.wav','-filter_complex','[1:a][2:a]acrossfade=d=0.22:c1=tri:c2=tri[a]','-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart','NOT-F1/Grid-v4.mp4')
