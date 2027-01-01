"""以 21 条相互重叠的 Scuffs 图带保存全圈磨耗数据。

无参数时读取测绘缓存，生成原始 marks、patina 和 traffic。
--ink 和 --rubber 仅读取还原后的工程资产。附加橡胶图使用线性通道，
R 是短胎迹，G 是灌缝强度，B 为批次及风化色差（128 为中性）。
附加磨耗是根据道路曲率、旧抛光带和航片特征估计的外观。
"""
import argparse
import os
from pathlib import Path

import cv2
import numpy as np
from scipy.ndimage import gaussian_filter1d

cv2.setNumThreads(3)
work=Path(__file__).resolve().parents[1]/'work'
kar=work.parents[1]/'Karussell'
out=work/'surface'
width,gate=8192,192
def load(name):
    return cv2.imread(str(kar/'work'/name),cv2.IMREAD_COLOR)[:,:,::-1].copy()

def encode(v):
    return np.uint8(np.clip(v*255.+.5,0,255))

def save(name,image):
    # All channels are independent linear data, no display transfer.
    cv2.imwrite(str(out/f'{name}.png'),np.ascontiguousarray(image[::-1,:,::-1]),[cv2.IMWRITE_PNG_COMPRESSION,4])

def source_xy(photo,u,d):
    # Decompose the long image, to avoid OpenCV's 32767-row remap limit.
    pos=u*4.-.5
    i=np.floor(pos).astype('i')
    w=np.float32(pos-i)[None,:,None]
    orig=(photo[i%len(photo)]*(1.-w[0,:,None])+photo[(i+1)%len(photo)]*w[0,:,None]).transpose(1,0,2)
    dist=(d*10+179.5).astype('f')
    return cv2.remap(np.ascontiguousarray(orig),np.float32(np.broadcast_to(np.arange(width),(gate,width))),np.broadcast_to(dist,(gate,width)),cv2.INTER_LINEAR)

def curvature(road,x):
    s=road['s']
    xy=np.stack([np.interp(x,s,axis) for axis in road['center'][:,:2].T],axis=1)
    xy=gaussian_filter1d(xy,17,axis=0,mode='wrap')
    direction=np.roll(xy,-2,0)-np.roll(xy,2,0)
    direction/=np.maximum(1e-12,np.linalg.norm(direction,axis=1,keepdims=True))
    angle=(np.roll(direction,-7,0)-np.roll(direction,7,0))/7
    return (direction[:,::-1]*[1,-1]*angle).sum(axis=1)

def act(road):
    from ribbon import band
    from route import track_length

    s=road['s']
    x=np.arange(0,track_length,.5)
    k=curvature(road,x)
    l,r,ci,co=[np.interp(x,s,road[t]) for t in ['left','right','ci','co']]
    apex=np.clip(k*79-np.roll(k,-87)*33-np.roll(k,74)*22,-2.25,2.25)
    center=(l+r)*.5
    path=center+apex
    for key in ['joints','littleJoints']:
        joints=road[key]
        bowl=band(joints[0]+4,joints[-1]-7,x,38)
        path=path*(1-bowl)+bowl*(ci+co)*.5
    path=np.clip(path,l+1.57,r-1.57)
    line=gaussian_filter1d(path,10,mode='wrap')
    return x,line,k

def generate(road):
    # 只有重新读取航片时才需要原始测绘目录和 GIS 依赖。
    from ribbon import band, ease
    from route import track_length
    from strips import dop

    out.mkdir(exist_ok=True)
    s,q=road['s'],road['q']
    u=(q-q[0])%track_length
    u[-1]=track_length
    photo=dop()
    distance,path,k=act(road)
    surfaces=(load('paint.png'),load('patina.png'),load('photographic/surface/traffic.png'))
    marks=np.zeros((gate*21,width,3),'u1')
    patina=np.zeros((gate*21//2,width//2,3),'u1')
    traffic=np.zeros_like(patina)
    cell=(np.arange(width)+.5)*.125-12.
    d=(np.arange(gate,dtype='f')[:,None]+.5)*.125-12
    def grid(i):
        t=(cell+1000.*i)%track_length
        qw=(np.interp(t,s,u)+q[0])%track_length
        road_left,road_right,ci,co=[np.float32(np.interp(t,s,road[a]))[None] for a in ('left','right','ci','co')]
        p=np.interp(t,distance,path,period=track_length).astype('f')[None]
        bend=np.interp(t,distance,k,period=track_length).astype('f')[None]
        hue=source_xy(photo,qw,d)
        y=cv2.cvtColor(hue,cv2.COLOR_RGB2GRAY)
        # Recover bright lettering even under tree shadows without baking
        # direct sun into the albedo. Keep the white edge lines in the mesh.
        surround=cv2.morphologyEx(y,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))
        local=cv2.GaussianBlur(surround,(0,0),3.5)
        up=y-local
        dist=np.minimum(d-road_left,road_right-d)
        valid=ease(.17,.52,dist)
        ratio=(y+4)/(local+4)
        pale=ease(11,48,up)*ease(1.09,1.32,ratio)
        warm=ease(9,31,hue[:,:,0]-hue[:,:,2])*ease(4,25,hue[:,:,1]-hue[:,:,2])
        # A 20-cm aerial cannot resolve narrow deployment markings across
        # bridges. Suppress isolated canopy patches and the T13 gantry.
        neutral=1.-ease(7,32,hue[:,:,1]-hue[:,:,0])
        real=valid*neutral*ease(61,144,y)*pale
        real*=1.-band(20727.,20746.,qw[None],3.)
        marker=np.zeros((gate,width,3),dtype='f')
        marker[:,:,0]=real*(1.-warm)*.68
        marker[:,:,1]=real*warm*.62
        # The transverse line is defined metrically at s=0 in the shader.
        tape=np.minimum(t,track_length-t)
        marker[:,:,[0,1]]*=ease(.14,.53,tape)[None,:,None]
        slab=np.zeros_like(valid)
        for key in ['joints','littleJoints']:
            j=road[key]
            slab+=band(j[0],j[-1],t[None],.32)*ease(-.08,.15,d-ci)*ease(-.08,.15,co-d)
        # Contrasting resurfacing, rubbered edges and patched sections from
        # the orthophoto. Use local differences, not absolute exposure.
        luminance=cv2.GaussianBlur(y,(0,0),1.24)
        soft=cv2.GaussianBlur(y,(0,0),12.)
        anomaly=(luminance-soft)/np.maximum(soft,78)
        fall=ease(.12,1.25,dist)*(1.-slab)*ease(48,94,soft)
        defects=np.zeros_like(marker)
        defects[:,:,1]=np.clip(-anomaly*.97,0,.4)*fall
        defects[:,:,0]=ease(.11,.51,(luminance-y)/np.maximum(52,luminance))*.28*fall
        defects[:,:,2]=np.clip(np.abs(anomaly-.03)*.19,.0,.18)*fall
        # Build long, gently wandering tyre tracks in real metres. Their
        # polish is independent of transmission over the road joints.
        tt=np.float32(t[None])
        offset=.1*np.sin(tt*.295)+.05*np.sin(tt*.671)-.06*np.cos(tt*.133)
        rel=d-p-offset
        curve=np.minimum(1.,np.abs(bend)*48)
        speed=.48+.19*curve+.05*np.sin(.088*tt)
        impact=np.exp(-.5*((np.abs(rel)-.815)/(.385+.116*curve))**2)
        wear=impact*speed
        # Brake applications end before apexes, with small local interruptions.
        old=np.clip(-anomaly*2.,0.,.55)*fall
        marker[:,:,2]=(.048*wear+old*.27)*valid
        grain=np.zeros_like(marker)
        grain[:,:,0]=wear*valid
        grain[:,:,1]=np.clip(.515+.021*np.sin(.097*tt+.43*d)+.028*np.cos(.063*tt-.29*d)+np.clip(anomaly,-.16,.16)*.69*fall,.27,.73)
        grain[:,:,2]=np.clip(.17+.10*np.sin(.183*tt-2.24*d)+.06*np.cos(.388*tt-.57*d)+.34*(1.-valid)+.23*old,0,1.)
        # Restore old measured cast/paint UVs verbatim for the Karussell
        # sector. Geometric resolution and survey axes are unchanged.
        ks=np.interp(t,s,road['ks'])
        active=(ks>10.5)&(ks<515.5)
        if np.any(active):
            for number,(target,source) in enumerate(zip([marker,defects,grain],surfaces)):
                sx=(ks-10)/506 if number==2 else (ks-154)/242
                px=np.broadcast_to(np.float32(sx[active]*source.shape[1]-.5)[None],(gate,int(active.sum())))
                py=np.broadcast_to(np.float32((1.-(d+8.)/20.)*source.shape[0]-.5),px.shape)
                sampled=cv2.remap(source,px,py,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE if number==2 else cv2.BORDER_CONSTANT)
                weight=band(67,437,ks[active],55)[None,:,None]
                target[:,active]=weight*sampled/255+(1.-weight)*target[:,active]
        return marker,defects,grain
    for i in range(21):
        paint,aged,worn=grid(i)
        marks[i*gate:(i+1)*gate]=encode(paint)
        for img,src in [(patina,aged),(traffic,worn)]:
            img[i*gate//2:(i+1)*gate//2]=cv2.resize(encode(src),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
        print('surface',i,'paint',round(float(np.mean(paint[:,:,0]>.12)),4),flush=True)
    save("marks",marks);save("patina",patina);save("traffic",traffic)
    print('Paint masks',marks.shape,patina.shape,traffic.shape)

# Scuffs 的横向分辨率更高，以便解析擦痕的胎面宽度和细窄的灌缝。
ALONG, ACROSS = 12, 24
LAP = 20832
LAT = 24 * ACROSS
SAMPLES = LAP * ALONG


def core(name, rate):
    """取出线性蒙版各公里的非重叠部分，按里程递增、向右为正排列。"""
    image = cv2.imread(str(out / (name + '.png')), cv2.IMREAD_COLOR)
    shape = (21 * 24 * rate, 1024 * rate, 3)
    if image is None or image.shape != shape:
        raise ValueError(f'{name}: 期望原始 Scuffs 贴图 {shape}')
    blocks = image[::-1, :, ::-1].reshape(21, 24 * rate, 1024 * rate, 3)
    rows = blocks[:, :, 12 * rate : 1012 * rate].transpose(0, 2, 1, 3)
    return rows.reshape(-1, 24 * rate, 3)[: LAP * rate]


def tyre_path(road, traffic):
    """用已发布的双侧抛光带取中线，保留原场景中局部偏移的驾驶轨迹。"""
    t = (np.arange(len(traffic)) + 0.5) / 4
    d = (np.arange(96, dtype='f') + 0.5) / 4 - 12
    l, r = [np.interp(t, road['s'], road[k]) for k in ('left', 'right')]
    tyres = traffic[:, :, 0] * ((d > l[:, None] + 0.2) & (d < r[:, None] - 0.2))
    w = tyres.sum(axis=1)
    mid = np.divide((tyres * d).sum(axis=1), w, out=(l + r) / 2, where=w > 80)
    mid = np.clip(mid, l + 1.28, r - 1.28)
    return t, gaussian_filter1d(mid, 12, mode='wrap')


def slip(mask, rng, line, start, end, offset, drift, width, pressure):
    """一次轮胎擦过，沿运动方向有压力变化，受力面两侧留有细的胎肩印。"""
    a, b = max(0, round(start * ALONG)), min(SAMPLES, round(end * ALONG))
    if b <= a:
        return
    t = (np.arange(a, b) + 0.5) / ALONG
    u = (t - start) / (end - start)
    rough = rng.normal(0, 0.022, max(3, round((end - start) / 3)))
    jitter = np.interp(u, np.linspace(0, 1, len(rough)), rough)
    d = np.interp(t, *line) + offset + drift * u + jitter + rng.uniform(-0.15, 0.15) * np.sin(u * np.pi)
    lo = max(0, int((d.min() + 12 - width) * ACROSS))
    hi = min(LAT, int((d.max() + 12 + width) * ACROSS) + 1)
    cross = (np.arange(lo, hi) + 0.5) / ACROSS - 12
    r = (cross - d[:, None]) / width
    footprint = np.clip((0.51 - np.abs(r)) * 6, 0, 1)
    footprint *= 0.8 + 0.2 * np.exp(-(((np.abs(r) - 0.32) * 16) ** 2))
    strength = np.interp(u, np.linspace(0, 1, 9), rng.uniform(0.47, 1.18, 9))
    strength *= np.clip(np.minimum(u * rng.uniform(4, 13), (1 - u) * rng.uniform(3, 8)), 0, 1)
    stroke = footprint * strength[:, None] * pressure
    dest = mask[a:b, lo:hi]
    # 擦痕交叠时保留较新的轮廓，避免相加变成黑色实线。
    np.maximum(dest, encode(stroke), out=dest)


def skid_marks(road, line, rng):
    from scipy.signal import find_peaks

    mask = np.zeros((SAMPLES, LAT), 'u1')
    t = np.arange(0, LAP, 0.5)
    bends = curvature(road, t)
    peaks = find_peaks(abs(bends), height=0.0031, distance=88, prominence=0.0016)[0]
    for i in peaks:
        apex = t[i]
        sign = np.sign(bends[i])
        load = min(abs(bends[i]) * 51, 1.0)
        # 横向载荷在弯中偏向外轮。短而散的叠印不会沿全圈延伸。
        for _ in range(2 + round(6 * load)):
            s = apex + rng.uniform(-26, 16)
            off = (-sign if rng.random() < 0.66 else sign) * 0.81 + rng.normal(0, 0.39)
            slip(
                mask,
                rng,
                line,
                s,
                s + rng.uniform(9, 53),
                off,
                rng.normal(0, 0.31),
                rng.uniform(0.14, 0.41),
                rng.uniform(0.09, 0.36) * (0.58 + 0.55 * load),
            )
        # 制动痕常只来自一侧车轮，少量成对，长度和磨耗并不相同。
        if rng.random() < load * 0.71:
            s = apex - rng.uniform(19, 59)
            length = rng.uniform(8, 32)
            side = rng.choice([-1, 1]) * 0.81
            shift = rng.normal(0, 0.52)
            drift = rng.normal(0, 0.49)
            grip = rng.uniform(0.45, 0.92)
            slip(mask, rng, line, s, s + length, shift + side, drift, 0.228, grip)
            if rng.random() < 0.41:
                slip(mask, rng, line, s + 0.52, s + length - 0.3, shift - side, drift, 0.205, 0.67 * grip)
    return mask


def joint(mask, rng, start, end, y0, y1, depth):
    """纵向的施工接缝和不规则短缝。端部随修补胶料变细。"""
    a, b = max(0, round(start * ALONG)), min(SAMPLES, round(end * ALONG))
    if b - a < 5:
        return
    u = np.linspace(0, 1, b - a)
    wander = rng.normal(0, 0.055, max(3, round((end - start) / 1.5)))
    d = y0 + u * (y1 - y0) + np.interp(u, np.linspace(0, 1, len(wander)), wander)
    d += gaussian_filter1d(rng.normal(0, 0.035, len(u)), 1.2)
    lo = max(0, int((d.min() + 12) * ACROSS) - 3)
    hi = min(LAT, int((d.max() + 12) * ACROSS) + 4)
    rel = ((np.arange(lo, hi) + 0.5) / ACROSS - 12) - d[:, None]
    half = rng.uniform(0.018, 0.049) * np.clip(np.minimum(u, 1 - u) * 23, 0, 1)
    cover = np.clip((half[:, None] - abs(rel)) * ACROSS + 0.5, 0, 1)
    field = mask[a:b, lo:hi]
    np.maximum(field, encode(cover * depth), out=field)


def resurfacing(road, patina, rng):
    """按原有暗部的区位散布小修补，纵向接缝和面层批次为估计。"""
    seam = np.zeros((SAMPLES, LAT), 'u1')
    shade = np.full_like(seam, 128)
    # 局部差异延续到弯心，再逐渐并回原材料，避免各公里出现相同周期。
    sites = np.arange(85, LAP - 210, 197)
    for s in sites + rng.uniform(-70, 70, len(sites)):
        l, r = [np.interp(s, road['s'], road[k]) for k in ('left', 'right')]
        d0 = rng.uniform(l + 0.33, r - 0.33)
        length = rng.uniform(3.1, 34.0)
        joint(seam, rng, s, s + length, d0, d0 + rng.uniform(-0.61, 0.61), rng.uniform(0.34, 0.72))
        if rng.random() < 0.35:
            d0 = (l + r) * 0.5 + rng.uniform(-0.52, 0.52)
            joint(
                seam,
                rng,
                s - 4,
                s + rng.uniform(44, 126),
                d0,
                d0 + rng.uniform(-0.25, 0.25),
                rng.uniform(0.13, 0.34),
            )
    # 先从暗斑较重的位置取候选值，窄幅修补保留斜切边和不完整的封边。
    dark = patina[:, :, 1].reshape(LAP, 4, -1).max(axis=(1, 2)).astype('f')
    weights = dark**2
    weights[:20] = weights[-110:] = 0
    count = min(134, np.count_nonzero(weights))
    places = rng.choice(LAP, count, replace=False, p=weights / weights.sum()) if count else []
    for s in places:
        l, r = [np.interp(s, road['s'], road[k]) for k in ('left', 'right')]
        peak = patina[s * 4 : s * 4 + 4, :, 1].max(axis=0).argmax()
        y = np.clip((peak + 0.5) / 4 - 12, l + 0.5, r - 0.5)
        patch = rng.random() > 0.78
        length = rng.uniform(19, 87) if patch else rng.uniform(0.6, 5.5)
        width = rng.uniform(2.4, 5.6) if patch else rng.uniform(0.18, 1.1)
        a, b = round((s - 2) * ALONG), round((s + length + 2) * ALONG)
        tilt = rng.uniform(-0.18, 0.18) * width
        p = np.array(
            [
                [y - width / 2, 2],
                [y + width / 2, 2 + tilt],
                [y + width / 2, 2 + length],
                [y - width / 2, 2 + length + tilt],
            ]
        )
        xy = np.int32(np.rint((p + [12, 0]) * [ACROSS, ALONG] + rng.normal(0, 0.72, p.shape)))
        value = int(rng.uniform(79, 114) if rng.random() < 0.82 else rng.uniform(138, 151))
        cv2.fillConvexPoly(shade[a:b], xy, value, cv2.LINE_AA)
        if rng.random() < 0.55:
            cv2.polylines(
                seam[a:b], [xy[: rng.integers(2, 5)]], False, int(rng.uniform(41, 119)), 1, cv2.LINE_AA
            )
    for along, across, sigma in [(42, 4.8, 8.5), (5.0, 1.6, 6), (0.85, 0.28, 3.8)]:
        field = rng.normal(128, sigma, (round(LAP / along), round(24 / across)))
        fine = cv2.resize(np.uint8(field + 0.5), (LAT, SAMPLES), interpolation=cv2.INTER_CUBIC)
        cv2.addWeighted(shade, 1, fine, 1, -128, dst=shade)
    return seam, shade


def sample_strip(source, channel, a, b):
    skip = len(source) // LAP
    v = source[a * skip // ALONG : b * skip // ALONG, :, channel]
    return cv2.resize(v, (LAT, b - a), interpolation=cv2.INTER_LINEAR).astype('f')


# 官方冬季工程公告给出了路段与长度。按 assets/sectors.js 近似定位交界，非施工放样。
# 单位依次为首尾里程和剩余新鲜度，越近年的沥青露石越少、色泽越深。
PAVING = (
    (958, 1058, 0.96),
    (4080, 5080, 0.49),
    (11288, 11468, 0.78),
    (14700, 15850, 0.80),
    (17255, 18855, 1.00),
)


def new_surface(s, d):
    """保留接缝的轻微斜度，减少近年翻铺路段的旧补丁痕迹。"""
    fresh = np.zeros((len(s), 1), dtype='f')
    for start, stop, strength in PAVING:
        if s[-1] <= start - 2 or s[0] >= stop + 2:
            continue
        along = s.astype('f')[:, None] + 0.091 * d
        fresh = np.maximum(fresh, strength * np.clip(0.5 + np.minimum(along-start, stop-along) * 4.2, 0, 1))
    return fresh


def attenuate(road, layers, masks):
    """小块处理道路边界、伸缩缝和现有磨耗，避免全图浮点副本。"""
    tyres, seam, shade = layers
    traffic, marks, patina = masks
    d = ((np.arange(LAT, dtype='f') + 0.5) / ACROSS - 12)[None, :]
    for a in range(0, SAMPLES, 192 * ALONG):
        b = min(a + 192 * ALONG, SAMPLES)
        s = (np.arange(a, b) + 0.5) / ALONG
        left, right, ci, co = [
            np.interp(s, road['s'], road[k]).astype('f')[:, None] for k in ('left', 'right', 'ci', 'co')
        ]
        inside = np.clip((np.minimum(d - left, right - d) - 0.13) * 4.3, 0, 1)
        for k in ('joints', 'littleJoints'):
            start, end = road[k][[0, -1]]
            if s[0] > end + 1 or s[-1] < start - 1:
                continue
            concrete = np.clip((np.minimum(s - start, end - s) + 0.7) * 1.5, 0, 1).astype('f')[:, None]
            inside *= 1 - concrete * np.clip((np.minimum(d - ci, co - d) + 0.24) * 5, 0, 1)
        inside *= np.clip(np.minimum(s, LAP - s) * 0.2, 0, 1).astype('f')[:, None]

        # 原图的刹车着色保留为轻微扰动，避免把涂鸦的白色像素烘入沥青。
        wear = sample_strip(traffic, 0, a, b)
        dust = sample_strip(marks, 2, a, b)
        repair = sample_strip(patina, 1, a, b)
        ink = sample_strip(marks, 0, a, b)
        skin = np.maximum(0, 1 - ink / 48)
        tyres[a:b] = np.clip((tyres[a:b] + np.minimum(dust, 24) * 0.29 * skin) * inside + 0.5, 0, 255)
        fresh = new_surface(s, d)
        seam[a:b] = seam[a:b] * inside * (1 - 0.91 * fresh) + 0.5
        variation = (shade[a:b].astype('f') - 128 - repair * 0.13 * skin) * (1 - 0.63 * fresh)
        shade[a:b] = np.clip(
            128 + (variation - 38.0 * fresh - wear * 0.035) * inside + 0.5,
            0,
            255,
        )


def rubber(road):
    if road['s'][0] != 0 or road['s'][-1] != LAP or not np.all(np.diff(road['s']) > 0):
        raise ValueError('需要 0–20832 米的单调全圈里程')
    rng = np.random.default_rng(19270618)
    traffic = core('traffic', 4)
    marks = core('marks', 8)
    patina = core('patina', 4)
    tyres = skid_marks(road, tyre_path(road, traffic), rng)
    seam, shade = resurfacing(road, patina, rng)
    layers = tyres, seam, shade
    attenuate(road, layers, (traffic, marks, patina))
    # 直接拷贝重叠边，含起终点两侧，始终为同一里程提供逐字节一致的采样。
    atlas = np.empty((21 * LAT, 1024 * ALONG, 3), 'u1')
    for i in range(21):
        ix = ((i * 1000 - 12) * ALONG + np.arange(1024 * ALONG)) % SAMPLES
        strip = atlas[(20 - i) * LAT : (21 - i) * LAT]
        for c, image in enumerate(layers):
            strip[:, :, 2 - c] = image[ix, ::-1].T
    dest = work / 'finish' / 'rubber.png'
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not cv2.imwrite(str(dest), atlas, [cv2.IMWRITE_PNG_COMPRESSION, 4]):
        raise OSError(dest)
    print('Scuffs RGB', dest, atlas.shape, dest.stat().st_size)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    layer = parser.add_mutually_exclusive_group()
    layer.add_argument('--ink', action='store_true', help='按全圈里程绘制路面涂鸦')
    layer.add_argument('--rubber', action='store_true', help='生成橡胶痕、灌缝及沥青色差')
    args = parser.parse_args()
    if args.ink:
        from lap_ink import build

        build()
    elif args.rubber:
        with np.load(os.getenv('RING_ROAD', work / 'edge.npz')) as road:
            rubber(
                {k: road[k] for k in ('s', 'left', 'right', 'ci', 'co', 'center', 'joints', 'littleJoints')}
            )
    else:
        generate(dict(np.load(os.getenv('RING_ROAD', work / 'ribbon.npz'))))
