"""Animated meows: prod-fire, ci-green, ci-red, on-call, bug, birthday, late, the claps, anxious, light and dark mode, overthinking, ai, ai-agent, pizza, bagel, car, driving, no, fireworks, new-year and 2027."""

import math
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

from ai_anim import ai_agent, ai_animated
from anxious import anxious
from bagel import framed as bagel
from driving import car, driving
from meowlib import S, blank_mask, paint, put
from modes import dark_mode, light_mode
from new_year import fireworks, new_year
from no import no
from overthinking import overthinking
from pizza import framed as pizza
from scenes import (
    GREEN,
    INK,
    RED,
    WHITE,
    Face,
    canvas,
    centre_face,
    check,
    confetti,
    cross,
    disc,
    flame,
    grow,
    left_face,
    rot,
    stamp,
)
from timing import clock, sweat
from year import year

OUT = Path(sys.argv[1]).resolve()
TAU = 2 * math.pi


def prod_fire(t):
    img = canvas()
    for i, (x, w, h, col) in enumerate(((170, 300, 760, (232, 80, 40)), (512, 380, 1000, (232, 80, 40)),
                                        (854, 300, 800, (232, 80, 40)), (320, 260, 700, (250, 150, 40)),
                                        (700, 260, 760, (250, 150, 40)), (512, 240, 640, (255, 215, 70)))):
        k = 1 + 0.09 * math.sin(TAU * (t * (1 + i % 2) + i * 0.27))
        put(img, flame((x, 940), w, min(1010, h * k)), (*col, 255), 0)
    f = centre_face(img, fw=580, bottom=1004)
    x, y = f.fx + 700 * f.k, f.fy + 160 * f.k + 90 * t
    drop = blank_mask()
    dd = ImageDraw.Draw(drop)
    dd.ellipse([x - 30, y, x + 30, y + 60], fill=255)
    dd.polygon([(x - 28, y + 24), (x, y - 50), (x + 28, y + 24)], fill=255)
    put(img, drop, (110, 180, 240, 255), 8)
    return img


def pop(t):
    """Stamp scale: grows in with an overshoot, then holds."""
    u = min(1, t / 0.35)
    return max(0.2, 1 + 0.25 * math.sin(math.pi * u) - (1 - u) ** 2) if u < 1 else 1


def ci_green(t):
    img = canvas()
    left_face(img)
    stamp(img, (800, 720), 190 * pop(t), GREEN, check)
    return img


def ci_red(t):
    img = canvas()
    left_face(img)
    dx = 26 * math.sin(TAU * 3 * t) if t < 0.5 else 0
    stamp(img, (800 + dx, 720), 190, RED, cross)
    return img


def on_call(t):
    img = canvas()
    left_face(img, fw=600)
    ringing = t < 0.6
    ang = 7 * math.sin(TAU * 5 * t) if ringing else 0
    ph = Image.new("RGBA", img.size, (0, 0, 0, 0))
    m = blank_mask()
    ImageDraw.Draw(m).rounded_rectangle([630, 520, 960, 820], 50, fill=255)
    put(ph, m, (60, 64, 74, 255), 16)
    d = ImageDraw.Draw(ph)
    d.rounded_rectangle([665, 555, 925, 680], 20, fill=(150, 220, 140, 255))
    d.line([(690, 630), (740, 630), (765, 580), (800, 660), (830, 610), (900, 610)],
           fill=(30, 90, 40, 255), width=12, joint="curve")
    for x in (700, 795, 890):
        d.ellipse([x - 26, 720, x + 26, 772], fill=(120, 126, 140, 255))
    put(ph, disc((900, 500), 42), RED, 12)
    if ringing:
        for i, rr in enumerate((80, 130)):
            if (int(t * 10) + i) % 2 == 0 or i == 0:
                d.arc([900 - rr - 60, 500 - rr - 60, 900 + rr - 20, 500 + rr - 20], 250, 330, fill=RED, width=16)
    ph = ph.rotate(ang, center=(795, 670), resample=Image.BICUBIC)
    img.alpha_composite(ph)
    return img


def bug(t):
    img = canvas()
    left_face(img)
    c = (810, 740 + 14 * math.sin(TAU * 2 * t))
    wig = 30 * math.sin(TAU * 4 * t)
    legs = blank_mask()
    ld = ImageDraw.Draw(legs)
    for j, dy in enumerate((-60, 20, 100)):
        s = wig if j % 2 else -wig
        ld.line([(c[0] - 120, c[1] + dy), (c[0] - 200, c[1] + dy + 40 + s)], fill=255, width=22)
        ld.line([(c[0] + 120, c[1] + dy), (c[0] + 200, c[1] + dy + 40 - s)], fill=255, width=22)
    a = 25 * math.sin(TAU * 2 * t)
    ld.line([(c[0] - 30, c[1] - 220), (c[0] - 90 - a, c[1] - 320)], fill=255, width=18)
    ld.line([(c[0] + 30, c[1] - 220), (c[0] + 90 - a, c[1] - 320)], fill=255, width=18)
    ld.ellipse([c[0] - 75, c[1] - 260, c[0] + 75, c[1] - 120], fill=255)
    ld.ellipse([c[0] - 160, c[1] - 170, c[0] + 160, c[1] + 190], fill=255)
    put(img, legs, INK, 16)
    shell = blank_mask()
    ImageDraw.Draw(shell).ellipse([c[0] - 140, c[1] - 150, c[0] + 140, c[1] + 170], fill=255)
    paint(img, shell, RED)
    d = ImageDraw.Draw(img)
    d.line([(c[0], c[1] - 150), (c[0], c[1] + 170)], fill=INK, width=14)
    for x, y, r in ((-70, -40, 34), (70, -40, 34), (-75, 75, 30), (75, 75, 30)):
        d.ellipse([c[0] + x - r, c[1] + y - r, c[0] + x + r, c[1] + y + r], fill=INK)
    return img


def birthday(t):
    import numpy as np
    img = canvas()
    f = centre_face(img, fw=640, bottom=1000)
    base = (f.fx + 470 * f.k, f.top + 40)
    hat = blank_mask()
    ImageDraw.Draw(hat).polygon([(base[0] - 130, base[1]), (base[0], base[1] - 330), (base[0] + 130, base[1])], fill=255)
    hat = rot(hat, -15, base)
    put(img, hat, (60, 140, 230, 255), 14)
    st = blank_mask()
    sd = ImageDraw.Draw(st)
    for y in (-90, -200):
        sd.line([(base[0] - 200, base[1] + y + 40), (base[0] + 200, base[1] + y - 40)], fill=255, width=34)
    paint(img, Image.fromarray(np.minimum(np.asarray(st), np.asarray(hat))), (255, 120, 170, 255))
    tip = (base[0] + 330 * math.sin(math.radians(15)), base[1] - 330 * math.cos(math.radians(15)))
    put(img, disc(tip, 45), (255, 200, 40, 255), 10)
    cake = blank_mask()
    ImageDraw.Draw(cake).rounded_rectangle([740, 770, 1010, 990], 30, fill=255)
    put(img, cake, (250, 225, 190, 255), 16)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([740, 770, 1010, 830], 30, fill=(255, 140, 180, 255))
    for x in (790, 850, 910, 960):
        d.ellipse([x - 22, 815, x + 22, 860], fill=(255, 140, 180, 255))
    d.rounded_rectangle([862, 680, 888, 770], 8, fill=(60, 140, 230, 255))
    fl = flame((875, 680), 46, 110 * (1 + 0.18 * math.sin(TAU * 3 * t)))
    put(img, rot(fl, 8 * math.sin(TAU * 2 * t), (875, 680)), (250, 150, 40, 255), 6)
    pts = []
    for i, (x, y) in enumerate(((80, 140), (160, 300), (920, 200), (980, 420), (60, 520), (260, 60))):
        yy = (y + 1040 * t) % 1040 - 40
        pts.append((x + 20 * math.sin(TAU * (t + i / 6)), yy))
    confetti(ImageDraw.Draw(img), pts)
    return img


def late(t):
    img = canvas()
    clock(img, (790, 280), 210, 9, (50 + 60 * t) % 60)
    if (t * 4) % 1 < 0.5:
        put(img, disc((945, 110), 70), RED, 14)
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([932, 62, 958, 128], 12, fill=WHITE)
        d.ellipse([930, 140, 960, 170], fill=WHITE)
    f = Face(600, 100, 1004)
    f.draw(img)
    sweat(img, f)
    return img


def clap(t):
    """Two paws clapping in front of the face, twice a loop, with impact lines on each clap."""
    img = canvas()
    p = (2 * t) % 1
    open_ = abs(math.sin(math.pi * p))
    centre_face(img, fw=720, bottom=round(880 - 16 * open_))
    for side in (-1, 1):
        cx, cy = 512 + side * (92 + 190 * open_), 800 - 40 * open_
        m = blank_mask()
        ImageDraw.Draw(m).ellipse([cx - 95, cy - 135, cx + 95, cy + 135], fill=255)
        put(img, rot(m, side * (6 + 26 * open_), (cx, cy)), (255, 212, 84, 255), 18)
    if open_ < 0.3:
        lines = blank_mask()
        d = ImageDraw.Draw(lines)
        for a in (-170, -145, -35, -10):
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            d.line([(512 + 215 * ca, 740 + 215 * sa), (512 + 330 * ca, 740 + 330 * sa)], fill=255, width=30)
        put(img, lines, (240, 110, 30, 255), 12)
    return img

def burst(c, r, spikes=10, inner=0.55, turn=0.0):
    """A jagged comic impact star."""
    pts = []
    for i in range(spikes * 2):
        a = math.pi * i / spikes + turn
        rr = r if i % 2 == 0 else r * inner
        pts.append((c[0] + rr * math.cos(a), c[1] + rr * math.sin(a)))
    m = blank_mask()
    ImageDraw.Draw(m).polygon(pts, fill=255)
    return m


def squint(img, f):
    """Swap the round eyes for scrunched > < eyes."""
    d = ImageDraw.Draw(img)
    r = 70 * f.k
    for (x, y), side in zip(f.eyes, (1, -1)):
        d.ellipse([x - r, y - r, x + r, y + r], fill=(250, 190, 32, 255))
        w = 48 * f.k
        d.line([(x - side * w, y - w), (x + side * w, y), (x - side * w, y + w)], fill=INK, width=round(26 * f.k), joint="curve")


def clap_fast(t):
    """The clap drawn as comic speed: scrunched eyes, ghost paws, speed lines and an impact star."""
    img = canvas()
    p = (2 * t) % 1
    open_ = abs(math.sin(math.pi * p))
    f = Face(720, (S - 720) // 2, round(880 - 16 * open_))
    f.draw(img)
    squint(img, f)

    def paw(side, o):
        cx, cy = 512 + side * (92 + 190 * o), 800 - 40 * o
        m = blank_mask()
        ImageDraw.Draw(m).ellipse([cx - 95, cy - 135, cx + 95, cy + 135], fill=255)
        return rot(m, side * (6 + 26 * o), (cx, cy))

    ghosts = (0.35, 0.7)
    for side in (-1, 1):
        for g in reversed(ghosts):
            put(img, paw(side, min(1, open_ + g)), (255, 236, 168, 255), 10)
        put(img, paw(side, open_), (255, 212, 84, 255), 18)
        # Speed arcs on the outside of the swing.
        arcs = blank_mask()
        d = ImageDraw.Draw(arcs)
        for k in range(2):
            r = 430 + k * 40
            a0, a1 = (165, 205) if side < 0 else (335, 15)
            d.arc([512 - r, 800 - r, 512 + r, 800 + r], a0, a1, fill=255, width=18)
        put(img, arcs, (240, 110, 30, 255), 10)

    if open_ < 0.3:
        star = burst((512, 690), 150, turn=TAU * t)
        put(img, grow(star, 10), (240, 110, 30, 255), 10)
        paint(img, star, WHITE)
    return img


ITEMS = {
    "meow-prod-fire-animated": (prod_fire, 12, 12),
    "meow-ci-green-animated": (ci_green, 16, 12),
    "meow-ci-red-animated": (ci_red, 16, 12),
    "meow-on-call-animated": (on_call, 20, 12),
    "meow-bug-animated": (bug, 12, 12),
    "meow-birthday-animated": (birthday, 16, 10),
    "meow-late-animated": (late, 16, 8),
    "meow-clap": (clap, 12, 12),
    "meow-clap-faster": (clap, 12, 25),  # 25 fps: GIF delays are whole hundredths, so 4 cs a frame
    # 50 fps is 2 cs a frame, the shortest delay browsers honour; anything under 2 cs they slow to 10 cs.
    "meow-clap-way-faster": (clap_fast, 12, 50),
    "meow-anxious-animated": (anxious, 12, 12),
    "meow-light-mode-animated": (light_mode, 12, 10),
    "meow-dark-mode-animated": (dark_mode, 16, 8),
    "meow-overthinking-animated": (overthinking, 12, 10),
    "meow-ai-animated": (ai_animated, 12, 10),
    "meow-ai-agent": (ai_agent, 20, 8),
    "meow-pizza-animated": (pizza, 16, 8),
    "meow-bagel-animated": (bagel, 16, 8),
    "meow-car": (car, 12, 14),
    "meow-driving": (driving, 16, 10),
    "meow-no": (no, 12, 16),
    "meow-fireworks": (fireworks, 20, 10),
    "meow-new-year": (new_year, 24, 8),
    "meow-2027": (year, 16, 12),
}


def fit_all(frames, margin=14):
    """Shrink every frame by the same amount when any of them touches the edge."""
    box = None
    for f in frames:
        b = f.getchannel("A").getbbox()
        if b:
            box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
    if box is None or (box[0] >= margin and box[1] >= margin and box[2] <= S - margin and box[3] <= S - margin):
        return frames
    w, h = box[2] - box[0], box[3] - box[1]
    sc = min(1, (S - 2 * margin) / max(w, h))
    out = []
    for f in frames:
        art = f.crop(box).resize((round(w * sc), round(h * sc)), Image.LANCZOS)
        c = canvas()
        c.alpha_composite(art, ((S - art.width) // 2, S - margin - art.height))
        out.append(c)
    return out


def set_delays(path, delays):
    """Write each frame's delay, in hundredths of a second, into the GIF's graphic control blocks.

    ffmpeg's GIF timing drops or merges frames shorter than 4 cs, so frames go in at a fixed rate and the
    real delays are set here.
    """
    b = bytearray(path.read_bytes())
    i = 13 + ((3 << ((b[10] & 7) + 1)) if b[10] & 0x80 else 0)
    gces = []
    while b[i] != 0x3B:
        if b[i] == 0x21:
            if b[i + 1] == 0xF9:
                gces.append(i)
            i += 2
        else:
            flags = b[i + 9]
            i += 10 + ((3 << ((flags & 7) + 1)) if flags & 0x80 else 0) + 1
        while b[i]:
            i += b[i] + 1
        i += 1
    assert len(gces) == len(delays), (path, len(gces), len(delays))
    for g, cs in zip(gces, delays):
        b[g + 4 : g + 6] = cs.to_bytes(2, "little")
    path.write_bytes(bytes(b))


def gif(name, frames, fps):
    d = OUT / name
    d.mkdir(parents=True, exist_ok=True)
    small = [f.resize((128, 128), Image.LANCZOS) for f in fit_all(frames)]
    runs = []
    for im in small:
        if runs and runs[-1][0].tobytes() == im.tobytes():
            runs[-1][1] += 1
        else:
            runs.append([im, 1])
    for i, (im, _) in enumerate(runs):
        im.save(d / f"f{i:02d}.png")
    out = OUT / f"{name}.gif"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "10", "-i", str(d / "f%02d.png"),
                    "-filter_complex",
                    "[0:v]split[a][b];[a]palettegen=reserve_transparent=1:stats_mode=full[p];[b][p]paletteuse=alpha_threshold=128:dither=none",
                    "-loop", "0", str(out)], check=True)
    # Round the running total, not each frame, so the loop keeps its length.
    ends = [round(sum(n for _, n in runs[: i + 1]) * 100 / fps) for i in range(len(runs))]
    set_delays(out, [e - s for s, e in zip([0, *ends], ends)])
    print(name, out.stat().st_size, "bytes", len(runs), "frames")
    return small

sheet_rows = []
for name in sys.argv[2:] or ITEMS:
    fn, n, fps = ITEMS[name]
    sheet_rows.append(gif(name, [fn(i / n) for i in range(n)], fps))
cols = max(len(r) for r in sheet_rows)
sheet = Image.new("RGBA", (cols * 132, len(sheet_rows) * 132), (255, 255, 255, 255))
for r, row in enumerate(sheet_rows):
    for c, im in enumerate(row):
        sheet.alpha_composite(im, (c * 132, r * 132))
sheet.save(OUT / "sheet.png")
