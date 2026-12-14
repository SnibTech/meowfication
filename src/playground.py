"""meow-engineer-playground: the meow playing in a sandbox, with a code-flag sandcastle."""

import sys
from pathlib import Path

from PIL import ImageDraw

from meowlib import blank_mask, paint, put, save
from scenes import INK, WHITE, Face, canvas, fit, sharp, text_mask

SAND = (238, 205, 140, 255)
SAND_DARK = (214, 176, 108, 255)
WOOD = (176, 112, 62, 255)
WOOD_DARK = (138, 84, 44, 255)
BUCKET = (226, 64, 72, 255)
SPADE = (52, 120, 210, 255)
FLAG = (46, 160, 90, 255)


def sandcastle(img):
    m = blank_mask()
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([730, 520, 1004, 860], 18, fill=255)
    for x0 in (730, 889):
        d.rounded_rectangle([x0, 400, x0 + 115, 560], 14, fill=255)
        for i in range(3):
            bx = x0 + i * 42
            d.rectangle([bx, 360, bx + 31, 410], fill=255)
    d.rounded_rectangle([817, 450, 917, 560], 14, fill=255)
    put(img, m, SAND, 16)
    d = ImageDraw.Draw(img)
    d.chord([832, 700, 902, 820], 180, 360, fill=SAND_DARK)
    d.rectangle([832, 760, 902, 860], fill=SAND_DARK)
    for x, y in ((775, 470), (945, 470)):
        d.rounded_rectangle([x - 14, y - 26, x + 14, y + 26], 14, fill=SAND_DARK)
    # Flag pole and a "</>" flag.
    d.line([(867, 450), (867, 170)], fill=INK, width=14)
    flag = blank_mask()
    ImageDraw.Draw(flag).polygon([(874, 175), (1010, 225), (874, 275)], fill=255)
    put(img, flag, FLAG, 10)
    paint(img, text_mask("</>", 38, (918, 226)), WHITE)


def bucket(img):
    m = blank_mask()
    d = ImageDraw.Draw(m)
    d.polygon([(20, 560), (250, 560), (222, 850), (48, 850)], fill=255)
    put(img, m, BUCKET, 16)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([12, 545, 258, 590], 20, fill=(196, 44, 54, 255))
    d.arc([55, 420, 215, 660], 200, 340, fill=INK, width=12)
    spade = blank_mask()
    sd = ImageDraw.Draw(spade)
    sd.line([(160, 560), (230, 330)], fill=255, width=28)
    sd.ellipse([180, 200, 290, 360], fill=255)
    put(img, sharp(spade, 3), SPADE, 14)


def make():
    img = canvas()
    back = blank_mask()
    ImageDraw.Draw(back).rounded_rectangle([60, 600, 964, 660], 24, fill=255)
    put(img, back, WOOD_DARK, 0)
    sand = blank_mask()
    ImageDraw.Draw(sand).polygon([(70, 650), (954, 650), (1004, 860), (20, 860)], fill=255)
    put(img, sand, SAND, 0)
    sandcastle(img)
    bucket(img)
    Face(540, 250, 880).draw(img)
    front = blank_mask()
    ImageDraw.Draw(front).rounded_rectangle([14, 820, 1010, 1010], 30, fill=255)
    put(img, front, WOOD, 16)
    d = ImageDraw.Draw(img)
    d.line([(40, 915), (984, 915)], fill=WOOD_DARK, width=12)
    for x in (62, 962):
        d.ellipse([x - 16, 852, x + 16, 884], fill=WOOD_DARK)
        d.ellipse([x - 16, 946, x + 16, 978], fill=WOOD_DARK)
    return img


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(exist_ok=True)
    img = fit(make())
    img.save(out / "engineer-playground-1024.png")
    save(img, out / "engineer-playground.png")
