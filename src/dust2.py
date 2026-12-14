"""Draw meow-dust2: the meow blob peeking over a crate before a sandstone wall and wooden double doors."""

import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

SRC = Path(__file__).resolve().parent.parent / "assets/meow-meow.png"
OUT = Path(sys.argv[1])

S = 1024
SAND = (222, 188, 128, 255)
SAND_LINE = (186, 147, 92, 255)
DOOR = (112, 72, 42, 255)
DOOR_LINE = (78, 48, 28, 255)
CRATE = (186, 132, 72, 255)
CRATE_LINE = (120, 80, 40, 255)
STENCIL = (176, 64, 44, 255)
GAP = 20
FONT = "/System/Library/Fonts/Supplemental/Arial Black.ttf"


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


def lines(mask: Image.Image, segs, width: int) -> Image.Image:
    m = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(m)
    for seg in segs:
        d.line(seg, fill=255, width=width)
    return ImageChops.multiply(m, mask)


img = Image.new("RGBA", (S, S), (0, 0, 0, 0))

# Sandstone wall with staggered block joints.
wall = Image.new("L", (S, S), 0)
ImageDraw.Draw(wall).rounded_rectangle([30, 90, 994, 960], radius=40, fill=255)
img.alpha_composite(layer(wall, SAND))
segs = []
for i, y in enumerate(range(230, 960, 140)):
    segs.append([(30, y), (994, y)])
    off = 0 if i % 2 else 120
    for x in range(off + 60, 994, 240):
        segs.append([(x, y - 140), (x, y)])
img.alpha_composite(layer(lines(wall, segs, 12), SAND_LINE))

# Stencilled site letter.
stencil = Image.new("L", (S, S), 0)
ImageDraw.Draw(stencil).text(
    (215, 250), "A", font=ImageFont.truetype(FONT, 250), fill=255, anchor="mm"
)
ImageDraw.Draw(stencil).line([(130, 250), (300, 250)], fill=0, width=14)
img.alpha_composite(layer(stencil, STENCIL))

# Wooden double doors on the right.
doors = Image.new("L", (S, S), 0)
dd = ImageDraw.Draw(doors)
dd.rectangle([600, 300, 772, 960], fill=255)
dd.rectangle([792, 300, 964, 960], fill=255)
put(img, doors, DOOR, 14)
planks = [[(x, 300), (x, 960)] for x in (657, 714, 849, 906)]
planks += [[(600, 420), (964, 420)], [(600, 820), (964, 820)]]
img.alpha_composite(layer(lines(doors, planks, 12), DOOR_LINE))

# The cat behind the crate, only its top half showing.
face_src = Image.open(SRC).convert("RGBA")
FW = 480
face = face_src.resize(
    (FW, round(face_src.height * FW / face_src.width)), Image.LANCZOS
)
FH = face.height
CRATE_TOP = 640
FX, FY = 90, CRATE_TOP - round(FH * 0.56)
face_layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
face_layer.alpha_composite(face, (FX, FY))
face_mask = face_layer.getchannel("A").point(lambda v: 255 if v > 127 else 0)
cut(img, face_mask)
img.alpha_composite(face_layer)

# Crate in front.
crate = Image.new("L", (S, S), 0)
ImageDraw.Draw(crate).rounded_rectangle([60, CRATE_TOP, 600, 1000], radius=18, fill=255)
put(img, crate, CRATE)
inner = (110, CRATE_TOP + 50, 550, 950)
frame_segs = [
    [(inner[0], inner[1]), (inner[2], inner[1])],
    [(inner[2], inner[1]), (inner[2], inner[3])],
    [(inner[2], inner[3]), (inner[0], inner[3])],
    [(inner[0], inner[3]), (inner[0], inner[1])],
    [(inner[0], inner[1]), (inner[2], inner[3])],
    [(inner[2], inner[1]), (inner[0], inner[3])],
]
img.alpha_composite(layer(lines(crate, frame_segs, 26), CRATE_LINE))

print("bbox", img.getchannel("A").getbbox())
img.resize((128, 128), Image.LANCZOS).save(OUT, optimize=True)
print(OUT, OUT.stat().st_size, "bytes")
