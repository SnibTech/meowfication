"""meow-nando alternatives: the meow blob merged with Nando's face (wide eyes, big moustache)."""

import sys
from functools import cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter

HERE = Path(__file__).parent
OUT = HERE / "out-nando"
S = 1024
SRC = Image.open(Path(__file__).resolve().parent.parent / "assets/meow-meow.png").convert(
    "RGBA"
)
DARK = (52, 50, 45, 255)
HAIR = (58, 40, 30, 255)

# Blob placed on the canvas: width 1000, centred.
FW = 1000
K = FW / SRC.width
FX, FY = (S - FW) // 2, (S - round(SRC.height * K)) // 2


def to_canvas(x, y):
    return FX + x * K, FY + y * K


def blank_blob(whiskers: bool = True) -> Image.Image:
    """The blob with eyes and mouth painted out (normalised-convolution inpaint)."""
    a = np.asarray(SRC).astype(float)
    m = Image.new("L", SRC.size, 0)
    d = ImageDraw.Draw(m)
    for cx in (247, 563):
        d.ellipse([cx - 72, 230, cx + 72, 375], fill=255)
    d.rounded_rectangle([240, 390, 520, 530], 40, fill=255)
    if not whiskers:
        d.rectangle([70, 385, 232, 525], fill=255)
        d.rectangle([545, 385, 705, 525], fill=255)
    hole = np.asarray(m) > 0
    rgb = a[..., :3].copy()
    w = (~hole & (a[..., 3] > 250)).astype(float)
    # Each hole pixel takes the smallest-scale estimate that has enough known neighbours.
    filled = rgb.copy()
    done = ~hole
    for sigma in (8, 16, 32, 64):
        num = np.stack([gaussian_filter(rgb[..., c] * w, sigma) for c in range(3)], -1)
        den = gaussian_filter(w, sigma)
        est = num / np.maximum(den, 1e-6)[..., None]
        todo = ~done & (den > 0.05)
        filled[todo] = est[todo]
        done |= todo
    filled[~done] = est[~done]
    # A final soft blur inside the holes hides the scale seams.
    soft = np.stack([gaussian_filter(filled[..., c], 10) for c in range(3)], -1)
    filled[hole] = soft[hole]
    out = a.copy()
    out[..., :3] = filled
    blob = Image.fromarray(out.clip(0, 255).astype(np.uint8), "RGBA")
    canvas = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    canvas.alpha_composite(
        blob.resize((FW, round(SRC.height * K)), Image.LANCZOS), (FX, FY)
    )
    return canvas


def smooth_poly(pts, blur=18) -> Image.Image:
    m = Image.new("L", (S, S), 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    return m.filter(ImageFilter.GaussianBlur(blur)).point(
        lambda v: 255 if v > 127 else 0
    )


def layer(mask, colour):
    im = Image.new("RGBA", (S, S), colour)
    im.putalpha(mask)
    return im


def moustache_mask(cx, top, w=560, h=150) -> Image.Image:
    """Chevron moustache: peaks under the nose, thick in the middle, drooping tips."""
    l, r = cx - w / 2, cx + w / 2
    pts = [
        (cx, top + 18),
        (cx - 60, top),
        (cx - 170, top + 10),
        (cx - 240, top + 50),
        (l, top + h),
        (cx - 230, top + h - 30),
        (cx - 120, top + h - 50),
        (cx, top + h - 40),
        (cx + 120, top + h - 50),
        (cx + 230, top + h - 30),
        (r, top + h),
        (cx + 240, top + 50),
        (cx + 170, top + 10),
        (cx + 60, top),
    ]
    return smooth_poly(pts)


def wide_eye(img, cx, cy, look=0):
    d = ImageDraw.Draw(img)
    d.ellipse(
        [cx - 82, cy - 62, cx + 82, cy + 62],
        fill=(255, 255, 255, 255),
        outline=DARK,
        width=12,
    )
    ix = cx + look
    d.ellipse([ix - 46, cy - 46, ix + 46, cy + 46], fill=(105, 70, 45, 255))
    d.ellipse([ix - 25, cy - 25, ix + 25, cy + 25], fill=DARK)
    d.ellipse([ix + 4, cy - 30, ix + 22, cy - 12], fill=(255, 255, 255, 255))


def brows(img, y, raised=True):
    d = ImageDraw.Draw(img)
    for cx, s in ((337, -1), (697, 1)):
        lift = 30 if raised else 0
        d.line(
            [
                (cx - 80 * s * -1, y + 20),
                (cx, y - lift),
                (cx + 70 * s * -1 * -1, y + 5),
            ],
            fill=HAIR,
            width=34,
            joint="curve",
        )


def meow_eyes(img):
    """The original meow eyes, copied back onto a blank blob."""
    for cx in (247, 563):
        crop = SRC.crop((cx - 62, 240, cx + 62, 366))
        crop = crop.resize(
            (round(crop.width * K), round(crop.height * K)), Image.LANCZOS
        )
        x, y = to_canvas(cx - 62, 240)
        eye = Image.new("RGBA", crop.size, (0, 0, 0, 0))
        ca = np.asarray(crop).astype(int)
        dark = ca[..., :3].sum(-1) < 300
        arr = np.zeros_like(ca)
        arr[..., :3] = DARK[:3]
        arr[..., 3] = np.where(dark, 255, 0)
        eye = Image.fromarray(arr.astype(np.uint8), "RGBA").filter(ImageFilter.SMOOTH)
        img.alpha_composite(eye, (round(x), round(y)))


def photo_feature(box, scale, feather, key_dark=None):
    """Crop part of the photo, scale it, give it a soft elliptical (or dark-keyed) alpha."""
    crop = photo().crop(box).resize(
        (round((box[2] - box[0]) * scale), round((box[3] - box[1]) * scale)),
        Image.LANCZOS,
    )
    if key_dark is not None:
        lum = np.asarray(crop.convert("L")).astype(float)
        a = np.clip((key_dark - lum) * 5, 0, 255)
        alpha = Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))
        # Fade out at the crop's edges so no rectangle shows.
        edge = Image.new("L", crop.size, 0)
        ImageDraw.Draw(edge).ellipse([0, 0, crop.width, crop.height], fill=255)
        edge = edge.filter(ImageFilter.GaussianBlur(feather))
        alpha = Image.fromarray(np.minimum(np.asarray(alpha), np.asarray(edge)))
    else:
        alpha = Image.new("L", crop.size, 0)
        ImageDraw.Draw(alpha).ellipse(
            [feather, feather, crop.width - feather, crop.height - feather], fill=255
        )
        alpha = alpha.filter(ImageFilter.GaussianBlur(feather / 2))
    crop.putalpha(alpha)
    return crop


@cache
def photo():
    """Nando's source photo; it stays out of git."""
    return Image.open(HERE / "nando-src.png").convert("RGBA")


def save(img, name):
    OUT.mkdir(parents=True, exist_ok=True)
    img.resize((128, 128), Image.LANCZOS).save(OUT / f"{name}.png", optimize=True)
    img.save(OUT / f"{name}-1024.png")
    print(name, (OUT / f"{name}.png").stat().st_size)


BLANK = blank_blob()
EYE_Y = to_canvas(0, 303)[1]
LX, RX = to_canvas(247, 0)[0], to_canvas(563, 0)[0]
MID = (LX + RX) / 2


def drawn():
    """A: cartoon Nando: wide startled eyes, raised brows, big moustache."""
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
    m = moustache_mask(MID, EYE_Y + 145, w=560, h=150)
    img.alpha_composite(layer(m, HAIR))
    d.arc(
        [MID - 70, EYE_Y + 245, MID + 70, EYE_Y + 315],
        20,
        160,
        fill=(150, 60, 50, 255),
        width=18,
    )
    return img


def stache_only():
    """B: the classic meow, only with Nando's moustache and raised brows."""
    img = BLANK.copy()
    meow_eyes(img)
    d = ImageDraw.Draw(img)
    for cx in (LX, RX):
        d.arc(
            [cx - 80, EYE_Y - 150, cx + 80, EYE_Y - 40], 200, 340, fill=HAIR, width=30
        )
    m = moustache_mask(MID, EYE_Y + 120, w=600, h=165)
    img.alpha_composite(layer(m, HAIR))
    return img


def photo_features():
    """C: Nando's real eyes and moustache, cut from the photo onto the blob."""
    img = BLANK.copy()
    sc = 6.2
    for (x0, x1), cx in (((7, 43), LX - 15), ((82, 118), RX + 15)):
        f = photo_feature((x0, 14, x1, 40), sc, 20)
        img.alpha_composite(
            f, (round(cx - f.width / 2), round(EYE_Y - f.height / 2 + 5))
        )
    st = photo_feature((10, 78, 118, 112), 5.6, 30, key_dark=125)
    img.alpha_composite(st, (round(MID - st.width / 2), round(EYE_Y + 105)))
    return img


def gradient_map(lum, stops):
    xs = [s[0] for s in stops]
    return np.stack(
        [np.interp(lum, xs, [s[1][c] for s in stops]) for c in range(3)], -1
    )


def tinted():
    """D: the photo itself, recoloured into meow yellow and cut to the blob shape."""
    shape = np.asarray(BLANK.getchannel("A")).astype(float)
    ph = photo().convert("RGB").resize((900, 900), Image.LANCZOS)
    base = Image.new("RGB", (S, S), (0, 0, 0))
    base.paste(ph, ((S - 900) // 2, 170))
    lum = np.asarray(base.convert("L")).astype(float)
    # Stretch the face's tones so skin lands on the meow yellow.
    rgb = gradient_map(
        lum,
        [
            (0, (40, 30, 25)),
            (70, (70, 50, 30)),
            (120, (240, 140, 30)),
            (175, (250, 190, 30)),
            (255, (255, 235, 150)),
        ],
    )
    out = np.dstack([rgb, shape]).clip(0, 255).astype(np.uint8)
    img = Image.fromarray(out, "RGBA")
    # Ears and the top of the head have no photo: fill with blob yellow.
    top = Image.new("L", (S, S), 0)
    ImageDraw.Draw(top).rectangle([0, 0, S, 170], fill=255)
    top = top.filter(ImageFilter.GaussianBlur(25))
    blob_top = BLANK.copy()
    blob_top.putalpha(
        Image.fromarray(np.minimum(np.asarray(top), np.asarray(BLANK.getchannel("A"))))
    )
    img.alpha_composite(blob_top)
    return img


def eared_photo():
    """E: the real photo in the blob's silhouette, with yellow cat ears and whiskers."""
    shape = BLANK.getchannel("A")
    head = Image.new("L", (S, S), 0)
    _, hy0 = to_canvas(0, 70)
    ImageDraw.Draw(head).ellipse(
        [FX + 20, hy0, FX + FW - 20, FY + round(SRC.height * K) + 260], fill=255
    )
    head = Image.fromarray(np.minimum(np.asarray(head), np.asarray(shape)))
    ph = photo().resize((980, 980), Image.LANCZOS)
    face = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    face.alpha_composite(ph, ((S - 980) // 2, round(hy0) - 40))
    face.putalpha(
        Image.fromarray(np.minimum(np.asarray(face.getchannel("A")), np.asarray(head)))
    )
    img = BLANK.copy()
    grown = head.filter(ImageFilter.MaxFilter(41))
    img.putalpha(
        Image.fromarray(
            np.clip(
                np.asarray(img.getchannel("A")).astype(int) - np.asarray(grown), 0, 255
            ).astype(np.uint8)
        )
    )
    img.alpha_composite(face)
    d = ImageDraw.Draw(img)
    for s in (-1, 1):
        cx = MID + s * 470
        for dy in (-25, 30):
            d.line(
                [(cx, EYE_Y + 175 + dy), (cx - s * 150, EYE_Y + 190 + dy * 0.6)],
                fill=(255, 255, 255, 255),
                width=16,
            )
    return img


if __name__ == "__main__":
    if len(sys.argv) > 1:
        OUT = Path(sys.argv[1])
    for fn, name in (
        (drawn, "a-drawn"),
        (stache_only, "b-stache"),
        (photo_features, "c-photo-features"),
        (tinted, "d-tinted"),
        (eared_photo, "e-eared-photo"),
    ):
        save(fn(), name)
