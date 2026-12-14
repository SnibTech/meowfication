"""Draw meow-furia: the meow blob as a black panther, in black and white, with fierce brows."""

import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from meowlib import FACE_SRC, S, blank_mask, paint, save

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)

fw = 820
fh = round(FACE_SRC.height * fw / FACE_SRC.width)
src = FACE_SRC.resize((fw, fh), Image.LANCZOS)

# Recolour: yellow fur to near-black, the dark features (eyes, mouth, whiskers) to white.
rgb = src.convert("RGB")
lum = rgb.convert("L")
features = lum.point(lambda v: 255 if v < 110 else 0).filter(ImageFilter.MaxFilter(3))
fur = Image.new("RGBA", (fw, fh), (34, 34, 38, 255))
shade = Image.new("RGBA", (fw, fh), (62, 62, 70, 255))
# The original blush becomes a faint grey sheen on the cheeks.
blush = ImageChops.subtract(rgb.getchannel("G"), Image.new("L", (fw, fh), 0)).point(
    lambda v: 255 if v < 160 else 0
)
panther = Image.composite(shade, fur, blush.filter(ImageFilter.GaussianBlur(18)))
panther = Image.composite(
    Image.new("RGBA", (fw, fh), (255, 255, 255, 255)), panther, features
)
panther.putalpha(src.getchannel("A"))

img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
fx, fy = (S - fw) // 2, (S - fh) // 2 + 40
layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
layer.alpha_composite(panther, (fx, fy))
mask = layer.getchannel("A").point(lambda v: 255 if v > 127 else 0)

# White rim so the black cat shows on dark Slack.
rim = mask.filter(ImageFilter.MaxFilter(25))
paint(img, rim, (255, 255, 255, 255))
img.alpha_composite(layer)

# Angry brows above the eyes.
brows = blank_mask()
bd = ImageDraw.Draw(brows)
ey = fy + round(fh * 0.27)
for ex, direction in ((fx + round(fw * 0.28), 1), (fx + round(fw * 0.70), -1)):
    bd.line(
        [(ex - 75 * direction, ey - 50), (ex + 60 * direction, ey + 5)],
        fill=255,
        width=34,
    )
paint(img, ImageChops.multiply(brows, mask), (255, 255, 255, 255))

save(img, OUT / "meow-furia.png")
