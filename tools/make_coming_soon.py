"""Make the grayed-out "Photos coming soon" placeholder for an album that has no photos yet.
Usage: python3 make_coming_soon.py <input> "gallery/<Album>/coming-soon.jpg" [--crop L,T,R,B]

The output is a square, faded black-and-white version of the input with "Photos coming soon"
across the middle, so the text stays in view however the album tile is cropped. Keep the file name:
customize_html.sh and custom.css treat an album whose cover is coming-soon.jpg as not ready.
--crop takes a pixel box in the rotated original; without it the centre square is used.
"""
import argparse
import io
import os

from PIL import Image, ImageCms, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

SIZE = 800
MARGIN = 48
TEXT = "Photos coming soon"  # about the photos, not the unit: most of these units are leased
NAVY = (48, 65, 79)
FONTS = [  # first one found wins: macOS, then common Linux fonts
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/System/Library/Fonts/Helvetica.ttc",
    "/usr/share/fonts/opentype/inter/Inter-Bold.otf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]

parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
parser.add_argument("src")
parser.add_argument("dst")
parser.add_argument("--crop", type=lambda t: tuple(int(v) for v in t.split(",")))
args = parser.parse_args()

img = Image.open(args.src)
icc = img.info.get("icc_profile")
img = ImageOps.exif_transpose(img).convert("RGB")
if icc:
    img = ImageCms.profileToProfile(img, ImageCms.ImageCmsProfile(io.BytesIO(icc)),
                                    ImageCms.createProfile("sRGB"), outputMode="RGB")
if args.crop:
    img = img.crop(args.crop)
img = ImageOps.fit(img, (SIZE, SIZE), Image.LANCZOS)

# Grayed out: black and white, low contrast, washed towards light gray, slightly soft
gray = ImageEnhance.Contrast(ImageOps.grayscale(img)).enhance(0.75).filter(ImageFilter.GaussianBlur(1.2))
out = Image.blend(gray.convert("RGB"), Image.new("RGB", (SIZE, SIZE), (236, 238, 240)), 0.38)

font_path = next((p for p in FONTS if os.path.exists(p)), None)
if font_path is None:
    raise SystemExit("No font found; add a bold TrueType font path to FONTS")
draw = ImageDraw.Draw(out, "RGBA")
size = 88
while True:  # largest size that leaves a margin on both sides
    font = ImageFont.truetype(font_path, size)
    left, top, right, bottom = draw.textbbox((0, 0), TEXT, font=font)
    if right - left <= SIZE - 2 * MARGIN:
        break
    size -= 2
band = (bottom - top) + 100
# The band sits above the middle: the album title covers the bottom of the tile
centre = round(SIZE * 0.40)
draw.rectangle([0, centre - band // 2, SIZE, centre + band // 2], fill=NAVY + (215,))
draw.text(((SIZE - (right - left)) / 2 - left, centre - (bottom - top) / 2 - top), TEXT,
          font=font, fill=(255, 255, 255, 255))

out.save(args.dst, "JPEG", quality=85, optimize=True, progressive=True, exif=Image.Exif())
print(f"{args.dst}: {SIZE}x{SIZE}")
