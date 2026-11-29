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

Each zip holds the STL and STEP files of the tray, the cover, the travel lid, the slider and the display rest,
the outline of the acrylic window as DXF and SVG, and the bgcode files for the Prusa CORE One in PETG.
The STL files are also on the release one by one.

This repository holds the script that builds all of it, the pictures and the reports. The STL, STEP, bgcode
and FreeCAD files are not in git.

## The website

[alejo-end.github.io/shieldxl-case](https://alejo-end.github.io/shieldxl-case/) shows the case as it goes together.
Its source is in `site/` (Vite, TypeScript, three.js). `site/tools/build_model.sh` builds its 3D model from the FreeCAD file.

## Build it yourself

You need FreeCAD 1.1. The paths below are for macOS.

```sh
tools/fetch_models.sh        # the two jack models, see Sources and license
/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd build_snug.py
KEYS=round /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd build_snug.py
TOPKIND=acrylic /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd build_snug.py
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
| `ref/` | The upstream license, the upstream drawing of the display, and the slicer settings. The jack models go here too (see Sources and license). |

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

The lid screws are countersunk because of the front right one. It is 2.84 mm from the key hole beside it. A 4.8 mm pocket for a socket head leaves a wall of 0.44 mm there. With the cone, and with the edge of that key hole 0.4 mm in, 0.39 mm of flat lid stays between them, and the wall grows to 1.8 mm at the foot of the cone. So all five lid screws have the same flush head.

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
The nut stands 3.75 mm out of the wall. A seat deep enough to hide it would leave no wall.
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

To slice again after a change:

```sh
PS="/Applications/Original Prusa Drivers/PrusaSlicer.app/Contents/MacOS/PrusaSlicer"
"$PS" --load ref/prusaslicer_COREONE-HF0.4_PETG_fine.ini --export-gcode -o square-keys/tray-and-cover_COREONE-PETG-fine.bgcode square-keys/plate_both.stl
"$PS" --load ref/prusaslicer_COREONE-HF0.4_PETG_fine.ini --duplicate 2 --export-gcode -o square-keys/slider-x2_COREONE-PETG-fine.bgcode square-keys/slider.stl
```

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

- The display. Its size, its holes and its glass come from the upstream placeholder, not from your module. Measure the board (82 x 47.5), the holes (77 x 42.5, 2.5 mm) and how far the glass is from the left and the back edge (3.9 and 4.5 in the model). Parts on the underside of the board can also sit where the rest is: its bars are 4.2 and 3.6 mm wide.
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
- The corner screw. Its shank passes 0.15 mm from the glass of the display by the model, and the hole of the display is 2.5 mm for a 2.5 mm screw. The kit does the same, but look before you drive it.
- The four display springs. Each prints as a bridge 14 mm long. PETG also creeps, so the force gets less with time. If the display rattles later, add the foam pads.
- The column of the back middle screw. It has about 1 mm of wall beside the hole. Drive that screw with care.
- How far the USB-C socket stands past the Pi edge. The model says 1.0 mm, and the wall has room for 1.5 mm.
- The display position and height. They come from the upstream placeholder.
- The acrylic panel. Its holes come from the kit drawing, 19 mm key holes and four 3 mm screw holes. I did not measure your panel.
- The grip of the travel lid. Its eight ribs press 0.1 mm into the case. If the lid is too tight, file them or set `TL_GRIP=0.05`.
- The height of your knobs. The travel lid has 17 mm above the lid.

## Sources and license

- Case: [loopmasta/shieldXL-case](https://github.com/loopmasta/shieldXL-case) v55, GPL v3. This rework keeps the outer size
  and the lid layout of that case. `ref/upstream_LICENSE.txt` is the license file of the upstream case, and
  `ref/oled_placeholder.brep` is its drawing of the display.
- Board: [okyeron/shieldXL](https://github.com/okyeron/shieldXL), `kicad/ShieldXL-M-20230615`. The case is for this board revision.
  All board positions in `build_snug.py` come from these KiCad files.
- Jack models: `build_snug.py` reads `ref/nrj6hf.stp` (Neutrik NRJ6HF) and `ref/PJ-320B.step` (PJ-320B). They are not in this
  repository, because their makers publish them under their own terms. `tools/fetch_models.sh` gets them from the `3dmodels`
  folder of the shieldXL KiCad files.
- The upstream STEP file is in the loopmasta repository. The script does not read it.
- Switch S1: E-Switch, data sheet of the EG1390 series.
- Slider and finish: the H2H case by the same author.

This case is free: you can share it and change it under the terms of the GNU General Public License, version 3.
The full text is in `LICENSE`. There is no warranty.

Copyright (C) 2026 Alejo-end. Based on the shieldXL case, copyright (C) loopmasta.
