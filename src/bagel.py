"""meow-bagel-animated: the meow eats a sesame bagel bite by bite."""

import functools
import math

from PIL import Image, ImageChops, ImageDraw

from meowlib import S, blank_mask, paint, put
from scenes import Face, canvas, disc, rot

DOUGH = (176, 108, 40, 255)
GLAZE = (208, 140, 62, 255)
HOLE_EDGE = (140, 84, 30, 255)
SESAME = (252, 242, 214, 255)
POPPY = (64, 52, 52, 255)
PAW = (255, 212, 84, 255)
C, R, HOLE = (850, 600), 255, 55
# Seeds on the ring: (angle in degrees, distance from the centre, tilt, poppy?).
SEEDS = [(a, d, a * 2.3 % 180, i % 3 == 2) for i, (a, d) in enumerate(
    ((15, 170), (50, 130), (85, 185), (120, 135), (160, 180), (200, 128), (235, 182),
     (270, 140), (305, 188), (340, 132), (30, 220), (140, 222), (250, 220), (320, 224), (190, 215), (100, 225), (290, 100)))]


def seed(c, tilt, poppy):
    m = blank_mask()
    w, h = (12, 12) if poppy else (13, 24)
    ImageDraw.Draw(m).ellipse([c[0] - w, c[1] - h, c[0] + w, c[1] + h], fill=255)
    return rot(m, tilt, c)


def bagel_mask(bites):
    """The ring, with each bite a scalloped cut taken from the side by the mouth."""
    m = ImageChops.subtract(disc(C, R), disc(C, HOLE))
    for k in range(bites):
        x = C[0] - R + 45 + 120 * k
        for dy in (-110, 0, 110):
            m = ImageChops.subtract(m, disc((x, C[1] + dy), 90))
    return m


def bagel(t=None):
    """t in [0, 1) eats it: three bites, then a fresh bagel; None is the still."""
    img = canvas()
    bites = 0 if t is None else min(3, int(t * 4))
    chew = 0 if t is None else 16 * abs(math.sin(math.tau * 2 * t))
    Face(760, 10, round(1004 - chew)).draw(img)
    m = bagel_mask(bites)
    put(img, m, DOUGH, 16)
    # A lighter glaze on the upper left, and a darker lip round the hole.
    glaze = ImageChops.multiply(m, ImageChops.subtract(disc((C[0] - 20, C[1] - 25), R - 30), disc(C, HOLE + 30)))
    paint(img, glaze, GLAZE)
    paint(img, ImageChops.multiply(m, ImageChops.subtract(disc(C, HOLE + 16), disc(C, HOLE))), HOLE_EDGE)
    for a, d, tilt, poppy in SEEDS:
        p = (C[0] + d * math.cos(math.radians(a)), C[1] + d * math.sin(math.radians(a)))
        paint(img, ImageChops.multiply(seed(p, tilt, poppy), m), POPPY if poppy else SESAME)
    if t is not None and bites:
        # Crumbs falling from the last bite.
        u = (t * 4) % 1
        for i, (x, dy) in enumerate(((560, 0), (615, 45), (510, 80))):
            put(img, disc((x, 830 + dy + 140 * u), 15 - 3 * i), DOUGH, 6)
    paw = blank_mask()
    ImageDraw.Draw(paw).ellipse([830, 790, 970, 990], fill=255)
    put(img, rot(paw, 15, (900, 890)), PAW, 16)
    return img


@functools.cache
def box():
    """One square crop around the art for every frame, so the meow fills the emoji without jitter."""
    x0, y0, x1, y1 = bagel().getchannel("A").getbbox()
    side = max(x1 - x0, y1 - y0) + 40
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return round(cx - side / 2), round(cy - side / 2), round(cx + side / 2), round(cy + side / 2)


def framed(t=None):
    return bagel(t).crop(box()).resize((S, S), Image.LANCZOS)
