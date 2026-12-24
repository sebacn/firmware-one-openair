#!/usr/bin/env python3
"""A4 PDF, 1:1 top view of Part A (print orientation: outer face on the bed).

Run from the repository root after build_enclosure.py:

    python3 hardware/modular/outdoor/enclosure/tools/top_view_pdf.py

Writes hardware/modular/outdoor/enclosure/docs/part-a-top-1to1-A4.pdf. Print it at
100 % (actual size) and check the 100 mm ruler.
"""
from pathlib import Path
import sys, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection, LineCollection
from matplotlib.patches import Circle
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_enclosure as v  # noqa: E402
import meshlib as b  # noqa: E402

STL = b.STL / "part-a-lolin32.stl"
OUT = b.DOCS / "part-a-top-1to1-A4.pdf"
t = b.load_stl(STL)
V, F = b.weld(t, dec=4)
T = V[F]
lo, hi = V.min(0), V.max(0)

# feature edges: boundary or normal angle > 25 deg
n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); fi = np.tile(np.arange(len(F)), 3)
Es = np.sort(E, axis=1); order = np.lexsort((Es[:, 1], Es[:, 0])); Es, fi = Es[order], fi[order]
same = np.all(Es[1:] == Es[:-1], axis=1)
segs = []
i = 0
while i < len(Es):
    if i + 1 < len(Es) and same[i]:
        a, c = fi[i], fi[i + 1]
        if np.dot(n[a], n[c]) < np.cos(np.radians(25)): segs.append(Es[i])
        i += 2
    else:
        segs.append(Es[i]); i += 1
segs = np.array(segs)
P = V[segs][:, :, :2]
# drop zero-length (vertical) edges in projection
P = P[np.linalg.norm(P[:, 0] - P[:, 1], axis=1) > 1e-3]

MM = 1 / 25.4
fig = plt.figure(figsize=(210 * MM, 297 * MM))
# drawing area: 1 data unit = 1 mm on paper
W, H = 150.0, 150.0
x0, y0 = 30.0, 95.0                      # lower-left of the drawing area on the page, mm
cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
ax = fig.add_axes([x0 / 210, y0 / 297, W / 210, H / 297])
ax.set_xlim(cx - W / 2, cx + W / 2); ax.set_ylim(cy - H / 2, cy + H / 2)
ax.set_aspect("auto"); ax.axis("off")

# faces, painted low to high, shaded by height
zc = T[:, :, 2].mean(1)
o = np.argsort(zc)
plate_top = 2.5
col = np.where((zc > plate_top + 0.05)[:, None], plt.cm.Blues(0.25 + 0.55 * np.clip((zc - plate_top) / (hi[2] - plate_top), 0, 1))[:, :3],
               np.array([[0.93, 0.93, 0.93]]))
up = n[:, 2] > 0.2
ax.add_collection(PolyCollection(T[o][:, :, :2][up[o]], facecolors=col[o][up[o]], edgecolors="none", linewidths=0, rasterized=False))
ax.add_collection(LineCollection(P, colors="black", linewidths=0.18))

# annotations (STL coordinates = layout drawing coordinates)
def label(x, y, tx, ty, s):
    ax.annotate(s, (x, y), (tx, ty), fontsize=6.5, ha="center", va="center",
                arrowprops=dict(arrowstyle="-", lw=0.4, color="#c0392b", shrinkA=0, shrinkB=0), color="#c0392b")
S = v.SPS
label((S["x0"] + S["x1"]) / 2, (S["y0"] + S["y1"]) / 2, 10, -58, "SPS30 on the plate, side walls, end stops\n41.4 x 12.6 opening, outlet + inlet holes, clip vent")
label(10, v.MCU["plane"], 52, -42, "LOLIN32 guides, board plane y = -14.5\nseat 1.2, slot 1.8, board 25.4 wide")
for n, (tx, ty) in {"SHT45": (40, 46), "SGP41": (-58, 34), "SCD41": (-58, -46)}.items():
    s_ = v.SENSORS[n]
    label(s_["cx"], s_["cy"], tx, ty, f"{n} clips, sensor down\nboard {s_['w']} x {s_['d']}, standoff {s_['hs']}")
label(v.M8["x"], v.M8["y"], 50, -58, f"M8 hole Ø8.2\n({v.M8['x']}, {v.M8['y']})")
for px, py in b.POSTS:
    ax.plot([px - 1.5, px + 1.5], [-py, -py], lw=0.3, color="#c0392b"); ax.plot([px, px], [-py - 1.5, -py + 1.5], lw=0.3, color="#c0392b")
ax.annotate("screw post", (28.242, 27.722), (55, 30), fontsize=6.5, color="#c0392b", ha="center",
            arrowprops=dict(arrowstyle="-", lw=0.4, color="#c0392b"))
ax.plot([-3, 3], [0, 0], lw=0.3, color="#c0392b"); ax.plot([0, 0], [-3, 3], lw=0.3, color="#c0392b")
ax.annotate("plate centre (0, 0)", (0, 0), (58, 8), fontsize=6.5, color="#c0392b", ha="center",
            arrowprops=dict(arrowstyle="-", lw=0.4, color="#c0392b"))

# overall dimensions
def dim_h(xa, xb, y, text, to=None):
    to = lo[1] if to is None else to
    ax.annotate("", (xa, y), (xb, y), arrowprops=dict(arrowstyle="<->", lw=0.5, shrinkA=0, shrinkB=0))
    s = 1.5 if y < to else -1.5
    ax.plot([xa, xa], [y - s, to], lw=0.25, color="k"); ax.plot([xb, xb], [y - s, to], lw=0.25, color="k")
    ax.text((xa + xb) / 2, y - 1.6 if y < to else y + 1.6, text, ha="center", va="top" if y < to else "bottom", fontsize=7)
def dim_v(ya, yb, x, text):
    ax.annotate("", (x, ya), (x, yb), arrowprops=dict(arrowstyle="<->", lw=0.5, shrinkA=0, shrinkB=0))
    ax.plot([x - 1.5, hi[0]], [ya, ya], lw=0.25, color="k"); ax.plot([x - 1.5, hi[0]], [yb, yb], lw=0.25, color="k")
    ax.text(x + 1.6, (ya + yb) / 2, text, ha="left", va="center", fontsize=7, rotation=90)
dim_h(lo[0], hi[0], lo[1] - 8, f"{hi[0] - lo[0]:.1f} mm")
dim_v(lo[1], hi[1], hi[0] + 8, f"{hi[1] - lo[1]:.1f} mm")
dim_h(-28.077, 28.242, hi[1] + 6, f"screw posts {28.242 + 28.077:.1f} mm c/c", to=27.722 + 4.5)
ax.annotate("", (-28.077 - 10, -27.722), (-28.077 - 10, 27.722), arrowprops=dict(arrowstyle="<->", lw=0.5, shrinkA=0, shrinkB=0))
ax.plot([-28.077 - 11.5, -28.077 - 4.5], [27.722, 27.722], lw=0.25, color="k"); ax.plot([-28.077 - 11.5, -28.077 - 4.5], [-27.722, -27.722], lw=0.25, color="k")
ax.text(-28.077 - 11.6, 12, f"{2 * 27.722:.1f} mm c/c", rotation=90, ha="right", va="center", fontsize=7)
# (dim_h draws extension lines down to the part edge; fine for the post dimension too)

# page text, in page mm
pg = fig.add_axes([0, 0, 1, 1]); pg.set_xlim(0, 210); pg.set_ylim(0, 297); pg.axis("off")
pg.text(15, 282, "Modular Part A — LOLIN32 standing — top view, scale 1:1", fontsize=12, weight="bold")
pg.text(15, 275.5, "hardware/modular/outdoor/enclosure/stl/part-a-lolin32.stl  ·  print orientation: outer face on the bed, holders up",
        fontsize=7.5, color="#444")
pg.text(15, 271, f"Part {hi[0]-lo[0]:.1f} × {hi[1]-lo[1]:.1f} mm, {hi[2]-lo[2]:.1f} mm tall. Grey = plate, blue = holders (darker = taller). "
        "Coordinates in mm from the plate centre, as in the layout drawing.", fontsize=7.5, color="#444")
# scale check rulers
def ruler(xa, ya, length, vertical=False):
    for k in range(0, int(length) + 1, 10):
        if vertical: pg.plot([xa, xa + (2.5 if k % 50 else 4)], [ya + k, ya + k], lw=0.4, color="k")
        else: pg.plot([xa + k, xa + k], [ya, ya + (2.5 if k % 50 else 4)], lw=0.4, color="k")
        if k % 50 == 0:
            if vertical: pg.text(xa + 5, ya + k, f"{k}", fontsize=6, va="center")
            else: pg.text(xa + k, ya + 5, f"{k}", fontsize=6, ha="center")
    if vertical: pg.plot([xa, xa], [ya, ya + length], lw=0.6, color="k")
    else: pg.plot([xa, xa + length], [ya, ya], lw=0.6, color="k")
ruler(15, 60, 100)
pg.text(15, 52, "Scale check: this ruler must measure exactly 100 mm.", fontsize=8)
ruler(185, 95, 150, vertical=True)
pg.text(15, 42, "Print at 100 % / “Actual size”. Turn off “Fit to page” and “Shrink oversized pages”.", fontsize=8.5, weight="bold")
pg.text(15, 36, "Use the drawing to check module fit and hole positions before printing the part. "
        "Through-holes (vents, M8, screw holes) show as outlines on the grey plate.", fontsize=7.5, color="#444")
pg.text(15, 20, "Derived from AirGradient Outdoor DIY enclosure, CC BY-SA 4.0. Generated from the STL in the repository.", fontsize=6.5, color="#777")
fig.savefig(OUT, format="pdf", metadata={"CreationDate": None, "ModDate": None})
print("wrote", OUT, "bbox", lo.round(2), hi.round(2))
