"""2026-12-27 · Codex。利用接触、振动和摩擦的瞬态合成摄影棚内的车辆动作声。"""
from foley_stage import SR, TAU, active_rms, air_change, clock, ease, filt, gate, noise, phase, samples

import numpy as np
from scipy import signal

# 同一碰撞激励外壳、支架和接触面。频率以赫兹、振幅衰减时间以毫秒计。
BODIES = {
    'lever': ((387,864,1275,2169,3614,5129,7635),(7,9,12,6,11,5,3)),
    'contact': ((255,603,969,1431,2192,3305,6345),(12,8,11,19,10,6,4)),
    'clevis': ((202,333,752,1239,1824,3284,6062),(13,14,9,21,13,7,3)),
    'ring': ((176,274,633,942,1781,2667,4857),(32,17,11,39,15,23,9)),
    'shell': ((93,158,253,418,647,1246,2588),(36,24,19,12,14,11,3)),
    'spring': ((330,581,1178,1943,2799,4305,8773),(8,6,8,13,14,10,4)),
}


def impact(rng, body, scale=1., hardness=1.):
    """以不同材质的短时共振描述同一结构传来的重心、边沿和回跳。"""
    freq,tau = BODIES[body]
    t = clock(.243)
    attack = 0.000117 / hardness
    elapsed = np.maximum(t - attack,0.)
    rates = scale * np.asarray(freq) * rng.normal(1.,.015,len(freq))
    decay = .001 * np.asarray(tau) * rng.uniform(.81,1.28,len(tau))
    modes = np.zeros_like(t)
    for i,(hz,dt) in enumerate(zip(rates,decay)):
        amplitude = rng.uniform(.72,1.2) * (.79+.06*hardness)**i
        amplitude *= np.clip(hardness,.52,1.5)**(.33*i)
        modes += amplitude*np.sin(TAU*elapsed*hz + rng.normal(0,.37))*np.exp(-elapsed/dt)
    # 把最初的干接触与亚毫秒的回弹分开，避免只有共振峰的钟鸣感。
    contact = noise(rng,len(t),440*scale,min(17800.,8400.*hardness))
    after = noise(rng,len(t),235*scale,min(16180.,4280.*hardness))
    x = modes + contact*np.exp(-t/.00185)*(2.45*hardness)
    x += after * np.exp(-t/.011)*.92
    x += .42*np.roll(contact,samples(.0006))*np.exp(-abs(t-.00217)/.00198)
    if body in ('shell','ring'):
        x += 1.6*noise(rng,len(t),48,237)*np.exp(-t/.026)
    return np.tanh(x*.27)*gate(t,attack,.02)


def strike(stage, at, body, db, pan, scale=1., hard=1., wet=-7.):
    x = impact(stage.rng,body,scale,hard)
    stage.play(at,x,db,pan,wet,.0012 if body=='lever' else .0024)


def _rough(rng,t,events,ms,change):
    """静摩擦微跳，疏密随接触面相对速度变化。"""
    n = len(t)
    center = np.cumsum(np.maximum(change,.005))
    positions = np.searchsorted(center,rng.uniform(0,center[-1],events))
    spikes = np.zeros(n)
    spikes[positions] = rng.lognormal(0.,.48,events)
    decay = np.exp(-np.arange(samples(ms*.006))/(.001*ms*SR))
    return np.convolve(spikes,decay,mode='full')[:n]


def room(stage,duration):
    rng = stage.rng
    # 稳态气流由左右上方的远处送风和正面低频风压组成。轨道移动时仅略有变化。
    t = clock(duration)
    gain = (.81 + .22*ease(t,.52,2.59) - .16*ease(t,10.,12.3)
            +.21*ease(t,16.6,17.8) - .17*ease(t,20.5,23.2)
            -.14*ease(t,33.1,35.1) - .38*ease(t,44.6,47.46))
    gain *= gate(t,.46,1.875)
    for side in (-1,1):
        flow = .83*noise(rng,len(t),88,404)
        flow += .49*noise(rng,len(t),299,1285)
        flow += .26*noise(rng,len(t),900,5330)
        flow += .15*noise(rng,len(t),3290,9520)
        flow *= 1 + .09*air_change(rng,t,1.22) + .06*air_change(rng,t,7.6)
        stage.play(0, flow*gain,-40.7,.85*side,-7.5)
    h = noise(rng,len(t),31,91,3)
    quiet = phase(47.22 + 1.42*air_change(rng,t,1.18))
    h += .16*np.sin(quiet)+.07*np.sin(quiet*2.7)
    stage.play(0,h*gain,-33.4,0.,-5.)
    # 开通电源后的低频结构传导，避免持续单一纯音。
    t = clock(47.74-.62)
    blades = phase(94.45 + .72*air_change(rng,t,6.) + .58*air_change(rng,t,.94))
    air = noise(rng,len(t),140,542)
    air *= 1.+.24*np.sin(blades)
    air += .37*noise(rng,len(t),66,149)
    air += .31*noise(rng,len(t),476,1490)
    stage.play(.62,air*gate(t,.96,1.87),-40.,-.34,-5.)


def travel(stage, at, pre, post, db, left, right, weight=1., wet=-6.):
    """匀速掠过随距离改变中高频，低频扰动先到、尾部缓慢离开。"""
    t = clock(pre+post)
    rng = stage.rng
    d = t-pre
    u = np.where(d<0.,d/pre,d/post)
    pan = left + (right-left)*ease(u,-.78,.81)
    width = np.exp(-np.square(u*2.21))
    flick = 1. + .113*air_change(rng,t,8.) + .064*air_change(rng,t,24.)
    body = (noise(rng,len(t),42,155) + .82*noise(rng,len(t),80,327))*weight
    x = body*np.exp(-((u+.11)*1.86)**2)
    x += .89*noise(rng,len(t),230,945)*width
    x += .43*noise(rng,len(t),641,2915)*width**1.64
    x += .23*noise(rng,len(t),1190,8964)*width**2.98
    stage.play(at-pre,x*gate(t,.45*pre,.56*post)*flick,db,pan,wet,.0032)


def lights(stage,at,pan,db):
    # 接触器先有小片簧，随后金属柜里主触点吸合。光源本身安静。
    strike(stage,at-.009,'spring',db-4.,pan,.97,.89,-3.8)
    strike(stage,at,'contact',db,pan,.82,.81,-3.8)
    strike(stage,at+.0127,'shell',db-.52,pan,.78,.59,-3.4)
    strike(stage,at+.042,'contact',db-10.,pan,.92,.63,-2.8)
    t = clock(.62)
    x = noise(stage.rng,len(t),44,142) + .49*noise(stage.rng,len(t),167,795)
    x *= gate(t,.016,.08)*np.exp(-t/.108)
    stage.play(at,x,db-3.7,pan*.51,-4.8)


def relay(stage, at, pan, db):
    strike(stage,at,'spring',db-2.,pan,1.04,1.08,-9.)
    strike(stage,at+.0036,'contact',db,pan,1.13,.98,-10.)
    strike(stage,at+.0116,'lever',db-5.9,pan,1.07,.91,-8.)
    strike(stage,at+.036,'lever',db-15.,pan,1.12,.67,-7.)


def _seal(stage, start, end, pan, weight, rear):
    rng = stage.rng
    duration = end-start
    t = clock(duration)
    u = t/duration
    rate = np.sin(np.pi*u)**.79
    edge = gate(t,.038,.025)
    grain = _rough(rng,t,261 if rear else 188,.92,rate)
    flow = noise(rng,len(t),351,1817) + .583*noise(rng,len(t),1690,6910)
    flow += .372*noise(rng,len(t),6180,11757)
    coat = air_change(rng,t,13.)
    x = flow*(.68*rate+.21)*(.78+.12*coat+.31*grain)
    # 低沉的结构传导，与液压阀流动分层。
    f = 293. if rear else 378.
    drive = phase((.67+.42*rate+.057*coat)*f)
    x += (.71*noise(rng,len(t),119,372)+.57*noise(rng,len(t),281,677))*(.32+rate)
    x += (.5*np.sin(drive) + .232*np.sin(3.26*drive))*rate**1.2
    x *= .77+.27*ease(t,.035,.187)-.36*ease(u,.71,.91)
    x += (.042+.26*rate)*np.sin(.52*drive)*np.sin(phase(396.*rate)+.15*coat)
    x += filt(grain,2110,6970)*2.64
    stage.play(start,x*edge,weight,pan,-6.7,.0021)
    # 首尾有极短的压力卸载，泄放尾部保留机械空间感。
    for trigger,level,decay in ((start,weight-1.8,.048),(end-.036,weight-3.0,.086)):
        t = clock(.318)
        y = noise(rng,len(t),810,5420)+.27*noise(rng,len(t),4480,9840)
        y *= gate(t,.009,.057)*np.exp(-t/decay)
        stage.play(trigger,y,level,pan,-7.8)


def wing(stage,start,end,rear=False):
    # 从片叉到连杆的机械余隙，前翼是两支作动器，后翼只有中央一支。
    locations = ((-.15,0.),) if rear else ((-.54,0.),(.41,.007))
    level = -19.76 if rear else -23.05
    for pan,delta in locations:
        onset = start + delta
        stop = end + delta/2
        k = .76 if rear else 1.03
        strike(stage,onset-.015,'spring',level-5.3,pan,k*1.05,1.)
        strike(stage,onset,'clevis',level-2.7,pan,k,.85)
        strike(stage,onset+.026,'shell',level-4.5,pan,k,.55)
        _seal(stage,onset+.021,stop-.009,pan,level-5.12,rear)
        strike(stage,stop-.003,'clevis',level,pan,k*.97,.94)
        strike(stage,stop+.005,'shell',level-1.8,pan,k*.86,.59)
        strike(stage,stop+.019,'spring',level-9.4,pan,k*1.24,.97)
    travel(stage,end-.188,.734,.471,-28.32 if rear else -30.24,-.25,.21,1.34)


def _spline_rub(stage,at,pan,level):
    # 弹簧销首次离开轮芯时先擦过几个齿面。短暂的纵向刮擦激励同一只轮的共振。
    rng = np.random.default_rng(713 if pan<0 else 719)
    t = clock(.81)
    x = np.zeros_like(t)
    for k,d in enumerate((.004,.041,.078,.096,.113,.127,.14,.158,.173,.19,.214,.245)):
        i = samples(d+rng.uniform(-.002,.002))
        a = .78-(k/17.)+rng.uniform(.015,.15)
        x[i:i+4] = a*np.array([.51,1.,.8,.2])
    x += rng.normal(0.,.018,len(t))*gate(t,.023,.67)
    y = np.zeros_like(t)
    # 同一钢件的不同振型由微跳重复激励，向车外移动时逐渐受胶圈制动。
    for f,q,amount in ((544.,12.,.45),(987.,29.,.62),(1672.,44.,.82),
                       (3213.,67.,.68),(4392.,47.,.43),(6730.,53.,.23)):
        b,a = signal.iirpeak(f*rng.uniform(.953,1.059),q,fs=SR)
        mode = signal.lfilter(b,a,x)
        y += amount*mode/active_rms(mode)
    y *= gate(t,.003,.359)
    stage.play(at,y,level,pan,-7.6,.00177)


def wheels(stage,release,start,end):
    # 四只锁母几乎同时脱开，相机近侧稍先到达。后轮的声像和高频都更收敛。
    for delta,p,near in ((0.,-.62,True),(.014,.59,True),(.026,-.34,False),(.038,.31,False)):
        rng = stage.rng
        at = release + delta
        level = -22.25 if near else -28.33
        wet = -8.4 if near else -3.
        strike(stage,at-.019,'spring',level-6.,p,1.19,.89,wet)
        strike(stage,at,'ring',level,p,.86,.94,wet)
        strike(stage,at+.006,'shell',level-1.7,p,.93,.72,wet)
        strike(stage,at+.030,'contact',level-6.,p,.96,.89,wet)
        strike(stage,at+.048,'spring',level-9.2,p,1.01,.92,wet)
        duration = end-start
        t = clock(duration)
        u = t/duration
        speed = np.sin(np.pi*u)
        pan = p*(1.+.35*ease(t,0.,duration))
        # 花键脱离时段很短。之后只剩轻微导轨和轮胎挪动的摩擦。
        snap = _rough(rng,t,391,1.34,np.maximum(.08,speed)*(1.-ease(u,.16,.55)))
        s = (.283 + .60*snap)*(1.-ease(u,.175,.414))
        rubbing = noise(rng,len(t),1540,7310)*s
        rolling = noise(rng,len(t),64,284)+.53*noise(rng,len(t),137,596)
        rolling *= speed**.92*(.85+.14*air_change(rng,t,17.))
        rubbing += .35*rolling + .20*noise(rng,len(t),258,2380)*speed**1.37
        rubbing += .26*filt(snap,882,6750)
        stage.play(start+delta,rubbing*gate(t,.087,.15),level-8.1,pan,wet,.00262)
        if near:
            _spline_rub(stage,start+delta+.035,p,level-6.78)
        strike(stage,start+.37+delta,'ring',level-12,p,1.12,.71,wet)
        strike(stage,end+delta,'shell',level-13.7,p,1.1,.46,wet)
    travel(stage,start+.64,.84,1.375,-26.7,-.15,.3,1.32)


def paddle(stage, at, side):
    pan = side*.54
    # 手感来自碳纤底座、铰链和微动开关的三次快接触。
    strike(stage,at-.008,'lever',-26.4,pan,.91,.74,-10.)
    strike(stage,at,'lever',-18.6,pan,1.07,1.14,-11.)
    strike(stage,at+.0028,'contact',-21.3,pan,.78,.92,-10.)
    strike(stage,at+.008,'spring',-26.2,pan,.99,.85,-12.)
    strike(stage,at+.16,'lever',-21.56,pan,.94,.96,-9.)
    strike(stage,at+.1641,'spring',-25.2,pan,1.22,.93,-9.)
    strike(stage,at+.182,'lever',-31.54,pan,1.13,.69,-9.)


def coolant(stage,at,duration):
    rng = stage.rng
    t = clock(duration)
    u = t/duration
    rate = .46 + .54*np.sin(np.pi*u)
    liquid = noise(rng,len(t),231,1110)
    liquid += .63*noise(rng,len(t),92,368)
    liquid += .42*noise(rng,len(t),1440,4180)
    liquid *= (.69 + .12*air_change(rng,t,11.)+.194*air_change(rng,t,25.))*rate
    # 微小扰动穿过散热芯，在多条窄流道中错开。
    for _ in range(64):
        b = clock(rng.uniform(.007,.031))
        idx = int(rng.uniform(0.,len(t)-len(b)))
        hz = rng.uniform(473.,3121.)
        y = phase(hz*(1.+.18*b/b[-1]))
        air = np.sin(y) + .39*noise(rng,len(b),600,3902)
        liquid[idx:idx+len(b)] += rng.uniform(.21,.91)*air*gate(b,.001,b[-1]*.92)
    stage.play(at,liquid*gate(t,.23,.37),-28.21,-.29+.53*u,-7.2,.0017)
    pressure = noise(rng,len(t),53,262)
    pressure *= 1.+.29*np.cos(phase(63.*rate))
    stage.play(at,pressure*gate(t,.21,.31),-31.86,-.118,-7.)


def dashboard(stage,on,off):
    # 光导没有按键式音高；自检只保留供电支架的短促嗡鸣和舱内细小振动。
    relay(stage,on,-.17,-22.15)
    t = clock(off + .44 - on)
    rate = ease(t,.21,1.63)*(1.-ease(t,1.69,2.31))
    plate = noise(stage.rng,len(t),479,1638)
    plate += .44*noise(stage.rng,len(t),2451,8300)
    winding = noise(stage.rng,len(t),135,382)
    x = (.65*plate+winding)*(.54+.78*rate)
    x *= 1.+.137*np.sin(phase(148.+2.*air_change(stage.rng,t,18.)))
    stage.play(on,x*gate(t,.058,.37),-31.1,-.18+.31*rate,-10.)
    strike(stage,off+.038,'lever',-30.1,.1,1.09,.67,-10.)


def cooling_ticks(stage, events):
    for at,pan,level in events:
        k = stage.rng.uniform(.89,1.42)
        strike(stage,at,'ring',level,pan,k,.91,-4.66)
        strike(stage,at+.0077,'spring',level-5.,pan,1.085*k,.72,-5.7)
