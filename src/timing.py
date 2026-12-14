"""Meeting and punctuality meows."""

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

from meowlib import blank_mask, put, save
from scenes import (
    GREEN,
    GREY,
    INK,
    RED,
    WHITE,
    Face,
    canvas,
    check,
    disc,
    fit,
    left_face,
    outlined,
    sharp,
)

SWEAT = (110, 180, 240, 255)
NAVY = (36, 48, 72, 255)
TILES = [
    (255, 196, 120, 255),
    (150, 210, 160, 255),
    (170, 180, 240, 255),
    (240, 160, 180, 255),
    (130, 200, 230, 255),
    (230, 210, 120, 255),
]


def drop(c, r):
    x, y = c
    m = blank_mask()
    d = ImageDraw.Draw(m)
    d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    d.polygon(
        [(x - r * 0.85, y - r * 0.5), (x, y - r * 2.3), (x + r * 0.85, y - r * 0.5)],
        fill=255,
    )
    return sharp(m, 4)


def sweat(img, f):
    """Sweat drops beside the left of the head."""
    put(img, drop((f.fx - 5, f.top + 210), 36), SWEAT, 12)
    put(img, drop((f.fx - 30, f.top + 90), 22), SWEAT, 12)


def clock(img, c, r, hour, minute, ring=GREY):
    outlined(img, disc(c, r), WHITE, line=ring, w=int(r * 0.12))
    d = ImageDraw.Draw(img)
    for i in range(12):
        a = math.radians(i * 30)
        p = 0.78 if i % 3 else 0.72
        d.line(
            [
                (c[0] + r * p * math.sin(a), c[1] - r * p * math.cos(a)),
                (c[0] + r * 0.86 * math.sin(a), c[1] - r * 0.86 * math.cos(a)),
            ],
            fill=(190, 196, 206, 255),
            width=max(6, int(r * 0.05)),
        )
    for ang, ln, w in (
        ((hour % 12 + minute / 60) * 30, 0.45, 0.11),
        (minute * 6, 0.68, 0.08),
    ):
        a = math.radians(ang)
        d.line(
            [c, (c[0] + r * ln * math.sin(a), c[1] - r * ln * math.cos(a))],
            fill=INK,
            width=int(r * w),
        )
    d.ellipse(
        [c[0] - r * 0.09, c[1] - r * 0.09, c[0] + r * 0.09, c[1] + r * 0.09], fill=RED
    )


def person_tile(img, box, colour):
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(box, 22, fill=NAVY)
    cx, w, h = (x0 + x1) / 2, x1 - x0, y1 - y0
    d.ellipse(
        [cx - w * 0.16, y0 + h * 0.22, cx + w * 0.16, y0 + h * 0.22 + w * 0.32],
        fill=colour,
    )
    d.pieslice(
        [cx - w * 0.32, y0 + h * 0.66, cx + w * 0.32, y0 + h * 1.25],
        180,
        360,
        fill=colour,
    )


def meeting():
    img = canvas()
    x0, y0, x1, y1 = 520, 40, 1004, 470
    frame = blank_mask()
    ImageDraw.Draw(frame).rounded_rectangle([x0, y0, x1, y1], 46, fill=255)
    put(img, frame, (60, 66, 82, 255), 0)
    g, pad = 16, 26
    tw = (x1 - x0 - 2 * pad - g) / 2
    th = (y1 - y0 - 2 * pad - g) / 2
    for i in range(4):
        tx = x0 + pad + (i % 2) * (tw + g)
        ty = y0 + pad + (i // 2) * (th + g)
        person_tile(img, (tx, ty, tx + tw, ty + th), TILES[i])
    ImageDraw.Draw(img).rounded_rectangle(
        [x0 + pad - 6, y0 + pad - 6, x0 + pad + tw + 6, y0 + pad + th + 6],
        26,
        outline=GREEN,
        width=10,
    )
    left_face(img, fw=640, bottom=1004)
    return img


def stuck_in_meeting():
    img = canvas()
    cal = blank_mask()
    x0, y0, x1, y1 = 600, 90, 1004, 990
    ImageDraw.Draw(cal).rounded_rectangle([x0, y0, x1, y1], 44, fill=255)
    outlined(img, cal, WHITE)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x0, y0, x1, y0 + 130], 44, fill=RED)
    d.rectangle([x0, y0 + 80, x1, y0 + 130], fill=RED)
    for x in (x0 + 110, x1 - 110):
        d.rounded_rectangle(
            [x - 18, y0 - 50, x + 18, y0 + 40], 18, fill=(90, 96, 110, 255)
        )
    top, n, g = y0 + 160, 5, 18
    h = (y1 - 30 - top - g * (n - 1)) / n
    for i in range(n):
        y = top + i * (h + g)
        d.rounded_rectangle([x0 + 30, y, x1 - 30, y + h], 20, fill=TILES[i])
        d.rounded_rectangle(
            [
                x0 + 60,
                y + h / 2 - 12,
                x0 + 60 + (x1 - x0) * (0.55 - 0.07 * (i % 3)),
                y + h / 2 + 12,
            ],
            12,
            fill=(255, 255, 255, 200),
        )
    f = Face(580, 100, 1004)
    f.draw(img)
    sweat(img, f)
    return img


def late():
    img = canvas()
    clock(img, (790, 280), 210, 9, 50)
    put(img, disc((945, 110), 70), RED, 14)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([932, 62, 958, 128], 12, fill=WHITE)
    d.ellipse([930, 140, 960, 170], fill=WHITE)
    f = Face(600, 100, 1004)
    f.draw(img)
    sweat(img, f)
    return img


def running_late():
    img = canvas()
    body = canvas()
    f = Face(640, 300, 1000)
    f.draw(body)
    body = body.rotate(-10, center=(f.cx, 1000), resample=Image.BICUBIC)
    lines = blank_mask()
    ld = ImageDraw.Draw(lines)
    for y, x0, x1 in ((620, 40, 260), (730, 90, 280), (840, 20, 250), (950, 110, 280)):
        ld.rounded_rectangle([x0, y - 16, x1, y + 16], 16, fill=255)
    put(img, lines, (190, 196, 206, 255), 0)
    img.alpha_composite(body)
    clock(img, (190, 200), 150, 9, 55)
    put(img, drop((330, 500), 30), SWEAT, 12)
    put(img, drop((260, 450), 20), SWEAT, 12)
    return img


def on_time():
    img = canvas()
    clock(img, (790, 280), 210, 12, 0)
    put(img, disc((930, 470), 90), GREEN, 16)
    check(ImageDraw.Draw(img), (930, 472), 44, width=24)
    left_face(img, fw=640, bottom=1004)
    return img


ITEMS = {
    "meeting": meeting,
    "stuck-in-meeting": stuck_in_meeting,
    "late": late,
    "running-late": running_late,
    "on-time": on_time,
}

if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(exist_ok=True)
    for name in sys.argv[2:] or ITEMS:
        img = fit(ITEMS[name]())
        img.save(out / f"{name}-1024.png")
        save(img, out / f"{name}.png")
