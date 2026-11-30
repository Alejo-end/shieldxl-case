# Puts numbers and a legend on the build guide pictures of the battery variant, and draws the wiring diagram.
# build_snug.py (BATTERY=1) writes guide_*.png and guide_anchors.json. This script reads them and writes build-guide_*.png.
#
# Run:   python3 guide_labels.py            (after BATTERY=1 freecadcmd build_snug.py)
import os, sys, json
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, os.environ.get("OUT", "battery-square-keys"))
A = json.load(open(os.path.join(OUT, "guide_anchors.json")))
B = json.load(open(os.path.join(OUT, "report.json")))["checks"]["battery"]   # the sizes in the texts come from the build
SZ, GW, BIG = B["sizes"], B["gpio_wires"], B["largest_battery"]
FRONT = GW.get("route") == "front"                          # the 785060 bay: no lane, the wires go down in front of the battery
FACE, PCB, BAT = SZ["pisugar_parts_face_z"], SZ["pisugar_pcb"], SZ["battery"]
ZSB = FACE + PCB + B["pisugar_gaps_mm"]["pcb_top_to_display_connector"] + 3.1   # the shield underside: the connector is 3.1 high
JOINT = GW["room_under_the_pi"] - 0.4                       # a solder joint under the Pi keeps 0.4 to the floor
CUT = int(-(-(GW["length_mm"] + 10) // 10) * 10)            # the length of the route and 10 for the ends, up to the next 10 mm


def font(size, bold=False):
    for path, idx in (("/System/Library/Fonts/Helvetica.ttc", 1 if bold else 0), ("/Library/Fonts/Arial.ttf", 0), ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 0)):
        try:
            return ImageFont.truetype(path, size, index=idx)
        except Exception:
            pass
    return ImageFont.load_default()


F, FB, FT, FS = font(26), font(26, True), font(38, True), font(20)
RED = (200, 30, 30)

# file, title, [(anchor, text)]
PAGES = [
    ("guide_1_tray.png", "1  The empty tray", [
        ("bay", "Battery bay, %.1f x %.1f mm. Stick two strips of thin double sided tape on the floor here." % tuple(BIG["bay"])),
        ("pin", "Support with a pin. It goes into the nut of the board."),
        ("screw_a", "Support with a 2.2 mm hole, for an M2.5 x 8 screw."),
        ("screw_b", "The second support with a hole."),
        ("pocket", "Pocket in the floor. The battery plug hangs over it, and the leads turn in it."),
        ("tube", "Guide tube. A paper clip from below presses the activate button through it."),
        ("slider", "Power slider. Put it in from above, grip to the outside."),
        ("stop_l", "Low stops on the left of the battery."),
        ("stop_r", "Low stops on the right, under the edge of the Pi." if FRONT else "Low stops on the right. The wires pass over them."),
        ("usbc", "USB-C window, for the charger."),
        ("lane", "Wire corner, in front of the battery. The wires go down here." if FRONT else "Wire lane, between the battery and the Pi."),
    ]),
    ("guide_2_battery.png", "2  The battery", [
        ("battery", "Battery, flat on the tape. The end with the leads is on the left."),
        ("leads", "The two leads come up here, under the header of the board."),
        ("left", "Fold the rest of the leads into this room, left of the battery."),
        ("lane", "Keep this corner free." if FRONT else "Keep the lane free."),
    ]),
    ("guide_3_wires.png", "3  The four wires (the board is not drawn)", [
        ("pads", "Here the wires start, at the pads VOUT, SDA, SCL, GND on the parts side of the board."),
        ("strip", "They run under the back edge of the board, over the battery."),
        ("lane", "Then over the right end of the battery to the front, and down in front of it." if FRONT else "Then down the lane, one above the other."),
        ("pins", "They end flat on the floor, under the Pi, at its pins 2, 3, 4, 5 and 6."),
    ]),
    ("guide_4_board.png", "4  The PiSugar, parts side down", [
        ("board", "The PiSugar. Its parts face the battery. Plug the battery in before you lay it down."),
        ("pin", "The pin of the tray is in this nut."),
        ("screw_a", "M2.5 x 8 screw, through the nut of the board, into the support."),
        ("screw_b", "The second M2.5 x 8 screw."),
        ("nohole", "No screw here. The battery is under this corner."),
        ("knob", "The knob of the power switch is in the fork of the slider."),
        ("lane", "The wires over the right end of the battery." if FRONT else "The wires in the lane."),
        ("pins", "The wire ends, soldered to the Pi before the Pi goes in."),
    ]),
    ("guide_5_pi.png", "5  The Pi and the shield go in (the shield is not drawn)", [
        ("pi", "The Pi 4."),
        ("header", "The 40 pin header to the shield."),
        ("board", "The PiSugar, under the shield."),
        ("jacks", "The 6.35 mm jacks of the shield."),
        ("lane", "The wires over the right end of the battery." if FRONT else "The wires in the lane."),
    ]),
    ("guide_6_front.png", "6  The front wall, closed", [
        ("usbc", "USB-C: charge here. Never plug a supply into the Pi's own USB-C."),
        ("led1", "LED pin hole."),
        ("tap", "Tap button: press with a paper clip."),
        ("slider", "Power slider."),
        ("led2", "LED pin hole."),
        ("on", "Slide to this side: ON (toward the USB-C window)."),
        ("off", "Slide to this side: OFF."),
    ]),
    ("guide_7_bottom.png", "7  The underside", [
        ("act", "Activate: with the charger plugged in, press 2 s with a paper clip, %d mm deep." % round(FACE - 1.6)),
        ("usbc", "The USB-C window of the PiSugar."),
        ("foot", "Recess for a stick-on foot."),
        ("screw", "Floor screw of the Pi."),
    ]),
    ("guide_8_cut.png", "8  A cut through the battery bay, seen from the right", [
        ("lid", "Lid, 2.0"),
        ("display", "Display board"),
        ("shield", "Shield, underside at %.1f" % ZSB),
        ("fpc", "Display connector of the shield, down to %.1f" % (ZSB - 3.1)),
        ("pcb", "PiSugar board: parts face at %.1f, top at %.1f (drawn %.1f thick)" % (FACE, FACE + PCB, PCB)),
        ("act", "Activate button, on the parts face"),
        ("wires", "The four wires, under the back edge of the board"),
        ("gap", "Room for the parts of the board: %.1f. Free over a %.1f battery: %.1f" % (SZ["parts_height_allowed"], BAT[2], B["battery_gaps_mm"]["parts_allowed_PS_COMP_above"])),
        ("battery", "Battery: %.1f to %.1f (%.1f thick). The largest is %.1f" % (SZ["battery_box"][4], SZ["battery_box"][5], BAT[2], BIG["size"][2])),
        ("tube", "Guide tube"),
        ("bore", "1.6 mm bore for the paper clip"),
        ("jack", "6.35 mm jack"),
        ("floor", "Floor, 2.0"),
    ]),
]


# (file, anchor): where the number stands, in pixels from its point. The default is 46 above. (file, None) sets it for a whole picture
OFFSET = {("guide_8_cut.png", None): (0, 0), ("guide_6_front.png", "usbc"): (0, 0), ("guide_6_front.png", "led1"): (-34, -56), ("guide_6_front.png", "tap"): (34, -56),
          ("guide_6_front.png", "led2"): (34, -56), ("guide_6_front.png", "slider"): (0, -70), ("guide_6_front.png", "on"): (-46, 30), ("guide_6_front.png", "off"): (46, 30),
          ("guide_1_tray.png", "slider"): (40, 40), ("guide_1_tray.png", "usbc"): (-10, 60), ("guide_1_tray.png", "tube"): (-40, -40)}


def mark(d, x, y, n):
    r = 19
    d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255), outline=RED, width=4)
    w = d.textlength(str(n), font=FB)
    d.text((x - w / 2, y - 15), str(n), fill=RED, font=FB)


def wrap(d, text, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if d.textlength((cur + " " + w).strip(), font=F) > width and cur:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    return lines + [cur]


def page(name, title, labels):
    im = Image.open(os.path.join(OUT, name)).convert("RGB")
    W = im.width
    d0 = ImageDraw.Draw(im)
    rows = []
    for i, (k, text) in enumerate(labels):
        rows.append((i + 1, wrap(d0, text, W - 130)))
    hh = 70 + sum(34 * len(l) + 14 for n, l in rows) + 20
    out = Image.new("RGB", (W, 80 + im.height + hh), (255, 255, 255))
    out.paste(im, (0, 80))
    d = ImageDraw.Draw(out)
    d.text((24, 20), title, fill=(20, 20, 20), font=FT)
    for i, (k, text) in enumerate(labels):                    # the number stands beside its point, with a line to it
        x, y = A[name][k]; y += 80
        dx, dy = OFFSET.get((name, k), OFFSET.get((name, None), (0, -46)))
        if dx or dy:
            d.line([(x, y), (x + dx, y + dy)], fill=RED, width=3)
            d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=RED)
        mark(d, x + dx, y + dy, i + 1)
    y = 80 + im.height + 20
    for n, lines in rows:
        mark(d, 44, y + 17, n)
        for j, ln in enumerate(lines):
            d.text((84, y + 34 * j), ln, fill=(20, 20, 20), font=F)
        y += 34 * len(lines) + 14
    out.save(os.path.join(OUT, name.replace("guide_", "build-guide_")))


def wiring():
    W, H = 1400, 1540
    im = Image.new("RGB", (W, H), (255, 255, 255)); d = ImageDraw.Draw(im)
    INK, GREY = (20, 20, 20), (90, 90, 90)
    d.text((24, 20), "9  The wiring: four wires, five pins", fill=INK, font=FT)
    COL = {"VOUT": (200, 30, 30), "GND": (30, 30, 30), "SDA": (30, 90, 200), "SCL": (215, 150, 0)}
    # the PiSugar, seen on its parts side, the edge with the header holes up. 8 px for 1 mm, sizes from the maker's model
    bx0, by0, bw, bh = 60, 150, 520, 448
    d.rounded_rectangle((bx0, by0, bx0 + bw, by0 + bh), 24, outline=INK, width=4, fill=(232, 240, 232))
    d.text((bx0, by0 - 40), "PiSugar 2 Plus, parts side (the side with the battery header)", fill=INK, font=FS)
    for i in range(20):
        for j in range(2):
            x = bx0 + 67 + i * 20.3; y = by0 + 18 + j * 20.3
            d.ellipse((x - 5, y - 5, x + 5, y + 5), outline=(120, 120, 120), width=2)
    d.rectangle((bx0 + bw - 47, by0 + 74, bx0 + bw - 4, by0 + 138), outline=INK, width=3, fill=(250, 250, 250))
    d.text((bx0 + bw - 76, by0 + 144), "battery", fill=INK, font=FS)
    d.text((bx0 + bw - 76, by0 + 168), "header", fill=INK, font=FS)
    d.rectangle((bx0 + bw - 127, by0 + bh - 8, bx0 + bw - 57, by0 + bh + 8), fill=(190, 190, 190), outline=INK)
    d.text((bx0 + bw - 127, by0 + bh + 14), "USB-C", fill=INK, font=FS)
    d.rectangle((bx0 + 185, by0 + bh - 20, bx0 + 239, by0 + bh), fill=(190, 190, 190), outline=INK)
    d.text((bx0 + 10, by0 + bh + 14), "power switch", fill=INK, font=FS)
    d.line([(bx0 + 135, by0 + bh + 22), (bx0 + 185, by0 + bh - 4)], fill=INK, width=2)
    pads = {}
    for i, k in enumerate(("GND", "SCL", "SDA", "VOUT")):
        x = bx0 + 130 + i * 70; y = by0 + 110
        d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(215, 215, 215), outline=COL[k], width=5)
        d.text((x - d.textlength(k, font=FS) / 2, y - 42), k, fill=COL[k], font=FS)
        pads[k] = (x, y)
    # the Pi, seen from below
    px0, py0, pw, ph = 700, 150, 640, 448
    d.rounded_rectangle((px0, py0, px0 + pw, py0 + ph), 22, outline=INK, width=4, fill=(226, 238, 226))
    d.text((px0, py0 - 40), "Raspberry Pi 4, UNDERSIDE (the side with the SD card slot)", fill=INK, font=FS)
    d.rectangle((px0 - 14, py0 + 170, px0 + 96, py0 + 270), outline=INK, width=3, fill=(205, 205, 205))
    d.text((px0 + 8, py0 + 206), "SD card", fill=INK, font=FS)
    d.rectangle((px0 + pw - 90, py0 + 40, px0 + pw + 14, py0 + ph - 40), outline=INK, width=3, fill=(205, 205, 205))
    d.text((px0 + pw - 84, py0 + 206), "USB, LAN", fill=INK, font=FS)
    for n in range(1, 41):
        col = (n - 1) // 2; odd = n % 2 == 1
        x = px0 + 60 + col * 26.5; y = py0 + ph - (62 if odd else 30)      # from below: the even pins are at the board edge
        if n == 1: d.rectangle((x - 9, y - 9, x + 9, y + 9), fill=(215, 215, 215), outline=GREY, width=2)
        else: d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(215, 215, 215), outline=GREY, width=2)
    d.text((px0 + 170, py0 + ph - 120), "the 40 solder points of the header", fill=INK, font=FS)
    d.text((px0 + pw - 150, py0 + ph - 120), "39, 40", fill=GREY, font=FS)
    d.text((px0 + 120, py0 + 60), "Pin 1 has a square pad. It is the corner pin", fill=INK, font=FS)
    d.text((px0 + 120, py0 + 88), "beside the SD card, in the row away from", fill=INK, font=FS)
    d.text((px0 + 120, py0 + 116), "the board edge.", fill=INK, font=FS)
    zx0, zy0 = px0 + 44, py0 + ph - 80
    d.rectangle((zx0, zy0, zx0 + 86, zy0 + 68), outline=RED, width=3)
    # the same six points, large
    ix0, iy0 = 760, 700
    d.rectangle((ix0 - 50, iy0 - 60, ix0 + 400, iy0 + 190), outline=RED, width=3, fill=(246, 250, 246))
    d.line([(zx0, zy0 + 68), (ix0 - 50, iy0 - 60)], fill=RED, width=2); d.line([(zx0 + 86, zy0 + 68), (ix0 + 400, iy0 - 60)], fill=RED, width=2)
    d.text((ix0 + 250, iy0 - 50), "enlarged", fill=RED, font=FS)
    d.line([(ix0 - 50, iy0 + 160), (ix0 + 400, iy0 + 160)], fill=INK, width=4)
    d.text((ix0 + 250, iy0 + 163), "edge of the Pi", fill=INK, font=FS)
    use = {2: "VOUT", 4: "VOUT", 6: "GND", 3: "SDA", 5: "SCL"}
    pins = {}
    for n in range(1, 9):
        col = (n - 1) // 2; odd = n % 2 == 1
        x = ix0 + col * 100; y = iy0 + (0 if odd else 100)
        k = use.get(n); c = COL[k] if k else GREY
        if n == 1: d.rectangle((x - 24, y - 24, x + 24, y + 24), fill=(235, 235, 235), outline=c, width=4)
        else: d.ellipse((x - 24, y - 24, x + 24, y + 24), fill=(235, 235, 235), outline=c, width=6 if k else 3)
        d.text((x - d.textlength(str(n), font=FB) / 2, y - 15), str(n), fill=c, font=FB)
        pins[n] = (x, y)
    d.text((ix0 + 330, iy0 + 40), "...", fill=GREY, font=FB)
    # the wires. An odd pin is reached between two columns
    lane = {"VOUT": 980, "SDA": 1010, "SCL": 1040, "GND": 1070}
    x0, y0 = pads["VOUT"]; x2, y2 = pins[2]
    d.line([(x0, y0 + 13), (x0, lane["VOUT"]), (x2, lane["VOUT"]), (x2, y2 + 24)], fill=COL["VOUT"], width=7, joint="curve")
    d.line([(pins[2][0] + 24, y2), (pins[4][0] - 24, y2)], fill=COL["VOUT"], width=10)
    x0, y0 = pads["GND"]; x6, y6 = pins[6]
    d.line([(x0, y0 + 13), (x0, lane["GND"]), (x6, lane["GND"]), (x6, y6 + 24)], fill=COL["GND"], width=7, joint="curve")
    for k, n in (("SDA", 3), ("SCL", 5)):
        x0, y0 = pads[k]; xn, yn = pins[n]; xm = xn - 50
        d.line([(x0, y0 + 13), (x0, lane[k]), (xm, lane[k]), (xm, yn), (xn - 24, yn)], fill=COL[k], width=7, joint="curve")
    rows = [("VOUT", "VOUT to pins 2 and 4 (5 V). One wire, 24 AWG. Join the two pins with the bare wire end or with solder."),
            ("SDA", "SDA to pin 3 (GPIO 2). 28 or 30 AWG."),
            ("SCL", "SCL to pin 5 (GPIO 3). 28 or 30 AWG."),
            ("GND", "GND to pin 6 (ground). 24 AWG.")]
    y = 1120
    for k, text in rows:
        d.line([(40, y + 16), (110, y + 16)], fill=COL[k], width=8)
        d.text((130, y), text, fill=INK, font=F); y += 44
    for text in ("The four pads are round and bare, each with its name in white print. Their place here is from the maker's photo.",
                 "Pin 1 (3.3 V) stays free. Nothing else is connected.",
                 "Cut each wire %d mm long. Lay it flat on the Pi: a joint must stay under %.1f mm high." % (CUT, JOINT),
                 "Solder with the battery unplugged."):
        d.text((40, y + 10), text, fill=INK, font=F); y += 40
    for text in ("Pin numbers: shield KiCad file, X1 pads 2 and 4 on +5V, 3 on SDA, 5 on SCL, 6 on GND. They are the pins that the pogo pins",
                 "of the PiSugar touch in its normal use (its model has pogo pins at pins 2, 3, 4, 5, 6 and 39)."):
        d.text((40, y + 14), text, fill=INK, font=FS); y += 30
    im.save(os.path.join(OUT, "build-guide_9_wiring.png"))


for name, title, labels in PAGES:
    page(name, title, labels)
wiring()
print("wrote", len(PAGES) + 1, "pictures to", OUT)
