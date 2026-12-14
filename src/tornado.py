"""Draw meow-tornado (animated): the meow spins round a swaying grey funnel with bits of debris."""

import math
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

from meowlib import FACE_SRC, S

OUT = Path(sys.argv[1])
STEPS = 16
TOP, BOT = 90, 960
LIGHT = (184, 191, 204, 255)
MID = (142, 152, 170, 255)
DARKG = (98, 108, 128, 255)
PAPER = (250, 250, 250, 255)
LEAF = (70, 170, 90, 255)


def centre_x(y, t):
    u = (y - TOP) / (BOT - TOP)
    return 512 + 110 * u * math.sin(2 * math.pi * (t + 0.6 * u))


def half_width(y):
    u = (y - TOP) / (BOT - TOP)
    return 400 * (1 - u) ** 1.4 + 40


def funnel(img, t):
    d = ImageDraw.Draw(img)
    rows = 11
    for i in range(rows):
        y = TOP + 40 + i * (BOT - TOP - 60) / (rows - 1)
        cx, hw = centre_x(y, t), half_width(y)
        hh = max(16, hw * 0.16)
        box = [cx - hw, y - hh, cx + hw, y + hh]
        w = max(18, round(44 * hw / 440 + 14))
        d.arc(box, 180, 360, fill=LIGHT, width=w)
        d.arc(box, 0, 180, fill=MID, width=w)
        # Streaks race round the front half, a little faster near the tip.
        speed = 1 + 0.8 * i / rows
        for k in range(3):
            a = (t * 360 * speed + k * 120 + i * 37) % 360
            if a < 150:
                d.arc(box, 15 + a, 45 + a, fill=DARKG, width=w)


def meow_layer(fw, angle):
    fh = round(FACE_SRC.height * fw / FACE_SRC.width)
    f = FACE_SRC.resize((fw, fh), Image.LANCZOS)
    return f.rotate(angle, resample=Image.BICUBIC, expand=True)


def debris(kind, size, angle):
    m = Image.new("RGBA", (size * 2, size * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(m)
    c = size
    if kind == "paper":
        d.rectangle([c - size * 0.6, c - size * 0.8, c + size * 0.6, c + size * 0.8], fill=PAPER, outline=MID, width=6)
        for r in range(3):
            y = c - size * 0.4 + r * size * 0.35
            d.line([c - size * 0.35, y, c + size * 0.35, y], fill=MID, width=6)
    else:
        d.ellipse([c - size * 0.8, c - size * 0.4, c + size * 0.8, c + size * 0.4], fill=LEAF)
        d.line([c - size * 0.8, c, c + size * 0.8, c], fill=(40, 120, 60, 255), width=5)
    return m.rotate(angle, resample=Image.BICUBIC, expand=True)


def orbiters(t):
    """(depth, image, centre) for everything circling the funnel."""
    items = []
    th = 2 * math.pi * t
    y = 560
    depth = math.sin(th)
    sc = 0.78 + 0.22 * (depth + 1) / 2
    face = meow_layer(round(380 * sc), -360 * t)
    items.append((depth, face, (centre_x(y, t) + 270 * math.cos(th), y + 50 * depth)))
    for kind, yy, r, size, ph, sp in (("paper", 300, 330, 56, 0.35, 2), ("leaf", 820, 170, 40, 0.7, 2), ("leaf", 200, 380, 34, 0.05, 1)):
        a = 2 * math.pi * (sp * t + ph)
        dp = math.sin(a)
        items.append((dp, debris(kind, size, -720 * t + ph * 300), (centre_x(yy, t) + r * math.cos(a), yy + 30 * dp)))
    return items


def frame(t):
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    items = orbiters(t)
    for depth, im, (x, y) in items:
        if depth < 0:
            img.alpha_composite(im, (round(x - im.width / 2), round(y - im.height / 2)))
    funnel(img, t)
    for depth, im, (x, y) in sorted(items, key=lambda it: it[0]):
        if depth >= 0:
            img.alpha_composite(im, (round(x - im.width / 2), round(y - im.height / 2)))
    return img


def main():
    OUT.mkdir(exist_ok=True)
    frames_dir = OUT / "meow-tornado-frames"
    frames_dir.mkdir(parents=True, exist_ok=True)
    for f in frames_dir.glob("f*.png"):
        f.unlink()
    frames = [frame(i / STEPS) for i in range(STEPS)]
    frames[0].save(OUT / "meow-tornado-1024.png")
    frames[0].resize((128, 128), Image.LANCZOS).save(OUT / "meow-tornado.png")
    for i, fr in enumerate(frames):
        fr.resize((128, 128), Image.LANCZOS).save(frames_dir / f"f{i:02d}.png")
    gif = OUT / "meow-tornado.gif"
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-framerate", "12", "-i", str(frames_dir / "f%02d.png"),
         "-filter_complex",
         "[0:v]split[a][b];[a]palettegen=reserve_transparent=1:stats_mode=full[p];[b][p]paletteuse=alpha_threshold=128:dither=none",
         "-loop", "0", str(gif)],
        check=True,
    )
    print(gif.name, gif.stat().st_size, "bytes")
    sheet = Image.new("RGBA", (8 * 260, 2 * 260), (255, 255, 255, 255))
    for i, fr in enumerate(frames):
        sheet.alpha_composite(fr.resize((256, 256), Image.LANCZOS), ((i % 8) * 260, (i // 8) * 260))
    sheet.save(OUT / "sheet.png")


main()
