"""meow-car (the meow cruising in a red convertible) and meow-driving (the meow at the wheel, seen from the front)."""

import math

from PIL import Image, ImageChops, ImageDraw

from meowlib import blank_mask, paint, put
from scenes import INK, WHITE, Face, canvas, disc, grow

RED = (226, 54, 50, 255)
DARK_RED = (172, 34, 38, 255)
RIM = (170, 176, 188, 255)
TYRE = (52, 54, 64, 255)
HUB = (206, 212, 222, 255)
GLASS = (176, 218, 246, 255)
LAMP = (255, 226, 110, 255)
PAW = (255, 212, 84, 255)
SKY = (142, 204, 250, 255)
GRASS = (112, 190, 98, 255)
LEAF = (48, 136, 74, 255)
TRUNK = (128, 84, 50, 255)
DASH = (74, 80, 98, 255)


def shape(kind, *args, **kw):
    m = blank_mask()
    getattr(ImageDraw.Draw(m), kind)(*args, fill=255, **kw)
    return m


def wheel(img, c, turn):
    paint(img, disc(c, 112), RIM)
    paint(img, disc(c, 102), TYRE)
    paint(img, disc(c, 60), HUB)
    d = ImageDraw.Draw(img)
    for i in range(5):
        a = math.tau * (i / 5 + turn)
        d.line([c, (c[0] + 52 * math.cos(a), c[1] + 52 * math.sin(a))], fill=TYRE, width=16)
    d.ellipse([c[0] - 16, c[1] - 16, c[0] + 16, c[1] + 16], fill=TYRE)


def car(t):
    """t in [0, 1): the wheels spin, the road and wind rush past, and the car bounces."""
    img = canvas()
    bob = round(9 * math.sin(math.tau * 2 * t))
    # Exhaust puffs drift back and fade out by shrinking.
    for i in range(3):
        p = (t + i / 3) % 1
        paint(img, disc((130 - 90 * p, 800 - 70 * p), 14 + 34 * math.sin(math.pi * p)), RIM)
    # Wind lines behind the head.
    for i, (y, w) in enumerate(((330, 130), (430, 180), (530, 120))):
        p = (t + i * 0.37) % 1
        x = 300 - 300 * p
        paint(img, shape("rounded_rectangle", [x - w / 2, y - 10, x + w / 2, y + 10], 10), RIM)

    f = Face(500, 270, 730 + bob)
    f.draw(img)
    # Windscreen, then the body over the meow's chin.
    y = bob
    put(img, shape("polygon", [(800, 650 + y), (722, 440 + y), (752, 430 + y), (850, 650 + y)]), GLASS, 12)
    body = shape("rounded_rectangle", [140, 630 + y, 990, 850 + y], 80)
    body = ImageChops.lighter(body, shape("rounded_rectangle", [140, 590 + y, 330, 760 + y], 50))
    put(img, body, RED, 14)
    paint(img, ImageChops.multiply(body, shape("rectangle", [0, 775 + y, 1024, 1024])), DARK_RED)
    d = ImageDraw.Draw(img)
    d.line([(420, 650 + y), (420, 770 + y), (680, 770 + y), (680, 650 + y)], fill=DARK_RED, width=12)
    d.rounded_rectangle([440, 690 + y, 510, 708 + y], 9, fill=WHITE)
    d.ellipse([905, 665 + y, 975, 735 + y], fill=LAMP)
    d.rounded_rectangle([150, 670 + y, 185, 730 + y], 14, fill=LAMP)
    paw = shape("ellipse", [690, 570 + y, 790, 680 + y])
    put(img, paw, PAW, 12)
    for x in (320, 800):
        wheel(img, (x, 855), 2 / 5 * t)
    for i in range(-1, 5):
        x = 260 * (i + 1 - t)
        paint(img, shape("rounded_rectangle", [x, 984, x + 150, 1006], 10), RIM)
    return img


def tree(img, window, x, ground, s):
    paint(img, ImageChops.multiply(window, shape("rectangle", [x - 14 * s, ground - 90 * s, x + 14 * s, ground])), TRUNK)
    paint(img, ImageChops.multiply(window, disc((x, ground - 160 * s), 90 * s)), LEAF)


def driving(t):
    """t in [0, 1): the meow steers left and right while trees fall away behind it."""
    img = canvas()
    steer = math.sin(math.tau * t)
    window = shape("rounded_rectangle", [30, 110, 994, 860], 130)
    put(img, grow(window, 12), DASH, 0)
    paint(img, window, SKY)
    paint(img, ImageChops.multiply(window, shape("rectangle", [0, 520, 1024, 1024])), GRASS)
    # Far trees first, so near ones overlap them.
    for p in sorted(((2 * t + i / 3) % 1 for i in range(3)), reverse=True):
        s = 1.25 - 1.0 * p
        for side in (-1, 1):
            tree(img, window, 512 + side * (120 + 300 * s) - 40 * steer, 520 + 170 * s, s)

    layer = canvas()
    f = Face(600, 212, 850)
    f.draw(layer)
    d = ImageDraw.Draw(layer)
    # Glints that slide with the turn make the eyes look where it's going.
    for x, y in f.eyes:
        gx = x + 14 * steer
        d.ellipse([gx - 11, y - 25, gx + 11, y - 3], fill=WHITE)
    layer = layer.rotate(-7 * steer, center=(512, 850), resample=Image.BICUBIC)
    img.alpha_composite(layer)

    dash = shape("rounded_rectangle", [18, 810, 1006, 1010], 90)
    put(img, dash, DASH, 12)
    c, r, turn = (512, 830), 172, math.radians(35 * steer)
    ring = ImageChops.subtract(disc(c, r), disc(c, r - 42))
    hub = disc(c, 58)
    wd = ImageDraw.Draw(hub)
    for a in (0, math.pi, math.pi / 2):
        wd.line([c, (c[0] + (r - 20) * math.cos(a + turn), c[1] + (r - 20) * math.sin(a + turn))], fill=255, width=38)
    rim = ImageChops.lighter(ring, hub)
    paint(img, grow(rim, 9), RIM)
    paint(img, rim, INK)
    paint(img, disc(c, 26), RED)
    for a in (math.radians(200), math.radians(-20)):
        put(img, disc((c[0] + (r - 15) * math.cos(a + turn), c[1] + (r - 15) * math.sin(a + turn)), 62), PAW, 12)
    return img
