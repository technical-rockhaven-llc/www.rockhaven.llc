# Website for Rock Haven Property LLC

Live at https://rockhaven.llc!

This is based on https://github.com/gautamkrishnar/github-pages-gallery/blob/master/README.md

## Local Development

### Prerequisites

- Docker Desktop (required)
  - Download from https://www.docker.com/products/docker-desktop/
  - Or install via Homebrew: `brew install --cask docker`
  - Make sure Docker Desktop is running before building

### Build and Preview Locally

```bash
# Build the gallery from your local photos
docker run -v "$(pwd):/work" ghcr.io/thumbsup/thumbsup /bin/sh -c "cd /work/ && thumbsup --config config.json"

# Customize the HTML
bash customize_html.sh

# Serve locally
cd build_output && python3 -m http.server 8000
```

Then open http://localhost:8000 in your browser.

## Content

- `gallery/<Album>/` — photos, one folder per album. Files are sorted by filename; the first one is the album's tile on the home page.
- `gallery/<Album>/coming-soon.jpg` — an album that is not ready yet holds only this grayed-out "Photos coming soon" placeholder.
- `desc_index.html` — the availability table and text on the home page.
- `desc_u2b.html` — the text on the Unit 2B page (`Unit-2B.html`).
- `desc_property.html` — the text on the building and common areas page.
- `desc_coming_soon.html` — the note on the page of an album that is not ready yet.
- `custom.css` — the theme overrides, including the tagline under the site title.
- `logo.svg`, `logo-horizontal.svg`, `favicon*`, `apple-touch-icon.png` — branding (originals in `brand/`).
- `source_photos/` — unannotated originals; `tools/` — scripts that produced the annotated
  building photo, the Unit 2B floor plan, the gallery photos and the placeholders
  (run with `python3 tools/<script> <input> <output>`).

### Adding photos

The full-size originals are kept outside this repo. Do not put camera files straight into `gallery/`:
they are several MB each and phone photos carry the GPS position. Prepare each one first:

```bash
python3 tools/prepare_photo.py <original> "gallery/<Album>/NN-name.jpg" --caption "Kitchen"
```

This resizes the photo to 2048 px, converts it to sRGB, removes the camera metadata and keeps the
file to about 650 KB. `tools/prepare_gallery.sh <originals folder>` re-creates every gallery photo
and lists which original each one came from. To open an album that is "coming soon", delete its
`coming-soon.jpg` and add the prepared photos (placeholders come from `tools/make_coming_soon.py`).

Pushing to `master` builds and deploys to GitHub Pages via `.github/workflows/gallery.yml`.
