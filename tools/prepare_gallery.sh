#!/bin/bash
# Rebuilds the gallery photos from the full-size originals, which are kept outside this repo.
# Usage: bash tools/prepare_gallery.sh <folder holding the originals>   (searched recursively by file name)
# This is also the record of which original each gallery photo came from and how it was edited.
# Needs Pillow. Not part of the site build: run it by hand when the photo selection changes.

set -euo pipefail

SRC="${1:?usage: bash tools/prepare_gallery.sh <folder holding the originals>}"
cd "$(dirname "$0")/.."

# orig <file name>: path of that original under $SRC
orig() {
    local found
    found=$(find "$SRC" -type f -name "$1" -print -quit)
    [ -n "$found" ] || { echo "Original not found: $1" >&2; exit 1; }
    echo "$found"
}
# photo <original> <gallery file> <caption> [prepare_photo.py options]
photo() {
    local src="$1" dst="$2" caption="$3"; shift 3
    python3 tools/prepare_photo.py "$(orig "$src")" "gallery/$dst" --caption "$caption" "$@"
}
# soon <original> <album> [make_coming_soon.py options]
soon() {
    local src="$1" album="$2"; shift 2
    mkdir -p "gallery/$album"
    python3 tools/make_coming_soon.py "$(orig "$src")" "gallery/$album/coming-soon.jpg" "$@"
}

PRO="2026-11_437SAikenAve-2B"      # November 2026 professional shoot
FLY="437 South Aiken Avenue"       # June 2026 Fly Over Properties shoot

# --- Aiken Property and Common Areas ------------------------------------------------------
A="Aiken Property and Common Areas"
mkdir -p "gallery/$A"
# --blur hides the phone number on the neighbouring building's "for rent" sign
photo "$PRO-101.jpg" "$A/00-building-front.jpg"        "Front of the building" --blur 4120,1650,4350,1820
python3 tools/prepare_photo.py source_photos/building-front.jpg "gallery/$A/01-building-front-summer.jpg" \
    --caption "Front of the building in summer"
photo "$PRO-102.jpg" "$A/02-front-entrance.jpg"        "Front entrance"
photo "$PRO-105.jpg" "$A/03-shared-stairwell.jpg"      "Shared stairwell"
photo "PXL_20260904_231100153.jpg" "$A/04-hallway-ceiling.jpg" "Pressed-tin ceiling in the hallway" --gamma 1.35
photo "$PRO-126.jpg" "$A/05-rear-of-building.jpg"      "Rear of the building"
photo "$PRO-132.jpg" "$A/06-grounds-behind-building.jpg" "Grounds behind the building"
photo "$PRO-128.jpg" "$A/07-garage-and-driveway.jpg"   "Detached garage and driveway"
photo "$PRO-129.jpg" "$A/08-garage.jpg"                "Detached garage"

# --- Unit 2B ------------------------------------------------------------------------------
# 11-building-front.jpg comes from tools/annotate_front_photo.py, 12-floor-plan.png from tools/make_floor_plan.py
B="Unit 2B"
photo "$PRO-106.jpg" "$B/00-kitchen.jpg"               "Kitchen"
photo "$PRO-109.jpg" "$B/01-kitchen-cabinets.jpg"      "Kitchen"
photo "$PRO-108.jpg" "$B/02-kitchen-dining-area.jpg"   "Kitchen and dining area"
photo "$PRO-117.jpg" "$B/03-living-room.jpg"           "Living room"
photo "$PRO-116.jpg" "$B/04-living-room-closet.jpg"    "Living room"
photo "$PRO-119.jpg" "$B/05-bedroom.jpg"               "Bedroom"
photo "$PRO-122.jpg" "$B/06-bedroom.jpg"               "Bedroom"
photo "$PRO-120.jpg" "$B/07-bedroom-closet.jpg"        "Bedroom closet"
photo "$PRO-123.jpg" "$B/08-bathroom.jpg"              "Bathroom"
photo "$PRO-124.jpg" "$B/09-bathroom-vanity.jpg"       "Bathroom"
photo "$PRO-105.jpg" "$B/10-entry-door.jpg"            "Unit 2B entry door"

# --- Albums without photos yet: one grayed-out "Photos coming soon" placeholder each ----------
soon "$PRO-102.jpg"  "Unit 1"
soon "${FLY}_35.jpg" "Unit 2A" --crop 150,310,1350,1510
soon "${FLY}_34.jpg" "Unit 3"  --crop 489,236,1589,1336
soon "$PRO-129.jpg"  "Garage"  --crop 700,560,4100,3960
