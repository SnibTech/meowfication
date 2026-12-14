"""Draw meow-soccer, meow-broker (stills) and meow-embaixadinha (animated)."""

import math
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

from meowlib import (
    FACE_SRC,
    S,
    blank_mask,
    face,
    face_height,
    lines,
    paint,
    put,
    save,
)

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
INK = (40, 40, 40, 255)
WHITE = (255, 255, 255, 255)
GRASS = (76, 175, 80, 255)


def pentagon(cx, cy, r, rot):
    return [
        (
            cx + r * math.cos(rot + k * 2 * math.pi / 5),
            cy + r * math.sin(rot + k * 2 * math.pi / 5),
        )
        for k in range(5)
    ]


def ball(img, cx, cy, r, spin=0.0, gap=16):
    disc = blank_mask()
    ImageDraw.Draw(disc).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    put(img, disc, INK, gap)
    inner = blank_mask()
    ImageDraw.Draw(inner).ellipse(
        [cx - r + 12, cy - r + 12, cx + r - 12, cy + r - 12], fill=255
    )
    paint(img, inner, WHITE)
    rot = -math.pi / 2 + spin
    pat = blank_mask()
    pd = ImageDraw.Draw(pat)
    centre = pentagon(cx, cy, r * 0.36, rot)
    pd.polygon(centre, fill=255)
    for k, (vx, vy) in enumerate(centre):
        a = rot + k * 2 * math.pi / 5
        ox, oy = cx + r * 1.0 * math.cos(a), cy + r * 1.0 * math.sin(a)
        pd.line([(vx, vy), (ox, oy)], fill=255, width=max(8, round(r * 0.07)))
        pd.polygon(pentagon(ox, oy, r * 0.3, a + math.pi), fill=255)
    paint(img, ImageChops.multiply(pat, inner), INK)


def soccer():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    # Goal frame and net behind.
    net = blank_mask()
    ImageDraw.Draw(net).rectangle([70, 150, 954, 860], fill=255)
    segs = [[(x, 150), (x, 860)] for x in range(70, 960, 70)] + [
        [(70, y), (954, y)] for y in range(150, 860, 70)
    ]
    paint(img, lines(net, segs, 8), (170, 178, 186, 255))
    posts = blank_mask()
    pdr = ImageDraw.Draw(posts)
    pdr.rectangle([40, 120, 984, 170], fill=255)
    pdr.rectangle([40, 120, 92, 880], fill=255)
    pdr.rectangle([932, 120, 984, 880], fill=255)
    put(img, posts, (236, 240, 244, 255), 10)
    paint(
        img,
        lines(
            posts,
            [[(40, 120), (984, 120)], [(40, 120), (40, 880)], [(984, 120), (984, 880)]],
            8,
        ),
        (150, 158, 166, 255),
    )
    grass = blank_mask()
    ImageDraw.Draw(grass).rounded_rectangle([20, 840, 1004, 1000], radius=40, fill=255)
    put(img, grass, GRASS, 12)
    paint(
        img,
        lines(grass, [[(x, 840), (x, 1000)] for x in range(120, 1004, 200)], 60),
        (102, 190, 106, 255),
    )
    fw = 560
    face(img, fw, 150, 870 - face_height(fw))
    ball(img, 800, 820, 150)
    return img


def broker():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    navy = (40, 58, 96, 255)
    # Suit shoulders under the head, white shirt V and a tie.
    suit = blank_mask()
    ImageDraw.Draw(suit).rounded_rectangle([150, 760, 874, 1060], radius=150, fill=255)
    ImageDraw.Draw(suit).rectangle([0, 1000, S, S], fill=0)
    paint(img, suit, navy)
    shirt = blank_mask()
    ImageDraw.Draw(shirt).polygon([(420, 760), (604, 760), (512, 1000)], fill=255)
    paint(img, shirt, WHITE)
    lapels = blank_mask()
    ld = ImageDraw.Draw(lapels)
    ld.polygon([(400, 760), (470, 760), (512, 1000), (430, 880)], fill=255)
    ld.polygon([(624, 760), (554, 760), (512, 1000), (594, 880)], fill=255)
    paint(
        img,
        lines(suit, [[(400, 760), (512, 1000)], [(624, 760), (512, 1000)]], 14),
        (28, 40, 70, 255),
    )
    tie = blank_mask()
    td = ImageDraw.Draw(tie)
    td.polygon([(482, 790), (542, 790), (530, 830), (494, 830)], fill=255)
    td.polygon([(494, 830), (530, 830), (556, 950), (512, 1000), (468, 950)], fill=255)
    paint(img, tie, (214, 64, 64, 255))
    fw = 600
    fh = face_height(fw)
    face(img, fw, (S - fw) // 2 - 70, 800 - fh)
    # Insurance shield with a tick, held up beside the head.
    sx, sy = 830, 330
    shield = blank_mask()
    sd = ImageDraw.Draw(shield)
    sd.polygon(
        [
            (sx - 150, sy - 150),
            (sx + 150, sy - 150),
            (sx + 150, sy + 20),
            (sx, sy + 190),
            (sx - 150, sy + 20),
        ],
        fill=255,
    )
    sd.ellipse([sx - 150, sy - 150 - 40, sx + 150, sy - 150 + 40], fill=255)
    shield = shield.filter(
        __import__("PIL.ImageFilter", fromlist=["x"]).GaussianBlur(10)
    ).point(lambda v: 255 if v > 127 else 0)
    put(img, shield, (52, 120, 200, 255), 16)
    tick = blank_mask()
    ImageDraw.Draw(tick).line(
        [(sx - 70, sy), (sx - 15, sy + 60), (sx + 80, sy - 60)],
        fill=255,
        width=44,
        joint="curve",
    )
    paint(img, tick, WHITE)
    return img


def embaixadinha():
    frames_dir = OUT / "emb_frames"
    frames_dir.mkdir(exist_ok=True)
    for f in frames_dir.glob("*.png"):
        f.unlink()
    fw = 560
    fh = face_height(fw)
    base_y = 1000
    r = 115
    contact = base_y - fh + 70 - r
    high = 150
    n = 16
    for i in range(n):
        t = i / n
        img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        squash = i in (0,)
        if squash:
            w, h = round(fw * 1.05), round(fh * 0.93)
            f = FACE_SRC.resize((w, h), Image.LANCZOS)
        else:
            w, h = fw, fh
            f = FACE_SRC.resize((w, h), Image.LANCZOS)
        fl = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        fl.alpha_composite(f, ((S - w) // 2, base_y - h))
        img.alpha_composite(fl)
        cy = contact - (contact - high) * 4 * t * (1 - t)
        if squash:
            cy += fh - h
        ball(img, S // 2, round(cy), r, spin=t * 2 * math.pi / 5)
        img.resize((128, 128), Image.LANCZOS).save(frames_dir / f"f{i:02d}.png")
    out = OUT / "meow-embaixadinha.gif"
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-framerate",
            "25",
            "-i",
            str(frames_dir / "f%02d.png"),
            "-filter_complex",
            "[0:v]split[a][b];[a]palettegen=reserve_transparent=1:stats_mode=full[p];[b][p]paletteuse=alpha_threshold=128:dither=none",
            "-loop",
            "0",
            str(out),
        ],
        check=True,
    )
    print(out.name, out.stat().st_size, "bytes", n, "frames")


save(soccer(), OUT / "meow-soccer.png")
save(broker(), OUT / "meow-broker.png")
embaixadinha()
