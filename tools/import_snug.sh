#!/bin/bash
# Copies the case from the working folder into this repository.
#
#   tools/import_snug.sh                  from the default working folder
#   SNUG=/path/to/snug tools/import_snug.sh
#
# It copies the scripts, the slicer settings, the upstream license, the display placeholder and the three
# output folders. Git keeps the scripts, the pictures, the reports and the window outline. The STL, STEP,
# bgcode and FreeCAD files stay out of git (.gitignore): tools/make_release.sh packs them for a release.
# It does not copy the makers' 3D models of the jacks, the upstream STEP file, or the older script versions.
# README.md is written from the working folder's README.md by tools/readme_repo.py.
# The working folder is read only.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
SNUG="${SNUG:-$HOME/Documents/NewMedia_Master/digitalFabrication/pcb/shieldxl-case/snug}"
VARIANTS="square-keys round-keys acrylic-lid"

for f in build_snug.py thin_check.py render.py README.md ref/upstream_LICENSE.txt ref/oled_placeholder.brep; do
  [ -f "$SNUG/$f" ] || { echo "missing $SNUG/$f" >&2; exit 1; }
done

cp "$SNUG/build_snug.py" "$SNUG/thin_check.py" "$SNUG/render.py" "$REPO/"
mkdir -p "$REPO/ref"
cp "$SNUG/ref/upstream_LICENSE.txt" "$SNUG/ref/oled_placeholder.brep" "$REPO/ref/"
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
