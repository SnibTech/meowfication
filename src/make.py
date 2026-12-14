"""Draw meow-67: the meow blob doing the "6 7" palms-up, alternating-hands gesture."""

import math
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

SRC = Path(__file__).resolve().parent.parent / "assets/meow-meow.png"
OUT = Path(sys.argv[1])
FRAMES = OUT.with_name(OUT.stem + "-frames")
FRAMES.mkdir(parents=True, exist_ok=True)

S = 1024
YELLOW = (250, 193, 27, 255)
INK = (51, 49, 44, 255)
FONT = ImageFont.truetype(
    "/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf", 300
)
N = 12
AMP = 85
GAP = 22  # transparent gap that separates paw from body, as in the meow set

face_src = Image.open(SRC).convert("RGBA")
FW = 590
face = face_src.resize(
    (FW, round(face_src.height * FW / face_src.width)), Image.LANCZOS
)
FX, FY = (S - FW) // 2, 215


def paw_mask(side: int, lift: float) -> Image.Image:
    """Short arm from the body's side out to a flat, palm-up paw."""
    m = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(m)
    cx = S // 2 + side * 385
    cy = 740 - lift
    root = (S // 2 + side * 235, 770)
    d.line([root, (cx, cy + 20)], fill=255, width=130)
    d.ellipse([root[0] - 65, root[1] - 65, root[0] + 65, root[1] + 65], fill=255)
    d.rounded_rectangle([cx - 130, cy - 40, cx + 130, cy + 70], radius=55, fill=255)
    return m


def number(ch: str, side: int, lift: float, scale: float) -> Image.Image:
    layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx = S // 2 + side * 385
    cy = 740 - lift - 40
    size = round(300 * scale)
    font = FONT.font_variant(size=size)
    d.text(
        (cx, cy),
        ch,
        font=font,
        fill=INK,
        anchor="ms",
        stroke_width=round(18 * scale),
        stroke_fill=(255, 255, 255, 255),
    )
    return layer


for i in range(N):
    t = i / N
    s = math.sin(2 * math.pi * t)
    lift_l, lift_r = AMP * s, -AMP * s
    bob = 10 * abs(s)

    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    img.alpha_composite(face, (FX, FY - round(bob)))

    for side, lift in ((-1, lift_l), (1, lift_r)):
        m = paw_mask(side, lift)
        gap = m.filter(ImageFilter.MaxFilter(GAP * 2 + 1))
        a = ImageChops.subtract(img.getchannel("A"), gap)
        img.putalpha(a)
        paw = Image.new("RGBA", (S, S), YELLOW)
        paw.putalpha(m)
        img.alpha_composite(paw)

    for ch, side, lift in (("6", -1, lift_l), ("7", 1, lift_r)):
        scale = 0.8 + 0.3 * (lift + AMP) / (2 * AMP)
        img.alpha_composite(number(ch, side, lift, scale))

    img.resize((128, 128), Image.LANCZOS).save(FRAMES / f"f{i:02d}.png")

subprocess.run(
    [
        "ffmpeg",
        "-y",
        "-loglevel",
        "error",
        "-framerate",
        "100/6",
        "-i",
        str(FRAMES / "f%02d.png"),
        "-filter_complex",
        "[0:v]split[a][b];[a]palettegen=reserve_transparent=1:stats_mode=full[p];[b][p]paletteuse=alpha_threshold=128:dither=none",
        "-loop",
        "0",
        str(OUT),
    ],
    check=True,
)
print(OUT, OUT.stat().st_size, "bytes")
