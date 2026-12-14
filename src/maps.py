"""Draw meow-dust2-b, meow-nuke and meow-cache."""

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from meowlib import S, blank_mask, face, face_height, lines, paint, put, save

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
FONT = "/System/Library/Fonts/Supplemental/Arial Black.ttf"
SAND = (222, 188, 128, 255)
SAND_LINE = (186, 147, 92, 255)
STENCIL = (176, 64, 44, 255)
CRATE = (186, 132, 72, 255)
CRATE_LINE = (120, 80, 40, 255)


def stencil(img, ch, xy, size=250):
    m = blank_mask()
    d = ImageDraw.Draw(m)
    d.text(xy, ch, font=ImageFont.truetype(FONT, size), fill=255, anchor="mm")
    d.line([(xy[0] - 90, xy[1]), (xy[0] + 90, xy[1])], fill=0, width=14)
    paint(img, m, STENCIL)


def crate(img, box, line_w=22):
    m = blank_mask()
    ImageDraw.Draw(m).rounded_rectangle(box, radius=16, fill=255)
    put(img, m, CRATE)
    x0, y0, x1, y1 = box
    p = round((x1 - x0) * 0.09)
    ix0, iy0, ix1, iy1 = x0 + p, y0 + p, x1 - p, y1 - p
    segs = [
        [(ix0, iy0), (ix1, iy0)],
        [(ix1, iy0), (ix1, iy1)],
        [(ix1, iy1), (ix0, iy1)],
        [(ix0, iy1), (ix0, iy0)],
        [(ix0, iy0), (ix1, iy1)],
        [(ix1, iy0), (ix0, iy1)],
    ]
    paint(img, lines(m, segs, line_w), CRATE_LINE)


def sand_wall(img):
    wall = blank_mask()
    ImageDraw.Draw(wall).rounded_rectangle([30, 90, 994, 960], radius=40, fill=255)
    paint(img, wall, SAND)
    segs = []
    for i, y in enumerate(range(230, 960, 140)):
        segs.append([(30, y), (994, y)])
        off = 0 if i % 2 else 120
        for x in range(off + 60, 994, 240):
            segs.append([(x, y - 140), (x, y)])
    paint(img, lines(wall, segs, 12), SAND_LINE)


def dust2_b():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sand_wall(img)
    stencil(img, "B", (190, 250))
    # Arched tunnel mouth: stone trim, dark inside.
    trim = blank_mask()
    td = ImageDraw.Draw(trim)
    td.rectangle([310, 640, 920, 960], fill=255)
    td.ellipse([310, 330, 920, 950], fill=255)
    put(img, trim, SAND_LINE, 14)
    inside = blank_mask()
    idr = ImageDraw.Draw(inside)
    idr.rectangle([350, 640, 880, 960], fill=255)
    idr.ellipse([350, 370, 880, 910], fill=255)
    paint(img, inside, (66, 46, 32, 255))
    fw = 430
    face(img, fw, 615 - fw // 2, 960 - face_height(fw))
    crate(img, (50, 730, 320, 1000))
    return img


def nuke():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    wall = blank_mask()
    ImageDraw.Draw(wall).rounded_rectangle([30, 90, 994, 960], radius=40, fill=255)
    paint(img, wall, (168, 176, 182, 255))
    paint(
        img,
        lines(wall, [[(x, 90), (x, 960)] for x in (222, 414, 606, 798)], 12),
        (132, 140, 148, 255),
    )
    # Radiation sign.
    cx, cy, r = 760, 290, 165
    sign = blank_mask()
    ImageDraw.Draw(sign).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    put(img, sign, (245, 197, 24, 255), 14)
    tre = blank_mask()
    td = ImageDraw.Draw(tre)
    R = r * 0.86
    for a in (90, 210, 330):
        td.pieslice([cx - R, cy - R, cx + R, cy + R], a - 30, a + 30, fill=255)
    hole = round(r * 0.3)
    td.ellipse([cx - hole, cy - hole, cx + hole, cy + hole], fill=0)
    dot = round(r * 0.18)
    td.ellipse([cx - dot, cy - dot, cx + dot, cy + dot], fill=255)
    paint(img, tre, (34, 34, 34, 255))
    # Cat peeking over a hazard-striped barrier.
    top = 690
    fw = 480
    face(img, fw, 110, top - round(face_height(fw) * 0.56))
    bar = blank_mask()
    ImageDraw.Draw(bar).rounded_rectangle([40, top, 984, 900], radius=24, fill=255)
    put(img, bar, (245, 197, 24, 255))
    stripes = [[(x, top - 20), (x - 210, 920)] for x in range(80, 1240, 140)]
    paint(img, lines(bar, stripes, 64), (34, 34, 34, 255))
    legs = blank_mask()
    ld = ImageDraw.Draw(legs)
    for x in (150, 830):
        ld.rounded_rectangle([x, 900, x + 50, 1010], radius=14, fill=255)
    put(img, legs, (110, 116, 122, 255), 10)
    return img


def cache():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    steel = (110, 124, 134, 255)
    cx, cy, R = 512, 400, 360
    # A-frame legs behind the wheel.
    legs = blank_mask()
    ld = ImageDraw.Draw(legs)
    for fx in (250, 774):
        ld.line([(cx, cy), (fx, 1000)], fill=255, width=40)
    paint(img, legs, steel)
    rim = blank_mask()
    rd = ImageDraw.Draw(rim)
    rd.ellipse([cx - R, cy - R, cx + R, cy + R], outline=255, width=34)
    for k in range(8):
        a = math.radians(k * 45 + 22.5)
        rd.line(
            [(cx, cy), (cx + R * math.cos(a), cy + R * math.sin(a))], fill=255, width=16
        )
    rd.ellipse([cx - 46, cy - 46, cx + 46, cy + 46], fill=255)
    put(img, rim, steel, 12)
    cabins = blank_mask()
    cd = ImageDraw.Draw(cabins)
    for k in range(8):
        a = math.radians(k * 45 - 90)
        x, y = cx + R * math.cos(a), cy + R * math.sin(a)
        if y > cy + R * 0.8:
            continue
        cd.rounded_rectangle([x - 52, y, x + 52, y + 90], radius=22, fill=255)
    put(img, cabins, (245, 197, 24, 255), 12)
    # The cat riding the bottom cabin.
    fw = 420
    fh = face_height(fw)
    bowl_top = 860
    face(img, fw, cx - fw // 2, bowl_top - round(fh * 0.6))
    bowl = blank_mask()
    bd = ImageDraw.Draw(bowl)
    bd.rounded_rectangle([cx - 250, bowl_top, cx + 250, 1000], radius=50, fill=255)
    put(img, bowl, (245, 197, 24, 255))
    paint(
        img,
        lines(bowl, [[(cx - 250, bowl_top + 40), (cx + 250, bowl_top + 40)]], 18),
        (214, 160, 20, 255),
    )
    return img


for name, fn in (("meow-dust2-b", dust2_b), ("meow-nuke", nuke), ("meow-cache", cache)):
    save(fn(), OUT / f"{name}.png")
