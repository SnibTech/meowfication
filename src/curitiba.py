"""Draw meow-curitiba: the meow blob in a scarf before the Jardim Botanico greenhouse, beside an araucaria."""

import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

SRC = Path(__file__).resolve().parent.parent / "assets/meow-meow.png"
OUT = Path(sys.argv[1])

S = 1024
GLASS = (200, 232, 242, 255)
FRAME = (78, 132, 160, 255)
PINE = (46, 110, 58, 255)
TRUNK = (121, 85, 61, 255)
SCARF = (214, 64, 64, 255)
SCARF_STRIPE = (255, 255, 255, 255)
GAP = 20


def layer(mask: Image.Image, colour) -> Image.Image:
    im = Image.new("RGBA", (S, S), colour)
    im.putalpha(mask)
    return im


def cut(img: Image.Image, mask: Image.Image, gap: int = GAP) -> None:
    """Erase a transparent gap around what goes on top, as the meow set does."""
    grown = mask.filter(ImageFilter.MaxFilter(gap * 2 + 1))
    img.putalpha(ImageChops.subtract(img.getchannel("A"), grown))


def put(img: Image.Image, mask: Image.Image, colour, gap: int = GAP) -> None:
    cut(img, mask, gap)
    img.alpha_composite(layer(mask, colour))


img = Image.new("RGBA", (S, S), (0, 0, 0, 0))

# Greenhouse: domed centre with two gabled wings, glass panes in a steel frame.
OX = 40
gh = Image.new("L", (S, S), 0)
d = ImageDraw.Draw(gh)
d.rectangle([370 + OX, 300, 654 + OX, 820], fill=255)
d.ellipse([370 + OX, 130, 654 + OX, 430], fill=255)
d.rectangle([497 + OX, 70, 527 + OX, 150], fill=255)
d.polygon([(170 + OX, 500), (275 + OX, 400), (380 + OX, 500), (380 + OX, 820), (170 + OX, 820)], fill=255)
d.polygon([(644 + OX, 500), (749 + OX, 400), (854 + OX, 500), (854 + OX, 820), (644 + OX, 820)], fill=255)
glass = gh.filter(ImageFilter.MinFilter(29))
fd = ImageDraw.Draw(glass)
for x in (440, 512, 584):
    fd.line([(x + OX, 140), (x + OX, 820)], fill=0, width=14)
fd.line([(370 + OX, 290), (654 + OX, 290)], fill=0, width=14)
fd.line([(170 + OX, 640), (854 + OX, 640)], fill=0, width=14)
for x in (240, 310, 714, 784):
    fd.line([(x + OX, 400), (x + OX, 820)], fill=0, width=14)
img.alpha_composite(layer(gh, FRAME))
img.alpha_composite(layer(glass, GLASS))

# Araucaria on the left: tall trunk, flat-topped crown in two tiers.
pine_trunk = Image.new("L", (S, S), 0)
ImageDraw.Draw(pine_trunk).rounded_rectangle([118, 330, 156, 960], radius=19, fill=255)
put(img, pine_trunk, TRUNK, 14)
crown = Image.new("L", (S, S), 0)
cd = ImageDraw.Draw(crown)
cd.chord([10, 200, 264, 400], 0, 180, fill=255)
cd.chord([40, 320, 234, 470], 0, 180, fill=255)
put(img, crown, PINE, 14)

# The cat, front right, sitting on the bottom edge.
face_src = Image.open(SRC).convert("RGBA")
FW = 500
face = face_src.resize(
    (FW, round(face_src.height * FW / face_src.width)), Image.LANCZOS
)
FH = face.height
FX, FY = S - FW - 30, S - FH - 30
face_layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
face_layer.alpha_composite(face, (FX, FY))
face_mask = face_layer.getchannel("A").point(lambda v: 255 if v > 127 else 0)
cut(img, face_mask)
img.alpha_composite(face_layer)

# Scarf hugging the bottom of the blob, one end hanging; Curitiba is the cold capital.
band = Image.new("L", (S, S), 0)
ImageDraw.Draw(band).rectangle([0, FY + round(FH * 0.80), S, FY + round(FH * 0.97)], fill=255)
scarf = ImageChops.multiply(band, face_mask)
tail = Image.new("L", (S, S), 0)
ty = FY + round(FH * 0.80)
ImageDraw.Draw(tail).rounded_rectangle([FX + 70, ty, FX + 170, ty + 105], radius=36, fill=255)
img.alpha_composite(layer(scarf, SCARF))
put(img, tail, SCARF, 12)
stripes = Image.new("L", (S, S), 0)
st = ImageDraw.Draw(stripes)
for x in (FX + 150, FX + 250, FX + 350, FX + 450):
    st.line([(x, ty), (x - 40, ty + 200)], fill=255, width=22)
img.alpha_composite(layer(ImageChops.multiply(stripes, scarf), SCARF_STRIPE))
tstripes = Image.new("L", (S, S), 0)
for y in (ty + 62, ty + 86):
    ImageDraw.Draw(tstripes).line([(FX + 60, y), (FX + 180, y)], fill=255, width=14)
img.alpha_composite(layer(ImageChops.multiply(tstripes, tail), SCARF_STRIPE))

print("bbox", img.getchannel("A").getbbox())
img.resize((128, 128), Image.LANCZOS).save(OUT, optimize=True)
print(OUT, OUT.stat().st_size, "bytes")
