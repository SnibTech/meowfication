"""Coloured gigachad meows: a three-quarter, chin-up meow with slicked hair, a full beard, a big grin and huge shoulders.

An original cartoon of the meme's archetype, drawn from shapes, not from any photo.
Run: gigachad2.py <out-dir> [names]
"""

import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

from meowlib import FACE_SRC, blank_mask, cut, paint, put, save
from scenes import canvas, fit, grow, sharp

TAN = {
    "skin": (226, 168, 122, 255),
    "shade": (196, 132, 92, 255),
    "deep": (156, 96, 62, 255),
    "light": (240, 192, 150, 255),
    "beard": (112, 70, 42, 255),
    "beard_hi": (146, 96, 60, 255),
    "hair": (58, 38, 26, 255),
    "hair_hi": (112, 80, 56, 255),
    "ink": (48, 32, 24, 255),
    "ear": (236, 146, 132, 255),
}
MEOW = {
    "skin": (250, 192, 32, 255),
    "shade": (238, 150, 26, 255),
    "deep": (206, 116, 22, 255),
    "light": (255, 218, 96, 255),
    "beard": (124, 74, 34, 255),
    "beard_hi": (160, 104, 52, 255),
    "hair": (70, 44, 24, 255),
    "hair_hi": (128, 88, 50, 255),
    "ink": (52, 50, 45, 255),
    "ear": (246, 140, 110, 255),
}
TEETH = (255, 255, 255, 255)
DX = 55  # features shifted right: the head is turned three-quarters to the right


def head(c, fw):
    k = fw / 876
    lay = canvas()
    s = FACE_SRC.getchannel("A").resize((fw, round(FACE_SRC.height * k)), Image.LANCZOS)
    sil = blank_mask()
    sil.paste(s, (0, 0))

    def P(x, y):
        return ((x + DX) * k, y * k)

    def box(x0, y0, x1, y1, shift=True):
        dx = DX if shift else 0
        return [(x0 + dx) * k, y0 * k, (x1 + dx) * k, y1 * k]

    jaw = blank_mask()
    ImageDraw.Draw(jaw).rounded_rectangle(box(110, 420, 766, 860, False), int(150 * k), fill=255)
    sil = ImageChops.lighter(sil.point(lambda v: 255 if v > 127 else 0), jaw)
    paint(lay, sil, c["skin"])

    # Light from the right: the far (left) side of the face falls into shade.
    sh = blank_mask()
    ImageDraw.Draw(sh).ellipse(box(-420, 150, 170, 950, False), fill=255)
    paint(lay, ImageChops.multiply(sh, sil), c["shade"])
    # Inner ears.
    ears = blank_mask()
    ed = ImageDraw.Draw(ears)
    ed.polygon([(90 * k, 70 * k), (110 * k, 230 * k), (220 * k, 150 * k)], fill=255)
    ed.polygon([(790 * k, 50 * k), (770 * k, 220 * k), (660 * k, 140 * k)], fill=255)
    put(lay, sharp(ears, 6), c["ear"], int(10 * k))

    # Slicked-back hair over the crown.
    hair = blank_mask()
    ImageDraw.Draw(hair).ellipse(box(140, 30, 790, 330, False), fill=255)
    hair = ImageChops.multiply(hair, sil)
    low = blank_mask()
    ImageDraw.Draw(low).polygon([(0, 215 * k), (fw, 185 * k), (fw, fw), (0, fw)], fill=255)
    put(lay, sharp(ImageChops.subtract(hair, low), 6), c["hair"], int(10 * k))
    d = ImageDraw.Draw(lay)
    for i in range(4):
        x = 250 + i * 120
        d.arc(box(x - 60, 50, x + 200, 360, False), 205, 262, fill=c["hair_hi"], width=int(16 * k))

    # Full beard from the sideburns down, with an opening for the grin.
    beard = blank_mask()
    bd = ImageDraw.Draw(beard)
    bd.rounded_rectangle(box(80, 480, 800, 910, False), int(230 * k), fill=255)
    bd.rounded_rectangle(box(50, 340, 150, 640, False), int(50 * k), fill=255)
    bd.rounded_rectangle(box(736, 330, 826, 620, False), int(45 * k), fill=255)
    beard = ImageChops.multiply(sharp(beard, 22), sil)
    mouth = blank_mask()
    ImageDraw.Draw(mouth).chord(box(250, 390, 620, 630), 0, 180, fill=255)
    put(lay, sharp(ImageChops.subtract(beard, grow(mouth, int(22 * k))), 6), c["beard"], int(10 * k))
    d = ImageDraw.Draw(lay)
    for x, y, t in ((170, 560, -1), (260, 680, -1), (390, 750, 0), (520, 690, 1), (660, 600, 1)):
        d.line([P(x, y), P(x + 25 * t, y + 80)], fill=c["beard_hi"], width=int(16 * k))
    put(lay, mouth, TEETH, int(12 * k))
    d.line([P(262, 510), P(608, 510)], fill=(220, 210, 205, 255), width=int(10 * k))
    # Moustache over the grin.
    st = blank_mask()
    ImageDraw.Draw(st).line(
        [P(230, 460), P(300, 410), P(435, 400), P(570, 410), P(640, 460)], fill=255, width=int(56 * k), joint="curve"
    )
    put(lay, sharp(st, 8), c["beard"], int(8 * k))

    # Smiling squint and heavy, arched brows.
    for ex, ey in ((247, 303), (563, 303)):
        d.arc(box(ex - 70, ey - 30, ex + 70, ey + 70), 200, 340, fill=c["ink"], width=int(26 * k))
        d.arc(box(ex - 100, ey - 120, ex + 100, ey + 10), 205, 335, fill=c["hair"], width=int(40 * k))
    # Laugh lines under the eyes.
    for ex in (247, 563):
        d.arc(box(ex - 50, 330, ex + 50, 390), 20, 160, fill=c["deep"], width=int(10 * k))
    return lay


def body(img, c):
    m = blank_mask()
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([400, 540, 650, 820], 60, fill=255)
    d.ellipse([90, 690, 940, 1200], fill=255)
    d.ellipse([-40, 760, 300, 1120], fill=255)
    d.ellipse([724, 760, 1064, 1120], fill=255)
    m = sharp(m, 12)
    paint(img, m, c["skin"])
    sh = blank_mask()
    ImageDraw.Draw(sh).ellipse([-200, 700, 330, 1200], fill=255)
    paint(img, ImageChops.multiply(sh, m), c["shade"])
    d = ImageDraw.Draw(img)
    deep = c["deep"]
    # A little chest hair over the sternum.
    for x, y, t in ((470, 930, -1), (512, 960, 0), (554, 930, 1), (490, 1000, -1), (534, 1000, 1), (512, 900, 0)):
        d.line([(x, y), (x + 14 * t, y + 34)], fill=c["beard_hi"], width=10)
    d.line([(450, 560), (470, 760)], fill=deep, width=16)
    d.line([(610, 560), (590, 760)], fill=deep, width=16)
    d.arc([250, 760, 520, 860], 200, 330, fill=deep, width=18)
    d.arc([504, 760, 774, 860], 210, 340, fill=deep, width=18)
    d.arc([170, 840, 510, 1100], 20, 160, fill=deep, width=22)
    d.arc([514, 840, 854, 1100], 20, 160, fill=deep, width=22)
    d.arc([50, 800, 290, 1100], 290, 20, fill=deep, width=18)
    d.arc([734, 800, 974, 1100], 160, 250, fill=deep, width=18)


def gigachad(c):
    img = canvas()
    body(img, c)
    fw = 680
    lay = head(c, fw)
    h = round(FACE_SRC.height * fw / 876)
    lay = lay.rotate(8, center=(fw / 2, h / 2), resample=Image.BICUBIC)  # chin up, towards the light
    a = lay.getchannel("A").point(lambda v: 255 if v > 127 else 0)
    ox, oy = 180, 12
    pa = blank_mask()
    pa.paste(a, (ox, oy))
    cut(img, pa, 18)
    placed = canvas()
    placed.alpha_composite(lay, (ox, oy))
    img.alpha_composite(placed)
    return img


ALL = {"meow-chad-gold": MEOW, "meow-chad-tan": TAN}  # gold is the one in Slack

if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "out-chad"
    out.mkdir(parents=True, exist_ok=True)
    for name in sys.argv[2:] or ALL:
        img = fit(gigachad(ALL[name]))
        img.save(out / f"{name}-1024.png")
        save(img, out / f"{name}.png")
