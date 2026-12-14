"""AI and big-tech meows: gemini, claude, gpt, anthropic, openai, google, apple.

Brand colours plus one generic motif each; no logos are copied.
"""

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw

import kalyan as k
from kalyan import grow, layer_p
from tech import (
    EY,
    EYES,
    MX,
    WHITE,
    L,
    Q,
    R,
    behind,
    dot_eyes,
    head,
    mask,
    put,
    smile,
)

CLAY = (217, 119, 87, 255)
CREAM = (240, 238, 230, 255)
SLATE = (20, 20, 19, 255)


def chat_bubble(img, fill, dots):
    """A speech bubble with three typing dots, top right."""
    m = mask()
    d = ImageDraw.Draw(m)
    x0, y0, x1, y1 = R - 110, EY - 600, R + 260, EY - 340
    d.rounded_rectangle([x0, y0, x1, y1], 110, fill=255)
    d.polygon([(x0 + 90, y1 - 30), (x0 + 200, y1 - 30), (x0 + 40, y1 + 90)], fill=255)
    put(img, grow(m, 14), (190, 196, 206, 255), gap=12)
    img.alpha_composite(layer_p(m, fill))
    d = ImageDraw.Draw(img)
    cy = (y0 + y1) / 2
    for i in (-1, 0, 1):
        cx = (x0 + x1) / 2 + i * 105
        d.ellipse([cx - 32, cy - 32, cx + 32, cy + 32], fill=dots)


def asterisk(d, cx, cy, arms, length, width, fill):
    for a in range(arms):
        t = math.pi * 2 * a / arms - math.pi / 2
        ex, ey = cx + length * math.cos(t), cy + length * math.sin(t)
        d.line([(cx, cy), (ex, ey)], fill=fill, width=width)
        d.ellipse(
            [ex - width / 2, ey - width / 2, ex + width / 2, ey + width / 2], fill=fill
        )
    d.ellipse(
        [cx - width * 0.7, cy - width * 0.7, cx + width * 0.7, cy + width * 0.7],
        fill=fill,
    )


def diagonal(a_img, b_img, c_img=None):
    """Blend heads along the top-left to bottom-right diagonal."""
    yy, xx = np.mgrid[0:Q, 0:Q]
    t = np.clip(((xx - L) + (yy - (EY - 400))) / ((R - L) + 900), 0, 1)
    out = np.asarray(a_img).astype(float)
    b = np.asarray(b_img).astype(float)
    if c_img is None:
        out = out * (1 - t[..., None]) + b * t[..., None]
    else:
        c = np.asarray(c_img).astype(float)
        t1, t2 = np.clip(t * 2, 0, 1)[..., None], np.clip(t * 2 - 1, 0, 1)[..., None]
        out = np.where(t[..., None] < 0.5, out * (1 - t1) + b * t1, b * (1 - t2) + c * t2)
    return Image.fromarray(out.clip(0, 255).astype(np.uint8), "RGBA")


def gemini():
    """Google's Gemini: a blue-to-violet gradient cat with a big gradient sparkle."""
    blue = head((20, 50, 120), (50, 100, 200), (66, 133, 244), (160, 195, 250))
    violet = head((60, 30, 110), (120, 85, 180), (155, 114, 203), (210, 185, 240))
    pink = head((110, 30, 70), (190, 80, 130), (215, 110, 160), (240, 190, 215))
    img = diagonal(blue, violet, pink)
    dot_eyes(img)
    smile(img)
    # Four-point sparkle with curved sides, filled with the same gradient.
    cx, cy, r = R + 20, EY + 300, 260
    m = mask()
    pts = []
    for i in range(64):
        t = 2 * math.pi * i / 64
        # Astroid-like curve: tips on the axes, sides bowed in.
        x = math.copysign(abs(math.cos(t)) ** 3, math.cos(t))
        y = math.copysign(abs(math.sin(t)) ** 3, math.sin(t))
        pts.append((cx + r * x, cy + r * y))
    ImageDraw.Draw(m).polygon(pts, fill=255)
    m = m.resize((Q, Q))
    # The sparkle's own gradient, blue at its top-left tip to pink at the bottom-right.
    yy, xx = np.mgrid[0:Q, 0:Q]
    t = np.clip(((xx - (cx - r)) + (yy - (cy - r))) / (4 * r), 0, 1)[..., None]
    c0, c1, c2 = (np.array(c, float) for c in ((66, 133, 244), (155, 114, 203), (217, 101, 112)))
    rgb = np.where(t < 0.5, c0 + (c1 - c0) * (t * 2), c1 + (c2 - c1) * (t * 2 - 1))
    grad = Image.fromarray(np.dstack([rgb, np.full((Q, Q), 255.0)]).astype(np.uint8), "RGBA")
    img.putalpha(ImageChops.subtract(img.getchannel("A"), grow(m, 16)))
    grad.putalpha(m)
    img.alpha_composite(grad)
    return img


def claude():
    img = head((120, 50, 30), (190, 95, 65), (217, 119, 87), (240, 180, 155))
    dot_eyes(img)
    smile(img)
    # The thinking spinner glyph (✻) on a cream badge.
    cx, cy, r = R + 40, EY + 360, 170
    m = mask()
    ImageDraw.Draw(m).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    put(img, m, CREAM)
    asterisk(ImageDraw.Draw(img), cx, cy, 8, 105, 40, CLAY)
    return img


def gpt():
    """ChatGPT: the green cat typing in a chat, above a message box with a send button."""
    img = head((5, 70, 55), (12, 130, 100), (16, 163, 127), (120, 210, 185))
    dot_eyes(img)
    smile(img)
    chat_bubble(img, WHITE, (16, 130, 100, 255))
    bottom = np.nonzero(np.asarray(img.getchannel("A")) > 127)[0].max()
    x0, y0, x1, y1 = L - 40, bottom - 150, R + 40, bottom + 60
    box = mask()
    ImageDraw.Draw(box).rounded_rectangle([x0, y0, x1, y1], 105, fill=255)
    put(img, grow(box, 14), (190, 196, 206, 255), gap=12)
    img.alpha_composite(layer_p(box, WHITE))
    d = ImageDraw.Draw(img)
    cy, bx, r = (y0 + y1) / 2, x1 - 110, 78
    d.ellipse([bx - r, cy - r, bx + r, cy + r], fill=SLATE)
    d.line([(bx, cy + 42), (bx, cy - 40)], fill=WHITE, width=22)
    d.line([(bx - 38, cy - 4), (bx, cy - 44), (bx + 38, cy - 4)], fill=WHITE, width=22, joint="curve")
    # Placeholder text line.
    d.rounded_rectangle([x0 + 90, cy - 16, x0 + 520, cy + 16], 16, fill=(205, 208, 214, 255))
    return img


def anthropic():
    """Ivory scholar: round glasses and a clay bow tie."""
    img = head((150, 145, 130), (215, 210, 195), (240, 238, 230), (252, 251, 247))
    d = ImageDraw.Draw(img)
    for cx in EYES:
        d.ellipse([cx - 95, EY - 95, cx + 95, EY + 95], outline=SLATE, width=22)
        d.ellipse([cx - 38, EY - 40, cx + 38, EY + 40], fill=SLATE)
        d.ellipse([cx + 6, EY - 26, cx + 24, EY - 8], fill=WHITE)
    d.line([(EYES[0] + 95, EY - 10), (EYES[1] - 95, EY - 10)], fill=SLATE, width=20)
    d.arc([MX - 70, EY + 90, MX + 70, EY + 170], 20, 160, fill=SLATE, width=18)
    # Bow tie at the chin.
    bottom = np.nonzero(np.asarray(img.getchannel("A")) > 127)[0].max()
    m = mask()
    bd = ImageDraw.Draw(m)
    cy = bottom - 20
    bd.polygon(
        [
            (MX - 230, cy - 110),
            (MX - 20, cy - 25),
            (MX - 20, cy + 25),
            (MX - 230, cy + 110),
        ],
        fill=255,
    )
    bd.polygon(
        [
            (MX + 230, cy - 110),
            (MX + 20, cy - 25),
            (MX + 20, cy + 25),
            (MX + 230, cy + 110),
        ],
        fill=255,
    )
    bd.rounded_rectangle([MX - 55, cy - 60, MX + 55, cy + 60], 22, fill=255)
    put(img, m, CLAY, gap=14)
    # A light rim so the ivory head reads on white.
    a = img.getchannel("A")
    img = behind(img, grow(a, 10), (180, 174, 160, 255), gap=0)
    return img


def openai():
    """Sleek monochrome: a black cat with white eyes."""
    img = head((5, 5, 5), (20, 20, 22), (34, 34, 36), (80, 80, 84))
    d = ImageDraw.Draw(img)
    for cx in EYES:
        d.ellipse([cx - 62, EY - 62, cx + 62, EY + 62], fill=WHITE)
        d.ellipse([cx - 26, EY - 40, cx + 26, EY + 40], fill=SLATE)
    d.line(
        [(MX - 60, EY + 130), (MX, EY + 160), (MX + 60, EY + 130)],
        fill=WHITE,
        width=18,
        joint="curve",
    )
    # A light rim so the black head reads on dark backgrounds.
    a = img.getchannel("A")
    return behind(img, grow(a, 10), (200, 200, 205, 255), gap=0)


def google():
    """Four colours, one per quadrant."""
    cols = [
        ((20, 60, 140), (50, 105, 210), (66, 133, 244), (160, 195, 250)),
        ((130, 20, 15), (200, 50, 40), (234, 67, 53), (245, 160, 150)),
        ((150, 110, 0), (230, 170, 0), (251, 188, 5), (255, 225, 140)),
        ((10, 90, 40), (25, 140, 70), (52, 168, 83), (150, 215, 170)),
    ]
    img = head(*cols[0])
    quads = [
        (0, 0, MX, EY + 60),
        (MX, 0, Q, EY + 60),
        (0, EY + 60, MX, Q),
        (MX, EY + 60, Q, Q),
    ]
    order = [1, 0, 2, 3]  # red top-left, blue top-right, yellow, green
    for qi, ci in zip(range(4), order):
        part = head(*cols[ci])
        m = mask()
        ImageDraw.Draw(m).rectangle(quads[qi], fill=255)
        part.putalpha(ImageChops.multiply(part.getchannel("A"), m))
        img.alpha_composite(part)
    dot_eyes(img)
    smile(img)
    return img


def apple():
    """Apple the company: a brushed-silver cat with a leaf, a bite and a black turtleneck."""
    img = head((90, 92, 98), (160, 163, 170), (198, 201, 207), (240, 241, 244))
    bite = mask()
    for dy in (-90, 70):
        ImageDraw.Draw(bite).ellipse([R - 70, EY + 120 + dy - 105, R + 140, EY + 120 + dy + 105], fill=255)
    img.putalpha(ImageChops.subtract(img.getchannel("A"), bite))
    dot_eyes(img)
    ImageDraw.Draw(img).arc([MX - 70, EY + 90, MX + 70, EY + 170], 20, 160, fill=SLATE, width=18)
    top = np.nonzero(np.asarray(img.getchannel("A"))[:, int(MX)] > 127)[0].min()
    leaf = mask()
    ImageDraw.Draw(leaf).ellipse([MX - 30, top - 175, MX + 230, top - 30], fill=255)
    leaf = leaf.rotate(35, center=(MX + 30, top - 40))
    put(img, leaf, (60, 62, 68, 255), gap=14)
    # Black turtleneck at the chin.
    bottom = np.nonzero(np.asarray(img.getchannel("A")) > 127)[0].max()
    neck = mask()
    ImageDraw.Draw(neck).rounded_rectangle([MX - 330, bottom - 110, MX + 330, bottom + 90], 90, fill=255)
    put(img, neck, SLATE, gap=14)
    d = ImageDraw.Draw(img)
    for y in (bottom - 50, bottom + 10):
        d.line([(MX - 280, y), (MX + 280, y)], fill=(60, 60, 64, 255), width=10)
    # A light rim so the silver reads on white.
    return behind(img, grow(img.getchannel("A"), 8), (150, 152, 160, 255), gap=0)


ALL = {
    "gemini": gemini,
    "claude": claude,
    "gpt": gpt,
    "anthropic": anthropic,
    "openai": openai,
    "google": google,
    "apple": apple,
}

if __name__ == "__main__":
    k.OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else k.HERE / "out-llm"
    k.OUT.mkdir(parents=True, exist_ok=True)
    for name in sys.argv[2:] or ALL:
        k.save(ALL[name](), name)
