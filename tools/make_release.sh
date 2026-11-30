#!/bin/bash
# Packs the built case for a GitHub release, into dist/.
#
#   tools/make_release.sh            the version is today's date
#   tools/make_release.sh v1.0.0     a version of your choice
#
# It reads the output folders of this repository, as build_snug.py or tools/import_snug.sh left them:
# square-keys, round-keys, acrylic-lid, the two battery variants and the JLC set. It writes:
#   dist/shieldxl-case_<variant>_<version>.zip   STL, STEP, bgcode, 3mf, the window outline (DXF and SVG),
#                                                the report, pictures, the license and a README.txt that
#                                                lists every file in the zip
#   dist/stl/<variant>_<part>.stl                the same STL files, loose, for a quick download
#   dist/SHA256SUMS.txt
# The FreeCAD file is not packed: it holds the makers' 3D models of the jacks. Build it with build_snug.py.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
VERSION="${1:-$(date +%Y-%m-%d)}"
VARIANTS="square-keys round-keys acrylic-lid battery-square-keys battery30-square-keys jlc-square-keys"
DIST="$REPO/dist"
URL="https://github.com/Alejo-end/shieldxl-case"

# what one file is, by its name
describe() {
  case "$1" in
    tray.stl) echo "the tray, floor on the bed" ;;
    cover_lid-down.stl) echo "the cover, lid on the bed" ;;
    plate_both.stl) echo "tray and cover on one plate" ;;
    travel-lid_top-down.stl) echo "the travel lid, top on the bed" ;;
    slider.stl) echo "the slider for the TRS MIDI type switch. Print two" ;;
    power-slider.stl) echo "the slider for the power switch of the PiSugar. Print two" ;;
    display-rest.stl) echo "the rest under the display board, flat, pegs up" ;;
    *.step) echo "the same part for CAD" ;;
    display-window_acrylic-1mm.dxf|display-window_acrylic-1mm.svg) echo "the display window, for a laser and 1 mm acrylic" ;;
    all-parts_COREONE-PETG-black.bgcode) echo "every printed part on one plate, in black" ;;
    case-set_COREONE-PETG-black.3mf) echo "the case set (tray, cover, rest, sliders) as a PrusaSlicer project, CORE One" ;;
    case-set_COREONE-PETG-black.bgcode) echo "the case set, sliced for the CORE One" ;;
    case-set_XL-PETG-black.3mf) echo "the case set as a PrusaSlicer project, Original Prusa XL" ;;
    case-set_XL-PETG-black.bgcode) echo "the case set, sliced for the XL" ;;
    *_COREONE-PETG-fine.bgcode) echo "sliced for the Prusa CORE One HF0.4, Prusament PETG, 0.10 mm layers" ;;
    report.json) echo "the levels, the screws and the results of the fit checks" ;;
    build-guide_*.png) echo "a step of the build guide" ;;
    view_*.png) echo "a picture of the case" ;;
    LICENSE.txt) echo "GNU General Public License v3" ;;
    README.txt) echo "this file" ;;
    *) echo "" ;;
  esac
}

# the lines on top of README.txt, for each variant
about() {
  case "$1" in
    square-keys) echo "19 mm square key holes, for Choc keycaps. Start here." ;;
    round-keys) echo "13 mm round key holes, for the printed caps of the upstream case." ;;
    acrylic-lid) echo "The cover is a ring. The acrylic top panel of the shieldXL kit closes it." ;;
    jlc-square-keys)
      echo "Square keys, for industrial printing in nylon (MJF PA12, as JLC3DP). Every wall is 1.0 mm or more."
      echo "Send the STEP files (or the STL files) of tray, cover, travel lid, slider and display rest."
      echo "Screws: 4 countersunk M2.5 x 16 for the lid, 4 M2.5 x 6 socket head for the floor, 3 M2.5 x 6 on the shield."
      echo "Nobody tested the fits in nylon. MJF parts differ by about 0.2 to 0.3 mm." ;;
    battery-square-keys)
      echo "Square keys, 138 x 92 x 27.0 mm, with a PiSugar 2 Plus power board and a 5 mm LiPo inside."
      echo
      echo "BATTERY WARNING. Read \"The battery: what is safe\" in the README before you buy a battery."
      echo "- The bay takes a cell of 61.5 x 51.0 x 5.5 mm at most (a 505060, about 2000 mAh), with a protection board."
      echo "- Charge only from a 5 V charger of 1 A at most. A stronger charger makes the PiSugar charge at 2.1 to 2.3 A,"
      echo "  which is over 1C for a 2000 mAh cell."
      echo "- Do not power hungry USB devices from the norns while it runs on the battery."
      echo "- Check the polarity of the battery plug with a meter before you plug it in."
      echo "- Never plug a supply into the Pi's own USB-C while the PiSugar is connected."
      echo "- Charge once with your hand on the battery. If it gets hot or swells, unplug it and do not use it." ;;
    battery30-square-keys)
      echo "Square keys, 138 x 92 x 29.8 mm, with a PiSugar 2 Plus power board and a 7.8 mm LiPo inside"
      echo "(PKCELL LP785060, 2500 mAh). The tray is 2.8 mm taller. Cover and travel lid have the same shape as in the 27 mm case."
      echo
      echo "BATTERY WARNING. Read \"The 30 mm battery variant\" in the README before you buy a battery."
      echo "- The bay takes a cell of 63.0 x 51.0 x 8.3 mm at most, with a protection board."
      echo "- The maker's data sheets of the PKCELL LP785060 give a maximum charge current of 1250 mA (2023) or 1500 mA (2019)."
      echo "  Some shops say 2500 mA. The PiSugar charges at 2.1 to 2.3 A from a strong charger."
      echo "- Charge from a weak source with the norns off: a computer's USB 2.0 port or a 5 V 0.5 A charger (about 0.7 A"
      echo "  into the cell). A 5 V 1 A charger gives 1.3 to 1.4 A, over the 1250 mA of the 2023 sheet."
      echo "- Use only a cell whose data sheet allows 2500 mA of continuous discharge (the 2023 sheet). The 2019 sheet"
      echo "  allows 1500 mA, less than a norns takes, and its protection board may cut at 2 A."
      echo "- Do not power hungry USB devices from the norns while it runs on the battery."
      echo "- The 2023 drawing shows an XH plug (2.5 mm pitch). The PiSugar has a PH header (2.0 mm). Check the plug."
      echo "- Check the polarity of the battery plug with a meter before you plug it in."
      echo "- Never plug a supply into the Pi's own USB-C while the PiSugar is connected."
      echo "- Charge once with your hand on the battery. If it gets hot or swells, unplug it and do not use it." ;;
  esac
}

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
  # all-parts_plate.stl is only the plate the one plate bgcode was sliced from: it is left out
  for f in "$src"/*.stl "$src"/*.step "$src"/*.bgcode "$src"/*.3mf "$src"/*.dxf "$src"/*.svg "$src"/report.json "$src"/view_closed.png "$src"/view_exploded.png "$src"/build-guide_*.png; do
    [ -f "$f" ] || continue        # not every variant has every kind of file
    [ "$(basename "$f")" = "all-parts_plate.stl" ] && continue
    cp "$f" "$stage/"
  done
  cp "$REPO/LICENSE" "$stage/LICENSE.txt"
  {
    echo "shieldXL snug case, $v, $VERSION"
    echo
    echo "A two part printed case for the shieldXL (ShieldXL-M 20230615) on a Raspberry Pi 4."
    echo "An untested beta: nobody printed this version yet. Print the tray and the slider first and test the fit."
    echo "How to print and assemble it: $URL"
    echo
    about "$v"
    echo
    echo "Files in this zip:"
    for f in $( (cd "$stage" && ls | grep -v "^README.txt$"; echo README.txt) | sort ); do
      printf "  %-40s %s\n" "$f" "$(describe "$f")"
    done
    echo
    echo "A rework of the shieldXL case v55 by loopmasta (https://github.com/loopmasta/shieldXL-case)."
    echo "The shieldXL is by okyeron (https://github.com/okyeron/shieldXL)."
    case "$v" in battery*) echo "The PiSugar model in the pictures is from PiSugar (https://github.com/PiSugar/PiSugar), GPL v3." ;; esac
    echo "License: GNU General Public License v3, see LICENSE.txt."
  } > "$stage/README.txt"
  n=$(ls "$stage" | wc -l | tr -d ' ')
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
