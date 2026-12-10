# Modular indoor enclosure

**[Interactive 3D view](https://sebacn.github.io/firmware-one-openair/hardware/modular/enclosure-indoor/viewer/)**

The modular indoor monitor uses the same modules as the outdoor one (SPS30, SHT45, SGP41, SCD41 and a LOLIN32), without the M8 connector: the LOLIN32 is powered from its own USB socket. The enclosure has two parts, both made from AirGradient's 3D-printable DIY PRO indoor enclosure. Every module clips onto the inside of the front cover, and the back case is a plain lid that hangs on one keyhole. The outdoor enclosure is separate, in [`../enclosure/`](../enclosure/).

**Status: concept for review.** Not printed or fitted yet.

![Assembly](docs/assembly.png)

| Folder | Contents |
| --- | --- |
| [`base/`](base/) | AirGradient's DIY PRO enclosure STLs, unmodified |
| [`stl/`](stl/) | The two parts to print, and assemblies |
| [`viewer/`](viewer/) | Interactive 3D view (three.js page and its `assembly.json`) |
| [`docs/`](docs/) | PNG views and the layout drawing |
| [`tools/`](tools/) | Scripts that generate all of the above from `base/` |

## Parts

| Part | File | Size | Print |
| --- | --- | --- | --- |
| Front cover | [`stl/front-cover.stl`](stl/front-cover.stl): AirGradient's Upper Case with corner clips for every module on its inside face, and a USB opening in the bottom seam vent | 131.2 × 131.2 × 16.8 mm | Front face on the bed, clips up, no supports |
| Back case | [`stl/back-case.stl`](stl/back-case.stl): AirGradient's Lower Case with the cable box hole closed, three of the four keyholes filled (only the top one is left), and the cable groove kept only from the bottom edge | 131.2 × 131.2 × 21.7 mm | Outer face on the bed, as exported |
| Assemblies | [`stl/assembly.stl`](stl/assembly.stl) (both parts with module outlines), [`stl/assembly-open.stl`](stl/assembly-open.stl) (front cover with module outlines) | | View only |

The carrier plate and the cable box of the first version are gone. The front and back are screwed together with the DIY PRO's four corner screws, as before.

## Layout

![Layout](docs/layout.png)

The enclosure hangs on the wall on the top keyhole. Air enters through the seam vents in the bottom wall and leaves through those in the top wall. All modules sit on the inside of the front cover, with their sensors facing the back case.

| Module | Mounting | Position |
| --- | --- | --- |
| LOLIN32 | Flat, on four corner clips 7.9 mm high, so its USB socket lines up with the new opening in the bottom seam vent. Snap lips at the USB end, end stops at the antenna end. | Bottom corner |
| SPS30 | Flat, inlet and outlet facing the bottom vents, on four corner clips with snap lips. | Opposite bottom corner |
| SHT45, SGP41 | Flat, sensor toward the back case, on corner clips with snap lips. In the middle, above the SPS30 and away from the ESP32. | Middle |
| SCD41 | Flat, sensor can toward the back case, on corner clips. | Top corner |
| OLED (optional) | A 1.3" module lies on the front face, its glass in the window pocket, held by four corner clips. The modular firmware does not drive a display yet. | Front window |

SHT45 and SGP41 moved up from the bottom middle: the OLED holder now uses that part of the front face. The DIY PRO board's four standoffs stay on the front cover, but nothing uses them.

## Checks

- **Fit:** both parts and the module outlines were voxelized at 0.4 mm in their assembled positions. Nothing overlaps. The clips were also checked exactly against each module: they don't intrude into any board. The closest gap to the back case is the SPS30, about 1.2 mm.
- **Back case changes:** compared with AirGradient's Lower Case, material is added only in the outer wall (z 14 to 20.6 mm), where the keyholes, the cable box hole and the top half of the cable groove were. Nothing is added inside the case.
- **Mesh:** each part is one closed manifold mesh, built with [manifold3d](https://github.com/elalish/manifold).

## Before you print

- **USB plug:** the opening is 12 mm wide and 8.6 mm tall in total. It extends the bottom seam vent, 6.6 mm into the front cover. Micro-USB plugs with an overmould up to about 11 × 8 mm fit. Check that your LOLIN32's USB socket is centred on the board's end, as drawn; if it isn't, change `MCU_USB` and `USB_CUT` in [`tools/build_indoor.py`](tools/build_indoor.py).
- **Board sizes:** the clips allow 0.3 mm around each board. Measure your modules and change `MODULES` if they differ.
- **Keyhole:** with one keyhole the monitor can swing a little on its screw. If that bothers you, keep a second keyhole by changing `KEEP_KEYHOLE`, or add a small foam pad at the bottom of the back.
- **OLED:** the window and glass pocket are AirGradient's, made for the DIY PRO's 1.3" OLED. Check that your module's PCB size matches the clips.
- **Not yet printed or fitted.**

## 3D viewer

[`viewer/index.html`](https://sebacn.github.io/firmware-one-openair/hardware/modular/enclosure-indoor/viewer/) shows the assembly as it hangs. You can rotate, zoom and tap parts, make the front cover and back case see-through, cut a section, pull the back case away, and hide any part. To open it locally, run `python3 -m http.server -d hardware/modular/enclosure-indoor/viewer` and open http://localhost:8000.

## Regenerating

From the repository root, with Python 3, numpy, matplotlib and manifold3d (`pip install manifold3d`):

```
python3 hardware/modular/enclosure-indoor/tools/build_indoor.py    # stl/front-cover.stl, back-case.stl, assemblies
python3 hardware/modular/enclosure-indoor/tools/render_indoor.py   # docs/assembly.png, docs/layout.png
python3 hardware/modular/enclosure-indoor/tools/export_viewer.py   # viewer/assembly.json
```

Positions, clearances, opening sizes and which keyhole to keep are named constants at the top of `build_indoor.py`.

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
