"""把航片中可见的旧漆分布细化为公制笔画。题字是美术诠释，不作实地文字转录。"""

import json
import os
import sys
from pathlib import Path

import cv2
import numpy as np
from wear import PAVING

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "work"
OUT = WORK / "finish"
# 复用回旋弯的笔画、抗锯齿和笔压算法。其坐标模块初始化时会切换目录。
old = Path.cwd()
sys.path.insert(0, str(ROOT.parent / "Karussell/source"))
try:
    import paint
finally:
    sys.path.pop(0)
    os.chdir(old)

SPAN, PAD, HALF, COLS = 16, 2, 7, 12
RATE = paint.RATE
# 小写手迹以六格字身为主，保留高出的升部，圆弧交由原笔画工具平滑。
paint.LETTERS.update({
    "Ü": "070210506267 1819 5859",
    "Ö": "30100205175765625030 1819 5859",
    "a": "554616040110315460 564061",
    "b": "09100134165664522010",
    "c": "5546160402104062",
    "d": "5645170402104154 695061",
    "e": "03645536150411205163",
    "f": "10586749 0555",
    "g": "665626140321546664421000",
    "h": "19102445645160",
    "i": "35311051 4748",
    "j": "56513000 5859",
    "k": "1900 561360",
    "l": "392819121041",
    "m": "06101425443055645360",
    "n": "0600133546655161",
    "o": "301001041646655230",
    "ö": "301001041646655230 1819 4849",
    "p": "001715365665532314",
    "r": "060014365665",
    "s": "65462614044453613000",
    "t": "3912103153 0565",
    "u": "1602103154665161",
    "v": "06113066",
    "w": "0610334266",
    "x": "1661 0066",
    "y": "06233466 66421000",
    "z": "06660060",
})
WIDTH, HEIGHT = (SPAN + 2 * PAD) * RATE, 2 * HALF * RATE
PALETTE = np.array(
    [
        (1, 0.968, 0.88),
        (1, 0.65, 0.064),
        (0.86, 0.094, 0.044),
        (0.10, 0.43, 0.90),
        (0.48, 0.85, 0.23),
    ],
    np.float32,
)
# 顺序为测量里程、横距、字样、长宽、角度、漆料残量、笔宽、颜色、笔形。
# 大十字、褪色长行及弯道外缘的短字带位置取自 marks。旧字与新字故意交错。
INSCRIPTIONS = [
    (14504.4, 1.5, "JULI", 3.8, 0.95, -92, 111, 0.083, 0, 1),
    (14507.4, -2.8, "1969", 4.3, 0.92, 5, 134, 0.099, 0, 2),
    (14510.3, 0.04, "TEAM", 3.8, 0.9, 88, 108, 0.088, 0, 0),
    (14511.9, -0.46, "24H", 4.3, 1.33, 95, 134, 0.15, 1, 0),
    (14516.1, 0.7, "Luca", 4.8, 1.17, -84, 120, 0.054, 0, 2),
    (14519.0, -2.42, "WIR SIND HIER", 8.74, 0.74, 179, 225, 0.092, 0, 1),
    (14519.8, 2.9, "KOELN", 4.3, 0.91, 5, 102, 0.16, 2, 0),
    (14521.9, 0.35, "24", 1.97, 1.49, -177, 184, 0.123, 0, 2),
    (14523.2, 2.54, "97", 2.18, 1.66, -90, 120, 0.09, 3, 1),
    (14523.3, -0.74, "NLS", 2.2, 0.49, 82, 127, 0.058, 0, 1),
    (14524.5, 2.74, "O", 1.84, 1.93, 53, 93, 0.08, 0, 2),
    (14524.9, 0.79, "2018", 3.0, 0.66, -76, 77, 0.079, 0, 2),
    (14525.4, -3.44, "R", 0.83, 1.27, -160, 167, 0.13, 0, 0),
    (14526.8, -2.94, "+", 3.0, 3.13, 176, 247, 0.19, 0, 0),
    (14528.2, 2.8, "Adenau", 4.87, 0.89, -12, 129, 0.047, 0, 2),
    (14529.6, -0.97, "BRÜNNCHEN", 9.32, 0.98, 176, 186, 0.084, 0, 2),
    (14530.4, -3.35, "TMS", 3.21, 1.01, 184, 208, 0.139, 0, 0),
    (14531.1, 0.81, "36", 1.45, 1.13, 18, 135, 0.082, 1, 2),
    (14532.6, 2.42, "KAI", 2.75, 0.9, 87, 85, 0.093, 0, 0),
    (14533.4, -2.7, "1998", 2.3, 0.59, -101, 112, 0.039, 0, 0),
    (14532.3, -2.42, "Jens", 1.38, 0.55, -97, 162, 0.041, 0, 2),
    (14532.6, -2.29, "16.06", 1.22, 0.29, -94, 105, 0.034, 0, 1),
    (14526.5, 0.86, "Köln", 2.84, 0.78, 100, 86, 0.042, 0, 2),
    (14518.1, -0.58, "Eifel", 3.82, 1.23, 28, 68, 0.114, 1, 2),
    (14522.4, -3.47, "22.05.09", 4.47, 0.57, 182, 121, 0.040, 0, 2),
    (14520.2, 1.58, "HIER", 3.10, 1.21, -4, 70, 0.174, 2, 0),
    (14531.7, 0.27, "RACE", 5.35, 1.85, 85, 64, 0.168, 0, 1),
    (14533.9, 0.75, "24H", 2.87, 0.88, -80, 142, 0.11, 0, 1),
    (14535.5, -2.35, "21", 1.91, 0.76, -94, 94, 0.08, 0, 1),
    (14535.4, 1.69, "RING", 4.78, 1.02, -94, 181, 0.089, 0, 0),
    (14537.1, -1.66, "EIFEL", 4.53, 1.18, -92, 168, 0.125, 1, 1),
    (14537.6, 2.83, "42", 1.5, 1.0, -3, 133, 0.13, 0, 1),
    (14538.6, 0.0, "EIFELKIND", 6.37, 0.87, 82, 69, 0.064, 0, 1),
    (14540.3, 1.29, "LOST", 4.52, 1.12, -76, 105, 0.113, 3, 2),
    (14541.6, -1.86, "JONAS", 3.72, 1.14, -92, 185, 0.123, 0, 0),
    (14543.5, -0.71, "NORD", 6.04, 1.36, 94, 148, 0.101, 0, 2),
    (14545.4, 2.43, "22", 2.25, 1.25, -19, 186, 0.14, 2, 1),
    (14547.7, -0.42, "ALLES GUTE", 6.76, 0.96, -94, 139, 0.106, 0, 1),
    (14551.6, -2.57, "NBR", 3.83, 1.27, 176, 195, 0.103, 0, 0),
    (15368.0, 1.42, "LENA", 4.13, 1.18, 81, 99, 0.093, 0, 2),
    (15371.1, -2.65, "24H", 3.1, 1.22, 90, 186, 0.18, 0, 0),
    (15374.8, -1.9, "NRW", 3.65, 1.6, -83, 116, 0.095, 2, 1),
    (15380.6, 2.97, "NORDLICHT", 6.7, 1.04, 5, 169, 0.09, 0, 2),
    (15383.2, -2.37, "1975", 3.33, 0.64, 82, 114, 0.048, 0, 1),
    (15385.4, 1.43, "FAN", 3.9, 1.35, -81, 189, 0.151, 1, 0),
    (15387.6, -1.06, "Bremen", 4.72, 1.29, -102, 218, 0.086, 0, 2),
    (15389.6, 0.04, "1990", 4.08, 1.03, 75, 86, 0.059, 0, 2),
    (15388.7, -2.40, "on tour", 2.91, 0.52, -101, 149, 0.039, 0, 2),
    (15386.2, 3.09, "Michi", 1.81, 0.53, -74, 147, 0.047, 0, 2),
    (15388.1, 2.72, "GT", 2.26, 1.45, 94, 72, 0.16, 0, 1),
    (15389.2, -2.9, "2016", 2.82, 1.29, -16, 68, 0.148, 2, 0),
    (15380.7, -0.8, "Bonn", 5.21, 0.93, 88, 77, 0.069, 0, 2),
    (15390.8, -2.5, "72", 2.5, 1.74, 73, 98, 0.105, 3, 0),
    (15392.4, 2.42, "TEAM KO", 4.53, 0.63, -8, 155, 0.073, 0, 1),
    (15395.2, -0.38, "VOLLGAS", 6.87, 1.21, -95, 142, 0.115, 0, 1),
    (15399.2, -2.49, "GT", 2.3, 1.47, 142, 129, 0.148, 0, 1),
    (15401.7, 0.57, "KALLE", 4.5, 1.11, -95, 134, 0.12, 1, 2),
    (15405.1, -0.13, "EINMAL", 5.3, 1.41, 87, 181, 0.102, 0, 2),
    (17021.2, 3.61, "24", 2.1, 1.16, 85, 194, 0.145, 0, 0),
    (17025.3, 3.01, "A", 1.74, 1.57, -2, 193, 0.11, 0, 1),
    (17027.3, 5.3, "RING + DU", 10.56, 1.2, -6, 223, 0.147, 0, 1),
    (17032.7, 3.82, "KOBLENZ", 5.34, 1.12, 9, 152, 0.078, 0, 2),
    (17039.4, 3.01, "911", 3.96, 1.55, 85, 183, 0.13, 1, 0),
    (5273.4, 0.94, "NIKI", 3.32, 1.26, -75, 124, 0.092, 0, 1),
    (5275.9, -2.11, "VLN", 3.37, 1.37, -81, 134, 0.129, 0, 2),
    (5278.46, 0.46, "KURVE", 4.89, 1.14, 92, 113, 0.116, 0, 1),
    (12845.13, 2.79, "1973", 3.17, 0.95, 7, 144, 0.126, 0, 1),
    (12848.1, 1.69, "24H", 3.73, 1.49, 80, 159, 0.141, 0, 2),
    (12854.5, -2.52, "GT", 2.63, 1.32, 81, 185, 0.115, 0, 0),
    (12862.9, 2.87, "GO", 3.66, 1.17, -4, 199, 0.146, 0, 0),
]


def active_paint(road):
    """去掉白线、计时线与独立高精度回旋弯，按剩余的旧漆面积分配图块。"""
    marks = cv2.imread(str(WORK / "surface/marks.png"))
    assert marks.shape == (4032, 8192, 3)
    red, green = marks[:, :, 2], marks[:, :, 1]
    roll = np.maximum(red, green)[::-1].reshape(21, 192, -1)[:, :, 96:-96]
    ink = roll.transpose(0, 2, 1).reshape(-1, 192)[: 20832 * 8]
    s = (np.arange(len(ink)) + 0.5) / 8
    d = (np.arange(192) + 0.5) / 8 - 12
    l, r = [np.interp(s, road["s"], road[key])[:, None] for key in ("left", "right")]
    ink[(d < l + 0.58) | (d > r - 0.58) | (abs(d) > HALF - 0.6)] = 0
    lo, hi = road["s"][road["ks"] > 0][[0, -1]]
    ink[(s < 20) | (s > 20810) | ((s > lo - 8) & (s < hi + 8))] = 0
    return ink.reshape(-1, SPAN * 8, 192)


def stations(segments):
    """从航片亮斑选落笔位置。避开紧邻的重复书写，保留新铺无字路段。"""
    count = (segments > 34).sum((1, 2))
    fixed = {int(a[0] // SPAN) for a in INSCRIPTIONS}
    selected = set(np.flatnonzero(count > 24).tolist()) | fixed
    rng = np.random.default_rng(24601)
    names = [
        "BONN",
        "KÖLN",
        "RING",
        "EIFEL",
        "HANS",
        "JAN",
        "MARC",
        "BEL",
        "BEN",
        "INA",
        "DAN",
        "KIM",
        "KO",
        "GT",
        "LEO",
        "VLN",
        "LARS",
        "OLLI",
        "NBR",
        "TOM",
        "SUE",
        "LISA",
        "INA",
        "FRANK",
        "24H",
        "RALF",
        "LUKAS",
        "DO",
        "MAX",
        "GT3",
        "E36",
        "E30",
        "E46",
        "NRW",
        "MS",
        "NLS",
        "NICK",
        "SIMON",
        "OPA",
        "PAPA",
        "MAMA",
        "BERLIN",
        "LUX",
        "KURVE",
        "RSR",
        "JENS",
        "ANDI",
        "HAMBURG",
        "DO",
        "1/2",
        "UWE",
        "LUC",
        "STEFAN",
        "EDDY",
        "BELLA",
        "RACING",
        "GTI",
        "LIEBE",
        "RACE",
        "HEIMAT",
        "24H",
        "24H",
        "M3",
        "CLUB",
        "911",
        "GT4",
    ]
    drawings = list(INSCRIPTIONS)
    for tile in sorted(selected - fixed):
        traces = segments[tile]
        ss, dd = np.nonzero(traces > 34)
        weights = traces[ss, dd].astype(float)
        order = rng.choice(len(ss), len(ss), replace=False, p=weights / weights.sum())
        occupied = []
        n = min(18, 1 + int(count[tile] / 24))
        for j in order:
            s = tile * SPAN + (ss[j] + 0.5) / 8
            d = (dd[j] + 0.5) / 8 - 12
            if any(abs(s - x) < 1.38 and abs(d - y) < 1.47 for x, y in occupied):
                continue
            occupied.append((s, d))
            word = (
                str(rng.choice(names))
                if rng.random() < 0.55
                else str(
                    rng.choice(
                        [
                            rng.integers(1, 100),
                            rng.integers(1970, 2026),
                            rng.integers(100, 999),
                        ]
                    )
                )
            )
            if rng.random() < 0.105:
                word = str(rng.choice(["@heart", "@circle", "@lap", "@arrow"]))
            cap = rng.uniform(0.46, 1.30)
            width = (
                rng.uniform(1.4, 3.5)
                if word.startswith("@")
                else min(6.0, cap * len(word) * rng.uniform(0.72, 1.14))
            )
            angle = rng.choice([0, 90, 90, 180, -90, -90]) + rng.normal(0, 9)
            if abs(d) > 2.6 and width > 2.6:
                angle = rng.choice([0, 180]) + rng.normal(0, 8)
            strength = rng.uniform(0.44, 1.04) * min(232, 83 + weights[j])
            tone = rng.choice(5, p=[0.77, 0.104, 0.070, 0.042, 0.014])
            nib = max(0.031, rng.uniform(0.043, 0.14) * cap)
            if j % 5 in (0, 3) and word.isalpha() and len(word) > 2:
                word = word.capitalize()
            drawings.append(
                (
                    s,
                    d,
                    word,
                    width,
                    cap,
                    angle,
                    strength,
                    nib,
                    tone,
                    int(rng.integers(3)),
                )
            )
            if len(occupied) >= n:
                break
    drawings += [
        (14520.1, 0.23, "@heart", 1.35, 1.15, -88, 173, 0.098, 2, 1),
        (14532.3, 3.32, "@arrow", 1.55, 0.61, -170, 160, 0.068, 0, 1),
        (14542.8, 2.89, "@lap", 2.51, 1.67, -8, 198, 0.062, 0, 1),
        (15390.8, -2.5, "@circle", 2.83, 2.28, 73, 99, 0.067, 3, 1),
        (15385.4, 3.71, "@heart", 1.34, 1.19, -98, 131, 0.097, 2, 1),
        (17031.1, 3.71, "@circle", 2.72, 1.8, 146, 154, 0.113, 0, 1),
    ]
    return sorted(selected), sorted(drawings)


def symbols():
    route = json.loads((ROOT.parent / "research/line.geojson").read_text())["geometry"][
        "coordinates"
    ]
    xy = (route - np.mean(route, axis=0)) * [0.64, 1.0]
    a = np.linspace(0, 2 * np.pi, 101)
    b = np.cos(a)
    return {
        "@heart": np.c_[
            0.5 * np.sin(a) ** 3,
            (13 * b - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a)) / 31,
        ],
        "@lap": xy / np.ptp(xy, axis=0),
        "@circle": np.c_[0.5 * np.sin(a), 0.5 * b],
        "@arrow": np.array(
            [[-0.5, 0.04], [0.49, 0.0], [0.18, 0.39], [0.49, 0.0], [0.20, -0.42]]
        ),
    }


def swath(start, end, drawings, road, shapes):
    """一次绘制相邻整段再带边距切块，确保两侧笔画和颗粒连续。"""
    h, w = HEIGHT, (end - start) * RATE
    image = np.zeros((h, w, 3), np.uint8)
    # 每个笔迹独立取样，修改一行时不改变相邻题字的形状或风化。
    for s, d, word, size, height, deg, level, nib, colour, style in drawings:
        if s < start - 6 or s > end + 6:
            continue
        # 用回旋弯绘图器的公制原点绘制局部矩形；保留抗锯齿的完整笔尖。
        left = max(0, int((s - start - size - height - 1) * RATE))
        right = min(w, int((s - start + size + height + 1) * RATE))
        if left >= right:
            continue
        rng = np.random.default_rng([int(s * 100), int((d + 12) * 100), len(word)])
        if len(word) > 1 and word[1].islower():
            style = 2
        fresh = next((v for a, b, v in PAVING if a <= s < b), 0)
        if fresh and 15384 < s < 15389 and word in ("Bremen", "FAN", "@heart"):
            level *= 0.85
        else:
            level *= 1.0 - 0.41 * fresh
        if level < 120:
            nib *= 0.89
        dst = np.zeros((h, right - left), np.uint8)
        origin = [s - start + paint.S0 - left / RATE, d + paint.D1 - HALF]
        if word in shapes:
            a = np.deg2rad(deg)
            c, v = np.cos(a), np.sin(a)
            points = (shapes[word] * [size, height]) @ [[c, v], [v, -c]] + origin
            paint.poly(dst, paint.wobble(points, rng, 0.010), level, nib)
        else:
            paint.alphabet(
                dst,
                rng,
                *origin,
                word,
                size,
                height,
                deg,
                level,
                nib,
                style,
                underline=len(word) > 3 and rng.random() < 0.13,
            )
        # 模拟细喷雾与沿路面骨料断开的滚刷。较新的粗漆笔保留积漆的亮边。
        if nib < 0.064:
            mist = cv2.GaussianBlur(dst, (7, 7), 1.28)
            dst = cv2.addWeighted(dst, 0.74, mist, 0.34, 0)
        x, y, rw, rh = cv2.boundingRect(dst)
        if rw == 0:
            continue
        roi = image[y : y + rh, left + x : left + x + rw]
        portion = dst[y : y + rh, x : x + rw].astype(np.float32)
        streak = paint.cloud(rng, portion.shape, 7, 5)
        grit = rng.standard_normal(portion.shape, dtype=np.float32)
        # 薄漆被碾去时先出现短断口，风化方向顺行车方向延伸。
        scar = paint.cloud(rng, portion.shape, 20, 2.3)
        age = np.clip((200.0 - level) / 160.0, 0.12, 1.0)
        loss = np.maximum(0.0, 0.74 * scar + 0.55 * streak + 0.31 * grit - 0.58) * (
            0.45 + 0.44 * age
        )
        # 十几厘米至一米的成片残损叠加在细颗粒之上，低残量的旧字只剩漆岛。
        scab = paint.cloud(rng, portion.shape, 17, 13)
        patch = paint.cloud(rng, portion.shape, 57, 27)
        mask = paint.smooth(1.46 - 1.04 * age + 0.46 * scab + 0.33 * patch + 0.19 * grit)
        depth = np.clip(1.03 + 0.21 * streak + 0.18 * grit - loss, 0.01, 1.22)
        depth *= (0.12 + 0.88 * mask) * (1 - 0.17 * age)
        fresh = np.clip(portion * depth, 0, 255)
        np.maximum(roi, np.uint8(fresh[:, :, None] * PALETTE[colour]), out=roi)
    # 公制边界向内褪色。道路外、计时线和无图块区域均不能出现图集相邻行。
    s = start + (np.arange(w) + 0.5) / RATE
    d = HALF - (np.arange(h)[:, None] + 0.5) / RATE
    l, r = [np.interp(s, road["s"], road[key]) for key in ("left", "right")]
    fade = paint.smooth((np.minimum(s - start, end - s) - PAD - 0.95) / 0.56)
    fade *= (s > 4) & (s < 20828)
    for i in range(0, h, 64):
        j = slice(i, i + 64)
        mask = paint.smooth((np.minimum(d[j] - l, r - d[j]) - 0.21) * 5)
        mask *= paint.smooth((HALF - abs(d[j]) - 0.13) / 0.24)
        # 弯心外来车走线重叠处能磨穿一束漆，保留相邻仍清晰的滚刷区。
        for centre, y, slope, span, width in (
            (14528.0, -0.50, -0.13, 9.1, 0.112),
            (14529.0, 1.12, -0.13, 8.4, 0.094),
            (15386.8, 0.09, 0.07, 6.9, 0.086),
        ):
            if abs(centre - 0.5 * (start + end)) < 0.5 * (end - start) + span:
                diff = s - centre
                line = y + diff * slope + 0.018 * np.sin(diff * 2.18)
                wear = paint.smooth(1.62 - abs(d[j] - line) / width)
                mask *= 1 - 0.87 * wear * paint.smooth(2.4 * (1 - abs(diff) / span))
        image[j] = image[j] * (mask * fade)[:, :, None]
    return image


def build():
    """将稀疏遮罩和索引写入衍生目录，不覆盖原始三张测绘图。"""
    OUT.mkdir(parents=True, exist_ok=True)
    with np.load(os.getenv("RING_ROAD", WORK / "edge.npz")) as data:
        road = {k: data[k] for k in ("s", "ks", "left", "right")}
    indices, strokes = stations(active_paint(road))
    rows = (len(indices) + COLS - 1) // COLS
    assert rows * HEIGHT <= 16384 and COLS * WIDTH <= 16384
    atlas = np.zeros((rows * HEIGHT, COLS * WIDTH, 3), np.uint8)
    shapes = symbols()
    # 图像文件从左上角开始存储，Blender 的 UV 从左下角起算。
    for group in np.split(indices, np.where(np.diff(indices) > 1)[0] + 1):
        start, end = int(group[0]) * SPAN - PAD, (int(group[-1]) + 1) * SPAN + PAD
        data = swath(start, end, strokes, road, shapes)
        for j, index in enumerate(group):
            row, col = divmod(indices.index(index), COLS)
            x, y = col * WIDTH, (rows - 1 - row) * HEIGHT
            a = j * SPAN * RATE
            block = data[:, a : a + WIDTH]
            assert not block[[0, -1]].any()
            atlas[y : y + HEIGHT, x : x + WIDTH] = block[:, :, ::-1]
    if not cv2.imwrite(str(OUT / "ink.png"), atlas, [cv2.IMWRITE_PNG_COMPRESSION, 3]):
        raise OSError(OUT / "ink.png")
    meta = {
        "span": SPAN,
        "pad": PAD,
        "half": HALF,
        "columns": COLS,
        "rows": rows,
        "pixels_per_metre": RATE,
        "indices": indices,
        "inscriptions": len(strokes),
        "source": "DOP20 / artistic reconstruction",
    }
    (OUT / "ink.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(len(strokes), "inscriptions", len(indices), "tiles", atlas.shape, "pixels")
