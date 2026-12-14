"""meow-snib: Snib, a grey long-haired tabby with a white blaze, white muzzle, ear tufts and a blue tag."""

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

import kalyan as k
import nando as n
from kalyan import grow, layer_p, smooth
from nando import DARK, EYE_Y, LX, MID, RX

S = 1024
WHITE = (250, 250, 248, 255)
STRIPE = (88, 88, 96, 255)
IRIS = (176, 178, 96, 255)
NOSE = (226, 150, 150, 255)
TAG = (36, 140, 205, 255)
TAG_HI = (120, 196, 236, 255)
PAD = (238, 160, 170, 255)
SRC13 = k.HERE / "snib-src" / "13.webp"
NO_WHISKERS = n.blank_blob(whiskers=False)


def grey_blob():
    a = np.asarray(NO_WHISKERS).astype(float)
    lum = a[..., :3] @ [0.299, 0.587, 0.114]
    rgb = n.gradient_map(
        lum,
        [
            (0, (40, 40, 46)),
            (120, (96, 96, 104)),
            (175, (138, 138, 146)),
            (255, (182, 182, 190)),
        ],
    )
    out = np.dstack([rgb, a[..., 3]]).clip(0, 255).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def ear_tips(img):
    a = np.asarray(img.getchannel("A")) > 127
    tips = []
    for x0, x1 in ((0, S // 2), (S // 2, S)):
        ys, xs = np.nonzero(a[:, x0:x1])
        i = ys.argmin()
        tips.append((xs[i] + x0, ys[i]))
    return tips


def fur_marks(img):
    d = ImageDraw.Draw(img)
    top = n.to_canvas(0, 70)[1]
    # Tabby stripes on the forehead, converging on the blaze.
    for dx in (-95, 0, 95):
        d.line(
            [(MID + dx * 1.2, top + 40), (MID + dx * 0.55, EYE_Y - 95)],
            fill=STRIPE,
            width=30,
        )
    # Lynx tufts: a dark point continuing each ear tip.
    for (x, y), sx in zip(ear_tips(img), (-1, 1)):
        d.polygon([(x - 26, y + 40), (x + 26, y + 40), (x + 22 * sx, y - 70)], fill=STRIPE)


def blaze_and_muzzle(img, mouth=True):
    m = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(m)
    d.polygon(
        [
            (MID - 14, EYE_Y - 75),
            (MID + 14, EYE_Y - 75),
            (MID + 46, EYE_Y + 95),
            (MID - 46, EYE_Y + 95),
        ],
        fill=255,
    )
    for s in (-1, 1):
        d.ellipse(
            [MID + s * 62 - 82, EYE_Y + 95, MID + s * 62 + 82, EYE_Y + 215], fill=255
        )
    d.ellipse([MID - 70, EYE_Y + 160, MID + 70, EYE_Y + 250], fill=255)
    img.alpha_composite(layer_p(smooth(m, 8), WHITE))
    d = ImageDraw.Draw(img)
    d.polygon(
        [(MID - 38, EYE_Y + 88), (MID + 38, EYE_Y + 88), (MID, EYE_Y + 128)], fill=NOSE
    )
    if mouth:
        d.line([(MID, EYE_Y + 128), (MID, EYE_Y + 160)], fill=DARK, width=12)
        d.line(
            [(MID - 48, EYE_Y + 172), (MID, EYE_Y + 158), (MID + 48, EYE_Y + 172)],
            fill=DARK,
            width=12,
            joint="curve",
        )
    for s in (-1, 1):
        for i, dy in enumerate((-12, 18, 48)):
            x0 = MID + s * 120
            d.line(
                [
                    (x0, EYE_Y + 150 + dy * 0.5),
                    (x0 + s * 250, EYE_Y + 110 + dy * 1.6 + i * 6),
                ],
                fill=WHITE,
                width=9,
            )


def grumpy_eyes(img, lid=0.42):
    d = ImageDraw.Draw(img)
    for cx, s in ((LX, 1), (RX, -1)):
        box = [cx - 72, EYE_Y - 58, cx + 72, EYE_Y + 62]
        d.ellipse(box, fill=IRIS, outline=DARK, width=12)
        d.ellipse([cx - 20, EYE_Y - 45, cx + 20, EYE_Y + 50], fill=DARK)
        d.ellipse([cx + 14, EYE_Y - 20, cx + 32, EYE_Y - 2], fill=WHITE)
        # Heavy lid, lower on the inner side: Snib's unimpressed stare.
        fur = img.getpixel((int(cx - 120 * s), int(EYE_Y - 120)))
        y_out, y_in = EYE_Y - 60 + 120 * (lid - 0.12), EYE_Y - 60 + 120 * lid
        lo, hi = (cx - 90, y_out), (cx + 90, y_in)
        if s < 0:
            lo, hi = (cx - 90, y_in), (cx + 90, y_out)
        d.polygon(
            [
                (cx - 95, EYE_Y - 90),
                (cx + 95, EYE_Y - 90),
                (hi[0] + 5, hi[1]),
                (lo[0] - 5, lo[1]),
            ],
            fill=fur,
        )
        d.line([lo, hi], fill=DARK, width=18)


def round_eyes(img):
    d = ImageDraw.Draw(img)
    for cx in (LX, RX):
        d.ellipse(
            [cx - 78, EYE_Y - 72, cx + 78, EYE_Y + 72],
            fill=IRIS,
            outline=DARK,
            width=12,
        )
        d.ellipse([cx - 30, EYE_Y - 55, cx + 30, EYE_Y + 55], fill=DARK)
        d.ellipse([cx + 12, EYE_Y - 40, cx + 38, EYE_Y - 14], fill=WHITE)


def sleepy_eyes(img):
    d = ImageDraw.Draw(img)
    for cx in (LX, RX):
        d.arc([cx - 70, EYE_Y - 50, cx + 70, EYE_Y + 40], 20, 160, fill=DARK, width=22)


def tag(img, cx=None, cy=None):
    a = np.asarray(img.getchannel("A")) > 127
    cx = MID if cx is None else cx
    cy = (np.nonzero(a[:, int(cx)])[0].max() - 15) if cy is None else cy
    m = Image.new("L", (S, S), 0)
    ImageDraw.Draw(m).ellipse([cx - 82, cy - 82, cx + 82, cy + 82], fill=255)
    img.putalpha(ImageChops.subtract(img.getchannel("A"), grow(m, 16)))
    img.alpha_composite(layer_p(m, TAG))
    d = ImageDraw.Draw(img)
    d.arc([cx - 60, cy - 60, cx + 60, cy + 60], 200, 290, fill=TAG_HI, width=16)


def paw(img):
    """A white paw tucked over the muzzle, toe beans out, as when Snib sleeps."""
    cx, cy = MID + 120, EYE_Y + 205
    arm = Image.new("L", (S, S), 0)
    ImageDraw.Draw(arm).rounded_rectangle([cx + 20, cy - 70, cx + 330, cy + 75], 70, fill=255)
    arm = ImageChops.multiply(arm, img.getchannel("A").filter(ImageFilter.MinFilter(41)))
    m = Image.new("L", (S, S), 0)
    ImageDraw.Draw(m).ellipse([cx - 115, cy - 90, cx + 105, cy + 85], fill=255)
    for mask, colour in ((m, WHITE),):
        img.alpha_composite(layer_p(grow(mask, 10), STRIPE))
        img.alpha_composite(layer_p(mask, colour))
    d = ImageDraw.Draw(img)
    d.ellipse([cx - 45, cy - 10, cx + 35, cy + 55], fill=PAD)
    for dx, dy in ((-75, -35), (-35, -62), (12, -64), (55, -42)):
        d.ellipse([cx + dx - 20, cy + dy - 18, cx + dx + 20, cy + dy + 18], fill=PAD)


def zzz(img):
    m = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(m)
    for (x, y), r in (((840, 190), 52), ((920, 100), 36)):
        d.line(
            [(x - r, y - r), (x + r, y - r), (x - r, y + r), (x + r, y + r)],
            fill=255,
            width=int(r * 0.45),
            joint="curve",
        )
    img.putalpha(ImageChops.subtract(img.getchannel("A"), grow(m, 14)))
    img.alpha_composite(layer_p(m, (110, 150, 220, 255)))


def a_grumpy():
    img = grey_blob()
    fur_marks(img)
    blaze_and_muzzle(img)
    grumpy_eyes(img)
    tag(img)
    return img


def b_sleepy():
    img = grey_blob()
    fur_marks(img)
    blaze_and_muzzle(img, mouth=False)
    sleepy_eyes(img)
    paw(img)
    zzz(img)
    return img


def d_tilt():
    img = grey_blob()
    fur_marks(img)
    blaze_and_muzzle(img)
    round_eyes(img)
    tag(img)
    pad = Image.new("RGBA", (S + 200, S + 200), (0, 0, 0, 0))
    pad.alpha_composite(img, (100, 100))
    return pad.rotate(-12, resample=Image.BICUBIC, center=(MID + 100, EYE_Y + 200))


def c_photo():
    """The real Snib, head and bib, cut from the sticker photo with its white border."""
    src = Image.open(SRC13).convert("RGB")
    box = (320, 330, 960, 1000)
    crop = src.crop(box)
    arr = np.asarray(crop).astype(float)
    a = np.clip(arr.max(-1) * 10 - 40, 0, 255)
    # Round off the cut through the body with a curve and give it the same white border.
    cut = Image.new("L", crop.size, 0)
    ImageDraw.Draw(cut).ellipse(
        [-120, -500, crop.width + 120, crop.height - 10], fill=255
    )
    cut = cut.filter(ImageFilter.GaussianBlur(3))
    alpha = ImageChops.multiply(Image.fromarray(a.astype(np.uint8)), cut)
    inner = ImageChops.multiply(
        Image.fromarray(a.astype(np.uint8)), cut.filter(ImageFilter.MinFilter(37))
    )
    rgba = crop.convert("RGBA")
    border = Image.new("RGBA", crop.size, (255, 255, 255, 255))
    border.putalpha(alpha)
    rgba.putalpha(inner)
    border.alpha_composite(rgba)
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    big = border.resize((S, S), Image.LANCZOS)
    out.alpha_composite(big)
    return out


if __name__ == "__main__":
    k.OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else k.HERE / "out-snib"
    k.OUT.mkdir(parents=True, exist_ok=True)
    k.save(a_grumpy(), "a-grumpy")
    k.save(b_sleepy(), "b-sleepy")
    k.save(c_photo(), "c-photo")
    k.save(d_tilt(), "d-tilt")
