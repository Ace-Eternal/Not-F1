"""Diagnostic images and exact pixel locations on release photographs."""

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

here = Path(__file__).resolve().parents[2] / "livery"
refs = here / "reference"
art = here / "artwork"
work = here / "work"
REF = {
    "L": "AP-1UTN4924H2111_news.jpg",
    "LC": "AP-1UTN48H8N2111_news.jpg",
    "R": "AP-1UTKZFZP12111_hires_jpeg_24bit_rgb_news.jpg",
    "RC": "AP-1UTN4A3UH2112_news.jpg",
    "B": "AP-1UTKZGHM12111_hires_jpeg_24bit_rgb.jpg",
    "F": "AP-1UTJ7T1VD1W11_hires_jpeg_24bit_rgb (1).jpg",
    "A": "RB14 B.jpg",
    "Q": "AP-1UTJ7SW1H1W11_hires_jpeg_24bit_rgb.jpg",
    "P": "AP-1UTMZ35MN1W11_news.jpg",
}


def image(tag):
    return Image.open(refs / REF[tag]).convert("RGB")


def grid(tag, x0, y0, x1, y1, step=50, mag=1, b=1.5):
    pic = image(tag).crop((x0, y0, x1, y1))
    pic = ImageEnhance.Brightness(pic).enhance(b)
    pic = pic.resize((round(pic.width * mag), round(pic.height * mag)))
    lines = Image.new("RGBA", pic.size)
    d = ImageDraw.Draw(lines)
    font = ImageFont.load_default(size=12)
    for x in range(x0, x1, step):
        u = (x - x0) * mag
        d.line((u, 0, u, pic.height), fill=(125, 245, 210, 65))
        for y in range(y0, y1, step):
            v = (y - y0) * mag
            d.line((u - 2, v, u + 2, v), fill=(245, 70, 70, 200))
            d.line((u, v - 2, u, v + 2), fill=(245, 70, 70, 200))
        for v in (0, pic.height - 15):
            d.text((u + 2, v), str(x), font=font, fill="yellow", stroke_width=1, stroke_fill="black")
    for y in range(y0, y1, step):
        v = (y - y0) * mag
        d.line((0, v, pic.width, v), fill=(125, 245, 210, 65))
        for u in (0, pic.width - 32):
            d.text((u, v + 2), str(y), font=font, fill="yellow", stroke_width=1, stroke_fill="black")
    pic.paste(lines, (0, 0), lines)
    pic.save(work / f"grid{tag}.png")


if __name__ == "__main__":
    import sys

    grid(sys.argv[1], *map(int, sys.argv[2:]))


def chromatic(tag, x0, y0, x1, y1, mag=2, step=25, guide=True):
    rgb = np.array(image(tag).crop((x0, y0, x1, y1)), "f")
    r, g, b = rgb.transpose(2, 0, 1)
    d = b - r
    if tag == "R":
        d *= 1.45
    if tag in ("F", "A", "Q"):
        d *= 1.65
    c = np.array([[25, 25, 35], [23, 70, 76], [30, 103, 131], [27, 108, 218], [29, 122, 255]])
    a = np.select([d < 24, d < 40, d < 58, d < 84], [0, 1, 2, 3], default=4)
    out = c[a]
    out[(r > 116) & (g > 116) & (b > 116)] = 235
    out[g > b + 12] = [8, 10, 14]
    pic = Image.fromarray(out.astype("uint8")).resize(
        (int((x1 - x0) * mag), int((y1 - y0) * mag)), Image.Resampling.NEAREST
    )
    lines = Image.new("RGBA", pic.size)
    d = ImageDraw.Draw(lines)
    font = ImageFont.load_default(size=11)
    if guide:
        for x in range(x0, x1, step):
            u = (x - x0) * mag
            d.line((u, 0, u, pic.height), fill=(255, 146, 143, 84))
            for v in (0, pic.height - 15):
                d.text((u + 1, v), str(x), font=font, fill="yellow", stroke_width=1, stroke_fill="black")
        for y in range(y0, y1, step):
            v = (y - y0) * mag
            d.line((0, v, pic.width, v), fill=(255, 146, 143, 84))
            for u in (0, pic.width - 32):
                d.text((u, v + 2), str(y), font=font, fill="yellow", stroke_width=1, stroke_fill="black")
        pic.paste(lines, (0, 0), lines)
    pic.save(work / f"chroma{tag}.png")
