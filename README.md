# shieldXL travel case (two parts, a slider, a window, a display rest and a travel lid)

A rework of the [loopmasta shieldXL case](https://github.com/loopmasta/shieldXL-case) v55, made with FreeCAD. It is for the ShieldXL-M board 20230615 on a Raspberry Pi 4.
The outer size and the lid layout are the same. The board stack drops straight down into the tray.
Five screws through the lid clamp cover, board and tray together. A printed slider in the front wall moves the TRS MIDI type switch.
A 1 mm acrylic window protects the display. A printed rest, the corner screw and four springs of the lid hold the display still.
The nuts of the 6.35 mm jacks clamp the jacks to the back wall. A travel lid covers the knobs and the keys.

Nobody printed this version yet. Print the tray and the slider first and test the fit.

![The closed case](square-keys/view_closed.png)
![The parts](square-keys/view_exploded.png)

## Get the files

The print files are on the [releases page](https://github.com/Alejo-end/shieldxl-case/releases), one zip for each variant:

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

## Why two parts solve the ports problem

The shield has ports on the back and on the right. A closed hole on each of the two walls blocks the board on its way in.
So each hole is split at its axis. The tray carries the lower half and the cover carries the upper half.

| Wall | Split level | Reason |
|---|---|---|
| Left, front, back | 10.6 mm | The 6.35 mm jack axis is at 10.3 mm. |
| Right | 14.0 mm | The 3.5 mm jack axis is at 14.3 mm. The USB-C window stays whole in the tray. |

## Files

| File | Use |
|---|---|
| `build_snug.py` | Builds everything. The parameters are at the top. |
| `thin_check.py` | Looks for free-standing walls and fins under 0.8 mm in the built parts. It writes `thin_report.json`. |
| `square-keys/` | 19 mm square key holes, for Choc keycaps. This is the default. |
| `round-keys/` | 13 mm round key holes, for the printed caps of the upstream case. |
| `acrylic-lid/` | The cover is a ring. The acrylic top panel of the shieldXL kit closes it. |
| `battery-square-keys/` | Square keys, with a PiSugar 2 Plus and a thin LiPo inside (`BATTERY=1`). See "The battery variant". It adds `power-slider.stl` and `.step`, and the build guide pictures `build-guide_1` to `9`. |
| `battery30-square-keys/` | The same with a 7.8 mm cell, 2500 mAh (`BATTERY=1 CELL=785060`), 29.8 mm high. See "The 30 mm battery variant". |
| `.../shieldXL_snug_case.FCStd` | The FreeCAD file: tray, cover, travel lid, slider, window, the board stack and the sheet `Params`. Not in git and not in the release: it holds the jack models. Build it. |
| `.../tray.stl`, `.../cover_lid-down.stl` | Print files. The cover is already turned with the lid on the bed. |
| `.../plate_both.stl` | Both parts on one plate. |
| `.../slider.stl`, `.../slider.step` | The slider, on its flat underside. Print two, one is a spare. |
| `.../display-rest.stl`, `.../display-rest.step` | The rest under the display board. It prints flat, pegs up. |
| `.../travel-lid_top-down.stl`, `.../travel-lid.step` | The travel lid. The STL is turned with its top on the bed. |
| `.../display-window_acrylic-1mm.dxf`, `.svg` | The outline of the display window for the laser, 70.7 x 38.0 mm with 2.85 mm corners. Not in `acrylic-lid/`: there the kit panel covers the display. |
| `*/*_COREONE-PETG-fine.bgcode` | Sliced for the Prusa CORE One HF0.4 with Prusament PETG, at 0.10 mm layers (see Print). Each variant has `tray-and-cover`, `tray-only`, `cover-only`, `travel-lid`, `display-rest` and `slider-x2`. |
| `.../all-parts_COREONE-PETG-black.bgcode`, `.../all-parts_plate.stl` | Every printed part on one plate, in black. |
| `.../report.json` | The levels, the screws, the gaps and the results of the fit checks. |
| `.../view_*.png` | Pictures. `view_front.png`, `view_slider_in_wall.png`, `view_slider_cut.png` and `view_slider.png` show the slider. `view_display_rest.png` and `view_display_cut.png` show how the display is held. `view_back.png` shows the nuts. |
| `ref/` | The upstream license, the upstream drawing of the display, the license of the PiSugar model, and the slicer settings. The jack models and the PiSugar model go here too (see Sources and license). |

## What changed from the upstream case

| Item | Upstream v55 | This case |
|---|---|---|
| Board fastening | 3 screws into brass inserts, 2 screws from below | 5 countersunk screws through the lid, flush. 3 cut their thread in the tray columns, 2 go into the Pi standoffs. 4 floor screws hold the Pi at every hole. |
| Way in | The Pi goes in at an angle under the lip. The shield goes on after it. | The finished stack drops straight down. |
| 6.35 mm jack holes | 12.46 mm | 11.3 mm, for a thread 10.9 mm across. The nuts sit in a seat 1.0 mm deep. |
| Wall between the jacks | Lip tabs with snap bumps | One solid wall, 3.8 mm thick in tray and cover, 2.8 mm under the nuts. No tabs. |
| Back wall to jack bodies | 0.79 mm | 0.2 mm. The nuts close it. |
| Right wall | One slot, 52 mm long | Solid, with a USB-C window. HDMI is closed. The Pi audio jack is not used: only its barrel shows, in a 6.6 mm opening. |
| 3.5 mm jack openings | 8 mm notches | 5.6 mm holes |
| TRS MIDI type switch | Inside, no access | A slider in the front wall |
| SD card | Slot 5.7 mm high in the tray | Opening 6.0 mm high, closed above by the tray. Put the card in after the stack. |
| Display | Open hole, display loose on its cable | A 1 mm acrylic window behind a 0.8 mm bezel. A rest, a peg, the corner screw and four springs hold the display. |
| LEDs | Two open windows | One 1.2 mm pin hole for each LED |
| Snaps | 9 bumps, 45 degree ramp, pry at a corner | 4 bumps and 1 tab, 35 degree ramp, 2 slots for a coin. They only hold the cover while you drive the screws. |
| Knobs in a bag | Open | Travel lid, 17 mm room above the lid |
| Height | 26.9 mm | 27.0 mm. Every level is on a 0.2 mm layer. |
| Corners | 1 mm radius | 3 mm radius. Bottom edge 0.8 mm chamfer, top edge 0.4 mm, as the H2H case |
| Split line | Plain | A 0.3 mm V shadow line on the real split: 10.6 mm all round, 14.0 mm on the right wall, as the H2H case |
| Lid face | Plain | One flat face. `FRAME_LINE=1` adds a V groove 2.3 mm in from the edge. |
| Openings | Sharp | 0.4 mm 45 degree chamfer on the outer edge of every lid hole, every port, the nut seat, the SD opening and the slider track |
| Floor | Flat | 4 recesses for 8 mm stick-on feet, so the vents get air |

The jack positions come from the KiCad board file and from the Neutrik model of the NRJ6HF.
The nose axis is 6.5 mm below the shield. The older scripts in the folder above use 5.35 mm, and their jack positions are 0.86 mm off in X.
Their 12.3 mm holes hide that error.

## What changed on 2026-11-29

| Item | Before | Now |
|---|---|---|
| Wall between the 6.35 mm jacks | A fin 0.4 mm thick stood 1.2 mm in front of the real wall, with a trench between them. The block that brings the wall up to the jack bodies ended too early. | The block goes through to the wall: one solid wall, 3.6 mm. |
| Bridge over the USB-C window | 0.65 mm under a 3.5 mm jack hole | 1.04 mm. The window corners have a 2.0 mm radius. The largest plug (12.35 x 6.5 mm) still fits. |
| Lid screws | 3 screws M2.5 x 10 in deep wells 5.4 mm wide, 1 screw M2.5 x 16 with its head on the lid | 4 countersunk screws M2.5 x 16 (now 5, see the third round) |
| Screw holes | 2.9 mm | 2.8 mm |
| Floor screw pockets | 5.6 mm | 4.8 mm, for a 4.5 mm socket head |
| SD slot | Open to the top in the tray, closed by a tongue of the cover | Closed by the tray, with 45 degree haunches. The wall above it carries the slider. |
| Pi audio jack | A hole for a plug | Not used. `PIAUDIO=1` opens it again. |
| LED window of the shield | 9 x 3 mm, sharp | 8 x 2.4 mm, round corners, chamfer. It is clear of the slider track. |
| Lid | Plain plate | Four ribs under it, 3 mm high |
| Travel lid | Plain top | Four ribs under the top, 2.4 mm high |

## What changed in the third round on 2026-11-29

A review found these faults. Each line says what the fault was and what the case has now.

| Item | Fault | Now |
|---|---|---|
| Jack holes | 10.2 mm. The check drew the nose 9.5 mm across, but the thread in the Neutrik model is 10.87 mm. The real jacks did not fit. | 11.3 mm. Every check draws the thread 10.9 mm across, and one check uses the Neutrik model itself. |
| Lid screws | Four. The kit has a fifth at the front left corner. | Five. The fifth goes through the display corner and shield hole B into a tray column. |
| Display position | From the upstream placeholder | Moved 0.19 mm left and 0.14 mm to the front, so its holes sit on shield holes B and D |
| Screw cones | 5.1 mm at the face: the heads stood 0.2 mm proud | 5.7 mm: a 5.5 mm head sits 0.1 mm below the face |
| Key hole beside the front right screw | Its chamfer met the screw cone in a knife edge | Its right edge stands 0.4 mm in and has no chamfer: 0.39 mm of flat lid between hole and cone |
| Right corners | A slit 0.2 x 3.4 mm through the wall at each | Tray panel and cover have the same width. A check looks for every opening in the outer skin. |
| Seam on the right wall | Its two steps sat on the corner radius, with no shadow line | The steps are 2 mm in on the flat wall and have the same V line |
| Travel lid | Nothing stopped it on its way down. Its ribs left 0.05 mm. | Four corner pads stand on the lid face. The ribs press 0.1 mm into the walls. |
| Display clamp | Crush ridges 0.25 mm high | Four leaf springs with 0.4 mm preload, and the corner screw |
| Cover seat | On the tray rim and on the shield at once | On the rim. The posts stop 0.1 mm above the shield, and the screws close that. |
| Slider fork | 1.7 mm slot | 1.9 mm slot. The track stops the slider 0.05 mm before the end stop of the switch. Lead-ins on the web and on the grip. |
| Snaps | 0.02 mm at the flank that holds | 0.1 mm. All snap levels are on a 0.2 mm layer. |
| Ethernet and USB opening | Sharp, with a step in its top | One top at 22.3 mm, 0.6 mm corners, 0.4 mm chamfer |
| Small ports on the right wall | 0.4 mm chamfers that met | 0.25 mm chamfers. The 3.5 mm jack holes are 5.6 mm. |
| Nut seat | Its chamfer ended 0.1 mm above the bottom chamfer | The seat runs out through the bottom edge |
| Pi audio opening | A tongue with two slits and a ledge | The tongue follows the round opening. 0.1 mm at each side. |
| Checks | Several gaps came from the parameters, not from the shapes | Every gap is measured between shapes |
| Build | A cut that failed gave only a line of text | A cut or a fuse that fails stops the build. Cuts that remove nothing go into the report. |

Not changed: the column at the back middle screw keeps about 1 mm of wall beside its 2.2 mm hole. A jack body is 0.3 mm from it on one side, and the Pi passes 0.3 mm from it on the other.

## What changed in the second round on 2026-11-29

| Item | Before | Now |
|---|---|---|
| Lid face | A V groove around the lid | One flat face |
| Display | Loose between shield and lid | On a printed rest 3.0 mm thick, on pegs, under posts of the lid (now springs, see the third round) |
| Slider grip | Three ribs, 0.5 mm proud | One fin 1.6 mm wide, 1.2 mm proud, on a plate that is 0.3 mm proud |
| LED windows | Two open windows, 8 x 2.4 and 8 x 3 mm | Four pin holes, 1.2 mm, one for each LED |
| Jack nuts | Left off | On, in a seat 1.0 mm deep. The cover wall is as thick as the tray wall there. |
| Jack holes | 10.6 mm | 10.2 mm (now 11.3, see the third round) |

## The board stack

The case holds a finished stack: Pi 4, 11 mm standoffs, shield, display. Build it like this:

1. Use the 11 mm standoffs between the Pi and the shield, one at each Pi hole.
2. In the two Pi holes next to the 40 pin header, put an M2.5 x 6 screw from above through the shield into the standoff. Put no screw from below: the floor screws take that place.
3. Leave the two other standoffs without screws. The lid screws go into them from above.
4. Leave four shield holes empty: back left, back middle (next to the Ethernet socket), left middle and front left.
5. Remove the 8 mm standoffs and the long corner screw of the acrylic panel build.
6. Remove the nuts of the 6.35 mm jacks and keep them. They go on again at the end.
7. Take the SD card out. Put it in again after the stack is in the tray.
8. Take the display off its spacers or its tape. It stays on its cable and goes onto the printed rest.

## Screws

All screws are M2.5. M2 screws do not work: they are loose in the 2.8 mm holes and do not thread into the M2.5 standoffs. The design uses no nuts and no washers.

| Place | Count | Screw | Head | Goes into |
|---|---|---|---|---|
| Lid, back left, back middle and front left | 3 | M2.5 x 16 | Countersunk, 90 degrees (ISO 14581 or ISO 7046) | A 2.2 mm hole in a tray column. The screw cuts its own thread, 5.9 mm deep. The front left one also passes the display corner and the display rest. |
| Lid, right middle and front right | 2 | M2.5 x 16 | The same | The Pi standoff, 5.9 mm deep |
| Floor, all four Pi holes | 4 | M2.5 x 6 | Socket head cap, 4.5 x 2.5 mm (ISO 4762) | Through a boss in the floor and the Pi into the standoff, 2.8 mm deep |
| Shield, the two holes next to the 40 pin header | 2 | M2.5 x 6 | Pan or socket head, up to 5.2 mm wide and 2.0 mm high | The standoff, from above |
| Between Pi and shield | 4 | Standoff M2.5 x 11 | Female to female | |

To buy: 5 countersunk screws M2.5 x 16 and 6 screws M2.5 x 6 with a socket head. If the kit has no standoffs, also buy 4.

| Hole | Size | Rule |
|---|---|---|
| Clearance hole in lid posts, floor bosses | 2.8 mm | 2.7 to 2.8 |
| Thread-cutting hole in the tray columns | 2.2 mm, 9.0 mm deep | 2.1 to 2.2 |
| Cone for the lid screws | 5.7 mm at the face, 90 degrees | The cone of an M2.5 countersunk head is 5.5 mm at its top. It sits 0.1 mm below the face. |
| Pocket for the floor screws | 4.8 mm wide, 2.6 mm deep | Head 4.5 + 0.3, head 2.5 + 0.1 |

The lid screws are countersunk because of the front right one. It is 2.84 mm from the key hole beside it. A 4.8 mm pocket for a socket head leaves a wall of 0.44 mm there. The cone and a key hole edge 0.4 mm in leave 0.39 mm of flat lid between them. The wall grows to 1.8 mm at the foot of the cone. So all five lid screws have the same flush head.

Checked against the stack:

| Screw | Head | Tip | Margin |
|---|---|---|---|
| Lid screw in a column | 26.9 mm, the lid face is at 27.0 | 10.9 mm | The hole ends at 7.8 mm: 3.1 mm spare |
| Lid screw in a standoff | 26.9 mm | 10.9 mm | The floor screw ends at 8.6 mm: 2.3 mm between the tips |
| Floor screw | Seat at 2.6 mm, head end at 0.1 mm | 8.6 mm | |
| Shield screw | On the shield, at 18.4 mm | 12.4 mm | 3.8 mm to the floor screw |

M2.5 x 14 also works for the lid: 3.9 mm of thread. M2.5 x 12 is too short. Do not use M2.5 x 8 in the floor: its tip comes 0.3 mm from the lid screw.

Drive each column screw slowly the first time, so it cuts a clean thread. Do not tighten hard: the cone can split the lid.
`INSERT=1` gives 3.2 mm holes for brass inserts M2.5 x 3.5 x 4, as upstream. But a jack body and the Pi edge leave only about 0.3 mm of wall beside a 4 mm insert.

## The slider for the TRS MIDI type

MIDI OUT of the shield has a switch for TRS type A or B. It is S1, an E-Switch EG1390B, on the underside of the shield near the front edge.
The front edge is the edge with the SD card, opposite to the 6.35 mm jacks. The knob points down, 4 mm in from the board edge, and travels 1.5 mm.
Before, you had to open the case to reach it.

![The slider in the wall](square-keys/view_slider_in_wall.png)
![A cut through the slider](square-keys/view_slider_cut.png)

The slider follows the H2H case. The grip is a plate 8 mm long with 1 mm corners and a 0.25 mm chamfer, 0.3 mm proud of the wall. One fin stands in its middle: 1.6 mm wide, round at its end, 1.2 mm proud of the wall. A finger tip or a nail pushes it. The track has a chamfered edge.
A flange behind the wall is longer than the track, so the slider cannot come out. `build_shell.py` of the H2H case holds its slider the same way.

| Part of the slider | Size | Where it runs |
|---|---|---|
| Grip | 8.0 x 2.6 mm, 1.15 mm deep, and the fin | In a recess 9.9 x 3.0 mm, 1.0 mm deep, in the outer half of the wall |
| Neck | 6.0 x 1.6 mm | In a slot 7.9 x 2.0 mm through the inner half of the wall |
| Flange | 11.0 x 2.8 mm, 1.05 mm thick | Behind the wall |
| Fork | 4.3 mm wide, with a 1.9 mm slot for the 1.5 mm knob | Under the switch, 0.7 mm above the Pi's display connector |

The inner half of the wall is a web 1.0 mm thick between grip and flange. It holds the slider against a pull and against a push, so a push never loads the switch.
The cover gives the top and the sides of the track. A sill on the rim of the tray, 1.2 mm high, gives the floor.
The gap is 0.2 mm on each side along the track and 0.2 mm above and below. Between the web and the grip or the flange it is 0.15 mm. `SL_C=0.15` makes the track tighter.

No rail stands on the inside of the wall. There is no room for one: the shield edge is 0.46 mm from the wall, and the cover has to pass it on its way down. The web in the wall does that work.

Print: on its flat underside, as it sits in the case. Every part of it goes straight up from the bed, so it needs no support. An orange slider on a dark case matches the H2H case.

The fin is below the travel lid, which grips only the top 7 mm of the case.

## The display window

A green acrylic window, 1 mm thick, protects the display. It goes into a pocket on the inside of the lid and is glued against a bezel.

| Item | Size |
|---|---|
| Acrylic | 70.7 x 38.0 mm, corner radius 2.85 mm, 1.0 mm thick |
| Pocket | 71.0 x 38.3 mm, corner radius 3.0 mm, 1.2 mm deep, cut from below |
| Gap for the laser | 0.15 mm on each side |
| Opening in the lid | 67.0 x 34.3 mm, corner radius 1.0 mm, 0.4 mm chamfer |
| Glue ledge | 2.0 mm wide all round, about 420 mm2 |
| Bezel | 0.8 mm thick. The window is 0.85 mm below the lid face. |
| Window to display | 0.35 mm. Lid to display stays 0.20 mm. |

Why 1 mm:

- The lid is 2.0 mm thick and the display is 0.2 mm below it. So the window has to fit inside the lid. 1 mm leaves a 0.8 mm bezel. A 2 mm or 3 mm window needs a lid that is 1 or 2 mm higher.
- The pocket opens to the inside. The cover prints with its lid face on the bed, so the pocket prints with no bridge and no support. A pocket in the lid face for a flush window has a ledge that prints in the air.
- The bezel hides the glue and the laser edge. No glue line shows. The recess of 0.85 mm keeps keys and coins off the acrylic.
- Stiffness: the window is held on all four sides and the display is 0.35 mm behind it. It cannot bend far.
- Stock: 3 mm is the common size for coloured acrylic. Transparent green in 1 mm is rarer, so check your shop first. If you find none, cut clear 1 mm acrylic and put a green filter film behind it.

The pocket corner (3.0 mm) is the opening corner (1.0 mm) plus the ledge (2.0 mm), so the two corners are concentric. 3.0 mm is also the corner radius of the case.

To fit it:

1. Peel the film.
2. Put four small drops of clear glue for acrylic, or of UV glue, on the ledge.
3. Lay the window in from the inside and press it against the bezel.

Do not use thin superglue: its fumes fog acrylic.

`GLASS=0` builds the lid without the pocket.

## The display

The display is a Newhaven NHD-2.7-12864. Its board is 82 x 47.5 mm with four 2.5 mm holes. Only its cable ties it to the shield.
The case holds it with these parts:

| Part | What it does |
|---|---|
| Display rest (`display-rest.stl`) | A printed frame 3.0 mm thick between the shield and the display board. It lies under the left, front and back edge of the board. |
| One tray pin | It comes up through shield hole D (left middle) into a blind hole of the rest. With the corner screw at hole B, the rest cannot move. |
| One peg on the rest | 2.3 mm, in the left middle hole of the display (2.5 mm). With the corner screw, the display cannot move sideways. |
| Corner screw | The front left lid screw passes the lid, the display hole, the rest and shield hole B, and cuts its thread in a tray column. A web of the lid presses the display corner onto the rest. |
| Four springs under the lid | Each is a beam 0.6 mm thick and 14 mm long between two posts, with a foot in its middle. The feet press on the display board beside the glass, two on the left strip and two on the back strip. The board bends each beam 0.4 mm. |

![The display rest on the shield](square-keys/view_display_rest.png)

Nothing of the case touches the glass. The springs and the web stay 0.5 mm from it sideways. The lid stays 0.2 mm above it.

Why only one screw: the holes of the display are 1.4 mm from the glass. An M2.5 pan head is 5 mm wide and an M2 head is 3.8 mm wide. Both land on the glass. The corner screw has its head in the lid, so only its shank passes the display. By the model the shank is 0.15 mm from the glass: look at this on your display before you drive it.

The springs are printed as bridges, lid down. They are 0.6 mm thick on purpose, so `thin_check.py` lists them. If the cover does not close on the display, set `DISP_PRELOAD=0.2`. If the display can still move, set `DISP_PRELOAD=0.6`, or put a pad of soft foam 1 mm thick under each foot.
`DISPLAY=0` builds the case without the rest, the pin and the springs.

With the acrylic panel there are no springs. The rest is the same, but the panel screw passes through it at hole B. Put a strip of soft foam, 3 mm thick and 4 mm wide, on the left and the back edge of the display board. The panel presses it to 2.6 mm.

## The LEDs

Each LED has its own pin hole, 1.2 mm wide, with a 0.3 mm chamfer outside and a funnel that opens to 4 mm inside. The funnel lets the hole see an LED that is not exactly behind it.

| LED | Hole at X, Z | From | How sure |
|---|---|---|---|
| Shield D1, red | 27.43, 16.4 | KiCad board file | Sure in X. The LED is on the underside of the shield, 2.3 mm behind the edge, and shines down: you see its glow, not the LED. |
| Shield D2, blue | 31.57, 16.4 | KiCad board file | The same |
| Pi, left | 51.15, 6.4 | The Pi 4 model in the shieldXL repository | Medium. The model is not from Raspberry Pi. The LEDs are 2.5 to 3.7 mm behind the board edge. |
| Pi, right | 57.45, 6.4 | The same | Medium. The upstream window was at 52 to 60, so this one agrees and the left one is 0.9 mm outside it. |

X is from the centre of the case, Z from the outer bottom. A thin printed wall in place of a hole needs a light filament. It stays dark in black PETG, so the case has holes.

## The nuts of the 6.35 mm jacks

The jacks are Neutrik NRJ6HF, with a plastic nose 7.9 mm long. The kit has four nuts for them: Neutrik NRJ-NUT-B, black plastic, 15 mm across flats, 4.75 mm thick.
The metal nut NRJ-NUT-MN (3/8 inch, 32 UNEF, 12.7 mm across flats) is for jacks with a metal nose. Neutrik lists it for those only, so do not use it here.

| Item | mm |
|---|---|
| Nose past the jack body | 7.9 |
| Jack body to the wall | 0.2 |
| Wall under the nut | 2.79 |
| Thread of the nose, in the Neutrik model | 10.87 across, to 8.2 mm from the jack |
| Hole | 11.3 |
| Nose past the seat | 4.91 |
| Nut | 4.75. It has thread on 4.2 mm of its length. The tip of the nose, 8.9 mm across, fills the rest. |
| Seat | 1.0 deep, 68.4 x 18 mm, 3 mm corners, 0.4 mm chamfer. One seat for all four nuts. |
| Nut to nut, flat to flat | 1.78 |

A 15 mm nut needs 17.4 mm to turn and the jacks are 16.8 mm apart. So the four nuts share one seat, and each nut ends with two flats upright.
The nut stands 3.75 mm out of the wall. A seat deep enough to hide it leaves no wall.
The hole is split between tray and cover, and the nuts clamp both halves. The cover wall is 3.8 mm thick around the jacks, as the tray wall.

No washer is needed: the nut bears on a ring of wall 1.85 mm wide. A round dress nut is not known for the plastic nose, so the kit nut is the right one.
Turn the nuts by hand until they touch, then a quarter turn. They pull the jacks 0.2 mm to the wall. More force loads the solder joints.
`NUTS=0` builds the wall without the seat.

## With the acrylic panel of the kit

`acrylic-lid/` uses your 138 x 92 panel as the lid. The printed cover is then a ring, 12 cm3 of plastic, and the case is 28.0 mm high with a 3 mm panel.
The panel screws are the four holes it already has. Each one needs an M2.5 x 16 screw with a pan head or a socket head. These heads stand on the panel.

| Panel hole | Goes into |
|---|---|
| Back left | The tray column (the screw cuts its thread) |
| Front left, through the display corner | A second tray column |
| Right middle and front right | The Pi standoffs |

The 8 mm standoffs of the kit are not used. The panel rests on the ring and on four posts, 6.6 mm above the shield.
The slider is the same. The panel covers the display, so there is no window.

## Print

- Printer: Prusa CORE One with the HF0.4 nozzle, the same machine as the H2H case. The enclosure keeps the chamber warm, so the long walls do not warp.
- Material: Prusament PETG. PLA softens near 60 C, and the Pi gets that warm. Prusament ASA also works in the CORE One and gives a matte finish that hides layer lines best. Slice it again with the ASA profile.
- Settings: `ref/prusaslicer_COREONE-HF0.4_PETG_fine.ini` (the changes alone: `ref/prusaslicer_COREONE-HF0.4_PETG_fine-overrides.ini`). It is "0.15mm BALANCED @COREONE HF0.4" with 0.10 mm layers, so every 0.2 mm level of the case lands on a layer. It also has 4 perimeters, outer walls at 60 mm/s, seams at the back with scarf joints, and gyroid infill 20 %.
- No supports. PrusaSlicer 2.9.4 reports no stability warning for any file.
- Tray: floor on the bed. Cover: lid on the bed, so the visible face is the print sheet's face. Travel lid: top on the bed. Slider: underside on the bed. Display rest: flat, pegs up. Each part keeps its back wall, the jack side, at the back of the plate, where the seams go.
- A smooth PEI sheet gives a gloss lid, a textured sheet gives a matte grain. Clean the sheet with dish soap first, because a fingerprint shows on the lid.

| File (square keys) | Time | Filament |
|---|---|---|
| `tray-and-cover_COREONE-PETG-fine.bgcode` | 6 h 13 min | 82 g |
| `tray-only_COREONE-PETG-fine.bgcode` | 3 h 17 min | 43 g |
| `cover-only_COREONE-PETG-fine.bgcode` | 2 h 55 min | 39 g |
| `travel-lid_COREONE-PETG-fine.bgcode` | 3 h 31 min | 53 g |
| `display-rest_COREONE-PETG-fine.bgcode` | 12 min | 2.7 g |
| `slider-x2_COREONE-PETG-fine.bgcode` (two sliders) | 5 min | 0.3 g |
| `all-parts_COREONE-PETG-black.bgcode` (everything on one plate) | 10 h 00 min | 138 g |

`all-parts_COREONE-PETG-black.bgcode` has tray, cover, travel lid, display rest and two sliders on one plate, 240 x 210 mm on the 250 x 220 mm bed. The filament colour is set to black, for Prusament PETG Jet Black. The settings are the same and there are no supports.
The travel lid is turned a quarter turn on this plate to fit, so its seam is on a short side. `all-parts_plate.stl` is the plate it was sliced from.

| Variant | Time | Filament |
|---|---|---|
| `square-keys/all-parts_COREONE-PETG-black.bgcode` | 10 h 00 min | 138 g |
| `round-keys/all-parts_COREONE-PETG-black.bgcode` | 10 h 02 min | 139 g |
| `acrylic-lid/all-parts_COREONE-PETG-black.bgcode` | 8 h 34 min | 115 g |

The case set has the tray, the cover, the display rest and two sliders on one plate, without the travel lid. Each set is a PrusaSlicer project (`.3mf`) with the settings in it, and the same plate sliced as `.bgcode`. Each part is its own object, in its print turn, with its back wall at the back of the plate.

| File (square keys) | Printer | Time | Filament |
|---|---|---|---|
| `case-set_COREONE-PETG-black.3mf`, `.bgcode` | Prusa CORE One HF0.4 | 6 h 28 min | 84 g |
| `case-set_XL-PETG-black.3mf`, `.bgcode` | Original Prusa XL Input Shaper, 0.4 nozzle, one tool | 7 h 09 min | 84 g |

The XL file uses `ref/prusaslicer_XLIS-0.4_PETG_fine.ini`: "0.15mm STRUCTURAL @XLIS 0.4" and "Prusament PETG @XL" with the same changes as the CORE One file. A multi tool XL prints it with tool 1.

To slice again after a change:

```sh
PS="/Applications/Original Prusa Drivers/PrusaSlicer.app/Contents/MacOS/PrusaSlicer"
"$PS" --load ref/prusaslicer_COREONE-HF0.4_PETG_fine.ini --export-gcode -o square-keys/tray-and-cover_COREONE-PETG-fine.bgcode square-keys/plate_both.stl
"$PS" --load ref/prusaslicer_COREONE-HF0.4_PETG_fine.ini --duplicate 2 --export-gcode -o square-keys/slider-x2_COREONE-PETG-fine.bgcode square-keys/slider.stl
```

## Industrial printing (JLC3DP, MJF nylon)

`JLC=1` builds a set for printing in nylon, in the folder `jlc-square-keys/`. It does not change the other folders.
The checker of JLC3DP found thin walls on the top face of the FDM cover. In this set every wall is 1.0 mm or more, and 1.2 mm on the lid face.

```sh
JLC=1 /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd build_snug.py
OUT=jlc-square-keys THIN=1.0 /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd thin_check.py
```

| Item | FDM set | JLC set |
|---|---|---|
| Lid | 2.0 mm | 2.4 mm |
| Height | 27.0 mm | 27.4 mm. The lid underside stays at 25.0 mm, so the display has the same room. |
| Bezel over the window pocket | 0.8 mm | 1.2 mm. The pocket is still 1.2 mm deep, for the same 1 mm acrylic. |
| Lid screws | 5 | 4. There is no screw at the front right: its cone leaves 0.4 mm of lid beside the key hole, and the keycap leaves no room to move the hole. A short screw holds the shield on that standoff. `FR_SCREW=1` puts the lid screw back. |
| Third key hole | Right edge 0.4 mm in, no chamfer there | Full 19 mm with its chamfer, as the other two |
| Display springs | Four beams 0.6 mm thick, 14 mm span | Two beams 1.0 mm thick, 30 mm span, 0.4 mm preload. In PA12 that is about 1.4 N and 9 MPa in each beam. |
| Chamfers on the small ports of the right wall | 0.25 mm | None. The bridge over the USB-C window is 1.14 mm at the face. |
| Tongue on the right wall | 0.9 mm, in a rebate that leaves 0.9 mm of cover wall | None |
| Coin slots | 1.2 mm deep, 0.8 mm of wall behind | 1.0 mm deep, 1.0 mm of wall behind |
| LED holes | 1.2 mm, 0.8 mm of wall round the funnel | 1.5 mm, 1.0 mm of wall |
| Pi audio tongue | Shoulders 0.94 mm | Shoulders 1.17 mm |
| Slider gap | 0.20 mm on each side | 0.25 mm |
| Holes for the thread of the lid screws | 2.2 mm | 2.3 mm |

Screws for the JLC set: 4 countersunk M2.5 x 16 for the lid and 4 M2.5 x 6 with a socket head for the floor. Also 3 M2.5 x 6 on the shield and 4 standoffs M2.5 x 11. The tip of a lid screw is at 11.3 mm, with 5.5 mm of thread.

Files to send: `tray.step`, `cover.step`, `travel-lid.step`, `slider.step`, `display-rest.step`, or the STL files beside them.

Still under 1.0 mm in this set:

- The column of the back middle screw has 0.93 mm of wall on one side of its 2.3 mm hole. It cannot be wider (see the third round).
- Chamfers and the V of the shadow line end in an edge, as every chamfer does.
- The snap bumps are 0.5 mm high. They are bumps on a thick lip, not walls.

`thin_check.py` with a limit of 1.0 mm finds nothing in the five parts. It sees walls and fins that stand free, not a thin web between two thick bodies. The checker of JLC3DP can judge differently, so run the files through it again.
Nobody tested the fits in nylon. MJF parts differ by about 0.2 to 0.3 mm, so the snaps, the slider and the display springs can need a second try.

## Assemble and open

1. Glue the window into the cover and let the glue set.
2. Lower the stack into the tray, with the display lifted on its cable. The jack noses go into their saddles and the two pins go into the shield.
3. Drive the four floor screws. Push the SD card in.
4. Put the display rest on the two pins, pegs up. Lay the display on it, with its two left holes on the pegs.
5. Look at the knob of the switch under the front edge of the shield. Push the slider in from the front, over the sill, with its fork around the knob and its grip out. Pull it lightly outward while the cover comes down.
6. Put the cover on. Its wall goes down between the grip and the flange of the slider. Press along the left and the front until it clicks.
7. Drive the five lid screws. Look that the front left one goes through the hole of the display.
8. Screw the four nuts onto the jacks by hand. End with two flats of each nut upright.
9. Push on the knobs and the keycaps. For travel, press the travel lid over the top.

To open the case, remove the four nuts and the five lid screws. Then put a small coin or a pick into the slot on the left wall and turn it. Lift the cover, then pull the slider out to the front.

## Change a value

```sh
SNAP=0.25 /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd build_snug.py
KEYS=round /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd build_snug.py
OUT=square-keys /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd thin_check.py
```

A run takes about one minute, and the checks and pictures two more. `PICS=fine` draws the pictures with the real jack models and takes about eight minutes more. `thin_check.py` takes about three minutes.

| If | Then |
|---|---|
| The cover is hard to open | `SNAP=0.25`, or `SNAP_OUT=1.0` |
| The cover is loose | `SNAP=0.35` |
| The shield does not go onto the pins | `PIN_CLR=0.3` |
| A jack nose binds in its saddle | `JACK_R=5.3` |
| The slider binds | `SL_C=0.25` |
| The slider rattles | `SL_C=0.15` |
| You want no slider, and the SD slot open to the top again | `SLIDER=0` |
| You want no window pocket | `GLASS=0` |
| The cover does not close on the display | `DISP_PRELOAD=0.2` |
| The display can move | `DISP_PRELOAD=0.6` |
| You leave the jack nuts off | `NUTS=0` |
| You want the groove around the lid | `FRAME_LINE=1` |
| You use the Pi audio jack | `PIAUDIO=1` |
| The travel lid is too low for your knobs | `KNOB_H=20` |
| You want the HDMI windows | `HDMI=1` |
| The board moves up and down | `HOLD_GAP=0` |
| The travel lid is too tight or too loose | `TL_GRIP=0.05` or `TL_GRIP=0.15` |
| You want no fifth screw | `CORNER=0` |
| You want no ribs | `RIBS=0` |
| You want the battery variant | `BATTERY=1` |
| You want the battery variant for a 7.8 mm cell, 2500 mAh | `BATTERY=1 CELL=785060` (29.8 mm high) |
| Your battery is another size | `BATT_L`, `BATT_W`, `BATT_T` (the build stops and says what fits) |
| You want the Pi higher or lower than the build finds | `PI_LIFT`, in steps of 0.2 (the battery variants find the smallest value themselves) |
| Your PiSugar PCB or its parts measure other than 1.6 and 3.5 | `PS_PCB`, `PS_COMP` |
| The power switch travels another distance | `PSW_TRAVEL` |

## Checked in the model

- Tray, cover, travel lid, slider and display rest are one valid solid each. When the case is closed, they do not overlap.
- On its way down, the stack does not touch the tray. On its way down, the cover does not touch the stack, the tray, the slider or the display rest. Each check uses 19 heights. The SD card, the floor screws and the nuts are left out, because they go in later. The cover is checked without the feet of its display springs.
- The display rest touches nothing but the shield it lies on and the display board on it. The feet of the four springs stand 0.4 mm inside the display board in the model: that is the preload. The fit checks use a cover without the feet. If the display lifts 0.3 mm, the cover stops it.
- The outer skin is closed. A check takes a shell 0.5 to 0.9 mm under the outer faces and lists what tray, cover and window leave open. Every opening has a name (ports, holes, track, slots, vents). None is without a name.
- The Neutrik model of the jack, with its thread, does not touch tray or cover.
- The travel lid stands on the lid face: pushed down 0.3 mm it runs into it. Its ribs press 0.1 mm into the walls.
- The nuts do not overlap the case. With two flats upright, a corner of each nut points up. It ends 1.04 mm under the rim of the travel lid. For that, the travel lid grips the top 7 mm of the case, not 8.
- On its way in from the front, the slider does not touch the tray or the stack, at both ends of its travel. In the closed case it touches nothing.
- The track holds the slider: a move of 0.4 mm out, in, up, down or past the end of the track runs into the case.
- If the cover lifts 0.5 mm, the snaps bite. If the board lifts 0.3 mm, the cover stops it.
- The travel lid does not touch the knobs, the keys, the slider, the window or the case.
- The window does not touch the cover or the display.
- `thin_check.py` finds no free-standing wall or fin under 0.8 mm in tray, travel lid, slider and display rest. In the cover it lists only the four display springs, which are 0.6 mm on purpose. The check finds fins and walls that stand free. It does not see a thin web between two thick bodies or a thin skin on a thick body: those are in the list below.
- PrusaSlicer finds the meshes closed and asks for no supports.

| Gap | mm |
|---|---|
| Thread of the 6.35 mm jack to its hole, on the radius | 0.20 |
| Jack bodies to the back wall | 0.20 |
| 3.5 mm jack nose to its hole, on the radius | 0.30 |
| Locating pin to its hole, on the radius | 0.20 |
| Pi board to the tray | 0 on the four bosses, 0.30 elsewhere |
| USB and Ethernet sockets to their opening | 0.21 in the tray, 0.33 in the cover |
| Cover posts to the shield | 0.10 |
| Barrel of the Pi audio jack to its opening, on the radius | 0.30 |
| Encoder bodies to the lid | 0.10 |
| Display glass to the lid | 0.20 |
| Display glass to the window | 0.35 |
| Lid springs and web to the glass, sideways | 0.50 |
| Peg of the rest in the display hole, on the radius | 0.10 |
| Tray pin in the rest, on the radius | 0.10 |
| Shield edge to the cover walls: left, right, front | 0.98, 0.53, 0.46 |
| Slider to the cover, to the tray | 0.15, 0.20 |
| Slider to the switch body above it | 0.50 |
| Knob in the fork, on each side | 0.10 |

Ribs: four under the lid, 1.6 mm wide and 3 mm high. One runs along the back from the left wall. One runs from the back wall along the display. One runs to the screw post on the right. One runs down to the display.
They pass 3.6 mm above the shield, 2.7 mm above the Ethernet socket, and 0.6 mm beside the display.
Four under the top of the travel lid, 1.6 mm wide and 2.4 mm high. They pass at least 11 mm from each encoder axis, so knobs up to 20 mm wide keep the full 17 mm.

## Not checked on real parts

- The display. Its size, its holes and its glass come from the upstream placeholder, not from your module. Measure the board (82 x 47.5) and the holes (77 x 42.5, 2.5 mm). Also measure the glass to the left and the back edge (3.9 and 4.5 in the model). Parts on the underside of the board can also sit where the rest is: its bars are 4.2 and 3.6 mm wide.
- The LED holes of the Pi. If a hole is dark, tell me which one and how far off it is.
- The jack nose. I did not find its thread or its threaded length in a data sheet. The nut has to start on the nose 3.0 mm from the jack body.
- The switch S1. Its place comes from the KiCad board file and its size from the E-Switch data sheet. I did not see your board. Before you close the case, check that the knob sits in the fork and that the slider moves it to both ends.
- The Pi's display connector under the fork. The model says it is 5.5 mm high. The fork passes 0.7 mm above it.
- The slider fit. 0.2 mm is a start value for PETG. Print the slider and the two halves of the case, then set `SL_C`.
- The thread of an M2.5 screw in a 2.2 mm printed hole. Printed holes come out about 0.1 mm small. If a screw is too hard to drive, drill the hole to 2.2 mm.
- The head of your countersunk screws. The cone is for a head of 4.7 to 5.0 mm. A wider head stands proud.
- The bridge over the SD opening, 12 mm long. PrusaSlicer gives no warning, but look at its underside on the first tray.
- The lid between the front right screw and the key hole beside it (square keys). It is 0.3 mm wide at the face and 1.4 mm at the foot of the cone.
- The bridge over the USB-C window. It is now 1.04 mm, but at the outer face the two chamfers leave 0.24 mm between window and jack hole.
- The Pi audio jack. The model says its barrel ends 0.5 mm inside the outer face. If yours is longer, it stands out of the wall.
- The 1 mm acrylic. Sheets differ by about 0.1 mm. The pocket has 0.15 mm spare in depth.
- The jack hole. It is 11.3 mm for the 10.87 mm thread of the Neutrik model. I did not measure your jacks.
- The corner screw. By the model, its shank passes 0.15 mm from the glass of the display. The hole of the display is 2.5 mm for a 2.5 mm screw. The kit does the same, but look before you drive it.
- The four display springs. Each prints as a bridge 14 mm long. PETG also creeps, so the force gets less with time. If the display rattles later, add the foam pads.
- The column of the back middle screw. It has about 1 mm of wall beside the hole. Drive that screw with care.
- How far the USB-C socket stands past the Pi edge. The model says 1.0 mm, and the wall has room for 1.5 mm.
- The display position and height. They come from the upstream placeholder.
- The acrylic panel. Its holes come from the kit drawing, 19 mm key holes and four 3 mm screw holes. I did not measure your panel.
- The grip of the travel lid. Its eight ribs press 0.1 mm into the case. If the lid is too tight, file them or set `TL_GRIP=0.05`.
- The height of your knobs. The travel lid has 17 mm above the lid.

## The battery variant (`battery-square-keys/`)

`BATTERY=1` builds the same case, 138 x 92 x 27.0 mm, with a PiSugar 2 Plus power board and a thin LiPo inside. It writes to `battery-square-keys/` and changes no other folder.

```sh
BATTERY=1 /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd build_snug.py
python3 guide_labels.py
OUT=battery-square-keys PARTS=Tray,Cover,Travel_lid,Slider,Display_rest,Power_slider /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd thin_check.py
```

Nobody printed or fitted this variant yet.

**Read "The battery: what is safe" before you buy a battery.** The case is ready to print. The battery is the open point: no 5 mm cell that I could find is inside its own ratings on this board without a condition.

**Look at your PiSugar before you print.** Count the slide switches on the edge with the USB-C socket. This case is for the board with one slide switch (ON/OFF), a tap button and an activate button. That is the board in the maker's model and in the first photo of the maker's page. The second photo of the same page shows an older board (print `472215G_Y36-200310`) with a second switch named Turbo and four LEDs on the far edge. On that board the buttons and the switch sit in other places, and this case does not fit it.

### Build guide

Tools: a soldering iron, a multimeter, a driver for your screws, side cutters, a paper clip.

Do the steps in this order. Each picture has numbers, and the list under it says what each number is.

**Before you start.** Set the PiSugar switch to OFF. Do not plug the battery in yet.

**Step 1. Solder the four wires.** Do this on the table, with the battery unplugged. Cut four wires 130 mm long. Solder one end of each to a pad of the PiSugar: VOUT, SDA, SCL, GND. The pads are on the parts side, and each has its name in white print. Lead the wires away toward the long edge with the two rows of holes. Solder the other ends to the solder points of the 40 pin header on the underside of the Pi, as in the drawing. Lay each wire flat on the Pi, pointing to the near long edge of the Pi. Keep each joint under 2.0 mm high: the Pi sits 2.4 mm above the floor.

![The wiring](battery-square-keys/build-guide_9_wiring.png)

**Step 2. Look at the empty tray.** Put the power slider into its recess from above, grip out. Stick two strips of thin double sided tape on the floor of the bay.

![The empty tray](battery-square-keys/build-guide_1_tray.png)

**Step 3. Put the battery in.** The end with the leads goes to the left. Press it onto the tape. Nothing clips it and nothing presses on it. Fold the leads into the room left of the battery.

![The battery](battery-square-keys/build-guide_2_battery.png)

**Step 4. Check the polarity, then plug the battery in.** Sellers wire this plug both ways. Set a multimeter to continuity. Touch the pad GND of the PiSugar and each of the two pins in its battery header: the pin that beeps is minus. The black lead of the battery must go to that pin, and the red lead to the other, which may have a `+` printed beside it. If the leads are the wrong way round, do not plug it in: swap the two contacts in the plug housing. Then hold the PiSugar over the bay, parts side down, and push the plug into the header.

**Step 5. Lay the PiSugar down.** Move the slider and the switch to the same end. Lower the board so that the knob of the switch goes into the fork of the slider, and the pin of the tray goes into the nut at the front left. Lead the four wires out under the back edge of the board, over the battery, to the right. Drive the two M2.5 x 8 screws until they stop. Do not force them.

![Where the wires run](battery-square-keys/build-guide_3_wires.png)
![The board in the tray](battery-square-keys/build-guide_4_board.png)

**Step 6. Lower the Pi and the shield.** Lay the wires into the lane, one above the other. Lower the stack straight down. The wire ends lie flat on the floor under the Pi. Go on with the normal assembly: floor screws, SD card, cover, lid screws.

![The Pi in the tray](battery-square-keys/build-guide_5_pi.png)

**Step 7. Wake the board.** The power chip sleeps after a battery was plugged in or ran empty. Plug a charger into the USB-C window of the PiSugar. Push a paper clip into the small hole in the underside, about 10 mm deep, until you feel the button. Hold it 2 s. Then slide the power slider to ON.

![The front wall](battery-square-keys/build-guide_6_front.png)
![The underside](battery-square-keys/build-guide_7_bottom.png)

**Step 8. Test before you trust it.** Run `i2cdetect -y 1` on the norns. You must see 32, 48 and 75. Then do the two tests in "The battery: what is safe".

The stack, cut through the middle of the bay:

![A cut through the battery bay](battery-square-keys/build-guide_8_cut.png)

### Shopping list

| Part | Number | Note |
|---|---|---|
| PiSugar 2 Plus, the board alone or the kit | 1 | The kit has a 5000 mAh battery, 10 x 55 x 67 mm (maker's page). That battery does not fit this case. Maker's shop: <https://www.pisugar.com/products/pisugar2-plus-5000-mah-raspberry-pi-ups>, 45.99 USD on 2026-11-30 |
| Battery | 1 | See the next section |
| Screw M2.5 x 8, button head (ISO 7380) or pan head, head 1.3 mm high or less | 2 | For the PiSugar. The four screws in the PiSugar kit are M2.5 (maker's page). I could not find their length |
| Silicone wire 24 AWG, red and black | 150 mm each | VOUT and GND |
| Silicone wire 28 or 30 AWG, two colours | 150 mm each | SDA and SCL |
| Double sided tape, 0.2 mm or thinner | 2 strips of 10 x 50 mm | Under the battery |
| Heat shrink tube 1.5 mm | 4 pieces of 5 mm | Only if you join wires. The joints on the pads and pins need none |
| Paper clip, 1.0 mm wire | 1 | For the tap button and the activate button |

### The battery: what is safe

The board is made for a 5000 mAh pack. A 5 mm cell that fits this case has about 2000 mAh. Two numbers decide if a cell is safe: the current the charger puts in, and the current the load takes out.

**The charger.** The power chip is an Injoinic IP5312 (maker's page). Its data sheet (V1.0, page 6, row "充电电流 ICHRG") gives the charge current at the battery for a 5 V input: 2.1 A typical, 2.3 A maximum. Page 7 says the same in words: at a 5 V input the charge current is set to 2 A. The data sheet names no pin and no resistor that sets it lower, and the PiSugar software has no setting for it. The chip lowers the current when the charger cannot give more (page 7: it "adapts to adapters of different load capability").

**The load.** A norns on a Pi 4 takes roughly 5 to 6 W. That figure is an estimate, not a measurement of your unit. The battery current is I = P / (efficiency x cell voltage). The data sheet says "up to 96 %". I use 87 %, an assumption on the safe side.

| Output | Cell at 3.7 V | Cell at 3.3 V | Cell at 3.0 V (the chip's lowest) |
|---|---|---|---|
| 5 W | 1.55 A | 1.74 A | 1.92 A |
| 6 W | 1.86 A | 2.09 A | 2.30 A |
| 15.5 W, the board's limit of 5 V 3.1 A (data sheet page 6) | 4.82 A | 5.40 A | 5.94 A |

USB devices on the Pi add to this: a device that takes 0.5 A at 5 V adds 2.5 W, about 0.8 A at the cell.

**What the cells are rated for.** Every value below is from the page or data sheet named. "Not stated" means the page does not say.

| Cell | Stated size | Fits the bay (61.5 x 51.0 x 5.5 max) | Max discharge | Max charge | Protection board | Plug | Verdict |
|---|---|---|---|---|---|---|---|
| ampul.eu AM9159, "Li-Pol battery 2000mAh, 3.7V, 505060", about 9 EUR, <https://www.ampul.eu/en/battery/4394-li-pol-battery-2000mah-37v-505060> | "60x50x5.0mm". Largest size not stated | Yes, if the real cell is 61.5 long or less | "1C", so 2.0 A | Not stated | "Integrated protection chip" | Not stated | Discharge at its limit at 6 W. Charge unknown. Ask the seller for the largest size, the charge current and the plug |
| Electrokit, Akyga LP503759, 1350 mAh, 142 SEK, <https://www.electrokit.com/en/battery-lipo-3.7v-1350mah-bec> | With protection board: "61.5mm Max, 38mm Max, 5.5mm Max" (data sheet page 3) | Yes | 1C, 1.35 A | 1C, 1.35 A | Yes | JST RCY (BEC), not PH 2.0 | Too small: the load and the charger both exceed it |
| YDL 505060, 1600 mAh, <https://ydlbattery.com/products/3-7v-1600mah-505060-lithium-polymer-ion-battery> | Pack "Height max. 62mm" | No, 0.5 too long | 0.8 A (0.5C) | 0.8 A | Yes, trips at 5 to 9 A | JST PHR-2, pin 1 red + | No |
| DNK505060, 2000 mAh, <https://www.dnkpower.com/products/3-7v-505060-2000mah-lithium-polymer-battery/> | "5*50*62mm" | No, 0.5 too long | 1C | Standard 0.2C. Max not stated | Yes | Not stated | No. A maker's page, no shop |
| Berrybase, PKCELL LP785060, 2500 mAh, 7.70 EUR, not in stock on 2026-11-30, <https://www.berrybase.de/en/lp-785060-lithium-polymer-lipo-battery-3.7v-2500mah-with-2-pin-jst-connector> | "approx. 60.5 x 50.0 x 7.8 mm" | No. Too thick by 2.3 mm, and the maker gives up to 63.0 long | "3C=7500mA" | "1C=2500mA" | Yes | "JST PH 2.0", cable 8 cm | Too thick for this bay. The seller's ratings are not the maker's: see "The 30 mm battery variant" |

I found no shop that sells a 5 mm cell of this size rated for 2C. One maker lists one (Padre PD505060H10, 1500 mAh, "10C", <https://www.pdbattery.com/high-rate-rc-lipo-battery-cell-list.html>), as a bare cell with no charge rating, no protection board and no plug. Shops that I could not open: RobotShop EU, Exp-Tech, TME, Botland, Conrad, Kiwi Electronics, Ropla.

**The plain answer.** A 5 mm cell in this case works under these conditions, and only then:

1. The cell is a 505060 with 2000 mAh, a protection board, "1C" or more for discharge, and a real length of 61.5 mm or less.
2. You charge it from a small charger: 5 V and 1 A at most (5 W). Then the charge current is 5 W x 0.97 / 3.7 V = 1.3 A at most, 0.65C. A stronger charger gives 2.1 to 2.3 A, which is over 1C for this cell. This rule leans on the chip's own current limit for weak chargers, and I did not test it. Measure it once: install the PiSugar software and read `get battery_i` while it charges.
3. You do not power hungry USB devices from the norns while it runs on the battery. At 6 W the cell is already at 0.93C to 1.15C.

A thicker cell gives more capacity for the same current. `battery30-square-keys/` is the case for the PKCELL LP785060, 2500 mAh, 7.8 mm: see "The 30 mm battery variant". It is not a clean fix: the maker's data sheets rate that cell lower than the shops do.

The chip's data sheet lists input, output, chip temperature and battery temperature protection (page 1). It lists no cut off for a deeply discharged cell and no current limit at the cell. Buy a cell with a protection board.

The maker says of other batteries: "you can replace it with a larger single lithium battery on your own" and "Polarity: Please check the polarity markings on the PiSugar board" (<https://docs.pisugar.com/docs/product-wiki/battery/custom-battery>). The safety page says a battery that is not the original voids the warranty.

**Two tests before you close the case.**

- Charge once with your hand on the battery. It may get lukewarm. If it gets hot or swells, unplug it and do not use it.
- Plug the charger in while the norns runs. The chip's data sheet says it cannot charge and feed the output at once (page 7: "不支持同充同放"). The maker's table says the PiSugar 2 keeps working (<https://github.com/PiSugar/PiSugar/wiki>, "Use while charging: Support"). I could not settle which is true for this board. If the norns restarts when you plug the charger in, shut it down first each time.

**Run time, estimated.** Capacity x 3.7 V x 0.87 / load. 2000 mAh: 6.4 Wh usable, so 64 min at 6 W and 77 min at 5 W. 1350 mAh: 43 to 52 min. A new cell at room temperature. Not measured.

### Power, switch and buttons

- ON: slide the power slider toward the USB-C window. The norns boots. OFF: SYSTEM > SLEEP on the norns first, wait for the screen to go dark, then slide away from the window. The direction is from the print on the board in the maker's photo: check it on your board.
- The maker's table says the PiSugar 2 has no button to turn on. The switch is the only way.
- Charging: only through the USB-C window of the PiSugar. Never plug a supply into the Pi's own USB-C while the PiSugar is connected: two supplies would feed the 5 V pins.
- Activate: after the battery ran empty or was unplugged, the chip needs the activate button, with the charger plugged in (maker's page: "Plugin the USB Charging Port and click the circle button"). A 1.6 mm hole in the underside leads a paper clip to it through a printed tube.
- Tap button: a pin hole in the front wall. It does nothing without the PiSugar software.
- The micro USB socket of the PiSugar stays closed.
- The PiSugar software (`pisugar-power-manager`, model "PiSugar2 Pro") is optional. Nobody ran it on a norns that I know of. The maker warns: "Writing unexpected data into this two address will cause damage."

### I2C: no clash

| Device | Address | Source |
|---|---|---|
| PiSugar power chip IP5312 | 0x75 | Maker's page. The chip's data sheet, page 14: write 0xEA, read 0xEB, which is 0x75 in 7 bits |
| PiSugar clock SD3078 | 0x32 | Maker's page |
| shieldXL codec CS4270 | 0x48 | `monome-snd-4270-overlay.dts` in monome/linux, branch `norns-5.10.y`: `cs4270@48`, `reg = <0x48>` |

In the KiCad board file of the shield, the nets SDA and SCL reach two parts only: the Pi header X1 (pads 3 and 5) and the codec U1 (pads 9 and 10). The display is on SPI. So bus 1 holds 0x32, 0x48 and 0x75, and nothing is twice.

### Wiring: why under the Pi

The four wires go to the solder points of the Pi's own header: VOUT to pins 2 and 4, GND to 6, SDA to 3, SCL to 5. These are the pins the PiSugar's pogo pins press on in its normal use: the maker's model has pogo pins at pins 2, 3, 4, 5, 6 and 39, and the shield's KiCad file has +5V on pins 2 and 4, GND on 6 and 39, SDA on 3, SCL on 5.

The shield has no pads or header for 5 V, GND, SDA and SCL. In its KiCad file the only places are the solder joints of the 40 pin header itself, on top of the shield, under the display board. You can solder there instead of on the Pi (the same pin numbers, and the Pi stays as it is). Then the wires must come up through the slot of the display cable. I did not draw or check that route: the wires would share the slot with the cable.

Wire: 24 AWG copper is 0.511 mm across (the AWG rule: 0.127 mm x 92^(12/39)), 0.205 mm2. With 1.72e-8 Ohm m for copper that is 84 mOhm per metre. Out and back, 2 x 130 mm is 22 mOhm: 26 mV lost at 1.2 A (6 W), 68 mV at 3.1 A.

### The layout

The bay left of the Pi is free under the shield. The PiSugar lies in it with its parts side down, on three supports. The battery lies on the floor under it.

Why parts side down: the battery header is a top entry JST PH header, 6.2 mm high in the maker's model. With the plug in it is about 8.0 mm (JST PH catalogue: the through hole version is "8.0mm in height after mounting"; the surface mount version is not given, so this is an estimate with 0.5 either way). Parts side up, the shield is in the way. Parts side down, the plug hangs beside the battery, and a pocket 1.0 mm deep in the floor leaves 2.5 mm under it for the leads to turn.

| Level | mm | Why |
|---|---|---|
| Floor top, battery underside | 2.0 | |
| Battery top | 7.0 | 5.0 mm cell. The largest, 5.5 mm: 7.5 |
| Lowest part of the PiSugar allowed over the battery | 8.0 | 3.5 under the parts face. The maker's model has 3.2 there (the USB-C socket) |
| Support tops | 11.0 | |
| PiSugar parts face | 11.5 | The board rests on the collars of its nuts, 0.5 high |
| PiSugar PCB top | 13.1 | With a 1.6 mm board. 0.6 under the display connector of the shield (13.7) |
| Shield underside | 16.8 | |

### Sizes, and what to measure

[N] is measured in the maker's model `ref/pisugar2pro.step` (PiSugar repository, GPL v3). [E] is an estimate, with the range the case accepts.

| Thing | Value | Source | The case accepts |
|---|---|---|---|
| PCB outline | 65.0 x 56.0, corners 3.0 | [N], and the maker's page: "65mmX56mm" | |
| PCB thickness | 1.0 in the model, 1.6 drawn | [E] | 1.0 to 1.6 |
| Corner holes | 58.01 x 49.04 apart, nuts with a 2.0 bore and a 4.0 collar that stands 0.5 out of the parts face | [N] | |
| Tallest part over the battery | 3.2, the USB-C socket. Inductors 3.0, pogo pin bodies 2.8 | [N] | Up to 3.5 with a 5.5 mm battery |
| Battery header | 6.22 high, 5.4 x 8.0 | [N] | Plug in: 8.0 [E], up to 8.5 |
| USB-C socket | 8.8 wide, centre 21.1 from the board centre, 3.2 high, 1.0 past the edge | [N] | Window 13.0 x 6.6 |
| Power switch | Body 6.7 x 2.2 x 1.5, its centre 6.03 from the board centre. Knob 0.92 wide, 1.13 high, 0.8 long. It ends at the board edge | [N] | Knob 0.9 to 1.4 wide, flush with the edge or up to 2.2 past it |
| Switch travel | 1.5 | [E]. The model has one knob position only | 1.2 to 2.0 |
| Tap button | Plunger 2.12 wide, 0.3 past the edge, centre 7.9 from the board centre | [N] | Pin hole 1.2 |
| Activate button | Plunger 2.0 across, centre 1.11 from the board centre and 1.79 from the edge, tip 1.6 under the parts face | [N] | Bore 1.6, pin 1.0 |
| Two edge LEDs | About 13 from the board centre on each side | [E], from the maker's photo, 1 mm either way | A glow in a pin hole |
| Pads VOUT, SDA, SCL, GND | Near the header holes, at the end with the battery header | [E], from the maker's photo, 3 mm either way | The wires are cut to fit |
| Second switch (Turbo) | None in the model | [N]. Older boards have one | One switch only |

Measure with calipers when the board is there: the PCB thickness, the tallest part, the knob (width, length past the board edge, travel). If one is outside the range, set `PS_PCB`, `PS_COMP`, `PSW_SLOT` or `PSW_RUN` and build again. The slider alone is a 5 minute print.

### The battery bay

The bay is 61.7 x 51.3 mm between its ribs and stops. It takes a battery of 61.5 x 51.0 x 5.5 mm at most. That is the real outer size, with the protection board and its wrap, but without the leads. The tape under it counts in the 5.5 mm.

- The battery lies on the floor, on tape. A rib in front, a rib behind and four low stops keep it in place. Nothing clips it and nothing presses on it: a pouch cell must not be squeezed.
- The PiSugar is 1.0 mm above a 5.0 mm battery and 0.5 mm above a 5.5 mm one, with parts 3.5 mm high.
- The leads of the battery fold into the room left of it, about 12 mm wide, under the edge of the board.

### What holds what

- The PiSugar rests on three supports at its corner holes. The front left one has a pin in the bore of the board's nut. The back left and front right ones take a screw from above: M2.5 x 8, through the board's own nut, into a 2.2 mm hole in the support. The back right corner has no support: the battery is under it.
- The front column of the shield is gone in this variant: the USB-C window is where it stood. The shield rests on the other four columns and the Pi standoffs.
- The power slider runs in a recess of the tray wall, and the cover closes it from above. Its fork is 1.6 mm wide and 2.6 mm deep, so a wider or longer knob still goes in. The recess is 2.8 mm longer than the grip: the switch stops the slider, as it stops a finger.

### The front wall and the underside

| Opening | What it does |
|---|---|
| USB-C window | The same window as the Pi's: 13.0 x 6.6 mm, 2.0 corners, 0.4 chamfer. The PiSugar charges through it. |
| Pin hole, tap button | 1.2 mm, on the split line. A paper clip presses the side button. |
| Two LED pin holes | 1.2 mm, on the split line, with a funnel inside. You see a glow. |
| Power slider | Grip, fin, neck and flange as the TRS slider. |
| Activate hole, underside | 1.6 mm, with a guide tube inside that ends 1.0 mm under the button. |

The front left snap moved to the corner, and the front coin slot moved right of the power slider (x 0.8 to 9.8).

### Print (battery variant)

The same settings as the other variants (`ref/prusaslicer_COREONE-HF0.4_PETG_fine.ini`), no supports. PrusaSlicer 2.9.4 gave no warning for any file. Tray: floor on the bed. Cover: lid on the bed. Power slider: underside on the bed, the fork stands on the bed.

| File in `battery-square-keys/` | Time | Filament |
|---|---|---|
| `case-set_COREONE-PETG-black.3mf`, `.bgcode`: tray, cover, display rest, two sliders, two power sliders, in black | 6 h 43 min | 84.7 g |
| `tray-and-cover_COREONE-PETG-fine.bgcode` | 6 h 25 min | 81.5 g |
| `tray-only_COREONE-PETG-fine.bgcode` | 3 h 29 min | 42.9 g |
| `cover-only_COREONE-PETG-fine.bgcode` | 2 h 55 min | 38.7 g |
| `travel-lid_COREONE-PETG-fine.bgcode` | 3 h 31 min | 53.3 g |
| `display-rest_COREONE-PETG-fine.bgcode` | 12 min | 2.7 g |
| `slider-x2_COREONE-PETG-fine.bgcode` (two sliders) | 5 min | 0.3 g |
| `power-slider-x2_COREONE-PETG-fine.bgcode` (two power sliders) | 5 min | 0.3 g |

The project file has each part as its own object, in its print turn, with the back wall at the back of the plate. The second slider of each kind is a spare.

### Checked in the model (battery variant)

All the checks of the square key case run on this variant too and pass: no overlap closed, the stack and the cover come down clear, the real jack models clear, the outer skin has no opening without a name. The new parts are in the stack: battery, PiSugar (the maker's model), plug and leads, the four wires as one bundle, and the two board screws.

| Check | Result |
|---|---|
| Battery 60 x 50 x 5.0: overlap with anything | none |
| Battery 60 x 50 x 5.0: gap to the tray (not the floor), the PiSugar, the plug, the wire bundle | 0.65, 1.05, 1.35, 0.6 mm |
| Largest battery 61.5 x 51.0 x 5.5: overlap with anything, lying in the bay or on its way down from above | none |
| Largest battery: gap to the tray, the plug, the jack bodies, the Pi board | 0.1, 0.6, 0.75, 2.3 mm |
| Largest battery: beside the battery header of the maker's model, under parts 3.5 mm high | 0.3, 0.5 mm |
| Battery: under it | only the floor |
| PiSugar: overlap with anything | none |
| PiSugar: gap to the tray beside its supports, the cover, the shield | 0.5, 2.0, 1.7 mm |
| PiSugar: gap to the display connector of the shield, the jack bodies, the Pi header | 0.6, 1.7, 5.9 mm |
| Board screws: head to shield, thread in the support, in the nut | 0.8, 3.0, 1.6 mm |
| Battery plug: bottom, room for the leads to turn | z 3.5, 2.5 mm |
| The four wires as one bundle (3.4 x 3.2 under the board, 1.7 x 6.8 in the lane, 1.8 high under the Pi): overlap | none. 0.2 to the PiSugar, 0.4 to the Pi board, 0.1 over the largest battery. Length of the route 119 mm |
| Activate button: a 1.0 mm pin in the bore | meets the plunger (2.0 across) at its centre. The tube is 1.0 from the board and 1.9 from the power slider |
| Power slider at each end of a 1.5 travel | no overlap. Knob in the slot with 0.34 each side |
| Power slider: the board comes down onto it | the knob goes into the fork with no hit |
| Power slider: pulled out, pushed in, lifted, pressed down, past the end of its recess, each by 0.4 | each one bites |
| Power slider: gap to the cover, the tray, the switch body, the rest of the board | 0.15, 0.15, 0.35, 0.3 mm |
| Power slider with other knobs: 0.92 wide with 1.2 and 2.0 travel, 1.4 wide, 1.4 wide and 2.0 past the board edge, 1.0 wide and 1.0 past the edge | no overlap in any. The slider moves 0.26 to 0.9 from its centre, and the recess allows 1.4 |
| Power slider: prongs over a knob that ends at the board edge | 0.45 mm. Over a knob that stands 1.0 past the edge: 1.45 mm |
| USB-C plug 12.35 x 6.5 mm with 1.5 corners, the largest the Pi's window takes | fits the new window, 0.02 mm at the tightest. Its receptacle is 4.0 mm behind the outer face |
| Webs on the front wall at the outer face | 1.27 mm or more between openings |
| Outer skin | every opening has a name. The new one is the activate hole |
| `thin_check.py`, limit 0.8 | tray, power slider, slider, display rest, travel lid: nothing. Cover: the eight halves of the four display springs, 0.6 thick, as in the square key case |

### Not checked on real parts (battery variant)

- Everything marked [E] in "Sizes, and what to measure".
- The battery: see "The battery: what is safe". No cell was bought or measured.
- The polarity of the battery header. The maker gives no drawing. Read the `+` on the board.
- Charging while the norns runs, and the charge current with your charger.
- Noise of the boost converter on the audio outputs. It switches at 375 kHz (data sheet page 6), above the audio band, but listen with the battery and with USB power.
- The paper clip on the activate button through the tube.
- The two M2.5 x 8 screws: the head height 1.3 mm is the value of the first design. I did not open the standard. There is 0.8 mm between head and shield.
- The wires under the Pi: 2.4 mm of room. The height of your solder joints decides.

## The 30 mm battery variant (`battery30-square-keys/`)

`BATTERY=1 CELL=785060` builds the battery case for a 7.8 mm cell of 2500 mAh, the PKCELL LP785060. It is 138 x 92 x 29.8 mm. It writes to `battery30-square-keys/` and changes no other folder.

```sh
BATTERY=1 CELL=785060 /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd build_snug.py
OUT=battery30-square-keys python3 guide_labels.py
OUT=battery30-square-keys PARTS=Tray,Cover,Travel_lid,Slider,Display_rest,Power_slider /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd thin_check.py
```

Nobody printed or fitted this variant yet. No cell was bought or measured.

**Read "The cell: what the maker says" before you buy.** The shops rate this cell higher than its maker does. By the maker's data sheets, no cell that I found is inside its ratings at the full charge current of the PiSugar.

Everything in "The battery variant" above is true for this case too, with the sizes below. The build guide is the same nine steps, with its own pictures: `battery30-square-keys/build-guide_1` to `9`.

![The wires in the 30 mm case](battery30-square-keys/build-guide_3_wires.png)

### When to choose it over the 27 mm case

Choose it when you want the cell to work further from its limits, or a longer run. The current a norns takes does not depend on the cell, so a larger cell works at a lower C rate. The load is the one of "The battery: what is safe": I = P / (0.87 x cell voltage).

| Output | Cell at 3.7 V | Cell at 3.3 V | Cell at 3.0 V |
|---|---|---|---|
| 6 W | 1.86 A | 2.09 A | 2.30 A |
| 6 W, 2000 mAh cell (27 mm case) | 0.93C | 1.05C | 1.15C |
| 6 W, 2500 mAh cell (this case) | 0.74C | 0.84C | 0.92C |
| 5 W, 2500 mAh cell | 0.62C | 0.70C | 0.77C |

- Discharge. A 1C cell of 2000 mAh is over its rating at 6 W below 6 / (0.87 x 2.0) = 3.45 V. The PKCELL data sheet of 2023 allows 2500 mA: that is 2500 / 2300 = 1.09 times the worst case at 6 W. The current reaches 2500 mA at 2.5 x 3.0 x 0.87 = 6.5 W with an empty cell, and at 2.5 x 3.7 x 0.87 = 8.0 W with a full one.
- Run time, estimated: 2500 mAh x 3.7 V x 0.87 = 8.0 Wh, so 80 min at 6 W and 97 min at 5 W. The 27 mm case: 64 and 77 min. A new cell at room temperature. Not measured.
- Charge. The PiSugar charges at 2.1 A typical, 2.3 A at most (IP5312 data sheet, page 6). That is 0.84C to 0.92C for 2500 mAh, against 1.05C to 1.15C for 2000 mAh. But the maker of this cell allows less than that (next section), so the charger rule stays.
- The price: 2.8 mm more height, a tray that is 4.3 cm3 heavier, and 30 min more print time.

Choose the 27 mm case when the height matters more, or when you find a 5 mm cell whose maker's data sheet you trust.

### The cell: what the maker says

Two data sheets of the maker, Shenzhen PKCELL Battery, give other numbers than the shops:

| | Data sheet 2019-05-10, from Adafruit (product 328) | Data sheet AC307046, rev. A1, 2023-07-17, from PKCELL | The shops (Berrybase, Welectron) |
|---|---|---|---|
| Size | "MAX62.5mm" x "MAX50.5mm" x "MAX8.1mm" (page 8) | "MAX:63.0mm" x "MAX:50.5mm" x "MAX:8.0mm" (page 9) | "approx. 60.5 x 50.0 x 7.8 mm" |
| Maximum constant charging current | "1500mA" (page 2) | "1250mA" (page 3) | "1C=2500mA" |
| Maximum continuous discharging current | "1500mA" (page 2) | "2500mA" (page 3) | "3C=7500mA" |
| Protection board, over current detection | "2-5" A, chip R5478 N101CD (page 7) | "4-9" A, chip DW01 (page 8) | Not stated |
| Plug | "JST-PHR-2P", "Reverse Plug" (page 8) | "XHR-2P", "positive" (page 9) | "JST PH 2.0" |

Links: <https://cdn-shop.adafruit.com/product-files/328/LP785060+2500mAh+3.7V+20190510.pdf>, <https://www.batterypkcell.com/uploads/LP785060-2500mAh-3.7V-AC307046-20230717.pdf> (linked from <https://www.batterypkcell.com/lp603040-lithium-polymer-product>, whose title says "0.5C-1C").

What this means, with the PiSugar's 2.1 to 2.3 A of charge current:

- By the 2023 sheet the charge current is 1.7 to 1.8 times the maximum. The discharge at 6 W is inside it.
- By the 2019 sheet the charge current is 1.4 to 1.5 times the maximum, and a norns at 5 W already takes more than the 1500 mA of continuous discharge. Its protection board may cut at 2 A. A cell like this one does not suit a norns.
- You cannot tell from a shop page which one you get. TinyTronics lists the numbers of the 2019 sheet (1.5 A, chip R5478N101CD). Berrybase, Welectron and Eckstein link no data sheet. Ask the shop for the data sheet of the cells it ships, and look at the plug: a 2.5 mm pitch XH plug does not go into the PH header of the PiSugar.

**The plain answer.** Use this case with a PKCELL LP785060 only under these conditions:

1. The shop gives you the 2023 data sheet (2500 mA continuous discharge), or a data sheet with at least that much. A cell rated 1500 mA, as in the 2019 sheet, is not suited.
2. You charge it from a weak source, with the norns off: a computer's USB 2.0 port or a 5 V 0.5 A charger. That is 2.5 W x 0.97 / 3.7 V = 0.66 A, and 0.71 A with the cell at 3.4 V: under 1250 mA. A 5 V 1 A charger gives 1.31 A at 3.7 V and 1.43 A at 3.4 V, over the 1250 mA of the 2023 sheet by 5 to 14 %. A stronger charger gives 2.1 to 2.3 A. The rule leans on the chip lowering its current for a weak source (IP5312 data sheet, page 7), which I did not test. Measure it once with the PiSugar software (`get battery_i`). A charge at 0.7 A takes about 4 h.
3. You do not power hungry USB devices from the norns while it runs on the battery.

The two tests of "The battery: what is safe" apply: charge once with your hand on the battery, and see what happens when you plug the charger in while the norns runs.

### Shops

Opened on 2026-12-01. Prices with VAT.

| Shop | What the page says | Price, stock |
|---|---|---|
| Berrybase (DE), <https://www.berrybase.de/en/lp-785060-lithium-polymer-lipo-battery-3.7v-2500mah-with-2-pin-jst-connector> | "LP-785060 Lithium-Polymer / LiPo battery, 3.7V, 2500mAh with 2 pin JST connector". "Dimensions: approx. 60.5 x 50.0 x 7.8 mm", "Maximum charging current: 1C=2500mA", "Maximum discharge current: 3C=7500mA", "integrated protection electronics to protect against overcharging, deep discharge and short circuiting", "Connector type: JST PH 2.0", cable "approx. 8cm". No data sheet | 7.70 EUR, "Currently not available" |
| TinyTronics (NL), <https://www.tinytronics.nl/en/power/batteries/li-po/pkcell-li-po-battery-3.7v-2500mah-jst-ph-lp785060> | "PKCELL Li-Po Battery 3.7V 2500mAh - JST-PH - LP785060". "63 (max)", "51 (max)", "8.1 (max)" mm, "Maximum charging current [mA]: 1500", "Maximum continuous discharge current [A]: 1.5", "Discharge current protection [A]: 3.5 (±1.5)", chip "R5478N101CD", "JST-PH (compatible) female", "If necessary, swap the wires in the battery connector." It links a data sheet that I could not open (the site blocks automatic reads) | 8.50 EUR, "Not in stock", "2-4 Weeks" |
| Eckstein (DE), <https://eckstein-shop.de/LiPo-Akku-Lithium-Ion-Polymer-Batterie-37V-2500mAh-mit-JST-PHR-2-Stecker-LP785060> | "LiPo Akku Lithium-Ion Polymer Batterie 3,7V 2500mAh mit JST-PHR-2 Stecker LP785060", brand "PKCELL", maker "Shenzhen PKCell Battery Co., Ltd.". No size, no current ratings, no data sheet | 9.95 EUR, stock level "Tier1" ("normalerweise auf Lager"), "ca. 4 - 6 Tage" |
| Welectron (DE), <https://www.welectron.com/LiPo-Pouch-Battery-785060-37V-2500mAh> | "LiPo Pouch Battery 785060 (3.7V, 2500mAh)", maker "Diverse". "Dimensions: approx. 60 x 50 x 7.8 mm", "Maximum charge current: 1C = 2500mA", "Maximum discharge current: 3C = 7500mA", "Integrated protection circuit", "Type Connector: JST PH 2.0". No data sheet | 6.90 EUR, "Out of stock" |

I looked for a cell of 7.5 to 8.5 mm and about 50 x 60 mm with at least 1C charge and 2C discharge in its maker's data sheet, sold by a shop in Europe, and found none. Berrybase and Welectron state 1C and 3C, but name no data sheet, and the maker's sheets say less. Kiwi Electronics sells the same PKCELL cell, but its page refused automatic reads; a search result shows "Output Current (Max) 1.5A". Searched without a match: ampul.eu (its 2500 mAh cell is a 754070, by its name 70 mm long), Botland (Akyga 2500 mAh, 85 x 50 x 4 mm), Endrich (Jauch LP605060JU, 1850 mAh), EEMB, TME, Mouser, Farnell. Not searched: The Pi Hut, Pimoroni, Reichelt, Conrad, Exp-Tech. A cell that meets both ratings would be a custom pack from a maker, or a bare high rate cell with a protection board of your own.

### Shopping list (30 mm)

The list of the 27 mm case, with two changes:

| Part | Number | Note |
|---|---|---|
| Battery | 1 | PKCELL LP785060, 2500 mAh, with protection board. See the conditions above. At most 63.0 x 51.0 x 8.3 mm with the tape under it |
| Silicone wire 24 AWG, red and black, and 28 or 30 AWG, two colours | 160 mm each | The route is 127 mm in the model. Cut each wire 140 mm long. Out and back, 2 x 140 mm of 24 AWG is 24 mOhm: 28 mV at 1.2 A |

The case screws are the same as in the 27 mm case (see Screws): 5 countersunk M2.5 x 16, 6 socket head M2.5 x 6, 4 standoffs M2.5 x 11, and 2 M2.5 x 8 for the PiSugar.

### The height, and how it was found

The cell lies on the floor and the PiSugar lies over it, parts side down, as in the 27 mm case. The margins are the same: the largest cell is the nominal 7.8 and 0.5, and the parts of the board stay 0.5 above it.

| Level | mm | Why |
|---|---|---|
| Floor top, cell underside | 2.0 | |
| Top of the largest cell | 10.3 | 8.3: the maker's MAX 8.1 (2019) and 0.2 of tape. Nominal 7.8: 9.8 |
| Lowest part of the PiSugar allowed over the cell | 10.8 | 0.5 above the largest cell |
| PiSugar parts face | 14.3 | 3.5 of parts under it (the maker's model has 3.2) |
| PiSugar PCB top | 15.9 | With a 1.6 mm board. It must stay 0.5 under the display connector of the shield, which is 3.1 high |
| Shield underside | 19.6 | 15.9 + 0.5 + 3.1 = 19.5, and the post that carries the board is on the 0.2 grid, so 19.6. In the 27 mm case 16.8: 2.8 more |
| Top | 29.8 | 27.0 + 2.8 |

`PI_LIFT` holds the rise. The build finds the smallest one on the 0.2 grid itself. With the board of the maker's model, 1.0 thick with parts 3.2 high (`PS_PCB=1.0 PS_COMP=3.2`), it finds 2.0: a case of 29.0. With a cell of 8.5 at most it finds 3.0: 30.0. I built and checked only 29.8.

What rises by 2.8: the Pi, the shield, the display, the lid, both split lines, every port, jack, LED hole and screw hole, the TRS slider, the SD opening, the PiSugar, its power slider, its USB-C window and its pin holes. What stays: the floor, the floor vents, the feet, the battery bay and the cell.

Only the tray grows, from 19.7 to 22.5 mm. The cover, the travel lid, the display rest, the slider and the power slider have the same shape and the same volume as in the 27 mm case. The travel lid grips the top 7 mm of the case, so it fits as before: pushed down 0.3 mm it runs into the lid face (21.2 mm3), its ribs press 0.1 mm into the walls, and the corners of the jack nuts stay 1.04 mm under its rim.

### The bay and the wires

The maker gives the cell up to 63.0 mm long. The bay of the 27 mm case is 61.7. So the bay here reaches to 0.5 mm from the Pi: 63.4 x 51.3 mm. There is no lane beside the battery.

- The four wires run from the pads under the back edge of the board, over the right end of the battery, to the front. They go down in front of the battery, pass the end of the front rib, which ends 1.0 mm short for them, and pass the floor boss at the front left of the Pi. Then they lie flat under the Pi to its pins. The route is 127 mm in the model. Under the Pi there is 5.2 mm of room: keep each joint under 4.8 mm.
- The two low stops on the right stand under the edge of the Pi, 0.3 mm below it.
- The plug of the battery hangs down to 6.3 mm, so the leads have 5.3 mm to turn (27 mm case: 2.5).
- The SD opening is open to the bottom edge, as in the other cases. Here it is 2.8 mm taller, because the card sits 2.8 mm higher.

### Screws (30 mm)

The same screws as in the 27 mm case. The floor screws sit deeper, so they keep their length:

| Screw | Head | Tip | Thread |
|---|---|---|---|
| Lid, M2.5 x 16, countersunk, in a column | 29.7 mm, 0.1 under the face | 13.7 mm | 5.9 mm in the 2.2 mm hole of the column, as in the 27 mm case |
| Lid, M2.5 x 16, in a standoff | 29.7 mm | 13.7 mm | 2.3 mm between its tip and the tip of the floor screw, as before |
| Floor, M2.5 x 6, socket head | Seat at 5.4 mm, head end at 2.9 mm: the pocket is 4.8 mm wide and 5.4 mm deep | 11.4 mm | 2.8 mm in the standoff, as before |
| PiSugar, M2.5 x 8, button head | On the board's nut | | 3.0 mm in the support, 1.6 mm in the nut, 0.8 mm from head to shield, as before |

A ball end hex key reaches the floor screws through the 5.4 mm pocket.

### Print (30 mm)

The same settings and the same plate as the 27 mm case, no supports. PrusaSlicer 2.9.4 gave no warning for any file. The case set project has the settings in it, and slicing it alone gives the same time and filament.

| File in `battery30-square-keys/` | Time | Filament |
|---|---|---|
| `case-set_COREONE-PETG-black.3mf`, `.bgcode`: tray, cover, display rest, two sliders, two power sliders, in black | 7 h 13 min | 89.9 g |
| `tray-and-cover_COREONE-PETG-fine.bgcode` | 6 h 55 min | 86.8 g |
| `tray-only_COREONE-PETG-fine.bgcode` | 3 h 59 min | 48.2 g |
| `cover-only_COREONE-PETG-fine.bgcode` | 2 h 55 min | 38.7 g |
| `travel-lid_COREONE-PETG-fine.bgcode` | 3 h 31 min | 53.3 g |
| `display-rest_COREONE-PETG-fine.bgcode` | 12 min | 2.7 g |
| `slider-x2_COREONE-PETG-fine.bgcode` (two sliders) | 5 min | 0.3 g |
| `power-slider-x2_COREONE-PETG-fine.bgcode` (two power sliders) | 5 min | 0.3 g |

### Checked in the model (30 mm)

Every check of the 27 mm battery case runs here too and passes: no overlap closed, the stack and the cover come down clear, the real jack models clear, the outer skin has no opening without a name, the snaps bite, the cover holds the board and the display, the USB-C plug fits the PiSugar window (0.02 mm at the tightest).

| Check | Result |
|---|---|
| Battery 60.5 x 50 x 7.8: overlap with anything | none |
| Battery 60.5 x 50 x 7.8: gap to the tray (not the floor), the PiSugar, the plug, the leads, the rest of the stack | 0.65, 1.3, 1.95, 1.45, 0.6 mm |
| Largest battery 63.0 x 51.0 x 8.3: overlap with anything, lying in the bay or on its way down from above | none |
| Largest battery: gap to the tray, the PiSugar model, the plug, the wires, the jack bodies, the Pi board | 0.15, 0.4, 0.7, 0.1, 0.75, 0.7 mm |
| Largest battery: room for parts 3.5 high under the board | 0.5 mm |
| The four wires: overlap | none. 0.2 to the PiSugar, 0.3 to the Pi board, 2.3 to the jack bodies |
| PiSugar: gap to the tray beside its supports, the cover, the shield, the display connector, the jack bodies | 0.5, 2.0, 1.7, 0.6, 1.7 mm |
| Power slider: closed, at both ends, the board coming down, held when pushed 0.4 each way, five other knobs | as in the 27 mm case |
| Activate button: a 1.0 mm pin in the bore | meets the plunger. The pin goes in 12.7 mm from the underside (27 mm case: 9.9) |
| Front wall webs at the outer face | 1.27 mm or more |
| Gaps of the stack to the case (jacks, ports, shield, display, slider) | the same as in the 27 mm case |
| `thin_check.py`, limit 0.8 | tray, power slider, slider, display rest, travel lid: nothing. Cover: the eight halves of the four display springs, 0.6 thick, as in the 27 mm case (here 2.8 mm higher) |

### Not checked on real parts (30 mm)

- Everything in "Not checked on real parts (battery variant)".
- The cell: its real size, its plug, its polarity and which data sheet it follows.
- The wires over the right end of the battery and down in front of it. In the model they are one bundle 4.2 x 3.2 mm; real wires lie as they want. Tape them to the floor in front of the battery.
- The deeper floor screw pocket, 5.4 mm: drive the screws with a ball end key.

## Sources and license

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
