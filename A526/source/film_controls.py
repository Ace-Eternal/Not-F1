"""2026-12-27 · Codex。按 24 fps 编排 A526 方向盘动作，模拟数据不代表实车遥测。"""
from math import ceil
from pathlib import Path


SOURCE = Path(__file__).resolve().parent
TELEMETRY = SOURCE / 'telemetry'
if not TELEMETRY.is_dir():
    TELEMETRY = SOURCE.parent / 'media' / 'source' / 'telemetry'
COUNTS = {'Panel': 96, 'Paddles': 60, 'Pilot': 96, 'VWheel': 48}
# 竖屏机位从仪表上电后的第 49 帧切入，五升六时与短片拨片声同步。
LCD_CLIPS = {'Panel': ('Panel', 0), 'Pilot': ('Pilot', 0), 'VWheel': ('Panel', 48)}
CONTROL_KEYS = ('Steer', 'Aero', 'Upshift', 'Downshift', 'Clutch', 'Display')
SHIFT_AT = (42, 72, 117, 165)
_active = {}


def _ease(x, start, end):
    t = min(1., max(0., (x - start) / (end - start)))
    return t * t * (3 - 2 * t)


def _stroke(f, click, pull, hold, release):
    """拨片先压到触点，再受回位弹簧作用释放。"""
    return _ease(f, click - pull, click) * (1 - _ease(f, click + hold, click + hold + release))


def _speed(f):
    # 两个正面镜头共享一段连续的模拟加速。各转速区间采用连续斜率。
    points = ((0, 123., 1.72), (42, 189., 1.31), (72, 224.5, .974),
              (96, 244., .747), (117, 260., .741), (165, 297., .596),
              (191, 311., .491))
    for (f0, v0, a), (f1, v1, b) in zip(points, points[1:]):
        if f <= f1:
            h = f1 - f0
            u = (f - f0) / h
            return v0 + (v1 - v0) * _ease(u, 0, 1) + h * u * (1 - u) * ((1 - u) * a - u * b)
    return points[-1][1]


def _cue(shot, i):
    """输入均为段内零基帧。背面机械插入镜头不占用两段正面仪表的时间。"""
    if shot == 'VWheel':
        from choreography import controls
        src, offset = LCD_CLIPS[shot]
        data = _cue(src, i + offset)
        data.update(controls(shot, i / (COUNTS[shot] - 1)))
        return data
    if shot == 'Paddles':
        return dict(Steer=0., Aero=0., Display=0., leds=0,
                    Upshift=_stroke(i, 9, 4, 2, 4),
                    Downshift=_stroke(i, 24, 4, 2, 4),
                    Clutch=_stroke(i, 42, 6, 4, 9))
    f = i + (96 if shot == 'Pilot' else 0)
    speed = _speed(f)
    gear = 4 + sum(f >= point for point in SHIFT_AT)
    rpm = round(speed * (63.9, 53.65, 46.405, 40.53, 36.12)[gear - 4])
    # 沿用游戏展厅 game/vehicle.js 的换挡灯阈值。上电时先扫过绿、红、蓝三组。
    leds = sum(rpm > 9000 + k * 200 for k in range(15))
    if f < 12:
        leds = round(15 * _stroke(f, 6, 5, 1, 4))
    steer, aero = 0., 0.
    if shot == 'Pilot':
        # 前轮偏角输入由已绑定的 Rack 机构转换为方向盘角度。
        steer = (1.22 + .82 * _ease(i, 0, 7) - 2.35 * _ease(i, 7, 27)
                 + .31 * _ease(i, 27, 36))
        aero = _ease(i, 39, 46)
    return dict(Steer=steer, Aero=aero, Display=1.00 * _ease(f, 7, 13),
                Upshift=max(_stroke(f, p, 2, 1, 3) for p in SHIFT_AT),
                Downshift=0., Clutch=0., leds=leds, gear=gear, rpm=rpm,
                speed=round(speed), delta=-.191 - .000418 * f,
                charge=round(83 - 11 * f / 191), ms=83346 + round(1000 * f / 24))


def _path(shot, index):
    src, offset = LCD_CLIPS[shot]
    return TELEMETRY / f'{src}_{index + offset:03}.png'


def prepare():
    """仅在重制屏幕序列时由普通 Python 调用。Blender 直接使用现有贴图序列。"""
    from functools import lru_cache
    from PIL import Image, ImageDraw, ImageFont

    @lru_cache(None)
    def font(size, family='consolab'):
        return ImageFont.truetype('C:/Windows/Fonts/' + family + '.ttf', size)

    TELEMETRY.mkdir(parents=True, exist_ok=True)
    # 原有基底的字体、格线、车号和按钮设置不动，仅替换与时间有关的读数。
    base = Image.open(SOURCE.parent / 'textures' / 'Telemetry.png').convert('RGB')
    blank = Image.new('RGB', base.size, '#050916')
    green, white = '#35ff9a', '#f6fcff'
    clear = ImageDraw.Draw(base)
    for rect in [(0, 90, 1279, 149), (10, 235, 416, 506), (860, 235, 1255, 352),
                 (20, 550, 889, 626)]:
        clear.rectangle(rect, '#050916')
    clear.rectangle((856, 0, 1279, 81), '#102353')
    clear.rectangle((460, 170, 814, 507), '#09132a')
    clear.rectangle((1000, 638, 1279, 703), '#142041')
    for shot in ('Panel', 'Pilot'):
        for i in range(COUNTS[shot]):
            data = _cue(shot, i)
            im = base.copy()
            draw = ImageDraw.Draw(im)
            minutes, ms = divmod(data['ms'], 60000)
            clock = f'{minutes}:{ms // 1000:02}.{ms % 1000:03}'
            draw.text((1242, 39), clock, font=font(55), anchor='rm', fill=white)
            n = ceil(49 * data['rpm'] / 13350)
            for j in range(49):
                x = 25 + j * 25
                color = green if j < 21 else '#ff3741' if j < 36 else '#5284ff'
                draw.rounded_rectangle((x, 98, x + 19, 144), 3, color if j < n else '#1a2844')
            draw.text((639, 326), str(data['gear']), font=font(404, 'arialbd'), anchor='mm', fill=white)
            draw.text((220, 310), str(data['speed']), font=font(154), anchor='mm', fill=white)
            draw.text((222, 451), f"{data['delta']:.3f}", font=font(94), anchor='mm', fill=green)
            draw.text((1057, 294), str(data['rpm']), font=font(98), anchor='mm', fill=white)
            draw.text((28, 584), f"SOC  {data['charge']}%", font=font(54), anchor='lm', fill=green)
            for j in range(30):
                x = 294 + j * 19
                draw.rectangle((x, 565, x + 13, 605), green if j < data['charge'] * .3 else '#1d3041')
            opened = data['Aero'] > .5
            draw.text((1255, 669), 'AERO  S' if opened else 'AERO  C', font=font(43),
                      anchor='rm', fill=green if opened else white)
            # Screen 节点同时接受漫反射和发光输入，熄屏时需要连同底色一起压暗。
            if data['Display'] < 1:
                im = Image.blend(blank, im, data['Display'] ** .5)
            im.save(_path(shot, i), compress_level=5)


def _capture(scene):
    """只保留需要归还的原材质与控制器状态，避免更改工程中的已打包图像。"""
    car = scene.objects['A526']
    lcd = scene.objects['Telemetry'].data.materials[0].node_tree
    screen = lcd.nodes.get('Principled BSDF')
    tex = screen.inputs['Base Color'].links[0].from_node
    bulbs = [scene.objects[f'Shift {j:02}'].data for j in range(1, 16)]
    return dict(car=car, rest={k: float(car[k]) for k in CONTROL_KEYS},
                tex=tex, source=tex.image, loaded=None, index=None, bulbs=bulbs,
                lenses=[mesh.materials[0] for mesh in bulbs])


def _replace(state, image):
    import bpy
    previous = state['loaded']
    state['tex'].image = image
    state['loaded'] = image if image != state['source'] else None
    if previous is not None and previous != image and previous.users == 0:
        bpy.data.images.remove(previous)


def apply(scene, shot, frame, count):
    """在 compose 完成后调用。frame 取 0 到 count-1，允许断点续作和倒序出图。"""
    import bpy
    if shot not in COUNTS:
        reset(scene)
        return
    token = scene.as_pointer()
    if token not in _active:
        _active[token] = _capture(scene)
    state = _active[token]
    i = round(min(1., max(0., frame / max(1, count - 1))) * (COUNTS[shot] - 1))
    data = _cue(shot, i)
    car = state['car']
    for key in CONTROL_KEYS:
        car[key] = float(data[key])
    car.update_tag()
    for j, mesh in enumerate(state['bulbs']):
        color = ('Shift green', 'Shift red', 'Shift blue')[j // 5] if j < data['leds'] else 'LED off'
        if mesh.materials[0].name != color:
            mesh.materials[0] = bpy.data.materials[color]
    if shot != 'Paddles' and state['index'] != (shot, i):
        # 每次仅保留一张播放所需的外部图。原来的打包图像仍由 state 引用。
        image = bpy.data.images.load(str(_path(shot, i)), check_existing=False)
        _replace(state, image)
        state['index'] = (shot, i)
    bpy.context.view_layer.update()


def reset(scene):
    """段落结束后在下一次 compose 之前调用，复原原生贴图、灯和机械姿态。"""
    import bpy
    state = _active.pop(scene.as_pointer(), None)
    if state is None:
        return
    for key, value in state['rest'].items():
        state['car'][key] = value
    state['car'].update_tag()
    for mesh, original in zip(state['bulbs'], state['lenses']):
        mesh.materials[0] = original
    _replace(state, state['source'])
    bpy.context.view_layer.update()
