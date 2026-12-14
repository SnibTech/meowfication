"""Shared helpers for the recoloured-blob meows: a wider head canvas, gap shapes and centred saving."""

from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

import nando as n

HERE = Path(__file__).parent
OUT = HERE / "out-blob"
S = 1024
P = 1300  # head canvas, wider than S so hair, ears and props have room past the blob
O = (P - S) // 2
DARK = (52, 50, 45, 255)
HY0 = n.to_canvas(0, 70)[1] + O  # top of the round head on the head canvas, ears excluded


def grow(m, r):
    return m.filter(ImageFilter.MaxFilter(r * 2 + 1))


def layer_p(mask, colour):
    im = Image.new("RGBA", mask.size, colour)
    im.putalpha(mask)
    return im


def gap_put(img, mask, colour, gap=16):
    img.putalpha(ImageChops.subtract(img.getchannel("A"), grow(mask, gap)))
    img.alpha_composite(layer_p(mask, colour))


def smooth(m, blur=14):
    return m.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: 255 if v > 127 else 0)


def on_head_canvas(img1024):
    c = Image.new("RGBA", (P, P), (0, 0, 0, 0))
    c.alpha_composite(img1024, (O, O))
    return c


def head_mask(a):
    """The round head of a blob alpha on the head canvas, without the ears."""
    head = Image.new("L", (P, P), 0)
    ImageDraw.Draw(head).ellipse([n.FX + 20 + O, HY0, n.FX + n.FW - 20 + O, n.FY + O + 896 + 260], fill=255)
    return ImageChops.multiply(head, a)


def ear_mask(a):
    """Just the two ears of a blob alpha on the head canvas."""
    top = Image.new("L", (P, P), 0)
    ImageDraw.Draw(top).rectangle([0, 0, P, HY0 + 110], fill=255)
    ears = ImageChops.subtract(a, grow(head_mask(a), 4))
    ears = ImageChops.multiply(ears, top).point(lambda v: 255 if v > 127 else 0)
    return ears.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5))


def classic_face():
    c = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    c.alpha_composite(n.SRC.resize((n.FW, round(n.SRC.height * n.K)), Image.LANCZOS), (n.FX, n.FY))
    return c


def save(img, name):
    """Centre the artwork in a square, then write <name>-1024.png and the 128 px <name>.png to OUT."""
    bb = img.getchannel("A").getbbox()
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    side = max(w, h) + 24
    c = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    c.alpha_composite(img.crop(bb), ((side - w) // 2, (side - h) // 2))
    c = c.resize((S, S), Image.LANCZOS)
    OUT.mkdir(parents=True, exist_ok=True)
    c.save(OUT / f"{name}-1024.png")
    c.resize((128, 128), Image.LANCZOS).save(OUT / f"{name}.png", optimize=True)
    print(name, bb, (OUT / f"{name}.png").stat().st_size)
