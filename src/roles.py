"""Role meows in the meow-broker family: sales, ceo, cto, software-engineer, customer-service, chief-of-staff."""

import math
import sys
from pathlib import Path

from meowlib import S, blank_mask, face, face_height, lines, paint, put, save
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = Path(sys.argv[1])
WHITE = (255, 255, 255, 255)
INK = (40, 40, 40, 255)
NAVY = (40, 58, 96, 255)
NAVY_LINE = (28, 40, 70, 255)
FW = 600
FX = (S - FW) // 2 - 70
FY = 800 - face_height(FW)
K = FW / 876
EYES = [(FX + 247 * K, FY + 303 * K), (FX + 563 * K, FY + 303 * K)]
CX = FX + FW / 2
HEAD_TOP = FY + 70 * K
MOUTH = (FX + 380 * K, FY + 460 * K)
MONO = "/System/Library/Fonts/Supplemental/Courier New Bold.ttf"


def smooth(m, blur=10):
    return m.filter(ImageFilter.GaussianBlur(blur)).point(
        lambda v: 255 if v > 127 else 0
    )


def shoulders(img, colour):
    body = blank_mask()
    ImageDraw.Draw(body).rounded_rectangle([150, 760, 874, 1060], radius=150, fill=255)
    ImageDraw.Draw(body).rectangle([0, 1000, S, S], fill=0)
    put(img, body, colour)
    return body


def suit(img, colour=NAVY, line=NAVY_LINE, tie=(214, 64, 64, 255), shirt=WHITE):
    body = shoulders(img, colour)
    sh = blank_mask()
    ImageDraw.Draw(sh).polygon([(420, 760), (604, 760), (512, 1000)], fill=255)
    paint(img, sh, shirt)
    paint(
        img,
        lines(body, [[(400, 760), (512, 1000)], [(624, 760), (512, 1000)]], 14),
        line,
    )
    if tie:
        t = blank_mask()
        td = ImageDraw.Draw(t)
        td.polygon([(482, 790), (542, 790), (530, 830), (494, 830)], fill=255)
        td.polygon(
            [(494, 830), (530, 830), (556, 950), (512, 1000), (468, 950)], fill=255
        )
        paint(img, t, tie)


def head(img):
    face(img, FW, FX, FY)


def sales():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    suit(img, tie=(46, 160, 90, 255))
    head(img)
    # A rising green trend arrow, top right.
    arrow = blank_mask()
    ad = ImageDraw.Draw(arrow)
    pts = [(640, 560), (750, 430), (820, 490), (950, 300)]
    ad.line(pts, fill=255, width=60, joint="curve")
    ad.polygon([(900, 230), (1000, 210), (985, 320)], fill=255)
    put(img, smooth(arrow, 6), (46, 160, 90, 255), 16)
    # A gold coin.
    coin = blank_mask()
    ImageDraw.Draw(coin).ellipse([790, 640, 990, 840], fill=255)
    put(img, coin, (240, 180, 40, 255), 16)
    font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Black.ttf", 140)
    ImageDraw.Draw(img).text(
        (890, 745), "$", font=font, fill=(160, 110, 10, 255), anchor="mm"
    )
    return img


def ceo():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    suit(img, colour=(52, 52, 62, 255), line=(28, 28, 34, 255), tie=(150, 30, 50, 255))
    head(img)
    crown = blank_mask()
    cd = ImageDraw.Draw(crown)
    base_y, w = HEAD_TOP + 15, 330
    x0, x1 = CX - w / 2, CX + w / 2
    cd.polygon(
        [
            (x0, base_y),
            (x0 - 10, base_y - 190),
            (x0 + 80, base_y - 90),
            (CX, base_y - 230),
            (x1 - 80, base_y - 90),
            (x1 + 10, base_y - 190),
            (x1, base_y),
        ],
        fill=255,
    )
    cd.rounded_rectangle([x0 - 10, base_y - 50, x1 + 10, base_y + 30], 16, fill=255)
    put(img, crown, (245, 190, 40, 255), 16)
    d = ImageDraw.Draw(img)
    for x, c in (
        (x0 + 60, (220, 50, 60, 255)),
        (CX, (50, 110, 210, 255)),
        (x1 - 60, (220, 50, 60, 255)),
    ):
        d.ellipse([x - 22, base_y - 32, x + 22, base_y + 12], fill=c)
    return img


def gear(img, cx, cy, r, colour):
    g = blank_mask()
    gd = ImageDraw.Draw(g)
    gd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    for i in range(8):
        t = math.pi / 4 * i
        gd.line(
            [(cx, cy), (cx + (r + 45) * math.cos(t), cy + (r + 45) * math.sin(t))],
            fill=255,
            width=70,
        )
    put(img, g, colour, 16)
    ImageDraw.Draw(img).ellipse(
        [cx - r * 0.45, cy - r * 0.45, cx + r * 0.45, cy + r * 0.45], fill=(0, 0, 0, 0)
    )


def cto():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    # Blazer over a black tee, no tie.
    suit(
        img,
        colour=(80, 86, 100, 255),
        line=(50, 54, 64, 255),
        tie=None,
        shirt=(30, 30, 34, 255),
    )
    head(img)
    d = ImageDraw.Draw(img)
    for x, y in EYES:
        d.ellipse([x - 75, y - 75, x + 75, y + 75], outline=INK, width=16)
    d.line(
        [(EYES[0][0] + 75, EYES[0][1] - 10), (EYES[1][0] - 75, EYES[1][1] - 10)],
        fill=INK,
        width=14,
    )
    gear(img, 860, 300, 100, (90, 110, 140, 255))
    return img


def code_glyph(d, cx, cy, size, fill):
    font = ImageFont.truetype(MONO, size)
    d.text((cx, cy), "</>", font=font, fill=fill, anchor="mm")


def software_engineer():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    grey = (110, 116, 128, 255)
    body = shoulders(img, grey)
    # Hood behind the neck and drawstrings.
    hood = blank_mask()
    ImageDraw.Draw(hood).ellipse([300, 700, 724, 880], fill=255)
    paint(img, hood, (90, 96, 108, 255))
    d = ImageDraw.Draw(img)
    for x in (440, 584):
        d.line([(x, 840), (x, 960)], fill=WHITE, width=14)
        d.ellipse([x - 14, 950, x + 14, 978], fill=WHITE)
    head(img)
    # Headphones over the head.
    hp = blank_mask()
    hd = ImageDraw.Draw(hp)
    hd.arc(
        [FX + 40, HEAD_TOP - 60, FX + FW - 40, FY + 520 * K],
        180,
        360,
        fill=255,
        width=40,
    )
    hd.rounded_rectangle(
        [FX + 10, EYES[0][1] - 40, FX + 90, EYES[0][1] + 150], 36, fill=255
    )
    hd.rounded_rectangle(
        [FX + FW - 90, EYES[0][1] - 40, FX + FW - 10, EYES[0][1] + 150], 36, fill=255
    )
    put(img, hp, (40, 44, 52, 255), 12)
    # Laptop in front, lid showing code.
    lap = blank_mask()
    ld = ImageDraw.Draw(lap)
    ld.rounded_rectangle([600, 640, 990, 900], 24, fill=255)
    ld.polygon([(570, 900), (1015, 900), (990, 960), (595, 960)], fill=255)
    put(img, lap, (190, 196, 206, 255), 16)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([625, 665, 965, 880], 14, fill=(28, 32, 40, 255))
    code_glyph(d, 795, 772, 130, (90, 220, 130, 255))
    return img


def customer_service():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    teal = (30, 150, 160, 255)
    body = shoulders(img, teal)
    collar = blank_mask()
    ImageDraw.Draw(collar).polygon([(430, 760), (594, 760), (512, 860)], fill=255)
    paint(img, collar, (20, 110, 120, 255))
    head(img)
    # Headset: band over the head, ear cup and a mic boom to the mouth.
    hs = blank_mask()
    hd = ImageDraw.Draw(hs)
    hd.arc(
        [FX + 40, HEAD_TOP - 60, FX + FW - 40, FY + 520 * K],
        180,
        360,
        fill=255,
        width=34,
    )
    hd.rounded_rectangle(
        [FX + 10, EYES[0][1] - 40, FX + 90, EYES[0][1] + 140], 36, fill=255
    )
    hd.line(
        [
            (FX + 70, EYES[0][1] + 120),
            (FX + 180, MOUTH[1] + 40),
            (MOUTH[0] - 90, MOUTH[1] + 50),
        ],
        fill=255,
        width=22,
        joint="curve",
    )
    hd.ellipse([MOUTH[0] - 120, MOUTH[1] + 20, MOUTH[0] - 60, MOUTH[1] + 80], fill=255)
    put(img, hs, (40, 44, 52, 255), 12)
    # Speech bubble with a heart.
    bub = blank_mask()
    bd = ImageDraw.Draw(bub)
    bd.rounded_rectangle([700, 160, 1000, 420], 90, fill=255)
    bd.polygon([(740, 380), (830, 400), (700, 500)], fill=255)
    put(img, bub, WHITE, 16)
    heart = blank_mask()
    hd = ImageDraw.Draw(heart)
    hx, hy = 850, 285
    hd.ellipse([hx - 75, hy - 60, hx + 5, hy + 20], fill=255)
    hd.ellipse([hx - 5, hy - 60, hx + 75, hy + 20], fill=255)
    hd.polygon([(hx - 72, hy - 5), (hx + 72, hy - 5), (hx, hy + 85)], fill=255)
    paint(img, heart, (230, 60, 90, 255))
    rim = blank_mask()
    ImageDraw.Draw(rim).rounded_rectangle(
        [700, 160, 1000, 420], 90, outline=255, width=10
    )
    paint(img, rim, (180, 186, 198, 255))
    return img


def chief_of_staff():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    suit(img, colour=(70, 74, 84, 255), line=(45, 48, 56, 255), tie=(60, 110, 200, 255))
    head(img)
    # Clipboard with a checklist.
    cb = blank_mask()
    ImageDraw.Draw(cb).rounded_rectangle([700, 180, 1000, 580], 30, fill=255)
    put(img, cb, (150, 105, 60, 255), 16)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([725, 230, 975, 560], 12, fill=WHITE)
    d.rounded_rectangle([790, 160, 910, 230], 20, fill=(170, 176, 188, 255))
    for i in range(3):
        y = 290 + i * 90
        d.line(
            [(745, y), (770, y + 25), (810, y - 25)],
            fill=(46, 160, 90, 255),
            width=16,
            joint="curve",
        )
        d.rounded_rectangle([830, y - 8, 950, y + 12], 10, fill=(150, 160, 178, 255))
    return img


ALL = {
    "sales": sales,
    "ceo": ceo,
    "cto": cto,
    "software-engineer": software_engineer,
    "customer-service": customer_service,
    "chief-of-staff": chief_of_staff,
}

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name in sys.argv[2:] or ALL:
        img = ALL[name]()
        img.save(OUT / f"{name}-1024.png")
        save(img, OUT / f"{name}.png")
