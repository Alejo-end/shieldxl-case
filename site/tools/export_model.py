# Writes the shieldXL snug case assembly as a plain GLB for tools/optimise_model.mjs.
# Run by site/tools/build_model.sh with freecadcmd. It reads, and never writes:
#   SX_FCSTD   the FreeCAD file of one variant (square-keys/shieldXL_snug_case.FCStd)
#   SX_SCRIPT  build_snug.py, for its constants only (the part above its "build, check, export" line)
#   SX_SNUG    the folder of build_snug.py (its ref/ folder)
# It writes SX_OUT/in.glb, SX_OUT/geometry.json and SX_OUT/export.json.
#
# Frames. CAD: X right, Y back (the 6.35 mm jacks), Z up, mm. GLB: x right, y up, z to the front, metres.
# Node names are the ones src/case-device.ts sorts into layers:
#   Shell (cover), Bottom_plate (tray), Foot_n, Floor_screw_n, Screen_window (acrylic), TRS_slider,
#   OLED_panel (the glass of the display), Screen_pcb (the display's board), board-shieldxl (the Pi, the shield,
#   the jacks and the display rest), SD_card, Knob_E1..3 with Pointer_E1..3, Cap_K1..3, Lid_screw_n.
# The travel lid and the corner screw's shaft are left out.
import os, sys, json, math, struct
import FreeCAD as App, Part, MeshPart
from FreeCAD import Vector as V

FCSTD, SCRIPT, SNUG, OUT = (os.environ[k] for k in ("SX_FCSTD", "SX_SCRIPT", "SX_SNUG", "SX_OUT"))
CASE_TOL = float(os.environ.get("SX_CASE_TOL", "0.035"))     # mm, chord error of the printed parts
ANGLE, ANGLE_ROUND = 0.22, 0.14                              # rad between two triangles on a curved face: the parts, and the small round ones
SMALL_TOL = 0.03                                             # mm, screw heads and feet: round at any size on the page
BOARD_TOL = float(os.environ.get("SX_BOARD_TOL", "0.2"))   # mm, the board stack. The optimiser simplifies it again


def die(msg):
    print("EXPORT FAILED: " + msg)
    sys.stdout.flush()
    os._exit(1)


# ---- constants from build_snug.py: only the part that defines things, nothing is built or written
src = open(SCRIPT).read()
MARK = "# ---------------------------------------------------------------- build, check, export"
if src.count(MARK) != 1:
    die("build_snug.py has no single 'build, check, export' line: the export cannot read its constants")
os.environ["SNUGDIR"] = SNUG
C = {"__name__": "snug_constants", "__file__": SCRIPT}
exec(compile(src.split(MARK)[0], SCRIPT, "exec"), C)
need = ("WINDOW", "DISP_DX", "DISP_DY", "DISP_Z1", "ENCS", "FOOT", "FEET", "H", "HOLE_A", "HOLE_B", "HOLE_C", "PI_HOLES",
        "CORNER", "ACRYLIC", "CSK_TOP", "CSK_R", "SCREW_HEAD_Z")
miss = [k for k in need if k not in C]
if miss:
    die("build_snug.py no longer defines " + ", ".join(miss))
H = C["H"]

doc = App.openDocument(FCSTD)
shape = {o.Name: o.Shape for o in doc.Objects if hasattr(o, "Shape") and o.TypeId == "Part::Feature"}
for k in ("Tray", "Cover", "Slider", "Acrylic_window", "Display_rest", "oled", "shield_pcb", "pi_pcb", "enc0", "enc1", "enc2", "cap0", "cap1", "cap2"):
    if k not in shape:
        die("the FreeCAD file has no object %s" % k)
for i, (x, y) in enumerate(C["ENCS"]):   # the script and the file must be the same round
    top = max(shape["enc%d" % i].Faces, key=lambda f: f.BoundBox.ZMin)
    c = top.CenterOfMass
    if abs(c.x - x) > 0.05 or abs(c.y - y) > 0.05:
        die("encoder %d is at %.2f, %.2f in the file and at %.2f, %.2f in build_snug.py" % (i + 1, c.x, c.y, x, y))


def box(x0, x1, y0, y1, z0, z1): return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))
def cylz(x, y, z0, z1, r): return Part.makeCylinder(r, z1 - z0, V(x, y, z0), V(0, 0, 1))


# ---- the parts the case files do not hold: knobs, lid screw heads, feet
SHAFT_TOP = max(shape["enc%d" % i].BoundBox.ZMax for i in range(3))
# The knob of the shieldXL parts list: Re'an P670, "Frac style", 16 mm, soft touch, for a 6 mm D shaft.
# It is the shape of the Davies 1900H: a skirt at the base, a fluted grip that tapers to a flat top, and a
# line over the top, down the grip and across the skirt. The maker's catalogue gives 16 mm across; the
# other sizes here (grip 12.6 to 11.5 across, 14.4 high, 16 flutes) are read from pictures. [E]
KNOB_Z0 = H + 1.2                      # underside of the skirt, clear of the lid
KNOB_H, SKIRT_R, SKIRT_H = 14.4, 8.0, 1.6
GRIP_R0, GRIP_R1, GRIP_Z = 6.3, 5.75, 3.6      # grip radius at its foot and at the top, and where its foot is
FLUTES, FLUTE_R, FLUTE_AT = 16, 1.05, 6.6      # round grooves: their radius, and the distance of their axis from the knob axis


def knob_body(x, y, grow=0.0):
    """The knob without flutes or bore, as a turned profile. grow moves the surface out, for the line."""
    g = grow
    pts = [(0, 0), (SKIRT_R - 0.3 + g, 0), (SKIRT_R + g, 0.3), (SKIRT_R + g, SKIRT_H), (GRIP_R0 + g, GRIP_Z + g),
           (GRIP_R1 + 0.06 + g, KNOB_H - 0.7 + g), (GRIP_R1 - 0.55 + g, KNOB_H + g), (0, KNOB_H + g)]
    w = Part.makePolygon([V(x + r, y, KNOB_Z0 + z) for r, z in pts] + [V(x, y, KNOB_Z0)])
    return Part.Face(w).revolve(V(x, y, 0), V(0, 0, 1), 360)


def knob(x, y):
    k = knob_body(x, y)
    for i in range(FLUTES):                # no flute at the back, where the line runs
        a = 2 * math.pi * (i + 0.5) / FLUTES + math.pi / 2
        k = k.cut(cylz(x + FLUTE_AT * math.cos(a), y + FLUTE_AT * math.sin(a), KNOB_Z0 + GRIP_Z + 0.5, KNOB_Z0 + KNOB_H + 1, FLUTE_R))
    return k.cut(cylz(x, y, KNOB_Z0 - 1, SHAFT_TOP + 0.3, 3.2))


def pointer(x, y):
    """The line: over the top, down the grip and across the skirt. It points to the back."""
    slab = box(x - 0.45, x + 0.45, y + 1.2, y + SKIRT_R + 1, KNOB_Z0 + 0.6, KNOB_Z0 + KNOB_H + 1)
    return knob_body(x, y, 0.12).common(slab).cut(knob_body(x, y))


def lid_screw(x, y):
    """The head of a countersunk M2.5 screw, 4.7 across, 0.1 below the lid face."""
    zt = H - (C["CSK_TOP"] - C["CSK_R"])
    return Part.makeCone(1.25, 2.35, 1.1, V(x, y, zt - 1.1), V(0, 0, 1))


GREY = lambda v: (v, v, v)
COVER, TRAY, ACCENT, GLASS = (0.06, 0.06, 0.07), (0.06, 0.06, 0.07), (0.92, 0.90, 0.85), (0.15, 0.62, 0.35)   # black PETG, a white slider, green acrylic. The page sets the finishes
MET, BLK, GRN, GLD, CAPC = (0.72, 0.72, 0.70), (0.16, 0.16, 0.18), (0.10, 0.45, 0.22), (0.80, 0.65, 0.25), (0.90, 0.90, 0.86)
STACK_COL = {"pi_pcb": GRN, "shield_pcb": BLK, "standoff": GLD, "pi_usb": MET, "pi_hdmi": MET, "pi_eth": MET, "pi_pins": MET,
             "screw": MET, "enc": MET, "s1_knob": CAPC, "nut": GREY(0.30)}


def stack_colour(name):
    for k in sorted(STACK_COL, key=len, reverse=True):
        if name.startswith(k):
            return STACK_COL[k]
    return BLK


# the display: its glass is the screen, the rest is its board
oled = shape["oled"]
cut_z = C["DISP_Z1"] + 0.05
big = box(-200, 200, -200, 200, cut_z, 200)
oled_glass, oled_board = oled.common(big), oled.cut(big)
if oled_glass.Volume < 100 or oled_board.Volume < 100:
    die("the display does not split into glass and board at z = %.2f" % cut_z)

TOP = []     # (name, [(shape, colour, tolerance)])
BOARD = []   # (child name, shape, colour)
TOP.append(("Shell", [(shape["Cover"], COVER, CASE_TOL)]))
TOP.append(("Bottom_plate", [(shape["Tray"], TRAY, CASE_TOL)]))
TOP.append(("Screen_window", [(shape["Acrylic_window"], GLASS, CASE_TOL)]))
TOP.append(("TRS_slider", [(shape["Slider"], ACCENT, SMALL_TOL)]))
TOP.append(("OLED_panel", [(oled_glass, GREY(0.03), CASE_TOL)]))
TOP.append(("Screen_pcb", [(oled_board, (0.25, 0.40, 0.75), CASE_TOL)]))
grp = doc.getObject("Board_stack")
skipped = []
for o in grp.Group:
    n = o.Name
    if n.startswith("cap") or n == "oled":
        continue
    if n in ("screw_corner", "acrylic_panel"):   # the lid screws are drawn as heads below. The acrylic lid variant is not the web model
        skipped.append(n)
        continue
    if n == "pi_sd":   # the card goes in last, through the slot in the front wall: it is a part of its own
        TOP.append(("SD_card", [(o.Shape, GREY(0.12), CASE_TOL)]))
        continue
    if n.startswith("screw_under"):
        TOP.append(("Floor_screw_%d" % (int(n[-1]) + 1), [(o.Shape, MET, SMALL_TOL)]))
        continue
    child = {"shield_pcb": "Shield_PCB", "pi_pcb": "Pi_PCB"}.get(n, n)
    BOARD.append((child, o.Shape, stack_colour(n)))
BOARD.append(("Display_rest", shape["Display_rest"], (0.85, 0.75, 0.25)))
for i in range(3):
    TOP.append(("Cap_K%d" % (i + 1), [(shape["cap%d" % i], GREY(0.07), CASE_TOL)]))
for i, (x, y) in enumerate(C["ENCS"]):
    TOP.append(("Knob_E%d" % (i + 1), [(knob(x, y), GREY(0.05), SMALL_TOL)]))
    TOP.append(("Pointer_E%d" % (i + 1), [(pointer(x, y), CAPC, CASE_TOL)]))
screws = [C["HOLE_A"], C["HOLE_C"], C["PI_HOLES"][1], C["PI_HOLES"][3]] + ([C["HOLE_B"]] if C["CORNER"] else [])
for i, (x, y) in enumerate(screws):
    TOP.append(("Lid_screw_%d" % (i + 1), [(lid_screw(x, y), GREY(0.05), SMALL_TOL)]))
if C["FEET"]:
    for i, (x, y) in enumerate(C["FOOT"]):
        TOP.append(("Foot_%d" % (i + 1), [(cylz(x, y, -1.4, 0.4, 4.0), GREY(0.07), SMALL_TOL)]))

# the added parts must not stand in the printed parts
added = [(n, it[0][0]) for n, it in TOP if n.startswith(("Knob_", "Lid_screw_", "Foot_", "Pointer_"))]
for n, s in added:
    for other in ("Cover", "Tray"):
        v = s.common(shape[other]).Volume
        if v > 0.01:
            die("%s stands %.2f mm3 inside the %s" % (n, v, other.lower()))


QUICK = ("Part::GeomCylinder", "Part::GeomCone", "Part::GeomSphere", "Part::GeomToroid")


# ---- tessellate: every CAD face on its own, with the surface normal at each vertex, so edges stay sharp
def mesh(shp, tol):
    """-> positions, normals (flat lists, GLB frame, metres), indices."""
    P, N, I = [], [], []
    # The file keeps the fine triangles of the STL export, and Shape.tessellate has its own fine angle limit.
    # So: drop the stored triangles, mesh the whole shape once with both limits (the faces then meet without
    # cracks), and read each face's share of that mesh.
    shp = shp.cleaned()
    MeshPart.meshFromShape(Shape=shp, LinearDeflection=tol, AngularDeflection=ANGLE_ROUND if tol <= SMALL_TOL else ANGLE, Relative=False)
    for f in shp.Faces:
        vs, ts = f.tessellate(tol)
        if not ts:
            continue
        surf = f.Surface
        flat = surf.TypeId == "Part::GeomPlane"
        nflat = None
        if flat:
            try:
                u0, u1, v0, v1 = f.ParameterRange
                nflat = f.normalAt((u0 + u1) / 2, (v0 + v1) / 2)
            except Exception:
                flat = False
        ns = []
        exact = surf.TypeId in QUICK   # a projection onto a free-form surface is slow: those faces get the mean of their triangles
        for p in vs:
            n = nflat
            if n is None and exact:
                try:
                    u, v = surf.parameter(p)
                    n = f.normalAt(u, v)
                    if n.Length < 1e-9:
                        n = None
                except Exception:
                    n = None
            ns.append(n)
        if not flat and not exact:
            acc = [V(0, 0, 0) for _ in vs]
            for a, b, c in ts:
                tn = (vs[b] - vs[a]).cross(vs[c] - vs[a])   # its length weighs it by area
                for k in (a, b, c):
                    acc[k] = acc[k] + tn
            flip = -1.0 if f.Orientation == "Reversed" else 1.0
            ns = [(n * (flip / n.Length)) if n.Length > 1e-12 else None for n in acc]
        base = len(P) // 3
        for a, b, c in ts:
            tn = (vs[b] - vs[a]).cross(vs[c] - vs[a])
            if tn.Length < 1e-12:
                continue
            ref = ns[a] or ns[b] or ns[c]
            if ref is not None and tn.dot(ref) < 0:
                b, c = c, b
                tn = tn * -1
            for k in (a, b, c):
                if ns[k] is None:
                    ns[k] = tn * (1.0 / tn.Length)
            I.extend((base + a, base + b, base + c))
        for p, n in zip(vs, ns):
            if n is None:
                n = V(0, 0, 1)
            P.extend((p.x / 1000.0, p.z / 1000.0, -p.y / 1000.0))
            N.extend((n.x, n.z, -n.y))
    return P, N, I


# ---- a minimal GLB writer
buf = bytearray()
views, accessors, meshes, materials, nodes = [], [], [], [], []
mat_index = {}


def material(col):
    key = tuple(round(c, 3) for c in col)
    if key not in mat_index:
        lin = [((c + 0.055) / 1.055) ** 2.4 if c > 0.04045 else c / 12.92 for c in key]   # glTF colours are linear
        mat_index[key] = len(materials)
        materials.append({"pbrMetallicRoughness": {"baseColorFactor": lin + [1.0], "metallicFactor": 0.0, "roughnessFactor": 0.7}})
    return mat_index[key]


def view(data, target):
    while len(buf) % 4:
        buf.append(0)
    views.append({"buffer": 0, "byteOffset": len(buf), "byteLength": len(data), "target": target})
    buf.extend(data)
    return len(views) - 1


def primitive(shp, col, tol):
    P, N, I = mesh(shp, tol)
    if not I:
        die("a part has no triangles")
    n = len(P) // 3
    lo = [min(P[k::3]) for k in range(3)]
    hi = [max(P[k::3]) for k in range(3)]
    accessors.append({"bufferView": view(struct.pack("<%df" % len(P), *P), 34962), "componentType": 5126, "count": n, "type": "VEC3", "min": lo, "max": hi})
    accessors.append({"bufferView": view(struct.pack("<%df" % len(N), *N), 34962), "componentType": 5126, "count": n, "type": "VEC3"})
    accessors.append({"bufferView": view(struct.pack("<%dI" % len(I), *I), 34963), "componentType": 5125, "count": len(I), "type": "SCALAR"})
    a = len(accessors)
    return {"attributes": {"POSITION": a - 3, "NORMAL": a - 2}, "indices": a - 1, "material": material(col), "mode": 4}, len(I) // 3


def node(name, items):
    print("mesh", name); sys.stdout.flush()
    prims, tris = [], 0
    for shp, col, tol in items:
        p, t = primitive(shp, col, tol)
        prims.append(p)
        tris += t
    meshes.append({"primitives": prims})
    nodes.append({"name": name, "mesh": len(meshes) - 1})
    return len(nodes) - 1, tris


report = {}
kids = []
for name, items in TOP:
    i, t = node(name, items)
    kids.append(i)
    report[name] = t
bkids, btris = [], 0
for name, shp, col in BOARD:
    i, t = node(name, [(shp, col, BOARD_TOL)])
    bkids.append(i)
    btris += t
nodes.append({"name": "board-shieldxl", "children": bkids})
kids.append(len(nodes) - 1)
report["board-shieldxl"] = btris
nodes.append({"name": "case", "children": kids})
gltf = {"asset": {"version": "2.0", "generator": "shieldxl-case site/tools/export_model.py"}, "scene": 0, "scenes": [{"nodes": [len(nodes) - 1]}],
        "nodes": nodes, "meshes": meshes, "materials": materials, "accessors": accessors, "bufferViews": views, "buffers": [{"byteLength": len(buf)}]}
js = json.dumps(gltf, separators=(",", ":")).encode()
js += b" " * (-len(js) % 4)
while len(buf) % 4:
    buf.append(0)
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, "in.glb"), "wb") as fh:
    fh.write(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + 8 + len(buf)))
    fh.write(struct.pack("<I4s", len(js), b"JSON") + js)
    fh.write(struct.pack("<I4s", len(buf), b"BIN\0") + bytes(buf))

# ---- the lit area of the display, for the UVs. Newhaven NHD-2.7-12864: 128 x 64 pixels at 0.48 mm, 61.44 x 30.72 mm.
# It is centred under the display opening of the lid, moved with the display as build_snug.py moves it.
AW, AD = 128 * 0.48, 64 * 0.48
wx0, wx1, wy0, wy1 = C["WINDOW"]
cx, cy = (wx0 + wx1) / 2 + C["DISP_DX"], (wy0 + wy1) / 2 + C["DISP_DY"]
if AW > wx1 - wx0 or AD > wy1 - wy0:
    die("the lit area %.2f x %.2f does not fit the opening %.2f x %.2f" % (AW, AD, wx1 - wx0, wy1 - wy0))
gb = oled_glass.BoundBox
if cx - AW / 2 < gb.XMin or cx + AW / 2 > gb.XMax or cy - AD / 2 < gb.YMin or cy + AD / 2 > gb.YMax:
    die("the lit area is not on the glass")
geometry = {
    # optimise_model.mjs reads WINDOW as x0, z0 (the back edge), width, depth in the GLB frame, with z = geometry z - IN_D
    "IN_D": 0, "WINDOW": [cx - AW / 2, -(cy + AD / 2), AW, AD],
    "BOARD_GROUPS": [["PCBs", "_PCB$"], ["Components", ""]],
    "opening": {"x": [wx0, wx1], "y": [wy0, wy1], "size": [round(wx1 - wx0, 2), round(wy1 - wy0, 2)]},
    "lit_area": {"size": [AW, AD], "aspect": AW / AD, "centre_cad": [round(cx, 3), round(cy, 3)],
                 "margin_in_opening": [round(min(cx - AW / 2 - wx0, wx1 - cx - AW / 2), 2), round(min(cy - AD / 2 - wy0, wy1 - cy - AD / 2), 2)]},
}
json.dump(geometry, open(os.path.join(OUT, "geometry.json"), "w"), indent=1)
json.dump({"triangles": report, "left_out": skipped + ["Travel_lid"], "fcstd": FCSTD}, open(os.path.join(OUT, "export.json"), "w"), indent=1)
print("EXPORT OK", json.dumps(report))
print("lit area", json.dumps(geometry["lit_area"]))
sys.stdout.flush()
os._exit(0)
