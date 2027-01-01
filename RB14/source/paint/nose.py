import cv2
import numpy as np
from flanks import marks
from project import noseuv
from survey import art, work
from vector import (
    BASE,
    COBALT,
    PETROL,
    WHITE,
    boxes,
    doc,
    draw,
    g,
    path,
    rect,
    trace,
    transform,
)


def donor_outline():
    # Map only the charging animal silhouette from Dave Love's RB14 to the two
    # folded cheek panels. Never bake diffuse lighting, normal or specular pixels.
    from studio import here, ii, ot, p, raster, t

    tri = t[ii == 247]
    xyz = p[tri]
    valid = (xyz[:, :, 2].mean(1) < -1.46) & (xyz[:, :, 2].mean(1) > -2.55)
    valid &= np.abs(xyz[:, :, 0]).mean(1) > 0.025
    valid &= ot[tri][:, :, 1].mean(1) % 1 < 0.65
    tri = tri[valid]
    uv = ot[tri]
    rgb = cv2.imread(str(here / "original/maps/04.png"))
    extent = (1520, 961, 2230, 1568)
    s = 3
    v = noseuv(p[tri])
    v -= [extent[0], extent[1]]
    screen = np.concatenate([v * s, (10 - p[tri][:, :, 1:2] - np.abs(p[tri][:, :, 0:1]))], -1)
    face, bary, _z = raster(((extent[2] - extent[0]) * s, (extent[3] - extent[1]) * s), screen)
    coords = np.einsum("ijk,ijkl->ijl", bary, uv[face])
    colors = cv2.remap(
        rgb, (coords % 1 * 4096 - 0.5).astype("f"), None, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP
    )
    mask = ((colors[:, :, 2].astype("i") - colors[:, :, 1]) > 77) & (face >= 0)
    # Discard UV surfaces on the inside at the lower return.
    q = np.where(mask, 255, 0).astype("uint8")
    _labels, _lab, stats, _ctr = cv2.connectedComponentsWithStats(q)
    print("nose projection", stats[1:][np.argsort(-stats[1:, 4])[:10]])
    cv2.imwrite(str(work / "nose_mask.png"), cv2.resize(q, None, fx=0.55, fy=0.55))
    mask = cv2.medianBlur(q, 3) > 0
    data = trace(mask, s, extent[0], extent[1], alpha=1, curve=0.6, speck=14)
    (art / "nose-outline.path").write_text(data)


def nose():
    a = path(
        "M1774 999L1813 993H1846V987H1858V973H1866V968H1844V983H1817V987H1776Z "
        "M1906 984H1927V993H1907Z M1804 948H1826V963H1806Z M1956 947H1990V982H1959Z "
        "M1749 1033H1806V1063H1785V1103H1744Z M1852 1010H1953V1033H1852Z "
        "M1903 1064H1970V1086H1930V1104H1903Z M1847 1097H1905V1118H1847Z "
        "M1702 1216H1731V1259H1702Z M1795 1317H1860V1364H1812V1352H1750V1321Z "
        "M1897 1293H1946V1319H1897Z M1891 1383H2004V1402H1891Z M1826 1431H1848V1461H1826Z "
        "M1716 1447H1752V1486H1716Z M1965 1469H2002V1497H1965Z",
        PETROL,
    )
    a += path(
        "M1776 991L1819 985H1844V975H1867V968H1845V983H1816L1774 991Z "
        "M1780 991H1848V1003H1867V1011H1901V1001H1924V1015H1860V1027H1847V1050H1896V1066H1876V1080H1863V1072H1851V1093H1897V1119H1802V1108H1813V1098H1799V1066H1773V1045H1780Z "
        "M1786 933H1800V948H1778Z M1892 948H1925V953H1940V960H1901Z M1906 984H1927V992H1906Z "
        "M1785 1180H1791V1192H1837V1209H1836V1232H1879V1217H1889V1232H1958V1206H1880V1185H1969V1239H1944V1258H1793V1234H1773V1213H1786Z "
        "M1791 1295H1829V1281H1837V1317H1785V1325H1757V1294Z "
        "M1880 1277H1934V1300H1947V1318H1906V1378H2017V1414H1985V1409H1938V1422H1901V1415H1861V1293H1880Z "
        "M1814 1350H1834V1372H1814Z M1900 1437H1939V1453H1909V1469H1882V1451H1900Z "
        "M1812 1451H1838V1474H1868V1493H1854V1500H1886V1514H1802V1494H1825V1480H1812Z",
        COBALT,
    )
    a += path(
        "M1600 1430H1646V1466H1668V1490H1635V1471H1600Z M1659 1500H1696V1511H1685V1527H1658Z "
        "M2031 1449H2060V1433H2085V1449H2103V1466H2092V1485H2074V1466H2052V1481H2031Z "
        "M2100 1511H2131V1533H2097Z",
        COBALT,
    )
    a = g("Nose-cobalt", a)
    silhouette = (art / "nose-outline.path").read_text()
    a += g("Nose-bulls", path(silhouette, WHITE, "nose-film"))
    # Chips on each flank were checked against the turned-left nose close-up,
    # the dorsal pits image and the right-hand trackside frame. Signed positions
    # are offsets from the longitudinal axis of the folded bonnet.
    for k, sgn in [("L", 1), ("R", -1)]:
        holes = path(
            "M65 1305H70V1312H66V1316H61V1324H56V1319H52V1312H65Z "
            "M121 1216H134V1226H121Z M130 1212H145V1218H142V1221H139V1217H130Z "
            "M141 1218H145V1226H141V1232H138V1227H136V1224H141Z "
            "M122 1324H128V1320H131V1329H127V1331H119V1328H122Z "
            "M157 1270H164V1276H169V1290H163V1283H159V1275H157Z "
            "M159 1262H162V1267H159Z M178 1330H183V1335H178Z "
            "M150 1382H157V1377H154V1373H159V1376H165V1381H154V1384H150Z",
            BASE,
        )
        holes += boxes(
            BASE,
            (104, 1277, 6, 6),
            (100, 1274, 4, 5),
            (122, 1301, 3, 3),
            (116, 1328, 2, 2),
            (142, 1211, 3, 3),
            (130, 1228, 3, 3),
            (154, 1160, 8, 8),
            (145, 1156, 5, 5),
            (114, 1176, 4, 4),
            (139, 1314, 3, 4),
            (155, 1315, 2, 3),
            (171, 1184, 3, 3),
            (193, 1155, 8, 8),
            (190, 1150, 3, 6),
            (76, 1257, 2, 2),
            (189, 1219, 2, 5),
            (142, 1340, 3, 2),
            (138, 1236, 3, 3),
        )
        holes += path("M92 1203H107V1212H92Z M121 1206H123V1211H121Z M114 1205H118V1211H114Z", COBALT)
        holes += boxes(
            WHITE,
            (46, 1323, 4, 6),
            (52, 1320, 5, 5),
            (62, 1317, 4, 6),
            (209, 1145, 7, 4),
            (211, 1149, 4, 6),
            (217, 1148, 3, 4),
            (190, 1276, 5, 5),
        )
        a += g(k + "-nose-print-breaks", holes, transform(1872, 0, sgn, 1))
    a += marks["N-3"]
    return a


if __name__ == "__main__":
    donor_outline()
    box = (1520, 950, 710, 640)
    svg = doc(box, rect(BASE, *box) + nose())
    draw(svg, width=1300).save(work / "nose-art.png")
