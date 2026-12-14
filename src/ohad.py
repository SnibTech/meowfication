"""meow-ohad and meow-daniel: drawn meow heads with hair, beards and toothy smiles."""

import math
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

import kalyan as k
import nando as n
from kalyan import DARK, O, P, gap_put, grow, layer_p, on_head_canvas, smooth
from nando import BLANK, EYE_Y, LX, MID, RX

WHITE = (255, 255, 255, 255)
LIP = (150, 58, 52, 255)
MIDX, EY = MID + O, EYE_Y + O
HY0 = n.to_canvas(0, 70)[1] + O


def head_mask(a):
    head = Image.new("L", (P, P), 0)
    ImageDraw.Draw(head).ellipse(
        [n.FX + 20 + O, HY0, n.FX + n.FW - 20 + O, n.FY + O + 896 + 260], fill=255
    )
    return ImageChops.multiply(head, a)


def ear_mask(a):
    top = Image.new("L", (P, P), 0)
    ImageDraw.Draw(top).rectangle([0, 0, P, HY0 + 110], fill=255)
    ears = ImageChops.subtract(a, grow(head_mask(a), 4))
    ears = ImageChops.multiply(ears, top).point(lambda v: 255 if v > 127 else 0)
    return ears.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5))


def eyes(img, brow, happy=False):
    d = ImageDraw.Draw(img)
    for cx in (LX + O, RX + O):
        if happy:
            # Smiling eyes: upturned arcs.
            d.arc([cx - 55, EY - 40, cx + 55, EY + 50], 195, 345, fill=DARK, width=26)
        else:
            d.ellipse([cx - 48, EY - 50, cx + 48, EY + 52], fill=DARK)
            d.ellipse([cx + 6, EY - 30, cx + 26, EY - 10], fill=WHITE)
        d.line(
            [(cx - 70, EY - 88), (cx - 5, EY - 110), (cx + 68, EY - 95)],
            fill=brow,
            width=26,
            joint="curve",
        )


def beard(img, colour, strength, moustache=False):
    """A flat beard patch over the jaw, with an optional moustache band over the lip."""
    m = Image.new("L", (P, P), 0)
    d = ImageDraw.Draw(m)
    d.ellipse([MIDX - 420, EY + 40, MIDX + 420, EY + 470], fill=255)
    d.ellipse([MIDX - 390, EY - 80, MIDX + 390, EY + 235], fill=0)
    if moustache:
        d.rounded_rectangle([MIDX - 150, EY + 85, MIDX + 150, EY + 150], 30, fill=255)
    m = smooth(m, 24)
    m = ImageChops.multiply(m, img.getchannel("A").filter(ImageFilter.MinFilter(9)))
    img.alpha_composite(layer_p(m.point(lambda v: v * strength), colour))


def smile(img, w=105, h=150):
    top = EY + 125
    mouth = Image.new("L", (P, P), 0)
    ImageDraw.Draw(mouth).chord(
        [MIDX - w, top - h / 2, MIDX + w, top + h], 0, 180, fill=255
    )
    teeth = Image.new("L", (P, P), 0)
    ImageDraw.Draw(teeth).rectangle([0, 0, P, top + h * 0.38], fill=255)
    teeth = ImageChops.multiply(teeth, mouth.filter(ImageFilter.MinFilter(15)))
    img.alpha_composite(layer_p(grow(mouth, 7), DARK))
    img.alpha_composite(layer_p(mouth, LIP))
    img.alpha_composite(layer_p(teeth, WHITE))


def messy_hair(img, colour):
    """Short messy hair: a cap on the crown, tufted on top, with a wavy hairline."""
    a = img.getchannel("A")
    ears = ear_mask(a)
    cap = grow(head_mask(a), 34)
    band = Image.new("L", (P, P), 0)
    ImageDraw.Draw(band).rectangle([0, 0, P, HY0 + 95], fill=255)
    m = ImageChops.multiply(cap, band)
    d = ImageDraw.Draw(m)
    cx, cy, r0 = (2 * n.FX + n.FW) / 2 + O, HY0 + 470, 475
    for i in range(9):
        t = math.radians(232 + i * 76 / 8)
        x, y = cx + r0 * math.cos(t), cy + r0 * math.sin(t)
        r = 58 if i % 2 else 46
        d.ellipse([x - r, y - r - 22, x + r, y + r - 22], fill=255)
    for i in range(5):
        x = MIDX - 220 + i * 110
        d.ellipse(
            [x - 66, HY0 + 40, x + 66, HY0 + 150 + (18 if i % 2 else 0)], fill=255
        )
    # The hair stops short of the ears, with the usual gap.
    m = ImageChops.subtract(smooth(m, 8), grow(ears, 16))
    gap_put(img, m, colour)


def keep_ears(img, ears):
    ear_layer = on_head_canvas(BLANK.copy())
    ear_layer.putalpha(ImageChops.multiply(ear_layer.getchannel("A"), ears))
    img.putalpha(ImageChops.subtract(img.getchannel("A"), grow(ears, 16)))
    img.alpha_composite(ear_layer)


def bald_shine(img):
    m = Image.new("L", (P, P), 0)
    ImageDraw.Draw(m).ellipse([MIDX + 60, HY0 + 40, MIDX + 230, HY0 + 110], fill=255)
    img.alpha_composite(
        layer_p(m.filter(ImageFilter.GaussianBlur(4)).point(lambda v: v * 0.85), WHITE)
    )


def ohad():
    img = on_head_canvas(BLANK.copy())
    eyes(img, (62, 42, 30, 255))
    beard(img, (120, 78, 40, 255), 0.3, moustache=True)
    smile(img)
    messy_hair(img, (62, 42, 30, 255))
    return img


def daniel():
    img = on_head_canvas(BLANK.copy())
    eyes(img, (90, 70, 55, 255), happy=True)
    beard(img, (120, 110, 100, 255), 0.42, moustache=True)
    smile(img, w=135, h=170)
    bald_shine(img)
    return img


PEOPLE = {"ohad": ohad, "daniel": daniel}

if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else k.HERE / "out-ohad"
    for who in sys.argv[2:] or PEOPLE:
        k.OUT = out / who
        k.save(PEOPLE[who](), "a-drawn")
