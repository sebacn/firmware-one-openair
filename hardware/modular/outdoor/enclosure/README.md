# Modular enclosure

**[Interactive 3D view](https://sebacn.github.io/firmware-one-openair/hardware/modular/outdoor/enclosure/viewer/)**

The modular monitor is built on AirGradient's 3D-printable Outdoor DIY enclosure. The LOLIN32 and SPS30 stand in the middle, the SHT45, SGP41 and SCD41 lie flat with their sensors facing the vents, and Part C has an egg-shaped top. Parts A and C are redrawn. Part B is AirGradient's with three extra M4 holes for the wall holders, which are new parts, and a notch in its upper edge filled.

![Assembly](docs/assembly.png)

| Folder | Contents |
| --- | --- |
| [`base/`](base/) | AirGradient's three STLs, unmodified |
| [`stl/`](stl/) | Parts A, B and C and the wall holder, ready to print, and assemblies |
| [`viewer/`](viewer/) | Interactive 3D view (three.js page and its `assembly.json`) |
| [`docs/`](docs/) | PNG views, the wall holder drawing and the 1:1 A4 drawing of Part A |
| [`tools/`](tools/) | Scripts that generate all of the above from `base/` |

## Files

| File | Part | Size | Print |
| --- | --- | --- | --- |
| [`stl/part-a-lolin32.stl`](stl/part-a-lolin32.stl) | Part A, bottom plate with all holders | 71.5 × 71.2 × 20.5 mm | Outer face on the bed |
| [`stl/part-a-lolin32-ribs.stl`](stl/part-a-lolin32-ribs.stl) | Part A with ribs across the SPS30 holes: print this or `part-a-lolin32.stl` | 71.5 × 71.2 × 20.5 mm | Outer face on the bed |
| [`stl/part-b-holder-holes.stl`](stl/part-b-holder-holes.stl) | Part B, AirGradient's with 3 M4 holes for the wall holders and the notch in its upper edge filled | 82.9 × 82.9 × 26.7 mm | As AirGradient's Part B |
| [`stl/part-c-egg.stl`](stl/part-c-egg.stl) | Part C, housing with egg-shaped top | 85.2 × 85.0 × 91.5 mm | Opening on the bed, supports under the top |
| [`stl/holder-wall.stl`](stl/holder-wall.stl) | Wall holder | 108.3 × 49.3 × 44 mm | On its side as exported, no supports |
| [`stl/holder-wall-slim.stl`](stl/holder-wall-slim.stl) | Slim wall holder: the arm cut to 24 mm wide. Print this or `holder-wall.stl` | 108.3 × 49.3 × 44 mm | On its side as exported, with supports under the cut part of the arm |
| [`stl/holder-wall-slim-half-a.stl`](stl/holder-wall-slim-half-a.stl), [`stl/holder-wall-slim-half-b.stl`](stl/holder-wall-slim-half-b.stl) | The slim wall holder split lengthwise into two halves, glued with 4 filament pins. Print both instead of `holder-wall-slim.stl` | 108.3 × 49.3 × 22 mm each | On the cut face as exported, no supports |
| [`stl/holder-wall-narrow.stl`](stl/holder-wall-narrow.stl) | Narrow wall holder: 25 mm wide, one M4 and one M5 on the centre line. Print this or another holder | 107 × 49.3 × 25 mm | On its side as exported, no supports |
| [`stl/assembly.stl`](stl/assembly.stl) | Parts A and B with module outlines | | View only |
| [`stl/assembly-closed.stl`](stl/assembly-closed.stl) | The same with Part C | 96.5 mm tall | View only |
| [`stl/assembly-wall.stl`](stl/assembly-wall.stl) | Closed enclosure on the wall holder | | View only |
| [`docs/part-a-top-1to1-A4.pdf`](docs/part-a-top-1to1-A4.pdf) | Part A top view at 1:1 on A4 | | Print at 100 % and check the 100 mm ruler |

If you don't use the wall holder, you can print AirGradient's [`base/AirGradient Outdoor DIY Bottom Part B.stl`](base/) instead of `part-b-holder-holes.stl`. The screws are the same as in AirGradient's design.

## Part A layout

Coordinates in mm, as on the 1:1 drawing: looking down on Part A from inside, origin at the plate centre.

| Module | Mounting | Position |
| --- | --- | --- |
| SPS30 | Standing, inlets and outlet down, straight on the plate, outlet end toward −x (the small outlet hole near the plate's centre) and lid toward the LOLIN32 (−y). As in the indoor enclosure, its own face seals the plate round one hole per port: the outlet (7.6 × 4.5 mm) and the inlets (15.8 × 5.75 mm), each the port's outline from the datasheet 0.5 mm bigger all round with R1 corners, so its air can't go straight from the outlet back to the inlets. Its fixation clip (0.6 mm proud) drops into a third, through-hole vent (10.6 × 1.7 mm). Two 18 mm side walls with zip-tie windows and 3 mm end stops (0.4 mm play) keep the ports over their holes. `SPS30_VENTS = "slots"` in `build_enclosure.py` gives the earlier 3 mm collar over 11 slots ([drawing](docs/sps30-vents.png)). Optional Part A with ribs (`stl/part-a-lolin32-ribs.stl`): ribs across the two holes, flush with the outer face, 0.4 mm wide and 0.6 mm thick, 6 across the inlets hole (1.91 mm openings) and 2 across the outlet hole (2.27 mm), to keep larger insects and debris out; about 1.6 times the SPS30's own slit area stays open ([drawing](docs/sps30-ribs.png)). The 0.4 mm ribs are single lines with a 0.4 mm nozzle: current slicers print them; on older ones turn on thin-wall printing. | x −9.2 to 32.2, y −4.7 to 7.9 |
| LOLIN32 | Standing on its USB end, antenna at the top, ESP32 side toward the SPS30. No header pins: wires are soldered to the pads. Two 1.2 mm seat pads at the corners lift the board over the USB and battery sockets. A back jaw along the bottom edge, front jaws only at the corners, end stops at both long edges, all 3 mm tall. | board x −2.8 to 22.6, board plane y −14.5 |
| SHT45 | Flat, sensor down, 4 mm above the plate on the shelves of four corner guides, without snap lips: the guides stand 2 mm above the board, as in the indoor enclosure; fix the board with double-sided foam tape on the shelves or a dab of hot glue ([drawing](docs/sensor-clips.png)). A vent grille below, centred under the sensor ([drawing](docs/sensor-vents.png)). | centre (6.0, 21.9) |
| SGP41 | The same, turned 90°. | centre (−22.6, 8.7) |
| SCD41 | Flat, sensor down, 8.5 mm above the plate (the sensor can is 6.5 mm tall). The same vent grille below. | centre (−15.2, −19.6) |
| M8 connector | 8.2 mm hole for an M8 × 0.5 panel thread, behind the LOLIN32 | (9.9, −26.0) |
| Sensor vents | Under the SHT45, SGP41 and SCD41: the grille used under the indoor enclosure's SGP41, about 13.6 mm square: four L-shaped slits round the centre, an inner ring of four corner brackets, an outer ring of four corner brackets and four side slits. Slits 1.2 mm wide with round ends, at least 1.2 mm of plate between them. `VENT_STYLE = "slots"` in `build_enclosure.py` gives the earlier three straight slots. | |
| Walls | 1.2 mm thick, 12 mm tall, between the flat sensors and between them and the SPS30 and LOLIN32 | |

![Part A](docs/part-a.png)

## Part C

![Part C](docs/part-c.png)

- **Opening unchanged:** everything up to 4 mm above Part A's plate is AirGradient's Part C, triangle for triangle, so it fits Part B exactly as before.
- **Shape above that:** straight walls, 2.5 mm thick, to 50 mm above the plate, then an egg-shaped top. Inside height is 70 mm above the plate, against 60.5 mm for AirGradient's Part C. Overall the part is 91.5 mm tall instead of 81.9 mm.
- **Removed:** the inside ribs and cross-shaped posts, and the mounting tab on the outside.
- **Screws:** four new screw bosses, Ø7.7 with a Ø1.5 hole, start exactly where Part A's posts end (8.9 mm above the plate), the same as AirGradient's.
- **Mounting:** without the tab, Part C has no wall bracket. Use the [wall holder](#wall-holder) on Part B instead.

## Wall holder

![Wall holder and Part B holes](docs/holder.png)

The enclosure stands upright, dome up, 100 mm out from a wall.

- **Part B (changed):** three Ø4.3 holes through the wall, 12 mm apart, 4.5 mm above the bottom edge: the two outer ones (24 mm apart) for the full-width and slim holders, the middle one for the narrow holder. They are on the side opposite Part B's existing screw hole, below Part C's edge.
- **Part B notch filled:** on the side with the existing screw hole, AirGradient's Part B has its upper edge (the tongue that slides into Part C) 2.7 mm lower, without its inner ledge, over about 21 mm. Nothing in the modular build uses it, so it is filled with a mirrored copy of the same wall from the other end of that side, the same height and ledge as the rest. The ledge is cut back with 0.3 mm clearance round the SGP41's corner guide on Part A ([drawing](docs/part-b-notch.png)). The fill is a separate solid overlapping Part B (`NOTCH_FILL` in `build_holder.py`).
- **U channel:** Part B's bottom rim drops into the holder's U channel: one leg outside, one inside the skirt, and the base under the rim carries the weight. The legs are 4 mm thick and follow Part B's wall with 0.3 mm clearance each side. The holder is 44 mm wide.
- **Base end:** under the inner leg the base starts flush with the leg's inside face, so its end follows the same curve as the legs instead of standing out as a straight ledge, and its bottom edge is rounded (R2) ([drawing](docs/holder-base-end.png)). The legs' outer faces (the inner leg's inside, the outer leg's outside) run straight down to the base, without the notches that following Part B's rounded bottom edge left at their roots, and their top edges on those faces are rounded (R2) ([drawing](docs/holder-leg-roots.png)).
- **Screws to Part B:** 2 × M4, 16 to 20 mm long, through the outer leg, Part B and the inner leg, with washers and nuts inside the skirt. Reach the nuts from below, through Part B's open bottom.
- **Arm:** 5 mm thick, from the U channel to the wall flange. Part B's outer face is 100 mm from the wall.
- **Wall flange:** 40 mm tall, going down from the arm, 5 mm thick, with rounded bottom corners (R6) and two Ø5.5 holes for M5 screws, 28 mm apart and 27 mm below the top of the arm. A full-width 12 mm gusset joins it to the arm and stays clear of the screw heads.
- **Stiffening rib:** a keel under the arm along its whole length, from the U channel to the wall flange, with a V section 18.5 mm wide and 8 mm deep and a rounded (R3) bottom edge. Its end at the U channel curves up into the arm (R15). Its 45° sides let the part still print on its side without supports, and it stays clear of the M5 screw heads.
- **Slim holder (optional):** [`stl/holder-wall-slim.stl`](stl/holder-wall-slim.stl) is the same holder with its arm cut on both sides to 24 mm wide over 68 mm, between the U channel and the gusset, with 45° chamfers (5.3 mm along the edge) at both ends running tangent into R8 curves; the rib under the arm is unchanged. It prints on its side like the original, but the cut part of the arm then starts 10 mm above the bed: turn on supports (touching the bed only is enough) ([drawing](docs/holder-slim.png)). `holder-wall.stl` is unchanged.
- **Split slim holder (optional):** [`stl/holder-wall-slim-half-a.stl`](stl/holder-wall-slim-half-a.stl) and [`stl/holder-wall-slim-half-b.stl`](stl/holder-wall-slim-half-b.stl) are the slim holder cut lengthwise down the middle, between the two M4 holes. Every part of the holder crosses that plane, so each half prints lying on its flat cut face without supports. Each half keeps one M4 hole and one M5 hole. The cut faces have four Ø2.0 × 6 mm holes: put in pieces of 1.75 mm filament about 11 mm long as alignment pins, glue the faces with CA glue or epoxy, and clamp until set ([drawing](docs/holder-slim-split.png)). `holder-wall-slim.stl` is unchanged. Pin positions: `SPLIT_PINS` in [`tools/build_holder.py`](tools/build_holder.py).
- **Narrow holder (optional):** [`stl/holder-wall-narrow.stl`](stl/holder-wall-narrow.stl) is the full holder made 25 mm wide throughout: U channel, arm, gusset and wall flange (the rib under the arm is unchanged). It has one M4 hole, into the middle hole of Part B, and one M5 hole in the middle of the wall flange, below the gusset. Being the same width end to end, it prints on its side without supports ([drawing](docs/holder-narrow.png)). The other holders are unchanged. Width: `NARROW_W` in [`tools/build_holder.py`](tools/build_holder.py).
- **Printing:** print the holder on its side as exported. One whole side then lies flat on the bed, so it needs no supports. The screw holes then print horizontally; drill them out to size if they sag. PETG or ASA hold up better outdoors than PLA.
- **Generator:** [`tools/build_holder.py`](tools/build_holder.py) builds Part B's holes, the holder and `assembly-wall.stl`. Its constants set the hole positions, the arm length and the flange. [`tools/render_holder.py`](tools/render_holder.py) draws the sheet above.

## Checks

- **Fit:** the modules, Part A, Part B and Part C were voxelized at 0.2 mm in their assembled positions. Nothing overlaps. Every module stays more than 1 mm from Part C's inside wall. The only contacts are the boards resting on their own shelves.
- **Wall holder:** the holder, Part A, Part B and Part C were voxelized at 0.2 mm; nothing overlaps, and the screw axes are clear through Part B and both legs.
- **Mesh:** Part A's plate, Part B with its new holes and Part C's shell are closed, manifold meshes with consistent faces. Part A's holders, Part B's notch fill, Part C's bosses and the holder's six pieces are separate closed solids that overlap, for the slicer to merge (in Cura this is *Union Overlapping Volumes*, on by default). If your slicer warns about the mesh, use its repair option.
- **AirGradient geometry kept:** Part A's rim and screw posts, Part B (apart from its holes and the added notch fill), and Part C's opening up to 4 mm above the plate are AirGradient's original triangles, so the fit between the parts is unchanged.

## Before you print

- **LOLIN32 guides:** the front jaws grip only 3 mm at each bottom corner of the board, and the USB and battery sockets sit between them. Check your board: if a socket is within 3 mm of a corner, shorten that jaw. The guides only locate the board; add a dot of hot glue, or a zip tie around the board and the SPS30.
- **Sensor guides:** the SHT45, SGP41 and SCD41 corner guides leave 0.3 mm clearance around each board and have no snap lips, so the boards are held by tape or glue. If a board is loose or too tight, change `CLR` in [`tools/build_enclosure.py`](tools/build_enclosure.py); `SNAP_LIPS = True` brings back the earlier 0.5 mm snap lips (`LIP`).
- **M8 connector:** the nut's 15 mm clearance circle reaches the edge of the plate. The LOLIN32's back is 0.2 mm from it, so don't solder wires to the middle of the board's back.
- **Part C printing:** the top of the egg is nearly flat inside and needs support, as do the four screw bosses. Tree supports work best.
- **SPS30 inlet/outlet separation:** Sensirion asks for the inlets and the outlet to be sealed from each other. The collar vents the whole face. Measure your module, then add a divider rib in the collar between the inlets and the outlet (`holders` in [`tools/build_enclosure.py`](tools/build_enclosure.py)), or put a thin foam gasket on the collar.
- **Harness parts:** F1, D1–D4 and the divider resistors are not placed. They fit on a small perfboard next to the M8 connector.
- **Not yet printed or fitted.** Everything is checked against the CAD geometry only.

## 3D viewer

[`viewer/index.html`](https://sebacn.github.io/firmware-one-openair/hardware/modular/outdoor/enclosure/viewer/) is an interactive 3D view of the whole assembly, including the wall holder. You can:

- rotate, zoom and pan, and tap a part to name it
- make Parts B and C see-through, cut a section from the left, or explode the parts
- hide any part, and jump to front, side, top or bottom (vents) views

To open it locally, serve the folder with `python3 -m http.server -d hardware/modular/outdoor/enclosure/viewer` and open http://localhost:8000. It loads three.js from a CDN. GitHub also shows the STL files in its own 3D viewer: open one and drag to rotate. Module outlines are simple blocks, not models of the real boards.

The view is served by GitHub Pages: **Settings → Pages → Build and deployment → Deploy from a branch**, branch `dev`, folder `/ (root)`. The `.nojekyll` file at the repository root makes Pages serve the files as they are, without a Jekyll build.

## Regenerating

From the repository root, with Python 3, numpy, scipy and matplotlib:

```
python3 hardware/modular/outdoor/enclosure/tools/build_enclosure.py   # Part A, Part C and assemblies
python3 hardware/modular/outdoor/enclosure/tools/build_holder.py      # Part B holes, wall holder, assembly-wall.stl
python3 hardware/modular/outdoor/enclosure/tools/render_views.py      # docs/assembly.png, part-a.png, part-c.png
python3 hardware/modular/outdoor/enclosure/tools/render_holder.py      # docs/holder.png
python3 hardware/modular/outdoor/enclosure/tools/top_view_pdf.py      # docs/part-a-top-1to1-A4.pdf
python3 hardware/modular/outdoor/enclosure/tools/export_viewer.py     # viewer/assembly.json
```

Layout values (positions, clearances, wall and clip sizes, hole positions, arm length) are named constants at the top of `build_enclosure.py` and `build_holder.py`. [`tools/meshlib.py`](tools/meshlib.py) holds the shared mesh helpers. Every output is reproducible: running the scripts again gives identical files.

An earlier design, with every board standing on edge under AirGradient's own Part C, is in the git history (before this folder was reorganised).

## `base/` — AirGradient Outdoor DIY enclosure, unmodified

The three STLs in `base/` are AirGradient's 3D-printable outdoor enclosure, copied byte for byte from [`../../open-air/enclosure/`](../../../open-air/enclosure/). Those files came from https://www.airgradient.com/documents/3d/diy_outdoor_3d.zip; see [`../../README.md`](../../../README.md#enclosure) for where that zip is linked. The SHA-256 values match the ones recorded there.

| File | Triangles | Bounding box (mm) | SHA-256 |
| --- | --- | --- | --- |
| `AirGradient Outdoor DIY Bottom Part A.stl` | 52130 | 71.5 × 71.2 × 11.5 | `125d6e4342822cea196a305598bffcf22c5484c719ab489d5d03ae02be6fa536` |
| `AirGradient Outdoor DIY Bottom Part B.stl` | 12022 | 82.9 × 82.9 × 26.7 | `617d2ba83dd75e01411b122f1f918ce0eaad6637b047545ffc6ed11592a78a9c` |
| `AirGradient Outdoor DIY Top Part C.stl` | 12316 | 91.5 × 85.0 × 81.9 | `9f020a86c754f689c81a80471c3e06fe7169285b40226a3cd03a2e25ad12d36f` |

All three are binary STL, in one shared coordinate frame: they are positioned as assembled. Part C is the housing. Part B is a ring in Part C's open end that also forms a skirt below the plate. Part A sits on Part B's inner lip and is screwed through its four corner posts into Part C.

Keep `base/` unchanged so later changes can be compared against it.

## License

AirGradient publishes this enclosure under CC BY-SA 4.0. Attribute AirGradient (https://www.airgradient.com/). The modified Parts A, B and C, the wall holder and the assemblies in this folder are derived from it and are also CC BY-SA 4.0. The license text is in [`../../LICENSE`](../../../LICENSE).
