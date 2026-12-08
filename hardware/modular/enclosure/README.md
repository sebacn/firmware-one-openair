# Modular enclosure

**[Interactive 3D view](https://sebacn.github.io/firmware-one-openair/hardware/modular/enclosure/viewer/)**

The modular monitor is built on AirGradient's 3D-printable Outdoor DIY enclosure. There are two designs:

- **v2 (current):** the LOLIN32 and SPS30 stand in the middle, the SHT45, SGP41 and SCD41 lie flat with their sensors facing the vents, and Part C has an egg-shaped top. Parts A and C are redrawn; Part B is AirGradient's with two extra M4 holes for an optional wall holder.
- **v1:** every board stands on edge under AirGradient's own Part C. Only Part A is redrawn.

| Folder | Contents |
| --- | --- |
| [`base/`](base/) | AirGradient's three STLs, unmodified |
| [`v2/`](v2/) | v2 Part A, Part B with holder holes, Part C and the wall holder, ready to print, and v2 assemblies |
| [`modular/`](modular/) | v1 Part A, one STL per controller board |
| [`assembly/`](assembly/) | v1 assemblies with module outlines |
| [`viewer/`](viewer/) | Interactive 3D view of v2 and v1 (three.js page and its `assembly.json`) |
| [`docs/`](docs/) | PNG views, the wall holder drawing and the 1:1 A4 drawing of v2 Part A |
| [`tools/`](tools/) | Scripts that generate all of the above from `base/` |

## v2: LOLIN32 standing, sensors flat, egg-topped Part C

![v2 assembly](docs/v2-assembly.png)

| File | Part | Size | Print |
| --- | --- | --- | --- |
| [`v2/part-a-v2-lolin32.stl`](v2/part-a-v2-lolin32.stl) | Part A, bottom plate with all holders | 71.5 × 71.2 × 20.5 mm | Outer face on the bed |
| [`v2/part-c-v2-egg.stl`](v2/part-c-v2-egg.stl) | Part C, housing with egg-shaped top | 85.2 × 85.0 × 91.5 mm | Opening on the bed, supports under the top |
| [`v2/part-b-v2-holder-holes.stl`](v2/part-b-v2-holder-holes.stl) | Part B, AirGradient's with 2 M4 holes for the wall holder | 82.9 × 82.9 × 26.7 mm | As AirGradient's Part B |
| [`v2/holder-wall-v2.stl`](v2/holder-wall-v2.stl) | Wall holder | 108.3 × 49.3 × 44 mm | On its side as exported, no supports |
| [`v2/assembly-v2.stl`](v2/assembly-v2.stl) | Parts A and B with module outlines | | View only |
| [`v2/assembly-v2-closed.stl`](v2/assembly-v2-closed.stl) | The same with Part C | 96.5 mm tall | View only |
| [`v2/assembly-v2-wall.stl`](v2/assembly-v2-wall.stl) | Closed enclosure on the wall holder | | View only |
| [`docs/part-a-v2-top-1to1-A4.pdf`](docs/part-a-v2-top-1to1-A4.pdf) | Part A top view at 1:1 on A4 | | Print at 100 % and check the 100 mm ruler |

Part B is AirGradient's [`base/AirGradient Outdoor DIY Bottom Part B.stl`](base/). Print it unchanged if you don't use the wall holder, or [`v2/part-b-v2-holder-holes.stl`](v2/part-b-v2-holder-holes.stl) if you do (see [Wall holder](#wall-holder)). The screws are the same as in AirGradient's design.

### Layout

Coordinates in mm, as on the 1:1 drawing: looking down on Part A from inside, origin at the plate centre.

| Module | Mounting | Position |
| --- | --- | --- |
| SPS30 | Standing, inlets and outlet down, on a 3 mm collar over 11 vent slots (2 × 9 mm). Two 18 mm side walls with zip-tie windows, no end walls. | x −9.2 to 32.2, y −4.7 to 7.9 |
| LOLIN32 | Standing on its USB end, antenna at the top, ESP32 side toward the SPS30. No header pins: wires are soldered to the pads. Two 1.2 mm seat pads at the corners lift the board over the USB and battery sockets. A back jaw along the bottom edge, front jaws only at the corners, end stops at both long edges, all 3 mm tall. | board x −2.8 to 22.6, board plane y −14.5 |
| SHT45 | Flat, sensor down, 4 mm above the plate on four corner clips with snap lips. Three vent slots below. | centre (6.0, 21.9) |
| SGP41 | The same, turned 90°. | centre (−22.6, 8.7) |
| SCD41 | Flat, sensor down, 8.5 mm above the plate (the sensor can is 6.5 mm tall). Three vent slots below. | centre (−15.2, −19.6) |
| M8 connector | 8.2 mm hole for an M8 × 0.5 panel thread, behind the LOLIN32 | (9.9, −26.0) |
| Walls | 1.2 mm thick, 12 mm tall, between the flat sensors and between them and the SPS30 and LOLIN32 | |

![Part A v2](docs/v2-part-a.png)

### Part C v2

![Part C v2](docs/v2-part-c.png)

- **Opening unchanged:** everything up to 4 mm above Part A's plate is AirGradient's Part C, triangle for triangle, so it fits Part B exactly as before.
- **Shape above that:** straight walls, 2.5 mm thick, to 50 mm above the plate, then an egg-shaped top. Inside height is 70 mm above the plate, against 60.5 mm for AirGradient's Part C. Overall the part is 91.5 mm tall instead of 81.9 mm.
- **Removed:** the inside ribs and cross-shaped posts, and the mounting tab on the outside.
- **Screws:** four new screw bosses, Ø7.7 with a Ø1.5 hole, start exactly where Part A's posts end (8.9 mm above the plate), the same as AirGradient's.
- **Mounting:** without the tab, Part C has no wall bracket. Use the [wall holder](#wall-holder) on Part B instead.

### Wall holder

![Wall holder and Part B holes](docs/v2-holder.png)

The enclosure stands upright, dome up, 100 mm out from a wall.

- **Part B (changed):** two Ø4.3 holes through the wall, 24 mm apart, 4.5 mm above the bottom edge. They are on the side opposite Part B's existing screw hole, below Part C's edge.
- **U channel:** Part B's bottom rim drops into the holder's U channel: one leg outside, one inside the skirt, and the base under the rim carries the weight. The legs are 4 mm thick and follow Part B's wall with 0.3 mm clearance each side. The holder is 44 mm wide.
- **Screws to Part B:** 2 × M4, 16 to 20 mm long, through the outer leg, Part B and the inner leg, with washers and nuts inside the skirt. Reach the nuts from below, through Part B's open bottom.
- **Arm:** 5 mm thick, from the U channel to the wall flange. Part B's outer face is 100 mm from the wall.
- **Wall flange:** 40 mm tall, going down from the arm, 5 mm thick, with rounded bottom corners (R6) and two Ø5.5 holes for M5 screws, 28 mm apart and 27 mm below the top of the arm. A full-width 12 mm gusset joins it to the arm and stays clear of the screw heads.
- **Stiffening rib:** a keel under the arm along its whole length, from the U channel to the wall flange, with a V section 18.5 mm wide and 8 mm deep and a rounded (R3) bottom edge. Its end at the U channel curves up into the arm (R15). Its 45° sides let the part still print on its side without supports, and it stays clear of the M5 screw heads.
- **Printing:** print the holder on its side as exported. One whole side then lies flat on the bed, so it needs no supports. The screw holes then print horizontally; drill them out to size if they sag. PETG or ASA hold up better outdoors than PLA.
- **Generator:** [`tools/build_holder.py`](tools/build_holder.py) builds Part B's holes, the holder and `assembly-v2-wall.stl`. Its constants set the hole positions, the arm length and the flange. [`tools/render_holder.py`](tools/render_holder.py) draws the sheet above.

### Checks

- **Fit:** the modules, Part A, Part B and Part C were voxelized at 0.2 mm in their assembled positions. Nothing overlaps. Every module stays more than 1 mm from Part C's inside wall. The only contacts are the boards resting on their own shelves.
- **Wall holder:** the holder, Part A, Part B and Part C were voxelized at 0.2 mm; nothing overlaps, and the screw axes are clear through Part B and both legs.
- **Mesh:** Part A's plate, Part B with its new holes and Part C's shell are closed, manifold meshes with consistent faces. The holder is six closed pieces that overlap, for the slicer to merge. Holders and bosses are separate closed boxes and tubes that overlap the main mesh, for the slicer to merge.

### Before you print

- **LOLIN32 guides:** the front jaws grip only 3 mm at each bottom corner of the board, and the USB and battery sockets sit between them. Check your board: if a socket is within 3 mm of a corner, shorten that jaw. The guides only locate the board; add a dot of hot glue, or a zip tie around the board and the SPS30.
- **Clips:** the snap lips overhang the board edge by 0.5 mm, with 0.3 mm clearance around each board. If a board is loose or too tight, change `CLR` or `LIP` in [`tools/build_v2.py`](tools/build_v2.py).
- **M8 connector:** the nut's 15 mm clearance circle reaches the edge of the plate. The LOLIN32's back is 0.2 mm from it, so don't solder wires to the middle of the board's back.
- **Part C printing:** the top of the egg is nearly flat inside and needs support, as do the four screw bosses. Tree supports work best.
- **Not yet printed or fitted.** Everything is checked against the CAD geometry only.

## v1: boards on edge, AirGradient's Part C

### Modified Part A

![Layout and assembly, LOLIN32 / ESP32-S3](docs/layout-lolin32-s3.png)

| File | Controller board | Board slot length |
| --- | --- | --- |
| [`modular/part-a-modular-lolin32-s3.stl`](modular/part-a-modular-lolin32-s3.stl) | WEMOS LOLIN32 (58 × 25.4 mm) or ESP32-S3 N16R8 (57.2 × 27.9 mm) | 58.5 mm |
| [`modular/part-a-modular-s2-mini.stl`](modular/part-a-modular-s2-mini.stl) | WEMOS LOLIN S2 Mini (34.3 × 25.4 mm) | 34.8 mm |

Both files have the same plate, vents, M8 hole and sensor holders. Only the controller guides differ. [`docs/layout-s2-mini.png`](docs/layout-s2-mini.png) shows the S2 Mini version.

![Part A, inside and outside](docs/part-a-modular.png)

#### What holds what

Coordinates are in mm, as in the layout drawing above: seen from inside the enclosure, looking down at the plate, origin at the plate centre.

| Module | Mounting | Position | Height above the plate |
| --- | --- | --- | --- |
| SPS30 | Stands on its inlet/outlet face in a cradle. The face rests on a 3 mm collar over 11 vent slots (2 × 9 mm, about 198 mm² in all). Side walls are 18 mm tall, with two zip-tie windows. | Centre (7.25, −5.9), 41 mm along x | 44 mm |
| Controller | Stands on a long edge. Two card guides grip the bottom corners of the short edges. | Board plane y = 13.2, centred on x = 0 | 28 mm (LOLIN32), 30 mm (ESP32-S3) |
| SCD41 | Stands on its 13.4 mm edge, header at the top. Card guides; two 10 mm vent slots below. | Board plane y = 28.0 | 24 mm |
| SGP41 | Stands on its long edge, header at the top. Card guides; two 20 mm vent slots below. | Board plane y = −19.5 | 20 mm |
| SHT45 | Same as the SGP41. | Board plane y = −29.0 | 20 mm |
| M8 connector | 8.2 mm through-hole for an M8 × 0.5 panel thread. 15 mm clear around it inside for the nut. | Centre (−25.5, −6.0) | about 25 mm of body inside |

Board guides: 1.8 mm slot for 1.6 mm PCBs. The board edge sits 2.5 mm above the plate, so wires soldered at the bottom pads have room. The jaws are 4.5 mm tall, so they grip only the lowest 4.5 mm of each short edge.

#### Why this layout

The layout was checked against Parts B and C in their assembled positions, using the base STLs. No holder, module outline or plate overlaps either part. The SPS30 is 44 mm tall and fits only in the middle band, between the cross-shaped posts and wall ribs inside Part C. Taking that as fixed, the rest follows Sensirion's design-in guides:

- **SHT45 and SGP41 sit together, at the edge farthest from the controller,** with 29 mm and 19.5 mm of clearance to it. The Wi-Fi chip is the main heat source inside, and it is on the far side of the SPS30. The SGP41's gas index uses humidity compensation, so it sits next to the SHT45 and breathes the same air.
- **The SPS30 stands with its inlets and outlet facing down,** over vents and close to the opening. Sensirion's guide recommends this for vertical mounting, and it keeps dust from settling into the openings.
- **Every board stands on edge.** This leaves room for all modules on the 71 mm plate, and lets heat rise away from the vents.
- **The M8 connector points down,** so rain runs off the cable, and sits next to the controller to keep the 5 V lead short.

An automated placement search was run against the same space and constraints; this layout scored better than anything it found.

#### Check before you print

- **SPS30 inlet/outlet separation.** Sensirion asks for the inlets and the outlet to be sealed from each other. This version vents the whole face inside one collar. Measure your module, then add a divider rib in the collar at the boundary between the inlets and the outlet (`sps30_holder` in [`tools/build_part_a.py`](tools/build_part_a.py)). A thin foam gasket on the collar helps.
- **Connectors near the board corners.** Check that no USB or JST connector on your controller sits in the lowest 4.5 mm of a short edge. The guides grip there. If one does, lower `GUIDE_TOP`.
- **Retention.** The guides and the cradle locate the boards. Hold them with the zip tie through the SPS30 windows and a dot of hot glue on each guide. Part C closes over the tops of the boards.
- **M8 connector.** The hole suits an M8 × 0.5 panel thread through a 2.5 mm plate. Check your connector's thread and nut size.
- **Harness parts.** F1, D1–D4 and the divider resistors are not placed. They fit on a small perfboard next to the M8 connector, or on the free plate area beside the controller.
- **Not yet printed or fitted.** These parts are checked only against the CAD geometry.

#### Printing

Print with the outer face on the bed (the STLs are already oriented that way). No supports are needed; the zip-tie windows bridge 4 mm. The plate is a single closed mesh. Each holder is its own closed box overlapping the plate by 0.4 mm. Slicers merge overlapping shells of one object (in Cura this is *Union Overlapping Volumes*, on by default). If your slicer warns about the mesh, use its repair option.

The rim, the screw posts and everything outside the rebuilt area are AirGradient's original triangles, so the fit to Parts B and C is unchanged.

### Assembly views

[`viewer/index.html`](https://sebacn.github.io/firmware-one-openair/hardware/modular/enclosure/viewer/) is an interactive 3D view of the whole assembly. You can:

- rotate, zoom and pan, and tap a part to name it
- switch between v2 and the two v1 versions (LOLIN32 / ESP32-S3 and LOLIN S2 Mini)
- make Parts B and C see-through, cut a section from the left, or explode the parts
- hide any part, and jump to front, side, top or bottom (vents) views

The link works once GitHub Pages serves this repository (see below). To open it locally, serve the folder with `python3 -m http.server -d hardware/modular/enclosure/viewer` and open http://localhost:8000. It loads three.js from a CDN.

GitHub also shows STL files in its own 3D viewer: open a file below and drag to rotate.

| File | Contents |
| --- | --- |
| [`assembly/assembly-lolin32-s3.stl`](assembly/assembly-lolin32-s3.stl) | Part A, Part B and module outlines, LOLIN32 / ESP32-S3 |
| [`assembly/assembly-s2-mini.stl`](assembly/assembly-s2-mini.stl) | Same with the LOLIN S2 Mini |
| [`assembly/assembly-closed-lolin32-s3.stl`](assembly/assembly-closed-lolin32-s3.stl) | Adds Part C, for a fit check (Part C hides the inside) |

Module outlines are simple blocks: board, main component and envelope. They are not models of the real parts.

![Closed assembly, Part C see-through](docs/assembly-closed.png)

## Regenerating

From the repository root, with Python 3, numpy, scipy and matplotlib:

```
python3 hardware/modular/enclosure/tools/build_part_a.py       # v1 Part A and assemblies
python3 hardware/modular/enclosure/tools/render_views.py       # v1 PNG views
python3 hardware/modular/enclosure/tools/build_v2.py           # v2 Part A, Part C and assemblies
python3 hardware/modular/enclosure/tools/render_v2.py          # v2 PNG views
python3 hardware/modular/enclosure/tools/top_view_pdf_v2.py    # v2 Part A 1:1 A4 drawing
python3 hardware/modular/enclosure/tools/export_viewer.py      # viewer/assembly.json (v2 and v1)
```

Every output is reproducible: running the scripts again gives identical files.

### GitHub Pages

The interactive view is served by GitHub Pages: **Settings → Pages → Build and deployment → Deploy from a branch**, branch `dev` (or whichever branch holds this folder), folder `/ (root)`. The `.nojekyll` file at the repository root makes Pages serve the files as they are, without a Jekyll build.

Layout values (positions, slot widths, guide height, vent sizes) are named constants at the top of `build_part_a.py`.

## `base/` — AirGradient Outdoor DIY enclosure, unmodified

The three STLs in `base/` are AirGradient's 3D-printable outdoor enclosure, copied byte for byte from [`../../open-air/enclosure/`](../../open-air/enclosure/). Those files came from https://www.airgradient.com/documents/3d/diy_outdoor_3d.zip; see [`../../README.md`](../../README.md#enclosure) for where that zip is linked. The SHA-256 values match the ones recorded there.

| File | Triangles | Bounding box (mm) | SHA-256 |
| --- | --- | --- | --- |
| `AirGradient Outdoor DIY Bottom Part A.stl` | 52130 | 71.5 × 71.2 × 11.5 | `125d6e4342822cea196a305598bffcf22c5484c719ab489d5d03ae02be6fa536` |
| `AirGradient Outdoor DIY Bottom Part B.stl` | 12022 | 82.9 × 82.9 × 26.7 | `617d2ba83dd75e01411b122f1f918ce0eaad6637b047545ffc6ed11592a78a9c` |
| `AirGradient Outdoor DIY Top Part C.stl` | 12316 | 91.5 × 85.0 × 81.9 | `9f020a86c754f689c81a80471c3e06fe7169285b40226a3cd03a2e25ad12d36f` |

All three are binary STL, in one shared coordinate frame: they are positioned as assembled. Part C is the housing. Part B is a ring in Part C's open end that also forms a skirt below the plate. Part A sits on Part B's inner lip and is screwed through its four corner posts into Part C.

Keep `base/` unchanged so later changes can be compared against it.

## License

AirGradient publishes this enclosure under CC BY-SA 4.0. Attribute AirGradient (https://www.airgradient.com/). The modified Parts A and C and the assemblies in this folder are derived from it and are also CC BY-SA 4.0. The license text is in [`../../LICENSE`](../../LICENSE).
