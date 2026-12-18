"""meow-pizza: the meow holding a slice of pepperoni pizza; animated, it eats the slice bite by bite."""

import functools
import math
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

from meowlib import S, blank_mask, paint, put, save
from scenes import Face, canvas, disc, rot

CHEESE = (255, 226, 136, 255)
CRUST = (206, 136, 58, 255)
PEPPERONI = (200, 56, 44, 255)
PAW = (255, 212, 84, 255)
TIP, TOP, BOTTOM = (470, 735), (960, 430), (1005, 830)
MID_CRUST = ((TOP[0] + BOTTOM[0]) / 2, (TOP[1] + BOTTOM[1]) / 2)


def along(u):
    return TIP[0] + (MID_CRUST[0] - TIP[0]) * u, TIP[1] + (MID_CRUST[1] - TIP[1]) * u


def slice_mask(bites):
    """The slice, with each bite a scalloped cut taken from the tip end."""
    m = blank_mask()
    ImageDraw.Draw(m).polygon([TIP, TOP, BOTTOM], fill=255)
    ax, ay = MID_CRUST[0] - TIP[0], MID_CRUST[1] - TIP[1]
    n = math.hypot(ax, ay)
    px, py = -ay / n, ax / n
    for k in range(bites):
        x, y = along(0.2 + 0.2 * k)
        for s in (-1.3, 0, 1.3):
            m = ImageChops.subtract(m, disc((x + s * 70 * px, y + s * 70 * py), 80))
    return m


def pizza(t=None):
    """t in [0, 1) eats it: three bites, then a fresh slice; None is the still."""
    img = canvas()
    bites = 0 if t is None else min(3, int(t * 4))
    chew = 0 if t is None else 16 * abs(math.sin(math.tau * 2 * t))
    f = Face(760, 10, round(1004 - chew))
    f.draw(img)
    m = slice_mask(bites)
    crust = blank_mask()
    cd = ImageDraw.Draw(crust)
    cd.line([TOP, BOTTOM], fill=255, width=96)
    for c in (TOP, BOTTOM):
        cd.ellipse([c[0] - 48, c[1] - 48, c[0] + 48, c[1] + 48], fill=255)
    whole = ImageChops.lighter(crust, m)
    put(img, whole, CRUST, 16)
    top = ImageChops.subtract(m, crust)
    paint(img, top, CHEESE)
    for u, side, r in ((0.3, 0.4, 44), (0.5, -0.9, 48), (0.62, 1.0, 50), (0.78, -0.1, 46)):
        x, y = along(u)
        c = (x + side * 90 * 0.31, y + side * 90 * 0.95)
        paint(img, ImageChops.multiply(disc(c, r), top), PEPPERONI)
    if t is not None and bites:
        # Crumbs falling from the last bite.
        u = (t * 4) % 1
        for i, (x, dy) in enumerate(((520, 0), (575, 45), (470, 80))):
            put(img, disc((x, 820 + dy + 150 * u), 15 - 3 * i), CRUST, 6)
    paw = blank_mask()
    ImageDraw.Draw(paw).ellipse([760, 760, 900, 960], fill=255)
    put(img, rot(paw, 20, (830, 860)), PAW, 16)
    return img


@functools.cache
def box():
    """One square crop around the art for every frame, so the meow fills the emoji without jitter."""
    x0, y0, x1, y1 = pizza().getchannel("A").getbbox()
    side = max(x1 - x0, y1 - y0) + 40
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return round(cx - side / 2), round(cy - side / 2), round(cx + side / 2), round(cy + side / 2)


def framed(t=None):
    return pizza(t).crop(box()).resize((S, S), Image.LANCZOS)


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "out-pizza"
    out.mkdir(parents=True, exist_ok=True)
    img = framed()
    img.save(out / "meow-pizza-1024.png")
    save(img, out / "meow-pizza.png")
