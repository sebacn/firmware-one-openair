# Modular indoor enclosure

**[Interactive 3D view](https://sebacn.github.io/firmware-one-openair/hardware/modular/enclosure-indoor/viewer/)**

The modular indoor monitor uses the same modules as the outdoor one (SPS30, SHT45, SGP41, SCD41 and a LOLIN32), without the M8 connector: the LOLIN32 is powered from its own USB socket. It is built into AirGradient's 3D-printable DIY PRO indoor enclosure. That enclosure's front cover gets a USB opening, and a new carrier plate holds the modules where the DIY PRO board was. The outdoor enclosure is separate, in [`../enclosure/`](../enclosure/).

**Status: concept for review.** Not printed or fitted yet.

![Assembly](docs/assembly.png)

| Folder | Contents |
| --- | --- |
| [`base/`](base/) | AirGradient's DIY PRO enclosure STLs, unmodified |
| [`stl/`](stl/) | The new and changed parts, and assemblies |
| [`viewer/`](viewer/) | Interactive 3D view (three.js page and its `assembly.json`) |
| [`docs/`](docs/) | PNG views and the layout drawing |
| [`tools/`](tools/) | Scripts that generate all of the above from `base/` |

## Parts

| Part | File | Print |
| --- | --- | --- |
| Front cover | [`stl/front-cover-usb.stl`](stl/front-cover-usb.stl): AirGradient's Upper Case with a 12 × 6.7 mm USB opening | Front face on the bed, as exported |
| Carrier plate (new) | [`stl/carrier-plate.stl`](stl/carrier-plate.stl): 2 mm plate with clips for every module | Front face on the bed, clips up, no supports |
| Back case | [`base/Lower Case 11AUG22.stl`](base/), unchanged | As AirGradient's |
| Cable box | [`base/Cable Area 11AUG22.stl`](base/), unchanged; it closes the opening in the back case | As AirGradient's |
| Assemblies | [`stl/assembly.stl`](stl/assembly.stl) (all parts with module outlines), [`stl/assembly-open.stl`](stl/assembly-open.stl) (without the back case) | View only |

## Layout

![Layout](docs/layout.png)

The enclosure hangs on the wall on its keyholes. Air enters through the seam vents in the bottom wall and leaves through those in the top wall.

| Module | Mounting | Position |
| --- | --- | --- |
| LOLIN32 | Flat, on four corner clips 2.6 mm above the plate. Its USB end is at the bottom wall, and the plug passes through the new opening in the front cover's seam vent. | Bottom corner, beside the SGP41 |
| SPS30 | Flat, inlet and outlet facing the bottom vents. Corner guides 6.5 mm tall, plus a zip tie over its back through two slot pairs in the plate. | Bottom corner, opposite the LOLIN32 |
| SHT45, SGP41 | Flat, sensor toward the back case, on corner clips with snap lips. Near the bottom vents, below the ESP32, so they read incoming room air. | Bottom middle |
| SCD41 | Flat, sensor can toward the back case, on corner clips. | Top corner |
| OLED (optional) | A 1.3" module can sit between the plate and the front window, pressed against it by the plate. The plate has a slot for its 4-pin header. The modular firmware does not drive a display yet. | Behind the front window |

The plate screws to the four standoffs that held the DIY PRO board (M2.5 self-tapping, through Ø2.8 holes). It clears the case's four corner screw posts.

## Checks

- **Fit:** all parts and module outlines were voxelized at 0.4 mm in their assembled positions. Nothing overlaps. The closest gap is the SPS30, under 1 mm from a screw boss in the back case.
- **Mesh:** the front cover and the carrier plate are each one closed manifold mesh, built with [manifold3d](https://github.com/elalish/manifold).

## Before you print

- **USB plug:** the opening is 12 mm wide and 8.6 mm tall in total. It extends the bottom seam vent, 6.6 mm into the front cover. Micro-USB plugs with an overmould up to about 11 × 8 mm fit. Check that your LOLIN32's USB socket is centred on the board's end, as drawn; if it isn't, change `MCU_USB` and `USB_CUT` in [`tools/build_indoor.py`](tools/build_indoor.py).
- **Board sizes:** the clips allow 0.3 mm around each board. Measure your modules and change `MODULES` if they differ.
- **OLED:** the window and the glass pocket are AirGradient's, made for the DIY PRO's 1.3" OLED. Check the module's thickness: the glass, PCB and parts must fit in the 4.9 mm between the front cover's glass pocket and the plate.
- **Back opening:** without the DIY PRO's back cable, the cable box only closes the opening in the back case. Print it, or the back case stays open there.
- **Not yet printed or fitted.**

## 3D viewer

[`viewer/index.html`](https://sebacn.github.io/firmware-one-openair/hardware/modular/enclosure-indoor/viewer/) shows the assembly as it hangs. You can rotate, zoom and tap parts, make the front cover and back case see-through, cut a section or explode the parts (front to back), and hide any part. To open it locally, run `python3 -m http.server -d hardware/modular/enclosure-indoor/viewer` and open http://localhost:8000.

## Regenerating

From the repository root, with Python 3, numpy, matplotlib and manifold3d (`pip install manifold3d`):

```
python3 hardware/modular/enclosure-indoor/tools/build_indoor.py    # stl/
python3 hardware/modular/enclosure-indoor/tools/render_indoor.py   # docs/assembly.png, docs/layout.png
python3 hardware/modular/enclosure-indoor/tools/export_viewer.py   # viewer/assembly.json
```

Positions, clearances and opening sizes are named constants at the top of `build_indoor.py`.

## `base/` — AirGradient DIY PRO enclosure, unmodified

From https://www.airgradient.com/documents/diy-pro/diy_pro_3d.zip (files dated 11 Aug 2022). The zip also holds `Complete Assembly 11AUG22.stp`, the same three parts as one STEP file, which is not copied here.

| File | Triangles | Bounding box (mm) | SHA-256 |
| --- | --- | --- | --- |
| `Upper Case 11AUG22.stl` (front cover) | 10292 | 131.2 × 131.2 × 15.6 | `8d35d606c9a3a4728e1fe67a5509a36915318a972622ce66aa84e2d14b01d9b3` |
| `Lower Case 11AUG22.stl` (back case) | 56502 | 131.2 × 131.2 × 21.7 | `c3107b51a8bc11d10c9ff8ee985618049b57663ed9f9a56bdf1532b0aacc29b7` |
| `Cable Area 11AUG22.stl` (cable box) | 4950 | 42.1 × 44.0 × 20.0 | `7373630703314e6f349981c0e8a8dcfa25390e2316b3d0ac3d136efcc556f2f7` |

The three are positioned as assembled. Keep `base/` unchanged so later changes can be compared against it.

## License

AirGradient publishes its DIY enclosures as open hardware, under CC BY-SA 4.0 for the outdoor set (see [`../enclosure/README.md`](../enclosure/README.md#license)). The DIY PRO zip carries no license file of its own; confirm the terms with AirGradient before publishing prints or derived files. Attribute AirGradient (https://www.airgradient.com/).
