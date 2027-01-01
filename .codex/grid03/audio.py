from pathlib import Path
import subprocess as sp
D=Path('.codex/grid03')
def ff(*args):sp.run(['ffmpeg','-y','-v','error',*map(str,args)],check=True)
layers=[]
def engine(i,offset,length,rate,delay,gain,attack,release,cut,pan):
 label='m'+str(len(layers))
 layers.append(f'[{i}:a]atrim=start={offset}:duration={length},asetpts=PTS-STARTPTS,asetrate={int(rate*48000)},aresample=48000,lowpass=f={cut},pan=stereo|c0={1-pan}*c0|c1={1+pan}*c1,volume={gain},afade=t=in:d={attack},afade=t=out:st={length/rate-release-.01}:d={release},adelay={int(delay*1000)}:all=1[{label}]')
engine(0,4,13.5,1,0,1.22,.25,.55,8000,0)
engine(1,0,7,.81,0,.52,.66,2.5,1030,-.1)
engine(2,0,9,1.04,1.32,.63,4.5,1.7,4400,.17)
engine(1,2,6,1.03,4.34,.38,2,1.35,6900,-.14)
for i,t in enumerate([10.6,11.18,11.77,12.34,12.94]):
 engine(1+i%2,1+i*.61,1.55,1.18-i*.028,t-1.18,.48,.98,.23,9000,-.32)
 engine(2-i%2,2+i*.5,1.37,.91-i*.016,t-.13,.36,.17,1.24,4500,.43)
layers.append(''.join(f'[m{i}]' for i in range(len(layers)))+f'amix=inputs={len(layers)}:normalize=0,alimiter=limit=0.91:latency=1,afade=out:st=13.1:d=0.4,atrim=end=13.5[mix]')
ff('-i','Pursuit/audio/Motors.wav','-i','Audio/Previews/W11.wav','-i','Audio/Previews/RB20.wav','-filter_complex',';'.join(layers),'-map','[mix]',D/'sound.wav')
