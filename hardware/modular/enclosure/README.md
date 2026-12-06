# Modular enclosure

**[Interactive 3D view](https://sebacn.github.io/firmware-one-openair/hardware/modular/enclosure/viewer/)**

The modular monitor reuses AirGradient's 3D-printable Outdoor DIY enclosure. Parts B and C are used unchanged. Part A, the vented bottom plate, is redrawn to hold the modular sensors, the controller board and an M8 power connector.

| Folder | Contents |
| --- | --- |
| [`base/`](base/) | AirGradient's three STLs, unmodified |
| [`modular/`](modular/) | Modified Part A, one STL per controller board, ready to print |
| [`assembly/`](assembly/) | Assemblies with module outlines, to view in GitHub's 3D viewer |
| [`viewer/`](viewer/) | Interactive 3D view (three.js page and its `assembly.json`) |
| [`docs/`](docs/) | PNG views |
| [`tools/`](tools/) | Scripts that generate `modular/`, `assembly/` and `docs/` from `base/` |

## Modified Part A

![Layout and assembly, LOLIN32 / ESP32-S3](docs/layout-lolin32-s3.png)

| File | Controller board | Board slot length |
| --- | --- | --- |
| [`modular/part-a-modular-lolin32-s3.stl`](modular/part-a-modular-lolin32-s3.stl) | WEMOS LOLIN32 (58 × 25.4 mm) or ESP32-S3 N16R8 (57.2 × 27.9 mm) | 58.5 mm |
| [`modular/part-a-modular-s2-mini.stl`](modular/part-a-modular-s2-mini.stl) | WEMOS LOLIN S2 Mini (34.3 × 25.4 mm) | 34.8 mm |

Both files have the same plate, vents, M8 hole and sensor holders. Only the controller guides differ. [`docs/layout-s2-mini.png`](docs/layout-s2-mini.png) shows the S2 Mini version.

![Part A, inside and outside](docs/part-a-modular.png)

### What holds what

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

### Why this layout

The layout was checked against Parts B and C in their assembled positions, using the base STLs. No holder, module outline or plate overlaps either part. The SPS30 is 44 mm tall and fits only in the middle band, between the cross-shaped posts and wall ribs inside Part C. Taking that as fixed, the rest follows Sensirion's design-in guides:

- **SHT45 and SGP41 sit together, at the edge farthest from the controller,** with 29 mm and 19.5 mm of clearance to it. The Wi-Fi chip is the main heat source inside, and it is on the far side of the SPS30. The SGP41's gas index uses humidity compensation, so it sits next to the SHT45 and breathes the same air.
- **The SPS30 stands with its inlets and outlet facing down,** over vents and close to the opening. Sensirion's guide recommends this for vertical mounting, and it keeps dust from settling into the openings.
- **Every board stands on edge.** This leaves room for all modules on the 71 mm plate, and lets heat rise away from the vents.
- **The M8 connector points down,** so rain runs off the cable, and sits next to the controller to keep the 5 V lead short.

An automated placement search was run against the same space and constraints; this layout scored better than anything it found.

### Check before you print

- **SPS30 inlet/outlet separation.** Sensirion asks for the inlets and the outlet to be sealed from each other. This version vents the whole face inside one collar. Measure your module, then add a divider rib in the collar at the boundary between the inlets and the outlet (`sps30_holder` in [`tools/build_part_a.py`](tools/build_part_a.py)). A thin foam gasket on the collar helps.
- **Connectors near the board corners.** Check that no USB or JST connector on your controller sits in the lowest 4.5 mm of a short edge. The guides grip there. If one does, lower `GUIDE_TOP`.
- **Retention.** The guides and the cradle locate the boards. Hold them with the zip tie through the SPS30 windows and a dot of hot glue on each guide. Part C closes over the tops of the boards.
- **M8 connector.** The hole suits an M8 × 0.5 panel thread through a 2.5 mm plate. Check your connector's thread and nut size.
- **Harness parts.** F1, D1–D4 and the divider resistors are not placed. They fit on a small perfboard next to the M8 connector, or on the free plate area beside the controller.
- **Not yet printed or fitted.** These parts are checked only against the CAD geometry.

### Printing

Print with the outer face on the bed (the STLs are already oriented that way). No supports are needed; the zip-tie windows bridge 4 mm. The plate is a single closed mesh. Each holder is its own closed box overlapping the plate by 0.4 mm. Slicers merge overlapping shells of one object (in Cura this is *Union Overlapping Volumes*, on by default). If your slicer warns about the mesh, use its repair option.

The rim, the screw posts and everything outside the rebuilt area are AirGradient's original triangles, so the fit to Parts B and C is unchanged.

## Assembly views

[`viewer/index.html`](https://sebacn.github.io/firmware-one-openair/hardware/modular/enclosure/viewer/) is an interactive 3D view of the whole assembly. You can:

- rotate, zoom and pan, and tap a part to name it
- switch between the LOLIN32 / ESP32-S3 and LOLIN S2 Mini versions of Part A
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
python3 hardware/modular/enclosure/tools/build_part_a.py
python3 hardware/modular/enclosure/tools/render_views.py
python3 hardware/modular/enclosure/tools/export_viewer.py
```

`export_viewer.py` writes `viewer/assembly.json`.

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

AirGradient publishes this enclosure under CC BY-SA 4.0. Attribute AirGradient (https://www.airgradient.com/). The modified Part A and the assemblies in this folder are derived from it and are also CC BY-SA 4.0. The license text is in [`../../LICENSE`](../../LICENSE).
