#!/bin/bash
# Builds site/public/model/case.glb and parts.json, the 3D model of the website, from the case.
#
# Usage (from anywhere):
#   site/tools/build_model.sh             export and optimise, about 15 seconds
#   site/tools/build_model.sh export      FreeCAD only: site/tools/work/in.glb
#   site/tools/build_model.sh optimise    only the last stage, on the GLB already there
#   site/tools/build_model.sh motion      checks the paths of the page's animation on the CAD solids, 5 minutes
#   SNUG=/path/to/case site/tools/build_model.sh       another copy of the case folder (default: this repository)
#
# It does not run build_snug.py: the model is the case as it was last built (square-keys/shieldXL_snug_case.FCStd),
# with the constants of build_snug.py. The case folder is read only: the work is done in site/tools/work.
#   tools/export_model.py     freecadcmd, no window: tessellates the parts, adds knobs, feet and screw heads
#   tools/optimise_model.mjs  glTF-Transform: joins, simplifies the board, UVs, meshopt
#   tools/check_model.mjs     three.js loads the result as the page does and checks it
#   tools/check_motion.py     freecadcmd: moves each layer along its path and looks for overlaps
# Needs: FreeCAD 1.1 in /Applications, node 20+, and npm install done in site/.
set -euo pipefail

SITE="$(cd "$(dirname "$0")/.." && pwd)"
SNUG="${SNUG:-$(cd "$SITE/.." && pwd)}"
VARIANT="${VARIANT:-square-keys}"
WORK="$SITE/tools/work/model"
NPM="$SITE/tools/work/npm"
FC="/Applications/FreeCAD.app/Contents/Resources/bin"
GT_VERSION="4.5.1"            # glTF-Transform, pinned
OUT="$SITE/public/model"
STAGE="${1:-all}"

say() { printf '\n== %s\n' "$*"; }

export_glb() {
  say "export $SNUG/$VARIANT (freecadcmd)"
  [ -f "$SNUG/$VARIANT/shieldXL_snug_case.FCStd" ] || { echo "no FreeCAD file in $SNUG/$VARIANT" >&2; exit 1; }
  [ -f "$SNUG/build_snug.py" ] || { echo "no build_snug.py in $SNUG" >&2; exit 1; }
  rm -rf "$WORK"
  mkdir -p "$WORK"
  cp "$SNUG/$VARIANT/shieldXL_snug_case.FCStd" "$WORK/in.FCStd"
  cp "$SNUG/build_snug.py" "$WORK/build_snug.py"
  [ -f "$SNUG/$VARIANT/report.json" ] && cp "$SNUG/$VARIANT/report.json" "$WORK/report.json"
  local keys=square
  [ "$VARIANT" = "round-keys" ] && keys=round
  ( cd "$WORK" && KEYS="$keys" SX_FCSTD="$WORK/in.FCStd" SX_SCRIPT="$WORK/build_snug.py" SX_SNUG="$SNUG" SX_OUT="$WORK" \
      "$FC/freecadcmd" "$SITE/tools/export_model.py" > "$WORK/export.log" 2>&1 ) || true
  grep -E '^(EXPORT|lit area)' "$WORK/export.log" || true
  grep -q '^EXPORT OK' "$WORK/export.log" || { tail -n 20 "$WORK/export.log" >&2; echo 'the export failed' >&2; exit 1; }
}

# tools/optimise_model.mjs runs from tools/work/npm so that it finds the pinned packages there
# (nothing is added to the site's package.json).
optimise() {
  say "optimise (glTF-Transform $GT_VERSION)"
  [ -f "$WORK/in.glb" ] || { echo "no $WORK/in.glb: run the export stage first" >&2; exit 1; }
  mkdir -p "$NPM" "$OUT"
  if [ ! -f "$NPM/node_modules/@gltf-transform/cli/package.json" ] ||
     ! grep -q "\"version\": \"$GT_VERSION\"" "$NPM/node_modules/@gltf-transform/cli/package.json"; then
    echo '{"name":"model-tools","private":true,"type":"module"}' > "$NPM/package.json"
    ( cd "$NPM" && npm install --no-audit --no-fund \
        "@gltf-transform/core@$GT_VERSION" "@gltf-transform/extensions@$GT_VERSION" \
        "@gltf-transform/functions@$GT_VERSION" "@gltf-transform/cli@$GT_VERSION" )
  fi
  cp "$SITE/tools/optimise_model.mjs" "$NPM/optimise_model.mjs"
  node "$NPM/optimise_model.mjs" "$WORK/in.glb" "$OUT/case.glb" "$OUT/parts.json" "$WORK/geometry.json" "$WORK/case-debug.glb"
  # The CLI of the same library checks the result: the Khronos validator, then the summary.
  "$NPM/node_modules/.bin/gltf-transform" validate "$OUT/case.glb" --ignore UNUSED_OBJECT | tail -n 14
  # three.js loads it as the site will: names, boxes, pivots, triangle counts, the display UVs, the layers.
  ( cd "$SITE" && node tools/check_model.mjs "$OUT/case.glb" "$OUT/parts.json" )
  ls -l "$OUT/case.glb" "$OUT/parts.json"
}

# Not in 'all': it takes five minutes. Run it when the case geometry changed.
motion() {
  say "motion check (freecadcmd, about 5 minutes)"
  [ -f "$WORK/in.FCStd" ] || { echo "no $WORK/in.FCStd: run the export stage first" >&2; exit 1; }
  ( cd "$WORK" && SX_FCSTD="$WORK/in.FCStd" SX_OUT="$WORK" "$FC/freecadcmd" "$SITE/tools/check_motion.py" > "$WORK/motion.log" 2>&1 ) || true
  grep -A 40 -E '^MOTION' "$WORK/motion.log" | grep -v -E '%\)|^FreeCAD|^\(C\)|^Importing|^$' || true
  grep -q '^MOTION OK' "$WORK/motion.log" || { echo 'the motion check failed' >&2; exit 1; }
}

case "$STAGE" in
  motion) motion ;;
  all) export_glb; optimise ;;
  export) export_glb ;;
  optimise) optimise ;;
  *) echo "unknown stage $STAGE (all, export, optimise, motion)" >&2; exit 2 ;;
esac
