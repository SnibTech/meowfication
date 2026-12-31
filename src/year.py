"""meow-2027: the meow in novelty New Year glasses, 20 on one lens and 27 on the other; animated, it bops while the lenses flash."""

import math
import random
import sys
from pathlib import Path

from PIL import ImageChops, ImageDraw

from meowlib import blank_mask, paint, put, save
from new_year import CONFETTI, GOLD, GOLD_EDGE, PINK, YEAR
from scenes import WHITE, Face, canvas, fit, grow, rot, text_mask

LENS = (44, 40, 72, 255)


def rounded(box, r):
    m = blank_mask()
    ImageDraw.Draw(m).rounded_rectangle(box, r, fill=255)
    return m


def falling(img, t):
    """Confetti raining behind the head; every piece falls a whole number of times a loop."""
    rng = random.Random(27)
    for i in range(22):
        x, y = rng.uniform(30, 994), -40 + 1104 * ((rng.random() + t) % 1)
        a = rng.uniform(0, 360) + 360 * t * rng.choice((-1, 1))
        paint(img, rot(rounded([x - 26, y - 15, x + 26, y + 15], 6), a, (x, y)), CONFETTI[i % len(CONFETTI)])


def year(t=None):
    """t in [0, 1) bops twice, swaps the digit colours and sweeps a shine across; None is the still."""
    img = canvas()
    beat = 0 if t is None else abs(math.sin(math.tau * t))
    if t is not None:
        falling(img, t)
    f = Face(940, 42, 1004) if t is None else Face(840, 92, round(1004 - 44 * beat))
    f.draw(img)
    y = f.eyes[0][1]
    frame, lenses = blank_mask(), []
    d = ImageDraw.Draw(frame)
    d.line([(f.fx + 40 * f.k, y - 45), (f.fx + 770 * f.k, y - 45)], fill=255, width=40)
    for x, _ in f.eyes:
        lens = rounded([x - 130.5 * f.k, y - 105.5 * f.k, x + 130.5 * f.k, y + 105.5 * f.k], round(54 * f.k))
        frame.paste(255, mask=grow(lens, 22))
        lenses.append(lens)
    put(img, frame, GOLD, 10)
    for i, (lens, digits, (x, _)) in enumerate(zip(lenses, (YEAR[:2], YEAR[2:]), f.eyes)):
        flash = t is not None and int(4 * t) % 2 == i
        paint(img, grow(lens, 5), GOLD_EDGE)
        paint(img, lens, LENS)
        paint(img, text_mask(digits, round(166 * f.k * (1 + 0.1 * beat)), (x, y)), PINK if flash else GOLD)
        if t is not None:
            sx = f.fx - 200 + 1300 * t
            shine = blank_mask()
            ImageDraw.Draw(shine).polygon([(sx, y + 140), (sx + 40, y + 140), (sx + 130, y - 140), (sx + 90, y - 140)], fill=255)
            paint(img, ImageChops.multiply(shine, lens), WHITE)
    if t is not None:
        return img
    for i, (x, cy, a) in enumerate(((330, 110, 25), (450, 50, 70), (560, 120, -20), (680, 45, 40), (780, 125, -50), (215, 45, -30))):
        paint(img, rot(rounded([x - 30, cy - 17, x + 30, cy + 17], 6), a, (x, cy)), CONFETTI[i % len(CONFETTI)])
    return img


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "out-year"
    out.mkdir(parents=True, exist_ok=True)
    img = fit(year())
    img.save(out / f"meow-{YEAR}-1024.png")
    save(img, out / f"meow-{YEAR}.png")
