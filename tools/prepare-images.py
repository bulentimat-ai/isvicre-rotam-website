#!/usr/bin/env python3
"""Prepare the website's images: app screens, hero photograph, Open Graph cards and icons.

Usage:
  python3 tools/prepare-images.py SCREENS_DIR APP_ICON_PNG

SCREENS_DIR holds the raw iPhone screenshots (IMG_<n>.png, 1320 x 2868). Each screen gets a clean status bar
(9:41, full signal, full battery) in place of the captured one, and is written as AVIF and WebP at two widths
into assets/img/screens/. Personal data never leaves this script: the compass screen is cropped to the dial
(the captured address and coordinates are below it) and screens showing a real location are not listed.

Needs Pillow >= 11.2 (AVIF) and the Inter and Space Grotesk fonts (Space Grotesk ships in assets/fonts as WOFF2;
the script reads the TTF from the app repository when it is next to this one).
"""
import os
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "img"
INTER_SEMIBOLD = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"

# name -> (source number, crop box or None, dark status text?)
SCREENS = {
    "map-summer": ("9185", None),
    "map-winter": ("9184", None),
    "activities-winter": ("9189", None),
    "activities-summer": ("9190", None),
    "explore-ski-touring": ("9191", None),
    "route-via-alpina": ("9192", None),
    "route-card": ("9193", None),
    "route-aletsch": ("9194", None),
    "route-tools": ("9195", None),
    "terrain-3d": ("9196", None),
    "fly-along": ("9197", None),
    "plan-empty": ("9198", None),
    "my-routes": ("9199", None),
    "horizon": ("9186", None),
    "night-red": ("9188", None),
    "trip-settings": ("9217", None),
    "route-planner": ("9216", None),
    "radar": ("9215", None),
    "privacy": ("9214", None),
    "voice-settings": ("9213", None),
    "map-layers": ("9210", None),
    "settings-languages": ("9209", None),
    "trail-closures": ("9206", None),
    "avalanche": ("9205", None),
    "forecast-official": ("9204", None),
    "forecast-mountain": ("9203", None),
    "weather-horizon": ("9202", None),
}
# The compass screen was captured outside Switzerland: its place name, elevation and coordinates are replaced
# with a fixed Swiss place (Gornergrat above Zermatt) before anything is written.
COMPASS = "9187"
COMPASS_PLACE = ("Gornergrat, Zermatt", "3,089 m", "45.98380° N, 7.78450° E")

WIDTHS = (360, 720)


def find(src_dir: Path, number: str) -> Path:
    for p in src_dir.rglob(f"IMG_{number}.png"):
        return p
    raise FileNotFoundError(number)


def luminance(rgb):
    r, g, b = [c / 255 for c in rgb[:3]]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def heal(im: Image.Image, box):
    """Fill a box by blending the rows just above and below it, then soften: hides the captured status text."""
    x0, y0, x1, y1 = box
    top = im.crop((x0, max(y0 - 4, 0), x1, max(y0 - 3, 1))).resize((x1 - x0, 1))
    bot = im.crop((x0, y1 + 2, x1, y1 + 3)).resize((x1 - x0, 1))
    patch = Image.new("RGB", (x1 - x0, y1 - y0))
    for y in range(y1 - y0):
        t = y / max(y1 - y0 - 1, 1)
        patch.paste(Image.blend(top, bot, t), (0, y))
    patch = patch.filter(ImageFilter.GaussianBlur(6))
    im.paste(patch, (x0, y0))


def clean_status_bar(im: Image.Image) -> Image.Image:
    im = im.convert("RGB")
    sample = im.crop((150, 40, 1200, 150)).resize((1, 1)).getpixel((0, 0))
    dark_bg = luminance(sample) < 0.45
    ink = (255, 255, 255) if dark_bg else (0, 0, 0)
    heal(im, (110, 40, 470, 150))
    heal(im, (880, 40, 1240, 150))
    d = ImageDraw.Draw(im)
    font = ImageFont.truetype(INTER_SEMIBOLD, 50)
    d.text((282, 98), "9:41", font=font, fill=ink, anchor="mm")
    # signal bars
    x = 945
    for i, h in enumerate((14, 20, 27, 34)):
        d.rounded_rectangle((x + i * 17, 113 - h, x + i * 17 + 11, 113), radius=3, fill=ink)
    # wifi (three arcs and a dot)
    cx, cy = 1062, 116
    for r in (36, 24):
        d.arc((cx - r, cy - r, cx + r, cy + r), 225, 315, fill=ink, width=8)
    d.pieslice((cx - 13, cy - 13, cx + 13, cy + 13), 225, 315, fill=ink)
    # battery, full
    d.rounded_rectangle((1110, 79, 1180, 117), radius=11, outline=ink, width=4)
    d.rounded_rectangle((1116, 85, 1174, 111), radius=7, fill=ink)
    d.rounded_rectangle((1184, 91, 1190, 105), radius=2, fill=ink)
    return im


def save_variants(im: Image.Image, stem: Path, widths):
    stem.parent.mkdir(parents=True, exist_ok=True)
    for w in widths:
        h = round(im.height * w / im.width)
        r = im.resize((w, h), Image.LANCZOS)
        r.save(f"{stem}-{w}.avif", quality=58, speed=4)
        r.save(f"{stem}-{w}.webp", quality=80, method=6)


def screens(src_dir: Path):
    for name, (num, crop) in SCREENS.items():
        im = clean_status_bar(Image.open(find(src_dir, num)))
        if crop:
            im = im.crop(crop)
        save_variants(im, OUT / "screens" / name, WIDTHS)
        print("screen", name, im.size)
    im = clean_status_bar(Image.open(find(src_dir, COMPASS)))
    im = swiss_place(im)
    save_variants(im, OUT / "screens" / "compass", WIDTHS)
    print("screen compass", im.size)


def swiss_place(im: Image.Image) -> Image.Image:
    title, elevation, coords = COMPASS_PLACE
    heal(im, (268, 2218, 905, 2306))
    heal(im, (338, 2316, 530, 2370))
    heal(im, (186, 2462, 760, 2526))
    d = ImageDraw.Draw(im)
    bold = str(ROOT.parent / "isvicre-rotam/apps/mobile/assets/fonts/SpaceGrotesk-Bold.ttf")
    regular = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
    d.text((277, 2264), title, font=ImageFont.truetype(bold, 64), fill=(255, 255, 255), anchor="lm")
    d.text((347, 2344), elevation, font=ImageFont.truetype(regular, 40), fill=(214, 222, 218), anchor="lm")
    d.line((519, 2326, 519, 2362), fill=(96, 112, 106), width=2)  # the divider, moved to fit the longer elevation
    d.text((195, 2494), coords, font=ImageFont.truetype(regular, 44), fill=(236, 240, 238), anchor="lm")
    return im


def hero():
    src = Image.open(ROOT / "assets" / "hero-matterhorn-autumn.jpg").convert("RGB")
    for w in (800, 1280, 1920, 2560):
        h = round(src.height * w / src.width)
        r = src.resize((w, h), Image.LANCZOS)
        r.save(OUT / f"hero-matterhorn-{w}.avif", quality=52, speed=4)
        r.save(OUT / f"hero-matterhorn-{w}.webp", quality=74, method=6)
        if w == 1920:
            r.save(OUT / f"hero-matterhorn-{w}.jpg", quality=78, optimize=True, progressive=True)
    print("hero", src.size)


def og_cards(icon: Image.Image):
    bold = str(ROOT.parent / "isvicre-rotam/apps/mobile/assets/fonts/SpaceGrotesk-Bold.ttf")
    medium = str(ROOT.parent / "isvicre-rotam/apps/mobile/assets/fonts/SpaceGrotesk-Medium.ttf")
    src = Image.open(ROOT / "assets" / "hero-matterhorn-autumn.jpg").convert("RGB")
    # 1200 x 630 crop around the summit
    scale = 1200 / src.width * 1.25
    r = src.resize((round(src.width * scale), round(src.height * scale)), Image.LANCZOS)
    left = (r.width - 1200) // 2 + 120
    top = 90
    base = r.crop((left, top, left + 1200, top + 630))
    shade = Image.new("L", (1200, 630))
    for x in range(1200):
        a = int(max(0, 235 - x * 0.32))
        shade.paste(a, (x, 0, x + 1, 630))
    ink = Image.new("RGB", (1200, 630), (11, 31, 26))
    base = Image.composite(ink, base, shade)
    copies = {
        "en": ("The Swiss Alps,", "beautifully mapped.", "Hiking · Cycling · Winter routes · 3D terrain · Safety"),
    }
    for lang, (l1, l2, sub) in copies.items():
        im = base.copy()
        d = ImageDraw.Draw(im)
        ic = icon.resize((96, 96), Image.LANCZOS)
        mask = Image.new("L", (96, 96))
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, 95, 95), radius=22, fill=255)
        im.paste(ic.convert("RGB"), (72, 72), mask)
        d.text((188, 104), "Vialta", font=ImageFont.truetype(bold, 46), fill=(255, 255, 255), anchor="lm")
        d.text((190, 146), "SWISS ALPINE ROUTES", font=ImageFont.truetype(medium, 20), fill=(233, 185, 85), anchor="lm")
        f = ImageFont.truetype(bold, 72)
        d.text((72, 300), l1, font=f, fill=(255, 255, 255))
        d.text((72, 382), l2, font=f, fill=(255, 255, 255))
        d.text((74, 500), sub, font=ImageFont.truetype(medium, 26), fill=(214, 228, 222))
        im.save(OUT / f"og-vialta-{lang}.jpg", quality=84, optimize=True, progressive=True)
    print("og cards")


def icons(icon: Image.Image):
    icon = icon.convert("RGBA")
    (OUT / "icons").mkdir(parents=True, exist_ok=True)
    for s in (32, 180, 192, 512):
        icon.resize((s, s), Image.LANCZOS).save(OUT / "icons" / f"icon-{s}.png", optimize=True)
    icon.resize((64, 64), Image.LANCZOS).save(ROOT / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])
    icon.resize((128, 128), Image.LANCZOS).save(OUT / "icons" / "icon-128.webp", quality=90)
    print("icons")


def main():
    src_dir = Path(sys.argv[1])
    icon = Image.open(sys.argv[2])
    screens(src_dir)
    hero()
    og_cards(icon)
    icons(icon)


if __name__ == "__main__":
    main()
