from pathlib import Path
import numpy as np
from scipy.io import wavfile
D=Path(__file__).resolve().parent;S=48000
out=np.zeros((105*S,2))
def put(name,t,d,trim=0,g=.5,fade=.3,speed=1,pan=0):
 f=D.parent/('Audio/Previews' if name in ['W11','RB20','MP421'] else 'Pursuit/audio')/(name+'.wav')
 sr,a=wavfile.read(f);assert sr==S
 n=min(int(d*S),int((len(a)-trim*S)/speed))
 u=np.arange(n)/S
 x=a[(trim*S+u*S*speed).astype(int)].astype(float)
 x/=np.max(abs(x))+.001
 x*=np.clip(np.minimum(u,u[-1]-u)/fade,0,1)[:,None]*g
 x*=np.sqrt([1-pan,1+pan])
 out[int(t*S):int(t*S)+n]+=x
put('Foley',0,5,g=.21)
put('Music',1,29,g=.31,fade=2,speed=.79)
put('Music',28,19,9,.32,2,.92)
put('Foley',41.8,4,0,.36)
for i,t in enumerate([11,18,21,23,27,31,35,39,44]):
 put(['MP421','MP421','MP421','W11','RB20','W11','RB20','W11','RB20'][i],t,2.9,i%3,.22 if t<43 else .56,.5,.85+i*.025,(-1)**i*.25)
put('Music',47,14,13,.36,1)
put('Motors',46.9,14,5,.5,.38)
put('Foley',48,12,6,.29)
for i in range(5):put('Foley',61+i*.75,.24,.32,.38,.02,1+i*.1)
put('W11',60,5,0,.41,.32,.77)
put('Music',65,28,2,.51,.2)
put('Motors',65,28,2,.43,.11)
put('Foley',65,28,2,.27)
for i,t in enumerate([65,68,71,73,76,79,82,85,87,90,92]):
 put(['W11','MP421','RB20'][i%3],t,min(93-t,3),i%4,.47,.13,.94+i*.018,(-1)**i*.36)
put('Foley',94,5,0,.14,.7)
put('MP421',103,1.84,4,.19,.33,.8)
wavfile.write(str(D/'rough.wav'),S,(np.tanh(out*1.5)*30500).astype('int16'))
