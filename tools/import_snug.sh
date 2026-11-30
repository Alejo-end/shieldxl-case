#!/bin/bash
# Copies the case from the working folder into this repository.
#
#   tools/import_snug.sh                  from the default working folder
#   SNUG=/path/to/snug tools/import_snug.sh
#
# It copies the scripts (with guide_labels.py, which numbers the build guide pictures), the slicer settings,
# the upstream license, the display placeholder, the PiSugar model with its license, and the output folders:
# the three cases, the two battery variants and the JLC set. Git keeps the scripts, the pictures, the reports,
# the PrusaSlicer projects (.3mf) and the window outline. The STL, STEP, bgcode and FreeCAD files stay out of
# git (.gitignore): tools/make_release.sh packs them for a release. The PiSugar model is a STEP file too: it is
# copied into ref/ for a local build and stays out of git, and tools/fetch_models.sh gets it from PiSugar/PiSugar.
# It does not copy the makers' 3D models of the jacks, the upstream STEP file, the older script versions, the
# backups of the working folder (*.bak*) or the concept folder.
# README.md is written from the working folder's README.md by tools/readme_repo.py.
# The working folder is read only.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
SNUG="${SNUG:-$HOME/Documents/NewMedia_Master/digitalFabrication/pcb/shieldxl-case/snug}"
VARIANTS="square-keys round-keys acrylic-lid battery-square-keys battery30-square-keys jlc-square-keys"

for f in build_snug.py thin_check.py render.py guide_labels.py README.md ref/upstream_LICENSE.txt ref/oled_placeholder.brep ref/pisugar2pro.step ref/pisugar_LICENSE.txt; do
  [ -f "$SNUG/$f" ] || { echo "missing $SNUG/$f" >&2; exit 1; }
done

cp "$SNUG/build_snug.py" "$SNUG/thin_check.py" "$SNUG/render.py" "$SNUG/guide_labels.py" "$REPO/"
mkdir -p "$REPO/ref"
cp "$SNUG/ref/upstream_LICENSE.txt" "$SNUG/ref/oled_placeholder.brep" "$REPO/ref/"
cp "$SNUG/ref/pisugar2pro.step" "$SNUG/ref/pisugar_LICENSE.txt" "$REPO/ref/"   # PiSugar/PiSugar, GPL v3. The STEP file stays out of git
cp "$SNUG"/ref/prusaslicer_*.ini "$REPO/ref/"
cp "$SNUG/ref/upstream_LICENSE.txt" "$REPO/LICENSE"       # the GNU GPL v3 text, as upstream ships it

for v in $VARIANTS; do
  [ -d "$SNUG/$v" ] || { echo "missing $SNUG/$v" >&2; exit 1; }
  rm -rf "$REPO/$v"
  mkdir -p "$REPO/$v"
  # every output file, but no backup, cache or temporary file
  find "$SNUG/$v" -maxdepth 1 -type f \
    ! -name '*.FCBak' ! -name '*.FCStd1' ! -name '.DS_Store' ! -name '*.tmp' ! -name '*~' ! -name '.*' \
    -exec cp {} "$REPO/$v/" \;
done

python3 "$REPO/tools/readme_repo.py" "$SNUG/README.md" "$REPO/README.md"
echo "imported from $SNUG"
( cd "$REPO" && git status --short | head -n 40 )
