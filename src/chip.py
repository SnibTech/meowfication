"""meow-chip: Chip the site supervisor, a fawn Frenchie meow in an InFrame hard hat, paws on the frame."""

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw

import kalyan as k
import nando as n
import ohad
from kalyan import O, P, gap_put, grow, layer_p, on_head_canvas, smooth
from nando import EYE_Y, LX, MID, RX

FAWN = (236, 204, 150, 255)
FAWN_DARK = (196, 150, 98, 255)
EAR_IN = (230, 150, 135, 255)
MASK = (92, 70, 58, 255)
NOSE = (40, 34, 34, 255)
HAT = (128, 146, 158, 255)
HAT_HI = (170, 186, 196, 255)
HAT_LO = (100, 116, 128, 255)
MARK = (245, 243, 236, 255)
BROWN = (140, 52, 28, 255)
TONGUE = (236, 122, 132, 255)
TONGUE_LINE = (196, 80, 96, 255)
WHITE = (255, 255, 255, 255)
MX, EY, HY0 = MID + O, EYE_Y + O, ohad.HY0
L, R = n.FX + O, n.FX + n.FW + O


def fawn_head():
    img = on_head_canvas(n.blank_blob(whiskers=False))
    a = np.asarray(img).astype(float)
    lum = a[..., :3] @ [0.299, 0.587, 0.114]
    rgb = n.gradient_map(
        lum,
        [
            (0, (90, 62, 40)),
            (120, (196, 150, 98)),
            (175, (232, 200, 146)),
            (255, (250, 230, 192)),
        ],
    )
    img = Image.fromarray(
        np.dstack([rgb, a[..., 3]]).clip(0, 255).astype(np.uint8), "RGBA"
    )
    al = img.getchannel("A")
    img.putalpha(smooth(ImageChops.subtract(al, grow(ohad.ear_mask(al), 3)), 45))
    return img


def bat_ears(img):
    """Tall Frenchie ears, rounded at the tip, behind the head."""
    back = Image.new("RGBA", (P, P), (0, 0, 0, 0))
    for s in (-1, 1):
        bx = MX + s * 300
        outer = Image.new("L", (P, P), 0)
        ImageDraw.Draw(outer).polygon(
            [
                (bx - s * 150, HY0 + 170),
                (bx + s * 175, HY0 + 120),
                (bx + s * 170, HY0 - 200),
                (bx + s * 60, HY0 - 245),
                (bx - s * 70, HY0 - 140),
            ],
            fill=255,
        )
        outer = smooth(outer, 40)
        inner = Image.new("L", (P, P), 0)
        ImageDraw.Draw(inner).polygon(
            [
                (bx - s * 60, HY0 + 120),
                (bx + s * 110, HY0 + 90),
                (bx + s * 110, HY0 - 150),
                (bx + s * 50, HY0 - 178),
                (bx - s * 15, HY0 - 110),
            ],
            fill=255,
        )
        back.alpha_composite(layer_p(outer, FAWN))
        back.alpha_composite(layer_p(smooth(inner, 30), EAR_IN))
    # The head sits in front of the ears with a gap.
    back.putalpha(
        ImageChops.subtract(back.getchannel("A"), grow(img.getchannel("A"), 16))
    )
    back.alpha_composite(img)
    return back


def face(img):
    d = ImageDraw.Draw(img)
    # Brow wrinkles above the nose.
    for dy, w in ((0, 70), (34, 50)):
        d.arc(
            [MX - w, EY - 150 + dy, MX + w, EY - 70 + dy],
            200,
            340,
            fill=FAWN_DARK,
            width=14,
        )
    for cx in (LX + O, RX + O):
        d.ellipse([cx - 78, EY - 70, cx + 78, EY + 70], fill=MASK)
        d.ellipse([cx - 52, EY - 52, cx + 52, EY + 52], fill=NOSE)
        d.ellipse([cx + 8, EY - 36, cx + 32, EY - 12], fill=WHITE)
        d.ellipse([cx - 28, EY + 12, cx - 16, EY + 24], fill=WHITE)
    # Dark flat muzzle with a big nose.
    d.rounded_rectangle([MX - 150, EY + 20, MX + 150, EY + 175], 70, fill=MASK)
    d.rounded_rectangle([MX - 72, EY + 32, MX + 72, EY + 105], 34, fill=NOSE)
    d.ellipse([MX - 40, EY + 45, MX - 10, EY + 62], fill=(110, 104, 100, 255))
    # Open, happy mouth with the tongue out.
    mouth = Image.new("L", (P, P), 0)
    ImageDraw.Draw(mouth).chord(
        [MX - 150, EY + 80, MX + 150, EY + 270], 0, 180, fill=255
    )
    img.alpha_composite(layer_p(mouth, (70, 30, 34, 255)))
    tongue = Image.new("L", (P, P), 0)
    ImageDraw.Draw(tongue).rounded_rectangle(
        [MX - 62, EY + 175, MX + 62, EY + 345], 60, fill=255
    )
    gap_put(img, tongue, TONGUE, gap=12)
    d = ImageDraw.Draw(img)
    d.line([(MX, EY + 200), (MX, EY + 300)], fill=TONGUE_LINE, width=12)


def hard_hat(img):
    dome = Image.new("L", (P, P), 0)
    dd = ImageDraw.Draw(dome)
    dd.chord([L + 120, HY0 - 170, R - 120, HY0 + 350], 180, 360, fill=255)
    dd.rounded_rectangle([L + 50, HY0 + 60, R - 50, HY0 + 130], 36, fill=255)
    gap_put(img, dome, HAT, gap=16)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([L + 50, HY0 + 95, R - 50, HY0 + 130], 18, fill=HAT_LO)
    d.arc([L + 190, HY0 - 120, R - 190, HY0 + 300], 205, 250, fill=HAT_HI, width=26)
    d.rounded_rectangle([MX - 34, HY0 - 160, MX + 34, HY0 + 70], 30, fill=HAT_HI)
    # The InFrame mark: a square frame with a gap in the bottom right.
    x0, y0, w, t = MX - 75 + 150, HY0 - 70, 120, 20
    for box in (
        (x0, y0, x0 + t, y0 + w),
        (x0, y0, x0 + w, y0 + t),
        (x0 + w - t, y0, x0 + w, y0 + w),
        (x0, y0 + w - t, x0 + w * 0.68, y0 + w),
    ):
        d.rectangle(box, fill=MARK)


def ledge_and_paws(img):
    """Paws resting on the brown InFrame frame, as on the sticker."""
    bottom = np.nonzero(np.asarray(img.getchannel("A")) > 127)[0].max()
    bar = Image.new("L", (P, P), 0)
    ImageDraw.Draw(bar).rounded_rectangle(
        [L - 30, bottom - 150, R + 30, bottom + 10], 24, fill=255
    )
    gap_put(img, bar, BROWN, gap=18)
    for s in (-1, 1):
        px = MX + s * 230
        paw = Image.new("L", (P, P), 0)
        ImageDraw.Draw(paw).rounded_rectangle(
            [px - 115, bottom - 250, px + 115, bottom - 95], 75, fill=255
        )
        gap_put(img, paw, FAWN, gap=14)
        d = ImageDraw.Draw(img)
        for dx in (-38, 38):
            d.line(
                [(px + dx, bottom - 150), (px + dx, bottom - 105)],
                fill=FAWN_DARK,
                width=12,
            )


def chip():
    img = fawn_head()
    face(img)
    img = bat_ears(img)
    ledge_and_paws(img)
    return img


if __name__ == "__main__":
    k.OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else k.HERE / "out-chip"
    k.OUT.mkdir(parents=True, exist_ok=True)
    k.save(chip(), "a-drawn")
