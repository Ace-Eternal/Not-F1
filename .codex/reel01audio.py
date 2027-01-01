from pathlib import Path
import subprocess as sp
a=[]
for i,(start,end,dur,fx) in enumerate([(94,99,8.5,'asetrate=28235,aresample=48000,volume=1.5'),(94,97.5,3.5,'volume=1.2'),(12,43,30,'atempo=1.033333'),(43,48,5,'anull'),(48,61,9,'atempo=1.444444'),(61,65,4,'anull'),(65,75,10,'anull'),(71,74,3,'anull'),(75,93,18,'anull'),(94,99,9,'asetrate=26667,aresample=48000,volume=1.3')]):
 fade=.07 if i not in [0,1,2,9] else .4
 a.append(f'[1:a]atrim=start={start}:end={end},asetpts=PTS-STARTPTS,{fx},apad,atrim=duration={dur},afade=t=in:d={fade},afade=t=out:st={dur-fade}:d={fade}[a{i}]')
a.append(''.join(f'[a{i}]' for i in range(10))+'concat=n=10:v=0:a=1[mix]')
sp.run(['ffmpeg','-y','-loglevel','error','-i','.codex/reel01/video.mp4','-i','NOT-F1/NOT-F1-Rough-Cut.mp4','-filter_complex',';'.join(a),'-map','0:v','-map','[mix]','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','NOT-F1/NOT-F1-Studio-v1.mp4'],check=True)

