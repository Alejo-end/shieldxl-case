# Snug two part case for the shieldXL (20230615) on a Raspberry Pi 4.
# It is a rework of loopmasta/shieldXL-case v55 (GPL v3): same outer size, same lid layout.
# The board stack drops straight down into the tray. Four floor screws hold the Pi, and four lid screws clamp cover, shield and tray.
# A printed slider in the front wall moves the TRS MIDI type switch S1, and a 1 mm acrylic window is glued under the display opening.
#
# Run:   /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd build_snug.py
# Any parameter below can be set from the shell, for example:
#        KEYS=round OUT=round-keys /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd build_snug.py
#
# Frame: origin at the case centre, X to the right, Y to the back (the 6.35 mm jacks), Z up from the outer bottom.
# Board: X = kicad_x - 66.02, Y = 41.22 - kicad_y, with the KiCad origin at the corner of the board outline.
# Tags:  [U] upstream case v55, [K] KiCad board file, [N] the maker's 3D model of the part, [D] data sheet,
#        [P] a choice made here, [E] estimate.
import os, sys, json, math
import FreeCAD as App, Part, Mesh, MeshPart
from FreeCAD import Vector as V

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
HERE = os.environ.get("SNUGDIR", HERE)
sys.path.insert(0, HERE)
REF = os.path.join(HERE, "ref")
PARAMS = []


def p(name, default, note):
    v = os.environ.get(name, default)
    if not isinstance(default, str):
        v = type(default)(float(v)) if not isinstance(default, bool) else str(v) not in ("0", "False", "false", "")
    PARAMS.append((name, v, note))
    return v


JLC = p("JLC", False, "[P] a parameter set for industrial printing in nylon (MJF PA12, as JLC3DP): every wall at least 1.0 mm, 1.2 on the lid face. It changes the defaults marked JLC below and writes to a folder of its own")
KEYS = p("KEYS", "square", "[P] square: 19 mm holes for Choc keycaps. round: 13 mm holes for the upstream printed caps")
LIDKIND = p("TOPKIND", "printed", "[P] printed: the cover has its own lid. acrylic: the cover is a ring, and the 138 x 92 top panel of the shieldXL kit closes it")
ACR_T = p("ACR_T", 3.0, "[P] thickness of the acrylic panel")
INSERT = p("INSERT", False, "[P] False: 2.2 mm holes, the M2.5 screw cuts its thread. True: 3.2 mm holes for brass inserts M2.5 x 3.5 x 4 as upstream, but the columns leave only 0.3 mm of wall beside a 4 mm insert (jack and Pi edge on each side)")
ACRYLIC = LIDKIND == "acrylic"
BATTERY = p("BATTERY", False, "[P] a PiSugar 2 Plus power board and a thin LiPo in the bay left of the Pi, with a USB-C window, a power slider, a pin hole for the tap button and two LED holes in the front wall, and a hole for the activate button in the floor. Printed lid, FDM only")
CELL = p("CELL", "505060", "[P] the battery the bay is drawn for, with BATTERY=1. 505060: a 5 mm cell, 2000 mAh, the case is 27.0 high. 785060: a 7.8 mm cell, 2500 mAh (PKCELL LP785060), the Pi and everything above it rise, and the case is 29.8 high")
CELL30 = BATTERY and CELL == "785060"
OUT = p("OUT", ("jlc-" if JLC else "") + ("acrylic-lid" if ACRYLIC else ("battery30-" if CELL30 else "battery-" if BATTERY else "") + KEYS + "-keys"), "[P] output folder inside this folder")
SPACER = p("SPACER", 0.0, "[P] height of the PCB spacer under the Choc switches (1.6 if you fitted them). Only the drawing uses it")
HDMI = p("HDMI", False, "[P] open the two micro HDMI windows")
PIAUDIO = p("PIAUDIO", False, "[P] True: a hole for a plug in the Pi's own 3.5 mm jack. False: the jack is not used. Its barrel reaches to 0.5 mm from the outer face, so the wall cannot be solid: the opening is as small as the barrel, and a tongue of the cover closes the slot above it")
FEET = p("FEET", True, "[P] four 0.4 mm recesses for 8 mm stick-on feet, so the floor vents can breathe")
CHECK = p("CHECK", True, "[P] run the fit checks (about a minute)")
RENDER = p("RENDER", True, "[P] write the PNG pictures")
REALJACK = p("REALJACK", True, "[P] also check the makers' jack models against tray and cover")
PICS = p("PICS", "fast", "[P] fast: plain jacks in the pictures. fine: the makers' jack models, about eight minutes more")

HX, HY = 69.0, 46.0                 # [U] half of the outer size 138 x 92
WALL = p("WALL", 2.0, "[U] wall")
FLOOR = p("FLOOR", 2.0, "[U] floor")
# The battery, the PiSugar and the lift of the board stack. See "battery variant" below for the rest.
BATT_L = p("BATT_L", 60.5 if CELL30 else 60.0, "[P] battery length, along X. 505060: 5.0 x 50 x 60, 2000 mAh. 785060: 7.8 x 50 x 60.5 (Berrybase: approx. 60.5 x 50.0 x 7.8)")
BATT_W = p("BATT_W", 50.0, "[P] battery width, along Y")
BATT_T = p("BATT_T", 7.8 if CELL30 else 5.0, "[P] battery thickness, nominal. The bay takes a real 5.5 (505060) or 8.3 (785060) with the estimates below")
PS_PCB = p("PS_PCB", 1.6, "[E] PiSugar PCB thickness. The maker's model says 1.0. Measure it")
PS_COMP = p("PS_COMP", 3.5, "[E] tallest part on the parts side over the battery. The model's tallest there are the USB-C socket, 3.2, and the inductors, 3.0. Measure it")
PS_PAD = p("PS_PAD", 0.5, "[N] the ring round each corner hole on the parts side. The board rests on it")
# The largest real battery the bay takes, with its protection board and the tape under it, without its leads.
# 505060: [P]. 785060: the PKCELL drawings give MAX 62.5 x 50.5 x 8.1 (data sheet 2019-05-10, page 8) and MAX 63.0 x 50.5 x 8.0
# (data sheet AC307046, 2023-07-17, page 9), TinyTronics lists 63 x 51 x 8.1 max. 8.3 is 8.1 and 0.2 of tape.
BAT_MAX = (63.0, 51.0, 8.3) if CELL30 else (61.5, 51.0, 5.5)


def _lift():
    """The smallest rise of the Pi, on the 0.2 grid, that puts the parts face of the PiSugar 0.5 above the largest battery
    with PS_COMP of parts under it. 0 for the 505060 bay, whose margins are the same."""
    need = FLOOR + BAT_MAX[2] + 0.5 + PS_COMP
    for k in range(60):
        L = round(0.2 * k, 1)
        post = math.floor((4.4 + L + 1.4 + 11.0 - 3.1 - 0.5 - PS_PCB - PS_PAD) / 0.2 + 1e-6) * 0.2
        if post + PS_PAD >= need - 1e-6: return L
    raise SystemExit("no lift found")


PI_LIFT = p("PI_LIFT", _lift() if BATTERY else 0.0, "[P] how far the Pi, the shield, the display, the lid and every port and hole that follows them stand above the 27.0 case. Only the tray grows. The battery variant finds the smallest value itself: 0 for a 505060 cell, 2.8 for a 785060 cell")
H = p("H", 27.4 if JLC else round(27.0 + PI_LIFT, 3), "[P] outer height. Upstream 26.9. 27.0 puts every level on a 0.2 mm layer. JLC: 27.4, for the thicker lid. It rises with PI_LIFT")
LID = p("LID", 2.4 if JLC else 2.0, "[U] lid. JLC: 2.4, so the bezel over the window pocket is 1.2")
RC = p("RC", 3.0, "[P] outer corner radius. Upstream 1.0")
CH = p("CH", 0.8, "[P] chamfer on the bottom edge, light, as the H2H case")
CH_TOP = p("CH_TOP", 0.4, "[P] chamfer on the top edge, crisp, as the H2H case")
V_LINE = p("V_LINE", 0.3, "[P] the shadow line: a 45 deg chamfer on each part at the split, as the H2H case. 0: none")
FRAME_LINE = p("FRAME_LINE", False, "[P] True: a V groove around the printed lid, so the lid reads as a plate set in a frame. False: the lid face is one flat surface")
EDGE = p("EDGE", 0.4, "[P] 45 deg chamfer on the outer edge of every opening: lid holes and ports")
ZS = p("ZS", round(10.6 + PI_LIFT, 3), "[U] split level on the left, front and back walls. The 6.35 mm jack axis is 0.3 below it")
ZLIP = p("ZLIP", round(14.0 + PI_LIFT, 3), "[P] top of the lip, and split level on the right wall. The 3.5 mm jack axis is 0.3 above it")
LIP_T = p("LIP_T", 1.2, "[P] lip thickness. Upstream 1.0")
LIP_GAP = p("LIP_GAP", 0.2, "[U] gap between the lip and the cover wall")
SNAP = p("SNAP", 0.30, "[U] how far a snap bump reaches into the cover wall. Less is easier to open")
SNAP_OUT = p("SNAP_OUT", 0.8, "[P] height of the ramp that holds. Upstream 0.5 (45 deg). Higher is easier to open")
KNOB_H = p("KNOB_H", 17.0, "[P] room above the lid inside the travel lid. Measure your tallest knob and add 1")
PIN_CLR = p("PIN_CLR", 0.2, "[P] radial gap between a locating pin and its hole in the shield")
HOLD_GAP = p("HOLD_GAP", 0.1, "[P] gap between the cover posts and the shield. The cover seats on the rim of the tray, and the lid screws close this gap. 0 seats the cover on the board too")
JACK_R = p("JACK_R", 5.65, "[P] hole radius for the 6.35 mm jack nose. Its thread is 10.87 across in the Neutrik model [N]. The nut bears on the ring around the hole. Upstream 6.23")
MIDI_R = p("MIDI_R", 2.8, "[P] hole radius for the 3.5 mm jack nose (5.0 mm). Upstream: 8 mm wide notch")
JACK_PAD = p("JACK_PAD", 0.2, "[P] gap between the back wall and the front face of the jack bodies. The nuts close it")
NUTS = p("NUTS", True, "[P] a seat in the back wall for the nuts of the 6.35 mm jacks (Neutrik NRJ-NUT-B, 15 mm across flats, 4.75 thick)")
NUT_SEAT = p("NUT_SEAT", 1.0, "[P] depth of the seat. The nose is 7.9 long: with 1.0 the 4.75 mm nut has thread on all its length")
DISPLAY = p("DISPLAY", True, "[P] hold the display: a printed rest under its board, pins in two of its holes, and posts of the lid that press on its board")
DISP_PRELOAD = p("DISP_PRELOAD", 0.4, "[P] how far the display board bends each spring under the lid")
TL_GRIP = p("TL_GRIP", 0.1, "[P] how far each grip rib of the travel lid presses into the case wall")
EDGE_S = p("EDGE_S", 0.0 if JLC else 0.25, "[P] chamfer on the small ports of the right wall. They stand close together, and 0.4 leaves no flat between them")
PORT_R = p("PORT_R", 2.0, "[P] corner radius of the USB-C window. 2.0 still takes the largest plug (12.35 x 6.5) and leaves 1.0 mm below the 3.5 mm jack hole. It was 1.5, with 0.65 mm")
SLIDER = p("SLIDER", True, "[P] a printed slider in the front wall for S1, the TRS MIDI type A or B switch under the shield. The tray then closes the SD slot above the card")
SL_C = p("SL_C", 0.25 if JLC else 0.2, "[P] sliding gap on each side of the slider, for PETG. 0.15 is tighter")
GLASS = p("GLASS", True, "[P] a pocket under the display opening for a laser cut acrylic window. Printed lid only")
GLASS_T = p("GLASS_T", 1.0, "[P] thickness of the acrylic window. 1.0 is the only stock size that fits inside the 2 mm lid")
CORNER = p("CORNER", True, "[K] a fifth lid screw at shield hole B, the front left corner, as the kit has. Printed lid only")
RIBS = p("RIBS", True, "[P] stiffening ribs under the printed lid and inside the travel lid")

LF = PI_LIFT                        # every level of the stack below is the level of the 27.0 case plus this
Z_PI = round(4.4 + LF, 3)           # [U] Pi underside
PI_T = 1.4                          # [D] Pi board
GAP = 11.0                          # [D] header and standoffs between the Pi and the shield
SH_T = 1.6                          # [K]
ZSB = Z_PI + PI_T + GAP             # shield underside 16.8
SCREW_HEAD_Z = round(2.6 + LF, 3)   # [P] the floor screws' heads bear here, 2.6 above the outer bottom. With a lift the pocket is deeper and the screw stays M2.5 x 6
# Screws, all M2.5 [D]. Clearance holes 2.8, thread-cutting holes 2.2.
R_CLR, R_TAP = 1.4, (1.15 if JLC else 1.1)     # JLC: 2.3 mm holes, for a thread in nylon
FR_SCREW = p("FR_SCREW", not JLC, "[P] the lid screw at the front right. Its cone leaves 0.4 mm of lid beside a key hole. JLC: no screw there, the lid has four")
TONGUE = p("TONGUE", not JLC, "[P] the tongue on the right wall of the tray that centres the cover. It and the wall beside it are 0.9 thick. JLC: none")
SPRING_T = p("SPRING_T", 1.0 if JLC else 0.6, "[P] thickness of the display springs")
COIN_D = 1.0 if JLC else 1.2        # depth of the two coin slots in the 2 mm wall
CAP_R, CAP_K = 2.25, 2.5            # socket head cap screw (ISO 4762): head 4.5 across, 2.5 high. Its pocket is 4.8 across
CSK_R, CSK_TOP = 2.75, 2.85         # countersunk head (ISO 7046, ISO 14581): 90 deg, 1.5 high. Its cone is 5.5 across at the top of the head (the head itself is cut back to 4.7). The cone in the lid is 5.7 across at the face, so the head sits 0.1 below it
LID_SCREW, FLOOR_SCREW = 16.0, 6.0  # lengths. A countersunk screw is measured with its head
ZST = ZSB + SH_T                    # shield top 18.4
ZLU = H - LID                       # lid underside 25.0. The encoder bodies are 6.5 to 6.6 high [N]
TOP = ZLU + ACR_T if ACRYLIC else H # top of the closed case


def bx(k): return k - 66.02
def by(k): return 41.22 - k


JACK_X = [bx(k - 7.23) for k in (19.14, 35.94, 52.79, 69.57)]   # [K] footprint origin, [N] nose axis 7.23 from pad T
JACK_Z = ZSB - 6.5                  # [N] nose axis above the seating plane
JACK_Y0 = by(17.21 - 17.0)          # [K] Y of the jack model's origin. Body face 1.0 further, nose tip 8.9 further
MIDI_Y = [by(40.46), by(66.90)]     # [K] J6, J3
MIDI_Z = ZSB - 2.5                  # [N]
HOLE_A, HOLE_D, HOLE_B = (bx(2.929), by(2.949)), (bx(2.929), by(38.831)), (bx(2.929), by(81.241))   # [K] 3.2 mm
HOLE_C = (bx(74.139), by(2.956))    # [K] 3.0 mm
PI_HOLES = [(14.0, 17.99), (63.0, 17.99), (14.0, -40.01), (63.0, -40.01)]   # [K] 3.0 mm in the shield, 2.75 in the Pi
PI_X0, PI_X1, PI_Y0, PI_Y1 = 10.5, 66.5, -43.505, 41.495       # [K]
ENCS = [(-36.32, 14.58), (33.43, -15.17), (57.55, -15.17)]     # [K] [U]
SW = [(-54.24, 14.59), (27.07, -32.41), (50.66, -32.39)]       # [K]
SW_ROUND = [(-54.24, 14.59), (27.07, -32.90), (50.66, -32.89)] # [U] upstream holes and caps
WINDOW = (-57.9, 9.1, -35.69, -1.39)                           # [U]
# S1, the TRS MIDI type switch: E-Switch EG1390B on the underside of the shield [K] [D].
# Body 7.2 x 3.5 x 1.5, knob 1.5 x 1.0, 2.0 long, pointing down. It travels 1.5 along X.
S1X, S1Y = bx(104.987), by(80.746)
S1_TRAVEL = 1.5
# The acrylic window sits under a lip of the lid: the lip is the bezel and hides the glue.
GLASS_LEDGE, GLASS_LIP, GLASS_GAP = 2.0, LID - 1.2, 0.15      # [P] glue ledge all round, lip thickness (the pocket is 1.2 deep), gap on each side for the laser
# The slider, in the manner of the H2H case: a ribbed grip 8 x 2.6 with 1 mm corners that stands 0.5 out of the wall,
# and a body behind the wall that is longer than the track. Here the wall is also stepped: the grip runs in a 1 mm deep
# recess and the neck in a slot, so the 1 mm web between grip and flange holds the slider both ways.
GRIP_U, GRIP_H, GRIP_R, GRIP_PROUD = 8.0, 2.6, 1.0, 0.3
SLOT_PLAY = 0.2                      # the fork slot is 1.9 for the 1.5 knob
SL_HALF = S1_TRAVEL / 2 + SLOT_PLAY - 0.05   # the track stops the slider 0.05 before the knob reaches the end stop of the switch
FIN_W, FIN_PROUD = 1.6, 1.2          # one fin in the middle of the grip, for a finger tip or a nail
NECK_U, NECK_H, FLANGE_U = 6.0, 1.6, 11.0
REC_D = 1.0                         # depth of the recess for the grip. The web behind it is WALL - REC_D
# The whole underside is one flat face, 0.7 above the Pi's display connector, so the slider prints on it with nothing in the air.
# A sill on the rim of the tray, 1.2 high, comes up into the track and carries the slider.
SL_SILL = ZS + 1.2                  # top of the sill
SL_Z0 = SL_SILL + 0.2               # underside of the slider, drawn in the middle of its vertical play
SL_TOP = ZSB - 2.0                  # top of flange and fork, 0.5 below the body of the switch
SL_CY = 0.15                        # gap between the web and the grip, and between the web and the flange
GLASS_R = 1.0 + GLASS_LEDGE                                    # pocket corner radius: the window corner radius plus the ledge, so the two corners are concentric
XI, YI = HX - WALL, HY - WALL       # inner faces of the walls, 67 and 44
RJ = YI - 3.0                       # the right wall is split at ZLIP between -RJ and RJ. The step in the seam is on the flat of the wall, 2 mm from the corner radius
XL, YL = XI - LIP_GAP, YI - LIP_GAP # outer faces of the lip
XB, YB = XL - LIP_T, YL - LIP_T     # inner faces of the lip


# ---------------------------------------------------------------- helpers
def box(x0, x1, y0, y1, z0, z1): return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def rbox(x0, x1, y0, y1, z0, z1, r, axis="z"):
    b = box(x0, x1, y0, y1, z0, z1)
    if r <= 0: return b
    def along(e):
        a, c = e.Vertexes[0].Point, e.Vertexes[-1].Point
        d = c - a
        return abs(getattr(d, axis)) > 1e-6
    return b.makeFillet(r, [e for e in b.Edges if along(e)])


def cylz(x, y, z0, z1, r): return Part.makeCylinder(r, z1 - z0, V(x, y, z0), V(0, 0, 1))
def cylx(y, z, x0, x1, r): return Part.makeCylinder(r, x1 - x0, V(x0, y, z), V(1, 0, 0))
def cyly(x, z, y0, y1, r): return Part.makeCylinder(r, y1 - y0, V(x, y0, z), V(0, 1, 0))


def prism(pts, a0, a1, axis):
    """pts are (u, z) across the wall. axis x: the wall is normal to X and the prism runs along Y. axis y: the other way."""
    if axis == "x":
        f = Part.Face(Part.makePolygon([V(u, a0, z) for u, z in pts] + [V(pts[0][0], a0, pts[0][1])]))
        return f.extrude(V(0, a1 - a0, 0))
    f = Part.Face(Part.makePolygon([V(a0, u, z) for u, z in pts] + [V(a0, pts[0][0], pts[0][1])]))
    return f.extrude(V(a1 - a0, 0, 0))


def bump_pts(f, s, h, zs, root=0.3):
    z0, z1, z2, z3 = zs
    return [(f - s * root, z0), (f, z0), (f + s * h, z1), (f + s * h, z2), (f, z3), (f - s * root, z3)]


def pocket_pts(fw, s, zs, hold):
    """The pocket for a bump, in a wall whose face is at fw. hold is the flank that keeps the cover on: lo or hi."""
    z0, z1, z2, z3 = zs
    h = LIP_GAP + SNAP; d = SNAP + 0.1
    slo, shi = (z1 - z0) / h, (z3 - z2) / h
    clo, chi = (0.1, 0.15) if hold == "lo" else (0.15, 0.1)
    p0 = z0 + LIP_GAP * slo - clo; p3 = z3 - LIP_GAP * shi + chi
    return [(fw - s * 0.3, p0 - 0.3 * slo), (fw, p0), (fw + s * d, p0 + d * slo), (fw + s * d, p3 - d * shi), (fw, p3), (fw - s * 0.3, p3 + 0.3 * shi)]


NOOPS = []


def fuse_all(base, parts):
    """Fuse and stop if a part is lost: the volume must not go down."""
    for i, q in enumerate(parts):
        r = base.fuse(q)
        if r.isNull() or r.Volume < base.Volume - 1e-6:
            raise RuntimeError("fuse failed, part %d %s" % (i, q.BoundBox))
        base = r
    r = base.removeSplitter()
    if not r.isValid() or len(r.Solids) != 1: raise RuntimeError("fuse gave %d solids, valid %s" % (len(r.Solids), r.isValid()))
    return r


def cut_all(base, tools, shared=0):
    """Cut and stop on a failure. A tool that removes nothing goes on the list NOOPS and into the report, except the
    first `shared` tools: those cut tray and cover alike, and some of them touch only one of the two."""
    for i, t in enumerate(tools):
        for dx in (0.0, 0.0031, -0.0027):
            try:
                tt = t
                if dx:
                    tt = t.copy(); tt.translate(V(dx, dx * 0.7, 0))
                r = base.cut(tt)
                if not r.isNull() and r.isValid() and r.Volume > 0:
                    if i >= shared and r.Volume > base.Volume - 1e-7:
                        b = t.BoundBox; NOOPS.append([round(v, 2) for v in (b.XMin, b.XMax, b.YMin, b.YMax, b.ZMin, b.ZMax)])
                    base = r; break
            except Exception:
                pass
        else:
            raise RuntimeError("cut failed, tool %d %s" % (i, t.BoundBox))
    return base


def outer(z0, z1): return rbox(-HX, HX, -HY, HY, z0, z1, RC)


def face_at(shape, axis, val):
    """The outer wire of the planar face of shape that lies at axis = val."""
    for f in shape.Faces:
        bb = f.BoundBox
        if abs(getattr(bb, axis.upper() + "Min") - val) < 1e-6 and abs(getattr(bb, axis.upper() + "Max") - val) < 1e-6:
            return f.OuterWire
    raise ValueError("no face at %s = %s" % (axis, val))


def flare(x0, x1, y0, y1, r, c, axis="z", at=None, out=1):
    """A 45 deg chamfer tool for the outer edge of a rounded opening. The opening is the
    rounded box x0..x1, y0..y1 (in the plane normal to axis), its outer face is at `at`, and
    the outside is in direction `out` along the axis."""
    a = at - out * c
    b = at + out * 0.01
    def rb(g, p, q):
        if axis == "z": return rbox(x0 - g, x1 + g, y0 - g, y1 + g, min(p, q), max(p, q), r + g, "z")
        if axis == "x": return rbox(min(p, q), max(p, q), x0 - g, x1 + g, y0 - g, y1 + g, r + g, "x")
        return rbox(x0 - g, x1 + g, min(p, q), max(p, q), y0 - g, y1 + g, r + g, "y")
    w0 = face_at(rb(0.0, a, a - out), axis, a)
    w1 = face_at(rb(c + 0.01, b, b + out), axis, b)
    return Part.makeLoft([w0, w1], True, True)


def cone_at(x, y, z, r, c, d):
    """A 45 deg chamfer tool for a round hole of radius r whose outer face is at (x, y, z);
    d is the outward direction, a unit vector along an axis."""
    base = V(x, y, z) - d * c
    return Part.makeCone(r, r + c + 0.01, c + 0.01, base, d)


def vgroove(z, v):
    """A ring that cuts a 45 deg V of depth v into the outer faces at height z."""
    wm = face_at(rbox(-HX + v, HX - v, -HY + v, HY - v, z - 1, z, RC - v), "z", z)
    wl2 = face_at(rbox(-HX, HX, -HY, HY, z - v - 1, z - v, RC), "z", z - v)
    wh2 = face_at(rbox(-HX, HX, -HY, HY, z + v, z + v + 1, RC), "z", z + v)
    inner = Part.makeLoft([wl2, wm, wh2], True, True)
    return box(-HX - 2, HX + 2, -HY - 2, HY + 2, z - v, z + v).cut(inner)


RIGHT = None   # the part of the right wall where the split is at ZLIP, set below


def shadow_line():
    """The shadow line along the real split: at ZS all round, at ZLIP on the right wall."""
    if V_LINE <= 0: return []
    m = box(XI - 0.5, HX + 2, -RJ, RJ, -1, H + 1)
    v = V_LINE
    step = [Part.Face(Part.makePolygon([V(HX + 0.01, y - v - 0.01, ZS), V(HX + 0.01, y + v + 0.01, ZS), V(HX - v, y, ZS), V(HX + 0.01, y - v - 0.01, ZS)])).extrude(V(0, 0, ZLIP - ZS)) for y in (-RJ, RJ)]
    return [vgroove(ZS, V_LINE).cut(m), vgroove(ZLIP, V_LINE).common(m)] + step     # the two steps of the seam get the same V


BUMP_Z = (ZS + 0.4, ZS + 0.4 + SNAP_OUT, ZS + 0.8 + SNAP_OUT, ZS + 1.6 + SNAP_OUT)   # lip bumps: the low ramp holds
TAB_Z = (ZLIP - 2.6, ZLIP - 1.8, ZLIP - 1.4, ZLIP - 1.4 + SNAP_OUT)                  # cover tab bump: the high ramp holds
JTAB = [0.5 * (JACK_X[i] + JACK_X[i + 1]) for i in range(3)]
BUMPS = ([("L", -24.0, -16.0), ("L", 16.0, 24.0), ("F", -45.0, -37.0), ("F", -8.0, 0.0)]
         )    # none on the back wall: no thin tabs between the jacks, two screws hold it
TAB_Y = (24.0, 37.0); TAB_BUMP = (26.5, 34.5)
USBC = (-32.3, 13.0, 4.15 + LF, 10.75 + LF, 4.9)   # [D] centre Y, window width, z0, z1, half width of the body channel
HDMIS = [(-17.5, 11.0, 4.2 + LF, 10.5 + LF, 3.7), (-4.0, 11.0, 4.2 + LF, 10.5 + LF, 3.7)]   # [D]
AUDIO = (10.5, Z_PI + PI_T + 3.0, 4.2)       # [D] centre Y, axis Z, hole radius
AUDIO_R0 = 3.3                               # [P] opening for the barrel alone (6.0), when the jack is not used
# One pin hole for each LED, 1.2 mm, with a funnel on the inside. (x, z, the part that carries it)
LEDS = [(bx(93.45), ZSB - 0.4, "cover"), (bx(97.59), ZSB - 0.4, "cover"),      # [K] shield D1 (red) and D2 (blue), 0603 on the underside, 2.3 behind the board edge
        (51.15, Z_PI + PI_T + 0.6, "tray"), (57.45, Z_PI + PI_T + 0.6, "tray")]  # [N] the two LEDs of the Pi 4, from the Pi model of the shieldXL repository, 2.5 to 3.7 behind the board edge
LED_R = 0.75 if JLC else 0.6          # JLC: 1.5 mm holes, so the powder comes out
# The display: Newhaven NHD-2.7-12864, from the upstream placeholder [U]. Board 82 x 47.5 x 1.0, four 2.5 mm holes on 77 x 42.5.
DISP_DX, DISP_DY = HOLE_B[0] + 62.9, HOLE_B[1] + 39.88      # [K] the display holes sit on shield holes B and D: 0.19 left, 0.14 front of the upstream placeholder
DISP_X0, DISP_X1, DISP_Y0, DISP_Y1 = -65.4 + DISP_DX, 16.6 + DISP_DX, -42.38 + DISP_DY, 5.12 + DISP_DY
DISP_GLASS = (-61.5 + DISP_DX, 12.7 + DISP_DX, -42.38 + DISP_DY, 0.62 + DISP_DY)     # the glass on the board. Nothing of the case touches it
DISP_HOLES = [(x + DISP_DX, y + DISP_DY) for x, y in [(-62.9, -39.88), (-62.9, 2.62), (14.1, -39.88), (14.1, 2.62)]]
DISP_GAP = 3.0                                # shield to display board: the thickness of the printed rest
DISP_Z0 = ZST + DISP_GAP                      # underside of the display board, 21.4
DISP_Z1 = DISP_Z0 + 1.0                       # top of the display board, 22.4
PIN_TOP = ZST + 1.3                           # the tray pins at shield holes B and D go through the shield into the rest
NUT_AF, NUT_T = 15.0, 4.75                    # [D] Neutrik NRJ-NUT-B
NOSE_R = 5.45                                 # [N] the thread of the jack nose, 10.87 across, from 1.0 to 8.2 of the nose. The tip is 8.9 across
ETH_TOP = Z_PI + PI_T + 16.5                  # one top for the Ethernet and USB opening. USB is 16.0 high [D]
KEY_TRIM = {2: 0.4} if FR_SCREW else {}
def lid_screws():
    """Where the printed lid has a countersunk screw."""
    return [HOLE_A, HOLE_C, PI_HOLES[1]] + ([PI_HOLES[3]] if FR_SCREW else []) + ([HOLE_B] if CORNER else [])
#                         # the right edge of the third square key hole stands 0.4 in, clear of the screw cone beside it
SD_PTS = [(31.0, -1), (46.0, -1), (46.0, 4.5 + LF), (44.5, 6.0 + LF), (32.5, 6.0 + LF), (31.0, 4.5 + LF)]   # SD opening with the slider: 45 deg haunches, a 12 mm bridge. It stays open to the bottom edge
VENT_X = [14.5 + 6.0 * i for i in range(7)]  # [U]
VENT_Y = [(-33.0, -5.0), (4.0, 30.0)]        # [U]
FOOT = [(-59.0, -36.0), (-59.0, 36.0), (55.5, -39.2), (55.5, 37.5)]

# ---------------------------------------------------------------- battery variant (BATTERY=1)
# A PiSugar 2 Plus (sold before as the 2 Pro) lies in the bay left of the Pi, its parts side down, on three supports.
# A thin LiPo lies on the floor under it, on tape. Four wires join the board to the Pi's GPIO pins 2, 4, 6, 3 and 5.
# Why parts side down: its battery header (JST PH, top entry) stands about 8.0 mm high with the plug in [E], plus the bend
# of the wires. Parts side up there is no room for it under the shield. Parts side down the plug hangs beside the
# battery, toward the floor.
# The maker's model (ref/pisugar2pro.step, PiSugar, GPL v3) [N] has its own frame: x along the 65 mm side, z along the
# 56 mm side with the USB-C edge at z = -28, y up from the parts face. Its PCB is y 0..1, the parts are at y < 0, and
# the four SMD nuts and the pogo pins are at y > 1. Here: case X = PS_CX - x, case Y = PS_YF + 28 + z, case Z = PS_ZC + y.
PH_MATED = p("PH_MATED", 8.0, "[E] the battery header with its plug in. The header alone is 6.22 in the maker's model [N]. The JST PH catalogue gives 8.0 for the through hole header with its plug, and no height for this surface mount one. Up to 8.5 fits")
PSW_TRAVEL = p("PSW_TRAVEL", 1.5, "[E] travel of the PiSugar power switch knob. The maker's model does not give it. The slider takes 1.2 to 2.0")
PSW_SLOT = p("PSW_SLOT", 1.6, "[P] width of the fork slot of the power slider. The knob is 0.92 wide in the maker's model [N]. 1.6 takes a knob up to 1.4")
PSW_RUN = p("PSW_RUN", 2.8, "[P] how far the power slider can move in its recess. The switch stops it first: knob travel plus the play of the knob in the slot")
PS_STEP = os.path.join(REF, "pisugar2pro.step")
PS_CX, PS_YF = -27.0, -41.0          # [P] board centre in X, and its USB-C edge in Y. The board is x -59.5..5.5, y -41.0..15.0
PS_POST_TOP = math.floor((ZSB - 3.1 - 0.5 - PS_PCB - PS_PAD) / 0.2 + 1e-6) * 0.2    # the PCB stays 0.5 under the display connector of the shield (3.1 high): 11.0
PS_ZC = PS_POST_TOP + PS_PAD          # the parts face of the board, 11.5
BT = FLOOR + BATT_T                   # top of the battery
def ps_xy(xm, zm): return PS_CX - xm, PS_YF + 28.0 + zm
PS_HOLES = [ps_xy(x, z) for x, z in ((28.98, -24.53), (28.98, 24.51), (-29.03, -24.53), (-29.03, 24.51))]   # [N] front left, back left, front right, back right. M2.5 SMD nuts on the side away from the parts
PS_SCREWED = (1, 2)                   # back left and front right: an M2.5 x 8 button head screw from above, through the board's nut, cuts its thread in the post. Front left: a pin.
                                      # Back right: nothing, the battery is under it and has to go in from above. Three supports and two screws hold the board
PS_SCREW = 8.0                        # length of those two screws
PS_NUT = 1.6                          # [N] height of the SMD nuts on the board
PS_USBC_X, PS_USBC_Z = ps_xy(21.1, 0)[0], PS_ZC - 1.6     # [N] the receptacle: x 16.7..25.5 in the model, 3.2 high, 1.0 past the edge
PS_BTN_X = ps_xy(7.9, 0)[0]           # [N] the tap button: a side push button, its plunger 0.3 past the edge
PS_LEDS = [ps_xy(13.0, 0)[0], ps_xy(-13.0, 0)[0]]          # [E] two LEDs on the edge, beside the tap button and beside the switch, from the maker's photo
PS_LED_HOLES = [-38.5, -13.0]         # [P] their pin holes. Each moved up to 1.5 mm off its LED, so it keeps 1 mm from the next opening: it sees the glow
PS_ACT = ps_xy(1.11, -26.21)          # [N] the activate button: a push button on the parts face, plunger 2.0 across, its tip 1.6 under the parts face
ACT_R, ACT_TUBE = 0.8, 1.8            # [P] a 1.6 mm bore from the outer bottom up to 1.0 under the plunger, in a tube 3.6 across: a paper clip presses the button
S2X = ps_xy(-6.03, 0)[0]              # [N] centre of the power switch. Its knob is 0.92 wide, 1.13 high, and stands 0.5 out of the body to the board edge
PSW_KNOB = (0.92, PS_ZC - 1.33, PS_ZC - 0.2, 0.8)     # [N] width, bottom, top, how far it stands out of the body: the body ends 0.8 behind the board edge, the knob ends at the edge
PH_BOX = (ps_xy(32.0, 0)[0], ps_xy(26.6, 0)[0], ps_xy(0, 10.85)[1], ps_xy(0, 18.85)[1])    # [N] the battery header: x -59.0..-53.6, y -2.15..5.85
# The battery bay: the room between the battery header on the left, a wire lane beside the Pi on the right, the front posts and the jack bodies.
BAY = (PH_BOX[1] + 0.2, PI_X0 - 2.2, PS_HOLES[0][1] + 2.25 + 0.08, JACK_Y0 - 24.3 - 0.6)    # x -53.4..8.3, y -35.2..16.11: 61.7 x 51.3
# The 785060 cell is up to 63.0 long. Its bay reaches to 0.5 from the Pi, so there is no lane beside it: the four wires run over the
# right end of the battery, go down in front of it, and pass the front left floor boss of the Pi on their way to the pins.
WIRES_FRONT = CELL30
if WIRES_FRONT: BAY = (BAY[0], PI_X0 - 0.5, BAY[2], BAY[3])                                  # x -53.4..10.0: 63.4 x 51.3
BX0 = (BAY[0] + BAY[1] - BATT_L) / 2; BX1 = BX0 + BATT_L        # the nominal battery is drawn in the middle of the bay
BY0 = (BAY[2] + BAY[3] - BATT_W) / 2; BY1 = BY0 + BATT_W
# The power slider in the front wall, after the TRS slider. Here it lives in the tray below the split: the grip runs in a recess
# of the outer half of the wall, the neck in a notch of the inner half, and the bottom face of the cover closes both from above.
S2_Z0, S2_TOP, S2_FZ0 = 8.0 + LF, PS_ZC - 0.3, 10.0 + LF     # underside of the slider, top of flange and fork, underside of the fork
S2_HALF = PSW_RUN / 2                 # the recess is longer than any travel: the switch is the end stop, as it is under a finger
S2_TIP = PS_YF + 0.45                 # the prongs end 0.35 before the switch body [N]. They hold a knob that ends at the board edge by 0.45, and a longer knob by more
S2_SLOT_Y = PS_YF - 2.2               # the bottom of the fork slot: a knob may stand 2.2 past the board edge
FENCE = [("L", -31.5, -27.5), ("L", -15.6, -12.6), ("R", -24.0, -19.0), ("R", 3.0, 8.0)]   # four low stops beside the battery. No hooks: nothing squeezes the pouch
COIN_F = (0.8, 9.8) if BATTERY else (-27.0, -13.0)   # the front coin slot. The battery variant has its power slider where it was
if BATTERY:
    if ACRYLIC or JLC: raise SystemExit("BATTERY is built for the printed FDM lid only")
    need = FLOOR + BATT_T + 0.5 + PS_COMP          # the parts face must be at least here
    if PS_ZC < need - 1e-6:
        raise SystemExit("the battery does not fit at H = %.1f: the parts face of the PiSugar must be at %.2f and can be at %.2f. Smallest H: %.1f"
                         % (H, need, PS_ZC, H + math.ceil((need - PS_ZC) / 0.2 - 1e-6) * 0.2))
    if BATT_L > BAT_MAX[0] + 1e-6 or BATT_W > BAT_MAX[1] + 1e-6 or BATT_T > BAT_MAX[2] + 1e-6:
        raise SystemExit("the battery %.1f x %.1f x %.1f is too large for the bay: it can be %.1f x %.1f x %.1f. CELL=785060 draws a taller bay" % ((BATT_L, BATT_W, BATT_T) + BAT_MAX))
    BUMPS = [b for b in BUMPS if b[1] != -45.0] + [("F", -63.5, -56.5)]     # the front left snap moves to the corner: the USB-C window is where it was


def lip_mask(z0, z1):
    if BATTERY:                                                     # the front lip stops on each side of the power slider: its flange runs behind the wall
        front = [box(-HX - 1, S2X - 9.0, -HY - 1, -40.0, z0, z1), box(S2X + 9.0, PI_X0 - 0.6, -HY - 1, -40.0, z0, z1)]
    else:
        front = [box(-HX - 1, PI_X0 - 0.6, -HY - 1, -40.0, z0, z1)]      # front wall, left of the Pi
    return [box(-HX - 1, -60.0, -HY - 1, 40.0, z0, z1)] + front + [   # left wall, up to the column at the back left
            box(JACK_X[3] + JACK_R + 2.0, 12.0, 40.0, HY + 1, z0, z1)]   # back wall, only between the last jack and the Ethernet jack


def battery_ports():
    """The openings of the battery variant in the front wall, cut in tray and cover alike: the PiSugar's USB-C window,
    the same size as the Pi's, a pin hole for the tap button, and a pin hole with a funnel for each of two LEDs.
    The small holes sit on the split line, where the cover meets the tray."""
    yi = -YI + 1.4                                          # the inner face of the lip and its base, 3.4 behind the outer face
    w, h = USBC[1], USBC[3] - USBC[2]
    x0, x1, z0, z1 = PS_USBC_X - w / 2, PS_USBC_X + w / 2, PS_USBC_Z - h / 2, PS_USBC_Z + h / 2
    t = [rbox(x0, x1, -HY - 1, yi + 0.2, z0, z1, PORT_R, "y"), flare(x0, x1, z0, z1, PORT_R, EDGE, "y", -HY, -1)]
    for x in PS_LED_HOLES:
        t.append(cyly(x, ZS, -HY - 1, yi + 0.2, LED_R))
        t.append(cone_at(x, -HY, ZS, LED_R, 0.3, V(0, -1, 0)))
        t.append(Part.makeCone(LED_R + 1.4, LED_R, 1.2, V(x, yi + 0.01, ZS), V(0, -1, 0)))
    t.append(cyly(PS_BTN_X, ZS, -HY - 1, yi + 0.2, LED_R))   # a straight bore guides the pin onto the plunger
    t.append(cone_at(PS_BTN_X, -HY, ZS, LED_R, 0.3, V(0, -1, 0)))
    return t


def side_solid(side, pts_fn, a0, a1):
    if side == "L": return prism(pts_fn(-XL, -1), a0, a1, "x")
    if side == "F": return prism(pts_fn(-YL, -1), a0, a1, "y")
    if side == "B": return prism(pts_fn(YL, 1), a0, a1, "y")


def port_edges():
    """The outer edges of the port openings, chamfered as the H2H case frames its ports.
    The same tools cut the tray and the cover, so a hole split at its axis gets one chamfer."""
    if EDGE <= 0: return []
    if NUTS:                                                # one seat for the four nuts. A 15 mm nut needs 17.4 to turn, and the jacks are 16.8 apart
        x0, x1, z0, z1 = JACK_X[0] - 9.0, JACK_X[3] + 9.0, -4.0, JACK_Z + 9.0       # it runs out through the bottom edge
        t = [rbox(x0, x1, HY - NUT_SEAT, HY + 1, z0, z1, 3.0, "y"), flare(x0, x1, z0, z1, 3.0, EDGE, "y", HY, 1)]
    else:
        t = [cone_at(x, HY, JACK_Z, JACK_R, EDGE, V(0, 1, 0)) for x in JACK_X]
    t += [rbox(12.3, 65.35, YI - 0.1, HY + 1, Z_PI + PI_T - 0.3, ETH_TOP, 0.6, "y"),       # Ethernet and USB: one opening with round corners, in tray and cover
          flare(12.3, 65.35, Z_PI + PI_T - 0.3, ETH_TOP, 0.6, EDGE, "y", HY, 1)]
    t += [cone_at(HX, y, MIDI_Z, MIDI_R, EDGE_S, V(1, 0, 0)) for y in MIDI_Y]
    y, w, z0, z1, hb = USBC
    t.append(flare(y - w / 2, y + w / 2, z0, z1, PORT_R, EDGE_S, "x", HX))
    if HDMI:
        for y, w, z0, z1, hb in HDMIS:
            t.append(flare(y - w / 2, y + w / 2, z0, z1, 1.5, EDGE_S, "x", HX))
    if PIAUDIO:
        y, z, r = AUDIO
        t.append(cone_at(HX, y, z, r, EDGE_S, V(1, 0, 0)))
    for x, z, part in LEDS:                                 # pin hole, 0.3 chamfer outside, funnel from 4 mm inside
        t.append(cyly(x, z, -HY - 1, -YI + 0.5, LED_R))
        t.append(cone_at(x, -HY, z, LED_R, 0.3, V(0, -1, 0)))
        fl = 1.0 if JLC else 1.2                            # the funnel leaves 0.8 of wall round the hole, JLC 1.0
        t.append(Part.makeCone(LED_R + 1.4, LED_R, fl, V(x, -YI + 0.01, z), V(0, -1, 0)))
    if SLIDER:                                              # the SD opening
        try:
            f0 = Part.Face(Part.makePolygon([V(x, -HY + EDGE, z) for x, z in SD_PTS + SD_PTS[:1]]))
            f1 = f0.makeOffset2D(EDGE + 0.01, join=2); f1.translate(V(0, -EDGE - 0.01, 0))
            t.append(Part.makeLoft([f0.OuterWire, f1.OuterWire], True, True))
        except Exception as ex:
            print("SD chamfer failed", ex)
    if BATTERY: t += battery_ports()
    return t


# ---------------------------------------------------------------- the battery bay in the tray
def battery_tray_adds(lips=True):
    """Supports for the PiSugar, ribs and low stops round the battery, and a guide tube under the activate button."""
    a = []
    for i, (x, y) in enumerate(PS_HOLES):
        if i == 3: continue                                 # back right: the battery is under this hole, so nothing stands there
        a.append(cylz(x, y, FLOOR - 0.2, PS_POST_TOP, 2.25))
        if i not in PS_SCREWED:                             # a pin into the bore of the board's nut, 2.0 across
            zt = PS_POST_TOP + PS_PAD + PS_PCB + 0.4
            a.append(cylz(x, y, PS_POST_TOP - 0.01, zt, 0.8))
            a.append(Part.makeCone(0.8, 0.5, 0.3, V(x, y, zt), V(0, 0, 1)))
    x0, x1, y0, y1 = BAY
    # a rib in front and one behind the battery. The one behind stays 0.5 under the jack bodies
    a.append(box(x0, x1 - (1.0 if WIRES_FRONT else 0.0), y0 - 1.2, y0, FLOOR - 0.2, FLOOR + 3.0))   # 785060: it ends 1.0 short, the wires pass its end
    a.append(box(x0, x1, y1, y1 + 1.2, FLOOR - 0.2, JACK_Z - 6.2 - 0.5))
    # four stops, 1.0 thick. Left: 3.0 high. Right: 2.4 high, under the level of the Pi, so the wires in the lane pass over them
    for side, ya, yb in FENCE:
        if side == "L": a.append(box(x0 - 1.0, x0, ya, yb, FLOOR - 0.2, FLOOR + 3.0))
        elif WIRES_FRONT: a.append(box(x1, x1 + 1.0, ya, yb, FLOOR - 0.2, Z_PI - 0.3))     # under the edge of the Pi, 0.3 below it
        else: a.append(box(x1, x1 + 1.0, ya, yb, FLOOR - 0.2, Z_PI))
    # the guide tube for the pin that presses the activate button. It ends 1.0 under the plunger
    a.append(cylz(PS_ACT[0], PS_ACT[1], FLOOR - 0.2, PS_ZC - 1.6 - 1.0, ACT_TUBE))
    return a


def battery_tray_cuts():
    c = []
    # the power slider: a recess for the grip in the outer half of the wall, a notch for the neck in the inner half. Both open at the split
    du = GRIP_U / 2 + S2_HALF; dn = NECK_U / 2 + S2_HALF + 0.1
    c.append(rbox(S2X - du, S2X + du, -HY - 1, -HY + REC_D, S2_Z0 - SL_C, ZS + 3, GRIP_R + SL_C, "y"))
    c.append(box(S2X - dn, S2X + dn, -HY + REC_D - 0.1, -YI + 0.1, S2_Z0 + 0.4 - SL_C, ZS + 1))
    if EDGE > 0:
        c.append(flare(S2X - du, S2X + du, S2_Z0 - SL_C, ZS + 3, GRIP_R + SL_C, EDGE, "y", -HY, -1).common(box(-99, 99, -99, 99, -1, ZS)))
    # a pocket 1.0 deep under the battery plug, where its wires turn
    c.append(rbox(PH_BOX[0] - 0.4, BAY[0], PH_BOX[2] - 1.0, PH_BOX[3] + 1.0, FLOOR - 1.0, FLOOR + 1, 1.0))
    c.append(cylz(PS_ACT[0], PS_ACT[1], -1, PS_ZC, ACT_R))                   # the bore under the activate button
    c.append(cone_at(PS_ACT[0], PS_ACT[1], 0, ACT_R, 0.4, V(0, 0, -1)))
    for i in PS_SCREWED:                                    # the screw from above cuts its thread here, 2.2 across and 4.0 deep
        x, y = PS_HOLES[i]
        c.append(cylz(x, y, PS_POST_TOP - 4.0, PS_POST_TOP + 1, R_TAP))
    return c


# ---------------------------------------------------------------- tray
def build_tray(snaps=True):
    t = outer(0, ZS)
    t = t.makeChamfer(CH, [e for e in t.Edges if e.BoundBox.ZMax < 1e-6])
    t = t.cut(rbox(-XI, XI, -YI, YI, FLOOR, ZS + 1, RC - WALL))
    adds = []
    # the lip and its base. They stand only where nothing of the board stack has to pass on its way down.
    base = rbox(-XI - 0.3, XI + 0.3, -YI - 0.3, YI + 0.3, FLOOR - 0.3, ZS, RC - WALL).cut(box(-XB, XB, -YB, YB, 0, ZS + 1))
    lip = rbox(-XL, XL, -YL, YL, ZS - 0.5, ZLIP, max(RC - WALL - LIP_GAP, 0.1))
    lip = lip.makeChamfer(0.4, [e for e in lip.Edges if e.BoundBox.ZMin > ZLIP - 1e-6])   # lead-in for the cover
    lip = lip.cut(box(-XB, XB, -YB, YB, 0, ZLIP + 1))
    for m in lip_mask(0, ZLIP + 1):
        adds.append(base.common(m)); adds.append(lip.common(m))
    # the right wall goes up to ZLIP as one port panel, with a tongue that centres the cover
    adds.append(outer(ZS - 0.5, ZLIP).common(box(XI, HX + 1, -RJ, RJ, 0, ZLIP + 1)))
    if TONGUE: adds.append(box(XI, XI + 0.9, -RJ + 0.2, RJ - 0.2, ZLIP - 0.3, ZLIP + 1.4))
    # back wall: bring the inner face up to the jack bodies
    # It is one solid block with the wall. Before, it ended at YB + 0.2 and stood as a 0.4 mm fin with a 1.2 mm trench behind it.
    adds.append(box(JACK_X[0] - 9.3, JACK_X[3] + 9.6, JACK_Y0 + 1.0 + JACK_PAD, YI + 0.2, FLOOR - 0.2, ZS))
    # columns under the shield. A, C and D carry a locating pin.
    cols = [(-XL, -60.8, 35.2, YL), (5.95, 10.2, 34.0, YL), (-XL, -60.6, -0.6, 5.4), (-XL, -60.6, -33.0, -27.0)] + ([] if BATTERY else [(-56.0, -50.0, -YL, -40.6)])   # the battery variant has its USB-C window where the front column was
    if ACRYLIC or DISPLAY: cols.append((-XL, -60.0, -YL, -36.6))   # at shield hole B. Acrylic: the fourth panel screw goes into it. Printed lid: it carries a pin for the display rest
    keep = rbox(-XL, XL, -YL, YL, 0, ZSB + 1, max(RC - WALL - LIP_GAP, 0.1))      # stay clear of the cover's rounded inner corners
    for x0, x1, y0, y1 in cols:
        adds.append(box(x0, x1, y0, y1, FLOOR - 0.2, ZSB).common(keep))
    # column C cannot be wider: a jack body is 0.3 from it on one side, and the Pi passes 0.3 from it on the other on its way down
    pins = [(HOLE_D, 3.2, DISPLAY)] + ([(HOLE_C, 3.0, False)] if ACRYLIC else []) + ([(HOLE_B, 3.2, True)] if DISPLAY and not ACRYLIC and not CORNER else [])
    for (x, y), d, tall in pins:                            # a tall pin goes through the shield into the display rest
        r = d / 2 - PIN_CLR; zt = (PIN_TOP if tall else ZSB + 1.4) - 0.4
        adds.append(cylz(x, y, ZSB - 0.2, zt, r))
        adds.append(Part.makeCone(r, r - 0.4, 0.4, V(x, y, zt), V(0, 0, 1)))
    # a boss under each of the four Pi holes: four floor screws hold the Pi to the tray.
    # Wide where the screw head sits, 3.0 at the top, inside the Pi's 6 mm keep-out round each hole.
    for x, y in PI_HOLES:
        adds.append(cylz(x, y, FLOOR - 0.2, Z_PI - 0.8, 3.7))
        adds.append(cylz(x, y, FLOOR - 0.2, Z_PI, 3.0))
    if snaps:
        for side, a0, a1 in BUMPS:
            adds.append(side_solid(side, lambda f, s: bump_pts(f, s, LIP_GAP + SNAP, BUMP_Z), a0, a1))
    if SLIDER:                                              # the sill under the slider: wide in the recess, narrower in the slot, 0.2 from the cover on each side
        du = (GRIP_U + S1_TRAVEL) / 2 + SL_C - LIP_GAP; dn = (NECK_U + S1_TRAVEL) / 2 + SL_C - LIP_GAP
        adds.append(box(S1X - du, S1X + du, -HY, -HY + REC_D, ZS - 0.1, SL_SILL))
        adds.append(box(S1X - dn, S1X + dn, -HY + REC_D - 0.01, -YI, ZS - 0.1, SL_SILL))
    if BATTERY: adds += battery_tray_adds(snaps)
    t = fuse_all(t, adds)

    cuts = shadow_line() + port_edges(); n_shared = len(cuts)
    for x in JACK_X:                                        # 6.35 mm jacks: saddle in the wall, slot in the lip
        cuts.append(cyly(x, JACK_Z, JACK_Y0, HY + 1, JACK_R))
    y, w, z0, z1, hb = USBC                                 # right wall: USB-C window, and a channel for the body on its way down
    cuts.append(rbox(XI - 0.5, HX + 1, y - w / 2, y + w / 2, z0, z1, PORT_R, "x"))
    cuts.append(box(XI - 0.1, XI + 1.0, y - hb, y + hb, z1 - 2.0, ZLIP + 2))
    if HDMI:
        for y, w, z0, z1, hb in HDMIS:
            cuts.append(rbox(XI - 0.5, HX + 1, y - w / 2, y + w / 2, z0, z1, 1.5, "x"))
            cuts.append(box(XI - 0.1, XI + 1.0, y - hb, y + hb, z1 - 2.0, ZLIP + 2))
    else:
        for y, w, z0, z1, hb in HDMIS:
            cuts.append(box(XI - 0.1, XI + 1.0, y - hb, y + hb, Z_PI + PI_T - 0.6, ZLIP + 2))
    y, z, r = AUDIO
    if PIAUDIO:
        cuts.append(cylx(y, z, XI - 0.5, HX + 1, r))
        cuts.append(box(XI - 0.5, HX + 1, y - r, y + r, z, ZLIP + 2))
    else:                                                   # only the barrel passes: a 6.6 mm slot. The cover closes it above the barrel
        cuts.append(cylx(y, z, XI - 0.5, HX + 1, AUDIO_R0))
        cuts.append(box(XI - 0.5, HX + 1, y - AUDIO_R0, y + AUDIO_R0, z, ZLIP + 2))
    for y in MIDI_Y:                                        # 3.5 mm jacks: saddle in the panel, slot through the tongue
        cuts.append(cylx(y, MIDI_Z, XI - 0.5, HX + 1, MIDI_R))
        if TONGUE: cuts.append(box(XI - 0.5, XI + 1.2, y - MIDI_R, y + MIDI_R, MIDI_Z, ZLIP + 2))
    if snaps:                                               # pocket for the bump of the cover tab
        cuts.append(prism(pocket_pts(XI, 1, TAB_Z, "hi"), TAB_BUMP[0] - 0.3, TAB_BUMP[1] + 0.3, "x"))
    if SLIDER:                                              # SD card. The wall closes above it and carries the slider. Put the card in after the stack
        cuts.append(Part.Face(Part.makePolygon([V(x, -HY - 1, z) for x, z in SD_PTS + SD_PTS[:1]])).extrude(V(0, HY - YI + 2, 0)))
    else:
        cuts.append(box(31.0, 46.0, -HY - 1, -YI + 1, -1, ZS + 1))                    # SD card. Open to the top, so the card can stay in
    for x in VENT_X:
        for y0, y1 in VENT_Y:
            v = rbox(x, x + 3.0, y0, y1, -1, FLOOR + 0.5, 1.2)
            for hx, hy in PI_HOLES:                         # the vents stay clear of the bosses
                v = v.cut(cylz(hx, hy, -2, FLOOR + 1, 4.5))
            if v.Volume > 1: cuts.append(v)
    for x, y in PI_HOLES:                                   # floor screws M2.5 x 6, socket head: the 2.5 mm head sits 0.1 inside the floor, in a 4.8 mm pocket
        cuts.append(cylz(x, y, -1, Z_PI + 1, R_CLR))
        cuts.append(cylz(x, y, -1, SCREW_HEAD_Z, CAP_R + 0.15))
        cuts.append(cone_at(x, y, 0, CAP_R + 0.15, 0.2, V(0, 0, -1)))
    for x, y in ((HOLE_A, HOLE_B) if ACRYLIC else (HOLE_A, HOLE_C) + ((HOLE_B,) if CORNER else ())):   # the lid screws end here
        cuts.append(cylz(x, y, ZSB - 9.0, ZSB + 1, R_TAP))
        if INSERT: cuts.append(cylz(x, y, ZSB - 5.0, ZSB + 1, 1.6))
    if FEET:
        for x, y in FOOT:
            cuts.append(cylz(x, y, -1, 0.4, 4.2))
    if BATTERY: cuts += battery_tray_cuts()
    return cut_all(t, cuts, n_shared).removeSplitter()


# ---------------------------------------------------------------- cover
def display_springs(preload):
    """Four leaf springs under the lid that press on the display board, beside the glass. Each is a beam 0.6 thick
    and 14 long between two posts, with a foot in its middle. The foot stands DISP_PRELOAD inside the board, so the
    board bends the beam by that much. Printed lid down, each beam is a bridge between its two posts.
    Without preload the feet are left out: the fit checks use that."""
    gx0, gx1, gy0, gy1 = DISP_GLASS
    xa, xb = DISP_X0 + 0.3, gx0 - 0.6                       # the strip of board left of the glass
    ya, yb = gy1 + 0.8, DISP_Y1 - 0.3                       # the strip behind the glass
    zb = DISP_Z1 + 0.5                                      # underside of the beams
    out = []
    # FDM: four beams 0.6 thick with a 14 mm span. JLC: two beams 1.0 thick with a 30 mm span. In PA12 (E about 1750 MPa) such a
    # beam gives about 3.4 N/mm, so 0.4 of preload is 1.4 N and 9 MPa in the beam.
    spans = (("y", -35.5, -2.5), ("x", -45.0, -12.0)) if JLC else (("y", -34.0, -17.0), ("y", -16.0, 1.0), ("x", -50.0, -33.0), ("x", -9.0, 8.0))
    for ax, a0, a1 in spans:
        def bx_(u0, u1, z0, z1): return box(xa, xb, u0, u1, z0, z1) if ax == "y" else box(u0, u1, ya, yb, z0, z1)
        out += [bx_(a0, a0 + 1.5, zb, ZLU + 0.1), bx_(a1 - 1.5, a1, zb, ZLU + 0.1), bx_(a0, a1, zb, zb + SPRING_T)]
        if preload:
            m = (a0 + a1) / 2
            out.append(bx_(m - 0.8, m + 0.8, DISP_Z1 - DISP_PRELOAD, zb + 0.01))
    return out


def build_cover(snaps=True, crush=True):
    if ACRYLIC:
        c = outer(ZS, ZLU).cut(rbox(-XI, XI, -YI, YI, ZS - 1, ZLU + 1, RC - WALL))
    else:
        c = outer(ZS, H)
        c = c.makeChamfer(CH_TOP, [e for e in c.Edges if e.BoundBox.ZMin > H - 1e-6])
        c = c.cut(rbox(-XI, XI, -YI, YI, ZS - 1, ZLU, RC - WALL))
    c = c.cut(box(XI - 0.1, HX + 1, -RJ, RJ, ZS - 1, ZLIP))                           # right wall starts at ZLIP. The same width as the panel of the tray: no slit
    if TONGUE: c = c.cut(box(XI - 0.1, XI + 1.1, -RJ, RJ, ZLIP - 1, ZLIP + 1.6))      # rebate for the tongue
    adds = []
    # four screw posts clamp the shield: A and C over the tray columns, two over the right Pi standoffs
    (ax, ay), (cx, cy) = HOLE_A, HOLE_C
    z0 = ZST + HOLD_GAP
    (rx, ry), (fx, fy) = PI_HOLES[1], PI_HOLES[3]
    adds.append(cylz(ax, ay, z0, ZLU + 0.2, 3.8)); adds.append(box(-XI - 0.2, ax, ay - 3.0, ay + 3.0, z0, ZLU + 0.2))
    adds.append(cylz(cx, cy, z0, ZLU + 0.2, 3.5)); adds.append(box(cx - 2.5, cx + 2.5, cy, YI + 0.2, z0, ZLU + 0.2))
    adds.append(cylz(rx, ry, z0, ZLU + 0.2, 3.8)); adds.append(box(rx, XI + 0.2, ry - 3.0, ry + 3.0, z0, ZLU + 0.2))
    if FR_SCREW or ACRYLIC: adds.append(cylz(fx, fy, z0, ZLU + 0.2, 3.0)); adds.append(box(fx, XI + 0.2, fy - 2.0, fy + 2.0, z0, ZLU + 0.2))
    # tongue that closes the SD slot of the tray above the card. The opening that stays is the upstream one [U].
    if not SLIDER: adds.append(box(31.2, 45.8, -HY, -YI, 6.0 + LF, ZS + 0.5))
    if not PIAUDIO:                                         # tongue that closes the slot above the barrel of the Pi's audio jack
        y, z, r = AUDIO
        adds.append(box(XI, HX, y - AUDIO_R0 + 0.1, y + AUDIO_R0 - 0.1, z + (2.6 if JLC else 2.4), ZLIP + 0.5).cut(cylx(y, z, XI - 1, HX + 1, AUDIO_R0)))   # its underside follows the round opening
    if RIBS and not ACRYLIC:                                # ribs under the lid, 3 mm high, over the free part of the shield. They tie the lid to three walls and a post
        zr = ZLU - 3.0
        adds.append(box(-XI - 0.1, 18.8, 25.2, 26.8, zr, ZLU + 0.1))                  # along X, behind the encoder and the key on the left
        adds.append(box(17.2, 18.8, -20.0, YI + 0.1, zr, ZLU + 0.1))                  # along Y, beside the display
        adds.append(box(18.8, PI_HOLES[1][0], 17.2, 18.8, zr, ZLU + 0.1))             # along X, to the post on the right
        adds.append(box(-10.8, -9.2, 5.8, 25.2, zr, ZLU + 0.1))                       # along Y, down to the display
    # tab behind the right wall, between the wall and the USB sockets. Its bump is the snap of the right side.
    adds.append(box(XL - 1.0, XL, TAB_Y[0], TAB_Y[1], ZLIP - 2.9, ZLU + 0.2))
    adds.append(box(XL - 0.1, XI + 0.2, TAB_Y[0], TAB_Y[1], ZLIP + 1.8, ZLU + 0.2))
    if snaps:
        adds.append(prism(bump_pts(XL, 1, LIP_GAP + SNAP, TAB_Z), TAB_BUMP[0], TAB_BUMP[1], "x"))
    if DISPLAY and not ACRYLIC: adds += display_springs(crush)
    if CORNER and not ACRYLIC:                              # a web from the corner post to the left and front walls. It stays 0.5 from the glass
        adds.append(box(-XI - 0.2, DISP_GLASS[0] - 0.5, -YI - 0.2, HOLE_B[1] + 3.5, DISP_Z1 + 0.1, ZLU + 0.2))
    if ACRYLIC: adds = [a.common(box(-99, 99, -99, 99, 0, ZLU)) for a in adds]
    if NUTS:                                                # the back wall is 3.8 thick around the jacks, as in the tray, so the nuts clamp on solid wall
        adds.append(box(-60.6, JACK_X[3] + JACK_R + 1.8, JACK_Y0 + 1.0 + JACK_PAD, YI + 0.2, ZS, ZLU + (0.0 if ACRYLIC else 0.1)))   # from the column at the back left to the lip beside the last jack
    c = fuse_all(c, adds)

    cuts = shadow_line() + port_edges(); n_shared = len(cuts)
    if not ACRYLIC and EDGE > 0:                            # crisp 45 deg edges on every lid opening
        for x, y in ENCS:
            cuts.append(cone_at(x, y, H, 4.0, EDGE, V(0, 0, 1)))
        for x, y in lid_screws():                           # countersunk screws, flush: the cone is the edge
            cuts.append(Part.makeCone(R_CLR, CSK_TOP + 0.5, CSK_TOP + 0.5 - R_CLR, V(x, y, H - (CSK_TOP - R_CLR)), V(0, 0, 1)).fuse(cylz(x, y, ZST - 1, H - 1, R_CLR)))
        if KEYS == "round":
            for x, y in SW_ROUND:
                cuts.append(cone_at(x, y, H, 6.5, EDGE, V(0, 0, 1)))
        else:
            for i, (x, y) in enumerate(SW):
                x1 = x + 9.5 - KEY_TRIM.get(i, 0)
                fl = flare(x - 9.5, x1, y - 9.5, y + 9.5, 1.0, EDGE, "z", H)
                if i in KEY_TRIM: fl = fl.cut(box(x1, x1 + 2, y - 11, y + 11, H - 2, H + 2))     # no chamfer on the edge beside the screw
                cuts.append(fl)
        wx0, wx1, wy0, wy1 = WINDOW
        cuts.append(flare(wx0, wx1, wy0, wy1, 1.0, EDGE, "z", H))
    if not ACRYLIC and FRAME_LINE:                          # the lid as a plate in a frame: a V groove 0.8 wide and 0.4 deep,
        gc, gd = 2.3, 0.4                                   # its axis 2.3 in from the edge. 45 deg sides: printed lid down, it needs no bridge
        def rr(i, z0, z1, at): return face_at(rbox(-HX + i, HX - i, -HY + i, HY - i, z0, z1, RC - i), "z", at)
        wc = rr(gc, H - gd - 1, H - gd, H - gd)
        a_ = Part.makeLoft([wc, rr(gc - gd - 0.01, H + 0.01, H + 1, H + 0.01)], True, True)
        b_ = Part.makeLoft([wc, rr(gc + gd + 0.01, H + 0.01, H + 1, H + 0.01)], True, True)
        cuts.append(a_.cut(b_))
    if ACRYLIC:
        for x, y in (HOLE_A, PI_HOLES[1], PI_HOLES[3]): cuts.append(cylz(x, y, ZST - 1, H + 1, R_CLR))     # M2.5 x 16. The printed lid has its holes with the cones above
    if GLASS and not ACRYLIC:                               # pocket for the acrylic window, cut from below: it prints lid down with no bridge
        wx0, wx1, wy0, wy1 = WINDOW; g = GLASS_LEDGE
        cuts.append(rbox(wx0 - g, wx1 + g, wy0 - g, wy1 + g, ZLU - 1, H - GLASS_LIP, GLASS_R))
    if SLIDER:                                              # the slider's track: a recess for the grip, and a slot for the neck in the web that is left
        du = GRIP_U / 2 + SL_HALF; dn = NECK_U / 2 + SL_HALF + 0.1          # the ends of the recess stop the grip. The neck has 0.1 more
        zt = SL_Z0 + GRIP_H + SL_C; zn = SL_Z0 + NECK_H + SL_C
        cuts.append(rbox(S1X - du, S1X + du, -HY - 1, -HY + REC_D, ZS - 3, zt, GRIP_R + SL_C, "y"))
        cuts.append(box(S1X - dn, S1X + dn, -HY + REC_D - 0.1, -YI + 1, ZS - 1, zn))
        if EDGE > 0: cuts.append(flare(S1X - du, S1X + du, ZS - 3, zt, GRIP_R + SL_C, EDGE, "y", -HY, -1))
        def lead(y, s, z, x0, x1):                          # a 0.4 lead-in on an edge of the web, so the cover finds its way between grip and flange
            return Part.Face(Part.makePolygon([V(x0, y, z - 0.01), V(x0, y + s * 0.4, z - 0.01), V(x0, y, z + 0.4), V(x0, y, z - 0.01)])).extrude(V(x1 - x0, 0, 0))
        cuts += [lead(-HY + REC_D, 1, zn, S1X - dn, S1X + dn), lead(-YI, -1, zn, S1X - dn, S1X + dn),
                 lead(-YI, -1, ZS, S1X - FLANGE_U / 2 - 1.5, S1X - dn), lead(-YI, -1, ZS, S1X + dn, S1X + FLANGE_U / 2 + 1.5)]
    if snaps:
        for side, a0, a1 in BUMPS:
            fw = {"L": -XI, "F": -YI, "B": YI}[side]; s = 1 if side == "B" else -1
            cuts.append(prism(pocket_pts(fw, s, BUMP_Z, "lo"), a0 - 0.3, a1 + 0.3, "x" if side == "L" else "y"))
    for x in JACK_X:
        cuts.append(cyly(x, JACK_Z, JACK_Y0, HY + 1, JACK_R))
    for y in MIDI_Y:
        cuts.append(cylx(y, MIDI_Z, XI - 0.5, HX + 1, MIDI_R))
    if not ACRYLIC:                                         # the holes of the lid. The acrylic panel has its own
        for x, y in ENCS:
            cuts.append(cylz(x, y, ZLU - 1, H + 1, 4.0))
        if KEYS == "round":
            for (x, y), (kx, ky) in zip(SW_ROUND, SW):
                cuts.append(cylz(x, y, ZLU - 1, H + 1, 6.5))
                cuts.append(box(kx - 8.2, kx + 8.2, ky - 8.2, ky + 8.2, ZLU - 1, ZLU + 1.2))   # a switch on a spacer fits under the lid
        else:
            for i, (x, y) in enumerate(SW):                     # from the lid underside: the cut does not notch the screw post beside the third key
                cuts.append(rbox(x - 9.5, x + 9.5 - KEY_TRIM.get(i, 0), y - 9.5, y + 9.5, ZLU, H + 1, 1.0))
        wx0, wx1, wy0, wy1 = WINDOW
        cuts.append(rbox(wx0, wx1, wy0, wy1, ZLU - 1, H + 1, 1.0))
    cuts.append(box(-HX - 1, -HX + COIN_D, -7.0, 7.0, ZS - 0.1, ZS + 2.0))               # slot for a small coin or a pick, left
    cuts.append(box(COIN_F[0], COIN_F[1], -HY - 1, -HY + COIN_D, ZS - 0.1, ZS + 2.0))    # and front
    return cut_all(c, cuts, n_shared).removeSplitter()


# ---------------------------------------------------------------- travel lid
def build_travel(grip_fit=True):
    """A cap over the knobs and keys. It grips the top 7 mm of the case with four ribs on each long side, and ends 1 mm above the jack nuts."""
    g, w, grip = 0.3, 1.6, 7.0
    z0, z1 = TOP - grip, TOP + KNOB_H
    t = rbox(-HX - g - w, HX + g + w, -HY - g - w, HY + g + w, z0, z1 + w, RC + g + w)
    t = t.makeChamfer(0.8, [e for e in t.Edges if e.BoundBox.ZMin > z1 + w - 1e-6])
    t = t.cut(rbox(-HX - g, HX + g, -HY - g, HY + g, z0 - 1, z1, RC + g))
    e = TL_GRIP if grip_fit else 0.0                        # the ribs press into the walls. For the fit checks they only touch
    for x in (-50.0, -17.0, 17.0, 50.0):
        t = t.fuse(box(x - 1.5, x + 1.5, HY - e, HY + g + 0.2, z0, TOP)).fuse(box(x - 1.5, x + 1.5, -HY - g - 0.2, -HY + e, z0, TOP))
    for sx in (-1, 1):                                      # four corner pads stand on the lid face: the travel lid cannot slide down onto the jack nuts
        for sy in (-1, 1):
            t = t.fuse(rbox(sx * (HX + g + 0.2) - 5.2, sx * (HX + g + 0.2) + 5.2, sy * (HY + g + 0.2) - 5.2, sy * (HY + g + 0.2) + 5.2, TOP, z1 + 0.1, 1.0).common(rbox(-HX - g - 0.1, HX + g + 0.1, -HY - g - 0.1, HY + g + 0.1, TOP, z1 + 0.2, RC + g)))
    if RIBS: return build_travel_ribs(t, z1)
    return t.removeSplitter()


def build_travel_ribs(t, z1):
    """Ribs under the top of the travel lid, 2.4 high. They pass at least 11 mm from each encoder axis."""
    g = 0.3
    for x in (-52.0, -5.0, 45.0):
        t = t.fuse(box(x - 0.8, x + 0.8, -HY - g - 0.1, HY + g + 0.1, z1 - 2.4, z1 + 0.1))
    return t.fuse(box(-HX - g - 0.1, HX + g + 0.1, -0.8, 0.8, z1 - 2.4, z1 + 0.1)).removeSplitter()


# ---------------------------------------------------------------- slider and window
def build_slider(pos=1):
    """The slider for S1, in the case frame. pos is the end of the travel: 1 or -1. It prints on its flat underside."""
    xc = S1X + pos * S1_TRAVEL / 2
    yo, yi, z0 = -HY, -YI, SL_Z0
    yg = yo + REC_D - SL_CY                                  # back of the grip
    yf0, yf1 = yi + SL_CY, yi + 1.2                          # the flange
    grip = rbox(xc - GRIP_U / 2, xc + GRIP_U / 2, yo - GRIP_PROUD, yg, z0 - GRIP_R - 1, z0 + GRIP_H, GRIP_R, "y")
    grip = grip.common(box(xc - 9, xc + 9, yo - 9, yg, z0, z0 + 9))               # flat underside: round corners only at the top
    try:                                                    # soft edge on the face you touch
        grip = grip.makeChamfer(0.25, [e for e in grip.Edges if e.BoundBox.YMax < yo - GRIP_PROUD + 1e-6])
    except Exception as ex:
        print("grip chamfer failed", ex)
    # one fin, round at its end, as high as the grip. It goes straight up from the bed
    fin = box(xc - FIN_W / 2, xc + FIN_W / 2, yo - FIN_PROUD, yo - GRIP_PROUD + 0.3, z0, z0 + GRIP_H)
    fin = fin.makeFillet(0.6, [e for e in fin.Edges if e.BoundBox.ZLength > GRIP_H - 1e-6 and e.BoundBox.YMax < yo - FIN_PROUD + 1e-6])
    grip = grip.fuse(fin)
    neck = box(xc - NECK_U / 2, xc + NECK_U / 2, yg - 0.01, yf0 + 0.01, z0, z0 + NECK_H)
    flange = box(xc - FLANGE_U / 2, xc + FLANGE_U / 2, yf0, yf1, z0, SL_TOP)
    flange = flange.makeChamfer(0.3, [e for e in flange.Edges if e.BoundBox.ZMin > SL_TOP - 1e-6 and e.BoundBox.YMax < yf0 + 1e-6])   # lead-in for the cover
    hw = 0.75 + SLOT_PLAY + 1.2                             # fork: a 1.9 slot for the 1.5 knob, two prongs 1.2 wide
    ye = S1Y + 0.95
    arm = box(xc - hw, xc + hw, yf1 - 0.01, ye, z0, SL_TOP)
    s = grip.fuse([neck, flange, arm]).removeSplitter()
    hs = 0.75 + SLOT_PLAY
    s = s.cut(box(xc - hs, xc + hs, S1Y - 1.25, ye + 1, z0 - 1, SL_TOP + 1))
    for sx in (-1, 1):                                      # 45 deg mouth, so the knob finds the slot
        s = s.cut(Part.Face(Part.makePolygon([V(xc + sx * (hs - 0.01), ye - 0.5, z0), V(xc + sx * (hs + 0.5), ye + 0.01, z0), V(xc + sx * (hs - 0.01), ye + 0.01, z0), V(xc + sx * (hs - 0.01), ye - 0.5, z0)])).extrude(V(0, 0, 9)))
    zt = z0 + GRIP_H                                        # 0.3 lead-in on the back top edge of the grip, for the web of the cover
    s = s.cut(Part.Face(Part.makePolygon([V(xc - 5, yg + 0.01, zt + 0.01), V(xc - 5, yg - 0.3, zt + 0.01), V(xc - 5, yg + 0.01, zt - 0.3), V(xc - 5, yg + 0.01, zt + 0.01)])).extrude(V(10, 0, 0)))
    return s.removeSplitter()


def build_pslider(pos=1):
    """The slider for the PiSugar power switch, in the case frame. pos is the end of the travel: 1 or -1. The same grip,
    fin, neck and flange as the TRS slider, lower, with a fork that reaches back to the knob at the board edge.
    It prints on its flat underside."""
    xc = S2X + pos * PSW_TRAVEL / 2
    yo, z0, zt = -HY, S2_Z0, ZS - SL_C
    yg = yo + REC_D - SL_CY                                  # back of the grip
    yf0 = -YI + SL_CY; yf1 = yf0 + 1.0                       # the flange behind the wall
    grip = rbox(xc - GRIP_U / 2, xc + GRIP_U / 2, yo - GRIP_PROUD, yg, z0, zt + GRIP_R + 1, GRIP_R, "y").common(box(-99, 99, -99, 99, z0, zt))   # round at the bottom only: the cover closes the top
    try:
        grip = grip.makeChamfer(0.25, [e for e in grip.Edges if e.BoundBox.YMax < yo - GRIP_PROUD + 1e-6])
    except Exception as ex:
        print("grip chamfer failed", ex)
    fin = box(xc - FIN_W / 2, xc + FIN_W / 2, yo - FIN_PROUD, yo - GRIP_PROUD + 0.3, z0, zt)
    fin = fin.makeFillet(0.6, [e for e in fin.Edges if e.BoundBox.ZLength > zt - z0 - 1e-6 and e.BoundBox.YMax < yo - FIN_PROUD + 1e-6])
    neck = box(xc - NECK_U / 2, xc + NECK_U / 2, yg - 0.01, yf0 + 0.01, z0 + 0.4, zt)
    flange = box(xc - FLANGE_U / 2, xc + FLANGE_U / 2, yf0, yf1, z0, S2_TOP)
    hs = PSW_SLOT / 2; hw = hs + 1.2                          # the fork: two prongs 1.2 wide round the knob. They stand on the bed: nothing hangs
    arm = box(xc - hw, xc + hw, yf1 - 0.01, S2_TIP, z0, S2_TOP)
    s = grip.fuse([fin, neck, flange, arm]).removeSplitter()
    s = s.cut(box(xc - hs, xc + hs, S2_SLOT_Y, S2_TIP + 1, z0 - 1, S2_TOP + 1))
    for sx in (-1, 1):                                       # 45 deg mouth, so the knob finds the slot as the board comes down
        s = s.cut(Part.Face(Part.makePolygon([V(xc + sx * (hs - 0.01), S2_TIP + 0.01, S2_TOP - 0.4), V(xc + sx * (hs + 0.4), S2_TIP + 0.01, S2_TOP + 0.01),
                                              V(xc + sx * (hs - 0.01), S2_TIP + 0.01, S2_TOP + 0.01), V(xc + sx * (hs - 0.01), S2_TIP + 0.01, S2_TOP - 0.4)])).extrude(V(0, S2_SLOT_Y - S2_TIP - 0.02, 0)))
    return s.removeSplitter()


def ps_board():
    """The maker's model of the PiSugar 2 Pro (now 2 Plus), parts side down, with the PCB as thick as PS_PCB."""
    m = Part.read(PS_STEP)
    bside = m.common(box(-99, 99, -99, 0.0, -99, 99))
    aside = m.common(box(-99, 99, 1.0, 99, -99, 99)); aside.translate(V(0, PS_PCB - 1.0, 0))
    pcb = rbox(-32.5, 32.5, 0.0, PS_PCB, -28.0, 28.0, 3.0, "y")
    for x, z in ((28.98, -24.53), (28.98, 24.51), (-29.03, -24.53), (-29.03, 24.51)):
        pcb = pcb.cut(Part.makeCylinder(1.0, PS_PCB + 2, V(x, -1, z), V(0, 1, 0)))
    s = bside.fuse([pcb, aside]).removeSplitter()
    s.transformShape(App.Matrix(-1, 0, 0, PS_CX, 0, 0, 1, PS_YF + 28.0, 0, 1, 0, PS_ZC, 0, 0, 0, 1))
    return s


def battery_stack():
    """The battery, the PiSugar, the battery plug and its wires, and the two floor screws."""
    S = []
    S.append(("battery", rbox(BX0, BX1, BY0, BY1, FLOOR, BT, 1.0), (0.18, 0.18, 0.20)))
    S.append(("pisugar", ps_board(), (0.12, 0.12, 0.14)))
    x0, x1, y0, y1 = PH_BOX
    zp = PS_ZC - PH_MATED
    S.append(("ps_plug", box(x0 + 0.3, x1 - 0.3, y0 + 1.0, y1 - 1.0, zp, PS_ZC - 6.22), (0.95, 0.95, 0.9)))     # JST PHR-2, 6.0 x 4.5 [D], under the header
    xm = 0.5 * (x0 + x1)
    w = box(xm - 1.0, xm + 1.0, y0 + 2.0, y0 + 4.2, FLOOR - 0.8, zp + 0.01).fuse(box(xm - 1.0, BAY[0], y0 + 2.0, y0 + 4.2, FLOOR - 0.8, FLOOR + 0.4))
    w = w.fuse(box(BAY[0] - 0.8, BAY[0], y0 + 2.0, y0 + 4.2, FLOOR - 0.8, FLOOR + 2.5))      # the two leads, side by side, into the pocket and up to the cell
    S.append(("ps_wires", w.removeSplitter(), (0.75, 0.15, 0.12)))
    for k, i in enumerate(PS_SCREWED):                      # ISO 7380 button head, 4.75 across and 1.3 high, on the nut
        x, y = PS_HOLES[i]
        zn = PS_ZC + PS_PCB + PS_NUT                       # the shank is drawn at the core of the thread, 1.98
        S.append(("ps_screw%d" % k, cylz(x, y, zn, zn + 1.3, 2.4).fuse(cylz(x, y, zn + 1.3 - PS_SCREW, zn, 0.99)), (0.72, 0.72, 0.70)))
    S.append(("gpio_wires", gpio_wires(), (0.85, 0.55, 0.10)))
    return S


PS_PADS_XY = ps_xy(14.0, 19.5)        # [E] the middle of the row of pads VOUT, SDA, SCL, GND, from the maker's photo, 3 mm either way
PINS_X, PINS_Y = (bx(78.75), bx(81.29)), (by(76.35), by(73.81), by(71.27))   # [K] shield X1 pads 2, 4, 6 (outer row) and 1, 3, 5: the Pi's GPIO header


def gpio_wires():
    """The four wires from the pads of the PiSugar to the tails of the Pi's GPIO header, as one bundle: 3.4 x 3.2 under the
    back edge of the board, 1.7 x 6.8 in the lane beside the Pi, flat under the Pi. For the pictures and the fit checks."""
    px, py = PS_PADS_XY
    zc = FLOOR + BAT_MAX[2] + 0.1                             # 0.1 over the largest battery. Its top is 0.2 under the collar of the nut at the back right
    if WIRES_FRONT:                                           # the 785060 bay: no lane. Over the right end of the battery, down in front of it, round the floor boss
        xr0, xr1 = PI_X0 - 4.5, PI_X0 - 0.3                   # x 6.0..10.2, right of the PiSugar board (it ends at 5.5)
        w = box(px - 1.7, xr1, 11.6, 14.4, zc, zc + 3.2)                                # from the pads to the strip under the header holes, along it
        w = w.fuse(box(xr0, xr1, -38.6, 14.4, zc, zc + 3.2))                            # over the right end of the battery, to the front
        w = w.fuse(box(xr0, xr1, -38.6, -36.6, FLOOR, zc + 3.2))                        # down in front of the front rib, 0.3 from the edge of the Pi
        w = w.fuse(box(xr1 - 0.6, PI_X0 + 1.3, -36.8, PINS_Y[0] - 0.9, FLOOR, FLOOR + 1.8))   # past the end of the rib and the floor boss of the Pi
        w = w.fuse(box(xr1, PINS_X[1] + 0.9, PINS_Y[0] - 0.9, PINS_Y[2] + 0.9, FLOOR, FLOOR + 1.8))   # flat under the Pi to pins 2 to 6
        return w.removeSplitter()
    xl0, xl1 = BAY[1] + 0.1, BAY[1] + 1.8                     # the lane
    w = box(px - 1.7, px + 1.7, py - 1.7, 14.4, zc, zc + 3.2)                       # from the pads to the strip under the header holes
    w = w.fuse(box(px - 1.7, xl1, 11.6, 14.4, zc, zc + 3.2))                        # along that strip to the lane
    w = w.fuse(box(xl0, xl1, PINS_Y[0] + 0.6, 14.4, Z_PI + 0.1, Z_PI + 6.9))        # down the lane, over the two stops
    w = w.fuse(box(xl0, xl1, PINS_Y[0] + 0.6, PINS_Y[2] - 0.6, FLOOR, Z_PI + 6.9))  # down to the floor at the front
    w = w.fuse(box(xl0, PINS_X[1] + 0.9, PINS_Y[0] - 0.9, PINS_Y[2] + 0.9, FLOOR, FLOOR + 1.8))   # flat under the Pi to pins 2 to 6
    return w.removeSplitter()


def glass_outline():
    """Half sizes and corner radius of the acrylic window: the pocket less the gap for the laser."""
    wx0, wx1, wy0, wy1 = WINDOW
    return (wx1 - wx0) / 2 + GLASS_LEDGE - GLASS_GAP, (wy1 - wy0) / 2 + GLASS_LEDGE - GLASS_GAP, GLASS_R - GLASS_GAP


def build_glass():
    wx0, wx1, wy0, wy1 = WINDOW
    a, b, r = glass_outline(); cx, cy = (wx0 + wx1) / 2, (wy0 + wy1) / 2
    zt = H - GLASS_LIP - 0.05                                # 0.05 of glue
    return rbox(cx - a, cx + a, cy - b, cy + b, zt - GLASS_T, zt, r)


def write_glass(folder):
    """The outline for the laser, in mm, centred on the origin: DXF (R12, lines and arcs) and SVG."""
    a, b, r = glass_outline()
    e = ["0", "SECTION", "2", "HEADER", "9", "$INSUNITS", "70", "4", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]
    def line(x0, y0, x1, y1): e.extend(["0", "LINE", "8", "cut", "10", "%.4f" % x0, "20", "%.4f" % y0, "11", "%.4f" % x1, "21", "%.4f" % y1])
    def arc(x, y, a0, a1): e.extend(["0", "ARC", "8", "cut", "10", "%.4f" % x, "20", "%.4f" % y, "40", "%.4f" % r, "50", "%.1f" % a0, "51", "%.1f" % a1])
    line(-a + r, -b, a - r, -b); line(a, -b + r, a, b - r); line(a - r, b, -a + r, b); line(-a, b - r, -a, -b + r)
    arc(a - r, -b + r, 270, 360); arc(a - r, b - r, 0, 90); arc(-a + r, b - r, 90, 180); arc(-a + r, -b + r, 180, 270)
    e.extend(["0", "ENDSEC", "0", "EOF"])
    open(os.path.join(folder, "display-window_acrylic-%gmm.dxf" % GLASS_T), "w").write("\n".join(e) + "\n")
    w, h = 2 * a, 2 * b
    # one closed path, not a rect with rx: some laser programs drop the round corners of a rect.
    # The stroke is 0.1 mm so the outline shows in a viewer. The laser cuts on the centre of the line.
    d = ("M %.3f %.3f H %.3f A %.3f %.3f 0 0 1 %.3f %.3f V %.3f A %.3f %.3f 0 0 1 %.3f %.3f "
         "H %.3f A %.3f %.3f 0 0 1 %.3f %.3f V %.3f A %.3f %.3f 0 0 1 %.3f %.3f Z"
         % (-a + r, -b, a - r, r, r, a, -b + r, b - r, r, r, a - r, b,
            -a + r, r, r, -a, b - r, -b + r, r, r, -a + r, -b))
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="%.2fmm" height="%.2fmm" viewBox="%.3f %.3f %.3f %.3f">\n'
           '<path d="%s" fill="none" stroke="#ff0000" stroke-width="0.1"/>\n</svg>\n'
           % (w + 2, h + 2, -a - 1, -b - 1, w + 2, h + 2, d))
    open(os.path.join(folder, "display-window_acrylic-%gmm.svg" % GLASS_T), "w").write(svg)
    return [round(w, 2), round(h, 2), round(r, 2)]


# ---------------------------------------------------------------- the board stack, for the checks and the pictures
def place(shape, x, y, z):
    """Jack models: nose axis along model Z or X, pins along model -Y. Put the pins up and the nose out."""
    m = App.Matrix(1, 0, 0, x, 0, 0, 1, y, 0, -1, 0, z, 0, 0, 0, 1)
    s = shape.copy(); s.transformShape(m); return s


def shield_pcb():
    k = lambda x, y: V(bx(x), by(y), ZSB)
    def arc(a, c, b):
        a, c, b = V(a[0], a[1], 0), V(c[0], c[1], 0), V(b[0], b[1], 0)
        o = a + b - c; r = (a - o).Length; d = c - o; d.normalize(); m = o + d * r
        return Part.Arc(k(a.x, a.y), k(m.x, m.y), k(b.x, b.y)).toShape()
    def line(a, b): return Part.makeLine(k(*a), k(*b))
    P = [(2.502, 0.015), (75.148, 0.006), (77.654, 2.525), (77.668, 19.077), (78.177, 19.585), (129.799, 19.557),
         (132.486, 22.251), (132.467, 82.26), (129.967, 84.76), (2.5, 84.76), (0.0, 82.257), (0.001, 2.518)]
    C = [None, (77.654, 0.006), None, (77.668, 19.585), None, (132.486, 19.557), None, (132.467, 84.76), None, (0.0, 84.76), None, (0.001, 0.015)]
    es = []
    for i in range(12):
        a, b = P[i], P[(i + 1) % 12]
        es.append(line(a, b) if C[i] is None else arc(a, C[i], b))
    s = Part.Face(Part.Wire(es)).extrude(V(0, 0, SH_T))
    holes = [(HOLE_A, 1.6), (HOLE_B, 1.6), (HOLE_D, 1.6), (HOLE_C, 1.5)] + [(h, 1.5) for h in PI_HOLES]
    for (x, y), r in holes:
        s = s.cut(cylz(x, y, ZSB - 1, ZST + 1, r))
    return s.cut(rbox(bx(28.567), bx(54.775), by(69.47), by(65.411), ZSB - 1, ZST + 1, 1.0))


def build_stack(real=True):
    """real: the makers' jack models, for the pictures. Not real: plain solids with the same outer sizes, for the checks."""
    S = []; add = lambda n, s, c: S.append((n, s, c))
    GRN, BLK, MET, GLD, BLU = (0.10, 0.45, 0.22), (0.16, 0.16, 0.18), (0.72, 0.72, 0.70), (0.80, 0.65, 0.25), (0.25, 0.40, 0.75)
    zt = Z_PI + PI_T
    add("pi_pcb", rbox(PI_X0, PI_X1, PI_Y0, PI_Y1, Z_PI, zt, 3.0), GRN)
    add("pi_usbc", box(59.2, 67.6, -32.3 - 4.5, -32.3 + 4.5, zt, zt + 3.3), MET)                 # [D] 8.94 x 3.26, about 1.0 past the edge [N]
    add("pi_hdmi0", box(59.0, 67.6, -17.5 - 3.3, -17.5 + 3.3, zt, zt + 3.1), MET)
    add("pi_hdmi1", box(59.0, 67.6, -4.0 - 3.3, -4.0 + 3.3, zt, zt + 3.1), MET)
    add("pi_audio", box(54.5, 66.5, 7.35, 13.65, zt, zt + 6.0).fuse(cylx(10.5, zt + 3.0, 60.0, 68.5, 3.0)), BLK)   # [N] 2.0 past the edge
    add("pi_csi", box(43.85, 66.15, 1.9, 5.15, zt, zt + 5.5), BLK)
    add("pi_dsi", box(27.35, 49.65, -41.65, -38.4, zt, zt + 5.5), BLK)
    add("pi_eth", box(12.65, 28.85, 22.14, 43.5, zt, zt + 13.5), MET)                            # [N]
    add("pi_usb1", box(32.0, 47.0, 26.1, 44.3, zt, zt + 16.0), MET)
    add("pi_usb2", box(50.0, 65.0, 26.1, 44.3, zt, zt + 16.0), MET)
    add("pi_pins_under", box(12.65, 65.0, 22.14, 41.4, 2.45 + LF, Z_PI), MET)
    add("pi_sd", box(32.5, 44.45, -46.0, -30.85, 2.9 + LF, Z_PI), BLK)                                # the card ends about flush with the wall
    add("header", box(11.4, 16.6, -34.3, 16.6, zt, ZSB), BLK)
    for i, (x, y) in enumerate(PI_HOLES):
        add("standoff%d" % i, cylz(x, y, zt, ZSB, 2.9), GLD)
    for i, (x, y) in enumerate(PI_HOLES):
        add("screw_under%d" % i, cylz(x, y, SCREW_HEAD_Z - 2.5, SCREW_HEAD_Z, 2.25), MET)        # the four floor screws, socket heads
    add("screw_top0", cylz(PI_HOLES[0][0], PI_HOLES[0][1], ZST, ZST + 2.0, 2.6), MET)
    add("shield_pcb", shield_pcb(), BLK)
    if real:
        jack = Part.read(os.path.join(REF, "nrj6hf.stp"))
        midi = Part.read(os.path.join(REF, "PJ-320B.step"))
    for i, x in enumerate(JACK_X):
        if real: add("jack%d" % i, place(jack, x, JACK_Y0, JACK_Z), BLK)
        else:    # [N] body 15.75 x 12.7 x 25.3, nose 7.9 long. The nose is drawn at the crest of its thread, 10.9 across, and 8.9 at the tip.
            add("jack%d" % i, box(x - 6.43, x + 9.32, JACK_Y0 - 24.3, JACK_Y0 + 1.0, ZSB - 12.7, ZSB).fuse(cyly(x, JACK_Z, JACK_Y0 + 0.9, JACK_Y0 + 8.2, NOSE_R)).fuse(cyly(x, JACK_Z, JACK_Y0 + 8.1, JACK_Y0 + 8.9, 4.45)), BLK)
    for i, y in enumerate(MIDI_Y):
        if real: add("midi%d" % i, place(midi, 61.23, y, ZSB), BLK)
        else:    # [N] body 11.3 x 6 x 5, nose 2.7 long and 5.0 across
            add("midi%d" % i, box(55.03, 66.33, y - 3.0, y + 3.0, ZSB - 5.0, ZSB).fuse(cylx(y, MIDI_Z, 66.2, 69.03, 2.5)), BLK)
    add("fpc", box(-38.46, -11.46, -39.86, -32.46, ZSB - 3.1, ZSB), BLK)
    add("s1", box(S1X - 3.6, S1X + 3.6, S1Y - 1.75, S1Y + 1.75, ZSB - 1.5, ZSB), BLK)       # [D] EG1390B
    add("s1_knob", box(S1X + S1_TRAVEL / 2 - 0.75, S1X + S1_TRAVEL / 2 + 0.75, S1Y - 0.5, S1Y + 0.5, ZSB - 3.5, ZSB - 1.5), (0.9, 0.9, 0.86))
    for i, (x0, x1, y0, y1) in enumerate([(-43.32, -29.32, 6.88, 21.18), (25.72, 40.04, -22.18, -8.16), (49.83, 64.16, -22.18, -8.16)]):
        add("enc%d" % i, box(x0, x1, y0, y1, ZST, ZST + 6.5).fuse(cylz(ENCS[i][0], ENCS[i][1], ZST + 6.4, ZST + 21.6, 3.0)), MET)
    for i, (x, y) in enumerate(SW):
        z = ZST + SPACER
        add("sw%d" % i, box(x - 7.5, x + 7.5, y - 7.5, y + 7.5, z, z + 5.0), BLK)
        if KEYS == "round":
            xr, yr = SW_ROUND[i]
            add("cap%d" % i, cylz(xr, yr, z + 5.0, z + 11.0, 6.0), (0.9, 0.9, 0.86))
        else:
            add("cap%d" % i, rbox(x - 8.75, x + 8.75, y - 8.25, y + 8.25, z + 5.6, z + 9.3, 2.0), (0.9, 0.9, 0.86))   # [E] MBK style cap
    if ACRYLIC:
        pn = rbox(-HX, HX, -HY, HY, ZLU, TOP, 5.0)
        for x, y in ENCS: pn = pn.cut(cylz(x, y, ZLU - 1, TOP + 1, 4.0))
        for x, y in SW: pn = pn.cut(rbox(x - 9.5, x + 9.5, y - 9.5, y + 9.5, ZLU - 1, TOP + 1, 0.5))
        for x, y in (HOLE_A, HOLE_B, PI_HOLES[1], PI_HOLES[3]): pn = pn.cut(cylz(x, y, ZLU - 1, TOP + 1, 1.5))
        add("acrylic_panel", pn, (0.75, 0.85, 0.9))
    oled = Part.read(os.path.join(REF, "oled_placeholder.brep"))
    oled.translate(V(DISP_DX, DISP_DY, LF))                  # the placeholder is drawn at the levels of the 27.0 case
    add("oled", oled, BLU)
    if CORNER and not ACRYLIC: add("screw_corner", cylz(HOLE_B[0], HOLE_B[1], H - (CSK_TOP - CSK_R) - LID_SCREW, ZLU - 0.01, 1.25), MET)
    if not FR_SCREW and not ACRYLIC: add("screw_top3", cylz(PI_HOLES[3][0], PI_HOLES[3][1], ZST, ZST + 2.0, 2.6), MET)   # no lid screw here: a short screw holds the shield on its standoff
    add("screw_top2", cylz(PI_HOLES[2][0], PI_HOLES[2][1], ZST, ZST + 2.0, 2.6), MET)             # under the display board, in the 3 mm gap
    if NUTS:
        rc = NUT_AF / math.sqrt(3)
        for i, x in enumerate(JACK_X):                      # the nuts, flats upright, on the seat
            hx = Part.Face(Part.makePolygon([V(x + rc * math.sin(math.radians(60 * k)), HY - NUT_SEAT, JACK_Z + rc * math.cos(math.radians(60 * k))) for k in range(7)])).extrude(V(0, NUT_T, 0))
            add("nut%d" % i, hx.cut(cyly(x, JACK_Z, HY - 2, HY + 9, NOSE_R)), BLK)
    if BATTERY: S += battery_stack()
    return S


def build_rest():
    """The display rest: a printed frame between the shield and the display board. Two tray pins hold it
    from below, and its two pegs go into the holes of the display. It prints flat, pegs up."""
    z0, z1 = ZST, DISP_Z0
    r = box(DISP_X0, DISP_X0 + 4.2, DISP_Y0, DISP_Y1, z0, z1)                     # left bar
    r = r.fuse(box(DISP_X0, 10.5, DISP_Y1 - 3.6, DISP_Y1, z0, z1))                # back bar. It ends before the solder joints of the Pi header
    r = r.fuse(box(DISP_X0, 10.5, DISP_Y0, DISP_Y0 + 3.6, z0, z1)).removeSplitter()   # front bar
    try:
        r = r.makeFillet(1.0, [e for e in r.Edges if e.BoundBox.ZLength > z1 - z0 - 1e-6])
    except Exception as ex:
        print("rest fillet failed", ex)
    for i, (x, y) in enumerate(DISP_HOLES[:2]):
        if (ACRYLIC or CORNER) and i == 0:                  # the corner screw passes here
            r = r.cut(cylz(x, y, z0 - 1, z1 + 1, 1.5)); continue
        r = r.fuse(cylz(x, y, z1 - 0.1, z1 + 0.5, 1.15)).fuse(Part.makeCone(1.15, 0.85, 0.3, V(x, y, z1 + 0.5), V(0, 0, 1)))   # peg 2.3 in the 2.5 hole
    for i, (x, y) in enumerate((HOLE_B, HOLE_D)):
        if (ACRYLIC or CORNER) and i == 0: continue
        r = r.cut(cylz(x, y, z0 - 1, PIN_TOP + 0.2, 1.4 + 0.1))                   # blind hole for the tray pin
    return r.removeSplitter()


# ---------------------------------------------------------------- build, check, export
OUTDIR = os.path.join(HERE, OUT)
os.makedirs(OUTDIR, exist_ok=True)
tray, cover, travel = build_tray(), build_cover(), build_travel()
travel_fit = build_travel(False)          # its grip ribs only touch the case: the fit checks use this one
cover_fit = build_cover(True, False)      # without the crush ridges: the fit checks use this one
rest = build_rest() if DISPLAY else None
slider = build_slider(1) if SLIDER else None
pslider = build_pslider(1) if BATTERY else None
glass = build_glass() if GLASS and not ACRYLIC else None
stack = build_stack(False)        # plain solids: every check below uses these
stack_view = build_stack(True)    # with the makers' jack models: the pictures and the FreeCAD file use these
rep = {"keys": KEYS, "lid": LIDKIND, "outer": [2 * HX, 2 * HY, TOP],
       "levels": {"floor_top": FLOOR, "pi_underside": Z_PI, "split": ZS, "lip_top_and_right_split": ZLIP,
                  "shield_underside": round(ZSB, 2), "shield_top": round(ZST, 2), "lid_underside": round(ZLU, 2), "top": H},
       "tray": {"valid": tray.isValid(), "solids": len(tray.Solids), "volume_cm3": round(tray.Volume / 1000, 2), "height": round(tray.BoundBox.ZMax, 2)},
       "cover": {"valid": cover.isValid(), "solids": len(cover.Solids), "volume_cm3": round(cover.Volume / 1000, 2), "height": round(cover.BoundBox.ZLength, 2)},
       "travel_lid": {"valid": travel.isValid(), "solids": len(travel.Solids), "volume_cm3": round(travel.Volume / 1000, 2)}}
if slider:
    bb = slider.BoundBox
    rep["slider"] = {"valid": slider.isValid(), "solids": len(slider.Solids), "volume_cm3": round(slider.Volume / 1000, 3),
                     "size": [round(bb.XLength, 2), round(bb.YLength, 2), round(bb.ZLength, 2)], "travel": S1_TRAVEL,
                     "gap_each_side": {"along_the_track": SL_C, "above_and_below": SL_C, "web_to_grip_and_flange": SL_CY}}
if glass:
    rep["acrylic_window"] = {"thickness": GLASS_T, "pocket": [round(WINDOW[1] - WINDOW[0] + 2 * GLASS_LEDGE, 2), round(WINDOW[3] - WINDOW[2] + 2 * GLASS_LEDGE, 2), GLASS_R],
                             "glue_ledge": GLASS_LEDGE, "lip": GLASS_LIP, "gap_each_side": GLASS_GAP, "below_lid_face": round(GLASS_LIP + 0.05, 2)}
if rest:
    bb = rest.BoundBox
    rep["display_rest"] = {"valid": rest.isValid(), "solids": len(rest.Solids), "volume_cm3": round(rest.Volume / 1000, 2), "size": [round(bb.XLength, 2), round(bb.YLength, 2), round(bb.ZLength, 2)], "thickness": DISP_GAP}
rep["cuts_that_removed_nothing"] = NOOPS
n_lid = 4 if ACRYLIC else len(lid_screws())
rep["screws"] = ([{"place": "lid", "count": n_lid, "screw": "M2.5 x 16", "head": "pan or socket head, on the acrylic panel" if ACRYLIC else "countersunk 90 deg (ISO 14581 or ISO 7046), 0.1 below the lid face",
                   "hole": 2 * R_CLR, "thread": "%d cut their thread in holes in the tray columns, %d go into the Pi standoffs" % (n_lid - (2 if FR_SCREW or ACRYLIC else 1), 2 if FR_SCREW or ACRYLIC else 1),
                   "tip_z": round((TOP if ACRYLIC else H - (CSK_TOP - CSK_R)) - LID_SCREW, 2)},
                  {"place": "floor", "count": 4, "screw": "M2.5 x 6", "head": "socket head cap, 4.5 x 2.5, %.1f inside the floor" % round(SCREW_HEAD_Z - 2.5, 2), "hole": 2 * R_CLR,
                   "pocket": [2 * (CAP_R + 0.15), SCREW_HEAD_Z], "thread": "Pi standoffs, %.1f mm deep" % (SCREW_HEAD_Z + FLOOR_SCREW - Z_PI - PI_T), "tip_z": SCREW_HEAD_Z + FLOOR_SCREW},
                  {"place": "shield, beside the 40 pin header" + ("" if FR_SCREW or ACRYLIC else ", and front right"), "count": 2 if FR_SCREW or ACRYLIC else 3, "screw": "M2.5 x 6", "head": "pan or socket head, under the lid", "thread": "Pi standoffs"}])


def hit(a, b, dz=0.0):
    if dz:
        b = b.copy(); b.translate(V(0, 0, dz))
    try:
        return round(a.common(b).Volume, 3)
    except Exception as ex:
        return "error %s" % ex


def hits(shell, dz=0.0, skip=()):
    """Volume shared by a case part and each part of the stack. Only parts that touch are listed."""
    o = {}
    for n, s, c in stack:
        if n in skip: continue
        b = s
        if dz:
            b = s.copy(); b.translate(V(0, 0, dz))
        if not shell.BoundBox.intersect(b.BoundBox): continue
        v = hit(shell, b)
        if v: o[n] = v
    return o


def gap_to(a, names):
    return round(min(a.distToShape(s)[0] for n, s, c in stack if n in names), 3)


LATER = tuple("screw_under%d" % i for i in range(4)) + tuple("nut%d" % i for i in range(4)) + ("screw_corner",)   # these go on after the stack is in and the cover is on


def battery_checks():
    """The battery variant: battery, PiSugar, plug and power slider against everything, the USB-C plug in its window."""
    def dist(a, b): return round(a.distToShape(b)[0], 3)
    def slab(sh, z0, z1, x0=-99, x1=99, y0=-99, y1=99): return sh.common(box(x0, x1, y0, y1, z0, z1))
    part = {n: s for n, s, c in stack}
    bat, ps, plug, wires, gw = part["battery"], part["pisugar"], part["ps_plug"], part["ps_wires"], part["gpio_wires"]
    cx_, cy_ = (BAY[0] + BAY[1]) / 2, (BAY[2] + BAY[3]) / 2
    big = rbox(cx_ - BAT_MAX[0] / 2, cx_ + BAT_MAX[0] / 2, cy_ - BAT_MAX[1] / 2, cy_ + BAT_MAX[1] / 2, FLOOR, FLOOR + BAT_MAX[2], 1.0)   # the largest battery the bay takes
    b = {"sizes": {"battery": [BATT_L, BATT_W, BATT_T], "battery_box": [round(v, 2) for v in (BX0, BX1, BY0, BY1, FLOOR, BT)],
                   "pisugar_parts_face_z": round(PS_ZC, 2), "pisugar_pcb": PS_PCB, "post_top_z": round(PS_POST_TOP, 2), "parts_height_allowed": PS_COMP}}
    # the battery: on the floor, and at least 0.5 from everything else
    above = tray.cut(box(-99, 99, -99, 99, -5, FLOOR + 0.001))       # the tray less its floor
    o = {"tray": hit(bat, tray), "cover": hit(bat, cover), "power_slider_+1": hit(bat, build_pslider(1)), "power_slider_-1": hit(bat, build_pslider(-1))}
    if slider: o["trs_slider"] = hit(bat, slider)
    for n, s, c in stack:
        if n != "battery" and bat.BoundBox.intersect(s.BoundBox): o[n] = hit(bat, s)
    b["battery_overlap_mm3"] = {k: v for k, v in o.items() if v}
    g = {"tray_besides_the_floor": dist(bat, above), "cover": dist(bat, cover), "pisugar": dist(bat, ps), "plug": dist(bat, plug), "wires": dist(bat, wires),
         "power_slider": min(dist(bat, build_pslider(1)), dist(bat, build_pslider(-1))),
         "rest_of_the_stack": round(min(bat.distToShape(s)[0] for n, s, c in stack if n not in ("battery", "pisugar", "ps_plug", "ps_wires")), 3),
         "jack_bodies": round(min(bat.distToShape(part["jack%d" % i])[0] for i in range(4)), 3),
         "parts_allowed_PS_COMP_above": round(PS_ZC - PS_COMP - BT, 2)}
    b["battery_gaps_mm"] = g
    b["battery_on_the_floor_gap"] = dist(bat, slab(tray, 0, FLOOR + 0.01, BX0, BX1, BY0, BY1))
    b["under_the_battery_but_floor_mm3"] = hit(tray, box(BX0, BX1, BY0, BY1, FLOOR + 0.001, BT))
    # the largest battery: no overlap on its way down from above the board level, and its gaps when it lies on the floor
    o = {"tray": hit(big, tray), "pisugar": hit(big, ps), "plug": hit(big, plug), "leads": hit(big, wires), "gpio_wires": hit(big, gw),
         "rest_of_the_stack": round(sum(hit(big, s) for n, s, c in stack if n not in ("battery", "pisugar", "ps_plug", "ps_wires", "gpio_wires") and big.BoundBox.intersect(s.BoundBox)), 3)}
    way = {dz: hit(big, tray, -dz) for dz in (0.5, 1.0, 2.0, 3.0, 4.0, 6.0, 9.0, 12.0) + ((15.0, 18.0) if LF else ())}        # the tray moved down is the battery moved up
    b["largest_battery"] = {"size": list(BAT_MAX), "bay": [round(BAY[1] - BAY[0], 2), round(BAY[3] - BAY[2], 2)], "overlap_mm3": {k: v for k, v in o.items() if v},
                            "going_in_from_above_mm3": {k: v for k, v in way.items() if v},
                            "gaps_mm": {"tray_besides_the_floor": dist(big, above), "pisugar_model": dist(big, ps), "parts_allowed_PS_COMP_above": round(PS_ZC - PS_COMP - FLOOR - BAT_MAX[2], 2),
                                        "plug": dist(big, plug), "gpio_wires": dist(big, gw), "jack_bodies": round(min(big.distToShape(part["jack%d" % i])[0] for i in range(4)), 3),
                                        "pi_board": dist(big, part["pi_pcb"]), "rest_of_the_stack": round(min(big.distToShape(s)[0] for n, s, c in stack if n not in ("battery", "pisugar", "ps_plug", "ps_wires", "gpio_wires")), 3)}}
    # the four wires to the Pi, as a bundle
    o = {"tray": hit(gw, tray), "cover": hit(gw, cover), "power_slider": hit(gw, build_pslider(1)) + hit(gw, build_pslider(-1))}
    for n, s, c in stack:
        if n != "gpio_wires" and gw.BoundBox.intersect(s.BoundBox): o[n] = hit(gw, s)
    b["gpio_wires"] = {"overlap_mm3": {k: v for k, v in o.items() if v}, "to_pisugar": dist(gw, ps), "to_pi_board": dist(gw, part["pi_pcb"]), "to_jack_bodies": round(min(gw.distToShape(part["jack%d" % i])[0] for i in range(4)), 3),
                       "room_under_the_pi": round(Z_PI - FLOOR, 2), "length_mm": round(abs(PS_PADS_XY[0] - BAY[1]) + abs(14.4 - PS_PADS_XY[1]) + abs(12.7 - PINS_Y[1]) + (PINS_X[1] - BAY[1]) + (PS_ZC - FLOOR), 0)}
    if WIRES_FRONT:                                         # pads to the strip, along it, over the battery to the front, down, round the boss, to pin 4
        zc = FLOOR + BAT_MAX[2] + 0.1
        b["gpio_wires"]["route"] = "front"
        b["gpio_wires"]["length_mm"] = round(abs(13.0 - PS_PADS_XY[1]) + (PI_X0 - 2.3 - PS_PADS_XY[0]) + (13.0 + 37.6) + (zc + 1.6 - FLOOR - 0.9) + (PINS_X[1] - PI_X0 + 2.3) + abs(PINS_Y[1] + 37.6), 0)
    # the activate button: the bore meets the plunger, the tube clears the board and the slider
    act = cylz(PS_ACT[0], PS_ACT[1], -1, PS_ZC - 1.6, 0.5)                      # a 1.0 mm pin up to the plunger
    tube = tray.common(box(PS_ACT[0] - 2.5, PS_ACT[0] + 2.5, PS_ACT[1] - 2.5, PS_ACT[1] + 2.5, FLOOR + 0.5, PS_ZC))
    plun = ps.common(box(PS_ACT[0] - 1.2, PS_ACT[0] + 1.2, PS_ACT[1] - 1.2, PS_ACT[1] + 1.2, PS_ZC - 1.7, PS_ZC - 1.05))
    b["activate"] = {"pin_overlap_with_tray_mm3": hit(act, tray), "pin_to_plunger": dist(act, ps), "plunger_x": [round(plun.BoundBox.XMin, 2), round(plun.BoundBox.XMax, 2)], "plunger_y": [round(plun.BoundBox.YMin, 2), round(plun.BoundBox.YMax, 2)],
                     "bore_x_y_r": [round(PS_ACT[0], 2), round(PS_ACT[1], 2), ACT_R], "tube_to_pisugar": dist(tube, ps), "tube_to_power_slider": min(dist(tube, build_pslider(1)), dist(tube, build_pslider(-1))),
                     "tube_to_battery_bay_y": round(BAY[2] - 1.2 - (PS_ACT[1] + ACT_TUBE), 2)}
    # the PiSugar: on its four supports, clear of the case, the shield, the jacks and the Pi
    o = {"tray": hit(ps, tray), "cover": hit(ps, cover)}            # the power slider against the board: below, with the knob at each end
    for n, s, c in stack:
        if n not in ("pisugar", "ps_screw0", "ps_screw1") and ps.BoundBox.intersect(s.BoundBox): o[n] = hit(ps, s)
    b["pisugar_overlap_mm3"] = {k: v for k, v in o.items() if v}
    away = tray.cut(Part.makeCompound([cylz(x, y, PS_POST_TOP - 2.0, PS_ZC + 4, 3.0) for x, y in PS_HOLES]))   # the tray without the tops of the four supports it rests on
    b["pisugar_gaps_mm"] = {"tray_besides_its_supports": dist(ps, away), "cover": dist(ps, cover), "shield": dist(ps, part["shield_pcb"]), "display_connector": dist(ps, part["fpc"]),
                            "jack_bodies": round(min(ps.distToShape(part["jack%d" % i])[0] for i in range(4)), 3), "pi_header": dist(ps, part["header"]), "pi_board": dist(ps, part["pi_pcb"]),
                            "pcb_top_to_display_connector": round(ZSB - 3.1 - PS_ZC - PS_PCB, 2)}
    b["pisugar_on_its_supports_gap"] = dist(ps, tray)
    b["screws_from_above"] = {"head_to_shield": round(min(part["ps_screw%d" % k].distToShape(part["shield_pcb"])[0] for k in range(2)), 3),
                              "thread_in_post": round(PS_POST_TOP - (PS_ZC + PS_PCB + PS_NUT + 1.3 - PS_SCREW), 2), "thread_in_nut": PS_NUT,
                              "tip_above_the_bottom_of_its_hole": round((PS_ZC + PS_PCB + PS_NUT + 1.3 - PS_SCREW) - (PS_POST_TOP - 4.0), 2)}
    b["plug"] = {"overlap_with_tray_mm3": hit(plug, tray) + hit(wires, tray), "plug_bottom_z": round(PS_ZC - PH_MATED, 2), "plug_to_floor": dist(plug, tray),
                 "room_under_the_plug_for_the_bend": round(PS_ZC - PH_MATED - (FLOOR - 1.0), 2)}
    # the power slider
    sl = {}
    kbox = box(S2X - 1.0, S2X + 1.0, PS_YF - 0.1, PS_YF + PSW_KNOB[3] - 0.02, PSW_KNOB[1] - 0.05, PSW_KNOB[2] + 0.05)
    knob, ps_noknob = ps.common(kbox), ps.cut(kbox)            # the knob, in front of the switch body, and the board without it
    for pos in (1, -1):
        q = build_pslider(pos)
        kq = knob.copy(); kq.translate(V(S2X + pos * PSW_TRAVEL / 2 - knob.BoundBox.Center.x, 0, 0))    # the model has the knob near the middle: move it to the end the slider pushes it to
        psk = Part.makeCompound([ps_noknob, kq])
        o = {"tray": hit(q, tray), "cover": hit(q, cover), "knob": hit(q, kq), "pisugar_besides_its_knob": hit(q, ps_noknob)}
        for n, s, c in stack:
            if q.BoundBox.intersect(s.BoundBox) and n != "pisugar": o[n] = hit(q, s)
        sl["closed_at_%+d_mm3" % pos] = {k: v for k, v in o.items() if v}
        sl["knob_in_slot_each_side_at_%+d" % pos] = dist(q, kq)
        way = {}                                            # the board comes down onto the slider: the knob goes into the fork
        for dz in (0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0, 8.0):
            v = hit(q, psk, dz)
            if v: way[dz] = v
        sl["board_coming_down_at_%+d_mm3" % pos] = way
    q = build_pslider(1)
    def moved(dx, dy, dz):
        qq = q.copy(); qq.translate(V(dx, dy, dz)); return round(hit(qq, tray) + hit(qq, cover), 3)
    sl["held_mm3"] = {"pulled_out_0.4": moved(0, -0.4, 0), "pushed_in_0.4": moved(0, 0.4, 0), "lifted_0.4": moved(0, 0, 0.4), "pressed_down_0.4": moved(0, 0, -0.4), "past_the_end_of_the_recess_0.4": moved(S2_HALF - PSW_TRAVEL / 2 + 0.4, 0, 0)}
    sl["gaps_mm"] = {"to_cover": dist(q, cover), "to_tray": dist(q, tray), "to_switch_body": dist(q, ps.common(box(S2X - 4, S2X + 4, PS_YF + PSW_KNOB[3], PS_YF + 3.5, PS_ZC - 2, PS_ZC))),
                     "to_the_rest_of_the_board": dist(q, ps_noknob.cut(box(S2X - 4, S2X + 4, PS_YF + PSW_KNOB[3] - 0.02, PS_YF + 3.5, PS_ZC - 2, PS_ZC)))}
    sl["prongs_over_the_knob_mm"] = round(S2_TIP - PS_YF, 2)
    sl["travel"] = {"slider_recess": round(2 * S2_HALF, 2), "knob": PSW_TRAVEL, "slot": PSW_SLOT, "knob_width_model": PSW_KNOB[0]}
    # other knobs: wider, longer (past the board edge), with more travel. Each must enter the fork and be carried, with no overlap
    tol = {}
    for kw, past, trav in ((0.92, 0.0, 1.2), (0.92, 0.0, 2.0), (1.4, 0.0, 1.5), (1.4, 2.0, 2.0), (1.0, 1.0, 1.5)):
        for pos in (1, -1):
            kx = S2X + pos * trav / 2
            kn = box(kx - kw / 2, kx + kw / 2, PS_YF - past, PS_YF + PSW_KNOB[3], PSW_KNOB[1], PSW_KNOB[2])
            xs = kx - pos * (PSW_SLOT - kw) / 2                                  # the slider pushed the knob there: the prong behind the knob touches it
            q = build_pslider(1); q.translate(V(xs - (S2X + PSW_TRAVEL / 2), 0, 0))
            tol["knob_%.2f_wide_%.1f_past_the_edge_travel_%.1f_at_%+d" % (kw, past, trav, pos)] = {
                "overlap_mm3": round(hit(q, kn) + hit(q, tray) + hit(q, cover) + hit(q, ps_noknob), 3), "prong_on_knob_mm": round(min(S2_TIP, PS_YF + PSW_KNOB[3]) - (PS_YF - past), 2),
                "slider_from_centre": round(abs(xs - S2X), 2), "recess_allows": S2_HALF}
    sl["other_knobs"] = tol
    b["power_slider"] = sl
    # the USB-C plug: the largest plug the Pi's window takes, in the new window
    plugs = {}
    w, hh = 12.35, 6.5
    for r in (1.5, 2.0, 2.5, 3.0, 3.2):
        pi_plug = rbox(67.6, HX + 15, USBC[0] - w / 2, USBC[0] + w / 2, (USBC[2] + USBC[3]) / 2 - hh / 2, (USBC[2] + USBC[3]) / 2 + hh / 2, r, "x")
        plugs[r] = round(hit(pi_plug, tray) + hit(pi_plug, cover), 3)
    r = min([k for k, v in plugs.items() if v == 0] or [3.2])
    pl = rbox(PS_USBC_X - w / 2, PS_USBC_X + w / 2, -HY - 15, PS_YF - 1.0, PS_USBC_Z - hh / 2, PS_USBC_Z + hh / 2, r, "y")
    b["usb_c_plug"] = {"plug": [w, hh], "corner_radius_the_pi_window_needs": r, "pi_window_overlap_by_corner_radius_mm3": plugs,
                       "overlap_in_the_new_window_mm3": round(hit(pl, tray) + hit(pl, cover), 3), "gap_in_the_new_window_mm": min(dist(pl, tray), dist(pl, cover)),
                       "plug_to_the_rest_mm": round(min(pl.distToShape(s)[0] for n, s, c in stack if n != "pisugar"), 3),
                       "receptacle_face_behind_the_outer_face_mm": round(PS_YF - 1.0 + HY, 2)}
    # the openings on the front wall: the web left between them at the outer face
    xs = sorted([(PS_USBC_X - USBC[1] / 2 - EDGE, PS_USBC_X + USBC[1] / 2 + EDGE, "USB-C")] + [(x - LED_R - 0.3, x + LED_R + 0.3, "LED") for x in PS_LED_HOLES]
                + [(PS_BTN_X - LED_R - 0.3, PS_BTN_X + LED_R + 0.3, "tap")] + [(S2X - GRIP_U / 2 - S2_HALF - EDGE, S2X + GRIP_U / 2 + S2_HALF + EDGE, "slider")])
    b["front_wall_webs_mm"] = {"%s-%s" % (xs[i][2], xs[i + 1][2]): round(xs[i + 1][0] - xs[i][1], 2) for i in range(len(xs) - 1)}
    b["hole_to_led_x_mm"] = [round(h - l, 2) for h, l in zip(PS_LED_HOLES, PS_LEDS)]
    return b


if CHECK:
    chk = {}
    chk["tray_cover_overlap_mm3"] = hit(tray, cover)
    chk["travel_lid_overlap_mm3"] = round(hit(travel_fit, tray) + hit(travel_fit, cover) + sum(hit(travel_fit, s) for n, s, c in stack if travel_fit.BoundBox.intersect(s.BoundBox))
                                          + (hit(travel_fit, slider) if slider else 0) + (hit(travel_fit, glass) if glass else 0), 3)
    top = [s for n, s, c in stack if n == "acrylic_panel"] or [cover]
    chk["travel_lid"] = {"pushed_down_0.3_hits_the_lid_face_mm3": hit(top[0], travel_fit, -0.3), "grip_ribs_in_the_case_walls_mm3": hit(travel, cover), "rib_press": TL_GRIP}
    chk["stack_in_tray_mm3"] = hits(tray, 0.0, ("screw_corner",))      # the corner screw cuts its thread in the tray
    chk["stack_in_cover_mm3"] = hits(cover_fit)
    # the way in: the stack comes straight down into the tray, then the cover comes straight down over both.
    tray0, cover0 = build_tray(False), build_cover(False, False)
    steps = [0.3, 0.6, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 13.0, 14.0, 15.0, 17.0]
    way = {}
    for dz in steps:
        h = hits(tray0, dz, LATER + (("pi_sd",) if SLIDER else ()))   # the floor screws go in after the stack, and with the slider the card too
        if h: way[dz] = h
    chk["stack_dropping_into_tray_mm3"] = way
    way = {}
    for dz in steps:
        cc = cover0.copy(); cc.translate(V(0, 0, dz))
        h = {}
        v = hit(cc, tray0)
        if v: h["tray"] = v
        for n, s, c in stack:
            if n != "acrylic_panel" and n not in LATER and cc.BoundBox.intersect(s.BoundBox):
                v = hit(cc, s)
                if v: h[n] = v
        for q in ([build_slider(1), build_slider(-1)] if slider else []) + ([build_pslider(1), build_pslider(-1)] if pslider else []):     # the sliders are on their knobs before the cover comes
            v = hit(cc, q)
            if v: h["slider"] = v
        if rest:
            v = hit(cc, rest)
            if v: h["display_rest"] = v
        if h: way[dz] = h
    chk["cover_coming_down_mm3"] = way
    if slider:
        sl = {}
        for pos in (1, -1):
            q = build_slider(pos)
            kn = box(S1X + pos * S1_TRAVEL / 2 - 0.75, S1X + pos * S1_TRAVEL / 2 + 0.75, S1Y - 0.5, S1Y + 0.5, ZSB - 3.5, ZSB - 1.5)
            o = {"tray": hit(q, tray), "cover": hit(q, cover), "knob": hit(q, kn)}
            o.update(hits(q, 0.0, ("s1_knob",)))
            sl["closed_at_%+d_mm3" % pos] = {k: v for k, v in o.items() if v}
            way = {}                                        # the way in: from the front, over the rim of the tray, with the stack in and the cover off
            for d in (0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0, 6.0, 8.0):
                qq = q.copy(); qq.translate(V(0, -d, 0))
                o = {"tray": hit(qq, tray0), "knob": hit(qq, kn)}; o.update(hits(qq, 0.0, ("s1_knob",)))
                o = {k: v for k, v in o.items() if v}
                if o: way[d] = o
            sl["sliding_in_from_the_front_at_%+d_mm3" % pos] = way
        q = build_slider(1)
        def moved(dx, dy, dz):
            qq = q.copy(); qq.translate(V(dx, dy, dz)); return round(hit(qq, tray) + hit(qq, cover), 3)
        # proofs that the track holds: each of these moves must bite
        sl["held_mm3"] = {"pulled_out_0.4": moved(0, -0.4, 0), "pushed_in_0.4": moved(0, 0.4, 0), "lifted_0.4": moved(0, 0, 0.4),
                          "pressed_down_0.4": moved(0, 0, -0.4), "past_the_end_0.4": moved(0.4, 0, 0)}
        kn = [s for n, s, c in stack if n == "s1_knob"][0]
        sl["gaps_mm"] = {"to_cover": round(q.distToShape(cover)[0], 3), "to_tray": round(q.distToShape(tray)[0], 3),
                         "to_stack": gap_to(q, [n for n, s, c in stack if n != "s1_knob"]), "knob_in_slot_each_side": round(q.distToShape(kn)[0], 3)}
        chk["slider"] = sl
    if glass:
        chk["acrylic_window_overlap_mm3"] = round(hit(glass, cover) + sum(hit(glass, s) for n, s, c in stack if glass.BoundBox.intersect(s.BoundBox)), 3)
        chk["acrylic_window_gaps_mm"] = {"to_pocket_wall": GLASS_GAP, "to_display": gap_to(glass, ["oled"]), "to_cover": round(glass.distToShape(cover)[0], 3)}
    # the gaps that make the fit
    def gap(a, names):
        d = 1e9
        for n, s, c in stack:
            if n in names: d = min(d, a.distToShape(s)[0])
        return round(d, 3)
    def slab(s, z0, z1, x0=-99, x1=99, y0=-99, y1=99): return s.common(box(x0, x1, y0, y1, z0, z1))
    def dist(a, b): return round(a.distToShape(b)[0], 3)
    part = {n: s for n, s, c in stack}
    sh_, oled = part["shield_pcb"], part["oled"]
    # every gap below is measured between shapes. Sideways gaps are measured in a slab, so a face that rests on another does not hide them
    g = {}
    noses = Part.makeCompound([cyly(x, JACK_Z, JACK_Y0 + 1.6, JACK_Y0 + 8.2, NOSE_R) for x in JACK_X])
    g["jack_thread_to_hole_radial"] = min(dist(noses, tray), dist(noses, cover_fit))
    g["jack_body_to_back_wall"] = gap(tray, ["jack0", "jack1", "jack2", "jack3"])
    g["midi_jack_to_tray"] = gap(tray, ["midi0", "midi1"])
    g["midi_jack_to_cover"] = gap(cover_fit, ["midi0", "midi1"])
    g["pi_board_on_the_bosses"] = gap(tray0.cut(box(55, 68, -45, 25, 0, Z_PI + 0.01)), ["pi_pcb"])
    g["pi_board_to_tray_sideways"] = dist(slab(tray, Z_PI + 0.1, Z_PI + PI_T - 0.1), part["pi_pcb"])
    g["pi_usb_c_to_tray"] = gap(tray, ["pi_usbc"])
    g["pi_usb_eth_to_tray"] = gap(tray, ["pi_eth", "pi_usb1", "pi_usb2"])
    g["pi_usb_eth_to_cover"] = gap(cover_fit, ["pi_eth", "pi_usb1", "pi_usb2"])
    cs = slab(cover_fit, ZSB + 0.2, ZST - 0.2)
    g["shield_edge_to_cover_wall"] = {"left": dist(sh_, cs.common(box(-99, -60, -35, 35, 0, 99))), "right": dist(sh_, cs.common(box(60, 99, -35, 35, 0, 99))), "front": dist(sh_, cs.common(box(-55, 55, -99, -40, 0, 99)))}
    g["cover_posts_to_shield"] = dist(slab(cover_fit, ZST - 1, ZLU - 0.1, -99, 99, 10, 99), sh_)
    g["display_glass_to_lid"] = dist(slab(oled, DISP_Z1 + 0.05, 99), slab(cover_fit, ZLU - 0.05, 99))
    g["encoder_body_to_lid"] = dist(Part.makeCompound([slab(part["enc%d" % i], 0, ZST + 6.5) for i in range(3)]), cover_fit)
    g["pin_to_shield_hole_radial"] = dist(slab(tray, ZSB + 0.1, ZST - 0.1, HOLE_D[0] - 3, HOLE_D[0] + 3, HOLE_D[1] - 3, HOLE_D[1] + 3), sh_)
    if glass: g["window_to_pocket_wall"] = dist(slab(glass, H - GLASS_LIP - 0.8, H - GLASS_LIP - 0.2), slab(cover, H - GLASS_LIP - 0.8, H - GLASS_LIP - 0.2))
    chk["gaps_mm"] = g
    # two proofs that the checks above can see a fault: the snaps must bite, and the cover must hold the board down
    chk["snaps_bite_when_cover_lifts_0.5_mm3"] = hit(tray, cover, 0.5)
    chk["cover_stops_board_lifting_0.3_mm3"] = hits(cover_fit, 0.3, ("acrylic_panel",) + LATER)
    if rest:
        oled = [s for n, s, c in stack if n == "oled"][0]
        d = {"rest_overlap_mm3": round(hit(rest, tray) + hit(rest, cover_fit) + sum(hit(rest, s) for n, s, c in stack if rest.BoundBox.intersect(s.BoundBox)), 3),
             "rest_to_display_board": dist(rest, oled) if (ACRYLIC or CORNER) else 0.0,
             "peg_in_display_hole_radial": dist(slab(rest, DISP_Z0 + 0.1, DISP_Z0 + 0.45), oled), "tray_pin_in_rest_radial": dist(slab(tray, ZST + 0.1, ZST + 0.8), rest)}
        if not ACRYLIC:
            d["cover_to_display_glass_sideways"] = dist(slab(cover_fit, 0, ZLU - 0.05), slab(oled, DISP_Z1 + 0.05, 99))
            d["cover_to_display_board_without_spring_feet"] = dist(slab(cover_fit, 0, ZLU - 0.05), slab(oled, 0, DISP_Z1 + 0.01))
            d["spring_feet_in_board_mm3"] = hit(cover, oled)                   # must be more than 0: the board bends the springs
            d["spring_preload"] = DISP_PRELOAD
            d["display_lifted_0.3_hits_cover_mm3"] = hit(cover_fit, oled, 0.3)
        chk["display"] = d
    if NUTS:
        nuts = [s for n, s, c in stack if n.startswith("nut")]
        chk["nuts"] = {"overlap_with_case_mm3": round(sum(hit(q, tray) + hit(q, cover) for q in nuts), 3), "seat_depth": NUT_SEAT,
                       "wall_under_the_nut": round(HY - NUT_SEAT - (JACK_Y0 + 1.0 + JACK_PAD), 2),
                       "nose_past_the_seat": round(JACK_Y0 + 8.9 - (HY - NUT_SEAT), 2), "nut_thickness": NUT_T,
                       "between_two_nuts_flat_to_flat": round(min(JACK_X[i + 1] - JACK_X[i] for i in range(3)) - NUT_AF, 2),
                       "nut_to_travel_lid": round(min(q.distToShape(travel)[0] for q in nuts), 2),
                       "ring_under_the_nut": round(NUT_AF / 2 - JACK_R, 2), "thread_in_the_nut": round(min(NUT_T, JACK_Y0 + 8.2 - (HY - NUT_SEAT)), 2)}
    # the outer skin: a shell from 0.5 to 0.9 under the outer faces. What tray, cover and window leave open in it must be a named opening
    def shell(d): return rbox(-HX + d, HX - d, -HY + d, HY - d, d, TOP - d, RC - d)
    skin = shell(0.5).cut(shell(0.9))
    for q in [tray, cover] + ([glass] if glass else []) + [s for n, s, c in stack if n == "acrylic_panel"]:
        skin = skin.cut(q)
    wx0, wx1, wy0, wy1 = WINDOW
    named = [("jack nut seat", (JACK_X[0] - 10, JACK_X[3] + 10, HY - 1.3, HY, -1, JACK_Z + 10)), ("Ethernet and USB", (12, 66, HY - 1.3, HY, 5, ETH_TOP + 0.6)),
             ("USB-C", (HX - 1.3, HX, -40.5, -25, 3.5 + LF, 11.3 + LF)), ("Pi audio jack", (HX - 1.3, HX, 6.5, 15.2, 5, ZLIP + 1)),
             ("SD card", (30.5, 46.5, -HY, -42.5, -1, 6.6 + LF)), ("slider track", (S1X - 6, S1X + 6, -HY, -HY + 1.3, ZS - 0.4, SL_Z0 + GRIP_H + 1)),
             ("coin slot", (COIN_F[0] - 0.5, COIN_F[1] + 0.5, -HY, -HY + 1.4, ZS - 0.3, ZS + 2.2)), ("coin slot", (-HX, -HX + 1.4, -7.5, 7.5, ZS - 0.3, ZS + 2.2)),
             ("panel corner", (-HX, -HX + 3, -HY, -HY + 3, TOP - 3.1, TOP)), ("panel corner", (HX - 3, HX, -HY, -HY + 3, TOP - 3.1, TOP)),
             ("panel corner", (-HX, -HX + 3, HY - 3, HY, TOP - 3.1, TOP)), ("panel corner", (HX - 3, HX, HY - 3, HY, TOP - 3.1, TOP)),      # the kit panel has 5 mm corners, the case 3 mm
             ("display window", (wx0 - GLASS_LEDGE - 0.1, wx1 + GLASS_LEDGE + 0.1, wy0 - GLASS_LEDGE - 0.1, wy1 + GLASS_LEDGE + 0.1, TOP - 1.3, TOP)), ("floor vents", (13, 58, -34, 31, 0, 1.3))]
    named += [("3.5 mm jack", (HX - 1.3, HX, y - 3.6, y + 3.6, MIDI_Z - 3.6, MIDI_Z + 3.6)) for y in MIDI_Y]
    named += [("HDMI", (HX - 1.3, HX, y - w / 2 - 0.6, y + w / 2 + 0.6, 3.5 + LF, 11.3 + LF)) for y, w, z0, z1, hb in HDMIS]
    named += [("LED", (x - 1.3, x + 1.3, -HY, -HY + 1.3, z - 1.3, z + 1.3)) for x, z, pt in LEDS]
    named += [("encoder", (x - 4.7, x + 4.7, y - 4.7, y + 4.7, TOP - 1.3, TOP)) for x, y in ENCS]
    named += [("key", (x - 10.2, x + 10.2, y - 10.2, y + 10.2, TOP - 1.3, TOP)) for x, y in SW]
    named += [("lid screw", (x - 3.3, x + 3.3, y - 3.3, y + 3.3, TOP - 1.3, TOP)) for x, y in (HOLE_A, HOLE_B, HOLE_C, PI_HOLES[1], PI_HOLES[3])]
    named += [("floor screw", (x - 3.0, x + 3.0, y - 3.0, y + 3.0, 0, 1.3)) for x, y in PI_HOLES]
    if BATTERY:
        w, h = USBC[1], USBC[3] - USBC[2]
        named += [("PiSugar USB-C", (PS_USBC_X - w / 2 - 0.6, PS_USBC_X + w / 2 + 0.6, -HY, -HY + 1.3, PS_USBC_Z - h / 2 - 0.6, PS_USBC_Z + h / 2 + 0.6)),
                  ("tap button", (PS_BTN_X - 1.3, PS_BTN_X + 1.3, -HY, -HY + 1.3, ZS - 1.3, ZS + 1.3)),
                  ("power slider track", (S2X - 6.0, S2X + 6.0, -HY, -HY + 1.3, S2_Z0 - 0.6, ZS + 0.6)),
                  ("activate button", (PS_ACT[0] - 1.5, PS_ACT[0] + 1.5, PS_ACT[1] - 1.5, PS_ACT[1] + 1.5, 0, 1.3))]
        named += [("PiSugar LED", (x - 1.3, x + 1.3, -HY, -HY + 1.3, ZS - 1.3, ZS + 1.3)) for x in PS_LED_HOLES]
    count, odd = {}, []
    for q in skin.Solids:
        if q.Volume < 0.005: continue
        b = q.BoundBox
        for nm, (x0, x1, y0, y1, z0, z1) in named:
            if b.XMin > x0 - 0.05 and b.XMax < x1 + 0.05 and b.YMin > y0 - 0.05 and b.YMax < y1 + 0.05 and b.ZMin > z0 - 0.05 and b.ZMax < z1 + 0.05:
                count[nm] = count.get(nm, 0) + 1; break
        else:
            odd.append({"x": [round(b.XMin, 2), round(b.XMax, 2)], "y": [round(b.YMin, 2), round(b.YMax, 2)], "z": [round(b.ZMin, 2), round(b.ZMax, 2)], "mm3": round(q.Volume, 3)})
    chk["outer_skin"] = {"named_openings": count, "openings_without_a_name": odd}
    if REALJACK:                                            # the makers' jack models, thread and all, against the finished parts
        chk["real_jack_models_in_case_mm3"] = round(sum(hit(tray, s) + hit(cover_fit, s) for n, s, c in stack_view if n.startswith("jack")), 3)
    if BATTERY: chk["battery"] = battery_checks()
    rep["checks"] = chk

if CORNER and not ACRYLIC and CHECK:
    sc = [s for n, s, c in stack if n == "screw_corner"][0]; ol = [s for n, s, c in stack if n == "oled"][0]
    glassbox = box(DISP_GLASS[0], DISP_GLASS[1], DISP_GLASS[2], DISP_GLASS[3], DISP_Z1, DISP_Z1 + 2.4)
    rep["corner"] = {"screw_in_tray_mm3": hit(sc, tray), "screw_in_cover_mm3": hit(sc, cover), "screw_in_rest_mm3": hit(sc, rest), "screw_in_oled_mm3": hit(sc, ol),
                     "screw_to_glass": round(sc.distToShape(glassbox)[0], 3), "thread_in_column": round(ZSB - (H - (CSK_TOP - CSK_R) - LID_SCREW), 2),
                     "screw_to_real_glass": round(sc.distToShape(ol.common(box(-99, 99, -99, 99, DISP_Z1 + 0.05, 99)))[0], 3)}
json.dump(rep, open(os.path.join(OUTDIR, "report.json"), "w"), indent=1)
print("REPORT", json.dumps(rep))

doc = App.newDocument("shieldXL_snug_case")
sh = doc.addObject("Spreadsheet::Sheet", "Params")
sh.set("A1", "name"); sh.set("B1", "value"); sh.set("C1", "note")
for i, (n, v, note) in enumerate(PARAMS):
    sh.set("A%d" % (i + 2), n); sh.set("B%d" % (i + 2), str(v)); sh.set("C%d" % (i + 2), note)
ot = doc.addObject("Part::Feature", "Tray"); ot.Shape = tray
oc = doc.addObject("Part::Feature", "Cover"); oc.Shape = cover
grp = doc.addObject("App::DocumentObjectGroup", "Board_stack")
for n, s, c in stack_view:
    o = doc.addObject("Part::Feature", n); o.Shape = s; grp.addObject(o)
doc.recompute()
App.ParamGet("User parameter:BaseApp/Preferences/Document").SetBool("CreateBackupFiles", False)     # no FCBak files beside the outputs
doc.saveAs(os.path.join(OUTDIR, "shieldXL_snug_case.FCStd"))
Part.export([ot], os.path.join(OUTDIR, "tray.step")); Part.export([oc], os.path.join(OUTDIR, "cover.step"))


def zmin(shape): return shape.optimalBoundingBox(False, False).ZMin      # the exact lowest point: a loose bounding box would lift the part off the bed


def stl(shape, name):
    m = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.03, AngularDeflection=0.15, Relative=False)
    m.write(os.path.join(OUTDIR, name)); return m


stl(tray, "tray.stl")
tl = travel.copy(); tl.rotate(V(0, 0, 0), V(0, 1, 0), 180); tl.translate(V(0, 0, -zmin(tl))); stl(tl, "travel-lid_top-down.stl")
ol = doc.addObject("Part::Feature", "Travel_lid"); ol.Shape = travel
Part.export([ol], os.path.join(OUTDIR, "travel-lid.step"))
if slider:
    os_ = doc.addObject("Part::Feature", "Slider"); os_.Shape = slider
    Part.export([os_], os.path.join(OUTDIR, "slider.step"))
    sp = slider.copy(); sp.translate(V(-sp.BoundBox.Center.x, -sp.BoundBox.Center.y, -zmin(sp))); stl(sp, "slider.stl")   # on its flat underside, as it sits in the case: no supports
if pslider:
    opp = doc.addObject("Part::Feature", "Power_slider"); opp.Shape = pslider
    Part.export([opp], os.path.join(OUTDIR, "power-slider.step"))
    sp = pslider.copy(); sp.translate(V(-sp.BoundBox.Center.x, -sp.BoundBox.Center.y, -zmin(sp))); stl(sp, "power-slider.stl")   # on its flat underside: no supports
if rest:
    orr = doc.addObject("Part::Feature", "Display_rest"); orr.Shape = rest
    Part.export([orr], os.path.join(OUTDIR, "display-rest.step"))
    rp = rest.copy(); rp.translate(V(-rp.BoundBox.Center.x, -rp.BoundBox.Center.y, -ZST)); stl(rp, "display-rest.stl")   # flat on the bed, pegs up
if glass:
    og = doc.addObject("Part::Feature", "Acrylic_window"); og.Shape = glass
    Part.export([og], os.path.join(OUTDIR, "display-window.step"))
    rep["acrylic_window"]["cut_size"] = write_glass(OUTDIR)
    json.dump(rep, open(os.path.join(OUTDIR, "report.json"), "w"), indent=1)
doc.recompute(); doc.save()
cf = cover.copy(); cf.rotate(V(0, 0, H / 2), V(0, 1, 0), 180); cf.translate(V(0, 0, -zmin(cf)))   # lid on the bed, turned about Y: the back wall stays at the back, where the slicer puts the seams
mc = stl(cf, "cover_lid-down.stl")
plate = stl(tray, "tray.stl"); mc.translate(0, 2 * HY + 8, 0); plate.addMesh(mc); plate.write(os.path.join(OUTDIR, "plate_both.stl"))

import glob
for junk in glob.glob(os.path.join(OUTDIR, "*.FCBak")) + glob.glob(os.path.join(OUTDIR, "*.FCStd1")) + glob.glob(os.path.join(OUTDIR, "*.FCStd.*")):
    os.remove(junk)

if RENDER:
    from render import render
    TR, CV = (0.55, 0.56, 0.60), (0.80, 0.79, 0.74)
    st = [(s, c, 0.25) for n, s, c in (stack_view if PICS == "fine" else stack)]
    ACC, GLS = (0.93, 0.45, 0.12), (0.15, 0.62, 0.35)      # the slider in the accent colour of the H2H case, the window in green
    RST = (0.85, 0.75, 0.25)
    ex = ([(slider, ACC, 0.03)] if slider else []) + ([(glass, GLS)] if glass else []) + ([(rest, RST)] if rest else []) + ([(pslider, ACC, 0.03)] if pslider else [])
    st = st + ex
    up = lambda shp, dz: (lambda q: (q.translate(V(0, 0, dz)), q)[1])(shp.copy())
    render([(tray, TR), (cover, CV)] + st, os.path.join(OUTDIR, "view_closed.png"), az=-125, el=32)
    render([(tray, TR), (cover, CV)] + st, os.path.join(OUTDIR, "view_ports.png"), az=38, el=24)
    render([(tray, TR), (cover, CV)] + st, os.path.join(OUTDIR, "view_right.png"), az=0, el=6)
    render([(tray, TR), (cover, CV)] + st, os.path.join(OUTDIR, "view_back.png"), az=90, el=6)
    render([(tray, TR)], os.path.join(OUTDIR, "view_tray.png"), az=-125, el=42)
    render([(tray, TR)], os.path.join(OUTDIR, "view_tray_ports.png"), az=55, el=42)
    render([(tray, TR)] + st, os.path.join(OUTDIR, "view_tray_with_board.png"), az=40, el=35)
    render([(tray, TR), (cover, CV), (travel, (0.35, 0.36, 0.40))], os.path.join(OUTDIR, "view_travel.png"), az=38, el=24)
    cu = cover.copy(); cu.rotate(V(0, 0, H / 2), V(1, 0, 0), 180)
    render([(cu, CV)], os.path.join(OUTDIR, "view_cover_inside.png"), az=-125, el=42)
    def lift(n): return 72 if n == "acrylic_panel" else ({"battery": 6, "ps_wires": 6}.get(n, 13 if n.startswith("ps") or n == "pisugar" else 26) if BATTERY else 26)
    render([(tray, TR), (up(cover, 58), CV)] + [(up(s, lift(n)), c, 0.25) for n, s, c in (stack_view if PICS == "fine" else stack)]
           + ([(up(slider, 26), ACC, 0.03)] if slider else []) + ([(up(glass, 44), GLS)] if glass else []) + ([(up(rest, 26), RST)] if rest else [])
           + ([(up(pslider, 13), ACC, 0.03)] if pslider else []), os.path.join(OUTDIR, "view_exploded.png"), az=40, el=22)
    if rest:
        dn = box(DISP_X0 - 4, DISP_X1 + 4, DISP_Y0 - 4, DISP_Y1 + 6, ZSB - 1, H + 1)
        render([(s.common(dn), c, 0.1) for n, s, c in stack if n in ("shield_pcb",)] + [(rest, RST, 0.03), (tray.common(dn), TR, 0.05)], os.path.join(OUTDIR, "view_display_rest.png"), az=-125, el=38, tol=0.05)
        cut = box(-HX - 1, HX + 1, -19.0, HY + 1, 0, H + 1)      # a cut across the case at y = -19, seen from the front
        render([(tray.common(cut), TR), (cover.common(cut), CV), (rest.common(cut), RST, 0.03)] + [(s.common(cut), c, 0.1) for n, s, c in stack if s.BoundBox.YMax > -19 and s.common(cut).Volume > 0]
               + ([(glass.common(cut), GLS)] if glass else []), os.path.join(OUTDIR, "view_display_cut.png"), az=-90, el=4, tol=0.05)
    render([(tray, TR), (cover, CV)] + st, os.path.join(OUTDIR, "view_front.png"), az=-90, el=6)
    render([(tray, TR), (cover, CV)] + st, os.path.join(OUTDIR, "view_top.png"), az=-90, el=89)
    if slider:
        near = box(S1X - 22, S1X + 22, -HY - 3, -HY + 14, 0, H + 1)
        render([(tray.common(near), TR), (cover.common(near), CV), (slider, ACC, 0.02)], os.path.join(OUTDIR, "view_slider_in_wall.png"), az=-112, el=14, tol=0.03)
        render([(tray.common(near), TR), (cover.common(box(S1X, S1X + 22, -HY - 3, -HY + 14, 0, H + 1)), CV), (slider, ACC, 0.02)] + [(s.common(near), c, 0.05) for n, s, c in stack if s.BoundBox.intersect(near.BoundBox) and s.common(near).Volume > 0],
               os.path.join(OUTDIR, "view_slider_cut.png"), az=-140, el=28, tol=0.03)
        render([(slider, ACC, 0.01)], os.path.join(OUTDIR, "view_slider.png"), az=-125, el=28, width=1000, tol=0.01)
        render([(slider, ACC, 0.01)], os.path.join(OUTDIR, "view_slider_back.png"), az=50, el=30, width=1000, tol=0.01)
    if BATTERY:                                             # the battery bay
        low = [(s, c, 0.1) for n, s, c in stack if n.startswith("pi_") or n.startswith("standoff") or n.startswith("jack") or n.startswith("midi")
               or n in ("header", "battery", "pisugar", "ps_plug", "ps_wires", "ps_screw0", "ps_screw1")]
        render([(tray, TR), (pslider, ACC, 0.02)] + ([(slider, ACC, 0.03)] if slider else []) + low, os.path.join(OUTDIR, "view_battery_bay.png"), az=-120, el=52, tol=0.05)
        render([(tray, TR), (pslider, ACC, 0.02)] + [(s, c, 0.05) for n, s, c in stack if n in ("battery", "ps_plug", "ps_wires")], os.path.join(OUTDIR, "view_battery_tray.png"), az=-120, el=52, tol=0.05)
        render([(tray, TR), (pslider, ACC, 0.02)], os.path.join(OUTDIR, "view_battery_tray_empty.png"), az=-120, el=52, tol=0.05)
        near = box(-HX - 1, 0, -HY - 3, -HY + 12, 0, H + 1)
        render([(tray.common(near), TR), (cover.common(near), CV), (pslider, ACC, 0.02)], os.path.join(OUTDIR, "view_battery_wall.png"), az=-100, el=10, tol=0.03)
        render([(tray.common(near), TR), (cover.common(near), CV), (pslider, ACC, 0.02)], os.path.join(OUTDIR, "view_battery_wall_front.png"), az=-90, el=0.5, tol=0.03)
        cx_ = S2X + 0.6                                     # a cut through the power slider, seen from the right
        cut = box(-HX - 1, cx_, -HY - 3, HY + 1, -1, H + 1)
        render([(tray.common(cut), TR), (cover.common(cut), CV), (pslider.common(cut), ACC, 0.02)] + [(s.common(cut), c, 0.05) for n, s, c in stack if s.BoundBox.XMin < cx_ and s.BoundBox.ZMax < H and s.common(cut).Volume > 0],
               os.path.join(OUTDIR, "view_battery_cut.png"), az=0, el=3, tol=0.03)
        # the build guide: one picture for each step, and the points that guide_labels.py puts numbers on
        import numpy as np
        from render import _basis
        part = {n: s for n, s, c in stack}
        GB, GP, GW, GL, GS = (0.30, 0.50, 0.85), (0.20, 0.62, 0.36), (0.97, 0.62, 0.10), (0.85, 0.15, 0.12), (0.80, 0.80, 0.82)
        ANCH = {}

        def guide(name, items, pts, az=-120, el=52, tol=0.05, width=1400, pad=20):
            render(items, os.path.join(OUTDIR, name), az=az, el=el, tol=tol, width=width)
            r_, u_, f_ = _basis(az, el)
            P = np.concatenate([np.array([[q.x, q.y, q.z] for q in it[0].tessellate(it[2] if len(it) > 2 else tol)[0]]) for it in items])
            a_, b_ = P @ r_, P @ u_
            s_ = (width - 2 * pad) / (a_.max() - a_.min()); hgt = int((b_.max() - b_.min()) * s_ + 2 * pad)
            ANCH[name] = {k: [round(float((np.array(v) @ r_ - a_.min()) * s_ + pad), 1), round(float(hgt - ((np.array(v) @ u_ - b_.min()) * s_ + pad)), 1)] for k, v in pts.items()}

        if WIRES_FRONT:                                     # no lane: the corner in front of the battery where the wires go down, and their run over the battery
            LANE_FLOOR, LANE_TOP = (PI_X0 - 2.2, -37.6, FLOOR), (PI_X0 - 2.2, -10.0, FLOOR + BAT_MAX[2] + 3.3)
        else:
            LANE_FLOOR, LANE_TOP = (BAY[1] + 1.1, -10.0, FLOOR), (BAY[1] + 1.0, -10.0, Z_PI + 6.9)
        bat_i = [(part["battery"], GB, 0.05), (part["ps_wires"], GL, 0.05)]
        brd_i = [(part["pisugar"], GP, 0.05), (part["ps_plug"], GS, 0.05), (part["ps_screw0"], GS, 0.05), (part["ps_screw1"], GS, 0.05)]
        base_i = [(tray, TR), (pslider, ACC, 0.02)] + ([(slider, ACC, 0.03)] if slider else [])
        bcx, bcy = (BAY[0] + BAY[1]) / 2, (BAY[2] + BAY[3]) / 2
        guide("guide_1_tray.png", base_i,
              {"bay": (bcx, bcy, FLOOR), "pin": (PS_HOLES[0][0], PS_HOLES[0][1], PS_ZC + 1), "screw_a": (PS_HOLES[1][0], PS_HOLES[1][1], PS_POST_TOP), "screw_b": (PS_HOLES[2][0], PS_HOLES[2][1], PS_POST_TOP),
               "pocket": ((PH_BOX[0] + BAY[0]) / 2, (PH_BOX[2] + PH_BOX[3]) / 2, FLOOR - 1), "tube": (PS_ACT[0], PS_ACT[1], PS_ZC - 2.6), "slider": (S2X + PSW_TRAVEL / 2, -HY + 2.5, S2_TOP),
               "stop_l": (BAY[0] - 0.5, (FENCE[1][1] + FENCE[1][2]) / 2, FLOOR + 3), "stop_r": (BAY[1] + 0.5, (FENCE[3][1] + FENCE[3][2]) / 2, Z_PI), "usbc": (PS_USBC_X, -HY + 1, PS_USBC_Z + 2), "lane": LANE_FLOOR})
        guide("guide_2_battery.png", base_i + bat_i,
              {"battery": (bcx, bcy, BT), "leads": (BAY[0] - 0.4, PH_BOX[2] + 3.1, FLOOR + 2.5), "left": (BAY[0] - 5.0, -22.0, FLOOR), "lane": LANE_FLOOR})
        guide("guide_3_wires.png", base_i + bat_i + [(part["gpio_wires"], GW, 0.05)],
              {"pads": (PS_PADS_XY[0], PS_PADS_XY[1], PS_ZC - 0.1), "strip": (-15.0, 13.0, PS_ZC - 0.1), "lane": LANE_TOP, "pins": (PINS_X[0], PINS_Y[1], FLOOR + 1.8)})
        guide("guide_4_board.png", base_i + bat_i + [(part["gpio_wires"], GW, 0.05)] + brd_i,
              {"board": (PS_CX, PS_YF + 26.0, PS_ZC + PS_PCB), "screw_a": (PS_HOLES[1][0], PS_HOLES[1][1], PS_ZC + PS_PCB + PS_NUT + 1.3), "screw_b": (PS_HOLES[2][0], PS_HOLES[2][1], PS_ZC + PS_PCB + PS_NUT + 1.3),
               "pin": (PS_HOLES[0][0], PS_HOLES[0][1], PS_ZC + PS_PCB + PS_NUT), "knob": (S2X + PSW_TRAVEL / 2, PS_YF + 0.4, PS_ZC + PS_PCB), "lane": LANE_TOP, "pins": (PINS_X[0], PINS_Y[1], FLOOR + 1.8),
               "nohole": (PS_HOLES[3][0], PS_HOLES[3][1], PS_ZC + PS_PCB + PS_NUT)})
        low2 = [(s, c, 0.1) for n, s, c in stack if n.startswith("pi_") or n.startswith("standoff") or n.startswith("jack") or n.startswith("midi") or n == "header"]
        guide("guide_5_pi.png", base_i + bat_i + [(part["gpio_wires"], GW, 0.05)] + brd_i + low2,
              {"pi": (38.0, -10.0, Z_PI + PI_T), "header": (14.0, -10.0, ZSB), "board": (PS_CX, PS_YF + 26.0, PS_ZC + PS_PCB), "jacks": (JACK_X[1], JACK_Y0 - 12.0, ZSB), "lane": LANE_TOP})
        guide("guide_6_front.png", [(tray.common(near), TR), (cover.common(near), CV), (pslider, ACC, 0.02)],
              {"usbc": (PS_USBC_X, -HY, PS_USBC_Z), "led1": (PS_LED_HOLES[0], -HY, ZS), "tap": (PS_BTN_X, -HY, ZS), "slider": (S2X + PSW_TRAVEL / 2, -HY - 1.2, (S2_Z0 + ZS) / 2), "led2": (PS_LED_HOLES[1], -HY, ZS),
               "on": (S2X - 6.5, -HY, S2_Z0 - 1.2), "off": (S2X + 6.5, -HY, S2_Z0 - 1.2)}, az=-90, el=0.5, tol=0.03)
        guide("guide_7_bottom.png", [(tray, TR), (cover, CV)], {"act": (PS_ACT[0], PS_ACT[1], 0.0), "usbc": (PS_USBC_X, -HY, PS_USBC_Z), "foot": (FOOT[0][0], FOOT[0][1], 0.0), "screw": (PI_HOLES[2][0], PI_HOLES[2][1], 0.0)}, az=-110, el=-50)
        cx_ = PS_ACT[0]                                     # a cut through the activate button, seen from the right
        cut = box(-HX - 1, cx_, -HY - 3, HY + 1, -1, H + 1)
        gcol = {"battery": GB, "pisugar": GP, "gpio_wires": GW, "ps_wires": GL}
        guide("guide_8_cut.png", [(tray.common(cut), TR), (cover.common(cut), CV)] + [(s.common(cut), gcol.get(n, c), 0.05) for n, s, c in stack if s.BoundBox.XMin < cx_ and s.BoundBox.ZMax < H and s.common(cut).Volume > 0],
              {"floor": (cx_, 30.0, FLOOR / 2), "battery": (cx_, bcy, FLOOR + BATT_T / 2), "gap": (cx_, bcy + 8, (BT + PS_ZC) / 2), "pcb": (cx_, -10.0, PS_ZC + PS_PCB / 2), "act": (cx_, PS_ACT[1], PS_ZC - 0.8), "tube": (cx_, PS_ACT[1] + 1.3, 6.0 + LF),
               "bore": (cx_, PS_ACT[1], 0.3), "fpc": (cx_, -36.0, ZSB - 1.5), "shield": (cx_, 0.0, ZSB + SH_T / 2), "display": (cx_, -20.0, DISP_Z0 + 0.5), "lid": (cx_, 25.0, H - LID / 2), "jack": (cx_, 30.0, JACK_Z), "wires": (cx_, 13.0, PS_ZC - 1.8),
               "z_floor": (cx_, HY, FLOOR), "z_bat": (cx_, HY, BT), "z_face": (cx_, HY, PS_ZC), "z_pcb": (cx_, HY, PS_ZC + PS_PCB), "z_shield": (cx_, HY, ZSB), "z_top": (cx_, HY, H), "z_0": (cx_, HY, 0.0)}, az=0, el=0.5, tol=0.03)
        json.dump(ANCH, open(os.path.join(OUTDIR, "guide_anchors.json"), "w"), indent=1)
