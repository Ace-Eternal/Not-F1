"""Edit Sound's three 48 kHz takes into crank-synchronous Web Audio loops.

Run with Python 3.12, NumPy and SciPy. Every waveform is taken from Sources/
and retains the mechanical texture between firing events. No audio synthesis.
"""
from pathlib import Path
import base64
import json

import numpy as np
from scipy import signal, ndimage
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parent
SR = 48000
POINTS = 128  # samples per firing, common to all layers and shared with the browser

# Centre RPM, source start/end in seconds, observed peak (Hz) at equally spaced
# times, and its order relative to the firing frequency. The original sweeps
# drift even on the dyno holds. Follow a strong partial, not the prompt RPM.
TAKES = {
    'W11': {
        'cylinders': 6,
        'drive': [
            (3800, 1.58, 4.86, [273, 274, 275, 272, 275], 1),
            (6050, 5.78, 8.53, [270, 289, 305, 323, 345], 1),
            (9100, 8.64, 11.60, [348, 372, 391, 409, 426], 1),
            (12400, 11.82, 13.98, [430, 438, 441, 442, 441], 1),
        ],
        'coast': [
            (6000, 16.67, 18.41, [305, 287, 265, 253, 243], 1),
            (10900, 14.18, 16.64, [441, 424, 386, 341, 308], 1),
        ],
    },
    'RB20': {
        'cylinders': 6,
        'drive': [
            (3800, 2.40, 3.46, [138, 137, 136, 139, 146], 1),
            (6100, 6.34, 8.18, [148, 154, 168, 174, 187], .5),
            (9200, 11.77, 12.78, [525, 528, 524, 529, 528], 1),
            (12500, 14.04, 14.91, [521, 522, 521], 1),
        ],
        'coast': [
            (6600, 17.22, 18.75, [377, 375, 388, 386], 1),
            (10700, 16.06, 16.94, [413, 408, 409, 423], 1),
        ],
    },
    'MP421': {
        'cylinders': 8,
        'drive': [
            (4350, 22.92, 24.88, [250, 238, 229, 217, 207], 1),
            (7000, 5.91, 8.49, [414, 417, 418, 418, 422], 1),
            (10400, 9.28, 11.65, [433, 450, 464, 475, 484], .5),
            (14500, 11.92, 14.83, [488, 492, 494, 495, 489], .5),
            (18600, 15.72, 19.62, [1424, 1438, 1438, 1440, 1430], 1),
        ],
        'coast': [
            (8200, 21.67, 23.27, [289, 272, 258, 249, 241], .5),
            (16100, 20.30, 21.92, [1383, 1298, 1230, 1179, 1120], 1),
        ],
    },
}


def track(samples, peaks, order):
    # Complex demodulation: remove the measured sweep, then follow the residual
    # phase of the selected harmonic. Smooth short misfires without erasing
    # the individual exhaust impulses from the recording.
    t = np.linspace(0, 1, len(samples))
    predicted = np.cumsum(np.interp(t, np.linspace(0, 1, len(peaks)), peaks)) / SR
    iq = samples * np.exp(-2j * np.pi * predicted)
    base = signal.resample_poly(iq, 1, SR // 1000)
    phase = np.unwrap(np.angle(ndimage.gaussian_filter1d(base, 16))) / (2*np.pi)
    correction = ndimage.gaussian_filter1d(phase, 8)
    crank = (predicted + np.interp(t, np.arange(len(base))*(SR//1000)/len(t), correction)) / order
    assert np.min(np.diff(crank)) > 0
    return crank


def loop(samples, car, rpm, start, end, peaks, order):
    x = samples[round(SR*start):round(SR*end)]
    phase = track(x, peaks, order)
    firing = rpm * TAKES[car]['cylinders'] / 120
    # Leave headroom for interpolation and crossfade an integer number of
    # two-revolution cycles at both ends. Keep each sample's natural length.
    fade = round(min(.18*(phase[-1]-phase[0]), .23*firing))
    cycles = int((phase[-1]-phase[0]-fade-4)//24)*24
    assert cycles >= 72
    positions = np.arange((cycles+fade)*POINTS)/POINTS + np.ceil(phase[0])+1
    indexes = np.interp(positions, phase, np.arange(len(x)))
    y = ndimage.map_coordinates(x, [indexes], order=3)
    n = POINTS*fade
    mix = .5-.5*np.cos(np.linspace(0, np.pi, n))
    y[:n] = y[:n]*mix + y[-n:]*(1-mix)
    y = y[:-n]
    # Circular equalization in firing orders. Suppress DC, isolate the exhaust
    # from the dyno background and leave room for Doppler pitch-up at trackside.
    spec = np.fft.rfft(y)
    orders = np.arange(len(spec))/cycles
    hz = orders*firing
    eq = np.interp(hz, [0, 40, 80, 450, 1600, 4000, 7500, 9600], [-90,-16,-1,0,1,-2,-6,-90])
    if car == 'W11':
        # The raw W11 take has one exceptionally loud narrow exhaust peak.
        eq += np.interp(orders,[0,.75,.96,1.04,1.28,3,6], [-2,-1,-6,-6,2,5,6])
    if car == 'RB20':
        eq += np.interp(orders,[0,.25,.5,.91,1,1.1,3,5],[-4,-3,0,1,3,1,4,5])
    if car == 'MP421' and 6000 <= rpm <= 14500:
        eq += np.interp(orders, [0,.45,1,2.3,2.5,3,4,6,8],[3,6,6,0,-5,-6,0,-4,-3])
    if car == 'MP421' and rpm > 17000:
        eq += np.interp(orders, [0,.5,.94,1.06,1.7,3,5], [0,3,-4,-4,2,3,2])
    spec *= 10**(eq/20)
    # Lock the phase of the firing order across all layers. This avoids
    # destructive interference at speed/load boundaries during long laps.
    spec *= np.exp(-1j * np.angle(spec[cycles])*orders)
    y = np.fft.irfft(spec)
    envelope = ndimage.gaussian_filter1d((y*y).reshape(-1,POINTS).mean(1),
                                         max(3, firing*.05), mode='wrap')
    y /= np.repeat(envelope**.36, POINTS)
    y *= .165 / np.std(y)
    print(f'{car:6} {rpm:5} RPM  {cycles:4} firings  {cycles/firing:.2f} s')
    return y


def layer(main, detail, amount):
    """Mix another passage of the same take, aligned at an integer firing."""
    end = len(main)
    fade = 24*POINTS
    part = np.resize(detail, end+fade)
    weight = .5-.5*np.cos(np.linspace(0, np.pi, fade))
    part[:fade] = part[:fade]*weight + part[end:]*(1-weight)
    return main + amount*part[:end]


def encode(y):
    y = y * (.165/np.std(y))
    assert np.max(abs(y)) < 1, np.max(abs(y))
    assert abs(y[-1]-y[0]) < 6*np.std(np.diff(y))
    pcm = np.rint(y*32767).astype('<i2')
    return base64.b64encode(pcm).decode('ascii')


def main():
    data = {'points': POINTS}
    for car, take in TAKES.items():
        sr, x = wavfile.read(ROOT/'Sources'/f'{car}.wav')
        assert sr == SR and x.dtype == np.int16
        samples = x.mean(axis=1)/32768
        bank = data[car] = {'cylinders': take['cylinders']}
        for mode in ('drive', 'coast'):
            loops = {row[0]: loop(samples, car, *row) for row in take[mode]}
            # Reinforce the combined exhaust pulse where one bank dominates.
            # Preserve the valve clatter from the first V8 idle passage.
            if mode == 'drive' and car == 'MP421':
                clatter = loop(samples, car, 4350, 1.10, 3.45, [103, 104, 103], .5)
                loops[4350] = layer(loops[4350], clatter, .85)
                for rpm in (10400, 14500):
                    loops[rpm] = layer(loops[rpm], loops[18600], .42)
            if mode == 'drive' and car == 'RB20':
                loops[6100] = layer(loops[6100], loops[9200], .31)
                loops[12500] = layer(loops[12500], loops[9200], .28)
            bank[mode] = [[rpm, encode(y)] for rpm, y in loops.items()]
    (ROOT/'engines.json').write_text(json.dumps(data, separators=(',',':'))+'\n')


if __name__ == '__main__':
    main()
