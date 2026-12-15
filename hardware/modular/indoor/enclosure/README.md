# Modular indoor enclosure

Part of the [modular indoor monitor](../README.md) (wiring, parts and firmware are there).

**[Interactive 3D view](https://sebacn.github.io/firmware-one-openair/hardware/modular/indoor/enclosure/viewer/)** · **[Module layout editor](https://sebacn.github.io/firmware-one-openair/hardware/modular/indoor/enclosure/viewer/editor.html)**

The modular indoor monitor uses the same modules as the outdoor one (SPS30, SHT45, SGP41, SCD41), with a WEMOS LOLIN S2 Mini (ESP32-S2, D1 mini size) as the controller instead of the LOLIN32, and without the M8 connector: the S2 Mini is powered from its own USB-C socket. The enclosure has two parts, both made from AirGradient's 3D-printable DIY PRO indoor enclosure. Every module is held on the inside of the front cover, and the back case is a flat lid that hangs on one keyhole. The whole enclosure is 129.6 × 57.6 × 23.3 mm with 2 mm walls (AirGradient's is 131 × 131 × 36 mm): it is much shorter, since the modules no longer use the top of the box. The outdoor enclosure is separate, in [`../enclosure/`](../enclosure/).

**Status: concept for review.** Not printed or fitted yet.

![Assembly](docs/assembly.png)

| Folder | Contents |
| --- | --- |
| [`base/`](base/) | AirGradient's DIY PRO enclosure STLs, unmodified |
| [`stl/`](stl/) | The two parts to print, and assemblies |
| [`viewer/`](viewer/) | Interactive 3D view (three.js page and its `assembly.json`) and the module layout editor (`editor.html`, `editor.json`) |
| [`docs/`](docs/) | PNG views and the layout drawing |
| [`tools/`](tools/) | Scripts that generate all of the above from `base/` |

## Parts

| Part | File | Size | Print |
| --- | --- | --- | --- |
| Front cover | [`stl/front-cover.stl`](stl/front-cover.stl): AirGradient's Upper Case with its walls run straight up to the seam, so all its vents are in it; clips and channels for every module, and a USB-C opening in the bottom wall | 129.6 × 57.6 × 19.5 mm | Front face on the bed, clips up, no supports |
| Back case | [`stl/back-case.stl`](stl/back-case.stl): a flat 2 mm back with a 1.8 mm rim (3.8 mm deep, straight edges) and a straight 1.5 mm lip inside the rim that drops into the front cover to line the two up; the lip is notched around the four screw posts. One keyhole at the top with a closed pocket for the screw head, four countersunk M2 holes for the case screws | 129.6 × 57.6 × 6.9 mm (3.8 mm rim + the keyhole pocket) | Outer (flat) face on the bed, as exported |
| Button door v1 | [`stl/button-door.stl`](stl/button-door.stl): presses the S2 Mini's button 0 from outside. A 2 mm door beside the button turning on a Ø2 rod in two clips on the front face; its corner comes out through a slot in the bottom wall next to the USB-C opening as the knob | 14.7 × 11.7 × 2.0 mm | As exported: lying flat, no supports |
| Button door v2 | [`stl/button-door-v2.stl`](stl/button-door-v2.stl): door v1 with a 6 × 6 × 2 mm fitting pad on its button side, centred on button 0. Printed deliberately too thick: sand or file it until the door just clears the button with the S2 Mini fitted. Use v1 or v2; both fit the same cover | 14.7 × 11.7 × 4.0 mm | As exported: lying flat, pad up, no supports |
| Assemblies | [`stl/assembly.stl`](stl/assembly.stl) (both parts with the modules), [`stl/assembly-open.stl`](stl/assembly-open.stl) (front cover with the modules), [`stl/sps30.stl`](stl/sps30.stl) (the SPS30 alone, in its place). GitHub shows STL files as a 3D model you can rotate and zoom; open one of these links there | | View only |

All outer walls are 2 mm: the side, top and bottom walls, the front face and the flat back are thinned from the outside (AirGradient's are 2.6 to 2.8 mm), so the inside is unchanged and the enclosure is 129.6 × 57.6 × 23.3 mm. The front face keeps its 1 mm rounded edge. The carrier plate and the cable box of the first version are gone. Both parts are 72 mm shorter than AirGradient's (129.6 × 57.6 mm outside): three slabs, 40, 27 and 5 mm, are taken out of each where the walls have the same section on both sides of the cut, and the top piece moves down each time. The last one is cut after AirGradient's window, the standoffs and the old screw posts are removed and before anything is added, so no module, clip or the window moved. The top wall's inside sits about 7 mm above the highest clip (the OLED's), which leaves room for the dust trays. The second slab also takes out AirGradient's shallow recess band in the middle of the outside of the side walls. The front and back are screwed together with the DIY PRO's four M2 case screws, now from the flat back with countersunk heads.

![Back case](docs/back-case.png)

## Layout

![Layout](docs/layout.png)

The enclosure hangs on the wall on the top keyhole. Air enters through the openings in the bottom wall and the side-wall slits, and leaves through the vents in the top wall. The seam is straight and sits 4.5 mm in front of the back, so every vent is in the front cover: the top wall has two rows of five round-ended slots, 16.0 × 4 mm (12 mm straight between the round ends), spread evenly with about 7.3 mm of wall between them, over the same span as AirGradient's four seam vents: one row 2.5 mm below the seam and the second centred 7.5 mm in front of it. The bottom wall has no plain slots left: it has a grille under the SGP41, the USB-C opening under the S2 Mini with eleven 45° slashes round it (2 mm wide, round ends, 1.2 mm webs, about 142 mm² open: a band above the opening and a field each side), and the SPS30's two holes, with 1 mm round fillets on their outside edges. The SGP41 grille is a 13.6 × 13.6 mm square, centred on the sensor: four small L-shaped slits round the centre, an inner ring of four corner brackets and an outer ring of eight slits, all 1.2 mm wide with round ends and at least 1 mm of wall between neighbours (about 68 mm² open). The USB-C opening, a 13 × 8 mm rounded rectangle, is in the bottom wall in line with the S2 Mini's USB-C socket, so the cable hangs straight down. The inside faces of both side walls are flat from the front face to the seam (AirGradient's walls lean slightly, which left a crease where the straight extension starts). Both side walls have seven sloping slits, one set for the SCD41 and one for the SHT45.

![Vents](docs/vents.png)

Under the top wall, a dust tray sits under each pair of top vents: a 1.6 mm shelf standing on the front face, 2.5 mm below the top wall's inside, 1 mm wider than the slots at each end and reaching 1 mm past the back row of slots. Dust that falls straight in through a top vent lands on the tray instead of on the boards; air goes round the tray's ends and over its back edge. The two middle trays are cut short around the back case's keyhole pocket, which shields those slot ends itself (it leaves a 0.25 mm strip). The trays print with the front cover, face down, as upright fins.

![Dust tray](docs/dust-tray.png)

Under the SPS30 the bottom wall has one hole for its outlet and one for its inlets instead of plain vents. The SPS30's size and openings come from Sensirion's datasheet (fig. 7): 40.6 × 40.6 × 12.2 mm, with two long slits (the inlets, 14.8 mm) and a small opening (the outlet, 6.6 mm) on one face, and a plastic fixation clip standing 0.6 mm proud of that face at its lid edge; Sensirion's mechanical guidelines give it two air inlets and one outlet. It lies with its base on the front face and its lid (label side) toward the back case, its opening face right on the bottom wall: the wall is cut flat where it sits (AirGradient's wall leans in by up to 0.2 mm) and has a slot for the fixation clip, 10.6 × 1.8 mm (R0.5 corners), cut right through it as a third vent, with the same 1 mm fillet on its outside edge as the two holes. The sensor's body covers that slot on the inside, so it vents the case, not the sensor. The sensor isn't symmetric, so its small-opening end is then the end toward the middle of the enclosure (`SPS30_LID` in the build script turns it over). Each hole matches the opening behind it, 1 mm bigger each way (0.5 mm all round, R1 corners): 7.6 × 4.5 mm for the outlet (6.6 × 3.5) and 15.8 × 5.75 mm for the inlets (14.8 × 4.75). The sensor's face lies on the 10.6 mm of wall between them, which keeps the air it blows out from being drawn straight back in. The two bottom seam vents and added vents that used to be under it are gone.

![SPS30 chambers](docs/sps30-chambers.png)

Printable drawings: [`docs/drawings-A4.pdf`](docs/drawings-A4.pdf), three black-and-white A4 pages at 1:1: the front cover and the back case from both sides, with the main dimensions, and the closed enclosure from above, below and both sides. Print at 100 % (actual size) and check the 100 mm scale bar. [`docs/bottom-wall-A4.pdf`](docs/bottom-wall-A4.pdf) is one A4 page at 1:1 of the bottom wall from outside and inside, with every hole numbered and listed by position and size.
 All modules sit on the inside of the front cover, with their sensors facing the back case.

| Module | Mounting | Position |
| --- | --- | --- |
| LOLIN S2 Mini | WEMOS LOLIN S2 Mini (ESP32-S2, D1 mini form factor): 34.3 × 25.4 mm, modelled with a 1.0 mm PCB, the USB-C socket on top at one short end, the side-pressed 0 and RST buttons at both corners of that end (sticking out about 1.6 mm past the long edges), and two Ø2 mounting holes at the antenna end. Flat, 4.1 mm up, upright with its USB-C end down: the face of its USB-C socket sits 0.1 mm from the bottom wall's inside face (the board's end 0.7 mm from it), so the cable plugs straight in from below. Nothing touches the buttons: there are no clips at the USB-C end. It is located by a guide on each long edge 6.5–10 mm from the USB-C end, a Ø1.8 locating peg on a Ø3.6 standoff through the mounting hole on the SPS30 side, and a corner guide at that top corner. These have no snap lips: fix the board with a strip of double-sided foam tape on the shelves under its long edges (or a dab of hot glue), so the button door can't push it sideways. The other top corner and its hole lie over the OLED. Check that the holes are 2.5 mm from the long edges and about 3 mm from the antenna end on your board (`MCU_HOLES`). | Bottom middle, between the OLED and the SPS30 |
| SPS30 | Modelled from Sensirion's datasheet (fig. 7): 40.6 × 40.6 × 12.2 mm body, green lid with the label, QR pattern, screw and logo plate, black base, metal opening face with the two inlet slits and the outlet, the fixation clip, latch windows and the JST ZHR-5 socket in the far face. Flat, base on the front face and lid toward the back case, its opening face right on the bottom wall, over the two holes. Two corner guides on its inner side, without snap lips: fix it with double-sided foam tape on its base. | Bottom, opposite the S2 Mini |
| SGP41 | Flat against the bottom wall, sensor facing it (down), 3.6 mm from the wall, over its grille. Its two JST SH (STEMMA QT) sockets, 6.3 × 3.8 × 3.3 mm at the short ends on the sensor side, clear the wall by 0.3 mm, and the holder posts are notched round them (wires are soldered to the pads; no room is kept for plugs). Each of its two holder posts has three Ø2 mm holes through it, in the gap between the sensor and the wall, so air also reaches the sensor from the sides. The board slides into two U-channels standing on the front face and rests on the face. It is 17.8 mm tall, which is why the back case got 3.5 mm deeper. | Bottom wall, under the OLED, beside the S2 Mini |
| SHT45 | Upright against the right side wall (seen from the room, opposite the SCD41), held and vented the same way as the SCD41: its 25.4 mm length runs along the wall, 17.8 mm up from the front face, sensor toward the wall (2.6 mm gap); its two sockets clear the wall by 0.3 mm and the posts are notched round them, as on the SGP41. Held at both ends in U-channel posts; seven 13 mm slits through the wall (2.6 mm pitch) in front of its sensor, sloping down 45° to the outside; three Ø2 mm holes run up through its top post, in the gap between the board and the wall. | Right side wall, beside the OLED |
| SCD41 | Upright against the side wall, between the SPS30 and the wall: its 21.6 mm length runs along the wall, 13.4 mm up from the front face, sensor can toward the wall (about 0.5 mm gap). Held at both ends in U-channel posts, like the SHT45 and SGP41. Seven 13 mm slits through the side wall (2.6 mm pitch) let room air reach its sensor directly; they slope down 45° from the inside to the outside (1.2 mm passage, about 1.7 mm openings), the inner openings in front of the sensor, so dust can't fall in. Six Ø2 mm holes run up through its top U-channel post, in the gap between the board and the wall, so that air can rise past the sensor and out at the top. | Beside the SPS30, at the side wall |
| OLED (optional) | 1.3" I2C module to the vendor drawing WP013xL102B-01A: PCB 35.4 × 33.5 × 1.0 mm with four Ø3.1 holes 2.5 mm from the edges and a 14 × 4 mm notch for the panel's flex; glass 34.5 × 23.0 × 1.5 mm on 0.8 mm foam tape (3.3 mm from the glass front to the PCB back); viewing area 31.42 × 16.70 mm. Its viewing area is centred in the window (17 × 31.5 mm, 0.3 × 0.3 mm 45° chamfer outside). The glass lies in a pocket 0.3 mm bigger all round and 1.6 mm deep, on the window's 0.4 mm front skin; the PCB stands 0.7 mm off the inside face on the four corner guides' shelves; the guides have no snap lips, so fix it with a small piece of double-sided tape on each shelf. Toward the top wall the pocket is 2 mm longer across its whole width, with a 16 mm wide bay in its middle reaching 6 mm past its edge, at the same 1.6 mm depth: room for the panel's flex where it leaves the glass and wraps round the PCB. Its four pins (VSS, VDD, SCK, SDA) are on the edge toward the bottom wall. Solder its wires directly, without header pins: one corner of the S2 Mini lies 2.4 mm above its PCB. | Middle, where it was |

The DIY PRO board's four standoffs are removed from the front cover. All four case screw posts are moved into the corners, symmetric top-bottom and left-right, each tucked into the corner's curve (centre 3.3 mm from the inside face, with a web to the side wall); the SGP41's holder post leans on the bottom one beside it. The old posts' places in the inside face are filled. The posts run up to the seam (1.35 mm pilot), and the back case has short bosses on the inside of the back over them, with countersunk holes.

## Checks

- **Fit:** both parts and the module outlines were voxelized at 0.4 mm in their assembled positions. Nothing overlaps. The clips were also checked exactly against each module: they don't intrude into any board. The closest gaps to the back case are the SHT45 and SGP41 boards, about 1.6 mm. The back case's lip keeps at least 0.15 mm from the front cover all round.
- **Back case:** the SHT45 and SGP41 boards' top edges are 1.6 mm below the inside of the flat back. The keyhole has a closed pocket inside for the screw head, so the screw doesn't reach into the case.
- **Mesh:** each part is one closed manifold mesh, built with [manifold3d](https://github.com/elalish/manifold).

## Before you print

- **USB:** the opening is 13 × 8 mm (R1.5 corners), in the bottom wall, centred on the S2 Mini's USB-C socket, 10.75 mm in front of the seam. The socket's face is right at the wall's inside face, so a plug goes in its full depth through the 2 mm wall; overmoulds up to about 12.5 × 7.5 mm fit the opening. Check that your S2 Mini's USB-C socket is centred on the board's end and its PCB is 1.0 mm thick, as drawn; if not, change `MCU_USB`, `USB_CUT` or the MCU's `t` in [`tools/build_indoor.py`](tools/build_indoor.py).
- **Board sizes:** the clips and guides allow 0.3 mm around each board. Measure your modules and change `MODULES` if they differ.
- **Keyhole:** for a pan-head wall screw with a head up to 8.5 mm and a shank up to 4 mm; the pocket behind it is 3.5 mm deep. With one keyhole the monitor can swing a little on its screw: a small foam pad at the bottom of the back stops it.
- **Case screws:** M2, countersunk, 8–10 mm long, into the front cover's 1.35 mm pilot holes. AirGradient's own screws are pan-head; with those the heads stand 1–2 mm proud of the back.
- **OLED:** the module is the 1.3" one in the vendor drawing (`OLED_MODULE` in `tools/build_indoor.py`). These modules come with an SH1106 or an SSD1306 driver; the firmware drives the SH1106, so order that one. Measure your module before printing: if its glass sits elsewhere on the PCB or its stack is not about 3.3 mm, change `OLED_MODULE` and the OLED's place in `MODULES`. The window is AirGradient's, moved 14.65 mm sideways and 3.5 mm down (`OLED_SHIFT`); their glass pocket and PCB recess are filled and a pocket for this glass is cut instead.
- **Front mark:** "Ag" (AirGradient) is engraved 0.6 mm deep in the front face, left of the OLED window: DejaVu Sans Bold, capital 22 mm high, 42.3 × 28.5 mm overall (`FRONT_MARK` in `tools/build_indoor.py` sets the text, size, depth and place). It prints face down as recesses in the first layers, without supports. The islands inside the letters (the A's triangle and the g's bowl) print as separate patches on the bed in those layers; at this size they are 26 and 52 mm², so they stick (at 14 mm the A's was 11 mm² and could lift). Rub paint or a paint marker into the letters and wipe the face for contrast.
- **Button 0:** the S2 Mini's button 0 (SPS30 side) is side-pressed by the door: slide its knob, which stands 2 mm out of the bottom wall, toward the USB-C opening. The door is a 2 mm plate standing beside the button on a Ø2 rod along its lower edge; the rod snaps into two clips on the front face's inside, one built onto the outer face of the S2 Mini's side guide and one by the bottom wall. The knob is 8.7 mm above the rod and the button 4.9 mm, so the knob moves 1.8 times as far as the door at the button: about 0.25 mm takes up the 0.15 mm gap, and at 0.8 mm, where the slot's end stops it, the button is pressed about 0.3 mm. The button's own spring swings it back. Fit it before the S2 Mini, with the back case off: lower it in about 4.5 mm short of the bottom wall with the rod about 2.4 mm above the clips, slide the knob out through the slot, then press the rod down into both clips ([`docs/button-door-fitting.png`](docs/button-door-fitting.png)); the slot is that much taller than the knob. Door v2 ([`docs/button-door-v2.png`](docs/button-door-v2.png)) is the same door with a 6 × 6 mm pad, 2 mm thick, on its button side: it is printed overlapping the button (1.85 mm into the actuator, 0.25 mm into its body and the S2 Mini's edge), so sand or file it flat, a little at a time, until the S2 Mini fits and the door rests just clear of the actuator; that takes up the printing and board tolerances that the fixed 0.15 mm gap of door v1 doesn't. Drawings: [`docs/button-door.pdf`](docs/button-door.pdf). The USB-C slashes next to the slot are cut back to keep 1.2 mm of wall around it.
- **Not yet printed or fitted.**

## 3D viewer

[`viewer/index.html`](https://sebacn.github.io/firmware-one-openair/hardware/modular/indoor/enclosure/viewer/) shows the assembly as it hangs. You can rotate, zoom and tap parts, make the front cover and back case see-through, cut a section, pull the back case away, and hide any part. To open it locally, run `python3 -m http.server -d hardware/modular/indoor/enclosure/viewer` and open http://localhost:8000.

[`viewer/editor.html`](https://sebacn.github.io/firmware-one-openair/hardware/modular/indoor/enclosure/viewer/editor.html) is a module layout editor. It shows the housing as a bare shell (without the module clips, holders and SPS30 holes, which depend on where the modules sit) and lets you drag each module, nudge it in 0.1–5 mm steps, or turn it in 90° steps. It warns when module outlines overlap or leave the inside of the case, and produces a layout text (moves in mm seen from the room, plus each module's new box in the build frame) to paste into a request for updating `tools/build_indoor.py`. The layout is kept in the browser.

## Regenerating

From the repository root, with Python 3, numpy, matplotlib and manifold3d (`pip install manifold3d`). `render_3d.py` also needs Pillow and Playwright with Chromium (`pip install playwright`, then `playwright install chromium`), and network access to load three.js:

```
python3 hardware/modular/indoor/enclosure/tools/build_indoor.py    # stl/front-cover.stl, back-case.stl, button-door.stl, assemblies
python3 hardware/modular/indoor/enclosure/tools/render_indoor.py   # docs/layout.png, back-case.png, vents.png, dust-tray.png, sps30-chambers.png
python3 hardware/modular/indoor/enclosure/tools/drawings_pdf.py    # docs/drawings-A4.pdf (1:1, A4)
python3 hardware/modular/indoor/enclosure/tools/export_viewer.py   # viewer/assembly.json
python3 hardware/modular/indoor/enclosure/tools/export_editor.py   # viewer/editor.json (bare housing + modules for the layout editor)
python3 hardware/modular/indoor/enclosure/tools/render_3d.py       # docs/assembly.png, screenshots of the 3D viewer
python3 hardware/modular/indoor/enclosure/tools/door_pdf.py        # docs/button-door.pdf and .png
```

Positions, clearances, opening sizes, the back's height and thickness, and the keyhole are named constants at the top of `build_indoor.py`.

## `base/` — AirGradient DIY PRO enclosure, unmodified

From https://www.airgradient.com/documents/diy-pro/diy_pro_3d.zip (files dated 11 Aug 2022). The zip also holds `Complete Assembly 11AUG22.stp`, the same three parts as one STEP file, which is not copied here.

| File | Triangles | Bounding box (mm) | SHA-256 |
| --- | --- | --- | --- |
| `Upper Case 11AUG22.stl` (front cover) | 10292 | 131.2 × 131.2 × 15.6 | `8d35d606c9a3a4728e1fe67a5509a36915318a972622ce66aa84e2d14b01d9b3` |
| `Lower Case 11AUG22.stl` (back case) | 56502 | 131.2 × 131.2 × 21.7 | `c3107b51a8bc11d10c9ff8ee985618049b57663ed9f9a56bdf1532b0aacc29b7` |
| `Cable Area 11AUG22.stl` (cable box, not used) | 4950 | 42.1 × 44.0 × 20.0 | `7373630703314e6f349981c0e8a8dcfa25390e2316b3d0ac3d136efcc556f2f7` |

The three are positioned as assembled. Keep `base/` unchanged so later changes can be compared against it.

## License

AirGradient publishes its DIY enclosures as open hardware, under CC BY-SA 4.0 for the outdoor set (see [`../enclosure/README.md`](../enclosure/README.md#license)). The DIY PRO zip carries no license file of its own; confirm the terms with AirGradient before publishing prints or derived files. Attribute AirGradient (https://www.airgradient.com/).
