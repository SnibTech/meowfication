"""Classic-meow scenes: insurance workflow, engineering reactions, built world, team life."""

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from meowlib import S, blank_mask, cut, face, face_height, paint, put, save

WHITE = (255, 255, 255, 255)
INK = (40, 40, 40, 255)
GREY = (170, 176, 188, 255)
LINE = (150, 160, 178, 255)
BLUE = (52, 120, 210, 255)
GREEN = (46, 160, 90, 255)
RED = (214, 50, 60, 255)
ORANGE = (240, 130, 30, 255)
BLACK = "/System/Library/Fonts/Supplemental/Arial Black.ttf"


def canvas():
    return Image.new("RGBA", (S, S), (0, 0, 0, 0))


def grow(m, w):
    return m.filter(ImageFilter.MaxFilter(2 * w + 1))


def sharp(m, blur=8):
    return m.filter(ImageFilter.GaussianBlur(blur)).point(
        lambda v: 255 if v > 127 else 0
    )


def rot(m, angle, c):
    return m.rotate(angle, center=c, resample=Image.BICUBIC).point(
        lambda v: 255 if v > 127 else 0
    )


class Face:
    """Places the classic meow face and exposes its landmarks."""

    def __init__(self, fw, fx, bottom):
        self.fw, self.fx, self.h = fw, fx, face_height(fw)
        self.fy = bottom - self.h
        k = fw / 876
        self.k = k
        self.eyes = [
            (fx + 247 * k, self.fy + 303 * k),
            (fx + 563 * k, self.fy + 303 * k),
        ]
        self.cx = fx + fw / 2
        self.top = self.fy + 70 * k

    def draw(self, img):
        face(img, self.fw, self.fx, self.fy)


def left_face(img, fw=620, bottom=1000):
    f = Face(fw, 20, bottom)
    f.draw(img)
    return f


def centre_face(img, fw=700, bottom=1004):
    f = Face(fw, (S - fw) // 2, bottom)
    f.draw(img)
    return f


def outlined(img, m, fill, line=GREY, w=10, gap=14):
    put(img, grow(m, w), line, gap)
    paint(img, m, fill)


def text_mask(txt, size, c, angle=0):
    m = blank_mask()
    ImageDraw.Draw(m).text(
        c, txt, font=ImageFont.truetype(BLACK, size), fill=255, anchor="mm"
    )
    return rot(m, angle, c) if angle else m


def disc(c, r):
    m = blank_mask()
    ImageDraw.Draw(m).ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=255)
    return m


def check(d, c, s, fill=WHITE, width=None):
    x, y = c
    d.line(
        [(x - s, y), (x - s * 0.3, y + s * 0.7), (x + s, y - s * 0.7)],
        fill=fill,
        width=width or int(s * 0.45),
        joint="curve",
    )


def cross(d, c, s, fill=WHITE, width=None):
    x, y = c
    w = width or int(s * 0.45)
    d.line([(x - s, y - s), (x + s, y + s)], fill=fill, width=w)
    d.line([(x - s, y + s), (x + s, y - s)], fill=fill, width=w)


def paper(img, box, angle=0, rows=4, seed_widths=(0.85, 0.7, 0.85, 0.55, 0.75)):
    x0, y0, x1, y1 = box
    c = ((x0 + x1) / 2, (y0 + y1) / 2)
    m = blank_mask()
    ImageDraw.Draw(m).rounded_rectangle(box, 28, fill=255)
    m = rot(m, angle, c)
    outlined(img, m, WHITE)
    lines = blank_mask()
    ld = ImageDraw.Draw(lines)
    for i in range(rows):
        y = y0 + 70 + i * 68
        w = (x1 - x0 - 100) * seed_widths[i % len(seed_widths)]
        ld.rounded_rectangle([x0 + 50, y, x0 + 50 + w, y + 22], 11, fill=255)
    paint(img, rot(lines, angle, c), LINE)


def stamp(img, c, r, colour, mark):
    put(img, disc(c, r), colour, 14)
    d = ImageDraw.Draw(img)
    d.ellipse(
        [c[0] - r + 18, c[1] - r + 18, c[0] + r - 18, c[1] + r - 18],
        outline=WHITE,
        width=8,
    )
    mark(d, c, r * 0.42)


def flame(c, w, h):
    x, y = c
    m = blank_mask()
    d = ImageDraw.Draw(m)
    d.ellipse([x - w / 2, y - w, x + w / 2, y], fill=255)
    d.polygon(
        [(x - w / 2, y - w / 2), (x + w * 0.08, y - h), (x + w / 2, y - w / 2)],
        fill=255,
    )
    return sharp(m, 10)


def sunglasses(img, f):
    m = blank_mask()
    d = ImageDraw.Draw(m)
    for x, y in f.eyes:
        d.rounded_rectangle(
            [
                x - 105 * f.k * 1.2,
                y - 70 * f.k * 1.2,
                x + 105 * f.k * 1.2,
                y + 80 * f.k * 1.2,
            ],
            50,
            fill=255,
        )
    (lx, ly), (rx, _) = f.eyes
    d.line([(lx, ly - 20), (rx, ly - 20)], fill=255, width=28)
    put(img, m, (25, 25, 30, 255), 10)
    d = ImageDraw.Draw(img)
    for x, y in f.eyes:
        d.line(
            [(x - 60 * f.k, y - 30 * f.k), (x - 20 * f.k, y - 30 * f.k)],
            fill=(120, 130, 150, 255),
            width=14,
        )


# --- insurance workflow -------------------------------------------------------


def quote():
    img = canvas()
    left_face(img)
    c = (815, 590)
    tag = blank_mask()
    td = ImageDraw.Draw(tag)
    td.polygon([(610, 590), (700, 430), (970, 430), (970, 750), (700, 750)], fill=255)
    tag = sharp(tag, 6)
    ImageDraw.Draw(tag).ellipse([680, 562, 736, 618], fill=0)
    put(img, rot(tag, 18, c), BLUE, 16)
    paint(img, text_mask("$", 230, (845, 595), 18), WHITE)
    return img


def bound():
    img = canvas()
    left_face(img)
    paper(img, (590, 260, 960, 760), -6)
    stamp(img, (860, 800), 140, GREEN, check)
    return img


def declined():
    img = canvas()
    left_face(img)
    paper(img, (590, 260, 960, 760), -6)
    stamp(img, (860, 800), 140, RED, cross)
    return img


def renewal():
    img = canvas()
    left_face(img)
    cal = blank_mask()
    ImageDraw.Draw(cal).rounded_rectangle([580, 380, 1000, 820], 40, fill=255)
    outlined(img, cal, WHITE)
    band = blank_mask()
    ImageDraw.Draw(band).rounded_rectangle([580, 380, 1000, 500], 40, fill=255)
    ImageDraw.Draw(band).rectangle([580, 460, 1000, 500], fill=255)
    paint(img, band, RED)
    d = ImageDraw.Draw(img)
    for x in (680, 900):
        d.rounded_rectangle([x - 18, 340, x + 18, 430], 18, fill=(90, 96, 108, 255))
    cx, cy, r = 790, 665, 105
    for a0, a1 in ((200, 340), (20, 160)):
        d.arc([cx - r, cy - r, cx + r, cy + r], a0, a1, fill=BLUE, width=30)
        t = math.radians(a1)
        ex, ey = cx + r * math.cos(t), cy + r * math.sin(t)
        tx, ty = -math.sin(t), math.cos(t)
        nx, ny = math.cos(t), math.sin(t)
        d.polygon(
            [
                (ex + tx * 50, ey + ty * 50),
                (ex + nx * 45, ey + ny * 45),
                (ex - nx * 45, ey - ny * 45),
            ],
            fill=BLUE,
        )
    return img


def claim():
    img = canvas()
    f = centre_face(img, fw=700, bottom=960)
    kit = blank_mask()
    ImageDraw.Draw(kit).rounded_rectangle([740, 700, 1010, 950], 36, fill=255)
    outlined(img, kit, WHITE)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([780, 690, 970, 712], 10, fill=(90, 96, 108, 255))
    d.rectangle([845, 750, 905, 900], fill=RED)
    d.rectangle([800, 795, 950, 855], fill=RED)
    # A plaster across the forehead.
    c = (f.fx + 600 * f.k, f.fy + 125 * f.k)
    tape = blank_mask()
    ImageDraw.Draw(tape).rounded_rectangle(
        [c[0] - 115, c[1] - 42, c[0] + 115, c[1] + 42], 40, fill=255
    )
    both = rot(tape, 35, c)
    both = Image.fromarray(
        __import__("numpy").maximum(
            __import__("numpy").asarray(both),
            __import__("numpy").asarray(rot(tape, -35, c)),
        )
    )
    put(img, both, (238, 196, 150, 255), 10)
    d = ImageDraw.Draw(img)
    d.rectangle([c[0] - 30, c[1] - 30, c[0] + 30, c[1] + 30], fill=(250, 225, 195, 255))
    return img


def coi():
    img = canvas()
    left_face(img, bottom=960)
    box = (510, 560, 980, 900)
    m = blank_mask()
    ImageDraw.Draw(m).rounded_rectangle(box, 24, fill=255)
    m = rot(m, 5, (762, 730))
    outlined(img, m, (255, 252, 240, 255))
    inner = blank_mask()
    ImageDraw.Draw(inner).rounded_rectangle(
        [535, 585, 955, 875], 14, outline=255, width=8
    )
    paint(img, rot(inner, 5, (762, 730)), BLUE)
    paint(img, text_mask("COI", 100, (720, 680), 5), (30, 60, 120, 255))
    lines = blank_mask()
    for y in (760, 810):
        ImageDraw.Draw(lines).rounded_rectangle([590, y, 820, y + 18], 9, fill=255)
    paint(img, rot(lines, 5, (762, 730)), LINE)
    sx, sy = 880, 800
    rib = blank_mask()
    rd = ImageDraw.Draw(rib)
    rd.polygon([(sx - 40, sy), (sx - 80, sy + 150), (sx - 10, sy + 115)], fill=255)
    rd.polygon([(sx + 40, sy), (sx + 80, sy + 150), (sx + 10, sy + 115)], fill=255)
    pts = [
        (
            sx + (85 if i % 2 == 0 else 70) * math.cos(math.pi * i / 12),
            sy + (85 if i % 2 == 0 else 70) * math.sin(math.pi * i / 12),
        )
        for i in range(24)
    ]
    rd.polygon(pts, fill=255)
    put(img, rib, (230, 170, 30, 255), 10)
    return img


def underwriting():
    img = canvas()
    left_face(img, fw=660)
    c, r = (720, 470), 165
    handle = blank_mask()
    ImageDraw.Draw(handle).line(
        [(c[0] + 120, c[1] + 120), (995, 790)], fill=255, width=80
    )
    put(img, sharp(handle, 4), (120, 80, 50, 255), 14)
    ring = disc(c, r + 28)
    cut(img, ring, 14)
    lens = Image.new("RGBA", (S, S), (190, 225, 250, 110))
    lens.putalpha(disc(c, r).point(lambda v: 110 if v else 0))
    img.alpha_composite(lens)
    d = ImageDraw.Draw(img)
    d.ellipse(
        [c[0] - r - 14, c[1] - r - 14, c[0] + r + 14, c[1] + r + 14],
        outline=(70, 74, 84, 255),
        width=40,
    )
    d.arc(
        [c[0] - r + 40, c[1] - r + 40, c[0] + r - 40, c[1] + r - 40],
        200,
        260,
        fill=WHITE,
        width=18,
    )
    return img


def loss_run():
    img = canvas()
    left_face(img)
    m = blank_mask()
    ImageDraw.Draw(m).rounded_rectangle([590, 300, 1000, 880], 28, fill=255)
    outlined(img, m, WHITE)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([640, 350, 900, 378], 14, fill=LINE)
    d.line([(640, 820), (950, 820)], fill=LINE, width=10)
    for i, h in enumerate((300, 170, 380, 120)):
        x = 650 + i * 75
        d.rounded_rectangle(
            [x, 815 - h, x + 55, 815],
            10,
            fill=(214, 64, 64, 255) if h > 200 else ORANGE,
        )
    return img


def submission():
    img = canvas()
    left_face(img, fw=600)
    d = ImageDraw.Draw(img)
    for i in range(6):
        t = i / 6
        x, y = 600 + 230 * t, 700 - 380 * t + 120 * math.sin(math.pi * t)
        d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=LINE)
    a, b, c_, e = (1000, 160), (640, 320), (800, 360), (830, 520)
    top = blank_mask()
    ImageDraw.Draw(top).polygon([a, b, c_], fill=255)
    low = blank_mask()
    ImageDraw.Draw(low).polygon([a, c_, e], fill=255)
    both = top.copy()
    both.paste(255, mask=low)
    put(img, grow(both, 10), GREY, 14)
    paint(img, top, WHITE)
    paint(img, low, (215, 222, 235, 255))
    return img


# --- engineering reactions ----------------------------------------------------


def lgtm():
    img = canvas()
    left_face(img, fw=640, bottom=940)
    c = (760, 820)
    m = blank_mask()
    ImageDraw.Draw(m).rounded_rectangle([520, 720, 1000, 920], 50, fill=255)
    put(img, rot(m, 10, c), GREEN, 16)
    paint(img, text_mask("LGTM", 120, (760, 818), 10), WHITE)
    return img


def ship_it():
    img = canvas()
    left_face(img, fw=600)
    lay = canvas()
    cx = 790
    body = blank_mask()
    bd = ImageDraw.Draw(body)
    bd.ellipse([cx - 65, 230, cx + 65, 560], fill=255)
    bd.rounded_rectangle([cx - 65, 400, cx + 65, 690], 30, fill=255)
    fins = blank_mask()
    fd = ImageDraw.Draw(fins)
    fd.polygon([(cx - 60, 560), (cx - 140, 720), (cx - 60, 680)], fill=255)
    fd.polygon([(cx + 60, 560), (cx + 140, 720), (cx + 60, 680)], fill=255)
    fl = flame((cx, 680), 110, 0)
    fl = blank_mask()
    ImageDraw.Draw(fl).polygon([(cx - 50, 690), (cx, 880), (cx + 50, 690)], fill=255)
    fl = sharp(grow(fl, 14), 10)
    lay.alpha_composite(
        Image.merge("RGBA", (*Image.new("RGB", (S, S), (250, 150, 40)).split(), fl))
    )
    inner = blank_mask()
    ImageDraw.Draw(inner).polygon([(cx - 28, 690), (cx, 820), (cx + 28, 690)], fill=255)
    put(lay, sharp(inner, 6), (255, 220, 80, 255), 0)
    put(lay, fins, RED, 0)
    put(lay, grow(body, 10), GREY, 0)
    paint(lay, body, WHITE)
    nose = blank_mask()
    ImageDraw.Draw(nose).rectangle([0, 0, S, 360], fill=255)
    paint(
        lay,
        Image.fromarray(
            __import__("numpy").minimum(
                __import__("numpy").asarray(nose), __import__("numpy").asarray(body)
            )
        ),
        RED,
    )
    d = ImageDraw.Draw(lay)
    d.ellipse(
        [cx - 42, 430, cx + 42, 514], fill=(60, 150, 230, 255), outline=GREY, width=12
    )
    lay = lay.rotate(-35, center=(cx, 520), resample=Image.BICUBIC)
    m = lay.getchannel("A").point(lambda v: 255 if v > 127 else 0)
    cut(img, m, 16)
    img.alpha_composite(lay)
    return img


def merged():
    img = canvas()
    left_face(img)
    c, r = (800, 640), 200
    put(img, disc(c, r), (130, 80, 223, 255), 16)
    d = ImageDraw.Draw(img)
    top, bot, right = (740, 535), (740, 760), (870, 660)
    d.line([top, bot], fill=WHITE, width=26)
    pts = [(740 + 130 * t, 560 + 100 * (t**0.6)) for t in [i / 12 for i in range(13)]]
    d.line(pts, fill=WHITE, width=26, joint="curve")
    for p in (top, bot, right):
        d.ellipse(
            [p[0] - 38, p[1] - 38, p[0] + 38, p[1] + 38],
            fill=(130, 80, 223, 255),
            outline=WHITE,
            width=20,
        )
    return img


def ci_green():
    img = canvas()
    left_face(img)
    stamp(img, (800, 720), 190, GREEN, check)
    return img


def ci_red():
    img = canvas()
    left_face(img)
    stamp(img, (800, 720), 190, RED, cross)
    return img


def on_call():
    img = canvas()
    left_face(img, fw=600)
    m = blank_mask()
    ImageDraw.Draw(m).rounded_rectangle([630, 520, 960, 820], 50, fill=255)
    put(img, m, (60, 64, 74, 255), 16)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([665, 555, 925, 680], 20, fill=(150, 220, 140, 255))
    d.line(
        [(690, 630), (740, 630), (765, 580), (800, 660), (830, 610), (900, 610)],
        fill=(30, 90, 40, 255),
        width=12,
        joint="curve",
    )
    for x in (700, 795, 890):
        d.ellipse([x - 26, 720, x + 26, 772], fill=(120, 126, 140, 255))
    put(img, disc((900, 500), 42), RED, 12)
    for i, rr in enumerate((80, 130)):
        d.arc(
            [900 - rr - 60, 500 - rr - 60, 900 + rr - 20, 500 + rr - 20],
            250,
            330,
            fill=RED,
            width=16,
        )
    return img


def bug():
    img = canvas()
    left_face(img)
    c = (810, 740)
    legs = blank_mask()
    ld = ImageDraw.Draw(legs)
    for dy in (-60, 20, 100):
        ld.line(
            [(c[0] - 120, c[1] + dy), (c[0] - 200, c[1] + dy + 40)], fill=255, width=22
        )
        ld.line(
            [(c[0] + 120, c[1] + dy), (c[0] + 200, c[1] + dy + 40)], fill=255, width=22
        )
    ld.line([(c[0] - 30, c[1] - 220), (c[0] - 90, c[1] - 320)], fill=255, width=18)
    ld.line([(c[0] + 30, c[1] - 220), (c[0] + 90, c[1] - 320)], fill=255, width=18)
    ld.ellipse([c[0] - 75, c[1] - 260, c[0] + 75, c[1] - 120], fill=255)
    ld.ellipse([c[0] - 160, c[1] - 170, c[0] + 160, c[1] + 190], fill=255)
    put(img, legs, INK, 16)
    shell = blank_mask()
    ImageDraw.Draw(shell).ellipse(
        [c[0] - 140, c[1] - 150, c[0] + 140, c[1] + 170], fill=255
    )
    paint(img, shell, RED)
    d = ImageDraw.Draw(img)
    d.line([(c[0], c[1] - 150), (c[0], c[1] + 170)], fill=INK, width=14)
    for x, y, r in ((-70, -40, 34), (70, -40, 34), (-75, 75, 30), (75, 75, 30)):
        d.ellipse([c[0] + x - r, c[1] + y - r, c[0] + x + r, c[1] + y + r], fill=INK)
    return img


def hotfix():
    img = canvas()
    left_face(img, fw=620)
    m = blank_mask()
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([760, 450, 920, 990], 60, fill=255)
    d.rounded_rectangle([800, 380, 880, 460], 12, fill=255)
    d.line([(880, 400), (990, 360)], fill=255, width=30)
    put(img, m, RED, 16)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([800, 380, 880, 450], 12, fill=(50, 50, 56, 255))
    d.line([(880, 400), (990, 360)], fill=(50, 50, 56, 255), width=30)
    d.rounded_rectangle([780, 600, 900, 760], 16, fill=WHITE)
    d.line(
        [(800, 380), (720, 340), (650, 380)],
        fill=(50, 50, 56, 255),
        width=24,
        joint="curve",
    )
    for y in (650, 700):
        d.rounded_rectangle([800, y, 880, y + 18], 9, fill=LINE)
    return img


def rollback():
    img = canvas()
    left_face(img)
    c, r = (790, 600), 170
    m = blank_mask()
    d = ImageDraw.Draw(m)
    d.arc([c[0] - r, c[1] - r, c[0] + r, c[1] + r], 180, 450, fill=255, width=70)
    d.polygon(
        [
            (c[0] - r - 100, c[1] - 10),
            (c[0] - r + 100, c[1] - 10),
            (c[0] - r, c[1] + 120),
        ],
        fill=255,
    )
    put(img, sharp(m, 4), BLUE, 16)
    return img


def prod_fire():
    img = canvas()
    for x, w, h, col in ((170, 300, 760, (232, 80, 40)), (512, 380, 1000, (232, 80, 40)),
                         (854, 300, 800, (232, 80, 40)), (320, 260, 700, (250, 150, 40)),
                         (700, 260, 760, (250, 150, 40)), (512, 240, 640, (255, 215, 70))):
        put(img, flame((x, 940), w, h), (*col, 255), 0)
    f = centre_face(img, fw=580, bottom=1004)
    x, y = f.fx + 700 * f.k, f.fy + 160 * f.k
    drop = blank_mask()
    dd = ImageDraw.Draw(drop)
    dd.ellipse([x - 30, y, x + 30, y + 60], fill=255)
    dd.polygon([(x - 28, y + 24), (x, y - 50), (x + 28, y + 24)], fill=255)
    put(img, drop, (110, 180, 240, 255), 8)
    return img


# --- built world --------------------------------------------------------------


def hardhat():
    img = canvas()
    f = centre_face(img, fw=720, bottom=1010)
    cx, brim = f.cx, f.top + 30
    w = f.fw * 0.36
    m = blank_mask()
    d = ImageDraw.Draw(m)
    d.chord([cx - w, brim - w * 0.8, cx + w, brim + w * 0.8], 180, 360, fill=255)
    d.rounded_rectangle([cx - w - 80, brim - 30, cx + w + 80, brim + 40], 30, fill=255)
    put(img, m, ORANGE, 16)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(
        [cx - 40, brim - w * 0.8 + 14, cx + 40, brim - 30],
        20,
        fill=(250, 170, 70, 255),
    )
    d.rounded_rectangle(
        [cx - w - 80, brim + 10, cx + w + 80, brim + 40], 20, fill=(200, 95, 20, 255)
    )
    return img


def crane():
    img = canvas()
    col = (232, 150, 30, 255)
    m = blank_mask()
    d = ImageDraw.Draw(m)
    d.rectangle([850, 130, 920, 1000], fill=255)
    d.rectangle([300, 150, 1004, 210], fill=255)
    d.polygon([(860, 150), (885, 50), (910, 150)], fill=255)
    put(img, m, col, 0)
    d = ImageDraw.Draw(img)
    for y in range(220, 1000, 80):
        d.line([(856, y), (914, y + 40)], fill=(180, 110, 20, 255), width=10)
        d.line([(914, y + 40), (856, y + 80)], fill=(180, 110, 20, 255), width=10)
    for x in range(320, 1000, 70):
        d.line([(x, 156), (x + 35, 204)], fill=(180, 110, 20, 255), width=8)
        d.line([(x + 35, 204), (x + 70, 156)], fill=(180, 110, 20, 255), width=8)
    d.rectangle([940, 215, 1004, 300], fill=(90, 96, 108, 255))
    d.line([(560, 210), (560, 330)], fill=(60, 60, 66, 255), width=8)
    beam = blank_mask()
    ImageDraw.Draw(beam).rectangle([420, 330, 700, 390], fill=255)
    put(img, beam, (120, 126, 140, 255), 8)
    d.line([(420, 345), (700, 345)], fill=(90, 96, 108, 255), width=8)
    d.line([(420, 375), (700, 375)], fill=(90, 96, 108, 255), width=8)
    left_face(img, fw=640, bottom=1004)
    return img


def excavator():
    img = canvas()
    left_face(img, fw=600)
    body = (240, 130, 30, 255)
    dark = (60, 60, 66, 255)
    arm = blank_mask()
    ad = ImageDraw.Draw(arm)
    ad.line([(860, 760), (930, 440)], fill=255, width=60)
    ad.line([(930, 440), (990, 640)], fill=255, width=50)
    put(img, arm, body, 14)
    bucket = blank_mask()
    ImageDraw.Draw(bucket).polygon(
        [(950, 620), (1015, 620), (1015, 730), (930, 700)], fill=255
    )
    put(img, bucket, dark, 10)
    tr = blank_mask()
    ImageDraw.Draw(tr).rounded_rectangle([560, 880, 960, 990], 55, fill=255)
    put(img, tr, dark, 14)
    d = ImageDraw.Draw(img)
    for x in (615, 700, 785, 870, 905):
        d.ellipse([x - 30, 905, x + 30, 965], fill=(140, 146, 158, 255))
    cab = blank_mask()
    cd = ImageDraw.Draw(cab)
    cd.rounded_rectangle([600, 720, 900, 880], 20, fill=255)
    cd.rounded_rectangle([620, 560, 790, 740], 24, fill=255)
    put(img, cab, body, 14)
    d.rounded_rectangle([645, 590, 765, 700], 14, fill=(140, 200, 240, 255))
    return img


def blueprint():
    img = canvas()
    left_face(img, fw=600)
    c = (755, 640)
    sheet = blank_mask()
    ImageDraw.Draw(sheet).rectangle([540, 380, 970, 900], fill=255)
    sheet = rot(sheet, -8, c)
    put(img, sheet, (40, 100, 190, 255), 16)
    grid = blank_mask()
    gd = ImageDraw.Draw(grid)
    for x in range(580, 970, 60):
        gd.line([(x, 400), (x, 890)], fill=255, width=4)
    for y in range(420, 900, 60):
        gd.line([(550, y), (960, y)], fill=255, width=4)
    hd = blank_mask()
    h = ImageDraw.Draw(hd)
    h.line(
        [(650, 860), (650, 640), (780, 520), (910, 640), (910, 860), (650, 860)],
        fill=255,
        width=14,
        joint="curve",
    )
    h.rectangle([740, 740, 820, 860], outline=255, width=12)
    paint(img, rot(grid, -8, c), (100, 150, 220, 255))
    paint(img, rot(hd, -8, c), WHITE)
    roll = blank_mask()
    ImageDraw.Draw(roll).rounded_rectangle([540, 350, 1010, 420], 35, fill=255)
    put(img, rot(roll, -8, c), (30, 80, 160, 255), 8)
    return img


def cone():
    img = canvas()
    f = centre_face(img, fw=700, bottom=1010)
    cx, base = f.cx + 40, f.top + 20
    m = blank_mask()
    d = ImageDraw.Draw(m)
    d.polygon(
        [
            (cx - 150, base),
            (cx - 30, base - 400),
            (cx + 30, base - 400),
            (cx + 150, base),
        ],
        fill=255,
    )
    d.rounded_rectangle([cx - 210, base - 30, cx + 210, base + 40], 20, fill=255)
    m = rot(sharp(m, 6), -12, (cx, base))
    put(img, m, ORANGE, 16)
    stripes = blank_mask()
    sd = ImageDraw.Draw(stripes)
    sd.polygon(
        [
            (cx - 105, base - 130),
            (cx - 70, base - 250),
            (cx + 70, base - 250),
            (cx + 105, base - 130),
        ],
        fill=255,
    )
    paint(img, rot(stripes, -12, (cx, base)), WHITE)
    return img


# --- team life ----------------------------------------------------------------


def bubble(img, box, tail):
    m = blank_mask()
    d = ImageDraw.Draw(m)
    d.rounded_rectangle(box, 90, fill=255)
    d.polygon(tail, fill=255)
    outlined(img, m, WHITE)


def clock(img, c, r):
    outlined(img, disc(c, r), WHITE, w=14)
    d = ImageDraw.Draw(img)
    d.line([c, (c[0], c[1] - r * 0.7)], fill=INK, width=18)
    d.line([c, (c[0] - r * 0.5, c[1])], fill=INK, width=18)
    d.ellipse([c[0] - 16, c[1] - 16, c[0] + 16, c[1] + 16], fill=RED)


def standup():
    img = canvas()
    left_face(img, fw=620)
    bubble(img, (640, 140, 1000, 380), [(690, 340), (780, 370), (640, 460)])
    d = ImageDraw.Draw(img)
    for x in (735, 820, 905):
        d.ellipse([x - 28, 232, x + 28, 288], fill=INK)
    clock(img, (850, 720), 140)
    return img


def coffee_break():
    img = canvas()
    left_face(img, fw=600)
    m = blank_mask()
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([620, 560, 900, 960], 50, fill=255)
    d.ellipse([840, 640, 1000, 840], fill=255)
    put(img, grow(m, 10), GREY, 16)
    paint(img, m, WHITE)
    d = ImageDraw.Draw(img)
    d.ellipse([890, 690, 950, 790], fill=(0, 0, 0, 0))
    d.rounded_rectangle([620, 700, 900, 780], 0, fill=BLUE)
    d.ellipse([640, 570, 880, 620], fill=(110, 65, 35, 255))
    for x in (690, 760, 830):
        d.line(
            [(x, 520), (x + 25, 470), (x - 5, 420), (x + 20, 370)],
            fill=(180, 186, 198, 255),
            width=18,
            joint="curve",
        )
    return img


def ooo():
    img = canvas()
    trunk = blank_mask()
    ImageDraw.Draw(trunk).line(
        [(860, 1000), (880, 700), (840, 380)], fill=255, width=60, joint="curve"
    )
    put(img, sharp(trunk, 6), (150, 100, 55, 255), 0)
    leaves = blank_mask()
    crown = (840, 380)
    for a in (15, -25, 70, 115, 160, 205):
        leaf = blank_mask()
        ImageDraw.Draw(leaf).ellipse([crown[0] + 10, crown[1] - 45, crown[0] + 270, crown[1] + 45], fill=255)
        leaves.paste(255, mask=rot(leaf, a, crown))
    put(img, leaves, (60, 170, 80, 255), 0)
    put(img, disc((140, 160), 90), (255, 200, 40, 255), 0)
    f = left_face(img, fw=640, bottom=1004)
    sunglasses(img, f)
    return img


def wfh():
    img = canvas()
    roof = blank_mask()
    rd = ImageDraw.Draw(roof)
    rd.polygon(
        [(20, 470), (512, 60), (1004, 470), (920, 470), (512, 160), (104, 470)],
        fill=255,
    )
    rd.rectangle([760, 140, 840, 300], fill=255)
    put(img, roof, (190, 70, 60, 255), 0)
    left_face(img, fw=600, bottom=1004)
    lap = blank_mask()
    ld = ImageDraw.Draw(lap)
    ld.rounded_rectangle([600, 660, 980, 900], 24, fill=255)
    ld.polygon([(570, 900), (1010, 900), (985, 960), (595, 960)], fill=255)
    put(img, lap, (190, 196, 206, 255), 16)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([625, 685, 955, 880], 14, fill=(60, 140, 220, 255))
    d.polygon(
        [(690, 840), (760, 760), (820, 820), (860, 780), (900, 840)],
        fill=(120, 200, 120, 255),
    )
    d.ellipse([860, 710, 910, 760], fill=(255, 220, 90, 255))
    return img


def confetti(d, pts):
    cols = [
        (230, 60, 90, 255),
        (52, 120, 210, 255),
        (46, 160, 90, 255),
        (240, 180, 40, 255),
        (150, 80, 220, 255),
    ]
    for i, (x, y) in enumerate(pts):
        c = cols[i % len(cols)]
        if i % 2:
            d.ellipse([x - 18, y - 18, x + 18, y + 18], fill=c)
        else:
            d.line([(x - 22, y - 12), (x + 22, y + 12)], fill=c, width=16)


def birthday():
    img = canvas()
    f = centre_face(img, fw=640, bottom=1000)
    base = (f.fx + 470 * f.k, f.top + 40)
    hat = blank_mask()
    ImageDraw.Draw(hat).polygon(
        [(base[0] - 130, base[1]), (base[0], base[1] - 330), (base[0] + 130, base[1])],
        fill=255,
    )
    hat = rot(hat, -15, base)
    put(img, hat, (60, 140, 230, 255), 14)
    st = blank_mask()
    sd = ImageDraw.Draw(st)
    for y in (-90, -200):
        sd.line(
            [(base[0] - 200, base[1] + y + 40), (base[0] + 200, base[1] + y - 40)],
            fill=255,
            width=34,
        )
    paint(
        img,
        Image.fromarray(
            __import__("numpy").minimum(
                __import__("numpy").asarray(st), __import__("numpy").asarray(hat)
            )
        ),
        (255, 120, 170, 255),
    )
    tip = (
        base[0] + 330 * math.sin(math.radians(15)),
        base[1] - 330 * math.cos(math.radians(15)),
    )
    put(img, disc(tip, 45), (255, 200, 40, 255), 10)
    cake = blank_mask()
    ImageDraw.Draw(cake).rounded_rectangle([740, 770, 1010, 990], 30, fill=255)
    put(img, cake, (250, 225, 190, 255), 16)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([740, 770, 1010, 830], 30, fill=(255, 140, 180, 255))
    for x in (790, 850, 910, 960):
        d.ellipse([x - 22, 815, x + 22, 860], fill=(255, 140, 180, 255))
    d.rounded_rectangle([862, 680, 888, 770], 8, fill=(60, 140, 230, 255))
    put(img, flame((875, 680), 46, 110), (250, 150, 40, 255), 6)
    confetti(
        ImageDraw.Draw(img), [(80, 140), (160, 300), (920, 200), (980, 420), (60, 520)]
    )
    return img


def friday():
    img = canvas()
    f = left_face(img, fw=640, bottom=1004)
    sunglasses(img, f)
    pop = blank_mask()
    ImageDraw.Draw(pop).polygon([(990, 960), (760, 700), (860, 620)], fill=255)
    put(img, sharp(pop, 4), (150, 80, 220, 255), 14)
    st = blank_mask()
    sd = ImageDraw.Draw(st)
    for t in (0.35, 0.65):
        sd.line(
            [
                (990 - 230 * t - 50, 960 - 260 * t + 40),
                (990 - 230 * t + 60, 960 - 260 * t - 50),
            ],
            fill=255,
            width=30,
        )
    paint(
        img,
        Image.fromarray(
            __import__("numpy").minimum(
                __import__("numpy").asarray(st), __import__("numpy").asarray(pop)
            )
        ),
        (255, 200, 40, 255),
    )
    confetti(
        ImageDraw.Draw(img),
        [
            (740, 520),
            (820, 430),
            (930, 480),
            (700, 380),
            (880, 330),
            (980, 560),
            (640, 520),
            (780, 280),
        ],
    )
    return img


def fit(img, margin=14):
    box = img.getchannel("A").getbbox()
    w, h = box[2] - box[0], box[3] - box[1]
    if box[0] >= margin and box[1] >= margin and box[2] <= S - margin and box[3] <= S - margin:
        return img
    sc = min(1, (S - 2 * margin) / max(w, h))
    art = img.crop(box).resize((round(w * sc), round(h * sc)), Image.LANCZOS)
    out = canvas()
    out.alpha_composite(art, ((S - art.width) // 2, S - margin - art.height))
    return out


GROUPS = {
    "insurance": {
        "quote": quote,
        "bound": bound,
        "declined": declined,
        "renewal": renewal,
        "claim": claim,
        "coi": coi,
        "underwriting": underwriting,
        "loss-run": loss_run,
        "submission": submission,
    },
    "eng": {
        "lgtm": lgtm,
        "ship-it": ship_it,
        "merged": merged,
        "ci-green": ci_green,
        "ci-red": ci_red,
        "on-call": on_call,
        "bug": bug,
        "hotfix": hotfix,
        "rollback": rollback,
        "prod-fire": prod_fire,
    },
    "built": {
        "hardhat": hardhat,
        "crane": crane,
        "excavator": excavator,
        "blueprint": blueprint,
        "cone": cone,
    },
    "team": {
        "standup": standup,
        "coffee-break": coffee_break,
        "ooo": ooo,
        "wfh": wfh,
        "birthday": birthday,
        "friday": friday,
    },
}

if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(exist_ok=True)
    group = GROUPS[sys.argv[2]]
    for name in sys.argv[3:] or group:
        img = fit(group[name]())
        img.save(out / f"{name}-1024.png")
        save(img, out / f"{name}.png")
