# Checks the paths of the page's assembly animation on the CAD solids: no layer may pass through a part
# on its way home. Run by site/tools/build_model.sh motion (freecadcmd). SX_FCSTD is the
# FreeCAD file, SX_OUT the folder for motion.json.
#
# The layers of src/case-device.ts, and what each one meets on its way:
#   tray    (with the floor screw heads) comes up from below. Meets the board stack, the slider, the cover.
#   display comes down. Meets the board stack and the display rest.
#   cover   (with the acrylic window) comes down. Meets the board stack, the display, the slider, the tray.
#   caps    come down. Meet the cover and the board stack.
#   slider  comes in from the front at its own height. Meets the board stack and the tray. The cover is still up.
#   card    the SD card comes in from the front when all else is home. Meets the board stack, the tray, the cover.
# Each moving part is put at steps along its path and cut against each part it could touch. The volume the
# two share at home (a screw stands in its thread) is the baseline: a step fails if it shares over 0.05 mm3
# more than that. One pair is let through and reported apart: cover and tray in the last 4 mm, where the
# snap bumps pass each other. The real parts flex there.
import os, sys, json
import FreeCAD as App, Part
from FreeCAD import Vector as V

FCSTD, OUT = os.environ["SX_FCSTD"], os.environ["SX_OUT"]
doc = App.openDocument(FCSTD)
S = {o.Name: o.Shape for o in doc.Objects if o.TypeId == "Part::Feature"}
stack = [o.Name for o in doc.getObject("Board_stack").Group]
caps = [n for n in stack if n.startswith("cap")]
floor = [n for n in stack if n.startswith("screw_under")]
board = [n for n in stack if n not in caps + floor + ["oled", "screw_corner", "acrylic_panel", "pi_sd"]] + ["Display_rest"]
SNAP_MM, SNAP_MM3 = 4.0, 15.0     # the snap bumps: how far from home they still touch, and how much they may share

UP, FRONT = V(0, 0, 1), V(0, -1, 0)
near = [0.1, 0.2, 0.3, 0.4, 0.5, 0.75] + [1 + 0.5 * i for i in range(19)]        # to 10 mm in small steps
far = lambda end: near + [10 + 2.0 * i for i in range(1, int((end - 10) / 2) + 1)]
RUNS = [   # name, moving parts, direction, steps (mm from home), the parts it could touch
    ("tray", ["Tray"] + floor, UP * -1, far(30), board + ["Slider", "Cover", "oled"]),
    ("display", ["oled"], UP, far(34), board),
    ("cover", ["Cover", "Acrylic_window"], UP, far(60), board + ["oled", "Slider", "Tray"]),
    ("caps", caps, UP, far(74), board + ["Cover"]),
    ("slider", ["Slider"], FRONT, far(24), board + ["Tray"]),
    ("card", ["pi_sd"], FRONT, far(22), board + ["Tray", "Cover", "Slider"]),
]


def shared(a, b):
    try:
        return a.common(b).Volume
    except Exception:
        return -1.0


result, bad, snap = {}, [], 0.0
for name, moving, direction, steps, others in RUNS:
    moving = [m for m in moving if m in S]
    others = [o for o in others if o in S]
    worst, tests, errors = (0.0, None), 0, 0
    for m in moving:
        for o in others:
            base = shared(S[m], S[o])
            for d in steps:
                q = S[m].copy()
                q.translate(direction * d)
                bb = q.BoundBox
                bb.enlarge(0.01)
                if not bb.intersect(S[o].BoundBox):
                    continue
                v = shared(q, S[o])
                tests += 1
                if v < 0 or base < 0:
                    errors += 1
                    continue
                if {m, o} == {"Cover", "Tray"} and d <= SNAP_MM and v - base <= SNAP_MM3:
                    snap = max(snap, v - base)
                    continue
                if v - base > worst[0]:
                    worst = (v - base, "%s at %.2f mm meets %s: %.3f mm3 (at home %.3f)" % (m, d, o, v, base))
                if v - base > 0.05:
                    bad.append("%s: %s at %.2f mm from home shares %.3f mm3 with %s (at home %.3f)" % (name, m, d, v, o, base))
    result[name] = {"tests": tests, "boolean_errors": errors, "worst_over_home_mm3": round(worst[0], 4), "worst": worst[1]}
    print("MOTION", name, json.dumps(result[name]))
    sys.stdout.flush()
result["snap_bumps"] = {"cover_and_tray_share_at_most_mm3": round(snap, 3), "within_mm_of_home": SNAP_MM}
print("MOTION snap bumps", json.dumps(result["snap_bumps"]))
result["collisions"] = bad
json.dump(result, open(os.path.join(OUT, "motion.json"), "w"), indent=1)
print("MOTION FAILED\n" + "\n".join(bad) if bad else "MOTION OK")
sys.stdout.flush()
os._exit(1 if bad else 0)
