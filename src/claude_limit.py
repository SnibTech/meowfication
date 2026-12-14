"""meow-claude-limit: the meow cat at its Claude weekly limit: droopy eyes, a sweat drop and a usage bar maxed out."""

import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

import kalyan as k
from kalyan import grow, layer_p
from nando import BLANK, DARK, EYE_Y, LX, MID, RX

S = 1024
SWEAT = (120, 190, 240, 255)
SWEAT_HI = (215, 238, 255, 255)
TRACK = (70, 72, 80, 255)
FULL = (217, 92, 60, 255)


def tired_face():
    face = BLANK.copy()
    d = ImageDraw.Draw(face)
    for cx in (LX, RX):
        # Half-closed: the bottom half of the eye under a heavy, slightly drooping lid.
        d.chord([cx - 70, EYE_Y - 40, cx + 70, EYE_Y + 70], 0, 180, fill=DARK)
        d.line([(cx - 85, EYE_Y + 6), (cx + 85, EYE_Y + 22)], fill=DARK, width=26)
    # Wobbly flat mouth.
    pts = [
        (MID - 90 + i * 15, EYE_Y + 190 + (10 if i % 4 in (1, 2) else -10))
        for i in range(13)
    ]
    d.line(pts, fill=DARK, width=22, joint="curve")
    # Sweat drop on the upper right of the head.
    drop = Image.new("L", (S, S), 0)
    dd = ImageDraw.Draw(drop)
    x, y = RX + 175, EYE_Y - 190
    dd.ellipse([x - 48, y, x + 48, y + 96], fill=255)
    dd.polygon([(x - 44, y + 34), (x, y - 70), (x + 44, y + 34)], fill=255)
    face.putalpha(ImageChops.subtract(face.getchannel("A"), grow(drop, 14)))
    face.alpha_composite(layer_p(drop, SWEAT))
    ImageDraw.Draw(face).ellipse([x - 22, y + 30, x - 2, y + 62], fill=SWEAT_HI)
    return face


def usage_bar(img, spin=None):
    """Claude's weekly usage meter, maxed out at 100%."""
    from PIL import ImageFont

    x0, y0, x1, y1 = 60, 790, 1000, 1010
    m = Image.new("L", (S, S), 0)
    ImageDraw.Draw(m).rounded_rectangle([x0, y0, x1, y1], 100, fill=255)
    img.putalpha(ImageChops.subtract(img.getchannel("A"), grow(m, 18)))
    img.alpha_composite(layer_p(m, TRACK))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x0 + 22, y0 + 22, x1 - 22, y1 - 22], 80, fill=FULL)
    font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Black.ttf", 132)
    cy = (y0 + y1) / 2
    tx = (x0 + x1) / 2 if spin is None else (x0 + x1) / 2 + 75
    d.text((tx, cy + 4), "100%", font=font, fill=(255, 255, 255, 255), anchor="mm")
    if spin is not None:
        spinner(d, x0 + 140, cy, spin)
    return img


# Claude's thinking spinner cycles through these glyphs and back: · ✢ ✳ ✶ ✻ ✽
GLYPHS = [  # (arms, length, width, tip dot radius)
    (0, 0, 0, 22),
    (4, 62, 22, 0),
    (8, 64, 16, 0),
    (6, 70, 24, 0),
    (8, 66, 26, 10),
    (8, 70, 22, 20),
]


def spinner(d, cx, cy, i):
    import math

    arms, length, width, tip = GLYPHS[i]
    white = (255, 255, 255, 255)
    if arms == 0:
        d.ellipse([cx - tip, cy - tip, cx + tip, cy + tip], fill=white)
        return
    for a in range(arms):
        t = math.pi * 2 * a / arms - math.pi / 2
        ex, ey = cx + length * math.cos(t), cy + length * math.sin(t)
        d.line([(cx, cy), (ex, ey)], fill=white, width=width)
        r = max(tip, width / 2)
        d.ellipse([ex - r, ey - r, ex + r, ey + r], fill=white)
    r = width * 0.75
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=white)


def save_gif(name):
    face = tired_face()
    order = [0, 1, 2, 3, 4, 5, 4, 3, 2, 1]
    frames = [usage_bar(face.copy(), spin=i) for i in order]
    box = frames[0].getbbox()
    side = max(box[2] - box[0], box[3] - box[1])
    out = []
    for f in frames:
        sq = Image.new("RGBA", (side, side), (0, 0, 0, 0))
        c = f.crop(box)
        sq.paste(c, ((side - c.width) // 2, (side - c.height) // 2))
        small = sq.resize((128, 128), Image.LANCZOS)
        a = small.getchannel("A").point(lambda v: 255 if v >= 128 else 0)
        rgb = small.convert("RGB").quantize(colors=255, method=Image.MEDIANCUT)
        rgb.paste(255, mask=ImageChops.invert(a))
        out.append(rgb)
    path = k.OUT / f"{name}.gif"
    out[0].save(path, save_all=True, append_images=out[1:], duration=120, loop=0, transparency=255, disposal=2)
    big = frames[3].crop(box)
    sq = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    sq.paste(big, ((side - big.width) // 2, (side - big.height) // 2))
    sq.resize((128, 128), Image.LANCZOS).save(k.OUT / f"{name}.png")
    print(path, path.stat().st_size)


if __name__ == "__main__":
    k.OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else k.HERE / "out-claude-limit"
    k.OUT.mkdir(parents=True, exist_ok=True)
    save_gif("b-spin")
