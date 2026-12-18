"""Animated AI meows: meow-ai-animated (the sparkles of meow-ai twinkle) and meow-ai-agent (the AI meow ticks off a checklist)."""

import functools
import math

from PIL import Image, ImageDraw

import tech
from meowlib import S, blank_mask, paint, put
from scenes import GREEN, WHITE, canvas, check, grow

LINE = (200, 204, 216, 255)
RIM = (170, 176, 188, 255)
PURPLE = (150, 95, 230, 255)


def square_box(img, pad):
    x0, y0, x1, y1 = img.getchannel("A").getbbox()
    side = max(x1 - x0, y1 - y0) + 2 * pad
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return round(cx - side / 2), round(cy - side / 2), round(cx + side / 2), round(cy + side / 2)


@functools.cache
def ai_box():
    # One crop for every frame, padded so the biggest sparkle still fits.
    return square_box(tech.ai(), 40)


def ai_animated(t):
    return tech.ai(t).crop(ai_box()).resize((S, S), Image.LANCZOS)


@functools.cache
def agent_face():
    face = tech.ai_face()
    face = face.crop(face.getchannel("A").getbbox())
    w = 600
    return face.resize((w, round(face.height * w / face.width)), Image.LANCZOS)


def ai_agent(t):
    """Three tasks get ticked one after another, then the list holds done for a beat and starts over."""
    img = canvas()
    card = blank_mask()
    ImageDraw.Draw(card).rounded_rectangle([470, 24, 996, 470], 56, fill=255)
    put(img, grow(card, 12), RIM, 0)
    paint(img, card, WHITE)
    done = min(3, int(t * 5))
    d = ImageDraw.Draw(img)
    for i in range(3):
        y = 112 + i * 135
        box = [530, y - 48, 626, y + 48]
        if i < done:
            d.rounded_rectangle(box, 22, fill=GREEN)
            check(d, (578, y), 30)
            bar = (170, 210, 180, 255)
        else:
            d.rounded_rectangle(box, 22, outline=LINE, width=14)
            bar = LINE
        d.rounded_rectangle([660, y - 22, 660 + (280 if i != 1 else 210), y + 22], 22, fill=bar)
        if i == done:
            # Working on it: three dots that light up in turn.
            for j in range(3):
                on = int(t * 15) % 3 == j
                r = 14 if on else 10
                d.ellipse([578 - 30 + j * 30 - r, y - r, 578 - 30 + j * 30 + r, y + r], fill=PURPLE if on else LINE)
    face = agent_face()
    layer = canvas()
    layer.alpha_composite(face, (14, S - 14 - face.height))
    put(img, layer.getchannel("A").point(lambda v: 255 if v > 127 else 0), (0, 0, 0, 0), 18)
    img.alpha_composite(layer)
    # A gold sparkle over the head that pulses while the agent works.
    sp = blank_mask()
    r = 70 * (0.8 + 0.4 * math.sin(math.pi * ((t * 2) % 1)) ** 2)
    tech.sparkle(ImageDraw.Draw(sp), 90, 330, r, 255)
    put(img, sp, (255, 196, 40, 255), 12)
    return img
