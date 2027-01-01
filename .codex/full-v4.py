from pathlib import Path
import subprocess as sp
out='NOT-F1/NOT-F1-Full-v4.mp4'
args=['ffmpeg','-nostdin','-v','error','-y','-i','NOT-F1/NOT-F1-Studio-v2.mp4','-i','NOT-F1/Grid-v4.mp4']
for i in (0,2208,1872):
 args+=['-framerate','24','-start_number',str(i),'-i','.codex/reel02/%04d.jpg']
fx=[]
for i,(src,a,b) in enumerate([(2,0,42),(0,42,47),(1,0,27.5),(0,60,78),(4,0,3),(0,81,92),(3,0,8)]):
 crop='crop=640:268:0:46,' if src==0 else ''
 fx.append(f'[{src}:v]trim=start={a}:end={b},setpts=PTS-STARTPTS,{crop}scale=768:322:flags=lanczos:out_range=tv,format=yuv420p,setsar=1,fps=48,tpad=stop_mode=clone:stop=2,trim=end_frame={int((b-a)*48)}[v{i}]')
fx+=['[v0][v1][v2][v3][v4][v5][v6]concat=n=7:v=1:a=0[film]',
'[0:a]atrim=end=47,asetpts=PTS-STARTPTS,afade=out:st=46.79:d=0.21[a]',
'[1:a]atrim=end=27.5,asetpts=PTS-STARTPTS[b]',
'[0:a]atrim=start=60:end=100,asetpts=PTS-STARTPTS[c]',
'[a][b][c]concat=n=3:v=0:a=1[sound]']
sp.run(args+['-filter_complex',';'.join(fx),'-map','[film]','-map','[sound]','-c:v','libx264','-crf','18','-preset','veryfast','-r','48','-c:a','aac','-b:a','192k','-movflags','+faststart',out],check=True)

