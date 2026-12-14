"""meow-nando-animated: the drawn Nando meow looks around, blinks, then waggles his brows
and wiggles his moustache at you."""

import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

from nando import BLANK, DARK, EYE_Y, HAIR, LX, MID, RX, layer, moustache_mask, wide_eye

OUT = Path(__file__).parent / "out-nando-anim"
YELLOW = (250, 190, 30, 255)

# Per frame: (pupil look, brow lift, moustache tip drop, moustache lift, eyes closed)
SEQ = (
    [(0, 0, 150, 0, False)] * 3
    + [(0, 0, 150, 0, True)]
    + [(0, 0, 150, 0, False)] * 2
    + [(-30, 0, 150, 0, False)] * 3
    + [(30, 0, 150, 0, False)] * 3
    + [(0, 0, 150, 0, False)]
    + [
        (0, 34, 135, -18, False),
        (0, 0, 168, 4, False),
        (0, 34, 135, -18, False),
        (0, 0, 168, 4, False),
        (0, 34, 135, -18, False),
        (0, 0, 150, 0, False),
    ]
    + [(0, 0, 150, 0, False)] * 3
)


def frame(look, lift, tips, up, closed):
    img = BLANK.copy()
    d = ImageDraw.Draw(img)
    for cx, s in ((LX - 10, 1), (RX + 10, -1)):
        if closed:
            d.arc(
                [cx - 82, EYE_Y - 30, cx + 82, EYE_Y + 50],
                200,
                340,
                fill=DARK,
                width=16,
            )
        else:
            wide_eye(img, cx, EYE_Y + 10, look=look)
        d.line(
            [
                (cx - 85 * s, EYE_Y - 75 - lift),
                (cx - 10 * s, EYE_Y - 110 - lift * 1.3),
                (cx + 75 * s, EYE_Y - 95 - lift),
            ],
            fill=HAIR,
            width=30,
            joint="curve",
        )
    d.arc(
        [MID - 55, EYE_Y + 235, MID + 55, EYE_Y + 290],
        20,
        160,
        fill=(150, 60, 50, 255),
        width=16,
    )
    m = moustache_mask(MID, EYE_Y + 145 + up, w=560, h=tips)
    img.alpha_composite(layer(m, HAIR))
    return img


def main():
    OUT.mkdir(exist_ok=True)
    for f in OUT.glob("f*.png"):
        f.unlink()
    frames = [frame(*s) for s in SEQ]
    frames[0].save(OUT / "still-1024.png")
    runs = []
    for spec, fr in zip(SEQ, frames):
        if runs and runs[-1][0] == spec:
            runs[-1][2] += 1
        else:
            runs.append([spec, fr, 1])
    listing = []
    for i, (_, fr, count) in enumerate(runs):
        fr.resize((128, 128), Image.LANCZOS).save(OUT / f"f{i:02d}.png")
        listing += [f"file 'f{i:02d}.png'", f"duration {count / 8}"]
    listing.append(f"file 'f{len(runs) - 1:02d}.png'")
    (OUT / "list.txt").write_text("\n".join(listing) + "\n")
    gif = OUT / "meow-nando-animated.gif"
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
            "-i", str(OUT / "list.txt"),
            "-filter_complex",
            "[0:v]split[a][b];[a]palettegen=reserve_transparent=1:stats_mode=full[p];[b][p]paletteuse=alpha_threshold=128:dither=none",
            "-fps_mode", "vfr", "-loop", "0", str(gif),
        ],
        check=True,
    )
    print(gif.name, gif.stat().st_size, "bytes", len(frames), "frames")


if __name__ == "__main__":
    main()
