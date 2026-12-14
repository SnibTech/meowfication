"""Tool meows on the recoloured blob: docker, kubernetes, react, fastapi, terraform, github, linear, sentry, slack."""

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

import kalyan as k
from kalyan import grow
from tech import EY, MX, WHITE, Q, R, dot_eyes, head, mask, put, smile


def blob(c0, c1, c2, c3, rim=None):
    img = head(c0, c1, c2, c3)
    if rim:
        a = img.getchannel("A").point(lambda v: 255 if v > 127 else 0)
        under = Image.new("RGBA", (Q, Q), rim)
        under.putalpha(grow(a, 12))
        under.alpha_composite(img)
        img = under
    dot_eyes(img)
    smile(img)
    return img


def round_badge(img, fill, r=190, c=None):
    c = c or (R - 40, EY + 400)
    m = mask()
    ImageDraw.Draw(m).ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=255)
    put(img, m, fill)
    return c


def square_badge(img, fill, r=180, c=None):
    c = c or (R - 40, EY + 400)
    m = mask()
    ImageDraw.Draw(m).rounded_rectangle(
        [c[0] - r, c[1] - r, c[0] + r, c[1] + r], 70, fill=255
    )
    put(img, m, fill)
    return c


def docker():
    blue = (36, 150, 237, 255)
    img = blob((10, 50, 110), (25, 110, 200), (36, 150, 237), (160, 215, 250))
    a = img.getchannel("A")
    top = next(y for y in range(Q) if a.getpixel((MX, y)) > 127)
    s, g = 125, 18
    boxes = []
    for i, (start, n) in enumerate([(-1.5, 3), (-1.0, 2), (-0.5, 1)]):
        y1 = top + 90 - i * (s + g)
        for j in range(n):
            x0 = MX + (start + j) * (s + g) + g / 2
            boxes.append((x0, y1 - s, x0 + s, y1))
    m = mask()
    d = ImageDraw.Draw(m)
    for b in boxes:
        d.rounded_rectangle(b, 16, fill=255)
    put(img, grow(m, 10), (20, 80, 160, 255))
    d = ImageDraw.Draw(img)
    for b in boxes:
        d.rounded_rectangle(b, 16, fill=blue)
        for t in (0.3, 0.5, 0.7):
            x = b[0] + s * t
            d.line([(x, b[1] + 28), (x, b[3] - 28)], fill=WHITE, width=12)
    return img


def kubernetes():
    blue = (50, 108, 229, 255)
    img = blob((10, 40, 110), (35, 80, 180), (50, 108, 229), (160, 190, 250))
    c, r = (R - 40, EY + 400), 200
    hept = [
        (
            c[0] + r * math.cos(-math.pi / 2 + i * 2 * math.pi / 7),
            c[1] + r * math.sin(-math.pi / 2 + i * 2 * math.pi / 7),
        )
        for i in range(7)
    ]
    m = mask()
    ImageDraw.Draw(m).polygon(hept, fill=255)
    put(img, grow(m, 18), WHITE)
    d = ImageDraw.Draw(img)
    d.polygon(hept, fill=blue)
    w = r * 0.55
    d.ellipse([c[0] - w, c[1] - w, c[0] + w, c[1] + w], outline=WHITE, width=24)
    for i in range(7):
        t = -math.pi / 2 + i * 2 * math.pi / 7
        d.line(
            [c, (c[0] + r * 0.78 * math.cos(t), c[1] + r * 0.78 * math.sin(t))],
            fill=WHITE,
            width=20,
        )
    d.ellipse([c[0] - 34, c[1] - 34, c[0] + 34, c[1] + 34], fill=WHITE)
    return img


def react():
    cyan = (97, 218, 251, 255)
    img = blob((20, 90, 120), (50, 170, 210), (97, 218, 251), (210, 245, 255))
    c = round_badge(img, (32, 35, 42, 255), 205)
    lay = Image.new("RGBA", (Q, Q), (0, 0, 0, 0))
    for a in (0, 60, 120):
        e = Image.new("RGBA", (Q, Q), (0, 0, 0, 0))
        ImageDraw.Draw(e).ellipse(
            [c[0] - 165, c[1] - 62, c[0] + 165, c[1] + 62], outline=cyan, width=18
        )
        lay.alpha_composite(e.rotate(a, center=c, resample=Image.BICUBIC))
    img.alpha_composite(lay)
    ImageDraw.Draw(img).ellipse([c[0] - 34, c[1] - 34, c[0] + 34, c[1] + 34], fill=cyan)
    return img


def fastapi():
    teal = (5, 153, 139, 255)
    img = blob(
        (0, 60, 55),
        (0, 120, 110),
        (5, 153, 139),
        (130, 225, 215),
        rim=(200, 240, 235, 255),
    )
    c = round_badge(img, WHITE, 190)
    x, y = c
    ImageDraw.Draw(img).polygon(
        [
            (x + 20, y - 150),
            (x - 85, y + 25),
            (x - 5, y + 25),
            (x - 30, y + 150),
            (x + 85, y - 30),
            (x + 5, y - 30),
        ],
        fill=teal,
    )
    return img


def terraform():
    purple = (123, 66, 188, 255)
    img = blob((40, 15, 80), (95, 50, 160), (123, 66, 188), (205, 175, 240))
    c = square_badge(img, WHITE, 185)
    x, y = c
    d = ImageDraw.Draw(img)
    w, h = 70, 110
    for bx, by in ((-95, -110), (-10, -60), (-10, 70), (75, -10)):
        d.polygon(
            [
                (x + bx, y + by),
                (x + bx + w, y + by + 40),
                (x + bx + w, y + by + 40 + h),
                (x + bx, y + by + h),
            ],
            fill=purple,
        )
    return img


def github():
    dark = (36, 41, 47, 255)
    img = blob(
        (20, 24, 30),
        (55, 62, 72),
        (84, 92, 104),
        (150, 158, 170),
        rim=(205, 210, 220, 255),
    )
    c = round_badge(img, WHITE, 190)
    x, y = c
    d = ImageDraw.Draw(img)
    a, b, t = (x - 60, y - 90), (x - 60, y + 95), (x + 70, y + 95)
    d.line([a, b], fill=dark, width=26)
    d.line(
        [(x + 70, y + 60), (x + 70, y - 50), (x + 10, y - 90)],
        fill=dark,
        width=26,
        joint="curve",
    )
    d.polygon([(x - 10, y - 90), (x + 30, y - 125), (x + 30, y - 55)], fill=dark)
    for p in (a, b, t):
        d.ellipse(
            [p[0] - 34, p[1] - 34, p[0] + 34, p[1] + 34],
            fill=WHITE,
            outline=dark,
            width=20,
        )
    return img


def linear():
    indigo = (94, 106, 210, 255)
    img = blob((25, 30, 70), (70, 80, 170), (94, 106, 210), (185, 195, 245))
    c = round_badge(img, WHITE, 190)
    x, y = c
    r = 140
    logo = mask()
    ld = ImageDraw.Draw(logo)
    ld.ellipse([x - r, y - r, x + r, y + r], fill=255)
    gaps = mask()
    gd = ImageDraw.Draw(gaps)
    for off in (0.3, 0.62, 0.9):
        cx, cy = x - off * r / math.sqrt(2), y + off * r / math.sqrt(2)
        gd.line([(cx - 400, cy - 400), (cx + 400, cy + 400)], fill=255, width=20)
    from PIL import ImageChops
    logo = ImageChops.subtract(logo, gaps)
    img.alpha_composite(Image.merge("RGBA", (*Image.new("RGB", (Q, Q), indigo[:3]).split(), logo)))
    return img


def sentry():
    plum = (54, 45, 89, 255)
    img = blob(
        (25, 18, 45),
        (60, 45, 100),
        (88, 70, 140),
        (175, 155, 215),
        rim=(215, 205, 235, 255),
    )
    c = round_badge(img, WHITE, 190)
    x, y = c
    d = ImageDraw.Draw(img)
    apex, left, right = (x, y - 115), (x - 125, y + 100), (x + 125, y + 100)
    d.line([left, apex, right, (x + 30, y + 100)], fill=plum, width=26, joint="curve")
    d.arc([x - 115, y - 30, x + 55, y + 140], 200, 330, fill=plum, width=24)
    return img


def slack():
    img = blob(
        (50, 12, 52),
        (95, 30, 98),
        (125, 48, 128),
        (200, 140, 200),
        rim=(225, 205, 225, 255),
    )
    c = square_badge(img, WHITE, 185)
    x, y = c
    d = ImageDraw.Draw(img)
    blue, green, yellow, red = (
        (54, 197, 240, 255),
        (46, 182, 125, 255),
        (236, 178, 46, 255),
        (224, 30, 90, 255),
    )
    w, L, o = 46, 150, 42
    d.rounded_rectangle(
        [x - o - w / 2, y - 20 - L / 2 - 40, x - o + w / 2, y - 20 + L / 2 - 40 + 40],
        23,
        fill=blue,
    )
    d.rounded_rectangle(
        [x - 20 - L / 2 + 40 - 40, y - o - w / 2, x - 20 + L / 2 + 40, y - o + w / 2],
        23,
        fill=green,
    )
    d.rounded_rectangle(
        [x + o - w / 2, y - L / 2 + 40, x + o + w / 2, y + L / 2 + 40], 23, fill=yellow
    )
    d.rounded_rectangle(
        [x - L / 2 - 40, y + o - w / 2, x + L / 2 - 40, y + o + w / 2], 23, fill=red
    )
    return img


ALL = {
    "docker": docker,
    "kubernetes": kubernetes,
    "react": react,
    "fastapi": fastapi,
    "terraform": terraform,
    "github": github,
    "linear": linear,
    "sentry": sentry,
    "slack": slack,
}

if __name__ == "__main__":
    k.OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else k.HERE / "out-stack"
    k.OUT.mkdir(parents=True, exist_ok=True)
    for name in sys.argv[2:] or ALL:
        k.save(ALL[name](), name)
