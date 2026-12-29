"""Trace the white chips independently. Input only the documented high-resolution field photographs."""

import json

from survey import art, work
from vector import BASE, doc, donor_stencil, draw, rect, stamp, stencil


def printmarks():
    marks = {}

    def take(n, *a, **k):
        print(n, flush=True)
        marks[n] = stencil(*a, layer=n, **k)

    take(
        "L-bull",
        "L",
        (1410, 1028, 1875, 1198),
        141,
        outline=[
            1412,
            1168,
            1450,
            1100,
            1507,
            1042,
            1610,
            1036,
            1687,
            1053,
            1825,
            1060,
            1829,
            1125,
            1824,
            1140,
            1838,
            1166,
            1868,
            1182,
            1868,
            1195,
            1751,
            1185,
            1698,
            1178,
            1650,
            1185,
            1562,
            1179,
            1542,
            1171,
            1515,
            1170,
            1502,
            1182,
            1430,
            1178,
        ],
        exclude=[(1501, 1170, 1549, 1190), (1669, 1174, 1680, 1185), (1760, 1173, 1765, 1181)],
    )
    take(
        "R-bull",
        "R",
        (811, 310, 1310, 495),
        133,
        outline=[
            814,
            489,
            827,
            470,
            852,
            468,
            865,
            442,
            885,
            435,
            897,
            413,
            870,
            375,
            857,
            341,
            1008,
            335,
            1110,
            311,
            1222,
            314,
            1293,
            432,
            1308,
            454,
            1230,
            466,
            1190,
            464,
            1189,
            454,
            1153,
            461,
            1127,
            481,
            1035,
            479,
            1000,
            480,
        ],
        exclude=[(1134, 466, 1184, 490), (1300, 451, 1310, 470)],
    )
    take(
        "L-3",
        "L",
        (1831, 1095, 1940, 1175),
        143,
        outline=[1835, 1135, 1839, 1103, 1900, 1095, 1938, 1097, 1938, 1169, 1852, 1175, 1835, 1163],
        exclude=[(1863, 1144, 1875, 1149)],
    )
    take("R-3", "R", (748, 387, 863, 474), 126, outline=[750, 387, 863, 387, 863, 463, 837, 471, 750, 471])
    take(
        "L-word",
        "L",
        (1294, 1239, 1710, 1377),
        132,
        exclude=[(1466, 1240, 1477, 1246), (1699, 1360, 1710, 1377)],
        levels_at=[(1297, 1289, 1377, 1349, 56)],
        alpha=0.6,
    )
    take(
        "R-word",
        "R",
        (956, 540, 1404, 698),
        124,
        exclude=[(956, 540, 980, 562)],
        levels_at=[(1351, 576, 1403, 684, 57), (1324, 597, 1350, 689, 28)],
        alpha=0.6,
    )
    take("N-3", "F", (1787, 984, 1974, 1067), 144, alpha=0.97, speck=9)
    for key, box in [
        ("IBM", (1427, 2260, 1627, 2365)),
        ("Siemens", (1690, 2277, 1991, 2345)),
        ("HPE", (2056, 2250, 2329, 2374)),
        ("Mobil1", (1735, 3326, 2304, 3481)),
        ("Puma", (2430, 99, 2803, 405)),
        ("Aston", (2173, 1462, 3766, 1672)),
        ("Citrix", (1710, 2927, 2318, 3188)),
        ("Esso", (1745, 668, 2380, 904)),
        ("RedBull", (1047, 2677, 1555, 2826)),
    ]:
        print(key, flush=True)
        marks[key] = donor_stencil(
            box, mode="white" if key == "Esso" else "alpha", threshold=0.7 if key == "Esso" else 0.5
        )
    (art / "stencils.json").write_text(json.dumps(marks, indent=2))


def proof():
    marks = json.loads((art / "stencils.json").read_text())
    for name, box in [
        ("L", (1270, 1030, 700, 360)),
        ("R", (720, 300, 700, 410)),
        ("N", (1780, 980, 210, 95)),
    ]:
        s = doc(
            box,
            rect(BASE, *box) + "".join(value for k, value in marks.items() if k.startswith(name + "-")),
            name,
        )
        draw(s, width=box[2] * 2).save(work / f"{name}-stencil.png")
    parts = ""
    for idx, (key, st) in enumerate((k, v) for k, v in marks.items() if not isinstance(v, str)):
        parts += stamp(st, 0, idx * 160, 550, 130, key=key)
    draw(doc((0, 0, 550, 160 * (idx + 1)), rect(BASE, 0, 0, 550, 160 * (idx + 1)) + parts)).save(
        work / "source-stencils.png"
    )


if __name__ == "__main__":
    printmarks()
    proof()
