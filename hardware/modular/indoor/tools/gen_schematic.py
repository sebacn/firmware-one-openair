#!/usr/bin/env python3
"""Generate the modular indoor monitor's KiCad schematic.

One A4 landscape sheet: a WEMOS LOLIN S2 Mini powered from its own USB-C socket,
with the SPS30, SCD41, SHT45, SGP41 and the 1.3" SH1106 OLED on one I2C bus.
No M8 connector, no battery or solar sense. Symbols are embedded, so the project
opens without the KiCad system libraries. It reuses the sheet writer and the
module symbols of the outdoor generator. Run from anywhere:

    python3 hardware/modular/indoor/tools/gen_schematic.py
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT / "hardware/modular/indoor/schematic"
PROJECT = "modular-indoor"

_spec = importlib.util.spec_from_file_location("gen_outdoor", ROOT / "hardware/modular/outdoor/tools/gen_schematics.py")
gs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gs)


def build() -> "gs.Sch":
    comments = [
        "Not an AirGradient PCB. Off-the-shelf modules on one I2C bus, no M8 connector.",
        "Power: the S2 Mini's USB-C socket only. VBUS pin feeds the SPS30; 3V3 pin feeds the I2C modules.",
        "Firmware: examples/DiyProIndoorV4_2 built by firmware/modular/indoor (AG_MODULAR_INDOOR).",
        "Enclosure: hardware/modular/indoor/enclosure.",
        "A4 landscape 297 x 210 mm. Rev A, 2026-12-12.",
    ]
    sch = gs.Sch(PROJECT, "Modular indoor monitor (LOLIN S2 Mini, USB-C)", comments, rev="A", date="2026-12-12")
    libs = gs.build_libraries("A")
    # LOLIN S2 Mini: header pins used here. GPIO33/35 are the Arduino SDA/SCL.
    libs["Modular:MCU_I"] = gs.box_symbol(
        "Modular:MCU_I",
        [("3V3", "power_out"), ("GND", "power_in"), ("VBUS", "power_out")],
        [("IO33", "bidirectional"), ("IO35", "bidirectional")],
        half_w=22.86,
    )
    # 1.3" SH1106 I2C module, header order on the common boards: GND, VCC, SCL, SDA.
    libs["Modular:OLED"] = gs.box_symbol(
        "Modular:OLED",
        [],
        [("GND", "power_in"), ("VCC", "power_in"), ("SCL", "bidirectional"), ("SDA", "bidirectional")],
        half_w=15.24,
    )
    for lib_id in ("Modular:MCU_A", "Modular:MCU_B", "Modular:SCD30", "Modular:M8", "Modular:VBUS",
                   "Device:PTC", "Device:D", "Device:TVS", "Device:C"):
        libs.pop(lib_id, None)
    for sym in libs.values():
        sch.add_def(sym)
    for net, graphic in (("GND", gs.GND_GRAPHIC), ("+3V3", gs.ARROW_GRAPHIC), ("+5V_SPS", gs.ARROW_GRAPHIC)):
        sch.add_power_lib(net, graphic)

    # The USB-C socket is the only supply: VBUS (power_out onto +5V_SPS) and the
    # 3V3 pin (onboard ME6211, power_out onto +3V3). One PWR_FLAG drives GND.
    sch.wire(16.51, 132.08, 16.51, 124.46)
    sch.place_power("GND", 16.51, 124.46)
    sch.place_flag(16.51, 132.08)

    mcu = sch.place("Modular:MCU_I", "U1", "LOLIN S2 Mini", 62.23, 86.36)
    gs.wire_pins(sch, mcu, [
        ("3V3", "pwr", "+3V3", "left"),
        ("GND", "pwr", "GND", "left"),
        ("VBUS", "pwr", "+5V_SPS", "left"),
        ("IO33", "lbl", "SDA", "right"),
        ("IO35", "lbl", "SCL", "right"),
    ])
    for ref, x, net in (("R1", 119.38, "SDA"), ("R2", 137.16, "SCL")):
        r = sch.place("Device:R", ref, "4.7k", x, 48.26)
        gs.wire_pins(sch, r, [("1", "pwr", "+3V3", "up"), ("2", "lbl", net, "down")])

    sgp = sch.place("Modular:SGP41", "U2", "SGP41 VOC/NOx 0x59", 210.82, 55.88)
    gs.wire_pins(sch, sgp, [
        ("VIN", "pwr", "+3V3", "right"), ("3.3V", "nc", None, "right"), ("GND", "pwr", "GND", "right"),
        ("SCL", "lbl", "SCL", "right"), ("SDA", "lbl", "SDA", "right"),
    ])
    sht = sch.place("Modular:SHT45", "U3", "SHT45 0x44 VIN=3.3V", 210.82, 101.6)
    gs.wire_pins(sch, sht, [
        ("VIN", "pwr", "+3V3", "right"), ("3Vo", "nc", None, "right"), ("GND", "pwr", "GND", "right"),
        ("SCL", "lbl", "SCL", "right"), ("SDA", "lbl", "SDA", "right"),
    ])
    scd = sch.place("Modular:SCD41", "U4", "SCD41 CO2 0x62", 210.82, 147.32)
    gs.wire_pins(sch, scd, [
        ("VCC", "pwr", "+3V3", "right"), ("GND", "pwr", "GND", "right"),
        ("SCL", "lbl", "SCL", "right"), ("SDA", "lbl", "SDA", "right"),
    ])
    oled = sch.place("Modular:OLED", "U6", "OLED 1.3in SH1106 0x3C", 48.26, 162.56)
    gs.wire_pins(sch, oled, [
        ("GND", "pwr", "GND", "right"), ("VCC", "pwr", "+3V3", "right"),
        ("SCL", "lbl", "SCL", "right"), ("SDA", "lbl", "SDA", "right"),
    ])
    sps = sch.place("Modular:SPS30", "U5", "SPS30 I2C 0x69", 137.16, 162.56)
    gs.wire_pins(sch, sps, [
        ("VDD", "pwr", "+5V_SPS", "left"), ("SDA", "lbl", "SDA", "left"), ("SCL", "lbl", "SCL", "left"),
        ("GND", "pwr", "GND", "left"), ("SEL", "pwr", "GND", "right"),
    ])

    notes = [
        "Power: USB-C on the S2 Mini. VBUS pin (5 V, tied to the USB-C socket) = +5V_SPS = SPS30 VDD. 3V3 pin (ME6211) = +3V3.",
        "Never feed the 3V3 pin. Nothing else feeds VBUS, so no diode is needed (the outdoor version adds one for its M8).",
        "I2C at 100 kHz, 3.3 V: SDA GPIO33, SCL GPIO35 (Arduino lolin_s2_mini defaults). R1 and R2 are 4.7k to +3V3.",
        "Addresses: SGP41 0x59, SHT45 0x44, SCD41 0x62, SPS30 0x69 (SEL to GND before power-up), OLED 0x3C.",
        "Button 0 (GPIO0) on the board is read by the firmware (factory reset / Wi-Fi setup at boot).",
        "Leave open: GPIO3/4/5, GPIO7/9/11/12 (SPI), GPIO15 (LED), GPIO37/39 (Serial1), GPIO45/46 (strap).",
    ]
    y = 6.35
    for line in notes:
        sch.text(line, 8.89, y, 1.016, "left top")
        y += 2.54
    return sch


def main() -> None:
    sch = build()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{PROJECT}.kicad_sch").write_text(sch.dump())
    gs.write_project(OUT, PROJECT)
    print(f"wrote {OUT / (PROJECT + '.kicad_sch')}")


if __name__ == "__main__":
    main()
