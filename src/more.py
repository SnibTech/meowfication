"""Draw meow-vertigo (still) and meow-defuse (animated frames)."""

import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

from meowlib import S, blank_mask, face, face_height, lines, paint, put, save

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "out-more"
OUT.mkdir(parents=True, exist_ok=True)


def vertigo():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sky = blank_mask()
    ImageDraw.Draw(sky).rounded_rectangle([30, 30, 994, 994], radius=60, fill=255)
    paint(img, sky, (150, 208, 242, 255))
    # City far below.
    city = blank_mask()
    cd = ImageDraw.Draw(city)
    for x0, x1, top in (
        (60, 170, 820),
        (185, 290, 760),
        (305, 400, 850),
        (415, 530, 790),
        (545, 640, 840),
        (655, 770, 770),
        (785, 880, 830),
        (895, 975, 800),
    ):
        cd.rectangle([x0, top, x1, 994], fill=255)
    paint(img, Image.composite(city, blank_mask(), sky), (98, 130, 160, 255))
    # Clouds.
    cloud = blank_mask()
    cl = ImageDraw.Draw(cloud)
    for cx, cy, w in ((800, 200, 110), (160, 560, 80)):
        cl.ellipse([cx - w, cy - w * 0.45, cx + w, cy + w * 0.45], fill=255)
        cl.ellipse([cx - w * 0.5, cy - w * 0.8, cx + w * 0.3, cy + w * 0.1], fill=255)
    paint(img, cloud, (255, 255, 255, 255))
    # Crane jib with a hook, top left.
    crane = (245, 190, 30, 255)
    jib = blank_mask()
    jd = ImageDraw.Draw(jib)
    jd.rectangle([30, 110, 600, 160], fill=255)
    put(img, jib, crane, 10)
    paint(
        img,
        lines(jib, [[(x, 110), (x + 50, 160)] for x in range(40, 600, 60)], 10),
        (200, 150, 20, 255),
    )
    cable = blank_mask()
    ImageDraw.Draw(cable).line([(130, 160), (130, 330)], fill=255, width=10)
    paint(img, cable, (60, 60, 60, 255))
    hook = blank_mask()
    ImageDraw.Draw(hook).arc([95, 320, 165, 390], 330, 210, fill=255, width=14)
    paint(img, hook, (60, 60, 60, 255))
    # The cat sitting on a steel I-beam, one sweat drop.
    beam_top = 640
    fw = 500
    face(img, fw, 300, beam_top - face_height(fw) + 10)
    beam = blank_mask()
    bd = ImageDraw.Draw(beam)
    bd.rectangle([30, beam_top, 994, beam_top + 34], fill=255)
    bd.rectangle([30, beam_top + 34, 994, beam_top + 96], fill=255)
    bd.rectangle([30, beam_top + 96, 994, beam_top + 130], fill=255)
    put(img, beam, (205, 78, 44, 255), 14)
    web = lines(
        beam,
        [
            [(30, beam_top + 34), (994, beam_top + 34)],
            [(30, beam_top + 96), (994, beam_top + 96)],
        ],
        10,
    )
    paint(img, web, (160, 52, 28, 255))
    rivets = blank_mask()
    rv = ImageDraw.Draw(rivets)
    for x in range(80, 994, 110):
        rv.ellipse([x - 11, beam_top + 54, x + 11, beam_top + 76], fill=255)
    paint(img, rivets, (160, 52, 28, 255))
    drop = blank_mask()
    dd = ImageDraw.Draw(drop)
    dx, dy = 840, 300
    dd.polygon([(dx, dy - 90), (dx - 44, dy), (dx + 44, dy)], fill=255)
    dd.ellipse([dx - 46, dy - 40, dx + 46, dy + 52], fill=255)
    put(img, drop, (64, 156, 230, 255), 12)
    return img


def defuse_frame(progress: float, led_on: bool, done: bool):
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    top = 560
    fw = 560
    face(img, fw, (S - fw) // 2, top - round(face_height(fw) * 0.56))
    box = blank_mask()
    ImageDraw.Draw(box).rounded_rectangle([90, top, 934, 990], radius=50, fill=255)
    put(img, box, (64, 70, 78, 255))
    screen = blank_mask()
    ImageDraw.Draw(screen).rounded_rectangle(
        [170, top + 70, 700, top + 230], radius=26, fill=255
    )
    paint(img, screen, (26, 38, 28, 255))
    green = (92, 228, 92, 255)
    if done:
        tick = blank_mask()
        ImageDraw.Draw(tick).line(
            [(370, top + 150), (420, top + 200), (510, top + 100)],
            fill=255,
            width=34,
            joint="curve",
        )
        paint(img, tick, green)
    else:
        bar = blank_mask()
        x1 = 200 + round(470 * progress)
        if progress > 0:
            ImageDraw.Draw(bar).rounded_rectangle(
                [200, top + 115, max(x1, 230), top + 185], radius=16, fill=255
            )
        paint(img, bar, green)
    led = blank_mask()
    ImageDraw.Draw(led).ellipse([755, top + 95, 865, top + 205], fill=255)
    if done:
        colour = green
    else:
        colour = (240, 60, 50, 255) if led_on else (110, 40, 36, 255)
    paint(img, led, colour)
    keys = blank_mask()
    kd = ImageDraw.Draw(keys)
    for row in range(2):
        for col in range(5):
            x = 170 + col * 140
            y = top + 280 + row * 70
            kd.rounded_rectangle([x, y, x + 110, y + 50], radius=12, fill=255)
    paint(img, keys, (150, 158, 166, 255))
    return img


def defuse():
    frames_dir = OUT / "defuse_frames"
    frames_dir.mkdir(exist_ok=True)
    for f in frames_dir.glob("*.png"):
        f.unlink()
    seq = []
    steps = 16
    for i in range(steps):
        seq.append(defuse_frame(i / (steps - 1), i % 4 < 2, False))
    seq += [defuse_frame(1, True, True)] * 12
    for i, fr in enumerate(seq):
        fr.resize((128, 128), Image.LANCZOS).save(frames_dir / f"f{i:02d}.png")
    out = OUT / "meow-defuse.gif"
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


if __name__ == "__main__":
    save(vertigo(), OUT / "meow-vertigo.png")
    defuse()
