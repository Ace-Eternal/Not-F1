"""2026-12-27 · Codex。MCL40 原创机械声，24 帧/秒。默认棚拍 1152 帧，--circuit 跟拍 240 帧。

从 MCL40 目录调用项目 Python，依赖 NumPy、SciPy、FFmpeg。赛道版命令为
python -B source/foley.py --circuit
另有 --instruments 使用仪表时间轴。三部片的母带分别写入 renders/film。加 --work 可输出到 work/foley。
按跟拍机位和运动数据配音，未采用赛事录音。材料声学与动力音色均为展示设计值。
"""
import argparse
import wave

from foley_stage import (ROOT, SR, TAU, Stage, _measure, active_rms, air_change, clock,
                         ease, filt, gate, master, noise, phase, samples, write_wav)
from foley_mechanics import (coolant, cooling_ticks, dashboard, lights, paddle,
                             room, strike, travel, wing, wheels)
from foley_motor import _collector, _norm, _strikes, engine, starter

import numpy as np
from scipy import signal

FPS = 24
FRAMES = 1152
DURATION = FRAMES/FPS
MASTER = ROOT/'renders/film/MCL40-Foley.wav'
WORK = ROOT/'work/foley'


def soundtrack():
    stage = Stage(DURATION)
    room(stage,DURATION)
    # 低位正面，亮起的两组棚灯分别来自左远与右近的接触器。
    travel(stage,1.19,1.18,2.31,-26.9,-.28,.15,1.6)
    lights(stage,.62,-.51,-21.65)
    lights(stage,2.10,.36,-19.5)
    # 鼻锥掠过。空气位置跟着相机移动，仅在镜头近到车身时把高频带进来。
    travel(stage,4.28,1.21,1.79,-24.58,.54,-.72,1.49)
    travel(stage,6.35,1.81,1.06,-29.51,-.24,.54,.73)
    # 前翼机构、四轮锁止和左前制动特写。
    travel(stage,7.67,.67,.868,-28.3,.61,-.36,1.01)
    wing(stage,8.30,9.48)
    travel(stage,11.031,1.13,1.01,-23.73,-.45,.44,1.65)
    wheels(stage,11.57,11.7,13.66)
    travel(stage,14.75,1.13,1.38,-25.35,.62,-.42,.94)
    cooling_ticks(stage,[(15.11,-.31,-28.8),(16.184,-.16,-31.6)])
    # 从金属盘的冷却细响切换到机舱，流动层只留在管路特写。
    travel(stage,17.73,.96,1.6,-25.6,.21,-.41,1.4)
    strike(stage,18.672,'contact',-28.6,-.36,.83,.61,-4.7)
    coolant(stage,18.75,1.45)
    travel(stage,21.19,1.14,1.34,-24.77,-.51,.43,.98)
    travel(stage,23.94,1.64,1.15,-28.31,.46,-.24,.79)
    # 仪表供电、拨片正反接触和后翼。
    dashboard(stage,25.05,27.4)
    travel(stage,28.445,.718,.512,-27.67,-.54,.45,.875)
    paddle(stage,29.05,-1)
    paddle(stage,30.01,1)
    travel(stage,31.082,.87,.631,-25.62,.48,-.12,1.27)
    wing(stage,31.62,32.82,rear=True)
    # 与车尾近景同步开启启动系统，发动机沿后景、侧景、远景逐步撤至背景。
    travel(stage,34.015,1.018,.73,-24.28,.31,-.27,1.53)
    starter(stage,34.26,35.10)
    engine(stage,35.10)
    travel(stage,37.083,.88,1.22,-25.12,.22,-.67,1.38)
    travel(stage,41.057,.63,1.05,-25.52,.34,-.26,1.32)
    cooling_ticks(stage,[(45.324,.12,-29.35),(45.91,-.32,-32.2),(46.724,.075,-34.8)])
    y = stage.mix()
    # 镜头余韵与片尾同步归零，末尾 0.1 秒严格留白。
    out = samples(47.9)
    y[:out] *= gate(np.arange(out)/SR,.103,1.76)[:,None]
    y[out:] = 0.
    return master(y)


# 赛道的两个五秒镜头组各自保留一条连续的曲轴、路面和轮速时间线。
RUN = 5.
PAD = .4
CUT = .026
CIRCUIT = MASTER.parent/'MCL40-Circuit.wav'


def _motion(wet, t):
    # 输入单位为秒，输出为路程（米）、速度（米每秒）、转速（转每分）。
    speed0, acceleration, rev0 = (18., .58, 7020.) if wet else (43.4, .8, 10100.)
    speed = speed0 + acceleration*t
    return (speed0 + .5*acceleration*t)*t, speed, speed*rev0/speed0


def _powertrain(rng, t, rpm, wet, load=None):
    # 前置 400 ms 让集气管、压气机和缸压滤波器进入稳态，再切入行驶画面。
    gas = ((.353 if wet else .86) if load is None else load) + .018*air_change(rng,t,3.6)
    rpm = rpm + 13.*air_change(rng,t,15.) + 21.*air_change(rng,t,65.)
    banks, turns = _strikes(t,rpm,gas,rng)
    a, b = (_collector(x, k == 0, rng) for k,x in enumerate(banks))
    pipe = a + .82*b
    # 金属缸盖发出的压力波走行程更短，时间差比经过弯管的气体小。沿用各缸的实际点火力度。
    exhaust = banks.sum(axis=0)
    idx = np.nonzero(exhaust)[0]
    firing = np.interp(np.rint(6.*turns[idx])/6.,turns,t)*SR
    time = firing+.345*(idx-firing)
    pos = time.astype(int)
    frac = time-pos
    cases = np.zeros_like(t)
    np.add.at(cases,pos,exhaust[idx]*(1.-frac))
    np.add.at(cases,pos+1,exhaust[idx]*frac)
    bark = _norm(filt(cases,287,1510))+.63*_norm(filt(cases,922,3290))
    # 汇流口的正压力前沿比回吸段陡。管壁、壳体及涡轮削弱高阶齿波。
    pulse = .86*_norm(filt(pipe,93,654)) + .63*_norm(filt(pipe,530,1431))
    pulse += .48*_norm(filt(pipe,1303,3270)) + .12*_norm(filt(a-b,135,1095))
    pulse += (.176 if wet else .55)*bark
    edge = _norm(filt(banks[0]+.87*banks[1],2380,6530))
    ripple = .118*air_change(rng,t,58.) + .088*air_change(rng,t,16.)
    fire = np.tanh((pulse+.112*edge)*(.91+.29*gas)+.13)
    jet = np.maximum(0.,pulse-.36)
    jet = (.48+.45*jet)*(.52*noise(rng,len(t),470,2080)+.29*noise(rng,len(t),1280,6680))
    burn = fire + (.34+.22*gas)*jet + .135*noise(rng,len(t),74,448)
    burn += .22*_norm(filt(pipe,62,221))+.139*bark
    # 泄压时的低阶鼓动较重，进气端和尾管的喷流不会一直等强。
    burst = np.maximum(0.,air_change(rng,t,24.)+.3*air_change(rng,t,110.))
    burn += burst*(.195 if wet else .146)*noise(rng,len(t),66,612)
    burn *= np.maximum(.45, .98+ripple)
    # 按负荷延迟压气机的气流声。进气口每两个曲轴转动周期吸气六次。
    alpha = 1.-np.exp(-1./(.106*SR))
    flow = signal.lfilter([alpha],[1.,alpha-1.],rpm*(.64+.35*gas))
    spool = phase(flow*.172 + 54.*air_change(rng,t,79.))
    draw = .53*noise(rng,len(t),215,1222)+.31*noise(rng,len(t),1010,4120)
    draw *= 1.+.26*np.sin(6.*TAU*turns+.87)+.176*np.sin(3.*TAU*turns)
    draw += .273*_norm(filt(a-b,220,3020)) + .146*edge
    draw += (.172 if wet else .377)*bark
    draw += (flow/10100.)**1.7*(.21*noise(rng,len(t),1890,6820)+.12*np.sin(spool))
    draw += .281*_norm(filt(pipe,105,330))
    return _norm(burn), _norm(draw)


def _footprint(rng, t, distance, wet, rear, texture):
    # 同一车辙的粗糙度由前轮先读到，后轮晚一个轴距。左右轮受弯道侧向负荷不同。
    roll = distance/.354 + np.radians(112. if wet else 318.)
    asphalt = np.interp(distance-(3.25809 if rear else 0.),*texture)
    flex = .064*np.sin(roll) + .038*np.sin(roll*2.+1.84)
    contact = 1.+flex+.091*asphalt+.11*air_change(rng,t,12.)
    rumble = noise(rng,len(t),53,218)+.59*noise(rng,len(t),182,612)
    rub = .502*noise(rng,len(t),684,1656)+.33*noise(rng,len(t),1448,4250)
    if wet:
        # 薄水膜只有接地印迹边缘的排水细粒，水滴密度随机变化。
        density = .13*(1.+.32*asphalt)
        spray = rng.standard_normal(len(t))*(rng.random(len(t)) < density)
        hiss = _norm(filt(spray,2420,9150))+.67*noise(rng,len(t),933,3720)
        film = .9+.23*air_change(rng,t,27.)+.32*air_change(rng,t,4.1)
        rub += (.67 if rear else .94)*hiss*np.maximum(.24,film)
    else:
        # 干燥弯道上的胎肩摩擦由许多接触点相叠，不加入压过路肩的冲击。
        slip = .62+.23*air_change(rng,t,4.)+.16*air_change(rng,t,21.)
        rub += .56*noise(rng,len(t),864,1320,3)*np.maximum(.16,slip)
    return _norm((rumble+rub)*np.maximum(.4,contact))


def _running_sources(wet):
    rng = np.random.default_rng(1646 if wet else 4001)
    t = clock(RUN+PAD+.16)
    distance, speed, rpm = _motion(wet,t-PAD)
    burn, draw = _powertrain(rng,t,rpm,wet)
    # 按车辆坐标定位尾管、进气箱与四个接地点。车头为 +Y，车手右侧为 +X。
    sources = [((0.,-2.19,.515),burn*(.822 if wet else 1.18),'pipe'),
               ((0.,-.37,.846),draw*(.365 if wet else .641),'intake')]
    for side in (-1,1):
        patch = np.arange(-26.,272.,.173)
        texture = patch, rng.standard_normal(len(patch))
        for rear in (False,True):
            x,y = (.7361,-1.59245) if rear else (.7752,1.66564)
            load = (.176 if wet else .242)*((1.+.1*side) if not wet else 1.)
            tire = _footprint(rng,t,distance,wet,rear,texture)
            sources.append(((side*x,y,.084),load*tire*(speed/speed[0])**1.18,'tire'))
    # 车架附近的低频风压在两个声道相关，高频分离。车速变化同步影响动压。
    gust = np.maximum(.32,.82+.265*air_change(rng,t,4.1)+.153*air_change(rng,t,16.7))
    buffeting = .71*noise(rng,len(t),41,138)*gust
    wind = np.zeros((len(t),2))
    for ch in (0,1):
        hiss = .47*noise(rng,len(t),151,860)+.26*noise(rng,len(t),1037,5331)
        hiss += .124*noise(rng,len(t),3070,10006)
        hiss *= .86+.19*air_change(rng,t,9.)
        wind[:,ch] = (.133 if wet else .283)*(speed/speed[0])**2*(buffeting+hiss)
    return sources, wind[samples(PAD):samples(RUN+PAD)]


def _camera(shot,t):
    # 复现 circuit_motion.py 的 dolly 主轨迹。按 0 至 59 帧归一，切点两侧保留短交叠。
    u = t*FPS/59.
    s = u-.061*np.sin(TAU*u)
    bow = np.sin(np.pi*s)
    if shot == 0:
        a = np.radians(31.4+29.3*s)
        r = 8.806-1.377*s
        eye = -r*np.sin(a), r*np.cos(a), .493+.193*s+.112*bow
        aim = 0., .257
    elif shot == 1:
        eye = -2.987-.397*s+.353*bow, 1.763-3.013*s, .333+.167*s+.058*bow
        aim = -.673, 1.526-2.58*s
    elif shot == 2:
        eye = 5.405+.918*s, 2.965-3.464*s, .225+.153*s-.053*bow
        aim = 0., .268
    else:
        a = np.radians(52.6-30.1*s)
        r = 6.983+1.346*s
        eye = r*np.sin(a), -r*np.cos(a), .487+.361*s+.048*bow
        aim = 0., -.479
    # 机架悬挂的毫米级振动按每个镜头的局部帧序重新计算。
    arm = 2.5*u*TAU
    x,y,z = eye
    return (x+.0012*np.sin(arm*1.1), y+.0016*np.cos(arm*.91), z+.0021*np.sin(arm*1.817)), aim


def _posts(data, eye, t, distance, speed, xpost, spacing, offset):
    # 维修房门柱与护墙灯杆固定在地面，车和麦克风移动。逐个求声源到柱再到机位的传播时差。
    x,y,z = eye
    centre = (.81 if xpost>0. else .39)*(y+2.19)-2.19
    index = (offset-distance-centre+.5*spacing)%spacing-.5*spacing
    source = filt(data,214,3810)
    out = np.zeros_like(t)
    for branch in (-1,0,1):
        relative = index+branch*spacing
        dy = centre+relative
        reflected = np.sqrt((x-xpost)**2+(y-dy)**2+(z-.78)**2)
        delay = (reflected+abs(xpost))/341.
        for _ in range(3):
            incoming = np.hypot(xpost,dy+2.19+speed*delay)
            delay = (incoming+reflected)/341.
        # 相邻门柱在一起叠加，离开作用半径后才从运算中移除。
        strength = (1.-ease(abs(relative),.71*spacing,1.49*spacing))/(incoming*reflected)
        out += strength*np.interp((t+PAD-delay)*SR,np.arange(len(source)),source)
    return out


def _mic(shot, sources):
    wet = shot >= 2
    half = RUN/2.
    length = half+2.*CUT
    local = clock(length)-CUT
    t = local+(shot%2)*half
    distance, speed, _ = _motion(wet,t)
    eye, (ax,ay) = _camera(shot,local)
    x,y,z = eye
    axis = np.hypot(ax-x,ay-y)
    # 声源与摄像机一同行驶。以接收时刻的相对位置反求发声时刻，不套用静止路边机位的掠过声。
    c2 = (341. if wet else 345.)**2-speed**2
    stage = Stage(length)

    def ray(pos, data, scale, beam=False):
        sx,sy,sz = pos
        dx,dy = x-sx, y-sy
        r2 = dx**2+dy**2+(z-sz)**2
        along = speed*dy
        path = (along+np.sqrt(along**2+c2*r2))/c2
        r = np.sqrt(r2)
        pan = np.clip((dy*(ax-x)-dx*(ay-y))*1.08/(axis*r),-.88,.88)
        signal_at_mic = np.interp((t+PAD-path)*SR,np.arange(len(data)),data)
        if beam:
            # 车身侧前方遮挡尾管上中频。追车镜头绕入尾流时高频才逐渐增加。
            aim = np.clip(.49-.54*dy/r,.09,1.)
            signal_at_mic = aim*signal_at_mic + (1.-aim)*filt(signal_at_mic,hi=1680)
            scale = scale*(.842+.29*aim)
        out = scale*signal_at_mic*(5.3/r)**.719
        stage.play(0.,out,20.*np.log10(active_rms(out)),pan,reverb=-90.)

    for pos, data, kind in sources:
        sx,sy,sz = pos
        ray(pos,data,1.,kind == 'pipe')
        # 地面反射按声源镜像高度计算，薄水膜比干燥颗粒路面更亮。
        reflect = filt(data,48,6170 if wet else 3690)
        ray((sx,sy,-sz),reflect,.32 if wet else .214,kind=='pipe')
        if kind == 'tire':
            continue
        if not wet:
            ray((2.*15.54-sx,sy,sz),filt(data,112,3030),.218)
            continue
        # 维修房间距与卷闸开度同画面。近墙、门脸和工位后壁的声程彼此独立。
        front = filt(data,97,4350)
        ray((2.*7.095-sx,sy,sz),front,.297)
        crossing = distance+sy+.36*(y-sy)-.6
        bay = (crossing-1.74)/5.972
        shutter = 1.-ease(abs((bay%4.)-2.),.338,.547)
        edge = ease(abs((bay+.5)%1.-.5),.319,.488)
        hard = np.maximum(shutter,.84*edge)
        ray((-2.*7.09-sx,sy,sz),front,.159+.453*hard)
        ray((-2.*12.04-sx,sy,sz),filt(data,130,2840),.367*(1.-hard))
        if kind == 'pipe':
            for wall, pitch, offset, level in ((-6.56,5.972,1.74+2.986,7.3),(7.33,7.,0.,1.55)):
                scattered = level*_posts(data,eye,t,distance,speed,wall,pitch,offset)
                p = -1. if wall<0. else 1.
                pan = p*np.clip(.22+.68*(ay-y)/axis,.11,.89)
                stage.play(0.,scattered,20.*np.log10(active_rms(scattered)),pan,reverb=-90.)
    return stage.direct


def _run(wet):
    sources, wind = _running_sources(wet)
    # 同段两机位共享波形，切镜采用短等功率交叠，风压连续。
    first, second = (_mic(2*int(wet)+part,sources) for part in (0,1))
    n = samples(CUT)
    angle = .25*TAU*ease(clock(2.*CUT),0.,2.*CUT)[:,None]
    overlap = first[-2*n:]*np.cos(angle)+second[:2*n]*np.sin(angle)
    y = np.vstack((first[n:-2*n],overlap,second[2*n:-n]))
    proximity = ease(clock(RUN),RUN/2.-CUT,RUN/2.+CUT)
    return (y+wind)*(1.-(.015 if wet else .179)*proximity[:,None])*(1.12 if wet else 1.)


def circuit():
    dry, wet = _run(False), _run(True)
    # 日夜硬切的两边在独立时间线上做毫秒级消波，保留真实的转速落差。
    dry *= gate(clock(RUN),.077,.017)[:,None]
    wet *= gate(clock(RUN),.018,.18)[:,None]
    y = filt(np.vstack((dry,wet)),37,16370)
    stop = samples(2.*RUN-.036)
    y[:stop] *= gate(clock(stop/SR),.008,.158)[:,None]
    y[stop:] = 0.
    return master(y)


def _check_circuit(path):
    # 以实际写入的 24 位小端采样复测。量化后的文件可原样交付视频混流。
    with wave.open(str(path),'rb') as f:
        params = f.getnchannels(), f.getsampwidth(), f.getframerate(), f.getnframes()
        if params != (2,3,SR,samples(2.*RUN)):
            raise ValueError(params)
        data = np.frombuffer(f.readframes(f.getnframes()),dtype=np.uint8)
    triplets = data.reshape(-1,3).astype(np.int32)
    low, mid, high = triplets.T
    pcm = (low<<8 | mid<<16 | high<<24).reshape(-1,2)/2147483648.
    if len(pcm) != samples(2.*RUN) or np.any(pcm[-samples(.036):]):
        raise ValueError('采样长度或末段留白错误')
    measurements = _measure(pcm)
    if measurements['dBTP'] > -1.8 or abs(measurements['LUFS']+17.8) > .55:
        raise ValueError(measurements)
    print('PCM 24 •',SR,'Hz •',len(pcm),'stereo samples •',measurements,'•',path)


def instruments(folder):
    """方向盘回放从同一组车速、转速和挡位关键帧生成拟音，含连续的机械传动声。"""
    import json
    data=json.loads((folder/'run.json').read_text(encoding='utf8'))
    fps=data['fps']
    duration=len(data['frames'])/fps
    assert duration==8 and fps==24
    stage=Stage(duration,seed=140261)
    rng=stage.rng
    t=clock(duration+.4)
    at=t-.4
    def trace(prop):
        return np.interp(at,np.arange(len(data['frames']))/fps,[v[prop] for v in data['frames']])
    rpm,speed,power=map(trace,('RPM','Speed','Power'))
    load=.08+.83*ease(power,-12.,198.)
    for change in data['changes']:
        event=change['index']/fps
        if change['up']:
            load*=1.-.86*np.exp(-((at-event+.008)/.027)**2)
        else:
            load+=.49*np.exp(-((at-event-.002)/.035)**2)
        paddle(stage,event,1 if change['up'] else -1)
    stage.direct*=.42
    stage.room*=.38
    tail,intake=_powertrain(rng,t,rpm,False,load)
    # 后方燃烧脉冲经座舱壳体和进气道后以略有差异的延迟到达。短促拨片碰击在前。
    mid=(.34+.66*load)
    stage.play(-.4,filt(tail,77,3160)*mid,-19.2,-.115,-20.)
    stage.play(-.3973,filt(intake,163,5900)*(.44+.56*load),-20.8,.184,-19.7)
    stage.play(-.3996,filt(tail+.4*intake,82,216)*(.63+.37*load),-24.5,-.04,-18.)
    # 重用每缸的压力波，在耳侧近距离混入进气谐振。保留相邻两组点火的不对称性。
    banks,cycles=_strikes(t,rpm,load,rng)
    pulses=_collector(banks[0],True,rng)+.84*_collector(banks[1],False,rng)
    core=_norm(filt(pulses,238,790))+.69*_norm(filt(pulses,940,2190))
    stage.play(-.3958,core*(.57+.43*load),-21.6,.029,-20.)
    inertia=1.-np.exp(-1./(.14*SR))
    flow=signal.lfilter([inertia],[1.,inertia-1.],rpm*(.54+.46*load))
    flutter=noise(rng,len(t),520,2550)*(1.+.41*air_change(rng,t,35.))
    release=ease(flow-rpm*(.54+.46*load),355.,2900.)
    stage.play(-.3948,flutter*release,-33.,-.21,-23.)
    for change in data['changes']:
        # 换挡时的短暂卸载声和低频扭矩脉冲。降挡只保留较轻的冲击。
        event=change['index']/fps
        u=clock(.092)
        knock=noise(rng,len(u),63,295)*np.exp(-u/.013)
        knock+=.48*noise(rng,len(u),317,981)*np.exp(-u/.017)
        stage.play(event+.012,knock,-23.9 if change['up'] else -26.7,.04,-16.)
    for side in (-1.,1.):
        air=noise(rng,len(t),117,1220)+.59*noise(rng,len(t),938,7530)
        air*=(speed/250.)**1.72*(1.+.087*air_change(rng,t,12.))
        stage.play(-.4,air,-30.1,side*.8,-22.)
        contact=noise(rng,len(t),43,261)+.185*noise(rng,len(t),642,2286)
        stage.play(-.4,contact*(speed/250.)**.84,-29.4,.71*side,-23.)
    # 齿轮啮合频率跟随输入轴。回收时加入随转速改变的高频机械分量。
    mesh=phase(11.8*rpm/60.+8.*air_change(rng,t,87.))
    gearbox=(np.sin(mesh)+.28*np.sin(2.*mesh+.5))*(1.+.13*air_change(rng,t,53.))
    stage.play(-.4,gearbox*(.31+.69*abs(power)/350.),-34.9,-.16,-22.)
    motor=phase(rpm*.326+29.*air_change(rng,t,66.))
    stage.play(-.4,np.sin(motor)*ease(-power,0,278),-39.6,.085,-22.)
    y=stage.mix()
    stop=samples(duration-.038)
    y[:stop]*=gate(clock(stop/SR),.103,.22)[:,None]
    y[stop:]=0.
    return master(y)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--work',action='store_true',help='仅写入工作文件夹，供本片制作时试听')
    parser.add_argument('--circuit',action='store_true',help='改为生成 10 秒赛道跟拍声轨并回读')
    parser.add_argument('--instruments',action='store_true',help='从方向盘运行表生成 8 秒同步声轨')
    options = parser.parse_args()
    if options.instruments:
        path = (WORK if options.work else ROOT/'renders/film')/'MCL40-Instruments.wav'
        y=instruments(ROOT/'work/cinema/instruments')
        levels=_measure(y)
        assert levels['dBTP']<=-1.8 and abs(levels['LUFS']+17.8)<.55
        assert y.shape==(384000,2) and not np.any(y[-samples(.035):])
        write_wav(path,y)
        print('PCM 24 •',SR,'Hz •',len(y),'stereo samples •',levels,'•',path)
        return
    if options.circuit:
        path = WORK/'MCL40-Circuit.wav' if options.work else CIRCUIT
        write_wav(path, circuit())
        _check_circuit(path)
        return
    path = WORK/'mix.wav' if options.work else MASTER
    write_wav(path, soundtrack())
    print('PCM 24 •',SR,'Hz •',samples(DURATION),'stereo samples •',path)


if __name__ == '__main__':
    main()
