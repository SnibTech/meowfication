"""Tech-stack meows: go, typescript, python, postgres, php, redis, aws, ai.

Each is the meow blob in the tech's colour with one motif; no project logos are copied.
"""

import math
import sys

import kalyan as k
import nando as n
import numpy as np
from kalyan import DARK, O, P, grow, layer_p, on_head_canvas, smooth
from nando import EYE_Y, LX, MID, RX
from PIL import Image, ImageChops, ImageDraw, ImageFont

WHITE = (255, 255, 255, 255)
Z = 160
Q = P + 2 * Z
MX, EY = MID + O + Z, EYE_Y + O + Z
L, R = n.FX + O + Z, n.FX + n.FW + O + Z
EYES = (LX + O + Z, RX + O + Z)
BLACK_FONT = "/System/Library/Fonts/Supplemental/Arial Black.ttf"
_NO_WHISKERS = n.blank_blob(whiskers=False)


def head(c0, c1, c2, c3):
    """The blob recoloured by luminance: shadow, mid, main, highlight."""
    img = on_head_canvas(_NO_WHISKERS)
    a = np.asarray(img).astype(float)
    lum = a[..., :3] @ [0.299, 0.587, 0.114]
    rgb = n.gradient_map(lum, [(0, c0), (120, c1), (175, c2), (255, c3)])
    h = Image.fromarray(
        np.dstack([rgb, a[..., 3]]).clip(0, 255).astype(np.uint8), "RGBA"
    )
    big = Image.new("RGBA", (Q, Q), (0, 0, 0, 0))
    big.alpha_composite(h, (Z, Z))
    return big


def mask():
    return Image.new("L", (Q, Q), 0)


def put(img, m, colour, gap=16):
    img.putalpha(ImageChops.subtract(img.getchannel("A"), grow(m, gap)))
    img.alpha_composite(layer_p(m, colour))


def behind(img, m, colour, gap=16):
    back = layer_p(m, colour)
    back.putalpha(
        ImageChops.subtract(back.getchannel("A"), grow(img.getchannel("A"), gap))
    )
    back.alpha_composite(img)
    return back


def dot_eyes(img):
    d = ImageDraw.Draw(img)
    for cx in EYES:
        d.ellipse([cx - 52, EY - 55, cx + 52, EY + 55], fill=DARK)
        d.ellipse([cx + 8, EY - 36, cx + 30, EY - 14], fill=WHITE)


def smile(img, mouth=(70, 20, 10, 255)):
    d = ImageDraw.Draw(img)
    d.chord([MX - 110, EY + 70, MX + 110, EY + 230], 0, 180, fill=mouth)
    d.chord([MX - 60, EY + 160, MX + 60, EY + 230], 0, 180, fill=(250, 130, 120, 255))


def badge(img, text, fg, bg, size=150):
    font = ImageFont.truetype(BLACK_FONT, size)
    tw = font.getbbox(text)[2] - font.getbbox(text)[0]
    x1, y1 = R + 60, EY + 560
    x0, y0 = x1 - tw - 90, y1 - size - 70
    m = mask()
    ImageDraw.Draw(m).rounded_rectangle([x0, y0, x1, y1], 50, fill=255)
    put(img, m, bg)
    ImageDraw.Draw(img).text(
        ((x0 + x1) / 2, (y0 + y1) / 2 + 4), text, font=font, fill=fg, anchor="mm"
    )


def sparkle(d, cx, cy, r, fill):
    pts = []
    for i in range(8):
        rad = r if i % 2 == 0 else r * 0.28
        t = math.pi / 4 * i - math.pi / 2
        pts.append((cx + rad * math.cos(t), cy + rad * math.sin(t)))
    d.polygon(pts, fill=fill)


def go():
    img = head((0, 70, 100), (0, 140, 180), (0, 173, 216), (130, 220, 240))
    d = ImageDraw.Draw(img)
    # Big round goofy eyes looking aside, a snout and two buck teeth.
    for cx in EYES:
        d.ellipse(
            [cx - 95, EY - 95, cx + 95, EY + 95], fill=WHITE, outline=DARK, width=12
        )
        d.ellipse([cx + 5, EY - 40, cx + 75, EY + 30], fill=DARK)
        d.ellipse([cx + 40, EY - 28, cx + 58, EY - 10], fill=WHITE)
    d.ellipse([MX - 110, EY + 70, MX + 110, EY + 190], fill=(236, 214, 178, 255))
    d.ellipse([MX - 45, EY + 75, MX + 45, EY + 125], fill=DARK)
    d.rounded_rectangle(
        [MX - 42, EY + 180, MX - 4, EY + 250],
        8,
        fill=WHITE,
        outline=(150, 150, 150, 255),
        width=5,
    )
    d.rounded_rectangle(
        [MX + 4, EY + 180, MX + 42, EY + 250],
        8,
        fill=WHITE,
        outline=(150, 150, 150, 255),
        width=5,
    )
    return img


def typescript():
    img = head((10, 50, 100), (30, 90, 160), (49, 120, 198), (140, 185, 235))
    dot_eyes(img)
    smile(img)
    badge(img, "TS", WHITE, (20, 70, 140, 255))
    return img


def python():
    img = head((20, 50, 90), (40, 95, 150), (55, 118, 171), (130, 175, 215))
    # Yellow on the right half, split on a diagonal.
    yel = head((150, 110, 0), (230, 180, 20), (255, 212, 59), (255, 236, 150))
    split = mask()
    ImageDraw.Draw(split).polygon(
        [(MX + 160, 0), (Q, 0), (Q, Q), (MX - 160, Q)], fill=255
    )
    yel.putalpha(ImageChops.multiply(yel.getchannel("A"), split))
    img.alpha_composite(yel)
    dot_eyes(img)
    d = ImageDraw.Draw(img)
    d.line(
        [(MX - 70, EY + 110), (MX, EY + 150), (MX + 70, EY + 110)],
        fill=DARK,
        width=18,
        joint="curve",
    )
    # Forked snake tongue.
    red = (220, 40, 60, 255)
    d.line([(MX, EY + 150), (MX, EY + 225)], fill=red, width=18)
    d.line([(MX, EY + 220), (MX - 32, EY + 268)], fill=red, width=16)
    d.line([(MX, EY + 220), (MX + 32, EY + 268)], fill=red, width=16)
    return img


def postgres():
    blue = (51, 103, 145, 255)
    img = head((15, 40, 65), (35, 80, 120), (51, 103, 145), (130, 170, 205))
    # Elephant ears behind the head and a trunk curling down.
    ears = mask()
    for s, x0 in ((-1, L), (1, R)):
        ImageDraw.Draw(ears).ellipse(
            [x0 + s * 40 - 170, EY - 110, x0 + s * 40 + 170, EY + 290], fill=255
        )
    img = behind(img, ears, (88, 138, 180, 255))
    dot_eyes(img)
    trunk = mask()
    td = ImageDraw.Draw(trunk)
    td.line(
        [
            (MX, EY + 20),
            (MX + 10, EY + 200),
            (MX - 30, EY + 330),
            (MX - 120, EY + 360),
            (MX - 170, EY + 300),
        ],
        fill=255,
        width=95,
        joint="curve",
    )
    trunk = smooth(trunk, 8)
    img.alpha_composite(layer_p(grow(trunk, 10), (25, 55, 85, 255)))
    img.alpha_composite(layer_p(trunk, (110, 160, 205, 255)))
    ImageDraw.Draw(img).line(
        [(MX + 75, EY + 175), (MX + 140, EY + 240)], fill=WHITE, width=30
    )
    return img


def php():
    img = head((40, 40, 80), (90, 92, 150), (119, 123, 180), (180, 184, 225))
    dot_eyes(img)
    smile(img)
    badge(img, "php", WHITE, (72, 75, 138, 255), size=135)
    return img


def redis():
    img = head((100, 10, 10), (180, 30, 25), (216, 44, 32), (245, 140, 120))
    dot_eyes(img)
    smile(img)
    # A stack of three layers in front: in-memory store.
    cx, cy = R - 20, EY + 380
    whole = mask()
    for i in range(3):
        y = cy - i * 85
        ImageDraw.Draw(whole).polygon(
            [(cx - 190, y), (cx, y - 95), (cx + 190, y), (cx, y + 95)], fill=255
        )
    put(img, whole, (120, 16, 12, 255))
    d = ImageDraw.Draw(img)
    for i in range(3):
        y = cy - i * 85
        top = (255, 255, 255, 255) if i == 2 else (230, 70, 55, 255)
        d.polygon([(cx - 175, y), (cx, y - 85), (cx + 175, y), (cx, y + 85)], fill=top)
        if i < 2:
            d.line(
                [(cx - 175, y), (cx, y + 85), (cx + 175, y)],
                fill=(120, 16, 12, 255),
                width=12,
            )
    return img


def aws():
    img = head((120, 60, 0), (220, 120, 0), (255, 153, 0), (255, 205, 120))
    dot_eyes(img)
    smile(img)
    # Sitting in a cloud.
    bottom = np.nonzero(np.asarray(img.getchannel("A")) > 127)[0].max()
    cloud = mask()
    cd = ImageDraw.Draw(cloud)
    for x, y, r in (
        (MX - 380, bottom + 10, 150),
        (MX - 140, bottom - 60, 180),
        (MX + 140, bottom - 45, 170),
        (MX + 390, bottom + 20, 150),
    ):
        cd.ellipse([x - r, y - r, x + r, y + r], fill=255)
    cd.rounded_rectangle([MX - 540, bottom + 10, MX + 540, bottom + 160], 75, fill=255)
    put(img, grow(cloud, 14), (196, 204, 218, 255), gap=12)
    img.alpha_composite(layer_p(cloud, WHITE))
    return img


def ai():
    img = head((60, 20, 110), (120, 60, 190), (150, 95, 230), (215, 180, 255))
    d = ImageDraw.Draw(img)
    for cx in EYES:
        sparkle(d, cx, EY, 85, DARK)
        sparkle(d, cx + 18, EY - 20, 22, WHITE)
    smile(img, mouth=(60, 20, 80, 255))
    gold = (255, 196, 40, 255)
    spark = mask()
    sd = ImageDraw.Draw(spark)
    for cx, cy, r in (
        (R + 40, EY - 330, 150),
        (R + 150, EY - 70, 85),
        (L - 60, EY - 300, 95),
    ):
        sparkle(sd, cx, cy, r, 255)
    put(img, spark, gold, gap=14)
    return img


def nix():
    """Nix: a sky-blue cat with a snowflake badge and a lambda at its heart."""
    img = head((25, 50, 100), (70, 110, 180), (100, 150, 215), (175, 210, 240))
    dot_eyes(img)
    smile(img)
    cx, cy, r = R + 20, EY + 330, 210
    m = mask()
    ImageDraw.Draw(m).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    put(img, m, WHITE)
    d = ImageDraw.Draw(img)
    dark, light = (82, 119, 195, 255), (126, 186, 228, 255)
    for a in range(6):
        t = math.pi / 3 * a - math.pi / 2
        col = dark if a % 2 == 0 else light
        ex, ey = cx + 165 * math.cos(t), cy + 165 * math.sin(t)
        d.line([(cx, cy), (ex, ey)], fill=col, width=30)
        for side in (-1, 1):
            bx, by = cx + 105 * math.cos(t), cy + 105 * math.sin(t)
            tt = t + side * math.pi / 4
            d.line([(bx, by), (bx + 55 * math.cos(tt), by + 55 * math.sin(tt))], fill=col, width=22)
    d.ellipse([cx - 62, cy - 62, cx + 62, cy + 62], fill=WHITE)
    font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 120)
    d.text((cx, cy + 4), "λ", font=font, fill=dark, anchor="mm")
    return img


ALL = {
    "nix": nix,
    "go": go,
    "typescript": typescript,
    "python": python,
    "postgres": postgres,
    "php": php,
    "redis": redis,
    "aws": aws,
    "ai": ai,
}

if __name__ == "__main__":
    k.OUT = k.HERE / "out-tech"
    k.OUT.mkdir(exist_ok=True)
    for name in sys.argv[1:] or ALL:
        k.save(ALL[name](), name)
