# X-carriage: rCAD project from x-carriage-assembly.x_t

This was built on 2026-11-07 from Jonas's Onshape Parasolid export (`source/x-carriage-assembly.x_t`, 157 bodies, 18 sub-assemblies, 273 placed parts).

To use it, open `X-carriage.json` in rCAD, or import the ZIP next to this folder as a project. It opens on the **Printer** assembly, the working machine. The model needs rCAD master at or after PR #120. Older builds refuse the file (swept surfaces), drop about 2,400 faces, and hang meshing the Sherpa Mini.

Opening the full assembly takes about 3 to 4 minutes the first time, mostly meshing the Sherpa Mini and the printer frame. Single Part Studios open quickly.

## What is in it

| Tabs | Contents |
|---|---|
| 19 printed-part studios | One Part Studio per printed part, in its own local frame (see the table below). |
| Purchased parts | Screws, bearings, GT2 idlers, the MGN9 rail, the Beacon probe and the Goliath hotend (28 bodies). |
| 3010 blower fan, MGN9H carriage, Sherpa Mini extruder | Each vendor sub-assembly gets its own studio, with parts kept separate and named as in the file. |
| Frame (simplecore_hevort) | The printer frame the carriage was drawn against. |
| 18 assemblies | Built bottom up to mirror the Onshape tree (Corner_B, Z_motor_enclosure, Bed, MGN12H, MGN9-H, Frame, …). **X-carriage** is the top one. Every instance is fixed where the file put it. |

In the original **X-carriage** assembly, the gantry sits about 600 mm past the end of the frame's rails, as it does in the export (the carriage is at x ≈ 1000 mm, the frame at 0 to 500 mm). The **Printer** assembly puts it back on the rails.

## Printer assembly (added 2026-11-07)

The **Printer** tab is the machine with working motion. It is made of four groups, each its own assembly:

| Group | What moves with it |
|---|---|
| Frame (static) | Fixed. Extrusions, panels, feet, corners, the Y rails, the Z rails, the Z motor mounts and enclosures, the Z idler and rail mounts, and both AWD motor idlers. |
| X gantry | The 1 inch tube (X beam), its MGN9 rail, the front and rear gantry ends and caps, the GT2 idlers and bearings on the ends, the bent bracket, and the two MGN9-H blocks that ride the frame rails. |
| Toolhead | The MGN9H block on the beam rail, the carriage top, fan and side plates, the belt clamps, the Sherpa Mini, the VzBoT Goliath air-cooled hotend (body "LSD Air cooled_1", replaced by the official Goliath STEP, see scripts/goliath), the 3010 blower and the 40 mm fan, the duct, the probe mount, the Beacon, the cable chain mount, and their screws. |
| Bed (Z) | The bed frame and MIC6 plate, the bed mounts, the three MGN12H blocks, the Z carriage mounts, and the Z bed brackets. |

There are three slider mates, with limits taken from where the parts would hit something:

| Mate | Axis | Travel (mm) | What sets the ends |
|---|---|---|---|
| X axis (gantry on Y-rails) | world X | 22 to 351 (gantry centre), 329 of travel | The front-left upright, then the AWD motor idlers |
| Y axis (toolhead on X beam) | world Y | 81 to 402 (MGN9H centre), 321 of travel | The toolhead hits the front and rear gantry ends |
| Z axis (bed on MGN12 rails) | world Z | 126 to 353 (MGN12H centre), 227 of travel | The blocks reach the rail bottom, then the bed top meets the hotend tip |

Drag the toolhead and the gantry follows it in X. Drag the bed and it slides on its rails. The model opens with the gantry and toolhead in the middle and the bed 44 mm below the nozzle.

Not modelled: belts and motors, so CoreXY coupling and leadscrews don't drive anything. The Sherpa gears, fans and idlers don't spin. Ask if you want any of these as revolute mates or gear relations.

`scripts/group.py` splits the parts into the four groups and `scripts/mate.rhai` adds the mates. `scripts/move.rhai` drives each axis past both limits to check them; the screenshots `printer-*.png` come from it.

## Printed parts

The tool tried to rebuild every printed part as a feature tree (sketch, extrude, hole, fillet, chamfer) and compared the result with the imported solid. Only parts that came out **exact** keep the feature tree. The others hold the exact imported body, so nothing is approximated.

| Part | In rCAD | Original mm³ | Rebuilt mm³ | Extra / missing |
|---|---|---|---|---|
| Carriage side plate (Part 2) | **Feature tree:** 3 stacked extrudes, 2 Ø3.2 holes | 14111.507 | 14111.507 | 0 / 0 |
| Belt clamp block (Part 5) | **Feature tree:** stepped extrudes, chamfers, 3 Ø3.2 holes | 3509.498 | 3509.498 | 0 / 0 |
| Belt clamp plate (Part 4) | **Feature tree:** 1 extrude, 0.5 chamfer | 3970.275 | 3970.275 | 0 / 0 |
| Carriage top plate (Part 1) | Imported body | | | |
| Carriage fan plate (Part 3) | Imported body | | | |
| Belt clamp (Part 7), (Part 8) | Imported body | | | |
| 3010 fan mount (Part 6) | Imported body | | | |
| Part cooling duct (Part 10) | Imported body | | | |
| Probe mount (Part 6) | Imported body | | | |
| Rear gantry end + end cap | Imported body | | | |
| Front gantry end + end cap | Imported body | | | |
| AWD motor idler V2 (front, rear) | Imported body | | | |
| Bent bracket, Cable chain mount, 1 inch tube (X beam) | Imported body | | | |

Every part has the colour it had in Onshape, taken from the Parasolid file (`scripts/colour.py`).

What stopped the others:
- Belt clamps, the probe mount, the cable chain mount and the X beam came within 15 to 150 mm³. The difference is one fillet or chamfer loop that OpenCascade would not build.
- The gantry ends, end caps and top plate came out as several separate bodies, because their stepped sections only touch along curved faces.
- The 3010 fan mount, bent bracket and motor idlers have profiles the recogniser couldn't close into sketch regions.
- The cooling duct is a freeform shape that a sketch-and-extrude tree can't represent.

Hand-modelling any of these in rCAD is possible if you want one parametric. Say which.

## STEP files

`step/` has one STEP per printed part, in its local frame and named after the part, ready to slice. These are converted straight from the Parasolid, so they are exact for every part, including the imported ones.

## Known limits

- Validity: 150 of 157 bodies pass OpenCascade's check. The cooling duct (Part 10) has some zero-area faces from the export. It renders and slices, but booleans on it may fail. Six frame and extruder parts (Z idler mount, Corner_B, bed mount, Z carriage mount, Sherpa housing) have the same issue.
- The Sherpa Mini's four knurled heat-set inserts mesh coarsely on screen, because the fine mesh takes minutes. The geometry itself is exact.
- Instances are fixed, with no mates. The Onshape mates are not in a Parasolid export.

## Scripts

These are kept for reference, and they use scratch paths.
- `scripts/x-carriage.rhai` rebuilds the whole document (`rcad script x-carriage.rhai`).
- `scripts/asm.py` generated it from the Parasolid tree. `specs.json` lists every body's placement.
- `scripts/analyze2.rhai`, `emit.py`, `one.py`, `cmp.rhai` and `run1.sh` are the feature recogniser and its comparison check.
- `scripts/xtdump/` is the standalone dump tool built from rCAD's `parasolid.rs`.

## Changes on 2026-11-10

- **Spinning parts.** Revolute mates now hold the 3010 blower's impeller (both halves) on its pin, the Sherpa Mini's drive shaft (with the 50T gear, the drive gear and the set screw fastened to it), the Sherpa idler gear on its shaft, and the six GT2 idlers on the gantry ends. A gear relation (ratio 1, opposite directions) couples the two Sherpa filament gears. The 40 mm fan is a single body, so it can't spin. The motor's 10T pinion is part of the NEMA14 body, so it doesn't spin either.
- **CoreXY drive.** Two NEMA 17 steppers (40 mm) now sit in the motor pockets of the AWD motor idlers, shaft down: Motor A on the rear mount, Motor B on the front. Each has a revolute mate to the frame. Two **belt** relations (pitch radius 40/2π mm, a GT2 20T pulley) tie them to the X and Y sliders: Motor A turns with X + Y, Motor B with X − Y. Moving the toolhead 60 mm in X turns both motors 1.5 turns, and moving it 80 mm in Y turns them 2 turns in opposite directions. Which motor is A and which is B is a guess.
- **Needs rCAD with the belt relation** (PR #129) to open. `X-carriage-no-belts.json` has everything except the two belt relations and opens on master at or after PR #120. The file as it was is the first commit in the history.

## Changes on 2026-11-11: enclosure panels and front door

- **Panels.** A new Part Studio, **Enclosure panels**, holds four 3 mm aluminium (6061) panels and the 6 mm polycarbonate front door. They are plain sketch-and-extrude features in world position, and the thicknesses are the variables `panel_t` (3) and `door_t` (6).
  - The printer's front is −X. The frame's own `back_panel_spacers` sit on the +X side.
  - Side panels sit on the existing 1 mm side spacer strips. Right side (−Y): y −27.5 to −24.5. Left side (+Y): y 477.5 to 480.5. Both are 459 × 509.2 mm (x −25.5 to 433.5, z 81 to 590.2), so they lap the back panel's edges.
  - Back panel: 500 × 509.2 mm on the 6 mm back spacers, at x 430.5 to 433.5. The 50 mm bay behind it (x 433.5 to 474.5) stays outside the enclosure.
  - Top panel: 459 × 508 mm on the top rails (z 590.2 to 593.2). It laps the side panels.
  - Bottom: the frame already has `Bottom_pannel` (3.175 mm, inside on the bottom rails), so no new bottom panel was added.
  - Front door: 500 × 509.2 mm, 6 mm PC, R5 corners. It is hinged on the left side (+Y) when you face the front. It sits between the hinge arms and the frame (x −34.8 to −28.8, 3.3 mm off the frame), screwed to the arms' flat face. Each hinge has a cut-out on the door edge and two Ø3.4 holes, 23 and 38 mm in from the edge. The cut-out follows the K3 door DXF: 14 deep over 73 mm, with 21 deep lobes where the bearing blocks' mounting feet pass through.
- **Hinge: the real Annex Gasherbrum K3 door hinge.** These are the published STLs from github.com/Annex-Engineering/Gasherbrum-K3, `Release_1_2/STLs/Summit_Enclosure/Front_Panel_Hinges_and_Locks` (ANNEX Engineering License Agreement). Copies are in `k3-hinge/`.
  - They are imported as meshes into the **Annex K3 door hinge** Part Studio, so they are exact but not editable.
  - Each hinge is three parts: the door arm, with bearing block 2 above it and bearing block 1 turned over below it. There are two hinges, centred at z 156 and z 515.
  - The pivot is vertical at x −38.35, y 485, which is 13 mm in front of the frame's front face and 8.5 mm outside the left edge. The blocks bolt to the front face of the front-left upright, with an M5 screw on the upright's slot centre (y ≈ 466). The door sits on the arms' flat face, on the frame side (fixed 2026-11-11: it was first on the arms' outer side).
  - **What's approximate:** the published files are STLs, not an assembly. I placed the parts from their geometry: the arm's door-screw holes and the block rings line up on one axis, and I matched the screw spacing to the K3 door DXF. There is a 0.5 mm gap above and below the arm for the bearings. The handle and magnet catch from the same folder are not added.
- **Assemblies.** **Enclosure** holds the four panels and the four bearing blocks, all fixed. **Front door** holds the door and both arms. Both are inserted into **Printer**: Enclosure is fixed (instance 15) and Front door is instance 16. In X-carriage-no-belts.json they are instances 13 and 14, and the door mate is 15.
- **Door mate.** The revolute mate **Front door hinge** (mate 17) joins the door to Enclosure on the pivot axis, with limits −240° to 0°. At 0° the door is shut, and negative angles open it outwards. A sweep in 5° to 15° steps found no contact until about 245°, where the folded-back door touches the left side panel. The limit is 240°. Dragging the door past a limit in the GUI pulled it off its hinge. rCAD PR #134 fixes that. Until it merges, don't drag the door past either end.
- **Checks.** The panels' bounding boxes were checked against every frame part. They touch the spacers and rails and don't overlap anything. The door and arms don't touch the blocks or panels anywhere from 0° to 240°. This was checked in a small test document, because rCAD's interference check times out on the whole Printer.
- **Files.** X-carriage.json and X-carriage-no-belts.json both have the enclosure. The file as it was before this change is in the history (commit "Spinning parts and the CoreXY drive"). Renders are in `renders/enclosure-*.png`.

## Changes on 2026-11-11: PIR insulation

- **What.** A new Part Studio, **PIR insulation**, holds eight 25.4 mm (1 inch) PIR foam boards: the base, the top, the back (lower and upper) and both sides (lower and upper). The thickness is the variable `pir_t`. The assembly **PIR insulation** holds them, fixed, and is in **Printer** as instance 18 (instance 16 in X-carriage-no-belts.json). Hide that one instance to see the printer without it. No material is set, because rCAD's only foam (Urethane foam, 0.24 g/cm³) is about seven times denser than PIR.
- **Where the boards sit.** Each wall board sits in the bay between the extrusions, flat against the inside of its aluminium panel, and stands 4.4 mm (sides) or 0.6 mm (back) proud of the extrusions' inner faces.
  - **Base:** on top of the existing `Bottom_pannel`, z 104.18 to 129.58, over the whole panel. Notches go round the four uprights.
  - **Top:** the full top bay between the top extrusions, z 564.8 to 590.2, under the top panel.
  - **Back:** x 405.1 to 430.5 against the back panel. Lower board z 129.6 to 401 (sits on the base board), upper board z 421 to 570.2.
  - **Sides:** right (−Y) y −24.5 to 0.9, left (+Y) y 452.1 to 477.5. Lower boards z 129.6 to 398 (they stop under the `backer-y-axis` strips under the mid rails), upper boards z 468 to 564.8 (they stop under the top board).
  - **Front (door):** not insulated, so the PC door stays clear.
- **Cut-outs.** Every frame part, motor and moving part was checked against every board. Moving parts were checked over their full travel: the gantry over X 22 to 351, the toolhead over X and Y, and the bed over Z 126.2 to 352.9. Each overlap became a rectangular cut-out with 2 mm clearance. Each cut-out is a feature named after what it clears. If the part reaches through the board, the cut goes through. If not, it's a pocket from the side the part comes from.
  - **Base:** through holes for the three Z rails and their MGN12H blocks. 18.8 mm pockets from below over the three Z motor mounts, plus shallow ones over the Z motor enclosure caps. 21.6 mm pockets from above where the Z carriage mounts come down at the bottom of Z travel. At the lowest Z the bed frame clears the base board by 5.9 mm, so Z travel is unchanged.
  - **Sides, lower:** a vertical groove for the Z rail (6.4 mm deep) and for its MGN12H block over its travel (3.4 mm). A notch through at the top for the Z rail top mount.
  - **Sides, upper:** the gantry ends ride flush with the frame's outer face, so there's no room for a board where they travel. That leaves an uninsulated band from the mid extrusion up to z 468 along both sides (47 mm above the extrusion). There's also a notch through for the AWD motor idler at the back corner.
  - **Back:** a 1.5 mm groove for the rear Z rail. A 21.5 mm pocket for the rail's top mount. 21.4 mm pockets for the AWD idlers and motors in the upper corners. 6 mm rebates on the panel side over the back-panel spacers.
  - The NEMA 17 bodies sit 1.6 mm from the upper side boards, and the gantry's 695 bearings sit 1.8 mm away. Both are just inside the 2 mm clearance, so they get no pocket.
- **What's assumed.** The cut-outs are inferred from the model, not from your boards. The model has no wiring, cable chain runs, fans or electronics, so any pass-throughs for them aren't cut. The cut-outs are rectangles around each part's bounding box, so they are a little generous on round or angled parts.
- **Checks.** All eight boards build with no feature errors, and their volumes match an independent calculation of the same cuts. The clash check uses bounding boxes, which over-cover every part, so a board can't touch a part's real shape when it clears the box. rCAD's own interference check on the whole Printer still times out.
- **Renders:** `renders/pir-printer.png` (enclosure and door hidden) and `renders/pir-boards.png`.
- **Scripts:** `scripts/pir/` regenerates the boards: `walk.py` + `wb.py` (world bounding boxes of every part), `gen.py` (boards and cut-outs, `boards.json`), `mk.py` (the rCAD run script) and `splice.py` (adds the studio and assembly to the document).

## Changes on 2026-11-11/12: chamber heater

- **What.** A PTCYIDU 500 W 110 V PTC fan heater (Amazon B0CP1XPW67), modelled as its measured envelope, **125 × 80 × 87 mm**. Which face the air leaves from isn't known yet. `scripts/heater/mkheater.py` rebuilds the heater and its cut-outs, and `splice_h.py` adds them to the document.
- **Where.** The back-right corner (−Y side), low, behind the bed: x 343.1 to 423.1, y 20.9 to 145.9, z 139.6 to 226.6. That's 80 mm deep (front to back), 125 mm wide along the back wall and 87 mm tall.
  - Why there: it's the only spot that's free over the whole travel and low in the chamber. The bed covers almost all of the floor and comes down to 5.9 mm above the base board, so nothing fits under it. Behind the bed plate (MIC6 ends at x 324.6) there are two 80 mm deep pockets, one each side of the rear Z rail. The strip in front of the bed is also about 80 mm deep, but it's behind the uninsulated door.
  - No side of the heater fits in 80 mm with room to spare, so it is set 18 mm into the lower back PIR board.
  - Clearances, from swept bounding boxes over all X, Y and Z travel: 18.5 mm to the bed plate's back edge (at the bottom of Z), 20 mm to the right side PIR, about 65 mm to the rear Z rail's carriage, and about 170 mm below the gantry and toolhead.
  - Airflow: if the air comes out of a 125 × 87 face, face that side into the chamber, toward the rear Z rail (+Y). If it comes out of the top, it blows up the back wall. It can't blow forward (out of an 80 mm side) here, because that face is against the back wall.
- **Stand.** Two 10 mm placeholder legs under the heater (60 mm long, stopping in front of the back board), standing on the aluminium `Bottom_pannel` through the base insulation. They hold the heater 10 mm above the foam.
- **Cut-outs.**
  - PIR back, lower: a 129 × 91 mm recess, 20 mm deep from the chamber side (5.4 mm of foam stays behind it), at y 18.9 to 147.9, z 137.6 to 228.6. It stays 2 mm clear of the back-panel spacer rebate.
  - PIR base: two through slots for the legs (64 × 14 mm each, 2 mm clearance).
  - PIR back, lower: a 24 × 24 mm through hole for the power cord, centred at y 83.4, z 183.1.
  - Back aluminium panel: a Ø16 mm hole behind it for a cord grommet.
- **Model.** Part Studio **Chamber heater** (variables `heater_x`, `heater_y`, `heater_z`), assembly **Chamber heater**, in Printer as instance 19 (instance 17 in X-carriage-no-belts.json). The cut-outs are new features at the end of the PIR insulation and Enclosure panels studios. The file before the heater is in the history.
- **Renders:** `renders/heater-overview.png` and `renders/heater-closeup.png` (door and panels hidden, bed at the bottom of Z).

## Changes on 2026-11-15: Trad Rack filament changer

- **What.** The Annex Engineering **Trad Rack**, from the official CAD in github.com/Annex-Engineering/TradRack (`CAD/Trad_Rack_R1_2024-03-04_STEP.7z`, the `trad_rack_(default)` configuration, CC BY-NC-SA 4.0). That file has 14 lanes and the Nebula board box. Jonas's unit has 8 lanes and no Nebula box, so lanes 8 to 13 and the Nebula box, TradBoard and 40 mm fan are **hidden** instances (288 of the 840 bodies; see `scripts/tradrack/hide.py`). Unhide them in the **Trad Rack** assembly to get the full unit back. Names and colours come from the STEP.
- **Where (from Jonas's photo, 2026-11-15).** It's on the side panel opposite the door hinges, the latch side: the hinges are the K3 bearing blocks on the far edge of the door in the photo, and the brackets with pins next to the Trad Rack are the latches. With the photo taken from the front corner, door on the left and that panel on the right, it's the −Y panel (the right side as you face the door). The door stays hinged on +Y as the model has it.
  - The two K3 side mount brackets screw flat to the outside of the panel with M3 screws, **drilled and tapped into the 3 mm aluminium**.
  - The extrusion runs front to back. The lane inputs face down and the cable chain is on top. The selector's belt motor is at the rear end, and the idler is at the front.
  - The extrusion centre is at z 333. The front bracket's screws are 36.6 mm behind the panel's front edge (x 11.1), and the rear bracket's are 300 mm behind that (x 311.1, the spacing in Annex's CAD).
  - **Not matched yet.** Jonas's extrusion is longer than Annex's 280 mm: it sticks out past the front edge of the panel and runs back to the rear edge. The model keeps Annex's length and bracket spacing, so its extrusion spans x 21 to 301. The selector is where Annex's file parks it (mid-rail), not at the rear end as in the photo.
- **Mounting holes.** "Trad Rack mounting holes (4x M3 tapped)" in **Enclosure panels** cuts four Ø2.5 tap-drill holes in the right panel at x 11.1 and 311.1, z 297.25 and 383.0. The M3 × 16 screws stand 7 mm past the panel, so "Cut-out: Trad Rack screw tips" in **PIR insulation** cuts four 8 × 8 mm pockets, 10 mm deep, into the outer face of the right lower board.
- **Model.** Part Studio **Trad Rack** (one STEP import feature), assembly **Trad Rack** (840 fixed instances), in Printer as instance 20 (instance 18 in X-carriage-no-belts.json). The pose is a 180° turn about Z, then t = (166.7, −87.1, 311.5). Nothing moves: the selector and the extruder arm are fixed where the STEP has them.
- **Size.** The STEP import adds about 40 MB, so the json files are now about 59 MB.
- **Files.** The files before this change are in the history. `scripts/tradrack/`:
  - `imp.json`: the import. It needs rCAD with PR #128, so names and colours survive.
  - `hide.py`: which bodies to hide, written to `hide.json`.
  - `mkholes.py`: the holes and pockets, run on the no-belts file. The two studios are then copied into the belts file.
  - `splice_tr.py`: adds the studio, the assembly and the Printer instance.
- **Renders:** `renders/tradrack-overview.png`, `tradrack-closeup.png` and `tradrack-mount-holes.png` (panels and door hidden).

## Changes on 2026-11-16: webcam

- **What.** A chamber camera high on the right wall, screwed to the bare aluminium side panel with two M3 screws into tapped holes, looking across the bed and 30° down (first drawn under the front rail, then the rear rail, moved to the wall on 2026-11-17 because of the cable chain). The camera is a Logitech C270 with its case removed, with a 2.1 mm M12 wide-angle lens. The mount is a closed two-part box around the board with a rounded outline (2026-11-18): the front part includes the M12 lens holder, and the back part is a wedge base that screws to the panel and holds the box with two M3 × 20 screws. Streaming (crowsnest) was installed on the Pi the same day. `webcam/README.md` has the measurements, the clearances, the print notes and the streaming setup (crowsnest and Moonraker config files are next to it).
- **Model.** Part Studio **Webcam** (the printed box and back, plus reference blocks for the board and lens), assembly **Webcam**, in Printer as instance 21 (instance 19 in X-carriage-no-belts.json).
- **Insulation.** Jonas's printer has no upper side insulation boards, so "PIR right side, upper" and "PIR left side, upper" are hidden in the **PIR insulation** assembly. Nothing else changed.
- **Not checked.** Wires or tubes along the right wall aren't modelled, and neither is what sits on the outside of the panel where the two M3 holes go.
- **Renders:** `renders/webcam-wall.png`, `webcam-wall-close.png` and `webcam-mount-side.png` (from inside the chamber, door and Trad Rack hidden). **STEP:** `step/Webcam mount + bezel.step`. The STLs for printing are in `webcam/print/`.
- **Scripts:** `scripts/webcam/mkbox.py`, `print_files.py`, `hide_upper_pir.py` and `splice_cam.py`.

## Changes on 2026-11-16: purge bucket and nozzle brush

- **What.** A purge station for Trad Rack toolchanges. A mount bolted to the frame carries a silicone nozzle brush and a drop tray; a separate bucket hangs below them and comes out on its own (split on 2026-12-29, Jonas's request).
- **The old wiper comes off.** The pad arm on the gantry's left end (`Bent bracket (Part 1)` in **X gantry**) would pass through the fixed brush, so it has to be removed from the machine. It is hidden in the model, not deleted: unhide it in **X gantry** to get it back.
- **Where.** In the gap between the bed's left edge and the left side wall, on the left mid frame rail (the 2020 the Y rail sits on). Left is +Y, the door-hinge side, the same side as the filament cutter.
  - The nozzle can go about 20 mm past the left edge of the bed (bed edge y 382.8, nozzle up to y 402 in the model, which is the hard stop and the firmware's X0; `position_min` is −5, but there is no travel left there). The brush and the purge spot both live in that strip.
  - The bucket is at x 97.5 to 223.5, behind the front-left Z rail parts (which end at x 95) and in easy reach of the door. The bed frame doesn't reach into this part of the gap (its cross bar and Z carriage are at x 53 to 83), so the bucket clears the bed over its whole Z travel.
  - **Front half: the brush** (x 115.8 to 152.8, y 392.3 to 400.3). **Behind it: the drop tray** (x 168.5 to 192.5), with the purge spot at x 180. The Beacon trails 15 to 49 mm behind the nozzle, so with the brush in front it is over the open middle while the nozzle is on the brush.
- **Bucket.** 126 long (front to back) × 66 wide × 145 deep to the back wall's rim, 2.4 mm walls (bed side 2.2), open top, over 1 litre. Outside: x 97.5 to 223.5, y 384.3 to 450.5, z 215 to 360 (the other walls reach z 398.8). Nothing is attached to it.
  - Two tabs at the ends reach up to z 422.7, past the ends of the station, and hang on the mount's pegs.
  - The end walls and the bed-side wall reach up to 3 mm below the nozzle tip (z 398.8; Jonas, 2026-12-30: as high as possible, to catch more). The bed-side wall runs in front of the brush holder and the tray, so it has no cutouts (Jonas, 2027-01-01; `renders/purge-bucket-v2.png`): 1.5 mm to the tray and 1.5 mm to the bed's edge. Jonas measured 5.3 mm from the bed's edge to the tray, the model has 5.2. **The brush holder's two screws need countersunk heads**: cap heads (3 mm) would touch this wall. The back wall stays 42 mm below the tip (z 360), because it slides out under everything on the mount. The underside (z 215) stays above the bed's top when the bed is parked at END_PRINT's Z215 (z 186.8), so the bucket slides out over a lowered bed.
  - The bed-side wall is 6.7 mm from the bed plate's edge.
- **Brush, adjustable height.** A silicone nozzle brush, 37 × 8 × 4.2 mm (measured by Jonas on 2026-12-29), glued in a 37.4 × 8.4 pocket, 1.5 deep, on a separate printed holder. The holder slides on the front of the mount's beam: 1.2 mm up and 4.5 mm down from the drawn position, held by two M3×10 screws from the bed side (countersunk, about 1.3 mm proud of the slots: the bucket's wall is 3 mm in front) into M3 nuts dropped into slots in the beam's top. As drawn the bristle tips are 1.0 mm above the nozzle tip, which is 13.3 mm above the beam's top, so it can be set with a caliper. The upper stop keeps the pocket walls 0.5 mm below the nozzle tip in the model. `BR_L`, `BR_W`, `BR_H`, `ENGAGE`, `UP`, `DOWN` in `mk.py`. Another brush size changes only the holder: the screw holes in the mount stay put.
- **Drop tray, worked by the toolhead (2026-12-29, Jonas's idea).** No motor. The tray hangs open at 37° on a hinge (an M3 × 50 screw through two cheeks on the mount, y 427.5, z 419.5), pulled down by two M6 nuts in its underside. The left edge of the toolhead's fan plate (25 mm left of the nozzle, z 424 to 434) pushes a lever on the hinge and lifts it, only in the last 7 mm of X travel. So X sets the gap under the nozzle: 12 mm at X0, 15 at X1, 18.6 at X2, then open.
  - Purging: stand still at X1, let the filament pile up in the cup, cool it, then drive back in Y. The lever lets go, the tray drops, and the mount's rear cheek, which runs forward as a wall (top z 399.5, 2.3 below the nozzle), knocks off anything still on the nozzle.
  - The lever's nose has 45° ramps both ways, so a toolhead passing at small X just pushes it aside.
  - The tray bolts to its arm in slots (1 up, 3 down). The top needs a non-stick cover, such as adhesive PTFE tape, wrapped round the front edge so it also holds the nuts in.
  - X0 is the hard stop (sensorless homing, `position_endstop: 0`), so the tray can't be pushed higher than drawn, as long as the plate stops where the model has it. Jonas measured 29.5 mm from the rail's inner face to the plate's left edge at the stop (2026-12-29), the same as the model. Still check the tray by hand, motors off, before homing with the bucket fitted. If the plate ever stops short, print the arm with a longer nose: `mk.py arm 1.5` (reach in mm).
- **Cup in the tray (2026-12-29, Jonas's idea, after Bambu).** The tray's top is a cup, centred on the purge spot (x 182.8), with its floor 15 mm below the nozzle at X1, about what a Bambu P1 has. X stands still while purging; the tray only tips to drop the blob. Walls 11.5 mm high at the front, the back and the hinge side, with their tops below the nozzle at any X. The bed side is open and the cup widens that way (21.6 to 23.8 mm at the floor), so the blob slides out when the tray hangs. Same arm and screws as the flat tray. Not yet tried on the machine.
- **PTFE wiper (2026-12-31, Jonas's idea, instead of silicone sheet).** A 21 mm piece of 4 × 3 mm bowden tube lies across the nozzle's way from the tray to the knock-off wall, 0.3 mm above the nozzle tip where the nozzle crosses it at X1. It is a push fit in a sloping blind hole in a printed holder (`mk.py wiper`), held at that end only, so it bends down as the nozzle passes. 4 × 2 tube fits too but is stiffer. The holder sits on the front of the wall with two M3×8 screws in 2.5 mm holes, slotted for ±1 mm of height; its top is level with the nozzle tip, out of the nozzle's reach. The mount printed on 2026-12-29 doesn't have the holes: drill them through the holder. Keep the tube under 1 mm above the nozzle tip, because the Beacon passes over it, and never let a hot nozzle stand on it (PTFE breaks down above about 260 °C). ![PTFE wiper](renders/purge-wiper.png) Not yet tried on the machine.
- **Bucket details.** A finger ledge inside the front wall to lift it by, and three slots in the front wall to see how full it is.
- **Mount.** One part: a 138.5 × 20 × 6 mm plate on the inner face of the rail, held by two M5 button-head screws and T-nuts (x 155 and 229.5, on the slot centre, z 411, heads flush), with the brush beam, the tray's hinge cheeks and the knock-off wall growing out of it. **v2 (2026-12-31, Jonas's request):** both screws can be reached from the bed side with the brush, tray, wiper and bucket all in place (before, the tray arm covered the one at x 187). The first is between the brush beam and the hinge; for the second the plate runs 12.5 mm further back, past the bucket's rear tab. The filament cutter isn't in the model: check that this bit of rail is free. `linkage.py` checks the way in. Everything else, the bucket's pegs included, is unchanged and fits both mounts (`renders/purge-mount-v2.png`). The two pegs (x 104 and 217, 5 wide, 7 long) slope up at 45° away from the rail, so the bucket's weight pulls its tabs against the plate.
- **Taking the bucket out.** No tools: lift it 3 mm, then pull it straight toward the bed until it is out from under the station. The brush and the tray stay on the frame, so their settings don't change. The bed must be down and the gantry away: the macro `PURGE_BUCKET_SERVICE` does both. `linkage.py` checks the whole move with the tray hanging and the brush at its lowest (at least 1 mm clear).
- **Clearances** (bounding boxes, moving parts swept over their full travel, wiper arm removed): bed plate 1.5 mm, pocket walls 1.7 mm below the nozzle tip as drawn, Y-rail carriage 3 mm above the bucket's tabs and 6 mm beside them, left PIR board 1.6 mm behind the bucket. The Trad Rack and the chamber heater are on the other side (−Y).
- **Printing, no supports.** ASA or ABS (it lives in the heated chamber and catches hot plastic).
  - Bucket: open side up, 207.6 mm tall. Nothing overhangs past 45° except the tops of the two windows, which are 6 mm bridges.
  - Mount: on its back (rail face down), 64 mm tall. Everything grows from the plate at 45° or steeper; only holes and nut slots bridge.
  - Brush holder and tray arm: standing on their front end, so the profile prints flat and only holes and slots bridge. Tray: on its flat underside. Wiper holder: on the face that goes against the wall.
  - `step/Purge bucket.step`, `step/Purge station mount.step`, `step/Purge brush holder.step`, `step/Purge tray arm.step`, `step/Purge drop tray.step` and `step/Purge wiper holder.step` are in local frames, already in these orientations.
- **What's assumed.**
  - The Beacon and the part cooling duct. In the model the duct's lip is 1.0 mm above the nozzle tip, level with the bristle tips, and the Beacon is drawn 1.5 mm *below* the tip, which can't be right on the machine. If the Beacon really sits less than 1 mm above the nozzle tip, it will touch the bristles when the nozzle is at the front of the brush. Silicone gives, but check it.
  - The model has no wiring, bed heater leads or flex-plate tab on the left edge. If something sticks out past the plate's left edge between x 97 and 224, move the bucket (`X0`, `X1` in `mk.py`).
  - Firmware positions are estimates: X0 is y 402 (confirmed by the 29.5 mm measurement), but the Y offset is only known to about ±6 mm (x ≈ Y + 33). Purge spot ≈ X0.4 Y147, brush centre ≈ X5.7 Y101.5. Jog there and check before turning the macros on.
- **Model.** Part Studio **Purge bucket** (plain sketch-and-extrude features in world position), assembly **Purge bucket** (bucket, mount, brush holder, tray arm, tray (drawn up), wiper holder, PTFE tube and the brush, fixed), in Printer as instance 36 (instance 34 in X-carriage-no-belts.json). The files before this change are in the history.
- **Macros.** In JonasMerrell/simplecore-config, `config/purge.cfg`: `PURGE_AND_WIPE` makes blobs of up to 60 mm of filament on the tray, drops each into the bucket, then runs the nozzle along the brush. Trad Rack's `post_load_gcode` calls it after each load during a print once `_PURGE_VARS.enabled` is True.
- **Scripts:** `scripts/purge/mk.py` writes the rCAD run script for the studio (`rcad run run.json`), `splice.py` adds it to the documents, or updates it if it's already there. `mk.py bucket|mount|holder|arm|tray|wiper` exports one part as STEP and STL in its print orientation. `linkage.py` simulates the lever and tray on the real shapes (gap at each X, clearance over the swing, toolhead passing sideways) and taking the bucket out. `clearance.py` makes the renders.
- **Renders:** `renders/purge-purge.png`, `side-purge.png` (tray held up), `purge-drop.png` (tray dropped), `purge-brush.png` (only the toolhead's low parts and the bucket shown) and `purge-bucket-parts.png`.

## Changes on 2026-11-17: top lid with gas springs and a seal

The top panel is now a lid hinged along the back, turning on two printed corner hinges with 623 bearings, held shut and held open by two over-centre gas springs outside the side panels, with a hollow silicone seal on the top extrusions and the top PIR board bonded underneath. Details, numbers and renders: [`lid/README.md`](lid/README.md). Scripts: `scripts/lid/`.
