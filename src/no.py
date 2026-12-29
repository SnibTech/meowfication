"""meow-no: the meow shakes its head, eyes shut and frowning, under a red NO bubble."""

import functools
import math

from PIL import Image, ImageChops, ImageDraw

from meowlib import S, blank_mask, paint, put
from nando import DARK, blank_blob, to_canvas
from scenes import RED, WHITE, canvas, text_mask

# Feature positions in the source face's own pixels; the face is symmetric about MID.
MID, EYE_DX, EYE_Y = 388, 158, 300
WHISKERS = (
    ((-304, 400), (-234, 409), (-180, 439), (-242, 436)),
    ((-298, 510), (-231, 477), (-173, 477), (-233, 507)),
)
HEAD = 760


@functools.cache
def bare():
    return blank_blob(whiskers=False)


def head(turn):
    """turn in [-1, 1]: the features slide round the head, bunching up on the side it turns to."""
    img = bare().copy()
    marks = canvas()
    d = ImageDraw.Draw(marks)

    def at(x, y):
        # Treat the face as a cylinder, so features near its edge move less.
        return to_canvas(MID + 420 * math.sin(math.asin(x / 420) + 0.3 * turn), y)

    for side in (-1, 1):
        # Shut eyes as arcs, under brows that slant down to the middle.
        d.line([at(side * (EYE_DX + u * 62), EYE_Y + 34 * (1 - u * u)) for u in (-1, -0.6, -0.2, 0.2, 0.6, 1)], fill=DARK, width=30, joint="curve")
        d.line([at(side * (EYE_DX - 78), EYE_Y - 48), at(side * (EYE_DX + 66), EYE_Y - 104)], fill=DARK, width=32)
        for w in WHISKERS:
            d.polygon([at(-side * x, y) for x, y in w], fill=DARK)
    d.line([at(80 * u, 480 - 46 * (1 - u * u)) for u in (-1, -0.7, -0.35, 0, 0.35, 0.7, 1)], fill=DARK, width=28, joint="curve")
    marks.putalpha(ImageChops.multiply(marks.getchannel("A"), img.getchannel("A")))
    img.alpha_composite(marks)
    return img


def no(t):
    """t in [0, 1) is one shake, left and back right."""
    turn = math.sin(math.tau * t)
    img = canvas()
    h = head(turn).resize((HEAD, HEAD), Image.LANCZOS)
    img.alpha_composite(h, (round(110 + 26 * turn), S - HEAD + 40))

    # The bubble swells at each end of the shake.
    k = 1 + 0.07 * abs(turn)
    cx, cy, w, hh = 770, 175, 215 * k, 140 * k
    bubble = blank_mask()
    d = ImageDraw.Draw(bubble)
    d.rounded_rectangle([cx - w, cy - hh, cx + w, cy + hh], 80, fill=255)
    d.polygon([(cx - 130, cy + hh - 30), (cx - 10, cy + hh - 30), (cx - 130, cy + hh + 85)], fill=255)
    put(img, bubble, RED, 16)
    paint(img, text_mask("NO", round(190 * k), (cx, cy)), WHITE)
    return img
