"""Shared drawing helpers for the meow scene emoji: flat shapes separated by transparent gaps."""

from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

S = 1024
SRC = Path(__file__).resolve().parent.parent / "assets/meow-meow.png"
GAP = 20
FACE_SRC = Image.open(SRC).convert("RGBA")
# Landmarks across the scripts are measured on the 876 px wide face that emoji.gg serves.
if FACE_SRC.width != 876:
    FACE_SRC = FACE_SRC.resize((876, round(FACE_SRC.height * 876 / FACE_SRC.width)), Image.LANCZOS)
# The source carries near-invisible pixels across its whole box; they tint solid backgrounds.
FACE_SRC.putalpha(FACE_SRC.getchannel("A").point(lambda v: 0 if v < 24 else v))


def blank_mask() -> Image.Image:
    return Image.new("L", (S, S), 0)


def layer(mask: Image.Image, colour) -> Image.Image:
    im = Image.new("RGBA", (S, S), colour)
    im.putalpha(mask)
    return im


def cut(img: Image.Image, mask: Image.Image, gap: int = GAP) -> None:
    grown = mask.filter(ImageFilter.MaxFilter(gap * 2 + 1))
    img.putalpha(ImageChops.subtract(img.getchannel("A"), grown))


def put(img: Image.Image, mask: Image.Image, colour, gap: int = GAP) -> None:
    cut(img, mask, gap)
    img.alpha_composite(layer(mask, colour))


def paint(img: Image.Image, mask: Image.Image, colour) -> None:
    img.alpha_composite(layer(mask, colour))


def lines(within: Image.Image, segs, width: int) -> Image.Image:
    m = blank_mask()
    d = ImageDraw.Draw(m)
    for seg in segs:
        d.line(seg, fill=255, width=width)
    return ImageChops.multiply(m, within)


def face(img: Image.Image, fw: int, fx: int, fy: int) -> tuple[Image.Image, int]:
    """Place the meow face on top, with its gap; returns its mask and height."""
    f = FACE_SRC.resize(
        (fw, round(FACE_SRC.height * fw / FACE_SRC.width)), Image.LANCZOS
    )
    fl = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    fl.alpha_composite(f, (fx, fy))
    mask = fl.getchannel("A").point(lambda v: 255 if v > 127 else 0)
    cut(img, mask)
    img.alpha_composite(fl)
    return mask, f.height


def face_height(fw: int) -> int:
    return round(FACE_SRC.height * fw / FACE_SRC.width)


def save(img: Image.Image, out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    img.resize((128, 128), Image.LANCZOS).save(out, optimize=True)
    print(out.name, img.getchannel("A").getbbox(), out.stat().st_size, "bytes")
