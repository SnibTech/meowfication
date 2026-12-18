"""meow-anxious: wide eyes with tiny pupils, worried brows, paws at the mouth, sweat, and a scribble of worry overhead."""

import math
import sys
from pathlib import Path

from PIL import ImageDraw

from meowlib import blank_mask, put, save
from scenes import INK, WHITE, Face, canvas, fit, grow, rot

FACE_YELLOW = (250, 190, 32, 255)
SCRIBBLE = (70, 74, 92, 255)


def anxious(t=0.0):
    """t in [0, 1) animates it: the meow trembles, the pupils dart, the scribble churns and the sweat drips; t=0 is the still."""
    img = canvas()
    f = Face(700, (1024 - 700) // 2, 1004)

    # The scribble of worry above the head: loops along a drifting line.
    m = blank_mask()
    pts = []
    for i in range(220):
        u = i / 219
        cx = 300 + 420 * u
        cy = 290 + 30 * math.sin(math.tau * u)
        a = math.tau * (7 * u + t)
        pts.append((cx + 75 * math.cos(a), cy + 70 * math.sin(a * 1.3)))
    ImageDraw.Draw(m).line(pts, fill=255, width=20, joint="curve")
    put(img, grow(m, 10), WHITE, 0)
    put(img, m, SCRIBBLE, 0)

    f.draw(img)
    d = ImageDraw.Draw(img)
    # Wide white eyes with tiny pupils glancing sideways, and brows tilted up in the middle.
    for (x, y), side in zip(f.eyes, (-1, 1)):
        r = 78 * f.k
        d.ellipse([x - r - 6, y - r * 1.15 - 6, x + r + 6, y + r * 1.15 + 6], fill=INK)
        d.ellipse([x - r + 8, y - r * 1.15 + 8, x + r - 8, y + r * 1.15 - 8], fill=WHITE)
        p = 20 * f.k
        px = x + (-22 if (2 * t) % 1 < 0.5 else 22) * f.k
        d.ellipse([px - p, y - p, px + p, y + p], fill=INK)
        bx, by = x, y - 125 * f.k
        d.line([(bx - side * 70 * f.k, by - 25 * f.k), (bx + side * 70 * f.k, by + 15 * f.k)], fill=INK, width=round(24 * f.k))

    # Paws up at the mouth, nibbling.
    for side in (-1, 1):
        cx, cy = 512 + side * 78, 905
        m = blank_mask()
        ImageDraw.Draw(m).ellipse([cx - 80, cy - 115, cx + 80, cy + 115], fill=255)
        put(img, rot(m, -side * 12, (cx, cy)), (255, 212, 84, 255), 16)

    # Sweat drops off both sides of the head.
    slide = 70 * ((2 * t) % 1)
    for x, y, s in ((f.fx + 740 * f.k, f.fy + 140 * f.k + slide, 1.0), (f.fx + 120 * f.k, f.fy + 190 * f.k + slide, 0.8)):
        drop = blank_mask()
        dd = ImageDraw.Draw(drop)
        dd.ellipse([x - 32 * s, y, x + 32 * s, y + 64 * s], fill=255)
        dd.polygon([(x - 30 * s, y + 26 * s), (x, y - 55 * s), (x + 30 * s, y + 26 * s)], fill=255)
        put(img, drop, (110, 180, 240, 255), 10)
    dx = round(-18 * (1 - math.cos(math.tau * 6 * t)) / 2)
    if dx:
        shaken = canvas()
        shaken.paste(img, (dx, 0))
        return shaken
    return img


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "out-anxious"
    out.mkdir(parents=True, exist_ok=True)
    img = fit(anxious())
    img.save(out / "meow-anxious-1024.png")
    save(img, out / "meow-anxious.png")
