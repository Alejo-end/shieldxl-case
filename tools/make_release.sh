#!/bin/bash
# Packs the built case for a GitHub release, into dist/.
#
#   tools/make_release.sh            the version is today's date
#   tools/make_release.sh v1.0.0     a version of your choice
#
# It reads the three output folders of this repository (square-keys, round-keys, acrylic-lid), as
# build_snug.py or tools/import_snug.sh left them. It writes:
#   dist/shieldxl-case_<variant>_<version>.zip   STL, STEP, bgcode, the window outline (DXF and SVG),
#                                                the report, two pictures, the license and a short README
#   dist/stl/<variant>_<part>.stl                the same STL files, loose, for a quick download
#   dist/SHA256SUMS.txt
# The FreeCAD file is not packed: it holds the makers' 3D models of the jacks. Build it with build_snug.py.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
VERSION="${1:-$(date +%Y-%m-%d)}"
VARIANTS="square-keys round-keys acrylic-lid"
DIST="$REPO/dist"
URL="https://github.com/Alejo-end/shieldxl-case"

rm -rf "$DIST"
mkdir -p "$DIST/stl"
for v in $VARIANTS; do
  src="$REPO/$v"
  for need in tray.stl cover_lid-down.stl tray.step cover.step; do
    [ -f "$src/$need" ] || { echo "missing $v/$need: build the case first (build_snug.py) or run tools/import_snug.sh" >&2; exit 1; }
  done
  name="shieldxl-case_${v}_${VERSION}"
  stage="$DIST/$name"
  mkdir -p "$stage"
  n=0
  # all-parts_plate.stl is only the plate the one plate bgcode was sliced from: it is left out
  for f in "$src"/*.stl "$src"/*.step "$src"/*.bgcode "$src"/*.dxf "$src"/*.svg "$src"/report.json "$src"/view_closed.png "$src"/view_exploded.png; do
    [ -f "$f" ] || continue        # the acrylic lid variant has no window outline
    [ "$(basename "$f")" = "all-parts_plate.stl" ] && continue
    cp "$f" "$stage/"
    n=$((n + 1))
  done
  cp "$REPO/LICENSE" "$stage/LICENSE.txt"
  {
    echo "shieldXL snug case, $v, $VERSION"
    echo
    echo "A two part printed case for the shieldXL (ShieldXL-M 20230615) on a Raspberry Pi 4."
    echo "How to print and assemble it: $URL"
    echo
    echo "tray.stl, cover_lid-down.stl      the two parts, in their print position"
    echo "plate_both.stl                    both on one plate"
    echo "travel-lid_top-down.stl           the travel lid"
    echo "slider.stl                        the slider for the TRS MIDI type switch. Print two"
    echo "display-rest.stl                  the rest under the display board"
    [ -f "$stage/display-window_acrylic-1mm.dxf" ] && echo "display-window_acrylic-1mm.dxf    the display window, for a laser and 1 mm acrylic"
    echo "*.step                            the same parts for CAD"
    echo "*_COREONE-PETG-fine.bgcode        sliced for the Prusa CORE One HF0.4, Prusament PETG, 0.10 mm layers"
    echo "all-parts_COREONE-PETG-black.bgcode   every printed part on one plate, the same settings, in black"
    echo
    echo "A rework of the shieldXL case v55 by loopmasta (https://github.com/loopmasta/shieldXL-case)."
    echo "The shieldXL is by okyeron (https://github.com/okyeron/shieldXL)."
    echo "License: GNU General Public License v3, see LICENSE.txt."
  } > "$stage/README.txt"
  ( cd "$DIST" && zip -q -r -X "$name.zip" "$name" )
  for f in "$src"/*.stl; do
    [ "$(basename "$f")" = "all-parts_plate.stl" ] && continue
    cp "$f" "$DIST/stl/${v}_$(basename "$f")"
  done
  rm -rf "$stage"
  echo "$name.zip: $n files, $(du -h "$DIST/$name.zip" | cut -f1 | tr -d ' ')"
done
( cd "$DIST" && shasum -a 256 *.zip stl/*.stl > SHA256SUMS.txt )
echo "dist/ is ready: $(ls "$DIST"/*.zip | wc -l | tr -d ' ') zips, $(ls "$DIST/stl" | wc -l | tr -d ' ') loose STL files"
