"""meow-nando, round 2: fixes and new takes on the merge."""

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

import nando as n
from nando import (
    BLANK,
    EYE_Y,
    HAIR,
    LX,
    MID,
    RX,
    S,
    layer,
    moustache_mask,
    photo,
    save,
    wide_eye,
)

NO_WHISKERS = n.blank_blob(whiskers=False)


def gap_put(img, mask, colour, gap=18):
    grown = mask.filter(ImageFilter.MaxFilter(gap * 2 + 1))
    img.putalpha(ImageChops.subtract(img.getchannel("A"), grown))
    img.alpha_composite(layer(mask, colour))


def keyed(box, scale, alpha_fn, feather):
    """A photo crop whose alpha comes from its own pixels, faded out at the edges."""
    crop = photo().crop(box).convert("RGB")
    crop = crop.resize(
        (round(crop.width * scale), round(crop.height * scale)), Image.LANCZOS
    )
    a = np.asarray(crop).astype(float)
    alpha = np.clip(alpha_fn(a), 0, 255).astype(np.uint8)
    alpha = Image.fromarray(alpha).filter(ImageFilter.GaussianBlur(1.5))
    edge = Image.new("L", crop.size, 0)
    ImageDraw.Draw(edge).ellipse(
        [feather, feather, crop.width - feather, crop.height - feather], fill=255
    )
    edge = edge.filter(ImageFilter.GaussianBlur(feather * 0.7))
    out = crop.convert("RGBA")
    out.putalpha(ImageChops.multiply(alpha, edge))
    return out


def not_skin(a):
    # Skin is warm (red well above blue); the eye white, iris and lashes are not.
    return (45 - (a[..., 0] - a[..., 2])) * 9


def dark(a, t=95):
    return (t - a.mean(-1)) * 6


def paste_c(img, f, cx, cy):
    img.alpha_composite(f, (round(cx - f.width / 2), round(cy - f.height / 2)))


def drawn():
    """A: cartoon Nando: wide eyes, raised brows, moustache between the whiskers."""
    img = BLANK.copy()
    wide_eye(img, LX - 10, EYE_Y + 10, look=-6)
    wide_eye(img, RX + 10, EYE_Y + 10, look=6)
    d = ImageDraw.Draw(img)
    for cx, s in ((LX - 10, 1), (RX + 10, -1)):
        d.line(
            [
                (cx - 85 * s, EYE_Y - 75),
                (cx - 10 * s, EYE_Y - 110),
                (cx + 75 * s, EYE_Y - 95),
            ],
            fill=HAIR,
            width=30,
            joint="curve",
        )
    img.alpha_composite(layer(moustache_mask(MID, EYE_Y + 145, w=560, h=150), HAIR))
    d.arc(
        [MID - 55, EYE_Y + 235, MID + 55, EYE_Y + 290],
        20,
        160,
        fill=(150, 60, 50, 255),
        width=16,
    )
    return img


def stache_for_whiskers():
    """B: the classic meow eyes; the whiskers become Nando's big moustache."""
    img = NO_WHISKERS.copy()
    n.meow_eyes(img)
    d = ImageDraw.Draw(img)
    for cx in (LX, RX):
        d.arc(
            [cx - 80, EYE_Y - 150, cx + 80, EYE_Y - 40], 200, 340, fill=HAIR, width=30
        )
    img.alpha_composite(layer(moustache_mask(MID, EYE_Y + 130, w=620, h=160), HAIR))
    return img


def photo_features():
    """C: Nando's real eyes and moustache, keyed out of the photo onto the blob."""
    img = NO_WHISKERS.copy()
    for (x0, x1), cx in (((6, 44), LX - 15), ((81, 119), RX + 15)):
        paste_c(img, keyed((x0, 14, x1, 42), 6.0, not_skin, 14), cx, EYE_Y + 5)
    paste_c(img, keyed((8, 76, 120, 112), 5.8, lambda a: dark(a, 112), 16), MID, EYE_Y + 205)
    return img


def tinted():
    """D: the whole photo recoloured into meow yellow inside the blob."""
    shape = np.asarray(BLANK.getchannel("A")).astype(float)
    ph = photo().convert("RGB").resize((1100, 1100), Image.LANCZOS)
    base = Image.new("RGB", (S, S), (0, 0, 0))
    base.paste(ph, ((S - 1100) // 2, 120))
    lum = np.asarray(base.convert("L")).astype(float)
    stops = [
        (0, (45, 32, 25)),
        (75, (80, 50, 28)),
        (125, (245, 150, 30)),
        (170, (250, 192, 32)),
        (255, (255, 238, 160)),
    ]
    rgb = np.stack(
        [
            np.interp(lum, [s[0] for s in stops], [s[1][c] for s in stops])
            for c in range(3)
        ],
        -1,
    )
    # Above the photo (ears, crown): the blob's own yellow, blended in softly.
    w = np.zeros((S, S))
    w[:120] = 1
    from scipy.ndimage import gaussian_filter

    w = gaussian_filter(w, 30)[..., None]
    blob_rgb = np.asarray(BLANK)[..., :3].astype(float)
    rgb = rgb * (1 - w) + blob_rgb * w
    return Image.fromarray(
        np.dstack([rgb, shape]).clip(0, 255).astype(np.uint8), "RGBA"
    )


def eared_photo():
    """E: the real photo in the blob's silhouette, with yellow cat ears and whiskers."""
    return n.eared_photo()


def blob_with_real_eyes():
    """F: the meow face, Nando's real eyes, drawn moustache (the uncanny one)."""
    img = BLANK.copy()
    for (x0, x1), cx in (((6, 44), LX - 15), ((81, 119), RX + 15)):
        paste_c(img, keyed((x0, 14, x1, 42), 6.0, not_skin, 14), cx, EYE_Y + 5)
    img.alpha_composite(layer(moustache_mask(MID, EYE_Y + 145, w=560, h=150), HAIR))
    return img


if __name__ == "__main__":
    if len(sys.argv) > 1:
        n.OUT = Path(sys.argv[1])
    for fn, name in (
        (drawn, "a-drawn"),
        (stache_for_whiskers, "b-stache"),
        (photo_features, "c-photo-features"),
        (tinted, "d-tinted"),
        (eared_photo, "e-eared-photo"),
        (blob_with_real_eyes, "f-real-eyes"),
    ):
        save(fn(), name)
