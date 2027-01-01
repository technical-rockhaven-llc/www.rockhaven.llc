"""Turn the home-page tiles of albums that are not ready yet into "coming soon" tiles.

An album is not ready when its cover photo is the placeholder coming-soon.jpg (made by
tools/make_coming_soon.py). Its tile stops being a link, says "Photos coming soon" to screen readers,
and uses the full-size placeholder instead of the small preview so the text in it stays sharp.
Prints the page of each such album, one per line, so customize_html.sh can add a note to it.
Usage: python3 mark_coming_soon.py build_output/index.html
"""
import re
import sys
from pathlib import Path
from urllib.parse import unquote

TILE = re.compile(r'<a href="([^"]+)" (style="[^"]*coming-soon\.jpg[^"]*")>(.*?)</a>', re.S)
SUMMARY = re.compile(r'<div class="summary">[^<]*</div>')


def mark(match):
    page, style, inner = match.groups()
    print(page)
    for folder in ("media/large/", "media/original/"):  # whichever this thumbsup config writes
        sharp = style.replace("media/small/", folder)
        url = re.search(r"url\('([^']*)'\)", sharp)
        if url and (path.parent / unquote(url.group(1))).is_file():
            style = sharp
            break
    inner = SUMMARY.sub('<div class="summary rh-sr">Photos coming soon</div>', inner)
    return f'<a class="rh-coming-soon" aria-disabled="true" {style}>{inner}</a>'


path = Path(sys.argv[1])
path.write_text(TILE.sub(mark, path.read_text()))
