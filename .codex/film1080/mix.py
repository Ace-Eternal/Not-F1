# 2026-12-26 Codex，项目原车声、环境拟音及本片的原创配乐。所有增益按分贝。
import sys,subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
from scipy.ndimage import maximum_filter1d,uniform_filter1d
from scipy.spatial.transform import Rotation
from data import *
S=48000;N=int(114.5*S)
def db(a):return np.power(10.,np.asarray(a)/20)
def read(p):
    rate,a=wavfile.read(str(p))
    assert rate==S and a.shape[1]==2
    return a.astype('float32')/32768.
clips={n:read(R/'Audio/Previews'/(n+'.wav')) for n in ['RB20','W11','MP421']}
for n in ['Motors','Foley']:clips[n]=read(R/'Pursuit/audio'/(n+'.wav'))
for n in ['score','wind','splash']:clips[n]=read(D/(n+'-input.wav'))
def eq(x,fq,btype='lowpass',order=2):
    sos=butter(order,fq,fs=S,output='sos',btype=btype)
    return sosfilt(sos,x,axis=0).astype(np.float32)
def par(t,val):
    if isinstance(val,(float,int)):return val
    return np.interp(t,*zip(*val))
def step(t,a,b):
    u=np.clip((t-a)/(b-a),0,1)
    return u**2*(3-2*u)
def position(x,pan):
    p=np.clip(np.asarray(pan),-.94,.94)
    mid=.5*(x[:,0]+x[:,1]);side=.5*(x[:,0]-x[:,1])*(1.-.32*np.abs(p))
    return np.column_stack(((mid+side)*np.sqrt(1-p),(mid-side)*np.sqrt(1+p)))
score=clips['score'].copy()
engines=np.zeros((N,2),np.float32)
effects=np.zeros((N,2),np.float32)
room=np.zeros((N,2),np.float32)
def put(bus,name,at,length,offset,gain,rate=1.,pan=0.,attack=.08,release=.23,low=16000,high=29):
    i=round(at*S);duration=min(round(S*length),N-i)
    t=np.arange(duration,dtype=np.float64)/S
    idx=np.cumsum(np.broadcast_to(par(t,rate),t.shape))+offset*S
    src=clips[name]
    if idx[-1]>=len(src)-1:
        duration=np.searchsorted(idx,len(src)-1);idx=idx[:duration];t=t[:duration]
    assert duration>0,(name,at)
    j=idx.astype(np.int32);f=(idx-j).astype('float32')[:,None]
    a=src[j]*(1-f)+src[j+1]*f
    if low<20000:a=eq(a,low)
    if high:a=eq(a,high,'highpass')
    env=step(t,0,attack)*(1-step(t,t[-1]-release,t[-1]))
    bus[i:i+duration]+=position(a,par(t,pan))*(env*db(par(t,gain)))[:,None]
def cockpit():
    # 直接使用 Audio/prepare_engines.py 按点火相位校正的 W11 录音，在同一转角混合高低负荷。
    import base64
    from race import w11_readings
    bank=json.loads((R/'Audio/engines.json').read_text())
    motor=bank['W11']
    readout=np.asarray(list(w11_readings()))
    shift=int(readout[readout[:,1]>=11,0][0])
    change=np.flatnonzero(np.r_[True,np.diff(readout[:,1])!=0])
    keep=np.union1d(change,np.where(readout[:,0]==shift-1)[0])
    t=np.arange(round(4.21*S))/S-.111
    rpm=np.interp(t*fps,readout[keep,0],readout[keep,2])
    phase=np.cumsum(rpm)*(bank['points']*motor['cylinders']/(120*S))
    def loops(mode):
        return {key:np.frombuffer(base64.b64decode(wave),dtype='<i2')/32768. for key,wave in motor[mode]}
    def sample(x):
        return np.interp(phase%len(x),np.arange(len(x)+1),np.r_[x,x[0]])
    drive=loops('drive')
    # 棚拍点火取同一车的低转速样本。电门接通后先空转，表针上升再回落，挂挡时短暂卸载。
    key=np.arange(0,120,3)
    base=min(drive)
    ignition_t=np.arange(round(2.63*S))/S
    rev=np.interp(ignition_t*fps,key,[ignition(f)[1] for f in key])
    start_phase=np.cumsum(rev)*(bank['points']*motor['cylinders']/(120*S))
    idle=drive[base]
    firing=np.interp(start_phase%len(idle),np.arange(len(idle)+1),np.r_[idle,idle[0]])
    firing*=step(ignition_t,.739,.979)*(1.-.58*(step(ignition_t,1.77,1.81)-step(ignition_t,1.835,1.93)))
    clips['W11 idle']=np.repeat(firing[:,None],2,axis=1).astype('f4')
    put(engines,'W11 idle',42.,2.628,0.,[(0,-16),(.91,-10.9),(1.19,-8.72),(1.65,-12.43),(2.45,-8.77)],1.,-.026,.1,.3,3710,48)
    under,over=sorted(drive)[-2:]
    ratio=np.clip((rpm-under)/(over-under),0,1)
    power=sample(drive[under])*(1-ratio)+sample(drive[over])*ratio
    coast=sample(loops('coast')[10900])
    lift=step(t,3.15,3.61)*.65
    wheel=power*(1-lift)+coast*lift
    # 离合切换附近短暂收油。保持进挡的机械声，让近处排气声和前方车群可以分辨。
    delta=t-shift/fps
    cut=step(delta,-.029,-.007)*(1-step(delta,.017,.075))
    wheel*=1.-.84*cut
    clips['W11 near']=np.repeat(wheel[:,None],2,axis=1).astype('f4')
    motor_gain=[(0,-5.),(.23,-1.19),(1.75,-.26),(2.07,-.71),(3.34,-.43),(3.83,-2.07),(4.21,-5.6)]
    put(engines,'W11 near',83.389,4.209,0.,motor_gain,1.,.027,.186,.29,7350,48)
    put(effects,'Foley',83.5+shift/fps-.018,.138,.314,-3.23,1.24,-.06,.006,.08,4200,90)
def motor(*a,**k):put(engines,*a,**k)
def fx(*a,**k):put(effects,*a,**k)
def amb(*a,**k):put(room,*a,**k)
# 给机械细节、引擎近掠和红灯留出动态余量。
music_keys=[(0,4),(6.7,7),(7.25,-1.6),(10,3),(12,8),(19,7),(20.4,2.1),(26,3.9),(32.3,1.8),(32.52,-1.9),(40,-1.2),(41.88,.4),(42.35,-1.4),(44.1,4),(48,5),(52,2),(52.9,-2.8),(53.2,-3.9),(54.21,-3),(56,1.4),(59,2.8),(66,2.9),(68.92,-.2),(72,3.8),(75,5.4),(78.36,.4),(78.53,-2.2),(81,-2.5),(85,.2),(87.5,-1.8),(89.25,-5.67),(90.06,-6.82),(90.41,-5.44),(91.22,-1.66),(92.5,-1.2),(98,.1),(102.31,-.3),(103.4,-4),(106,3),(108,5.7),(114.5,4)]
score*=db(par(np.arange(N)/S,music_keys))[:,None]
# 棚拍。用真实锁扣、机件运作和风扇声照应灯光。
amb('Foley',0,8.75,23.23,-14,.58,.03,.95,1,1200)
fx('Foley',.36,1.92,.17,-5.4,.7,-.26,.035,.42,6900)
fx('Foley',2.85,.69,1.68,-8.6,.78,.17,.04,.18,6100)
fx('Foley',3.15,3.11,2.93,-10,.61,.34,.18,.36,5800)
motor('Motors',4.79,3.54,3.14,-8,.72,[ (0,.1),(3.1,-.22)],.69,.94,1500)
motor('W11',6.74,4.9,.08,[(0,-20),(1,-10.4),(3.6,-12),(4.6,-17)],.875,-.16,.56,.93,4100)
fx('wind',7.01,1.9,5.32,-9,1.13,-.37,.13,.53,5500)
motor('MP421',11.7,4.07,.36,-13.4,1.025,.14,.47,.89,5600)
motor('MP421',15.02,2.96,6.24,-13.8,.83,-.22,.32,.68,3850)
motor('W11',17.31,3.24,2.25,-12.3,.87,.18,.72,.31,4800)
fx('Foley',19.65,2.52,7.39,-9.7,1.13,.2,.37,.55,2000)
motor('Motors',20.47,3.72,11.96,-3.3,1.03,[(0,-.4),(3.6,.43)],.48,.58,5900)
motor('RB20',23.76,3.62,.4,-12.05,.94,[(0,-.33),(3.3,.31)],.32,.49,5150)
motor('W11',26.84,3.59,4.32,-14.2,.82,.06,.54,.74,3300)
motor('Motors',29.76,3.05,17.86,-5,.925,.26,.4,.54,4250)
fx('Foley',32.27,.64,.266,-5,.587,.06,.02,.17,3800)
amb('Foley',32.17,9.74,23.24,-3,.615,.17,.52,.88,3300)
motor('Motors',32.56,5.89,21.98,[(0,-9),(3,-3.6),(5.6,-6.6)],.966,-.34,1.04,.73,3870)
motor('MP421',35.25,6.44,.23,-12.5,.81,[(0,.46),(3.5,.08),(6.4,-.49)],1.1,.92,3600)
fx('Foley',41.79,1.92,.06,-2,.837,-.16,.04,.24,11500)
fx('Foley',43.66,.74,1.83,-2.7,1.05,.05,.02,.12)
motor('RB20',42.73,4.29,0.,[(0,-19),(1.61,-12),(3.21,-8.94),(4.2,-14)],[(0,.42),(1.2,.56),(3.87,1.08)],-.03,.8,.34,4840)
motor('W11',44.47,2.47,.17,-10.75,.93,.1,.12,.26,5400)
# 远处先闻其声。由实渲的车位和摄影机四元数决定每台引擎的距离衰减、声像和多普勒位移。
def passby():
    path=np.load(D/'fly-motion.npz');cams=path['views'][2:-2];poses=path['cars'][:,2:-2]
    basis=Rotation.from_quat(cams[:,[4,5,6,3]]).as_matrix()
    ix=np.arange(0,363);tt=ix/fps
    options=['W11','MP421','RB20','RB20','W11','RB20','W11','RB20','W11','RB20','MP421','MP421']
    for i,kind in enumerate(options):
        loc=poses[i,ix,1:3]
        delta=np.stack((loc[:,1],loc[:,0]-1.6,np.full(len(ix),.46)),axis=-1)-cams[ix,:3]
        d=np.linalg.norm(delta,axis=-1)
        pan=np.sum(basis[ix,:,0]*delta,axis=1)/d
        # 当摄影机已追平车队，多普勒回到正常转速。
        doppler=343/(343+np.gradient(d,tt))
        rate=doppler*(.88+.023*(i%6)+.045*np.sin(i*1.7+tt*.54))
        rate*=1+.068*step(tt,2.1,5.6)
        t0=1.14+.23*(i%5);t=np.arange(round((7.51-t0)*S))/S+t0
        sample=np.cumsum(np.interp(t,tt,rate))+(.94+.13*(i%7))*S
        src=clips[kind];index=sample.astype(int)
        assert index.max()<len(src)-1
        f=(sample-index)[:,None]
        a=src[index]*(1-f)+src[index+1]*f
        a=eq(a,52,'highpass')
        a0=eq(a,1150);a1=eq(a,9300)
        mix=np.interp(t,tt,1/(1+(d/27.)**1.32))
        a=a0+(a1-a0)*mix[:,None]
        p=np.interp(t,tt,pan)*.89
        vol=(10/(d+5.8))**.717*(1.22 if i in (6,10) else .86)
        gain=db(-12.65)*np.interp(t,tt,vol)*step(t,t0,t0+1.54)*(1-step(t,6.9,7.5))
        start=round((47+t0)*S)
        engines[start:start+len(t)]+=position(a,p)*gain[:,None]
passby()
amb('Motors',46.61,7.05,21.84,-5.85,.947,.21,.9,.86,1520)
motor('RB20',46.91,6.56,3.29,-14,.72,.17,1.62,.73,970)
fx('wind',46.94,13.51,0,[(0,6),(3,9),(5.54,6.7),(6.15,3.5),(6.55,4.4),(6.92,1.4),(7.22,-10),(8,-18),(8.56,-4),(9,8)],1.,0,.28,.72)
fx('wind',52.62,1.73,6.91,1.65,1.11,[(0,.62),(.99,-.69)],.165,.25,12300,55)
fx('wind',52.21,1.95,5.17,2.85,.768,[(0,-.29),(1.67,.45)],.18,.48,6100,31)
fx('Foley',53.49,1.16,20.37,-2.7,1.13,-.32,.12,.42,11400,2600)
amb('Foley',53.21,8.72,23.153,2.6,.659,.03,.7,1.18,3500)
motor('W11',53.74,6.93,1.23,-8.9,[(0,.825),(1.18,.97),(2.35,1.09),(3.15,1.18),(3.31,1.03),(6.89,1.19)],[(0,.52),(2.5,.29),(5.85,-.343)],.52,.7,7900)
motor('MP421',54.06,6.51,1.76,-11,1.046,[(0,-.8),(2.31,-.56),(6.5,-.064)],.45,.69,6200)
motor('Motors',54.26,7.49,6.87,-5.4,1.14,.14,.95,.9,4800)
# 斜前方跟拍入位，降挡与入位速度相应。
motor('RB20',60.03,8.01,.73,-9.52,[(0,1.04),(4.53,1.13),(7.82,.85)],[(0,-.5),(3,.14),(7,.33)],.69,.7,6830)
motor('Motors',60.05,10.14,8.32,-6.5,.91,.12,.74,2.02,5400)
amb('Foley',60.2,8.51,16.44,1.4,.52,-.07,.68,1.17,3200)
motor('MP421',60.61,7.63,1.52,-13.35,1.075,.37,.42,1.11,4740)
motor('W11',65.7,5.11,5.71,-11.55,.798,[(0,-.33),(4.01,.19)],.57,.92,3500)
motor('RB20',67.4,5.33,6.3,-12.55,.684,.28,.87,.86,2700)
motor('W11',69.87,4.53,6.99,-13.36,.643,-.14,.74,1.57,1740)
amb('Foley',69.35,10.36,23.53,-6,.491,.04,1.26,2.05,1550)
for j in range(5):
    fx('Foley',74.49+.75*j,.20,.32,-3.24,1.18-.083*j,-.23+.115*j,.005,.091,6400)
motor('Motors',73.32,5.08,22.09,-7.1,.845,.02,.97,.28,3100)
motor('RB20',75.53,2.74,.21,-10.3,[(0,.535),(2.69,.845)],-.2,.65,.12,2300)
# 熄灯、冲刺与车载视角。单独留出轮胎过水的声场。
motor('W11',78.49,5.22,.46,-7.5,1.03,-.21,.09,.46,8600)
motor('MP421',78.62,5.52,.14,-11.2,.981,[(0,.33),(3.8,.57),(5.44,.16)],.48,.55,6200)
motor('RB20',78.51,5.92,.791,-11.87,.93,-.51,.17,.89,4800)
amb('Foley',78.61,6.8,7.27,.93,.734,.22,.62,1.07,4200)
motor('Motors',81.42,7.25,10.67,-6.31,1.12,.145,.69,.76,6750)
cockpit()
fx('wind',83.11,1.94,5.27,-6.4,1.026,-.3,.21,.42,2900)
# 实速进场，贴地收近前轴。前轮 89.38 秒触水，90.11 秒后轮已全速，随后转向车尾。
motor('RB20',87.36,5.23,1.28,[(0,-12),(.98,-8.44),(1.63,-15.81),(2.37,-17.2),(2.76,-11.28),(2.98,-12.58),(3.29,-8.29),(3.62,-9.11),(4.27,-10.6),(5.14,-23.6)],[(0,1.064),(.96,1.115),(1.64,.499),(2.59,.433),(2.78,1.147),(3.14,1.003),(4.12,1.096),(4.83,.934),(5.14,.88)],[(0,-.17),(1.7,.19),(2.53,-.22),(2.85,.53),(3.24,.064),(4.62,.093)],.19,.36,6900)
amb('Foley',84.32,7.68,23.12,2.16,.769,-.2,.42,.71,5500)
# 前轮保留低沉的水膜撕开声，尾胎以原速和高频细水珠贴近镜头，再向左右铺开。
fx('splash',88.824,1.63,.883,[(0,3.4),(.65,4.36),(1.06,7.72),(1.53,.57)],.748,[(0,.24),(.72,.12),(1.27,-.32)],.21,.41,7900,57)
fx('splash',89.751,2.13,.957,[(0,2.07),(.36,7.56),(.61,11.42),(1.07,7.4),(1.92,-2.5)],1.106,[(0,-.62),(.344,-.36),(.538,.29),(.85,.13),(1.36,-.38)],.212,.52,15300,72)
fx('splash',90.027,.904,3.212,10.88,1.261,-.41,.082,.312,15440,621)
fx('splash',90.078,.739,3.228,9.08,1.119,.51,.094,.26,14800,973)
# 玻璃收到后轮溅起的水时，短促的近场水声在两侧展开，再从加速引擎前让开。
fx('splash',90.13,.83,1.521,[(0,8.63),(.09,13.6),(.32,9.19),(.81,-3.6)],1.37,[(0,.06),(.3,-.69),(.7,-.21)],.088,.36,15700,1700)
fx('splash',90.197,.53,1.773,10.42,1.47,.73,.057,.282,16300,2240)
fx('wind',89.891,1.827,5.173,1.81,1.03,[(0,-.42),(.505,.36),(.927,.03)],.276,.55,5600,84)
motor('MP421',91.55,5.9,1.025,-10.85,1.037,[(0,.31),(2.72,-.14),(5.52,-.64)],.62,1.16,6150)
motor('W11',92.16,6.9,.48,-9.18,1.15,[(0,-.56),(3.23,.38),(6.7,.66)],.71,.83,6700)
motor('Motors',92.24,7.02,14.02,-4.53,1.,.04,.48,.82,5400)
amb('Foley',92,7.18,16.38,1.7,.675,0,.89,1.09,3900)
fx('Foley',95.63,1.12,20.22,-3.5,1.027,-.16,.16,.38,14100,2400)
motor('RB20',96.34,6.95,1.38,-10.3,1.08,.31,.89,.7,5640)
# 追车的较短水洼只用一次冲击，声像随亮雾向画面左侧退去。
fx('splash',98.434,2.19,.423,[(0,.3),(.57,4.35),(.78,6.24),(1.,1.21),(1.86,-6.4)],1.187,[(0,.22),(.62,.24),(.97,-.345),(1.72,-.47)],.27,.58,11200)
amb('Foley',98.21,8.31,23.09,2.49,.704,.17,1.46,.59,5400)
# 过线前的并排升格，车群声向远处退去。X01 恢复全速时与摄影机错开，声像迅速越过左侧。
motor('Motors',98.51,7.99,21.79,[(0,-2.42),(3.96,-2.42),(4.57,-10.7),(6.78,-13.31),(7.71,-1.95)],
      [(0,1.021),(4.01,1.021),(4.68,.59),(6.87,.55),(7.77,1.12)],
      [(0,.19),(3.99,-.24),(5.1,-.12),(7.88,.32)],.67,.175,8000)
motor('MP421',99.31,7.23,1.087,[(0,-11.07),(3.21,-11.07),(3.78,-15.64),(5.18,-17.24),(6.15,-13.48),(6.89,-8.74)],
      [(0,1.063),(3.19,1.063),(3.65,.468),(6.06,.511),(6.47,.67),(6.92,1.091),(7.07,1.16),(7.23,.85)],
      [(0,-.5),(2.54,-.5),(3.19,-.05),(4.28,.07),(6.22,.33),(6.96,.48),(7.065,.32),(7.2,-.47)],.85,.127,6450)
motor('W11',102.18,4.36,2.46,[(0,-8.32),(.35,-8.32),(.92,-11.73),(1.86,-12.38),(3.19,-8.61),(3.95,-5.89),(4.17,-6.33),(4.36,-10.6)],
      [(0,1.05),(.35,1.066),(.7,.515),(1.32,.443),(3.26,.516),(3.52,.663),(3.85,.939),(4.09,1.186),(4.17,1.15),(4.36,.87)],
      [(0,.23),(1.4,.23),(3.32,.15),(4.107,.14),(4.153,.02),(4.191,-.23),(4.237,-.53),(4.32,-.79)],.31,.074,9400)
fx('wind',105.095,1.58,5.222,2.84,.882,[(0,.27),(1.17,.17),(1.4,-.72)],.17,.16)
# 展厅只留前一镜的微弱空间衰减和机械通风，画面停稳后直接收住。
amb('Foley',106.38,8.12,23.4,-18.2,.61,-.05,.67,1.58,1680)
fx('Foley',106.41,1.93,.28,-13.44,.676,-.14,.045,.73,2300)
profile=np.arange(48*S)/S
engines[:len(profile)]*=db(-1.87*step(profile,6.53,7.23)*(1-step(profile,38.6,41.43)))[:,None]
mix=score+effects+engines+room
# 赛道两侧的短反射和空场回响，反射不作用于配乐。
for d,g,cut in [(.044,-17.3,4520),(.085,-20.4,3140),(.149,-22.6,2270),(.234,-23.3,1800),(.394,-29.3,1180),(.632,-31.8,940)]:
    n=round(d*S);mix[n:]+=eq(engines[:-n,::-1],cut)*db(g)
mix=eq(mix,25,'highpass')
mix*=1.11
# 2026-12-27 Codex。前胎特写延长一秒。保持后轴的多普勒、撞击和声像逐样本对齐。
def front_splash(source):
    from scipy.interpolate import CubicSpline
    from race import splash_clock
    offset=int(87.5*S)
    first,last=offset+82000,offset+121000
    ticks=np.arange(87000,dtype=np.float64)
    times=np.fromiter((splash_clock(82+t/1000) for t in ticks),dtype=np.float64,count=len(ticks))
    dry=CubicSpline(np.arange(-8,39008),source[first-8:last+8])(1000*(times-82))
    t=ticks/S
    # 慢动作保留水珠细小的脆声，原始拟音的高频从前胎方向掠往侧箱，尾胎冲击前退掉。
    edge=step(t,.13,.57)*(1.-step(t,1.47,1.801))
    pos=(1.485+t*.81)*S
    src=clips['splash']
    grains=np.column_stack([np.interp(pos,np.arange(len(src)),ch) for ch in src.T])
    grains=eq(eq(grains,13100),840,'highpass')
    detail=position(grains,.40-.74*step(t,.31,1.57))
    dry+=detail*(edge*db(6.5))[:,None]
    return np.concatenate((source[:first],dry.astype('f4'),source[last:]))
mix=front_splash(mix)
assert len(mix)==5544000
peak=maximum_filter1d(np.max(np.abs(mix),axis=1),size=1835,mode='nearest')
gain=uniform_filter1d(uniform_filter1d(np.minimum(1.,db(-1.69)/np.maximum(peak,.00001)),716),585)
mix*=gain[:,None]
mix[-13440:]*=np.linspace(1,0,13440)[:,None]
print('master',mix.shape,'peak',np.abs(mix).max(),'rms',np.sqrt(np.mean(mix**2)),'limiter',gain.min())
assert np.isfinite(mix).all() and np.abs(mix).max()<1
wavfile.write(D/'mix-detail.wav',S,mix.astype('float32'))

