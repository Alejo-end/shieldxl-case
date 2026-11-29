#!/bin/bash
# Gets the two makers' 3D models that build_snug.py reads, into ref/. They are not in this repository,
# because their makers publish them under their own terms.
#   ref/nrj6hf.stp     Neutrik NRJ6HF, the 6.35 mm jack
#   ref/PJ-320B.step   PJ-320B, the 3.5 mm jack
# Both come with the KiCad files of the shieldXL: okyeron/shieldXL, kicad/ShieldXL-M-20230615/3dmodels.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
BASE="https://raw.githubusercontent.com/okyeron/shieldXL/main/kicad/ShieldXL-M-20230615/3dmodels"
mkdir -p "$REPO/ref"
for f in nrj6hf.stp PJ-320B.step; do
  if [ -f "$REPO/ref/$f" ]; then echo "ref/$f is there"; continue; fi
  curl -fL --retry 2 -o "$REPO/ref/$f" "$BASE/$f"
  echo "got ref/$f"
done
