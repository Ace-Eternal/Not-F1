"""2026-12-26 · Codex。按本车测量和车载资料绘制 3D 仪表及实物面板的丝印。
制图方法沿用 R26/source/cluster.py。示例数值、辅助读数与标尺细节均为展示配置。
"""
import math
import os
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'textures'
FONTS = Path(os.getenv('MCL40_FONTS', 'C:/Windows/Fonts'))


@lru_cache(None)
def face(size, style='arial'):
    return ImageFont.truetype(str(FONTS/f'{style}.ttf'), round(size))


def text(draw, x, y, value, size, colour, anchor='mm', style='arial'):
    draw.text((x, y), str(value), anchor=anchor, fill=colour, font=face(size, style))


def plain_weave():
    # 背部实拍是交替方格的平纹布，按一个 48 mm 方块排 16×16 根纤维束。
    n = 768
    y, x = np.mgrid[:n, :n].astype(np.float32)*16/n
    turn = ((np.floor(x)+np.floor(y))%2).astype(bool)
    u, v = np.where(turn, x, y)%1, np.where(turn, y, x)%1
    fibres = np.sin(u*2*np.pi*11+.18*np.cos(v*2*np.pi))
    cross = np.sin(np.pi*u)**.36
    arch = np.sin(np.pi*v)
    relief = cross*(.073+.063*arch+.0024*fibres)
    du, dv = [(np.roll(relief, 1, i)-np.roll(relief, -1, i))*8. for i in (1, 0)]
    normal = np.dstack((du, -dv, np.ones_like(du)))
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    tone = (np.where(turn, 47., 15.)+7*arch+3*fibres)*(.48+.52*cross)
    colour = np.dstack((tone*.97, tone*.99, tone*1.05))
    roughness = np.where(turn, 61., 92.)+2*fibres+19*(1-arch)
    for name, pixels in [('SWCloth', colour), ('SWCloth_N', (normal+1)*127.5),
                         ('SWCloth_R', roughness)]:
        Image.fromarray(np.clip(pixels, 0, 255).astype('uint8')).save(OUT/f'{name}.png')


def grip_return():
    # 原握把 20.000/.001 的下段 UV 横跨 228.88 到 1016 像素，后侧朝手指的区域在中间。
    # 只给正面和侧棱保留亮面的编织图案，背部按测试照片处理成哑光包胶。
    y, x = np.mgrid[:672, :800].astype(np.float32)
    a, b = (x+y)/35.5, (x-y)/35.5
    turn = ((np.floor(a)+np.floor(b))%2).astype(bool)
    u, v = np.where(turn, a, b)%1, np.where(turn, b, a)%1
    cross = np.sin(np.pi*u)**.36
    arch = np.sin(np.pi*v)
    fibres = np.sin(u*2*np.pi*7+.18*np.cos(v*2*np.pi))
    grip = np.clip((151-np.abs(x-337))/7, 0, 1)
    relief = (cross*(.042+.033*arch+.0018*fibres))*(1-grip)+.071*grip
    du, dv = [(np.roll(relief, 1, i)-np.roll(relief, -1, i))*6.5 for i in (1, 0)]
    normal = np.dstack((du, -dv, np.ones_like(du)))
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    tone = (np.where(turn, 47., 15.)+7*arch+3*fibres)*(.48+.52*cross)
    tone = tone*(1-grip)+29*grip
    colour = np.dstack((tone*.97, tone*.99, tone*1.05))
    roughness = (np.where(turn, 61., 92.)+2*fibres+19*(1-arch))*(1-grip)+152*grip
    for name, pixels in [('SWReturn', colour), ('SWReturn_N', (normal+1)*127.5),
                         ('SWReturn_R', roughness)]:
        Image.fromarray(np.clip(pixels, 0, 255).astype('uint8')).save(OUT/f'{name}.png')


def paddle_grit():
    # 细颗粒背胶用于下排拨杆两端，粒径与平纹布分开控制，便于近看。
    rng = np.random.default_rng(40)
    samples = rng.normal(0, 1, (512, 512))
    height = samples.copy()
    for axis in range(2):
        height = np.roll(height, 1, axis)+2*height+np.roll(height, -1, axis)
    height = np.clip((height-height.mean())/height.std(), -2.4, 2.4)
    du, dv = [(np.roll(height, 1, i)-np.roll(height, -1, i))*.27 for i in (1, 0)]
    normal = np.dstack((du, -dv, np.ones_like(du)))
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    tone = 27+4*height+3*samples
    for name, pixels in [('SWGrip', np.dstack((tone, tone, tone*1.05))),
                         ('SWGrip_N', (normal+1)*127.5), ('SWGrip_R', 149-13*height)]:
        Image.fromarray(np.clip(pixels, 0, 255).astype('uint8')).save(OUT/f'{name}.png')


def telemetry(bench=False):
    # 右侧竖条单独表达剩余电量。挡位上方的瞬时功率条从中心向两侧延伸。
    screen = Image.new('RGB', (1024, 592), '#060a10')
    d = ImageDraw.Draw(screen)
    white, dim, muted = '#e9f3ff', '#bed0dd', '#8696ac'

    def label(x, y, value, size=46, colour=white, anchor='lm', style='arial'):
        text(d, x, y, value, size, colour, anchor, style)

    label(49, 61, '0:00.000' if bench else '1:32.608', 59)
    label(50, 139, '0.0   +0.0' if bench else '56.5  +1.0', 44)
    label(50, 213, 'PIT' if bench else 'Q3', 45)
    label(925, 61, 'CHECK' if bench else 'PUSH', 46, '#87ec95', 'rm')
    label(835, 138, '0' if bench else '209', 57, white, 'rm')
    label(923, 144, 'kph', 38, dim, 'rm')

    # 通电自检保留中心短标。排位演示的正功率从屏幕中线开始，遵循已交付屏面。
    d.rectangle((506 if bench else 511, 45, 518 if bench else 621, 68), fill='#89eff9')
    label(512, 180, 'N' if bench else '5', 232, white, 'mm', 'arialbd')
    d.rectangle((356, 308, 667, 324), fill='#ff9357')
    label(361, 375, '25' if bench else '86', 42)
    label(661, 375, '25' if bench else '88', 42, white, 'rm')
    label(361, 513, '24' if bench else '94', 42)
    label(661, 513, '25' if bench else '95', 42, white, 'rm')
    d.rectangle((502, 373, 522, 515), fill=dim)
    for y in (384, 502):
        d.rectangle((464, y-7, 560, y+7), fill=dim)
        for x in (445, 579):
            d.rounded_rectangle((x-12, y-22, x+12, y+22), 5, fill=dim)

    # 补充直道模式及转速便于断网交互测试，避免与车队的内部软件混淆。
    label(105, 330, 'AERO', 31, muted)
    label(105, 383, 'COR', 54, white, 'lm', 'arialbd')
    label(105, 458, 'RPM', 31, muted)
    label(105, 512, '0' if bench else '11140', 46, white)
    for x, y, width, n, active, fill in ((26, 305, 45, 8, 6, '#e4ab59'),
                                          (948, 26, 51, 16, 11, white)):
        pitch = (562-y)/n
        for i in range(n):
            top = round(562-(i+1)*pitch)
            d.rectangle((x, top, x+width, round(top+pitch-3)),
                        outline='#485666', width=2, fill=fill if i<active else '#0b1018')

    values = [('kW', '+238'), ('SOC', '69%'), ('WAT', '96°'), ('OIL', '108°')]
    if bench:
        values = [('kW', '0'), ('SOC', '69%'), ('WAT', '52°'), ('OIL', '48°')]
    for j, (tag, value) in enumerate(values):
        label(718, 286+j*77, tag, 35, dim)
        label(922, 286+j*77, value, 39, white, 'rm')
    d.line((719, 401, 921, 401), fill='#8291a2', width=3)
    # 诊断画面独立保存。静止的轮组与仪表自检无需行驶速度。
    screen.save(OUT/('SWCheck.png' if bench else 'SWTelemetry.png'))


def buttons():
    # 复制到新 UV 层后，每个丝印对准一个保留原形的弧面键帽。右列紫键按实拍标记。
    atlas = Image.new('RGB', (2048, 1024), '#0b0d11')
    d = ImageDraw.Draw(atlas)
    black, white = '#100e16', '#f1f4f8'
    choices = [('#fee62b', 'B', 318, black), ('#ff3127', '•', 230, '#ab2017'),
               ('#282531', 'X', 325, white), ('#04cb69', 'N', 317, black),
               ('#eeeaf0', 'PLS', 164, black), ('#7446d7', 'CANCEL', 91, white),
               ('#ff7318', '•', 230, '#982813'), ('#38acfb', 'C', 318, black)]
    for i, (fill, label, size, ink) in enumerate(choices):
        x, y = i%4*512, i//4*512
        d.rectangle((x, y, x+511, y+511), fill=fill)
        text(d, x+256, y+247, label, size, ink, 'mm', 'bahnschrift' if len(label)<3 else 'arialbd')
    atlas.save(OUT/'SWKeys.png')


def plates():
    # 径向刻度的尺寸来自原盘 20.019–021，主旋钮中心下移 7 mm。
    plate = Image.new('RGBA', (2048, 1024), '#00000000')
    d = ImageDraw.Draw(plate)

    def xy(x, y):
        return (x+55)*2048/110, (581-y)*1024/55

    def arc(x, y, a, radius):
        return xy(x+radius*math.sin(a), y+radius*math.cos(a))

    white, ink = '#f3f1ef', '#13151a'
    for x, ident in ((-36.91, 'C'), (36.92, 'H')):
        y = 560.12
        for i in range(15):
            a = math.radians(-130+260*i/14)
            d.line((arc(x, y, a, 11.7), arc(x, y, a, 12.45)), fill='#dddeda', width=6)
            text(d, *arc(x, y, a, 13.86), str(i), 49, white, 'mm', 'bahnschrift')
        text(d, *xy(x, 534.42), ident, 172, white, 'mm', 'bahnschrift')

    cy = 553.12
    for a, b, col in [(-158, -90, '#e8ebe8'), (-90, -67, '#ff7024'),
                      (-67, 0, '#1762df'), (0, 68, '#68d042')]:
        pts = [xy(0, cy)]+[arc(0, cy, math.radians(ang), 20.7) for ang in range(a, b+1)]
        d.polygon(pts, fill=col)
    for i in range(1, 15):
        a = math.radians((i-7.5)*22.5)
        text(d, *arc(0, cy, a, 17.03), str(i), 76,
             ink if i in (1, 2, 3, 8, 9, 10) else white, 'mm', 'bahnschrift')
    for a in (157.5, 180, 202.5):
        d.line((arc(0, cy, math.radians(a), 9.0), arc(0, cy, math.radians(a), 21.2)),
               fill='#f5d522', width=5)
    plate.save(OUT/'SWScale.png')


def roller_numbers():
    # 保留作者滚轮轮廓，沿各自贴纸的原有图集格线印号。
    sheet = Image.new('RGBA', (2048, 2048), '#00000000')
    d = ImageDraw.Draw(sheet)
    d.rectangle((55, 545, 633, 1300), fill='#257635')
    for i in range(12):
        x, y = 199.5+289*(i//6), 608+126.2*(i%6)
        text(d, x, y, 'PNC' if i==0 else i-1, 90 if i==0 else 106, '#f1f3f6', 'mm', 'bahnschrift')
    d.rectangle((1458, 0, 2047, 255), fill='#1745ad')
    for i, tag in enumerate(['2', '1', '0', '9']):
        text(d, 1537+i*145, 118, tag, 130, '#f3f4fc', 'mm', 'bahnschrift')
    sheet.save(OUT/'SWRoll.png')


def display_map(folder):
    """沿用 controls_art 的字体与仪表尺度，在一张图上排好可变读数。"""
    import json
    folder.mkdir(parents=True,exist_ok=True)
    width,height,scale=2048,1536,2
    ground,white,dim,muted='#060a10','#e9f3ff','#bed0dd','#8696ac'
    grid=Image.new('RGB',(width*scale,height*scale),ground)
    draw=ImageDraw.Draw(grid)
    panel=[8,8,1024,592]
    fields=[]
    def label(x,y,s,size,c=white,align='mm',font='arial'):
        text(draw,scale*x,scale*y,s,scale*size,c,align,font)
    def rect(x,y,w,h,c,r=0):
        box=(round(x*scale),round(y*scale),round((x+w)*scale)-1,round((y+h)*scale)-1)
        if r:draw.rounded_rectangle(box,r*scale,fill=c)
        else:draw.rectangle(box,fill=c)
    def fixed(x,y,s,size,c=white,align='lm'):
        label(x+8,y+8,s,size,c,align)
    def field(name,box,at,control,offset):
        fields.append(dict(name=name,box=box,at=at,prop=control,du=offset))
    def tiles(origin,dims,labels,size,c=white,bold=False):
        x,y=origin; w,h=dims
        for i,s in enumerate(labels):
            if s:label(x+w*.5+i*(w+6),y+h*.5,s,size,c,'mm','arialbd' if bold else 'arial')

    # 静态读数是造型示例。圈速取上海排位记录，运动数据另走独立的演示时间轴。
    fixed(49,61,'1:32.608',59)
    fixed(50,139,'56.5  +1.0',44)
    fixed(50,213,'Q3',45)
    fixed(923,144,'kph',38,dim,'rm')
    fixed(105,330,'AERO',31,muted)
    fixed(105,458,'RPM',31,muted)
    for j,tag in enumerate(('kW','SOC','WAT','OIL')):
        fixed(718,286+j*77,tag,35,dim)
    fixed(922,363,'%',39,white,'rm')
    fixed(922,440,'96°',39,white,'rm')
    fixed(922,517,'108°',39,white,'rm')
    rect(727,408,202,3,'#8291a2')
    for x,y,s,a in ((361,375,'86','lm'),(661,375,'88','rm'),(361,513,'94','lm'),(661,513,'95','rm')):
        fixed(x,y,s,42,white,a)
    rect(364,316,312,17,'#ff9357')
    rect(510,381,21,143,dim)
    for y in (392,510):
        rect(472,y-7,97,15,dim)
        for x in (453,587):rect(x-12,y-22,25,45,dim,5)

    # 两只竖向仪表保持独立。左边给出瞬时功率大小和方向，右边始终显示荷电量。
    for right in (True,False):
        n=16 if right else 8
        x,y=(1050,10) if right else (8,888)
        w,h=(52,536) if right else (46,257)
        name='Battery' if right else 'Electrical'
        prop='Charge' if right else 'Power'
        target=[948,26,w,h] if right else [26,305,w,h]
        index='floor(v*0.16+0.5)' if right else '8+(1 if v>=0 else -1)*floor(abs(v)*8/350+0.5)'
        field(name,target,[x,y],prop,f'({index})*{w+6}')
        for j in range(17):
            count=j if right else abs(j-8)
            on=white if right else '#74de9b' if j<8 else '#e4ab59'
            at=x+j*(w+6)
            for i in range(n):
                top=y+h-(i+1)*h/n
                rect(at,top,w,h/n-2,'#485666')
                rect(at+2,top+2,w-4,h/n-6,on if i<count else '#0b1018')
    tiles([8,620],[190,224],list('N12345678'),232,bold=True)
    field('Gear',[417,72,190,224],[8,620],'Gear','196*floor(v+0.5)')
    tiles([1000,890],[140,64],['COR','STR'],54,bold=True)
    field('Aero state',[97,351,140,64],[1000,890],'Aero','146 if v>=0.5 else 0')
    tiles([1000,985],[222,62],['LIFT','PUSH','REGEN','READY'],46,'#87ec95')
    field('Power state',[698,30,222,62],[1000,985],'Power','684 if g<0.5 else 456 if v<0 else 228 if v>0 else 0')

    # 连续功率条用两段可滑动的色带。靠中线的一像素留给滤波采样，停用时保持全黑。
    rect(1008+163,1380,164,24,'#8befa0')
    rect(1400,1380,164,24,'#89eff9')
    field('Harvest',[350,45,162,24],[1008,1380],'Power','max(-v,0)*163/350')
    field('Deploy',[512,45,162,24],[1565,1380],'Power','-max(v,0)*163/350')
    for at,w,h,sz in ((1180,34,68,57),(1270,28,60,46),(1350,23,49,39)):
        tiles([8,at],[w,h],list('0123456789')+['','+','-'],sz)
    for prop,x,y,at,w,h,n in (('Speed',733,104,1180,34,68,3),('RPM',105,482,1270,28,60,5),
                              ('Power',828,262,1350,23,49,4),('Charge',820,339,1350,23,49,3)):
        for j in range(n):
            power=10**j
            val=f'floor((abs(v)+0.5)/{power})'
            digit=f'({val}-10*floor({val}/10))'
            if j:
                filler='10'
                if prop=='Power':
                    filler=f'(12 if v<0 else 11) if abs(v)>={power//10} else 10'
                digit=f'({digit} if {val}>0 else {filler})'
            field(f'{prop} • {power}',[x+w*(n-1-j),y,w,h],[8,at],prop,f'{w+6}*{digit}')
    # 所有可变块在面板上互不重叠，输出只使用这个文件中的 2 倍采样源。
    covered=np.zeros((592,1024),dtype='i')
    for d in fields:
        x,y,w,h=d['box']
        assert 0<=x<x+w<=1024 and 0<=y<y+h<=592
        covered[y:y+h,x:x+w]+=1
    assert covered.max()==1
    spec=dict(author='Codex',date='2026-12-27',width=width,height=height,scale=scale,panel=panel,fields=fields)
    grid.save(folder/'Instruments.png')
    (folder/'layout.json').write_text(json.dumps(spec,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print('INSTRUMENTS',grid.size,len(fields),'live windows',flush=True)


def instrument_run(folder):
    """按音画共用的 24 帧采样表演示动力释放、松油和回收，不代入实车遥测。"""
    import json
    from scipy.interpolate import PchipInterpolator
    frames=np.arange(192)
    def curve(*knots):
        x,y=map(np.asarray,zip(*knots))
        return PchipInterpolator(x,y)(frames)
    speed=curve((0,170.),(24,198.8),(57,229.8),(94,262.7),(115,277.1),(120,278.),
                (125,276.5),(135,250.5),(146,211.4),(158,175.8),(168,149.1),(178,139.8),(191,147.))
    steering=curve((0,-1.42),(11,-.61),(23,-.082),(38,.054),(54,-.035),(72,.028),(106,-.012),
                   (130,.127),(142,.008),(151,.235),(164,.61),(176,1.37),(184,1.72),(191,1.46))
    aero=curve((0,0.),(15,0.),(20,1.),(115,1.),(120,0.),(191,0.))
    power=curve((0,97),(12,246),(28,317),(68,325),(93,272),(109,162),(117,0),
                (124,0),(132,-234),(142,-330),(156,-291),(168,-178),(175,-45),
                (178,0),(181,0),(188,76),(191,110))
    changes=[(24,5),(57,6),(94,7),(135,6),(146,5),(158,4),(168,3)]
    gear=np.full(192,4,dtype=np.int32)
    up,down=np.zeros(192),np.zeros(192)
    for at,value in changes:
        is_up=value>gear[at-1]
        gear[at:]=value
        (up if is_up else down)[at-2:at+4]=(.12,.79,1.,.67,.13,0.)
        power[at-1:at+2]*=np.array([.66,.32,.91]) if is_up else [1.,.84,.92]
    # 根据示意传动比分别求每挡转速。换挡瞬间保持车速连续，两帧衰减换挡扰动。
    ratio=np.array([0.,0.,0.,73.7,62.,53.9,47.1,41.4])
    rpm=speed*ratio[gear]
    for at,value in changes:
        rpm[at]+=(rpm[at-1]-rpm[at])*.28
        rpm[at+1]+=(-74. if up[at] else 96.)
    # 电量仅按示意功率积分，使用 40 kJ 对应 1 个百分点的演示比例。
    power=np.rint(power).astype(int)
    charge=79.-np.r_[0,np.cumsum((power[1:]+power[:-1])*.5/(24*40))]
    motion=[]
    for i in frames:
        motion.append(dict(frame=int(i+1),Gear=int(gear[i]),Speed=round(float(speed[i])),RPM=round(float(rpm[i])),
                           Power=int(power[i]),Charge=round(float(charge[i])),Aero=float(aero[i]),Steer=float(steering[i]),
                           Upshift=float(up[i]),Downshift=float(down[i])))
    result=dict(author='Codex',date='2026-12-27',demonstration=True,fps=24,frames=motion,
                changes=[dict(index=i,gear=v,up=bool(up[i])) for i,v in changes])
    assert min(charge)>25 and max(charge)<100 and max(abs(power))<=350
    assert len([v for v in motion if v['RPM']>=12100])>=3
    assert all(0<=v['Gear']<=8 and v['RPM']<14000 for v in motion)
    (folder/'run.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print('MOTION',len(motion),min(rpm),max(rpm),min(charge),max(charge))
    return result


if __name__ == '__main__':
    if '--instruments' in sys.argv:
        directory=ROOT/'work/cinema/instruments'
        display_map(directory)
        instrument_run(directory)
    else:
        OUT.mkdir(exist_ok=True)
        for recipe in (telemetry, buttons, plates, roller_numbers, plain_weave, grip_return, paddle_grit):
            recipe()
            print('SW', recipe.__name__, 'OK')
        telemetry(bench=True)
        print('SW self-check OK')
