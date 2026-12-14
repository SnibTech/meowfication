"""meow-pringles: a red chip can whose mascot is the meow cat, with parted hair and a big moustache."""

import kalyan as k
import nando as n
from kalyan import O, P, gap_put, grow, layer_p, on_head_canvas, smooth
from nando import BLANK, EYE_Y, MID, moustache_mask
from PIL import Image, ImageChops, ImageDraw

S = 1024
RED = (204, 32, 44, 255)
RED_DARK = (160, 20, 32, 255)
RED_LIGHT = (232, 78, 78, 255)
RIM = (215, 215, 222, 255)
CHIP = (246, 202, 96, 255)
CHIP_DARK = (222, 168, 64, 255)
HAIR = (50, 34, 26, 255)


def mascot():
    face = BLANK.copy()
    n.meow_eyes(face)
    d = ImageDraw.Draw(face)
    for cx, s in ((n.LX, 1), (n.RX, -1)):
        d.line(
            [(cx - 85 * s, EYE_Y - 85), (cx, EYE_Y - 112), (cx + 80 * s, EYE_Y - 82)],
            fill=HAIR,
            width=40,
            joint="curve",
        )
    face.alpha_composite(layer_p(moustache_mask(MID, EYE_Y + 120, w=640, h=170), HAIR))
    img = on_head_canvas(face)
    # Short hair parted in the middle: a cap over the crown, clear of the ears.
    import ohad

    a = img.getchannel("A")
    cap = grow(ohad.head_mask(a), 28)
    band = Image.new("L", (P, P), 0)
    ImageDraw.Draw(band).rectangle([0, 0, P, ohad.HY0 + 105], fill=255)
    m = ImageChops.multiply(cap, band)
    ImageDraw.Draw(m).line([(ohad.MIDX, 0), (ohad.MIDX, ohad.HY0 + 60)], fill=0, width=16)
    m = ImageChops.subtract(smooth(m, 6), grow(ohad.ear_mask(a), 16))
    gap_put(img, m, HAIR)
    return img


def can():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x0, x1, y0, y1 = 250, 774, 250, 1000
    # A stack of saddle-shaped chips seen side-on, poking out of the open top.
    for i in range(3):
        y = 215 - i * 38
        d.arc([300, y - 90, 724, y + 30], 15, 165, fill=CHIP_DARK, width=44)
        d.arc([300, y - 96, 724, y + 22], 15, 165, fill=CHIP, width=34)
    body = Image.new("L", (S, S), 0)
    ImageDraw.Draw(body).rounded_rectangle([x0, y0, x1, y1], 50, fill=255)
    gap_put_s(img, body, RED)
    d = ImageDraw.Draw(img)
    d.rectangle([x0 + 35, y0 + 50, x0 + 75, y1 - 50], fill=RED_LIGHT)
    d.rectangle([x1 - 70, y0 + 40, x1 - 40, y1 - 40], fill=RED_DARK)
    rim = Image.new("L", (S, S), 0)
    ImageDraw.Draw(rim).rounded_rectangle(
        [x0 - 14, y0 - 20, x1 + 14, y0 + 40], 22, fill=255
    )
    gap_put_s(img, rim, RIM)
    return img


def gap_put_s(img, mask, colour, gap=14):
    img.putalpha(ImageChops.subtract(img.getchannel("A"), grow(mask, gap)))
    img.alpha_composite(layer_p(mask, colour))


def pringles():
    img = can()
    head = mascot()
    hs = 0.5
    h = head.resize((round(P * hs), round(P * hs)), Image.LANCZOS)
    blob_mid = (2 * n.FX + n.FW) / 2 + O
    hx, hy = round(512 - blob_mid * hs), round(330 - (n.FY + O) * hs)
    hl = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    hl.paste(h, (hx, hy), h)
    mask = hl.getchannel("A").point(lambda v: 255 if v > 127 else 0)
    img.putalpha(ImageChops.subtract(img.getchannel("A"), grow(mask, 12)))
    img.alpha_composite(hl)
    return img


if __name__ == "__main__":
    k.OUT = k.HERE / "out-pringles"
    k.OUT.mkdir(exist_ok=True)
    k.save(pringles(), "a-drawn")
