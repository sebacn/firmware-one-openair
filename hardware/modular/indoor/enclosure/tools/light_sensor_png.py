#!/usr/bin/env python3
"""Drawing of the optional GY-302 light sensor in the front cover variant: docs/light-sensor.png.

    python3 hardware/modular/indoor/enclosure/tools/light_sensor_png.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, PathPatch, Rectangle
from matplotlib.path import Path as MPath

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_indoor as bi  # noqa: E402

COLS = {"MCU": "#c0504d", "OLED": "#3f4247", "SPS30": "#2a9d8f", "SHT45": "#2c6fbb", "SGP41": "#7b4fbf",
        "SCD41": "#2e9e44"}
BOARD = "#3d6fd6"


def polys(man, z):
    return [np.array(p) for p in man.slice(z).to_polygons()]


def draw(ax, ps, f, fc="#c8c8c8", ec="k", lw=0.5):
    v, c = [], []
    for p in ps:
        pts = [f(*q) for q in p]
        pts.append(pts[0])
        v += pts
        c += [MPath.MOVETO] + [MPath.LINETO] * (len(pts) - 2) + [MPath.CLOSEPOLY]
    if v:
        ax.add_patch(PathPatch(MPath(v, c), fc=fc, ec=ec, lw=lw))


def rect(ax, f, x0, x1, y0, y1, **kw):
    a, b = f(x0, y0), f(x1, y1)
    ax.add_patch(Rectangle((min(a[0], b[0]), min(a[1], b[1])), abs(b[0] - a[0]), abs(b[1] - a[1]), **kw))


def main():
    cover = bi.front_cover(light_sensor=True)
    ls = bi.LIGHT_SENSOR
    x0, x1, y0, y1 = bi.light_sensor_rect()
    wx, wy = bi.light_sensor_window_centre()
    w = ls["window"]
    st, t = ls["stand"], ls["board"][2]
    mods = {n: (np.asarray(tr).reshape(-1, 3).min(0), np.asarray(tr).reshape(-1, 3).max(0)) for n, tr in bi.module_outlines()}

    fig = plt.figure(figsize=(16, 17))
    gs = fig.add_gridspec(3, 2, height_ratios=[1, 1.1, 0.95])

    front = lambda x, y: (-y, -x)                     # seen from the front: right = -y, up = -x
    ax = fig.add_subplot(gs[0, :])
    draw(ax, polys(cover, -14.8), front)
    ax.add_patch(Circle(front(wx, wy), w["d_out"] / 2, fc="none", ec="#1a7f1a", lw=1.2, ls="--"))
    ax.annotate(f"light sensor window: cone Ø{w['d_in']} inside → Ø{w['d_out']} outside, centred on the BH1750",
                xy=front(wx, wy + 1), xytext=(48, -61), color="#1a7f1a", fontsize=11,
                arrowprops=dict(arrowstyle="->", color="#1a7f1a"))
    ax.set_xlim(14, 152); ax.set_ylim(-66, -4); ax.set_aspect("equal"); ax.grid(alpha=0.25)
    ax.set_title("Front cover with GY-302 (stl/front-cover-gy302.stl), seen from the front", fontsize=13, loc="left")

    inside = lambda x, y: (y, -x)                     # seen from behind (mirrored): right = +y
    a2 = fig.add_subplot(gs[1, :])
    draw(a2, polys(cover, bi.FACE + 0.6), inside)
    for n, (lo, hi) in mods.items():
        rect(a2, inside, lo[0], hi[0], lo[1], hi[1], fc="none", ec=COLS.get(n, "k"), lw=1.4, ls="--" if n == "MCU" else "-")
    rect(a2, inside, x0, x1, y0, y1, fc=BOARD, ec="#1a3c8a", lw=1.2, alpha=0.45)
    a2.add_patch(Circle(inside(wx, wy), 0.9, fc="#222", ec="w", lw=0.8))
    a2.text(wy, -x0 - 9.5, "GY-302\n18.5 × 13.9", color="#10307a", ha="center", va="center", fontsize=10, weight="bold")
    a2.text(wy, -x1 - 0.7, "header pads: wires to VCC→3V3, GND, SCL, SDA (ADDR open)", color="#10307a", ha="center",
            va="top", fontsize=9)
    a2.text(-93, -30.4, "S2 Mini (dashed), 4.1 mm above the face", color=COLS["MCU"], fontsize=10, ha="center")
    a2.text(-115, -20, "OLED", color="w", fontsize=10, ha="center", bbox=dict(fc=COLS["OLED"], ec="none"))
    a2.annotate("pegs Ø2.6 through the Ø3 holes,\non 1.2 mm standoffs", xy=(y0 + 2.5, -x0 - 2.6), xytext=(-74, -27),
                fontsize=9, arrowprops=dict(arrowstyle="->"))
    a2.annotate("corner standoffs", xy=(y1 - 0.5, -x1 + 0.5), xytext=(-76, -56), fontsize=9,
                arrowprops=dict(arrowstyle="->"))
    a2.set_xlim(-146, -60); a2.set_ylim(-64, -12); a2.set_aspect("equal"); a2.grid(alpha=0.25)
    a2.set_title("Inside, seen from behind (mirrored), 0.6 mm above the face: the GY-302 lies flat under the S2 Mini, "
                 "components and sensor toward the front", fontsize=12, loc="left")

    sec = lambda X, Z: (Z, -X)                        # horizontal = z (front at left), up = -x
    a3 = fig.add_subplot(gs[2, 0])
    draw(a3, [np.array(p) for p in cover.rotate([-90, 0, 0]).slice(-wy).to_polygons()], sec)
    face = bi.FACE
    rect(a3, sec, x0, x1, face + st, face + st + t, fc=BOARD, ec="#1a3c8a")
    cl, cw, ch = ls["chip"]["size"]
    rect(a3, sec, wx - cw / 2, wx + cw / 2, face + st - ch, face + st, fc="#222", ec="k")
    lo, hi = mods["MCU"]
    rect(a3, sec, lo[0], 62.1, face + 4.1, face + 5.1, fc=COLS["MCU"], ec="k", alpha=0.8)
    a3.annotate("S2 Mini PCB", xy=(face + 4.6, -36), xytext=(-6.5, -30), fontsize=9, arrowprops=dict(arrowstyle="->"))
    a3.annotate("GY-302 PCB", xy=(face + st + t / 2, -48), xytext=(-8, -51), fontsize=9, arrowprops=dict(arrowstyle="->"))
    a3.annotate("BH1750", xy=(face + st - ch / 2, -wx), xytext=(-11, -36.5), fontsize=9, arrowprops=dict(arrowstyle="->"))
    a3.annotate("window", xy=(-14.2, -wx), xytext=(-15.8, -46), fontsize=9, arrowprops=dict(arrowstyle="->"))
    a3.set_xlim(-16, -2); a3.set_ylim(-55, -27); a3.set_aspect("equal"); a3.grid(alpha=0.25)
    a3.set_title(f"Section through the window (y {wy:.2f})", fontsize=12, loc="left")
    a3.set_xlabel("z (front face at left)"); a3.set_ylabel("−x (up)")

    a4 = fig.add_subplot(gs[2, 1]); a4.axis("off")
    a4.text(0, 1, "Fitting the GY-302", fontsize=13, weight="bold", va="top")
    a4.text(0, 0.9,
            "1. Solder four wires to its pads, without the header:\n   VCC → 3V3, GND → GND, SCL and SDA to the bus.\n"
            "   Leave ADDR open (address 0x23).\n"
            "2. Fit it before the S2 Mini: components down, mounting\n   holes over the two pegs (toward the top wall),\n"
            "   pads toward the bottom wall.\n"
            "3. Fix it with a dot of hot glue on its back; keep glue\n   away from the BH1750 and the window.\n"
            "4. The S2 Mini then goes over it, 1.3 mm above its back.",
            fontsize=10.5, va="top", linespacing=1.5)

    plt.tight_layout()
    out = bi.ENC / "docs" / "light-sensor.png"
    plt.savefig(out, dpi=70)
    print("wrote", out)


if __name__ == "__main__":
    main()
