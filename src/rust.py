"""meow-rust: an original orange crab-cat with raised pincers and little legs, for the Rust language."""

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw

import kalyan as k
import nando as n
from kalyan import DARK, O, P, grow, layer_p, on_head_canvas
from nando import EYE_Y, LX, MID, RX

ORANGE = (240, 82, 20, 255)
ORANGE_DARK = (190, 52, 10, 255)
WHITE = (255, 255, 255, 255)
Z = 160  # extra margin around the head canvas for the pincers
Q = P + 2 * Z
MX, EY = MID + O + Z, EYE_Y + O + Z
L, R = n.FX + O + Z, n.FX + n.FW + O + Z


def orange_head():
    img = on_head_canvas(n.blank_blob(whiskers=False))
    a = np.asarray(img).astype(float)
    lum = a[..., :3] @ [0.299, 0.587, 0.114]
    rgb = n.gradient_map(
        lum,
        [
            (0, (110, 30, 0)),
            (120, (205, 62, 12)),
            (175, (246, 92, 26)),
            (255, (255, 160, 100)),
        ],
    )
    head = Image.fromarray(
        np.dstack([rgb, a[..., 3]]).clip(0, 255).astype(np.uint8), "RGBA"
    )
    big = Image.new("RGBA", (Q, Q), (0, 0, 0, 0))
    big.alpha_composite(head, (Z, Z))
    return big


def claw(m, cx, cy, r, open_deg):
    """A pincer: a disc with a wedge cut out, the opening facing open_deg."""
    d = ImageDraw.Draw(m)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    d.pieslice(
        [cx - r * 1.3, cy - r * 1.3, cx + r * 1.3, cy + r * 1.3],
        open_deg - 24,
        open_deg + 24,
        fill=0,
    )


def limbs(head):
    back = Image.new("L", (Q, Q), 0)
    d = ImageDraw.Draw(back)
    bottom = np.nonzero(np.asarray(head.getchannel("A")) > 127)[0].max()
    for s, x0 in ((-1, L), (1, R)):
        # Arm up to a raised pincer, opening upward and outward.
        cx, cy = x0 + s * 110, EY - 260
        d.line(
            [(x0 - s * 60, EY + 60), (x0 + s * 70, EY - 60), (cx, cy)],
            fill=255,
            width=80,
            joint="curve",
        )
        claw(back, cx, cy, 135, 270 + s * 30)
        # Three little legs.
        for i in range(3):
            y = bottom - 230 + i * 85
            d.line(
                [(x0 - s * 80, y), (x0 + s * 70, y + 40), (x0 + s * 95, y + 110)],
                fill=255,
                width=36,
                joint="curve",
            )
    return back


def rust():
    head = orange_head()
    back = limbs(head)
    out = layer_p(back, ORANGE_DARK)
    out.putalpha(
        ImageChops.subtract(out.getchannel("A"), grow(head.getchannel("A"), 16))
    )
    out.alpha_composite(head)
    d = ImageDraw.Draw(out)
    for cx in (LX + O + Z, RX + O + Z):
        d.ellipse([cx - 52, EY - 55, cx + 52, EY + 55], fill=DARK)
        d.ellipse([cx + 8, EY - 36, cx + 30, EY - 14], fill=WHITE)
    # Happy open smile.
    d.chord([MX - 110, EY + 70, MX + 110, EY + 230], 0, 180, fill=(70, 20, 10, 255))
    d.chord([MX - 60, EY + 160, MX + 60, EY + 230], 0, 180, fill=(250, 130, 120, 255))
    return out


if __name__ == "__main__":
    k.OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else k.HERE / "out-rust"
    k.OUT.mkdir(parents=True, exist_ok=True)
    k.save(rust(), "a-drawn")
