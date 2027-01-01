from pathlib import Path
import subprocess as sp
D=Path('.codex/grid04')
def ff(*args):sp.run(['ffmpeg','-y','-v','error',*map(str,args)],check=True)
layers=[]
def engine(i,offset,length,rate,delay,gain,attack,release,cut,pan):
 label='m'+str(len(layers))
 layers.append(f'[{i}:a]atrim=start={offset}:duration={length},asetpts=PTS-STARTPTS,asetrate={int(rate*48000)},aresample=48000,lowpass=f={cut},pan=stereo|c0={1-pan}*c0|c1={1+pan}*c1,volume={gain},afade=t=in:d={attack},afade=t=out:st={length/rate-release-.01}:d={release},adelay={int(delay*1000)}:all=1[{label}]')
engine(0,9,12,.91,0,1.1,.42,3.3,6000,.05)
engine(1,2.15,6.5,1.045,0,.53,.35,1.75,6600,-.19)
engine(2,1.8,6.3,.92,.15,.4,.64,2.8,5400,.28)
engine(1,2.25,4.2,.81,4,.42,1.35,2.14,3300,-.22)
engine(2,.42,3.4,.68,6.2,.43,1.48,2.1,2700,.19)
engine(1,.6,3.34,.58,8.6,.27,1.55,1.23,1900,-.22)
engine(2,.22,2.72,.51,9.1,.24,1.22,1.05,1700,.2)
layers.append(''.join(f'[m{i}]' for i in range(len(layers)))+f'amix=inputs={len(layers)}:normalize=0,alimiter=limit=0.91:latency=1,afade=out:st=13.9:d=0.32,atrim=end=14.22[mix]')
ff('-i','Pursuit/audio/Motors.wav','-i','Audio/Previews/W11.wav','-i','Audio/Previews/RB20.wav','-filter_complex',';'.join(layers),'-map','[mix]',D/'sound.wav')
