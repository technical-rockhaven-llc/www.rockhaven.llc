# AGENTS.md

> **Project:** www.rockhaven.llc — public website for Rock Haven Property LLC's rental building at 437 S Aiken Ave, Pittsburgh. Live at https://rockhaven.llc.
> **Core constraints:** static photo-gallery site built with [thumbsup](https://thumbsup.github.io) in Docker, then post-processed by `customize_html.sh`. Every push to `master` deploys to GitHub Pages.

You have broad freedom in this repo. Edit text, HTML, CSS, scripts, images and the build as needed to do the task well. The few hard rules are below.

## Toolchain

| Action | Command | Notes |
|---|---|---|
| Build the gallery | `docker run --rm -v "$(pwd):/work" ghcr.io/thumbsup/thumbsup /bin/sh -c "cd /work/ && thumbsup --config config.json"` | Writes `build_output/` (git-ignored) |
| Customize the HTML | `bash customize_html.sh` | Run after every build. Uses `sudo` because Docker leaves `build_output/` owned by root on Linux |
| Build + preview | `bash build_and_serve.sh` | Serves http://localhost:8000 |
| Annotate photos / floor plan | `python3 tools/<script> <input> <output>` | Needs Pillow. Font paths are macOS system fonts; adjust them on Linux |

There are no unit tests. "It works" means: the build and customize steps finish without errors, and `build_output/index.html` and `build_output/Unit-2B.html` exist and contain your change. CI runs the same build on every pull request.

## Where things live

- `desc_index.html` — availability table and all text on the home page (injected into `index.html`)
- `desc_u2b.html` — text on the Unit 2B page (injected into `Unit-2B.html`)
- `custom.css` — theme overrides (layout, colors, tagline, table styles; classes use the `rh-` prefix)
- `config.json` — thumbsup settings: site title, footer, sort order, home album name
- `gallery/<Album>/` — photos, one folder per album; each album becomes a page. Files are ordered by filename (`00-…`, `01-…`)
- `source_photos/` — unannotated originals; `tools/` — scripts that produced the annotated building photo and the floor plan
- `customize_html.sh`, `inject_header.py`, `move_thumbs.js` — post-processing: injects the description HTML, logo lockup, favicons, footer GitHub link, and moves the thumbnails beside the table
- `logo.svg`, `logo-horizontal.svg`, `favicon*`, `apple-touch-icon.png`, `brand/` — branding (originals in `brand/`)

To add a page for another unit: add `gallery/<Unit name>/` with photos, a `desc_<unit>.html`, and an `inject_html` line for it at the end of `customize_html.sh`.

## Judgment boundaries

**NEVER**
- Invent or change rental facts — rent, fees, deposits, availability, dates, unit sizes, amenities, pet policy, address, phone or email — beyond exactly what the task states. If a fact is missing, leave a clear `TODO` and say so in your summary.
- Write listing text that states or implies a preference for or against any group of people (race, color, religion, sex, disability, familial status, national origin, or similar). Describe the property, not who should live there.
- Add tracking, analytics, ads, or third-party scripts other than the existing Google Fonts link.
- Commit `build_output/` or generated `desc_*.js` files (they are git-ignored; keep it that way).
- Push, merge, or change repository settings.

**ASK** (when running unattended: make no changes and put the question in your summary)
- Removing or replacing existing photos.
- Changing the domain, the deploy workflow, or anything that would take the site offline.

**ALWAYS**
- Run the build and customize steps after changing content, styles or scripts, and check the generated page.
- Keep pages readable on a phone (about 360px wide) as well as on a desktop.
- Use HTML entities the way the existing files do (`&ndash;`, `&prime;`, `&amp;`).
- End with a short summary of what changed and how you checked it.
- Put details in the issue, PR description, and comments linking to specific sources where you get information from, especially when utilizing web search.

## Source of truth

The task (issue) says what to change; this file says how. Rental facts come only from the task or the existing site text.
