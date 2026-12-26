from pathlib import Path
import wave, numpy as np
for p in [*Path('audio').glob('*.wav'),*Path('../Audio/Previews').glob('*.wav'),Path('../Audio/F1-V10.wav')]:
 with wave.open(str(p)) as w:
  print(p.name,w.getframerate(),w.getnchannels(),w.getsampwidth())
  a=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype('f')/32768
  n=w.getframerate()//2*w.getnchannels()
  print(' '.join('%d'%max(-80,10*np.log10(np.mean(a[i:i+n]**2)+1e-12)) for i in range(0,len(a),n)))
