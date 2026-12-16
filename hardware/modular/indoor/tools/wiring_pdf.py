#!/usr/bin/env python3
"""Draw the modular indoor monitor's wiring as a printable A4 landscape PDF (and a PNG).

Same circuit as schematic/modular-indoor.kicad_sch, drawn as buses: the S2 Mini on
the left, the five nets across the sheet, each module hanging off them. Writes
hardware/modular/indoor/docs/schematic-indoor-A4.pdf and schematic-indoor.png.

    python3 hardware/modular/indoor/tools/wiring_pdf.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

DOCS = Path(__file__).resolve().parents[1] / "docs"
W, H = 297.0, 210.0                                   # A4 landscape, mm

NETS = [("+5V_SPS", "#b03a2e", 150.0), ("+3V3", "#c27c0e", 140.0), ("SDA", "#1f618d", 130.0),
        ("SCL", "#117a65", 120.0), ("GND", "#222222", 110.0)]
NET_Y = {n: y for n, _, y in NETS}
NET_C = {n: c for n, c, _ in NETS}
X0, X1 = 72.0, 268.0                                  # bus extent

# (ref, title, subtitle, x centre, [(pin label, net or None)])
MODULES = [
    ("R1", "4.7 kΩ", "SDA pull-up", 80.0, [("1", "+3V3"), ("2", "SDA")]),
    ("R2", "4.7 kΩ", "SCL pull-up", 99.0, [("1", "+3V3"), ("2", "SCL")]),
    ("U2", "SGP41", "VOC / NOx · 0x59", 126.0, [("VIN", "+3V3"), ("3.3V", None), ("GND", "GND"), ("SCL", "SCL"), ("SDA", "SDA")]),
    ("U3", "SHT45", "T / RH · 0x44", 157.0, [("VIN", "+3V3"), ("3Vo", None), ("GND", "GND"), ("SCL", "SCL"), ("SDA", "SDA")]),
    ("U4", "SCD41", "CO₂ · 0x62", 186.0, [("GND", "GND"), ("VCC", "+3V3"), ("SCL", "SCL"), ("SDA", "SDA")]),
    ("U5", "SPS30", "PM · I²C 0x69", 215.0, [("VDD", "+5V_SPS"), ("SDA", "SDA"), ("SCL", "SCL"), ("SEL", "GND"), ("GND", "GND")]),
    ("U6", "OLED 1.3\"", "SH1106 · 0x3C", 246.0, [("GND", "GND"), ("VCC", "+3V3"), ("SCL", "SCL"), ("SDA", "SDA")]),
]


def main() -> None:
    fig = plt.figure(figsize=(W / 25.4, H / 25.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")
    ax.add_patch(plt.Rectangle((5, 5), W - 10, H - 10, fill=False, lw=0.6))

    ax.text(10, H - 14, "Modular indoor monitor: wiring", fontsize=15, weight="bold")
    ax.text(10, H - 21, "WEMOS LOLIN S2 Mini, USB-C powered; every module on one I²C bus at 100 kHz, 3.3 V. "
            "Same circuit as schematic/modular-indoor.kicad_sch.", fontsize=8.5)

    # buses
    for name, color, y in NETS:
        ax.plot([X0, X1], [y, y], color=color, lw=1.6, solid_capstyle="round")
        ax.text(X1 + 1.5, y, name, color=color, fontsize=8, va="center", weight="bold")

    # MCU
    mx0, mx1, my0, my1 = 18.0, 58.0, 100.0, 172.0
    ax.add_patch(FancyBboxPatch((mx0, my0), mx1 - mx0, my1 - my0, boxstyle="round,pad=0,rounding_size=2",
                                fc="#efe6f5", ec="#6c3483", lw=1.0))
    ax.text((mx0 + mx1) / 2, my1 - 6, "U1  LOLIN S2 Mini", ha="center", fontsize=9.5, weight="bold", color="#4a235a")
    ax.text((mx0 + mx1) / 2, my1 - 11, "ESP32-S2 · USB-C", ha="center", fontsize=7.5, color="#4a235a")
    for pin, net in (("VBUS", "+5V_SPS"), ("3V3", "+3V3"), ("GPIO33", "SDA"), ("GPIO35", "SCL"), ("GND", "GND")):
        y = NET_Y[net]
        ax.text(mx1 - 1.5, y, pin, ha="right", va="center", fontsize=7.5)
        ax.plot([mx1, X0], [y, y], color=NET_C[net], lw=1.6)
        ax.plot([X0], [y], "o", ms=3, color=NET_C[net])
    ax.text((mx0 + mx1) / 2, my0 + 4, "button 0 = GPIO0 (read by firmware)", ha="center", fontsize=6.5, color="#4a235a")
    ax.annotate("USB-C\n5 V in", (mx0, 112), (mx0 - 10, 112), ha="center", va="center", fontsize=7,
                arrowprops=dict(arrowstyle="->", lw=0.8))

    # modules
    for ref, title, sub, xc, pins in MODULES:
        n = len(pins)
        pitch = 5.0
        w = max(16.0, pitch * (n + 1))
        by0 = 58.0 if not ref.startswith("R") else 70.0
        bh = 30.0 if not ref.startswith("R") else 18.0
        ax.add_patch(FancyBboxPatch((xc - w / 2, by0), w, bh, boxstyle="round,pad=0,rounding_size=1.5",
                                    fc="#eaf2f8" if not ref.startswith("R") else "#f4f6f6", ec="#2e4053", lw=0.9))
        ax.text(xc, by0 + bh - 12, f"{ref}  {title}", ha="center", fontsize=8.5 if not ref.startswith("R") else 7.5, weight="bold")
        ax.text(xc, by0 + bh - 16.5, sub, ha="center", fontsize=6.5)
        top = by0 + bh
        for k, (pin, net) in enumerate(pins):
            px = xc - (n - 1) * pitch / 2 + k * pitch
            ax.text(px, top - 1.2, pin, ha="center", va="top", fontsize=5.5, rotation=90 if len(pin) > 3 else 0)
            if net is None:
                ax.plot([px, px], [top, top + 4], color="#7f8c8d", lw=0.8)
                ax.plot([px - 1, px + 1], [top + 3, top + 5], color="#7f8c8d", lw=0.8)
                ax.plot([px - 1, px + 1], [top + 5, top + 3], color="#7f8c8d", lw=0.8)
                continue
            ax.plot([px, px], [top, NET_Y[net]], color=NET_C[net], lw=1.0)
            ax.plot([px], [NET_Y[net]], "o", ms=2.6, color=NET_C[net])

    notes = [
        "Power: only the S2 Mini's USB-C. Its VBUS pin is tied to the USB-C socket and feeds the SPS30 (5 V ±10 %). "
        "Its 3V3 pin (ME6211 LDO) feeds the other modules. Never feed the 3V3 pin.",
        "SPS30: SEL to GND before power-up selects I²C. I²C max 100 kHz. SCD41 draws up to about 205 mA peaks from 3.3 V.",
        "SGP41 and SHT45 breakouts: VIN from 3.3 V; leave their 3.3V / 3Vo regulator outputs open. "
        "Their STEMMA QT sockets are not used (wires soldered to the pads).",
        "Leave open on the S2 Mini: GPIO3/4/5, GPIO7/9/11/12 (SPI), GPIO15 (LED), GPIO37/39 (Serial1), GPIO45/46 (strapping).",
        "Firmware: examples/OneOpenAir built with  pio run -d firmware/modular/indoor -e modular-indoor-lolin-s2-mini (or -s3-mini).",
    ]
    y = 46.0
    for line in notes:
        ax.text(10, y, line, fontsize=7.2)
        y -= 6.0
    ax.text(W - 10, 9, "Modular indoor monitor · rev A · 2026-12-12 · CC BY-SA 4.0", ha="right", fontsize=7)

    DOCS.mkdir(parents=True, exist_ok=True)
    fig.savefig(DOCS / "schematic-indoor-A4.pdf")
    fig.savefig(DOCS / "schematic-indoor.png", dpi=110)
    print(f"wrote {DOCS / 'schematic-indoor-A4.pdf'} and schematic-indoor.png")


if __name__ == "__main__":
    main()
