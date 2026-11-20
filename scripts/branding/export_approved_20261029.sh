#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
OUT="${TMPDIR:-/tmp}/midwest24-launcher-review-20261029"
mkdir -p "$OUT"
names=(automation board cameras code convert dashboard documents drive edge enterprise institute photos sign vault coaching)
review_files=()
for i in "${!names[@]}"; do
  x=$((28 + (i % 5) * 297))
  y=$((14 + (i / 5) * 350))
  output="$OUT/midwest24-core-${names[$i]}-review.png"
  convert "$ROOT/assets/branding/reference/midwest24-core-launcher-family-approved-2026-10-29.png" -crop "240x230+$x+$y" +repage -gravity center -background white -extent 240x240 "$output"
  review_files+=("$output")
done
montage "${review_files[@]}" -tile 5x3 -geometry 120x120+12+12 "$OUT/contact-sheet.png"

printf 'Review crops written to %s\n' "$OUT"
printf 'These crops are not canonical production files.\n'
