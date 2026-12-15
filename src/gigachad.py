"""meow-chad, gigachad style: a monochrome meow with slicked hair, a beard, a big grin and huge shoulders.

An original cartoon of the meme's archetype, drawn from shapes, not from any photo.
"""

import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

from meowlib import FACE_SRC, blank_mask, cut, paint, put, save
from scenes import canvas, fit, grow, sharp

SKIN = (200, 200, 202, 255)
SHADE = (150, 150, 154, 255)
DEEP = (110, 110, 114, 255)
BEARD = (78, 78, 84, 255)
HAIR = (38, 38, 42, 255)
INK = (30, 30, 33, 255)
TEETH = (255, 255, 255, 255)


def head(fw=600):
    """The head on its own layer, in face-source units scaled by k."""
    k = fw / 876
    lay = canvas()
    sil = FACE_SRC.getchannel("A").resize((fw, round(FACE_SRC.height * k)), Image.LANCZOS)
    base = blank_mask()
    base.paste(sil, (0, 0))
    base = base.point(lambda v: 255 if v > 127 else 0)

    def P(x, y):
        return (x * k, y * k)

    def box(x0, y0, x1, y1):
        return [x0 * k, y0 * k, x1 * k, y1 * k]

    # A squarer, heavier jaw than the round meow.
    jaw = blank_mask()
    ImageDraw.Draw(jaw).rounded_rectangle(box(110, 420, 766, 860), int(150 * k), fill=255)
    sil = ImageChops.lighter(base, jaw)
    paint(lay, sil, SKIN)

    # Cheek shading down the right side, the side turned away from the light.
    shade = blank_mask()
    ImageDraw.Draw(shade).ellipse(box(700, 200, 1100, 900), fill=255)
    paint(lay, ImageChops.multiply(shade, sil), SHADE)

    # Slicked-back hair over the crown, between the ears.
    hair = blank_mask()
    ImageDraw.Draw(hair).ellipse(box(150, 40, 760, 330), fill=255)
    hair = ImageChops.multiply(hair, sil)
    cut_low = blank_mask()
    ImageDraw.Draw(cut_low).rectangle(box(0, 205, 876, 900), fill=255)
    hair = ImageChops.subtract(hair, cut_low)
    put(lay, sharp(hair, 6), HAIR, int(10 * k))
    d = ImageDraw.Draw(lay)
    for i in range(4):
        x = 260 + i * 110
        d.arc(box(x - 40, 60, x + 200, 330), 200, 260, fill=(90, 90, 96, 255), width=int(14 * k))

    # A short boxed beard: sideburns down to a full jaw and chin, with a hole for the grin.
    beard = blank_mask()
    bd = ImageDraw.Draw(beard)
    bd.rounded_rectangle(box(100, 500, 776, 900), int(220 * k), fill=255)
    bd.rounded_rectangle(box(60, 360, 150, 640), int(45 * k), fill=255)
    bd.rounded_rectangle(box(726, 360, 816, 640), int(45 * k), fill=255)
    beard = ImageChops.multiply(sharp(beard, 20), sil)
    mouth = blank_mask()
    ImageDraw.Draw(mouth).chord(box(250, 400, 630, 640), 0, 180, fill=255)
    put(lay, sharp(ImageChops.subtract(beard, grow(mouth, int(20 * k))), 6), BEARD, int(10 * k))
    put(lay, mouth, TEETH, int(12 * k))
    d = ImageDraw.Draw(lay)
    d.line([P(262, 520), P(618, 520)], fill=SHADE, width=int(10 * k))
    for x in (330, 395, 460, 525):
        d.line([P(x, 520), P(x, 565)], fill=SHADE, width=int(8 * k))
    # Heavy brows and squinting, smug eyes.
    for (ex, ey), sgn in (((247, 303), -1), ((563, 303), 1)):
        d.line([P(ex - 95, ey - 60 - 15 * sgn), P(ex + 95, ey - 60 + 15 * sgn)], fill=HAIR, width=int(46 * k))
        d.chord(box(ex - 70, ey - 40, ex + 70, ey + 40), 0, 180, fill=INK)
    a = lay.getchannel("A").point(lambda v: 255 if v > 127 else 0)
    return lay, a, k, sil.getbbox()


def body(img):
    """Neck, traps, delts and pecs, cropped by the bottom edge."""
    m = blank_mask()
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([395, 560, 640, 820], 60, fill=255)
    d.ellipse([90, 690, 940, 1200], fill=255)
    d.ellipse([-40, 760, 300, 1120], fill=255)
    d.ellipse([724, 760, 1064, 1120], fill=255)
    m = sharp(m, 12)
    paint(img, m, SKIN)
    sh = blank_mask()
    ImageDraw.Draw(sh).ellipse([760, 780, 1100, 1140], fill=255)
    paint(img, ImageChops.multiply(sh, m), SHADE)
    d = ImageDraw.Draw(img)
    # Collarbones, the pec line, the sternum and the deltoid seams.
    d.arc([250, 760, 520, 860], 200, 330, fill=DEEP, width=18)
    d.arc([504, 760, 774, 860], 210, 340, fill=DEEP, width=18)
    d.arc([170, 840, 510, 1100], 20, 160, fill=DEEP, width=22)
    d.arc([514, 840, 854, 1100], 20, 160, fill=DEEP, width=22)
    d.line([(512, 900), (512, 1024)], fill=DEEP, width=18)
    d.arc([50, 800, 290, 1100], 290, 20, fill=DEEP, width=18)
    d.arc([734, 800, 974, 1100], 160, 250, fill=DEEP, width=18)


def gigachad():
    img = canvas()
    body(img)
    fw = 680
    lay, a, k, _ = head(fw)
    angle = 7  # chin up, turned to the light
    w, h = fw, round(FACE_SRC.height * k)
    lay = lay.rotate(angle, center=(w / 2, h / 2), resample=Image.BICUBIC)
    a = lay.getchannel("A").point(lambda v: 255 if v > 127 else 0)
    ox, oy = 172, 14
    placed = canvas()
    placed.alpha_composite(lay, (ox, oy))
    pa = blank_mask()
    pa.paste(a, (ox, oy))
    cut(img, pa, 18)
    img.alpha_composite(placed)
    return img


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "out-chad"
    out.mkdir(parents=True, exist_ok=True)
    img = fit(gigachad())
    img.save(out / "meow-chad-1024.png")
    save(img, out / "meow-chad.png")
