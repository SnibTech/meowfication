"""meow-dog: the meow blob as a pup, with floppy ears, an eye patch, a dog nose and its tongue out."""

import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

import kalyan as k
import nando as n
import ohad
from kalyan import DARK, O, P, gap_put, grow, layer_p, on_head_canvas, smooth
from nando import EYE_Y, LX, MID, RX

EAR = (150, 92, 48, 255)
PATCH = (196, 128, 62, 255)
TONGUE = (238, 110, 130, 255)
TONGUE_LINE = (196, 70, 92, 255)
WHITE = (255, 255, 255, 255)
MX, EY = MID + O, EYE_Y + O


def dog():
    img = on_head_canvas(n.blank_blob(whiskers=False))
    a = img.getchannel("A")
    # No pointy cat ears: keep only the round head.
    img.putalpha(ImageChops.subtract(a, grow(ohad.ear_mask(a), 3)))

    # Brown patch over the right eye, clipped to the head.
    patch = Image.new("L", (P, P), 0)
    ImageDraw.Draw(patch).ellipse(
        [RX + O - 150, EY - 170, RX + O + 140, EY + 120], fill=255
    )
    img.alpha_composite(
        layer_p(ImageChops.multiply(smooth(patch, 10), img.getchannel("A")), PATCH)
    )

    d = ImageDraw.Draw(img)
    for cx in (LX + O, RX + O):
        d.ellipse([cx - 50, EY - 55, cx + 50, EY + 55], fill=DARK)
        d.ellipse([cx + 8, EY - 35, cx + 30, EY - 13], fill=WHITE)

    # Tongue hanging out of a happy "w" mouth.
    tongue = Image.new("L", (P, P), 0)
    ImageDraw.Draw(tongue).rounded_rectangle(
        [MX - 58, EY + 175, MX + 58, EY + 330], 58, fill=255
    )
    gap_put(img, tongue, TONGUE, gap=12)
    d = ImageDraw.Draw(img)
    d.line([(MX, EY + 200), (MX, EY + 285)], fill=TONGUE_LINE, width=12)
    d.line(
        [
            (MX - 110, EY + 150),
            (MX - 55, EY + 190),
            (MX, EY + 150),
            (MX + 55, EY + 190),
            (MX + 110, EY + 150),
        ],
        fill=DARK,
        width=20,
        joint="curve",
    )
    # Big dog nose.
    d.rounded_rectangle([MX - 62, EY + 70, MX + 62, EY + 150], 38, fill=DARK)
    d.ellipse([MX - 30, EY + 82, MX + 2, EY + 102], fill=(120, 116, 110, 255))

    # Floppy ears hanging from the top of the head.
    for s in (-1, 1):
        ear = Image.new("L", (P, P), 0)
        x = MX + s * 330
        pts = [
            (x - s * 40, ohad.HY0 + 20),
            (x + s * 150, ohad.HY0 + 40),
            (x + s * 175, EY + 120),
            (x + s * 110, EY + 190),
            (x + s * 20, EY + 120),
            (x - s * 70, ohad.HY0 + 130),
        ]
        ImageDraw.Draw(ear).polygon(pts, fill=255)
        gap_put(img, smooth(ear, 30), EAR, gap=16)
    return img


if __name__ == "__main__":
    k.OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else k.HERE / "out-dog"
    k.OUT.mkdir(parents=True, exist_ok=True)
    k.save(dog(), "a-drawn")
