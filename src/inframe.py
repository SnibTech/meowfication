"""InFrame meows from the product branding: lens (Lens favicon), portal (InFrame mark), proposal."""

import sys
from pathlib import Path

from meowlib import S, blank_mask, face_height, paint, save
from PIL import Image, ImageDraw
from scenes import LINE, WHITE, Face, canvas, check, fit, left_face, outlined, rot

NAVY = (34, 47, 62, 255)
AMBER = (239, 185, 33, 255)
RUST = (140, 48, 20, 255)
GREEN = (46, 160, 90, 255)
MARK = [
    (1920, 0),
    (1920, 1913),
    (1692.32, 1913),
    (1692.32, 227.657),
    (227.681, 227.657),
    (227.681, 1685.34),
    (1349.1, 1685.34),
    (1349.1, 1913),
    (0, 1913),
    (0, 0),
]


def inframe_mark(x0, y0, size):
    k = size / 1920
    return [(x0 + x * k, y0 + y * k) for x, y in MARK]


def app_square(img, colour, pad=40):
    m = blank_mask()
    ImageDraw.Draw(m).rounded_rectangle(
        [pad, pad, S - pad, S - pad], round((S - 2 * pad) * 7 / 32), fill=255
    )
    paint(img, m, colour)


def centred_face(img, fw, cy):
    f = Face(fw, (S - fw) // 2, round(cy + face_height(fw) / 2))
    f.draw(img)
    return f


def lens():
    """The Lens favicon, with the meow as its amber centre."""
    img = canvas()
    pad = 40
    app_square(img, NAVY, pad)
    s = (S - 2 * pad) / 32
    p = lambda x, y: (pad + x * s, pad + y * s)  # noqa: E731
    m = blank_mask()
    d = ImageDraw.Draw(m)
    w = round(2.2 * s)
    for pts in (
        ((6.81, 13.81), (6.81, 6.81), (13.81, 6.81)),
        ((18.19, 6.81), (25.19, 6.81), (25.19, 13.81)),
        ((25.19, 18.19), (25.19, 25.19), (18.19, 25.19)),
        ((13.81, 25.19), (6.81, 25.19), (6.81, 18.19)),
    ):
        q = [p(*pt) for pt in pts]
        d.line(q, fill=255, width=w, joint="curve")
        for c in (q[0], q[-1], q[1]):
            d.ellipse(
                [c[0] - w / 2, c[1] - w / 2, c[0] + w / 2, c[1] + w / 2], fill=255
            )
    paint(img, m, WHITE)
    centred_face(img, 400, 525)
    return img


def portal():
    """The InFrame app icon, with the meow sitting inside the mark's frame."""
    img = canvas()
    app_square(img, RUST)
    size, x0, y0 = 700, (S - 700) / 2, (S - 700) / 2 + 10
    m = blank_mask()
    ImageDraw.Draw(m).polygon(inframe_mark(x0, y0, size), fill=255)
    paint(img, m, WHITE)
    k = size / 1920
    inner_bottom = y0 + 1685.34 * k
    fw = 470
    Face(fw, round(x0 + 227.681 * k + 30), round(inner_bottom - 8)).draw(img)
    return img


def proposal():
    """The meow presenting an InFrame proposal, ready to accept."""
    img = canvas()
    left_face(img, fw=600)
    box, c, ang = (560, 230, 990, 900), (775, 565), -5
    doc = blank_mask()
    ImageDraw.Draw(doc).rounded_rectangle(box, 30, fill=255)
    doc = rot(doc, ang, c)
    outlined(img, doc, WHITE)
    head = blank_mask()
    ImageDraw.Draw(head).rectangle([0, 0, S, 380], fill=255)
    head = Image.fromarray(
        __import__("numpy").minimum(
            __import__("numpy").asarray(rot(head, ang, c)),
            __import__("numpy").asarray(doc),
        )
    )
    paint(img, head, RUST)
    mk = blank_mask()
    ImageDraw.Draw(mk).polygon(inframe_mark(605, 270, 80), fill=255)
    paint(img, rot(mk, ang, c), WHITE)
    rows = blank_mask()
    rd = ImageDraw.Draw(rows)
    rd.rounded_rectangle([715, 290, 930, 316], 13, fill=255)
    for i, w in enumerate((330, 260, 330, 200)):
        y = 430 + i * 70
        rd.rounded_rectangle([610, y, 610 + w, y + 24], 12, fill=255)
    paint(img, rot(rows, ang, c), LINE)
    btn = blank_mask()
    ImageDraw.Draw(btn).rounded_rectangle([640, 760, 930, 850], 45, fill=255)
    paint(img, rot(btn, ang, c), GREEN)
    tick = canvas()
    check(ImageDraw.Draw(tick), (785, 805), 30, WHITE, 16)
    img.alpha_composite(tick.rotate(ang, center=c, resample=Image.BICUBIC))
    return img


ALL = {"lens": lens, "portal": portal, "proposal": proposal}

if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(exist_ok=True)
    for name in sys.argv[2:] or ALL:
        img = fit(ALL[name]())
        img.save(out / f"{name}-1024.png")
        save(img, out / f"{name}.png")
