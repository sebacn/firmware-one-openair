# Modular enclosure

Starting point for the modular monitor's enclosure. Nothing here is modified yet.

## `base/` — AirGradient Outdoor DIY enclosure, unmodified

The three STLs in `base/` are AirGradient's 3D-printable outdoor enclosure, copied byte for byte from [`../../open-air/enclosure/`](../../open-air/enclosure/). Those files came from https://www.airgradient.com/documents/3d/diy_outdoor_3d.zip; see [`../../README.md`](../../README.md#enclosure) for where that zip is linked. The SHA-256 values match the ones recorded there.

| File | Triangles | Bounding box (mm) | SHA-256 |
| --- | --- | --- | --- |
| `AirGradient Outdoor DIY Bottom Part A.stl` | 52130 | 71.5 × 71.2 × 11.5 | `125d6e4342822cea196a305598bffcf22c5484c719ab489d5d03ae02be6fa536` |
| `AirGradient Outdoor DIY Bottom Part B.stl` | 12022 | 82.9 × 82.9 × 26.7 | `617d2ba83dd75e01411b122f1f918ce0eaad6637b047545ffc6ed11592a78a9c` |
| `AirGradient Outdoor DIY Top Part C.stl` | 12316 | 91.5 × 85.0 × 81.9 | `9f020a86c754f689c81a80471c3e06fe7169285b40226a3cd03a2e25ad12d36f` |

All three are binary STL. Bounding boxes are in the files' own axes, as exported.

Keep `base/` unchanged so later changes can be compared against it. Put modified parts in a new folder next to it, for example `modular/`, with a note on what changed.

## License

AirGradient publishes this enclosure under CC BY-SA 4.0. Attribute AirGradient (https://www.airgradient.com/). Any modified enclosure shared from this folder is also CC BY-SA 4.0. The license text is in [`../../LICENSE`](../../LICENSE).
