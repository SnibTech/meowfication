"""Draw meow-defuse-explosion (animated) and meow-awp (still)."""

import math
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from meowlib import (
    FACE_SRC,
    S,
    blank_mask,
    cut,
    face,
    face_height,
    paint,
    put,
    save,
)
from more import defuse_frame

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
SMOKE = (150, 150, 156, 255)


def sooty_face(img, fw, fx, fy, soot=0.5):
    f = FACE_SRC.resize((fw, face_height(fw)), Image.LANCZOS)
    dark = Image.new("RGBA", f.size, (58, 52, 48, 255))
    blend = Image.blend(f, dark, soot)
    blend.putalpha(f.getchannel("A"))
    fl = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    fl.alpha_composite(blend, (fx, fy))
    mask = fl.getchannel("A").point(lambda v: 255 if v > 127 else 0)
    cut(img, mask)
    img.alpha_composite(fl)


def burst(img, scale, outer=(255, 200, 40, 255), inner=(245, 110, 30, 255)):
    for colour, k in ((outer, 1.0), (inner, 0.62)):
        pts = []
        spikes = 12
        for j in range(spikes * 2):
            a = j * math.pi / spikes
            r = (470 if j % 2 == 0 else 300) * scale * k
            pts.append((512 + r * math.cos(a), 560 + r * math.sin(a)))
        m = blank_mask()
        ImageDraw.Draw(m).polygon(pts, fill=255)
        put(img, m, colour, 12)


def smoke(img, puffs):
    m = blank_mask()
    d = ImageDraw.Draw(m)
    for x, y, r in puffs:
        d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    put(img, m, SMOKE, 12)


def defuse_explosion():
    frames_dir = OUT / "boom_frames"
    frames_dir.mkdir(exist_ok=True)
    for f in frames_dir.glob("*.png"):
        f.unlink()
    seq = []
    for i in range(10):
        seq.append(defuse_frame(0.05 + 0.06 * i, i % 2 == 0, False))
    for sc in (0.45, 0.8, 1.05, 1.1):
        im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        burst(im, sc)
        seq.append(im)
    fw = 560
    fh = face_height(fw)
    fx, fy = (S - fw) // 2, 990 - fh
    cloud = [(512, 600, 270)] + [
        (512 + round(250 * math.cos(math.radians(a))), 600 + round(230 * math.sin(math.radians(a))), 190)
        for a in range(0, 360, 45)
    ]
    for k, shrink in enumerate((1.0, 0.75, 0.5, 0.28)):
        im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        sooty_face(im, fw, fx, fy)
        smoke(im, [(x, y - 40 * k, round(r * shrink)) for x, y, r in cloud])
        seq.append(im)
    for k in range(14):
        im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        sooty_face(im, fw, fx, fy)
        rise = (k % 7) * 30
        smoke(
            im,
            [
                (fx + 80, fy - 20 - rise, 50 - (k % 7) * 4),
                (fx + fw - 90, fy - 60 - rise, 44 - (k % 7) * 4),
            ],
        )
        seq.append(im)
    for i, fr in enumerate(seq):
        fr.resize((128, 128), Image.LANCZOS).save(frames_dir / f"f{i:02d}.png")
    out = OUT / "meow-defuse-explosion.gif"
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-framerate",
            "12.5",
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
    print(out.name, out.stat().st_size, "bytes", len(seq), "frames")


def awp():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    green = (88, 128, 62, 255)
    dark = (46, 48, 50, 255)
    top = 660
    fw = 520
    face(img, fw, 470, top - round(face_height(fw) * 0.56))
    barrel = blank_mask()
    bd = ImageDraw.Draw(barrel)
    bd.rounded_rectangle([90, 690, 300, 730], radius=14, fill=255)
    bd.rounded_rectangle([30, 675, 110, 745], radius=14, fill=255)
    put(img, barrel, dark, 12)
    body = blank_mask()
    bo = ImageDraw.Draw(body)
    bo.rounded_rectangle([280, top, 720, 790], radius=30, fill=255)
    bo.polygon(
        [(690, top), (994, 640), (994, 880), (900, 880), (820, 790), (690, 790)],
        fill=255,
    )
    body = body.filter(ImageFilter.GaussianBlur(8)).point(
        lambda v: 255 if v > 127 else 0
    )
    put(img, body, green)
    mag = blank_mask()
    ImageDraw.Draw(mag).rounded_rectangle([470, 790, 560, 900], radius=16, fill=255)
    put(img, mag, dark, 12)
    scope = blank_mask()
    sd = ImageDraw.Draw(scope)
    sd.rounded_rectangle([250, 560, 560, 630], radius=35, fill=255)
    sd.rounded_rectangle([220, 545, 300, 645], radius=26, fill=255)
    sd.rounded_rectangle([510, 550, 580, 640], radius=24, fill=255)
    sd.rectangle([330, 630, 360, top], fill=255)
    sd.rectangle([460, 630, 490, top], fill=255)
    put(img, scope, dark, 12)
    lens = blank_mask()
    ImageDraw.Draw(lens).ellipse([228, 560, 262, 630], fill=255)
    paint(img, lens, (90, 170, 230, 255))
    x0, y0, x1, y1 = img.getchannel("A").getbbox()
    centred = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    centred.alpha_composite(img.crop((x0, y0, x1, y1)), (x0, (S - (y1 - y0)) // 2))
    return centred


if __name__ == "__main__":
    defuse_explosion()
    save(awp(), OUT / "meow-awp.png")
