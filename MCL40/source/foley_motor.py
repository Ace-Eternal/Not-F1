"""2026-12-27 · Codex。启动、六缸脉冲、进排气、回落和余转。声音用于摄影演示。"""
from foley_stage import SR, TAU, active_rms, air_change, clock, ease, filt, gate, noise, phase, samples
from foley_mechanics import relay, strike

import numpy as np
from scipy import interpolate, signal


def _shape(t, keys):
    points = np.asarray(keys)
    return interpolate.PchipInterpolator(*points.T)(np.clip(t,points[0,0],points[-1,0]))


def starter(stage, at, ignition):
    rng = stage.rng
    relay(stage,at,-.23,-20.1)
    strike(stage,at+.053,'clevis',-21.9,-.14,.72,.74,-4.2)
    strike(stage,at+.109,'shell',-19.7,.04,.75,.61,-5.)
    t = clock(ignition-at+.17)
    speed = _shape(t,[(0.,0.),(.05,.41),(.24,.94),(.49,.98),(.68,.91),(.81,1.03),(.99,.4)])
    speed += .018*air_change(rng,t,113.)
    compression = phase(28.*speed)
    torque = .81 + .16*np.sin(compression+.15) + .084*np.sin(compression*2.)
    motor = phase((speed-.026*np.sin(compression))*(624.+19.*air_change(rng,t,8.)))
    y = noise(rng,len(t),185,654) + .47*noise(rng,len(t),412,2479)
    y += .41*np.sin(motor) + .31*np.sin(motor*1.91) + .12*np.sin(motor*3.73)
    y += noise(rng,len(t),42,197)*.87
    stage.play(at+.102, y*torque*gate(t,.061,.211),-22.4,-.14,-5.6,.00278)
    strike(stage,ignition+.072,'spring',-22.1,-.12,.82,.74,-5.)


def _curve(t,rng):
    # 拍摄时的空载指令。以引擎特写开始，两次给油都应留出自然的拖转与回落。
    rpm = _shape(t,[(0.,605),(.077,1630),(.205,3809),(.39,4754),(.67,3994),(.97,3283),
                    (1.37,3470),(1.78,3389),(2.13,3442),(2.43,4471),(2.90,6132),
                    (3.13,6628),(3.37,6027),(3.87,4315),(4.49,3380),(4.80,3540),
                    (5.18,3405),(5.74,3478),(6.09,3440),(6.28,4315),(6.71,7115),
                    (7.08,8316),(7.25,8462),(7.47,7591),(8.05,4711),(8.54,3530),
                    (8.79,3366),(9.03,3460),(9.41,3381),(9.54,3272),(9.75,2470),
                    (10.1,1278),(10.5,391),(10.72,0)])
    throttle = _shape(t,[(0.,.28),(.09,.81),(.34,.72),(.5,.17),(.74,.075),(1.26,.15),
                         (2.00,.16),(2.24,.63),(2.76,.82),(3.07,.72),(3.19,.012),
                         (3.95,.019),(4.41,.149),(5.89,.174),(6.083,.41),(6.35,.95),
                         (6.93,.97),(7.12,.834),(7.23,.016),(8.03,.004),(8.56,.186),
                         (9.27,.14),(9.45,.06),(9.51,0.)])
    wobble = (37.*air_change(rng,t,7.) + 23.*air_change(rng,t,18.4)
              + 24.*air_change(rng,t,39.)+7.*air_change(rng,t,115.))
    rpm = np.maximum(0.,rpm+wobble*(1.27-.71*throttle))
    rpm *= (1.+.00242*np.sin(phase(.05*rpm)))
    return rpm,throttle


def _strikes(t,rpm,gas,rng):
    # 一个四冲程循环有六个脉冲。左右气缸交替，传至汇流口时的延迟和压力并不相同。
    cycles = np.cumsum(rpm)/(120.*SR)
    slots = np.arange(0,int(cycles[-1]*6.))
    cylinders = slots%6
    angle = np.array([.0,.00287,.00117,-.00212,.00308,-.00156])[cylinders]
    offset = np.interp(slots/6.+angle,cycles,t)
    power = np.interp(offset,t,gas)
    dwell = np.array([.00011,.00049,.00035,.00007,.00024,.00051])[cylinders]
    arrival = offset + dwell + rng.normal(size=len(slots))*(.000099-.000064*power)
    raw = arrival*SR
    pos = np.floor(raw).astype(int)
    index = (pos>=0)&(pos+1<len(t))
    cylinders, power, arrival = cylinders[index], power[index], arrival[index]
    pos, mix = pos[index], raw[index]-pos[index]
    # 收油时部分脉冲减弱，点火刚开始的几个循环不稳定。
    fuel = .913 - .036*power + rng.normal(0.,1.,len(pos))*(.206-.148*power)
    fuel *= np.array([1.15,.66,1.03,.9,.987,.744])[cylinders]
    skip = .037 + .28*(1.-ease(power,.014,.166)) + .30*(1.-ease(arrival,.0,.188))
    fuel *= np.where(rng.random(len(pos)) < skip,.19,1.)
    fuel *= (1.-ease(arrival,9.482,9.624))
    banks = np.zeros((2,len(t)))
    bank = cylinders%2
    np.add.at(banks,(bank,pos),fuel*(1.-mix))
    np.add.at(banks,(bank,pos+1),fuel*mix)
    return banks,cycles


def _norm(x):
    return x/max(1.e-8,np.sqrt(np.mean(x*x)))


def _collector(x, left, rng):
    # 高压正波、管口反射和汇流腔反射。每条支路先经过管道再汇入同一尾管。
    t = clock(.013)
    positive = np.exp(-t/.00037)-np.exp(-t/.000044)
    core = positive - .21*np.exp(-t/.00138)
    outgoing = signal.oaconvolve(x,core)[:len(x)]
    wave = outgoing.copy()
    for delay,amount in (((.00164,-.59),(.00297,.249),(.00429,-.12)) if left
                         else ((.00183,-.51),(.00338,.305),(.00466,-.096))):
        idx = samples(delay)
        wave[idx:] += amount*outgoing[:-idx]
    exposed = _norm(filt(wave,53,3460))
    puff = signal.oaconvolve(x,np.exp(-t/.0014))[:len(x)]
    breath = _norm(puff) * (.167*noise(rng,len(x),104,1025)+.072*noise(rng,len(x),681,5460))
    return np.tanh(.68*(exposed + breath))


def _exhaust(stage,at,t,gas,cycles,banks):
    rng = stage.rng
    pressure = _collector(banks[0],True,rng) + .84*_collector(banks[1],False,rng)
    box = np.zeros_like(t)
    # 高频的管口齿音受涡轮和远近机位影响。侧面转场后，近场低频转入棚内反射。
    for low,high,amount in ((43,245,1.03),(198,510,1.12),(441,1053,.853),
                            (1025,1855,.569),(1780,3882,.336),(3621,7878,.152)):
        box += amount*_norm(filt(pressure,low,high,order=2))
    grain = noise(rng,len(t),56,340)*.21 + noise(rng,len(t),368,2526)*.145
    # 单独塑造排气脉冲的正负压力斜率，阀门打开时增强喷流的粗糙度。
    differential = _norm(filt(banks[0]-.85*banks[1],215,2611,order=1))
    rippled = box + grain + .297*differential
    blast = np.tanh(rippled*(1.+gas*.76)*.603+.253)
    edge = _norm(filt(np.maximum(rippled-.187,0.),560,5930))
    blast += (.074+.064*gas)*edge
    # 缸盖和尾壳有各自的振动。对低阶压力的轻微增强保持小扬声器上的机械质感。
    structure = np.sin(TAU*cycles*3 + .37*air_change(rng,t,52.))
    structure += .81*np.sin(TAU*cycles*2+.86*air_change(rng,t,39.))
    bass = (.59*noise(rng,len(t),43,147)+.22*structure)
    rear = 1.-ease(t,1.55,2.32)
    side = 1.-ease(t,5.60,6.18)
    closeness = .663+.256*side+.314*rear
    volume = (.391+.687*gas)*(.96+.062*air_change(rng,t,23.))
    volume *= (.71+.29*ease(t,.032,.148))*(1.-ease(t,9.46,9.78))
    close = .53+.47*side
    grumble = filt(blast, hi=1520)
    direct = (blast*close + grumble*(1.-close))*volume
    direct *= gate(t,.012,.93)
    pan = .035 + .31*ease(t,1.61,2.54) - .44*ease(t,5.47,6.39)
    stage.play(at,direct*closeness,-12.3,pan,-6.22,.00213)
    stage.play(at,bass*volume*closeness*gate(t,.009,.674),-19.72,pan*.36,-7.4)
    # 节气门回落后，个别管内压力波较重，避免用夸张的连续爆响。
    for mark,level in ((.038,-18.3),(.086,-16.7),(.192,-18.),(3.29,-22.3),(3.46,-24.),
                       (7.35,-20.05),(7.593,-23.),(9.508,-24.)):
        time = clock(.215)
        spit = noise(rng,len(time),88,652)+.44*noise(rng,len(time),412,3428)
        spit += noise(rng,len(time),31,138)*.932
        spit *= gate(time,.00117,.056)*np.exp(-time/.022)
        stage.play(at+mark,spit,level,float(np.interp(mark,t,pan)),-4.3,.00186)


def _intake(stage,at,t,rpm,gas,cycles,banks):
    rng = stage.rng
    # 不同距离的支路、气门座与进气口，多层振动共用曲轴角度。
    drive = _norm(filt(banks[0]+banks[1],932,5912))
    metal = noise(rng,len(t),533,3440)
    rough = noise(rng,len(t),219,1391) + .46*noise(rng,len(t),1701,6798)
    x = (.49*metal+.193*drive)*(.83+.3*np.sin(TAU*cycles*3))
    x += .48*rough*np.maximum(gas+.1,0.)**.5
    x *= gate(t,.072,.786)*(.69+.31*gas)*(1.-ease(t,9.646,10.682))
    stage.play(at,x,-26.34,-.315+.45*ease(t,5.48,6.3),-6.1,.00242)
    # 涡轮响度和频谱滞后于排气压力，不对单个音高做整齐的扫频。
    target = rpm/8500.*(.61+.4*gas)
    alpha = 1.-np.exp(-1./(.192*SR))
    spool = signal.lfilter([alpha],[1.,alpha-1.],target)
    whistle = phase(np.maximum(0.,spool*1810.+61.*air_change(rng,t,63.)))
    compressor = noise(rng,len(t),1630,6450) + .41*noise(rng,len(t),3945,10115)
    compressor += .443*np.sin(whistle) + .177*np.sin(whistle*2.669)
    compressor *= np.minimum(1.,spool)**1.48
    stage.play(at,compressor*gate(t,.08,.314),-28.71,.243,-5.7)
    spill = np.maximum(spool*1.24-gas,0.)
    vent = noise(rng,len(t),891,6513)*spill**1.763
    vent *= .77 + .235*np.sin(phase(16.+41.*spill))
    stage.play(at,vent*gate(t,.073,.334),-26.2,.33,-5.4)


def engine(stage,at):
    t = clock(11.74)
    rpm,gas = _curve(t,stage.rng)
    banks,cycles = _strikes(t,rpm,gas,stage.rng)
    _exhaust(stage,at,t,gas,cycles,banks)
    _intake(stage,at,t,rpm,gas,cycles,banks)
    strike(stage,at+9.41,'contact',-28.2,-.158,.74,.92,-4.)
    strike(stage,at+9.962,'shell',-29.2,.146,.8,.75,-5.6)
