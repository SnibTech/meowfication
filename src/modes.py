"""meow-light-mode and meow-dark-mode: a matching pair, each with a round sky badge behind the meow.

Light mode: a blue sky with a blazing sun, and the meow squinting at the glare.
Dark mode: a night sky with a moon and stars, and the meow content.
"""

import math
import sys
from pathlib import Path

from PIL import ImageChops, ImageDraw

from meowlib import blank_mask, paint, put, save
from scenes import INK, WHITE, canvas, disc, fit, grow, left_face

FACE_YELLOW = (250, 190, 32, 255)
RIM = (200, 206, 216, 255)


def sky(img, colour):
    """A round sky badge top right, with a light rim so a dark sky still shows on dark Slack."""
    c, r = (700, 330), 300
    put(img, grow(disc(c, r), 12), RIM, 0)
    paint(img, disc(c, r), colour)
    return c


def eyes(img, f, kind):
    d = ImageDraw.Draw(img)
    r = 70 * f.k
    for (x, y), side in zip(f.eyes, (1, -1)):
        d.ellipse([x - r, y - r, x + r, y + r], fill=FACE_YELLOW)
        w = 46 * f.k
        if kind == "squint":
            d.line([(x - side * w, y - w), (x + side * w, y), (x - side * w, y + w)], fill=INK, width=round(26 * f.k), joint="curve")
        else:
            d.arc([x - w, y - w * 0.6, x + w, y + w * 1.2], 200, 340, fill=INK, width=round(26 * f.k))


def star(c, r):
    x, y = c
    m = blank_mask()
    ImageDraw.Draw(m).polygon(
        [(x + (r if i % 2 == 0 else r * 0.4) * math.cos(math.pi * i / 4 - math.pi / 2),
          y + (r if i % 2 == 0 else r * 0.4) * math.sin(math.pi * i / 4 - math.pi / 2)) for i in range(8)],
        fill=255,
    )
    return m


def light_mode(t=0.0):
    """t in [0, 1) animates it: the rays turn one step and the sweat drips; t=0 is the still."""
    img = canvas()
    c = sky(img, (140, 200, 250, 255))
    rays = blank_mask()
    d = ImageDraw.Draw(rays)
    for i in range(12):
        a = math.tau * (i + t) / 12
        d.line([(c[0] + 150 * math.cos(a), c[1] + 150 * math.sin(a)), (c[0] + 255 * math.cos(a), c[1] + 255 * math.sin(a))], fill=255, width=34)
    paint(img, rays, (255, 236, 150, 255))
    put(img, disc(c, 125), (255, 214, 60, 255), 14)
    f = left_face(img, fw=640)
    eyes(img, f, "squint")
    # Sweat drop from the glare.
    x, y = f.fx + 690 * f.k, f.fy + 170 * f.k + 80 * t
    drop = blank_mask()
    dd = ImageDraw.Draw(drop)
    dd.ellipse([x - 30, y, x + 30, y + 60], fill=255)
    dd.polygon([(x - 28, y + 24), (x, y - 50), (x + 28, y + 24)], fill=255)
    put(img, drop, (110, 180, 240, 255), 8)
    return img


def dark_mode(t=None):
    """With t in [0, 1) the stars twinkle in turn; None is the still."""
    img = canvas()
    c = sky(img, (34, 42, 84, 255))
    moon = disc((c[0] + 20, c[1] - 30), 140)
    cutter = disc((c[0] + 85, c[1] - 85), 125)
    paint(img, ImageChops.subtract(moon, cutter), (250, 226, 140, 255))
    for i, (p, r) in enumerate((((560, 160), 34), ((880, 470), 30), ((560, 430), 22), ((900, 220), 20))):
        if t is not None:
            r *= 1 + 0.6 * math.sin(math.pi * ((t + i / 4) % 1)) ** 4
        paint(img, star(p, r), WHITE)
    f = left_face(img, fw=640)
    eyes(img, f, "content")
    return img


ALL = {"meow-light-mode": light_mode, "meow-dark-mode": dark_mode}

if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "out-modes"
    out.mkdir(parents=True, exist_ok=True)
    for name in sys.argv[2:] or ALL:
        img = fit(ALL[name]())
        img.save(out / f"{name}-1024.png")
        save(img, out / f"{name}.png")
