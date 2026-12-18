"""meow-overthinking: the meow looks up at a thought cloud packed with turning gears and question marks."""

import math
import sys
from pathlib import Path

from PIL import ImageDraw

from meowlib import blank_mask, paint, put, save
from scenes import INK, RED, WHITE, canvas, disc, fit, grow, left_face, rot, text_mask

FACE_YELLOW = (250, 190, 32, 255)
RIM = (170, 176, 188, 255)


def gear(c, r, teeth, turn):
    """A gear mask: square teeth around a hub with a hole."""
    pts = []
    for i in range(teeth * 4):
        a = math.tau * (i / (teeth * 4) + turn / teeth)
        rr = r if i % 4 in (1, 2) else r * 0.78
        pts.append((c[0] + rr * math.cos(a), c[1] + rr * math.sin(a)))
    m = blank_mask()
    d = ImageDraw.Draw(m)
    d.polygon(pts, fill=255)
    d.ellipse([c[0] - r * 0.28, c[1] - r * 0.28, c[0] + r * 0.28, c[1] + r * 0.28], fill=0)
    return m


def overthinking(t=0.0):
    """t in [0, 1) turns the gears one tooth each way; t=0 is the still."""
    img = canvas()
    cloud = blank_mask()
    for c, r in (((610, 270), 120), ((740, 190), 145), ((880, 260), 120), ((790, 360), 130), ((640, 370), 110)):
        cloud.paste(255, mask=disc(c, r))
    for c, r in (((585, 545), 30), ((640, 480), 44)):
        cloud.paste(255, mask=disc(c, r))
    put(img, grow(cloud, 12), RIM, 0)
    paint(img, cloud, WHITE)
    put(img, gear((700, 280), 115, 10, t), (110, 118, 140, 255), 8)
    put(img, gear((855, 330), 72, 7, -t), (240, 140, 40, 255), 8)
    q = text_mask("?", 120, (850, 175), 12)
    put(img, q, RED, 8)
    q2 = text_mask("?", 90, (600, 340), -15)
    put(img, q2, RED, 8)

    f = left_face(img, fw=580)
    d = ImageDraw.Draw(img)
    # White eyes looking up and to the right, at the cloud.
    for x, y in f.eyes:
        r = 66 * f.k
        d.ellipse([x - r - 7, y - r * 1.1 - 7, x + r + 7, y + r * 1.1 + 7], fill=INK)
        d.ellipse([x - r + 7, y - r * 1.1 + 7, x + r - 7, y + r * 1.1 - 7], fill=WHITE)
        p = 26 * f.k
        px, py = x + 22 * f.k, y - 30 * f.k
        d.ellipse([px - p, py - p, px + p, py + p], fill=INK)
    # A paw at the chin.
    m = blank_mask()
    cx, cy = f.fx + 560 * f.k, 935
    ImageDraw.Draw(m).ellipse([cx - 78, cy - 110, cx + 78, cy + 110], fill=255)
    put(img, rot(m, -35, (cx, cy)), (255, 212, 84, 255), 16)
    return img


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "out-overthinking"
    out.mkdir(parents=True, exist_ok=True)
    img = fit(overthinking())
    img.save(out / "meow-overthinking-1024.png")
    save(img, out / "meow-overthinking.png")
