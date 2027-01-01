from pathlib import Path
import subprocess as sp
d=Path('.codex/reel02')
out='NOT-F1/NOT-F1-Studio-v2.mp4'
args=['ffmpeg','-y','-loglevel','error']
for start in [0,1128,2208]:
 args+=['-framerate','24','-start_number',str(start),'-i',str(d/'%04d.jpg')]
for f in ['NOT-F1/NOT-F1-Rough-Cut.mp4','NOT-F1/NOT-F1-Studio-v1.mp4','Pursuit/audio/Motors.wav','Audio/Previews/W11.wav','Audio/Previews/RB20.wav']:
 args+=['-i',f]
args+=['-framerate','24','-start_number','1872','-i',str(d/'%04d.jpg')]
v=['[8:v]trim=end_frame=72,setpts=PTS-STARTPTS,scale=640:268:flags=lanczos:out_range=tv,format=yuv420p,pad=640:360:0:46,setsar=1[pass]']
for i,n in enumerate([1008,312,192]):
 v.append(f'[{i}:v]trim=end_frame={n},setpts=PTS-STARTPTS,scale=640:268:flags=lanczos:out_range=tv,format=yuv420p,pad=640:360:0:46,setsar=1[v{i}]')
v+=['[3:v]trim=start=43:end=46.75,setpts=(PTS-STARTPTS)*4/3,fps=24,tpad=stop_mode=clone:stop_duration=0.1,trim=end_frame=120,setsar=1[driver]','[3:v]trim=start=61:end=79,setpts=PTS-STARTPTS,setsar=1[first];[3:v]trim=start=82:end=93,setpts=PTS-STARTPTS,setsar=1[last]','[v0][driver][v1][first][pass][last][v2]concat=n=7:v=1:a=0[video]']
a=['[4:a]atrim=end=46.9,afade=out:st=45.85:d=1.05[intro]',
'[5:a]atrim=start=4:end=19,asetpts=PTS-STARTPTS,volume=1.45,afade=in:d=1.6,afade=out:st=13.1:d=1.9,adelay=45000:all=1[motors]',
'[6:a]asetrate=36600,aresample=48000,lowpass=f=1350,volume=0.55,afade=in:d=2.1,afade=out:st=9.6:d=3.4,adelay=46350:all=1[far]',
'[7:a]volume=0.68,afade=in:d=3.75,afade=out:st=7:d=2.96,adelay=49700:all=1[near]',
'[3:a]atrim=start=61:end=93,asetpts=PTS-STARTPTS,afade=in:d=0.035,afade=out:st=31.85:d=0.15,adelay=60000:all=1[raceaudio]',
'[4:a]atrim=start=91:end=99,asetpts=PTS-STARTPTS,afade=out:st=7.25:d=0.75,adelay=92000:all=1[hall]',
'[intro][motors][far][near][raceaudio][hall]amix=inputs=6:normalize=0,alimiter=limit=0.92:latency=1,atrim=end=100[audio]']
sp.run(args+['-filter_complex',';'.join(v+a),'-map','[video]','-map','[audio]','-r','24','-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-preset','fast','-c:a','aac','-b:a','192k','-movflags','+faststart',out],check=True)
