"""meow-chad: the meow as the confident 'chad' of the meme, drawn as original takes (no real person's likeness)."""

import math
import sys
from pathlib import Path

from PIL import ImageChops, ImageDraw

from meowlib import blank_mask, paint, put, save
from scenes import (
    INK,
    WHITE,
    Face,
    canvas,
    centre_face,
    fit,
    grow,
    left_face,
    sharp,
    sunglasses,
    text_mask,
)

YELLOW = (250, 192, 32, 255)
SHADOW = (232, 160, 30, 255)
GOLD = (255, 214, 70, 255)


def jaw():
    """A square, oversized jaw with a cleft chin under the shades."""
    img = canvas()
    f = Face(700, (1024 - 700) // 2, 860)
    m = blank_mask()
    ImageDraw.Draw(m).rounded_rectangle([f.fx + 80, f.fy + 420, f.fx + 620, 1010], 110, fill=255)
    f.draw(img)
    # Fill the jaw only outside the face, so it closes the face's gap and reads as one head.
    outside = ImageChops.subtract(sharp(m, 6), img.getchannel("A").point(lambda v: 255 if v > 200 else 0))
    paint(img, outside, YELLOW)
    d = ImageDraw.Draw(img)
    cx = f.cx
    d.arc([cx - 70, 900, cx - 4, 970], 200, 340, fill=SHADOW, width=16)
    d.arc([cx + 4, 900, cx + 70, 970], 200, 340, fill=SHADOW, width=16)
    d.line([(cx, 930), (cx, 975)], fill=SHADOW, width=14)
    sunglasses(img, f)
    return img


def arm(img, x0, y0, s=1.0):
    """A flexed arm: upper arm out to the side, forearm up, a bulging bicep and a fist."""
    m = blank_mask()
    d = ImageDraw.Draw(m)
    d.line([(x0, y0), (x0 + 230 * s, y0 - 10 * s)], fill=255, width=int(120 * s))
    d.ellipse([x0 + 30 * s, y0 - 130 * s, x0 + 230 * s, y0 + 40 * s], fill=255)
    d.line([(x0 + 230 * s, y0 - 10 * s), (x0 + 250 * s, y0 - 260 * s)], fill=255, width=int(110 * s))
    d.ellipse([x0 + 175 * s, y0 - 360 * s, x0 + 325 * s, y0 - 220 * s], fill=255)
    d.ellipse([x0 + 170 * s, y0 - 70 * s, x0 + 290 * s, y0 + 50 * s], fill=255)
    put(img, sharp(m, 10), YELLOW, 16)
    d = ImageDraw.Draw(img)
    d.arc([x0 + 70 * s, y0 - 110 * s, x0 + 200 * s, y0 + 10 * s], 200, 330, fill=SHADOW, width=int(18 * s))


def flex():
    img = canvas()
    f = left_face(img, fw=600)
    arm(img, 600, 720)
    sunglasses(img, f)
    return img


def sparkle(c, r):
    x, y = c
    m = blank_mask()
    ImageDraw.Draw(m).polygon(
        [(x, y - r), (x + r * 0.22, y - r * 0.22), (x + r, y), (x + r * 0.22, y + r * 0.22),
         (x, y + r), (x - r * 0.22, y + r * 0.22), (x - r, y), (x - r * 0.22, y - r * 0.22)],
        fill=255,
    )
    return m


def shades():
    """Shades, a gold chain and sparkles: pure confidence."""
    img = canvas()
    f = centre_face(img, fw=760, bottom=900)
    sunglasses(img, f)
    chain = blank_mask()
    d = ImageDraw.Draw(chain)
    d.arc([f.cx - 300, 640, f.cx + 300, 1000], 20, 160, fill=255, width=34)
    put(img, chain, GOLD, 12)
    d = ImageDraw.Draw(img)
    for i in range(9):
        t = 25 + i * 15
        x = f.cx + 300 * math.cos(math.radians(t))
        y = 820 + 180 * math.sin(math.radians(t))
        d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=(200, 150, 20, 255))
    put(img, sparkle((f.cx + 300, 820 + 180 * 0.88), 70), GOLD, 10)
    for c, r in (((110, 150), 85), ((930, 120), 65), ((955, 470), 50)):
        put(img, grow(sparkle(c, r), 8), (150, 156, 170, 255), 0)
        paint(img, sparkle(c, r), WHITE)
    return img


def badge():
    """Shades plus a CHAD banner across the chest."""
    img = canvas()
    f = centre_face(img, fw=760, bottom=830)
    sunglasses(img, f)
    m = blank_mask()
    ImageDraw.Draw(m).rounded_rectangle([90, 780, 934, 1000], 60, fill=255)
    put(img, m, INK, 16)
    paint(img, text_mask("CHAD", 190, (512, 892)), WHITE)
    return img


ALL = {"meow-chad-jaw": jaw, "meow-chad-flex": flex, "meow-chad-shades": shades, "meow-chad-badge": badge}

if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "out-chad"
    out.mkdir(parents=True, exist_ok=True)
    for name in sys.argv[2:] or ALL:
        img = fit(ALL[name]())
        img.save(out / f"{name}-1024.png")
        save(img, out / f"{name}.png")
