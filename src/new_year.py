"""meow-fireworks (the meow watches rockets burst in a night sky) and meow-new-year (a 3-2-1 countdown to the new year)."""

import math
import random

from PIL import ImageChops, ImageDraw

from meowlib import blank_mask, paint, put
from modes import eyes
from scenes import WHITE, Face, canvas, disc, grow, rot, text_mask

YEAR = "2027"
NIGHT = (26, 30, 70)
RIM = (150, 160, 200, 255)
GOLD = (255, 202, 48, 255)
GOLD_EDGE = (150, 88, 8, 255)
HAT = (146, 82, 214, 255)
PINK = (255, 96, 146, 255)
CONFETTI = (PINK, (72, 176, 255, 255), (84, 206, 120, 255), GOLD, (170, 110, 240, 255))
# Each shell: where it bursts, how far it spreads, its colour, and when it goes up.
SHELLS = (
    ((255, 330), 210, (255, 92, 110), 0.0),
    ((770, 300), 220, (90, 200, 255), 0.36),
    ((510, 215), 180, (255, 214, 84), 0.68),
)
RISE = 0.25


def fade(colour, u):
    """The colour sinking into the night as u goes from 0 to 1."""
    return tuple(round(c + (n - c) * u) for c, n in zip(colour, NIGHT)) + (255,)


def fireworks(t):
    img = canvas()
    sky = blank_mask()
    ImageDraw.Draw(sky).rounded_rectangle([26, 26, 998, 998], 150, fill=255)
    paint(img, grow(sky, 10), RIM)
    paint(img, sky, NIGHT + (255,))
    show = canvas()
    d = ImageDraw.Draw(show)
    for x, y in ((130, 160), (400, 90), (640, 110), (900, 130), (90, 560), (930, 590), (420, 440), (640, 470)):
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(130, 140, 190, 255))
    glint = WHITE
    for (cx, cy), reach, colour, start in SHELLS:
        p = (t - start + RISE) % 1
        if p < RISE:
            y = 900 + (cy - 900) * math.sin(math.pi / 2 * p / RISE)
            d.line([(cx, y), (cx, y + 90)], fill=fade(colour, 0.5), width=14)
            d.ellipse([cx - 14, y - 14, cx + 14, y + 14], fill=WHITE)
            continue
        q = (p - RISE) / (1 - RISE)
        out = 1 - (1 - q) ** 3
        dim = max(0, (q - 0.45) / 0.55)
        if dim >= 0.97:
            continue
        if q < 0.4:
            glint = colour + (255,)
        for ring, n, turn in ((1, 14, 0), (0.55, 8, 0.2)):
            for i in range(n):
                a = math.tau * i / n + turn
                r0, r1 = reach * ring * out * (0.45 + 0.4 * q), reach * ring * out
                drop = 70 * q * q
                tip = (cx + r1 * math.cos(a), cy + r1 * math.sin(a) + drop)
                w = 18 - 9 * q
                d.line([(cx + r0 * math.cos(a), cy + r0 * math.sin(a) + drop), tip], fill=fade(colour if ring == 1 else (255, 255, 255), dim), width=round(w))
                d.ellipse([tip[0] - w, tip[1] - w, tip[0] + w, tip[1] + w], fill=fade(colour, dim))
    show.putalpha(ImageChops.multiply(show.getchannel("A"), sky))
    img.alpha_composite(show)

    layer = canvas()
    f = Face(560, 232, 998)
    f.draw(layer)
    d = ImageDraw.Draw(layer)
    # The eyes catch the colour of the latest burst.
    for x, y in f.eyes:
        d.ellipse([x - 24, y - 32, x + 16, y + 8], fill=glint)
    img.alpha_composite(layer)
    return img


def party_hat(img, x, base, h):
    cone = blank_mask()
    ImageDraw.Draw(cone).polygon([(x, base - h), (x - 105, base), (x + 105, base)], fill=255)
    put(img, cone, HAT, 12)
    for k in (0.38, 0.72):
        band = blank_mask()
        y = base - h + h * k
        ImageDraw.Draw(band).line([(x - 130, y + 34), (x + 130, y - 34)], fill=255, width=26)
        paint(img, ImageChops.multiply(band, cone), GOLD)
    put(img, disc((x, base - h), 32), PINK, 8)


def confetti(img, u):
    """Two poppers fire from the lower corners; u in [0, 1) is the flight."""
    rng = random.Random(7)
    for i in range(34):
        side = -1 if i % 2 else 1
        vx, vy = rng.uniform(120, 900), rng.uniform(1100, 2300)
        x = 512 - side * 500 + side * vx * u
        y = 860 - vy * u + 1750 * u * u
        m = blank_mask()
        ImageDraw.Draw(m).rectangle([x - 20, y - 12, x + 20, y + 12], fill=255)
        paint(img, rot(m, rng.uniform(0, 360) + 500 * u, (x, y)), CONFETTI[i % len(CONFETTI)])


def new_year(t):
    """The first half is the new year, so a paused GIF shows it; then 3, 2, 1 leads back in."""
    img = canvas()
    party = t < 0.5
    u = 2 * t if party else (6 * (t - 0.5)) % 1
    hop = 46 * abs(math.sin(math.tau * 1.5 * u)) if party else 0
    f = Face(620, 202, round(1004 - hop))
    f.draw(img)
    if party:
        eyes(img, f, "content")
    party_hat(img, 512, f.top + 20, 200)
    if party:
        text, size = YEAR, 285 * (1 + 0.25 * max(0, 1 - 5 * u))
    else:
        # Each number lands big and settles.
        text, size = "321"[min(2, int(6 * (t - 0.5)))], 250 + 90 * max(0, 1 - 2 * u)
    m = text_mask(text, round(size), (512, 128))
    put(img, grow(m, 13), GOLD_EDGE, 12)
    paint(img, m, GOLD if party else PINK)
    if party:
        confetti(img, u)
    return img
