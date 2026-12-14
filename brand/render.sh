#!/bin/sh
# PNG copies of the SVGs: 2x for heroes and diagrams, 1280x640 for the social previews GitHub takes.
set -eu
cd "$(dirname "$0")"
for f in banners/*.svg diagrams/*.svg; do
  rsvg-convert -z 2 -o "${f%.svg}@2x.png" "$f"
done
for f in social/*.svg; do
  rsvg-convert -o "${f%.svg}.png" "$f"
done
