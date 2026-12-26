"""Edit and mix prerecorded stereo takes. No generated tones or synthesized instruments."""
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy import signal
from scipy.ndimage import maximum_filter1d,uniform_filter1d
import subprocess
D=Path(__file__).resolve().parents[1]
directory=D/'audio'
S=48000;N=S*30
def take(p):
 rate,x=wavfile.read(p)
 assert rate==S and x.shape[1]==2
 return x.astype(np.float64)/32768.
clips={k:take(next(directory.glob('music-'+v+'*.wav'))) for k,v in {'music':'30s','pit':'12s-4ff','fly':'12s-e7','wind':'10s','hybrid':'6s','garage':'4s'}.items()}
for name in ['W11','RB20','MP421']:clips[name]=take(D.parent/'Audio/Previews'/(name+'.wav'))
clips['wstart']=take(D.parent/'Audio/Sources/W11.wav')
buses={name:np.zeros((N,2),dtype='float64') for name in ['Music','Foley','Motors']}
def db(a):return 10**(np.array(a)/20)
def place(bus,clip,at,trim,length,gain,attack=.04,release=.16,rate=1,pan=0,lp=None,hp=28):
 # Absolute timeline in seconds. Pitch is changed only by retiming recorded material.
 i=int(round(at*S));n=min(N-i,int(round(length*S)))
 t=np.arange(n)/S
 origin=round(trim*S)
 if rate==1:
  x=clips[clip][origin:origin+n].copy()
 else:
  xi=origin+np.arange(n)*rate
  x=np.stack([np.interp(xi,np.arange(len(c)),c,right=0) for c in clips[clip].T],axis=-1)
 assert len(x)==len(t),(clip,len(x),len(t))
 if hp:x=signal.sosfilt(signal.butter(2,hp,fs=S,btype='highpass',output='sos'),x,axis=0)
 if lp:x=signal.sosfilt(signal.butter(2,lp,fs=S,btype='lowpass',output='sos'),x,axis=0)
 if isinstance(gain,list):gain=np.interp(t,*zip(*gain))
 if isinstance(pan,list):pan=np.interp(t,*zip(*pan))
 fade=np.clip(np.minimum(t/attack,(t[-1]-t)/release),0,1)
 a=db(gain)*fade*fade*(3-2*fade)
 x[:,0]*=a*np.sqrt(1-pan);x[:,1]*=a*np.sqrt(1+pan)
 buses[bus][i:i+n]+=x
place('Music','music',0,0,30,[(0,8),(5,7),(8,6),(11,3),(12,.7),(18,.4),(20.8,1),(21,0),(23,2),(24.85,-2),(27.5,-2.6),(28,0),(29,.7)],.03,.42,hp=18)
place('Foley','pit',0,.26,1.73,6,.052,.27)
place('Foley','pit',1.45,1.92,1.65,6,.03,.13)
place('Foley','garage',2.73,0,2.88,-4,.025,.69,.84,-.14)
place('Motors','wstart',3.08,0,2.25,-7.2,.155,.35,1.03)
place('Motors','W11',4.04,.4,2.3,[(0,-13),(.79,-11.3),(1.24,-8.4),(2.24,-13)],.22,.36,.968,[(0,.065),(1.58,.09),(2.29,-.66)])
place('Motors','MP421',5.87,0,1.96,-12.4,.18,.25,.92,-.127,4800)
place('Foley','wind',7.17,.12,4.95,-6,.22,.21)
place('Motors','RB20',7.285,2.31,3.53,-9.55,.183,.31,1.13,[(0,.41),(1.29,-.14),(2.24,-.12),(3.38,-.42)])
place('Motors','MP421',10.46,5.26,1.76,-9.9,.18,.17,.968,[(0,.34),(1.22,-.18),(1.73,-.61)])
place('Foley','garage',9.84,.42,.83,-10,.12,.22,1.57,-.37,3200)
place('Motors','MP421',11.86,2.73,3.32,[(0,-12),(1.58,-14),(2.34,-7.8),(3.17,-8.5)],.16,.21,1.18,[(0,-.12),(2,-.11),(3.16,.4)],8200)
place('Foley','wind',13.91,4.3,1.4,-7,.17,.37,1.3)
place('Motors','W11',14.98,2.21,3.24,[(0,-16),(1.1,-13),(1.45,-9),(2.5,-8),(3.23,-10)],.16,.32,1.02)
place('Foley','pit',16.28,2,.57,-.8,.048,.11,.96,.1,6300)
place('Foley','wind',16.17,1.56,4.95,-6.2,.17,.24,1.18)
place('Motors','RB20',17.83,3.57,3.38,[(0,-15),(.74,-12),(1.8,-8.5),(2.68,-8),(3.37,-10)],.18,.29,1.16,[(0,.2),(1,.05),(2,-.29),(3.24,.39)])
place('Foley','garage',20.22,.29,.66,-9,.044,.14,1.34,.16,hp=1700)
place('Motors','hybrid',21.64,0,4.3,[(0,5),(2,3),(3.3,1),(4.3,0)],.16,.53,1.392)
place('Foley','wind',23.08,1.1,5.6,-5,.28,.26)
place('Motors','fly',21.73,4.84,7.22,[(0,7),(5,8),(6.47,3),(7.21,0)],.4,.43, .982,[(0,.1),(5,.19),(6.32,-.4),(7.11,.72)])
place('Motors','MP421',24.89,4.15,3.41,-15.8,.34,.39,1.12,[(0,-.54),(1.85,-.46),(2.79,.63)])
place('Motors','W11',25.47,4.36,4.53,-12.1,.49,.68,1.12,[(0,.12),(1.98,.41),(2.67,-.6),(4.5,-.16)])
place('Motors','RB20',26.82,5.8,2.56,-12.1,.36,.81,1.28,[(0,-.38),(1.28,.46),(1.91,.82)])
place('Motors','hybrid',27.44,2.64,2.56,1.4,.21,1.3,1.29,[(0,.13),(.65,.48),(1.25,-.81)])
# A linked stereo look-ahead limiter, with 6ms of pre-roll and a slower recovery.
master=sum(buses.values())*db(3.16)
envelope=maximum_filter1d(np.max(np.abs(master),axis=1),size=2001,mode='nearest')
g=np.minimum(1,db(-1.84)/np.maximum(envelope,1e-9))
g=uniform_filter1d(uniform_filter1d(g,801),751)
master*=g[:,None]
print('peak',np.max(np.abs(master)),'rms',np.sqrt(np.mean(master**2)),'gr',20*np.log10(max(1e-10,g.min())))
for name,x in {**buses,'Mix':master}.items():wavfile.write(directory/(name+'.wav'),S,np.int16(32767*np.clip(x,-1,1)))
