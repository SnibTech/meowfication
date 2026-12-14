"""java, javascript, lua, usf-bulls, gaucho, goiano."""

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw

import kalyan as k
import nando as n
import ohad
from kalyan import DARK, grow, layer_p, on_head_canvas, smooth
from tech import (
    EY,
    EYES,
    MX,
    WHITE,
    L,
    Q,
    R,
    Z,
    badge,
    behind,
    dot_eyes,
    head,
    mask,
    put,
    smile,
)

SLATE = (20, 20, 19, 255)
HY = ohad.HY0 + Z  # top of the round head, ears excluded


def classic(ears=True):
    """The yellow meow blob, blank face, on the padded canvas; optionally without ears."""
    img = on_head_canvas(n.blank_blob(whiskers=True))
    if not ears:
        a = img.getchannel("A")
        img.putalpha(smooth(ImageChops.subtract(a, grow(ohad.ear_mask(a), 3)), 45))
    big = Image.new("RGBA", (Q, Q), (0, 0, 0, 0))
    big.alpha_composite(img, (Z, Z))
    return big


def bottom_of(img):
    return np.nonzero(np.asarray(img.getchannel("A")) > 127)[0].max()


# --- languages -------------------------------------------------------------


def java():
    """Java: a blue cat with a steaming orange coffee mug."""
    img = head((20, 50, 80), (60, 100, 135), (83, 130, 161), (165, 195, 215))
    dot_eyes(img)
    smile(img)
    cx, cy = R + 10, EY + 380
    m = mask()
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([cx - 160, cy - 150, cx + 120, cy + 170], 50, fill=255)
    d.ellipse([cx + 60, cy - 90, cx + 230, cy + 90], fill=255)
    put(img, m, (231, 111, 0, 255))
    d = ImageDraw.Draw(img)
    d.ellipse([cx + 110, cy - 40, cx + 180, cy + 40], fill=(0, 0, 0, 0))
    d.rounded_rectangle(
        [cx - 130, cy - 125, cx + 90, cy - 80], 20, fill=(120, 60, 20, 255)
    )
    steam = mask()
    sd = ImageDraw.Draw(steam)
    for dx in (-80, 0, 80):
        x = cx - 20 + dx
        pts = [(x + 22 * math.sin(i / 3), cy - 190 - i * 18) for i in range(11)]
        sd.line(pts, fill=255, width=26, joint="curve")
    put(img, steam, (165, 175, 188, 255), gap=12)
    return img


def javascript():
    img = head((120, 100, 0), (220, 195, 10), (247, 223, 30), (255, 240, 140))
    dot_eyes(img)
    smile(img)
    badge(img, "JS", (247, 223, 30, 255), SLATE)
    return img


def lua():
    """Lua the language: a navy cat with a "Lua" badge and a small moon on a dotted orbit."""
    navy = (0, 0, 128, 255)
    img = head((0, 0, 50), (0, 0, 100), (10, 16, 140), (100, 110, 200))
    dot_eyes(img)
    smile(img)
    # Dotted orbit around the top right, with the little moon riding it.
    ox, oy, orr = R - 90, EY - 170, 250
    dots = mask()
    dd = ImageDraw.Draw(dots)
    for a in range(-110, 25, 14):
        t = math.radians(a)
        x, y = ox + orr * math.cos(t), oy + orr * math.sin(t)
        dd.ellipse([x - 17, y - 17, x + 17, y + 17], fill=255)
    put(img, dots, (150, 155, 175, 255), gap=8)
    t = math.radians(-35)
    mx, my, mr = ox + orr * math.cos(t), oy + orr * math.sin(t), 80
    moon = mask()
    ImageDraw.Draw(moon).ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=255)
    put(img, grow(moon, 10), (170, 176, 205, 255), gap=12)
    img.alpha_composite(layer_p(moon, navy))
    badge(img, "Lua", WHITE, (0, 0, 80, 255), size=140)
    return img


# --- people and places ------------------------------------------------------


def usf_bulls():
    """USF Bulls: a green bull-cat with gold horns and a snout."""
    gold = (207, 196, 147, 255)
    img = head((0, 45, 30), (0, 85, 58), (0, 103, 71), (100, 170, 140))
    horns = mask()
    hd = ImageDraw.Draw(horns)
    for s, x0 in ((-1, L), (1, R)):
        pts = [
            (x0 - s * 120, HY + 120),
            (x0 + s * 60, HY + 40),
            (x0 + s * 170, HY - 110),
            (x0 + s * 150, HY - 260),
            (x0 + s * 90, HY - 120),
            (x0 - s * 40, HY - 20),
            (x0 - s * 170, HY + 30),
        ]
        hd.polygon(pts, fill=255)
    horns = smooth(horns, 18)
    img = behind(img, horns, gold)
    dot_eyes(img)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([MX - 210, EY + 50, MX + 210, EY + 250], 95, fill=gold)
    for sx in (-1, 1):
        d.ellipse([MX + sx * 85 - 32, EY + 110, MX + sx * 85 + 32, EY + 175], fill=(60, 45, 25, 255))
    # Gold nose ring.
    d.arc([MX - 70, EY + 170, MX + 70, EY + 330], 0, 180, fill=(235, 190, 40, 255), width=26)
    # Determined brows.
    for cx, sx in zip(EYES, (1, -1)):
        d.line([(cx - 70 * sx, EY - 100), (cx + 60 * sx, EY - 70)], fill=(0, 45, 30, 255), width=26)
    return img


def gaucho():
    """Gaúcho: flat wide black hat, red lenço and a chimarrão."""
    img = classic(ears=False)
    dot_eyes(img)
    smile(img)
    hat = mask()
    d = ImageDraw.Draw(hat)
    d.ellipse([L - 130, HY + 10, R + 130, HY + 150], fill=255)
    d.rounded_rectangle([MX - 270, HY - 170, MX + 270, HY + 90], 60, fill=255)
    put(img, grow(hat, 10), (120, 118, 124, 255), gap=12)
    img.alpha_composite(layer_p(hat, (30, 28, 30, 255)))
    ImageDraw.Draw(img).rectangle(
        [MX - 270, HY + 20, MX + 270, HY + 60], fill=(150, 30, 30, 255)
    )
    # Red lenço knotted at the chin.
    b = bottom_of(img)
    lenco = mask()
    ld = ImageDraw.Draw(lenco)
    ld.polygon([(MX - 260, b - 90), (MX + 260, b - 90), (MX, b + 80)], fill=255)
    ld.ellipse([MX - 60, b - 120, MX + 60, b - 20], fill=255)
    put(img, lenco, (205, 30, 35, 255), gap=14)
    # Chimarrão: a gourd with green erva and a silver bomba.
    cx, cy = R + 20, EY + 330
    cuia = mask()
    cd = ImageDraw.Draw(cuia)
    cd.ellipse([cx - 160, cy - 120, cx + 160, cy + 200], fill=255)
    cd.rectangle([cx - 150, cy - 160, cx + 150, cy - 40], fill=255)
    bomba = mask()
    ImageDraw.Draw(bomba).line(
        [(cx + 40, cy - 110), (cx + 140, cy - 330)], fill=255, width=34
    )
    put(img, bomba, (200, 205, 212, 255), gap=10)
    put(img, cuia, (130, 85, 45, 255), gap=14)
    d = ImageDraw.Draw(img)
    d.ellipse([cx - 135, cy - 175, cx + 135, cy - 105], fill=(90, 150, 50, 255))
    d.line(
        [(cx + 40, cy - 140), (cx + 70, cy - 205)], fill=(200, 205, 212, 255), width=34
    )
    d.rectangle([cx - 150, cy - 40, cx + 150, cy - 10], fill=(200, 170, 60, 255))
    return img


def goiano():
    """Goiano: a tan peão hat with a curled brim, a plaid shirt and a straw of grass."""
    img = classic(ears=False)
    dot_eyes(img)
    d = ImageDraw.Draw(img)
    d.arc([MX - 90, EY + 80, MX + 90, EY + 190], 20, 160, fill=DARK, width=18)
    # A grass straw in the corner of the mouth.
    d.line(
        [(MX + 60, EY + 165), (MX + 260, EY + 120)], fill=(200, 170, 70, 255), width=14
    )
    hat = mask()
    hd = ImageDraw.Draw(hat)
    # Brim curling up at both ends.
    hd.chord([L - 140, HY - 200, R + 140, HY + 170], 20, 160, fill=255)
    hd.ellipse([L - 160, HY - 140, L + 40, HY + 60], fill=255)
    hd.ellipse([R - 40, HY - 140, R + 160, HY + 60], fill=255)
    hd.rounded_rectangle([MX - 250, HY - 250, MX + 250, HY + 80], 90, fill=255)
    hat = smooth(hat, 14)
    put(img, hat, (205, 160, 95, 255), gap=16)
    d = ImageDraw.Draw(img)
    d.rectangle([MX - 250, HY - 20, MX + 250, HY + 30], fill=(95, 55, 25, 255))
    d.line([(MX, HY - 245), (MX, HY - 150)], fill=(170, 125, 70, 255), width=22)
    # Plaid collar.
    b = bottom_of(img)
    shirt = mask()
    sd = ImageDraw.Draw(shirt)
    sd.rounded_rectangle([MX - 360, b - 120, MX + 360, b + 110], 80, fill=255)
    put(img, shirt, (196, 40, 40, 255), gap=14)
    plaid = Image.new("RGBA", (Q, Q), (0, 0, 0, 0))
    pd = ImageDraw.Draw(plaid)
    for x in range(int(MX - 360), int(MX + 360), 90):
        pd.rectangle([x, b - 120, x + 26, b + 110], fill=(60, 15, 15, 170))
    for y in range(int(b - 120), int(b + 110), 80):
        pd.rectangle([MX - 360, y, MX + 360, y + 22], fill=(60, 15, 15, 170))
    plaid.putalpha(ImageChops.multiply(plaid.getchannel("A"), shirt))
    img.alpha_composite(plaid)
    collar = mask()
    ImageDraw.Draw(collar).polygon(
        [(MX - 150, b - 120), (MX, b + 20), (MX + 150, b - 120)], fill=255
    )
    put(img, collar, (240, 230, 215, 255), gap=8)
    return img


ALL = {
    "java": java,
    "javascript": javascript,
    "lua": lua,
    "usf-bulls": usf_bulls,
    "gaucho": gaucho,
    "goiano": goiano,
}

if __name__ == "__main__":
    k.OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else k.HERE / "out-more"
    k.OUT.mkdir(parents=True, exist_ok=True)
    for name in sys.argv[2:] or ALL:
        k.save(ALL[name](), name)
