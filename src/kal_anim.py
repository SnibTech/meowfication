"""meow-kalyan-animated: Kalyan riding his bike, with turning wheels and pedals, a bobbing head
and the road rolling by. One loop is one half-turn of the cranks."""

import math
import subprocess

from PIL import Image, ImageChops, ImageDraw

import kalyan as k
import nando as n
from kalyan import DARK, FRAME, TYRE, YELLOW, O, P, face_drawn, grow, layer_p, with_hair
from nando import MID

W, H = 1024, 1100
STEPS = 12
SPOKE = (150, 154, 166, 255)
ROAD = (180, 186, 198, 255)
R, F, BB, ST, HT, HB = (
    (235, 835),
    (790, 835),
    (480, 845),
    (420, 660),
    (705, 650),
    (730, 715),
)


def wheel(d, c, turn):
    for i in range(4):
        a = math.radians(turn + i * 45)
        dx, dy = 128 * math.cos(a), 128 * math.sin(a)
        d.line([(c[0] - dx, c[1] - dy), (c[0] + dx, c[1] + dy)], fill=SPOKE, width=8)
    d.ellipse([c[0] - 145, c[1] - 145, c[0] + 145, c[1] + 145], outline=TYRE, width=34)
    d.ellipse([c[0] - 22, c[1] - 22, c[0] + 22, c[1] + 22], fill=DARK)


def frame(t, head):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Road dashes scroll left by one dash period per loop.
    period = 260
    for i in range(-1, 6):
        x = i * period - t * period
        d.rounded_rectangle([x, 1002, x + 150, 1024], 12, fill=ROAD)
    for c in (R, F):
        wheel(d, c, t * 90)
    for a, b in ((R, ST), (R, BB), (BB, ST), (ST, HT), (BB, HB), (HT, F)):
        d.line([a, b], fill=FRAME, width=30)
    for p in (R, BB, ST, HT, HB):
        d.ellipse([p[0] - 15, p[1] - 15, p[0] + 15, p[1] + 15], fill=FRAME)
    d.line([HT, (735, 582)], fill=DARK, width=26)
    d.line([(690, 588), (850, 566)], fill=DARK, width=28)
    # Cranks: two arms half a turn apart, so a half-turn loops cleanly.
    for side in (0, 180):
        a = math.radians(t * 180 + side)
        px, py = BB[0] + 78 * math.cos(a), BB[1] + 78 * math.sin(a)
        d.line([BB, (px, py)], fill=DARK, width=20)
        d.rounded_rectangle([px - 34, py - 11, px + 34, py + 11], 8, fill=DARK)
    d.ellipse([BB[0] - 38, BB[1] - 38, BB[0] + 38, BB[1] + 38], fill=DARK)
    d.ellipse([BB[0] - 20, BB[1] - 20, BB[0] + 20, BB[1] + 20], fill=FRAME)
    # The head rides on the frame and bobs once per pedal stroke.
    bob = round(10 * math.cos(2 * math.pi * t))
    hs = 0.58
    h = head.resize((round(P * hs), round(P * hs)), Image.LANCZOS)
    hx = round(455 - (MID + O) * hs)
    hy = round(705 - (n.FY + O + 896) * hs) + bob
    hl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hl.paste(h, (hx, hy), h)
    mask = hl.getchannel("A").point(lambda v: 255 if v > 127 else 0)
    img.putalpha(ImageChops.subtract(img.getchannel("A"), grow(mask, 14)))
    img.alpha_composite(hl)
    paw = Image.new("L", (W, H), 0)
    ImageDraw.Draw(paw).ellipse([715, 548 + bob // 2, 800, 612 + bob // 2], fill=255)
    img.putalpha(ImageChops.subtract(img.getchannel("A"), grow(paw, 14)))
    img.alpha_composite(layer_p(paw, YELLOW))
    return img


def main():
    out = k.HERE / "out-kal-anim"
    out.mkdir(exist_ok=True)
    for f in out.glob("f*.png"):
        f.unlink()
    head = with_hair(face_drawn())
    frames = [frame(i / STEPS, head) for i in range(STEPS)]
    box = frames[0].getbbox()
    for fr in frames[1:]:
        b = fr.getbbox()
        box = (
            min(box[0], b[0]),
            min(box[1], b[1]),
            max(box[2], b[2]),
            max(box[3], b[3]),
        )
    box = (max(box[0], 0), box[1], min(box[2], W), box[3])
    bw, bh = box[2] - box[0], box[3] - box[1]
    side = max(bw, bh) + 24
    for i, fr in enumerate(frames):
        sq = Image.new("RGBA", (side, side), (0, 0, 0, 0))
        sq.alpha_composite(fr.crop(box), ((side - bw) // 2, (side - bh) // 2))
        sq = sq.resize((1024, 1024), Image.LANCZOS)
        if i == 0:
            sq.save(out / "still-1024.png")
        sq.resize((128, 128), Image.LANCZOS).save(out / f"f{i:02d}.png")
    gif = out / "meow-kalyan-animated.gif"
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-framerate",
            "12.5",
            "-i",
            str(out / "f%02d.png"),
            "-filter_complex",
            "[0:v]split[a][b];[a]palettegen=reserve_transparent=1:stats_mode=full[p];[b][p]paletteuse=alpha_threshold=128:dither=none",
            "-loop",
            "0",
            str(gif),
        ],
        check=True,
    )
    print(gif.name, gif.stat().st_size, "bytes", len(frames), "frames")


if __name__ == "__main__":
    main()
