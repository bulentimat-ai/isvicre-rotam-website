#!/usr/bin/env python3
"""Cut the illustrations out of Vialta's onboarding screenshots (1320x2868).

Usage: python3 tools/prepare-onboarding.py SRC_DIR
SRC_DIR holds hiker.png (first onboarding page) and one screenshot per
"Explore Vialta" card: today, plan, offline, weather, compass, flyover,
watch, devices, safety (.png). Writes assets/img/onboarding/*.avif|webp.
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent.parent / "assets/img/onboarding"
CARDS = ["today", "plan", "offline", "weather", "compass", "flyover", "watch", "devices", "safety"]
# Card art of the centred card, in screenshot pixels.
CARD_BOX = (192, 1284, 1128, 1884)
CARD_RADIUS = 58


def save(img, name, widths):
    for w in widths:
        h = round(img.height * w / img.width)
        r = img.resize((w, h), Image.LANCZOS) if w != img.width else img
        r.save(OUT / f"{name}-{w}.avif", quality=62)
        r.save(OUT / f"{name}-{w}.webp", quality=82, method=6)


def card(path):
    art = Image.open(path).convert("RGB").crop(CARD_BOX)
    # The card's top corners are rounded over the grey page: paint them in the
    # card's own background so the art can sit in any rounded frame.
    w, r = art.width, CARD_RADIUS
    fill = art.copy()
    d = ImageDraw.Draw(fill)
    d.rectangle((0, 0, r, r), fill=art.getpixel((r + 6, 3)))
    d.rectangle((w - 1 - r, 0, w - 1, r), fill=art.getpixel((w - 7 - r, 3)))
    mask = Image.new("L", art.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, art.height + r), r, fill=255)
    return Image.composite(art, fill, mask)


def main(src):
    src = Path(src)
    OUT.mkdir(parents=True, exist_ok=True)
    first = Image.open(src / "hiker.png").convert("RGB")
    save(first.crop((0, 320, 1320, 1820)), "scene-hiker", [660, 1320])
    sunset = Image.open(src / "today.png").convert("RGB")
    save(sunset.crop((0, 312, 1320, 1030)), "scene-cablecar", [800, 1320])
    for name in CARDS:
        save(card(src / f"{name}.png"), f"card-{name}", [480, 936])
    print("wrote", len(list(OUT.iterdir())), "files to", OUT)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
