"""meow-insurance and meow-insurer, in the same family as meow-broker (classic meow face)."""

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import kalyan as k
from kalyan import DARK, grow, layer_p
from tech import EY, EYES, MX, L, Q, R, Z, mask, put

WHITE = (255, 255, 255, 255)
BLUE = (52, 120, 210, 255)
BLUE_DARK = (30, 80, 160, 255)


def classic_face():
    face = k.classic_face()
    big = Image.new("RGBA", (Q, Q), (0, 0, 0, 0))
    big.alpha_composite(k.on_head_canvas(face), (Z, Z))
    return big


def insurance():
    """Insurance: the meow safe and dry under a big blue umbrella."""
    img = classic_face()
    top = np.nonzero(np.asarray(img.getchannel("A")) > 127)[0].min()
    # Raindrops falling either side.
    rain = mask()
    rd = ImageDraw.Draw(rain)
    for x, y in (
        (L - 90, EY + 60),
        (L - 30, EY + 330),
        (R + 90, EY + 120),
        (R + 40, EY + 380),
    ):
        rd.ellipse([x - 26, y, x + 26, y + 60], fill=255)
        rd.polygon([(x - 24, y + 22), (x, y - 40), (x + 24, y + 22)], fill=255)
    put(img, rain, (110, 170, 235, 255), gap=10)
    # The canopy: a half-disc with scalloped edge, and a handle down the side.
    cy = top + 40
    canopy = mask()
    cd = ImageDraw.Draw(canopy)
    rx = (R - L) / 2 + 200
    cd.pieslice([MX - rx, cy - 380, MX + rx, cy + 380], 180, 360, fill=255)
    for i in range(4):
        x0 = MX - rx + i * (2 * rx / 4)
        cd.ellipse([x0, cy - 70, x0 + 2 * rx / 4, cy + 70], fill=0)
    cd.rectangle([0, cy, Q, Q], fill=0)
    handle = mask()
    hd = ImageDraw.Draw(handle)
    hd.line([(MX, cy - 380), (MX, cy - 440)], fill=255, width=34)
    put(img, canopy, BLUE, gap=16)
    d = ImageDraw.Draw(img)
    for i in (1, 3):
        x = MX - rx + i * (2 * rx / 4)
        d.line([(MX, cy - 370), (x, cy - 40)], fill=BLUE_DARK, width=16)
    return img


def insurer():
    """Insurer: the underwriter in round glasses, holding a sealed policy."""
    img = classic_face()
    d = ImageDraw.Draw(img)
    for cx in EYES:
        d.ellipse([cx - 100, EY - 100, cx + 100, EY + 100], outline=DARK, width=20)
    d.line([(EYES[0] + 100, EY - 15), (EYES[1] - 100, EY - 15)], fill=DARK, width=18)
    # The policy: a paper with lines and a red ribbon seal, held in front.
    px0, py0, px1, py1 = R - 330, EY + 180, R + 170, EY + 620
    paper = mask()
    ImageDraw.Draw(paper).rounded_rectangle([px0, py0, px1, py1], 30, fill=255)
    paper = paper.rotate(-8, center=((px0 + px1) / 2, (py0 + py1) / 2))
    put(img, grow(paper, 10), (170, 176, 188, 255), gap=12)
    img.alpha_composite(layer_p(paper, WHITE))
    lines = Image.new("RGBA", (Q, Q), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lines)
    for i, w in enumerate((380, 330, 380, 250)):
        y = py0 + 70 + i * 70
        ld.rounded_rectangle(
            [px0 + 50, y, px0 + 50 + w, y + 22], 11, fill=(150, 160, 178, 255)
        )
    img.alpha_composite(lines.rotate(-8, center=((px0 + px1) / 2, (py0 + py1) / 2)))
    sx, sy = px1 - 110, py1 - 90
    seal = mask()
    sd = ImageDraw.Draw(seal)
    sd.polygon([(sx - 50, sy + 20), (sx - 85, sy + 170), (sx - 20, sy + 130)], fill=255)
    sd.polygon([(sx + 50, sy + 20), (sx + 85, sy + 170), (sx + 20, sy + 130)], fill=255)
    pts = []
    for i in range(24):
        r = 95 if i % 2 == 0 else 80
        t = math.pi * 2 * i / 24
        pts.append((sx + r * math.cos(t), sy + r * math.sin(t)))
    sd.polygon(pts, fill=255)
    put(img, seal, (200, 35, 45, 255), gap=10)
    d = ImageDraw.Draw(img)
    d.ellipse(
        [sx - 50, sy - 50, sx + 50, sy + 50], outline=(250, 190, 190, 255), width=10
    )
    return img


ALL = {"insurance": insurance, "insurer": insurer}

if __name__ == "__main__":
    k.OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else k.HERE / "out-ins"
    k.OUT.mkdir(parents=True, exist_ok=True)
    for name in sys.argv[2:] or ALL:
        k.save(ALL[name](), name)
