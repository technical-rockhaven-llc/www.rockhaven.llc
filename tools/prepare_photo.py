"""Prepare an original photo for the gallery: web-sized, sRGB, no camera metadata.
Usage: python3 prepare_photo.py <input> <output.jpg> [--max 2048] [--quality 82] [--max-kb 650]
           [--crop L,T,R,B] [--blur L,T,R,B ...] [--gamma 1.0] [--caption "text"]

- Applies the camera's rotation, converts the colour profile to sRGB (some originals are Adobe RGB)
  and drops all EXIF data, including the GPS position phone cameras embed.
- Saves at --quality, then lowers the quality in small steps (not below 66) until the file fits
  in --max-kb. Leafy outdoor photos need this; most indoor photos fit at full quality.
- --crop and --blur take pixel boxes in the rotated original. Use --blur to hide things that
  should not be published (a neighbour's sign, a licence plate).
- --gamma above 1 brightens a dim photo.
- --caption is stored as the EXIF ImageDescription, which thumbsup shows under the photo.
"""
import argparse
import io

from PIL import Image, ImageCms, ImageFilter, ImageOps


def box(text):
    values = tuple(int(v) for v in text.split(","))
    if len(values) != 4:
        raise argparse.ArgumentTypeError("expected L,T,R,B")
    return values


parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
parser.add_argument("src")
parser.add_argument("dst")
parser.add_argument("--max", type=int, default=2048, help="longest side in pixels")
parser.add_argument("--quality", type=int, default=82)
parser.add_argument("--max-kb", type=int, default=650, help="file size budget")
parser.add_argument("--crop", type=box)
parser.add_argument("--blur", type=box, action="append", default=[])
parser.add_argument("--gamma", type=float, default=1.0)
parser.add_argument("--caption")
args = parser.parse_args()

img = Image.open(args.src)
icc = img.info.get("icc_profile")
img = ImageOps.exif_transpose(img).convert("RGB")
if icc:
    img = ImageCms.profileToProfile(img, ImageCms.ImageCmsProfile(io.BytesIO(icc)),
                                    ImageCms.createProfile("sRGB"), outputMode="RGB")

for region in args.blur:
    patch = img.crop(region)
    radius = max(patch.size) / 6
    img.paste(patch.filter(ImageFilter.GaussianBlur(radius)), region)
if args.crop:
    img = img.crop(args.crop)
if args.gamma != 1.0:
    img = img.point([round(255 * (v / 255) ** (1 / args.gamma)) for v in range(256)] * 3)
if max(img.size) > args.max:
    img.thumbnail((args.max, args.max), Image.LANCZOS)

exif = Image.Exif()
if args.caption:
    exif[0x010E] = args.caption  # ImageDescription
quality = args.quality
while True:
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=quality, optimize=True, progressive=True, exif=exif)
    if buf.tell() <= args.max_kb * 1024 or quality <= 66:
        break
    quality -= 4
with open(args.dst, "wb") as f:
    f.write(buf.getvalue())
print(f"{args.dst}: {img.size[0]}x{img.size[1]}, quality {quality}, {buf.tell() // 1024} KB")
