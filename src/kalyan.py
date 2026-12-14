"""meow-kalyan: the meow blob with Kalyan's middle-parted curtain hair, riding a bike."""

from functools import cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

import nando as n
from nando import BLANK, EYE_Y, LX, MID, RX, layer

HERE = Path(__file__).parent
OUT = HERE / "out-kalyan"
S = 1024
P = 1300  # head canvas, wider than S so the hair has room past the blob
O = (P - S) // 2
DARK = (52, 50, 45, 255)
HAIR = (50, 34, 26, 255)
SHINE = (88, 62, 46, 255)
FRAME = (38, 128, 196, 255)
TYRE = (95, 96, 106, 255)
YELLOW = (250, 190, 30, 255)


@cache
def photo():
    """Kalyan's source photo; it stays out of git."""
    return Image.open(HERE / "kalyan-src.png").convert("RGB")


def grow(m, r):
    return m.filter(ImageFilter.MaxFilter(r * 2 + 1))


def gap_put(img, mask, colour, gap=16):
    img.putalpha(ImageChops.subtract(img.getchannel("A"), grow(mask, gap)))
    img.alpha_composite(layer_p(mask, colour))


def layer_p(mask, colour):
    im = Image.new("RGBA", mask.size, colour)
    im.putalpha(mask)
    return im


def smooth(m, blur=14):
    return m.filter(ImageFilter.GaussianBlur(blur)).point(
        lambda v: 255 if v > 127 else 0
    )


def on_head_canvas(img1024):
    c = Image.new("RGBA", (P, P), (0, 0, 0, 0))
    c.alpha_composite(img1024, (O, O))
    return c


def classic_face():
    c = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    c.alpha_composite(
        n.SRC.resize((n.FW, round(n.SRC.height * n.K)), Image.LANCZOS), (n.FX, n.FY)
    )
    return c


def hair_masks(blob_alpha):
    """Return (hair, ears) masks on the head canvas."""
    mid, ey = MID + O, EYE_Y + O
    head = Image.new("L", (P, P), 0)
    hy0 = n.to_canvas(0, 70)[1] + O
    ImageDraw.Draw(head).ellipse(
        [n.FX + 20 + O, hy0, n.FX + n.FW - 20 + O, n.FY + O + 896 + 260], fill=255
    )
    head = ImageChops.multiply(head, blob_alpha)
    ears = ImageChops.subtract(blob_alpha, grow(head, 4))
    # Only the ear tips: lower down, the blob outside the ellipse is just a sliver along the sides.
    top = Image.new("L", (P, P), 0)
    ImageDraw.Draw(top).rectangle([0, 0, P, hy0 + 110], fill=255)
    ears = ImageChops.multiply(ears, top).point(lambda v: 255 if v > 127 else 0)
    ears = ears.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5))
    outer = grow(head, 60)
    cutoff = Image.new("L", (P, P), 0)
    bottom = ey + 300
    ImageDraw.Draw(cutoff).rectangle([0, 0, P, bottom], fill=255)
    outer = smooth(ImageChops.multiply(outer, cutoff), 22)
    # The face opening: a pointed arch from the parting, widening down to the cheeks.
    pts = [(mid, hy0 + 80)]
    for s in (-1,):
        pts += [
            (mid + s * 70, hy0 + 95),
            (mid + s * 170, hy0 + 150),
            (mid + s * 240, ey - 110),
            (mid + s * 280, ey - 10),
            (mid + s * 300, ey + 110),
            (mid + s * 320, bottom + 80),
        ]
    right = [(2 * mid - x, y) for x, y in reversed(pts[1:])]
    opening = Image.new("L", (P, P), 0)
    ImageDraw.Draw(opening).polygon(
        pts + [(mid - 320, P), (mid + 320, P)] + right, fill=255
    )
    opening = smooth(opening, 18)
    hair = ImageChops.subtract(outer, opening)
    # The parting: a thin gap down the middle of the crown.
    part = Image.new("L", (P, P), 0)
    ImageDraw.Draw(part).line([(mid, hy0 - 60), (mid, hy0 + 60)], fill=255, width=14)
    hair = ImageChops.subtract(hair, part)
    return hair, ears


def shine(hair):
    """One lighter streak along each curtain."""
    mid, ey = MID + O, EYE_Y + O
    hy0 = n.to_canvas(0, 70)[1] + O
    m = Image.new("L", (P, P), 0)
    d = ImageDraw.Draw(m)
    for s in (-1, 1):
        d.line(
            [
                (mid + s * 90, hy0 + 25),
                (mid + s * 250, hy0 + 95),
                (mid + s * 345, ey - 30),
            ],
            fill=255,
            width=26,
            joint="curve",
        )
    return ImageChops.multiply(smooth(m, 8), hair.filter(ImageFilter.MinFilter(41)))


def with_hair(face1024):
    img = on_head_canvas(face1024)
    hair, ears = hair_masks(img.getchannel("A"))
    gap_put(img, hair, HAIR)
    ear_layer = on_head_canvas(face1024)
    ear_layer.putalpha(ImageChops.multiply(ear_layer.getchannel("A"), ears))
    img.putalpha(ImageChops.subtract(img.getchannel("A"), grow(ears, 16)))
    img.alpha_composite(ear_layer)
    return img


def smirk(img):
    d = ImageDraw.Draw(img)
    d.line(
        [(MID - 55, EYE_Y + 175), (MID + 10, EYE_Y + 182), (MID + 70, EYE_Y + 160)],
        fill=DARK,
        width=18,
        joint="curve",
    )


def keyed(box, scale, feather):
    crop = photo().crop(box)
    crop = crop.resize(
        (round(crop.width * scale), round(crop.height * scale)), Image.LANCZOS
    )
    a = np.asarray(crop).astype(float)
    warm = a[..., 0] - a[..., 2]
    # Brows, lashes and irises are dark; the eye whites are cool. Skin is warm and bright.
    keep = np.maximum((95 - a.mean(-1)) * 5, (38 - warm) * 8 * (a.mean(-1) > 120))
    alpha = Image.fromarray(np.clip(keep, 0, 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(1.5)
    )
    edge = Image.new("L", crop.size, 0)
    ImageDraw.Draw(edge).ellipse(
        [feather, feather, crop.width - feather, crop.height - feather], fill=255
    )
    edge = edge.filter(ImageFilter.GaussianBlur(feather * 0.7))
    out = crop.convert("RGBA")
    out.putalpha(ImageChops.multiply(alpha, edge))
    return out


def face_photo():
    img = BLANK.copy()
    for box, cx in (((128, 163, 196, 218), LX - 5), ((224, 161, 290, 218), RX + 5)):
        f = keyed(box, 3.6, 12)
        img.alpha_composite(
            f, (round(cx - f.width / 2), round(EYE_Y - 35 - f.height / 2 + 20))
        )
    smirk(img)
    return img


def face_drawn():
    img = BLANK.copy()
    d = ImageDraw.Draw(img)
    for cx in (LX, RX):
        d.ellipse([cx - 52, EYE_Y - 55, cx + 52, EYE_Y + 60], fill=DARK)
        # Relaxed lids: the top of each eye sits under a flat yellow lid.
        d.rectangle([cx - 60, EYE_Y - 62, cx + 60, EYE_Y - 18], fill=YELLOW)
        d.line([(cx - 58, EYE_Y - 18), (cx + 58, EYE_Y - 18)], fill=DARK, width=14)
        d.ellipse([cx + 8, EYE_Y - 6, cx + 30, EYE_Y + 16], fill=(255, 255, 255, 255))
        d.line(
            [(cx - 75, EYE_Y - 78), (cx - 10, EYE_Y - 100), (cx + 70, EYE_Y - 92)],
            fill=HAIR,
            width=30,
            joint="curve",
        )
    smirk(img)
    return img


def bike(head):
    """Kalyan's head riding a bike; the head sits over the frame, a paw on the bars."""
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    R, F, BB, ST, HT, HB = (
        (235, 835),
        (790, 835),
        (480, 845),
        (420, 660),
        (705, 650),
        (730, 715),
    )
    for c in (R, F):
        d.ellipse(
            [c[0] - 145, c[1] - 145, c[0] + 145, c[1] + 145], outline=TYRE, width=34
        )
        d.ellipse([c[0] - 22, c[1] - 22, c[0] + 22, c[1] + 22], fill=DARK)
    for a, b in ((R, ST), (R, BB), (BB, ST), (ST, HT), (BB, HB), (HT, F)):
        d.line([a, b], fill=FRAME, width=30)
    for p in (R, BB, ST, HT, HB):
        d.ellipse([p[0] - 15, p[1] - 15, p[0] + 15, p[1] + 15], fill=FRAME)
    d.ellipse([BB[0] - 38, BB[1] - 38, BB[0] + 38, BB[1] + 38], outline=DARK, width=16)
    d.line([HT, (735, 582)], fill=DARK, width=26)
    d.line([(690, 588), (850, 566)], fill=DARK, width=28)
    hs = 0.58
    h = head.resize((round(P * hs), round(P * hs)), Image.LANCZOS)
    hx = round(455 - (MID + O) * hs)
    hy = round(705 - (n.FY + O + 896) * hs)
    hl = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    hl.alpha_composite(h, (hx, hy)) if hx >= 0 and hy >= 0 else hl.paste(h, (hx, hy), h)
    mask = hl.getchannel("A").point(lambda v: 255 if v > 127 else 0)
    img.putalpha(ImageChops.subtract(img.getchannel("A"), grow(mask, 14)))
    img.alpha_composite(hl)
    paw = Image.new("L", (S, S), 0)
    ImageDraw.Draw(paw).ellipse([715, 548, 800, 612], fill=255)
    img.putalpha(ImageChops.subtract(img.getchannel("A"), grow(paw, 14)))
    img.alpha_composite(layer(paw, YELLOW))
    return img


def save(img, name):
    bb = img.getchannel("A").getbbox()
    # Centre the artwork in the square.
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    side = max(w, h) + 24
    c = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    c.alpha_composite(img.crop(bb), ((side - w) // 2, (side - h) // 2))
    c = c.resize((S, S), Image.LANCZOS)
    OUT.mkdir(parents=True, exist_ok=True)
    c.save(OUT / f"{name}-1024.png")
    c.resize((128, 128), Image.LANCZOS).save(OUT / f"{name}.png", optimize=True)
    print(name, bb, (OUT / f"{name}.png").stat().st_size)


if __name__ == "__main__":
    save(bike(with_hair(face_photo())), "c-photo")
    save(bike(with_hair(face_drawn())), "a-drawn")
    save(bike(with_hair(classic_face())), "b-classic")
