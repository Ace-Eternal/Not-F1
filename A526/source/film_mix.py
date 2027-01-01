"""2026-12-27 · Codex。按原生动画中的行程与触点剪辑原创配乐和机械拟音。"""
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly, butter, sosfilt
ROOT=Path(__file__).resolve().parents[1]
SOUND=ROOT/'work/film/sound'
RATE=48000
def clip(path):
    rate,data=wavfile.read(path)
    x=data.astype(np.float64)/32768.
    return x if rate==RATE else resample_poly(x,RATE,rate,axis=0)

def fade(y,start,end):
    n,m=round(start*RATE),round(end*RATE)
    if n:y[:n]*=np.sin(np.linspace(0,np.pi/2,n))[:,None]**2
    if m:y[-m:]*=np.cos(np.linspace(0,np.pi/2,m))[:,None]**2
    return y
def piece(y,a,b):
    return y[round(a*RATE):round(b*RATE)].copy()

music=clip(SOUND/'Original.wav')
foley=clip(SOUND/'Foley.wav')
bounds={
    'key':(1.645,1.915,1.7481),
    'left':(3.306,3.545,3.4485),
    'right':(3.565,3.927,3.7088),
    'ram':(5.216,5.982,5.702),
    'grip':(7.297,7.600,7.4785),
    'loose':(7.6,7.967,7.748)
}

def sync(bus,kind,at,level,rate=1.,pan=0.):
    # 点击峰值与按键触底同帧。三条反射模拟较远的短墙、车壳和门洞。
    a,b,hit=bounds[kind]
    x=fade(piece(foley,a,b),.012,.062)
    x=resample_poly(x,100,round(100*rate),axis=0)
    x*=10**(level/20)/abs(x).max()
    x*=np.sqrt([1.-pan,1.+pan])
    center=round((at-(hit-a)/rate)*RATE)
    echo=sosfilt(butter(2,5140,fs=RATE,output='sos'),x,axis=0)
    for lag,frac in ((0.,1.),(.014,.16),(.032,.093),(.076,.051)):
        i=center+round(lag*RATE)
        z=x if not lag else echo[:,::-1]
        bus[i:i+len(x)]+=frac*z

def write(path,a):
    # 适当保留片头和尾部的幅度空间，避免编码过载。
    a=sosfilt(butter(2,21,btype='highpass',fs=RATE,output='sos'),a,axis=0)
    a*=min(10**(1.08/20),.854/abs(a).max())
    wavfile.write(SOUND/path,RATE,np.round(a*32767).astype(np.int16))
    out=ROOT/'media/source/production'
    out.mkdir(exist_ok=True,parents=True)
    (out/path).write_bytes((SOUND/path).read_bytes())
    print(path,len(a)/RATE,'s',round(20*np.log10(abs(a).max()),2),'dBFS')

bus=np.zeros_like(music)
for evt in (
    ('ram',22.09,-12.5,.61,-.14),
    ('loose',22.485,-14.7,.73,-.16),
    ('right',25.5+9/24,-9.6,.966,.239),
    ('loose',25.5+15/24,-14.2,1.07,.216),
    ('left',25.5+24/24,-10.3,1.03,-.247),
    ('grip',25.5+30/24,-14.9,.98,-.25),
    ('grip',25.5+42/24,-12.6,.83,-.06),
    ('right',25.5+51/24,-15.8,.75,.086),
    ('key',28.082,-14.6,1.23,0),
    ('right',28+42/24,-12.,1.04,.21),
    ('right',28+72/24,-12.7,1.09,.18),
    ('right',32+21/24,-13.5,.93,.14),
    ('key',32+39/24,-13.,1.06,-.124),
    ('right',32+69/24,-14.1,.89,.122),
    ('ram',37.648,-11.8,.878,-.105),
    ('ram',40.292,-12.,.786,.15),
    ('ram',43.001,-10.87,.642,.032),
    ('key',43.012,-18.73,.91,.143),
):sync(bus,*evt)
write('LaunchMix.wav',fade(music+bus,.05,.13))

# 竖版沿用同一原创录音，第一段升起，第二段落在强拍，最后一段保留完整收束。
short=np.zeros((22*RATE,2))
short[:3*RATE]=fade(piece(music,5,8),.25,.016)
short[3*RATE:7*RATE]=fade(piece(music,32,36),.004,.012)
short[7*RATE:]=fade(piece(music,48,63),.003,.326)
sync(short,'ram',4.539,-13.,.877,.095)
sync(short,'right',15.978,-12.55,.946,.19)
write('VerticalMix.wav',short)
