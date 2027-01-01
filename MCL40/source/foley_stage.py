"""2026-12-27 · Codex。车辆摄影棚声场与双声道交付，采样率固定 48 kHz。"""
import os
import re
import subprocess
import wave
from pathlib import Path

for name in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'BLIS_NUM_THREADS',
             'NUMEXPR_NUM_THREADS'):
    os.environ[name] = '1'

import numpy as np
from scipy import ndimage, signal

ROOT = Path(__file__).resolve().parents[1]
SR = 48000
TAU = 2.0 * np.pi


def samples(seconds):
    return int(round(float(seconds)*SR))


def clock(seconds):
    return np.arange(samples(seconds), dtype=float) / SR


def gain(db):
    return 10.0**(db / 20.0)


def ease(t, a, b):
    x = np.clip((t-a)/(b-a), 0., 1.)
    return x*x*(3.-2.*x)


def gate(t, attack, decay):
    return ease(t, 0., attack)*(1.-ease(t, t[-1]-decay, t[-1]))


def phase(hz):
    return np.cumsum(hz)*(TAU/SR)


def filt(x, lo=0, hi=0, order=2):
    if lo and hi:
        kind, limits = 'bandpass', (lo, hi)
    elif lo:
        kind, limits = 'highpass', lo
    elif hi:
        kind, limits = 'lowpass', hi
    else:
        return x
    sos = signal.butter(order, limits, fs=SR, btype=kind, output='sos')
    return signal.sosfilt(sos, x, axis=0)


def noise(rng, n, lo=0, hi=0, order=2):
    # 先越过滤波器起振段，避免每层空气从相同相位开始。
    x = filt(rng.standard_normal(n+4096), lo, hi, order)[4096:]
    return x / max(np.std(x), 1.e-8)


def air_change(rng, t, rate):
    # 插值低速气流波动，不引入周期性振幅调制。
    positions = np.arange(-1, 2 + t[-1]*rate)/rate
    return np.interp(t, positions, rng.standard_normal(len(positions)))


def active_rms(x, width=.042):
    power = ndimage.uniform_filter1d(np.square(x), size=samples(width), mode='constant')
    return max(1.e-10, np.sqrt(np.max(power)))


def _response(rng, common, right):
    # 首次侧墙和上方灯架的反射分开抵达。小于 4 ms 的地面回声在声源端处理。
    taps = ((6.8, .44), (10.2, -.31), (14.8, .23), (23.6, .18),
            (31.1, -.133), (36.2, .095), (48.1, .083), (62.5, -.062))
    t = clock(1.24)
    x = np.zeros_like(t)
    for j,(ms, level) in enumerate(taps):
        # 两耳接收同一个反射，时差约为人体头部尺度。
        bias = (-1)**j * (.51-.041*j) * (1 if right else -1)
        x[samples((ms + bias*.5)*.001)] = level
    x = filt(x, 48, 7920)
    # 材料吸声率随频率上升，锐利的机构声不会拖出相同的长尾。
    flakes = rng.standard_normal(len(t))
    s = np.maximum(t-.012, 0.)
    for lo,hi,rt,amount,corr in ((48,324,1.04,.65,.67), (310,1880,.736,.67,.23),
                                 (1770,5730,.475,.50,.075), (5140,12590,.306,.29,.01)):
        env = (1.-np.exp(-s/.011))*np.exp(-6.91*s/rt)
        env /= np.sqrt(np.dot(env,env))
        field = common*corr + flakes*np.sqrt(1.-corr*corr)
        x += amount*filt(field, lo, hi)*env
    return x


class Stage:
    def __init__(self, duration, seed=4001):
        self.rng = np.random.default_rng(seed)
        self.length = samples(duration)
        self.direct = np.zeros((self.length,2))
        self.room = np.zeros(self.length)

    def play(self, at, x, db, pan=0., reverb=-7., ground=.0):
        # 轨内电平为最强 42 ms 的单声道均方根，瞬态仍保留原波形。
        i = samples(at)
        n = len(x)
        p = np.broadcast_to(np.clip(pan, -.95, .95), (n,))
        d = x * (gain(db) / active_rms(x))
        take = slice(max(-i,0), min(n,self.length-i))
        place = slice(max(i,0), min(self.length,i+n))
        if i >= self.length or i + n <= 0:
            return
        self.room[place] += d[take]*gain(reverb)
        if ground:
            delta = samples(ground)
            bounce = filt(d, 60, 4140)
            d[delta:] += .156*bounce[:-delta]
        treble = d-filt(d, hi=2740, order=1)
        j = np.arange(n)
        # 正值向右。背向声源的耳朵先削弱高频再加入不到 0.6 ms 的传播时差。
        for channel, direction in enumerate((-1,1)):
            far = np.maximum(-p*direction,0.)
            narrow = (d-.427*far*treble)*np.sqrt(.5 + .445*p*direction)
            arrival = j - .00054*SR*far
            side = np.interp(arrival,j,narrow,left=0.,right=0.)
            self.direct[place,channel] += side[take]

    def mix(self):
        rng = np.random.default_rng(22640)
        common = rng.standard_normal(samples(1.24))
        audio = self.direct.copy()
        for ch in (0,1):
            tail = _response(rng,common,ch == 1)
            audio[:,ch] += signal.oaconvolve(self.room,tail,mode='full')[:self.length]
        return filt(audio, 25, 17750)


def _measure(audio):
    # 使用 FFmpeg 自带的 EBU R128 计量，转码前为 AAC 编码留出余量。
    command = ['ffmpeg','-hide_banner','-nostats','-threads','1','-filter_threads','1',
               '-f','f32le','-ar',str(SR),'-ac','2','-i','pipe:0',
               '-filter:a','ebur128=peak=true:framelog=verbose','-f','null','-']
    raw = np.ascontiguousarray(audio,dtype='<f4').tobytes()
    report = subprocess.run(command, input=raw, stderr=subprocess.PIPE,
                            stdout=subprocess.DEVNULL, check=True).stderr.decode('utf8','replace')
    report = report.split('Summary:')[-1]
    return {k: float(re.search(key+r':\s*(-?[\d.]+)',report).group(1)) for k,key in
            (('LUFS','I'), ('LRA','LRA'), ('dBTP','Peak'))}


def _limit(x, ceiling=-2.36):
    # 两声道共用增益，锐利的拨片与轮锁峰值不应让声像在一帧内跳动。
    peak = np.max(abs(x),axis=1)
    hold = ndimage.maximum_filter1d(peak,samples(.008),mode='nearest')
    red = np.maximum(0.,20.*np.log10(hold+1.e-10)-ceiling)
    ramp = np.arange(len(hold))*178./SR
    curve = np.maximum.accumulate(red+ramp)-ramp
    for _ in range(2):
        curve = ndimage.uniform_filter1d(curve,samples(.0034),mode='nearest')
    return x*gain(-curve[:,None])


def master(audio, lufs=-17.8):
    first = _measure(audio)
    bus = audio * gain(lufs - first['LUFS'])
    y = _limit(bus)
    result = _measure(y)
    adjustment = min(lufs-result['LUFS'], -1.8-result['dBTP'])
    print('Master',result,'trim',round(adjustment,2),'dB')
    return y*gain(adjustment)


def write_wav(path, x, bits=24):
    # 每个声道 24 位小端 PCM。三角抖动只加入有效区，留白段保持精确的数字零。
    path.parent.mkdir(parents=True,exist_ok=True)
    rng = np.random.default_rng(20261227)
    factor = 1 << (bits-1)
    with wave.open(str(path),'wb') as f:
        f.setnchannels(2)
        f.setsampwidth(bits//8)
        f.setframerate(SR)
        for start in range(0,len(x),SR):
            block = x[start:start+SR].reshape(-1)
            dither = rng.random(len(block))-rng.random(len(block))
            pcm = np.rint(block*factor+dither*(block!=0.))
            words = np.clip(pcm,-factor,factor-1).astype('<i4')
            f.writeframesraw(words.view(np.uint8).reshape(-1,4)[:,:bits//8].tobytes())
