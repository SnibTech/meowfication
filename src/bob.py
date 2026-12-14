"""meow-bob: Bob's robot head (the InFrame Slack bot), with cat ears instead of the antenna."""

from PIL import Image, ImageChops, ImageDraw, ImageFilter

S = 1024
NAVY = (47, 60, 77, 255)
GOLD = (232, 186, 64, 255)


def smooth(m, blur=6):
    return m.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: 255 if v > 127 else 0)


def bob():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(img).rounded_rectangle([0, 0, S - 1, S - 1], 200, fill=NAVY)
    m = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(m)
    y0 = 40
    for cx in (320, 704):
        d.ellipse([cx - 72, 534 + y0 - 72, cx + 72, 534 + y0 + 72], fill=255)
    d.polygon([(330, 380 + y0), (350, 205 + y0), (490, 360 + y0)], fill=255)
    d.polygon([(694, 380 + y0), (674, 205 + y0), (534, 360 + y0)], fill=255)
    m = smooth(m, 10)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([320, 344 + y0, 704, 724 + y0], 46, fill=255)
    d.rounded_rectangle([368, 392 + y0, 656, 676 + y0], 8, fill=0)
    for cx in (442, 582):
        d.ellipse([cx - 34, 494 + y0 - 34, cx + 34, 494 + y0 + 34], fill=255)
    d.rectangle([414, 584 + y0, 610, 628 + y0], fill=255)
    gold = Image.new("RGBA", (S, S), GOLD)
    gold.putalpha(m)
    img.alpha_composite(gold)
    return img


if __name__ == "__main__":
    from pathlib import Path

    out = Path(__file__).parent / "out-bob"
    out.mkdir(exist_ok=True)
    im = bob()
    im.save(out / "a-drawn-1024.png")
    im.resize((128, 128), Image.BOX).save(out / "a-drawn.png", optimize=True)
    print((out / "a-drawn.png").stat().st_size)
