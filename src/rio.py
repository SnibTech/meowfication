"""Draw meow-rio-de-janeiro: the meow blob in the Christ the Redeemer pose atop Corcovado, Sugarloaf beside."""

import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

SRC = Path(__file__).resolve().parent.parent / "assets/meow-meow.png"
OUT = Path(sys.argv[1])

S = 1024
YELLOW = (250, 193, 27, 255)
GREEN = (67, 160, 71, 255)
DARK_GREEN = (46, 125, 50, 255)
SEA = (41, 152, 216, 255)
GAP = 22


def smooth(mask: Image.Image, r: int = 18) -> Image.Image:
    return mask.filter(ImageFilter.GaussianBlur(r)).point(
        lambda v: 255 if v > 127 else 0
    )


def layer(mask: Image.Image, colour) -> Image.Image:
    im = Image.new("RGBA", (S, S), colour)
    im.putalpha(mask)
    return im


def cut(img: Image.Image, mask: Image.Image) -> None:
    """Erase a transparent gap around what goes on top, as the meow set does."""
    gap = mask.filter(ImageFilter.MaxFilter(GAP * 2 + 1))
    img.putalpha(ImageChops.subtract(img.getchannel("A"), gap))


face_src = Image.open(SRC).convert("RGBA")
FW = 560
face = face_src.resize(
    (FW, round(face_src.height * FW / face_src.width)), Image.LANCZOS
)
FH = face.height
FX, FY = (S - FW) // 2, 60

img = Image.new("RGBA", (S, S), (0, 0, 0, 0))

# Sugarloaf behind, Corcovado in front of it, then the bay along the bottom.
sugar = Image.new("L", (S, S), 0)
ImageDraw.Draw(sugar).ellipse([800, 600, 1000, 1150], fill=255)
ImageDraw.Draw(sugar).rectangle([0, 930, S, S], fill=0)
sugar = smooth(sugar, 8)
img.alpha_composite(layer(sugar, DARK_GREEN))

hill = Image.new("L", (S, S), 0)
ImageDraw.Draw(hill).polygon(
    [(90, 960), (450, 500), (574, 500), (930, 960)], fill=255
)
hill = smooth(hill, 30)
ImageDraw.Draw(hill).rectangle([0, 940, S, S], fill=0)
hill = smooth(hill, 6)
cut(img, hill)
img.alpha_composite(layer(hill, GREEN))

sea = Image.new("L", (S, S), 0)
ImageDraw.Draw(sea).rounded_rectangle([30, 900, 994, 1000], radius=50, fill=255)
cut(img, sea)
img.alpha_composite(layer(sea, SEA))

# Arms straight out, behind the head.
arms = Image.new("L", (S, S), 0)
ay = FY + round(FH * 0.64)
ImageDraw.Draw(arms).rounded_rectangle(
    [28, ay - 62, S - 28, ay + 62], radius=62, fill=255
)
cut(img, arms)
img.alpha_composite(layer(arms, YELLOW))

face_layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
face_layer.alpha_composite(face, (FX, FY))
face_mask = face_layer.getchannel("A").point(lambda v: 255 if v > 127 else 0)
cut(img, face_mask)
img.alpha_composite(face_layer)

bbox = img.getchannel("A").getbbox()
print("bbox", bbox)
img.save(OUT.with_suffix(".big.png"))
img.resize((128, 128), Image.LANCZOS).save(OUT, optimize=True)
print(OUT, OUT.stat().st_size, "bytes")
