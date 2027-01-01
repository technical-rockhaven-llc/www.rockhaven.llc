#!/bin/bash

# Checks the built site after customize_html.sh has run. Meant for CI (.github/workflows/ci.yml).
# Usage: bash check_build.sh

set -e  # Exit on first error

fail() {
    echo "check_build.sh: $1" >&2
    exit 1
}

# The pages every build must produce
for page in index.html Unit-2B.html Aiken-Property-and-Common-Areas.html; do
    test -s "build_output/${page}" || fail "build_output/${page} is missing or empty"
done
grep -q 'rh-availability' build_output/public/desc_index.js || fail "desc_index.js has no availability table"

# mark_coming_soon.py changes nothing, without an error, when the theme markup no longer matches.
# So: every album that holds coming-soon.jpg must have a marked tile, and no such tile may be a link.
EXPECTED=$(find gallery -mindepth 2 -maxdepth 2 -name coming-soon.jpg | wc -l)
MARKED=$(grep -o '<a class="rh-coming-soon"[^>]*>' build_output/index.html | wc -l)
if [ "${MARKED}" -ne "${EXPECTED}" ]; then
    fail "${EXPECTED} albums are coming soon, but ${MARKED} tiles are marked in index.html"
fi
if grep -o '<a [^>]*coming-soon[^>]*>' build_output/index.html | grep -q 'href='; then
    fail "a coming-soon tile in index.html still has an href"
fi

echo "check_build.sh: all checks passed (${EXPECTED} coming-soon tiles)"
