"""meow-milk: the meow with a milk moustache, hugging a carton of milk."""

import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

from meowlib import S, blank_mask, paint, put, save
from scenes import WHITE, Face, canvas, grow, rot, text_mask

BLUE = (62, 138, 222, 255)
DEEP = (40, 104, 186, 255)
SHADE = (222, 232, 244, 255)
RIM = (150, 170, 196, 255)
PAW = (255, 212, 84, 255)
TILT, PIVOT = -8, (800, 700)


def poly(*pts):
    m = blank_mask()
    ImageDraw.Draw(m).polygon(pts, fill=255)
    return rot(m, TILT, PIVOT)


def milk():
    img = canvas()
    f = Face(740, 10, 1004)
    f.draw(img)

    # Moustache: two humps over the mouth, dipping in the middle.
    x, y = f.fx + 0.43 * f.fw, 1004 - 0.452 * f.fw
    m = blank_mask()
    d = ImageDraw.Draw(m)
    for side in (-1, 1):
        d.ellipse([x + side * 52 - 66, y - 30, x + side * 52 + 66, y + 30], fill=255)
    paint(img, grow(m, 7), RIM)
    paint(img, m, WHITE)

    # Carton: body, side panel, gable roof and the sealed top.
    l, r, side, top, bot = 640, 880, 960, 500, 930
    body = poly((l, top), (side, top), (side, bot), (l, bot))
    roof = poly((l, top), (l + 50, 370), (side - 50, 370), (side, top))
    seal = poly((l + 50, 310), (side - 50, 310), (side - 50, 375), (l + 50, 375))
    whole = ImageChops.lighter(ImageChops.lighter(body, roof), seal)
    put(img, grow(whole, 9), RIM, 14)
    paint(img, body, WHITE)
    paint(img, poly((r, top), (side, top), (side, bot), (r, bot)), SHADE)
    paint(img, roof, BLUE)
    paint(img, poly((r, top), (side - 50, 370), (side, top)), DEEP)
    paint(img, seal, DEEP)
    paint(img, poly((l, 800), (r, 760), (r, bot), (l, bot)), BLUE)
    paint(img, poly((r, 760), (side, 790), (side, bot), (r, bot)), DEEP)
    paint(img, rot(text_mask("MILK", 78, (762, 640), 0), TILT, PIVOT), DEEP)

    paw = blank_mask()
    ImageDraw.Draw(paw).ellipse([575, 775, 745, 915], fill=255)
    put(img, rot(paw, 15, (660, 845)), PAW, 14)
    return img


def framed():
    """Square crop around the art, so the meow fills the emoji."""
    img = milk()
    x0, y0, x1, y1 = img.getchannel("A").getbbox()
    side = max(x1 - x0, y1 - y0) + 30
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    box = (round(cx - side / 2), round(cy - side / 2), round(cx + side / 2), round(cy + side / 2))
    return img.crop(box).resize((S, S), Image.LANCZOS)


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "out-milk"
    out.mkdir(parents=True, exist_ok=True)
    img = framed()
    img.save(out / "meow-milk-1024.png")
    save(img, out / "meow-milk.png")
