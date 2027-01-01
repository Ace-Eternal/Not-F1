"""2026-12-26 · Codex。独立生成第一人称服饰所需的原生纹理。
使用与 controls_art.py 相同的 NumPy、Pillow 与字体接口。图案由曲线和文字构建，
不输入新闻图片或比赛视频。MCL40.blend 只需重建时执行 pov.py。
"""
import math
import os
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'textures'
FONTS = Path(os.getenv('MCL40_FONTS', 'C:/Windows/Fonts'))
BLACK = '#1e1f23'
ORANGE = '#f87316'
WHITE = '#e6e3dc'


@lru_cache(None)
def font(name, size):
    return ImageFont.truetype(str(FONTS/(name+'.ttf')), size)


def letters(canvas, anchor, string, size, colour, name='arialbd', angle=0, spacing=0, reverse=False):
    # 以实际字面高度定标，供袖印、腕印和指节共用。
    style = font(name, 176)
    advance = [style.getlength(c)+spacing for c in string]
    mask = Image.new('L', (round(sum(advance))+140, 295))
    draw = ImageDraw.Draw(mask)
    x = 40
    for c, step in zip(string, advance):
        draw.text((x, 30), c, font=style, fill=255)
        x += step
    mask = mask.crop(mask.getbbox()).resize(tuple(round(v) for v in size), Image.Resampling.LANCZOS)
    if angle:
        mask = mask.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
    if reverse:
        mask = mask.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    px = round(anchor[0]-.5*mask.width)
    py = round(anchor[1]-.5*mask.height)
    canvas.paste(colour, (px, py, px+mask.width, py+mask.height), mask)


def curve(a, b, c, d):
    t = np.linspace(0,1,48)[:,None]
    return ((1-t)**3*a + 3*(1-t)**2*t*b + 3*(1-t)*t**2*c + t**3*d).tolist()


def stars(canvas, center, width, high, low, angle=0):
    # 手背橙色空心星与食指橙底上的反色小印，分别根据印花大小留出边缘。
    c, s = math.cos(angle), math.sin(angle)
    draw = ImageDraw.Draw(canvas)
    def shape(p, fill):
        x, y = (np.asarray(p, 'f')-[50.,20.5]).T*(width/100)
        draw.polygon(list(zip(center[0]+c*x-s*y, center[1]+s*x+c*y)), fill=fill)
    outline = [(59.8,0),(59.8,11.4),(99.9,6.8),(100,7.4),(60.4,24.2),(60.4,41.4),
               (35.7,33.)]
    outline += curve((35.7,33.),(11.6,43.1),(-.4,43.7),(.3,36.3))
    outline += curve((.3,36.3),(2.2,26.7),(19.,15.6),(40.3,14.1))
    shape(outline, high)
    inner = [(56,6.4),(56,15.1),(81,12.2),(56.2,21.45),(56.2,35.62),(35.45,29.1)]
    inner += curve((35.45,29.1),(11.2,39.4),(1.1,40.5),(2.9,35.3))
    inner += curve((2.9,35.3),(4.6,30.3),(16.3,27.4),(24.5,25.9))
    inner += curve((24.5,25.9),(35.9,23.95),(38.5,16.),(22.95,23.6))
    inner += [(17.,24.2),(14.4,25.4)]
    inner += curve((14.4,25.4),(23.,19.9),(34.2,17.6),(41.45,17.2))
    shape(inner, low)
    drop = curve((27.9,26.95),(21.1,28.1),(12.7,30.1),(13.1,33.45))
    drop += curve((13.1,33.45),(13.6,35.7),(21.3,33.6),(27.9,26.95))
    shape(drop, high)


def nutrition(canvas, center, width):
    # 两行白字与左端的倾斜连字，沿腕背横排。
    cx, cy = center
    draw = ImageDraw.Draw(canvas)
    def shape(p, fill):
        pts = np.array(p, 'f') / 100.
        draw.polygon(list(zip(cx+(pts[:,0]-.5)*width, cy+(pts[:,1]-.10)*width)), fill=fill)
    l = curve((.1,9.5),(0,2.8),(10.8,-2.2),(18.7,1.4))
    l += [(18.1,8.7),(9.5,13.3),(13.8,5.1)]
    l += curve((13.8,5.1),(11.2,4.),(6.4,7.2),(6.5,10.3))
    l += [(8.4,13.95),(3.45,15.33)]
    l += curve((3.45,15.33),(1.2,14.1),(.1,12.),(.1,9.5))
    shape(l, WHITE)
    shape([(18.7,1.61),(24.4,1.61),(25.7,6.71),(28.2,1.61),(33.6,1.61),(29.91,9.27),
           (20.6,10.95)], WHITE)
    shape([(7.6,15.4),(27.4,10.4),(32.3,10.3),(26.7,17.5),(22.4,17.5),(21.7,14.64),
           (20.16,18.5),(14.4,18.5),(15.7,16.),(9.7,18.3),(4.6,17.2)], WHITE)
    for y, value in ((-4.67,'OPTIMUM'),(4.67,'NUTRITION')):
        letters(canvas, (cx+width*.176, cy+width*y*.01), value, (.638*width,.0788*width),
                WHITE, spacing=4)


def hand():
    # 展开图上半是左右手背，下半是指套的周向展开。左右印花各自保持正读。
    image = Image.new('RGB', (2048, 2048), BLACK)
    draw = ImageDraw.Draw(image)
    for s, center in [(-1, 512), (1, 1536)]:
        stars(image, (center+21*s, 396), 358, ORANGE, BLACK, -.054*s)
        nutrition(image, (center+12*s, 568), 350)
    draw.rounded_rectangle((320, 1239, 578, 1333), 38, fill=ORANGE)
    stars(image, (450,1286), 182, '#19171a', ORANGE, -.03)
    nutrition(image,(1480,1286), 263)
    # 抓握侧布面压有窄而短的平行胶条，采用低对比度的石墨色。
    for x0 in (0, 1024):
        for y0 in (1286, 1770):
            for v in (-1, 1):
                for i in range(17):
                    x, y = x0+191+i*43, y0+v*(169 if i%2 else 192)
                    draw.rounded_rectangle((x, y-4, x+31, y+4), 4, fill='#33373b')
    image.save(OUT/'POVHand.png')


def cuff():
    image = Image.new('RGB', (2048,1024), '#191a1d')
    # 袖筒内侧的标牌不伪造认证序号，仅保留标签外形和车缝边。
    draw = ImageDraw.Draw(image)
    for origin in (0, 2048):
        draw.rounded_rectangle((origin-166,651,origin+166,870), 8, fill='#928e81')
        draw.rounded_rectangle((origin-157,660,origin+157,861), 5, outline='#3b3a3b',width=3)
        for k in range(48):
            x = origin-156+6.5*k
            for y in (655,865):
                draw.line((x,y,x+4,y),fill='#55544d',width=2)
    letters(image, (1024,545), 'RICHARD MILLE', (436,42), WHITE, 'bahnschrift', spacing=11)
    image.save(OUT/'POVCuff.png')


def forearm():
    image = Image.new('RGB', (3072,1024), '#f46e13')
    draw = ImageDraw.Draw(image)
    for i, left in enumerate((0,1536)):
        # 内袖深色拼接的宽度从肘部向手腕渐收，外袖保留木瓜橙。
        edge = [(left+round(551-.086*y+23*math.sin(y/292)), y) for y in range(0,1025,4)]
        draw.polygon([(left,0), *edge, (left,1024)], fill='#102631')
        draw.line(edge,fill='#6a351f',width=3)
        letters(image, (left+341, 430), 'allwyn', (581,122), WHITE, 'arialbd', -90 if i else 90,
                spacing=-6, reverse=not i)
        letters(image, (left+924,477), 'RICHARD MILLE', (708,66), '#181721', 'bahnschrift',
                -90 if i else 90, spacing=11, reverse=not i)
    image.save(OUT/'POVForearm.png')


def weave():
    # 每片 16 毫米。红通道保存针圈高度，绿通道保存亮度调制，蓝通道保存纱线粗糙度。
    n = 1024
    y, x = np.mgrid[:n,:n].astype('f')/n
    a = np.pi*2
    rng = np.random.default_rng(40)
    u = x*32+.064*np.sin(24*a*y)+.038*np.sin(a*(6*y+13*x))
    v = y*25+.034*np.sin(a*(9*x-6*y))
    phase = (u+.5)%1-.5
    thread = np.sin(a*(v+.338*np.abs(2*phase)**1.16))
    bent = .28*np.sin(a*phase)*thread
    # 一片内纵向恰好九个细丝周期，跨 UV 平铺边界时相位连续。
    filaments = .058*np.sin(a*(6*u+.32*thread)) + .036*np.sin(a*(5*u+.36*v))
    arch = .5+.23*thread+.115*np.cos(a*(2*u+.11*np.sin(a*v)))+bent*.32+filaments
    fibre = rng.standard_normal((n,n), dtype='f')
    relief = arch+.041*fibre
    ladder = .028*np.sin(a*(4*x+.177*np.sin(3*a*y)))+.018*np.sin(a*(11*y-3*x))
    diffuse = .52+.49*arch+.032*fibre+ladder
    roughness = .85-.22*arch+.016*fibre
    pixels = np.dstack((relief,diffuse,roughness))
    Image.fromarray(np.uint8(np.clip(255*pixels, 0, 255))).save(OUT/'POVWeave.png')


if __name__ == '__main__':
    hand()
    cuff()
    forearm()
    weave()
