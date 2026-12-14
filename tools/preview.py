"""Preview emoji the way Slack shows them: on white, on Slack's dark background, and at 32 px.

    python tools/preview.py <folder> <name> [<name> ...]

Reads <name>-1024.png when it exists (else <name>.png or <name>.gif) and writes <folder>/preview.png.
"""

import sys
from pathlib import Path

from PIL import Image, ImageDraw


def load(folder: Path, name: str, big: bool) -> Image.Image:
    for candidate in ([f"{name}-1024.png"] if big else []) + [f"{name}.png", f"{name}.gif"]:
        if (folder / candidate).exists():
            return Image.open(folder / candidate).convert("RGBA")
    raise SystemExit(f"No {name}.png or {name}.gif in {folder}")


def main() -> None:
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    folder, names = Path(sys.argv[1]), sys.argv[2:]
    sheet = Image.new("RGBA", (len(names) * 280 + 20, 620), (255, 255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for i, name in enumerate(names):
        x = 20 + i * 280
        sheet.alpha_composite(load(folder, name, big=True).resize((256, 256), Image.LANCZOS), (x, 20))
        dark = Image.new("RGBA", (256, 256), (26, 29, 33, 255))
        dark.alpha_composite(load(folder, name, big=False).resize((256, 256), Image.LANCZOS))
        sheet.alpha_composite(dark, (x, 300))
        sheet.alpha_composite(load(folder, name, big=False).resize((32, 32), Image.LANCZOS), (x, 570))
        d.text((x + 40, 580), name, fill=(0, 0, 0, 255))
    out = folder / "preview.png"
    sheet.save(out)
    print(out)


if __name__ == "__main__":
    main()
