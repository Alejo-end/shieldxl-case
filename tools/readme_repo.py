#!/usr/bin/env python3
"""Writes the repository README from the README of the working folder.

    python3 tools/readme_repo.py <working README.md> <repository README.md>

The working README stays the source: this script only adds what a reader of the repository needs
(where the files are, how to build, the credits and the license) and takes out what is not here
(the older script versions, the makers' jack models). Each change looks for its place by text.
If a place is gone, the script says so and goes on, so a new round of the README never stops it.
"""
import re, sys

src, dst = sys.argv[1], sys.argv[2]
text = open(src).read()
notes = []

REPO = "https://github.com/Alejo-end/shieldxl-case"

GET = f"""## Get the files

The print files are on the [releases page]({REPO}/releases), one zip for each variant:

| Zip | Cover |
|---|---|
| `shieldxl-case_square-keys_...zip` | 19 mm square key holes, for Choc keycaps. Start here. |
| `shieldxl-case_round-keys_...zip` | 13 mm round key holes, for the printed caps of the upstream case. |
| `shieldxl-case_acrylic-lid_...zip` | A ring. The acrylic top panel of the shieldXL kit closes it. |
| `shieldxl-case_battery-square-keys_...zip` | Square keys, 27.0 mm high, with a PiSugar 2 Plus and a 5 mm LiPo inside. Read the battery warnings first. |
| `shieldxl-case_battery30-square-keys_...zip` | Square keys, 29.8 mm high, with a PiSugar 2 Plus and a 7.8 mm LiPo, 2500 mAh. Read the battery warnings first. |
| `shieldxl-case_jlc-square-keys_...zip` | Square keys, for industrial printing in nylon (MJF PA12, as JLC3DP). STEP and STL, no bgcode. |

Each zip holds the STL and STEP files of the tray, the cover, the travel lid, the slider and the display rest,
the outline of the acrylic window as DXF and SVG, the bgcode files for the Prusa CORE One in PETG, and a
README.txt that lists every file. The battery zips also hold the power slider and the build guide pictures.
The STL files are also on the release one by one.

This repository holds the script that builds all of it, the pictures and the reports. The STL, STEP, bgcode
and FreeCAD files are not in git.

## The website

[alejo-end.github.io/shieldxl-case](https://alejo-end.github.io/shieldxl-case/) shows the case as it goes together.
Its source is in `site/` (Vite, TypeScript, three.js). `site/tools/build_model.sh` builds its 3D model from the FreeCAD file.

## Build it yourself

You need FreeCAD 1.1. The paths below are for macOS.

```sh
tools/fetch_models.sh        # the two jack models and the PiSugar model, see Sources and license
/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd build_snug.py
KEYS=round /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd build_snug.py
TOPKIND=acrylic /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd build_snug.py
BATTERY=1 /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd build_snug.py
BATTERY=1 CELL=785060 /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd build_snug.py
JLC=1 /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd build_snug.py
python3 guide_labels.py                                   # the numbers on the build guide of battery-square-keys
OUT=battery30-square-keys python3 guide_labels.py         # and of battery30-square-keys
tools/make_release.sh        # the zips of a release, in dist/
```

"""

SOURCES = """## Sources and license

- Case: [loopmasta/shieldXL-case](https://github.com/loopmasta/shieldXL-case) v55, GPL v3. This rework keeps the outer size
  and the lid layout of that case. `ref/upstream_LICENSE.txt` is the license file of the upstream case, and
  `ref/oled_placeholder.brep` is its drawing of the display.
- Board: [okyeron/shieldXL](https://github.com/okyeron/shieldXL), `kicad/ShieldXL-M-20230615`. The case is for this board revision.
  All board positions in `build_snug.py` come from these KiCad files.
- Jack models: `build_snug.py` reads `ref/nrj6hf.stp` (Neutrik NRJ6HF) and `ref/PJ-320B.step` (PJ-320B). They are not in this
  repository, because their makers publish them under their own terms. `tools/fetch_models.sh` gets them from the `3dmodels`
  folder of the shieldXL KiCad files.
- PiSugar 2 Pro (now 2 Plus) model: [PiSugar/PiSugar](https://github.com/PiSugar/PiSugar), `model_pro/pisugar2pro.STEP`, GPL v3
  (`ref/pisugar_LICENSE.txt`). The battery variants read it as `ref/pisugar2pro.step`. It is a STEP file, so it is not in git:
  `tools/fetch_models.sh` gets it.
- The upstream STEP file is in the loopmasta repository. The script does not read it.
- Switch S1: E-Switch, data sheet of the EG1390 series.
- Slider and finish: the H2H case by the same author.

This case is free: you can share it and change it under the terms of the GNU General Public License, version 3.
The full text is in `LICENSE`. There is no warranty.

Copyright (C) 2026 Alejo-end. Based on the shieldXL case, copyright (C) loopmasta.
"""


def change(what, pattern, repl, flags=0, count=1):
    global text
    new, n = re.subn(pattern, lambda m: repl, text, count=count, flags=flags)
    if n == 0:
        notes.append("not found, left as it is: " + what)
    text = new


# 1. where the files are and how to build, before the first section
m = re.search(r"^## ", text, flags=re.M)
if m:
    text = text[:m.start()] + GET + text[m.start():]
else:
    notes.append("no section in the README: 'Get the files' is at the end")
    text += "\n" + GET

# 2. the ref/ row of the file table
change("the ref/ row of the file table", r"^\| `ref/` \|.*$",
       "| `ref/` | The upstream license, the upstream drawing of the display, the license of the PiSugar model, and the slicer settings. The jack models and the PiSugar model go here too (see Sources and license). |",
       flags=re.M)
change("the FreeCAD file row", r"^(\| `\.\.\./shieldXL_snug_case\.FCStd` \|)(.*)\|$",
       "| `.../shieldXL_snug_case.FCStd` | The FreeCAD file: tray, cover, travel lid, slider, window, the board stack and the sheet `Params`. Not in git and not in the release: it holds the jack models. Build it. |",
       flags=re.M)

# 3. the older slices are not here
change("the line about ref/out_2026-11-25", r"^The slices of 2026-11-25 .*\n\n?", "", flags=re.M)

# 4. the working folder is not called snug here
change("'cd snug' in Change a value", r"^cd snug\n", "", flags=re.M)

# 5. sources and license, to the end of the file
m = re.search(r"^## Sources and license\s*$", text, flags=re.M)
if m:
    rest = text[m.end():]
    nxt = re.search(r"^## ", rest, flags=re.M)
    text = text[:m.start()] + SOURCES + ("\n" + rest[nxt.start():] if nxt else "")
else:
    notes.append("no 'Sources and license' section: it is added at the end")
    text = text.rstrip("\n") + "\n\n" + SOURCES

open(dst, "w").write(text)
for n in notes:
    print("readme_repo.py:", n)
print("wrote", dst)
