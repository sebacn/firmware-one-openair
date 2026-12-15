# Modular monitors

DIY air-quality monitors wired from off-the-shelf modules instead of an AirGradient PCB. There are two versions. Each has its own hardware folder here and its own firmware build profile, and both run the same AirGradient One Open Air sketch and library from this repository.

This is new work in this fork, not a redraw of an AirGradient board. The firmware it targets remains under CC BY-SA 4.0, and these hardware notes are under the same license.

| Version | Hardware | Firmware profile | In short |
| --- | --- | --- | --- |
| Outdoor | [`outdoor/`](outdoor/README.md) | [`/firmware/modular/outdoor/`](../../firmware/modular/outdoor/platformio.ini) | LOLIN32, ESP32-S3 or LOLIN S2 Mini. USB or M8 5 V, battery and solar sense on the M8. Two KiCad schematic sheets. Outdoor enclosure from AirGradient's Outdoor DIY parts. |
| Indoor | [`indoor/`](indoor/README.md) | [`/firmware/modular/indoor/`](../../firmware/modular/indoor/platformio.ini) | LOLIN S2 Mini, USB-C powered, no M8. SPS30, SCD41, SHT45, SGP41 and an optional OLED. Wall enclosure from AirGradient's DIY PRO parts. |

## Layout

| Path | Contents |
| --- | --- |
| `outdoor/` | Outdoor version: wiring README, `harness/` (KiCad projects), `enclosure/`, `docs/` (printable schematic), `tools/` (schematic generator) |
| `indoor/` | Indoor version: README (parts, wiring, firmware), `schematic/` (KiCad sheet), `docs/` (printable wiring PDF), `tools/` (their generators) and `enclosure/` (STLs, drawings, 3D viewer and the module layout editor) |
| `common/docs/images/` | Photos of the modules and boards in hand, used by both versions |

Firmware lives at the repository root, not here: [`/firmware/modular/`](../../firmware/modular/README.md) holds one PlatformIO project per version. They share [`common.ini`](../../firmware/modular/common.ini) and the library in `src/`; the outdoor version builds `examples/OneOpenAir`, the indoor version also `examples/OneOpenAir` (as an AirGradient ONE, with firmware updates from GitHub releases), with `examples/DiyProIndoorV4_2` kept as a fallback.

New work for one version goes in its folder (a carrier PCB as its own KiCad project under `<version>/pcb/<name>/`, enclosure changes under `<version>/enclosure/`). Anything both versions use, such as module photos, goes under `common/`.
