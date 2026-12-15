"""Drawings of the button-0 door: cuts across it at rest and pressed (through the button and both clips),
seen from inside, fitting, and the bottom wall from outside. Writes docs/button-door.pdf (4 pages),
docs/button-door.png (page 1) and docs/button-door-fitting.png (page 3).

    python3 hardware/modular/indoor/enclosure/tools/door_pdf.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_indoor as bi  # noqa: E402
import manifold3d as m3  # noqa: E402
import numpy as np  # noqa: E402
box = bi.box


class dp:                                    # the names the drawing code uses
    door = staticmethod(bi.button_door_part)
    slot_cut = staticmethod(bi.door_slot_cut)
    ang = staticmethod(bi.door_angle)
    DROP = bi.DOOR_DROP
    cover = staticmethod(bi.front_cover)
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path
from matplotlib.patches import PathPatch
from matplotlib.backends.backend_pdf import PdfPages
cov = dp.cover()
def man(t):
    t = np.asarray(t, np.float64).reshape(-1, 3); v, inv = np.unique(np.round(t, 5), axis=0, return_inverse=True)
    return m3.Manifold(m3.Mesh(vert_properties=v.astype(np.float32), tri_verts=inv.reshape(-1, 3).astype(np.uint32)))
mods = dict(bi.module_outlines()); mcu, sps = man(mods["MCU"]), man(mods["SPS30"])
def polys(cs, ax, f, **kw):
    verts, codes = [], []
    for poly in cs.to_polygons():
        p = f(np.asarray(poly)); verts += list(p) + [p[0]]; codes += [Path.MOVETO] + [Path.LINETO] * (len(p) - 1) + [Path.CLOSEPOLY]
    if verts: ax.add_patch(PathPatch(Path(verts, codes), **kw))
PRESS = dp.ang(bi.DOOR["travel"])
YZ = lambda p: np.c_[p[:, 1], -p[:, 0]]           # after rotate([0,90,0]) slice: (z, y) -> plot (y, z)
def sec_x(m, X):
    return (m ^ box(X - 0.6, X + 0.6, -90, -60, -16, 6)).rotate([0, 90, 0]).slice(-X)
figs = []
# page 1: cuts across, seen from the top wall (looking toward the bottom wall)
cuts = ((58.8, "through the button's actuator (x 58.8)"), (53.8, "through the clip on the S2 Mini's side guide (x 53.8)"),
        (61.5, "through the clip by the bottom wall (x 61.5)"))
fig, axs = plt.subplots(3, 2, figsize=(13, 14), dpi=110)
for col, (th, t) in enumerate(((0.0, "At rest"), (PRESS, f"Knob slid {bi.DOOR['travel']} mm toward USB-C (slot end)"))):
    for row, (X, what) in enumerate(cuts):
        ax = axs[row, col]
        f = lambda p: np.c_[p[:, 1], p[:, 0]]
        polys(sec_x(cov, X), ax, f, fc="#d9d3c5", ec="#555", lw=0.6)
        polys(sec_x(mcu, X), ax, f, fc="#e9a07a", ec="#a04a1a", lw=0.6)
        polys(sec_x(sps, X), ax, f, fc="#bfe0dc", ec="#2a8a80", lw=0.6)
        polys(sec_x(dp.door(th), X), ax, f, fc="#f0c419", ec="#8a6d00", lw=1.0)
        ax.set_xlim(-84, -70); ax.set_ylim(-14, 1); ax.set_aspect("equal")
        ax.set_title(f"{t}: cut {what}", fontsize=9)
        ax.set_xlabel("y (mm)   ← S2 Mini / USB-C side          SPS30 side →", fontsize=8); ax.set_ylabel("z (mm): front face −13 ↑ back", fontsize=8)
a = axs[0, 0]
a.annotate("door, 2.0 thick", (-77.6, -6.0), (-76.0, -4.0), fontsize=8, arrowprops=dict(arrowstyle="->"))
a.annotate("rod Ø2.0 along\nthe door's lower edge", (-77.6, -11.9), (-75.5, -10.0), fontsize=8, arrowprops=dict(arrowstyle="->"))
a.annotate("button 0\nactuator", (-79.2, -7.0), (-83.6, -4.5), fontsize=8, arrowprops=dict(arrowstyle="->"))
a.text(-77.5, -13.7, "front face (inside at −13)", fontsize=7.5, ha="center")
axs[1, 0].annotate("clip on the outer face of the\nS2 Mini's side guide, 3.5 long", (-78.6, -11.0), (-76.0, -5.5), fontsize=8, arrowprops=dict(arrowstyle="->"))
axs[1, 0].annotate("side guide", (-79.4, -7.0), (-83.6, -4.5), fontsize=8, arrowprops=dict(arrowstyle="->"))
axs[2, 0].annotate("clip by the bottom wall, 2.2 long;\nthe door is cut away above it", (-78.6, -11.0), (-76.0, -5.5), fontsize=8, arrowprops=dict(arrowstyle="->"))
axs[0, 1].annotate("top swings ~5° onto the button", (-79.0, -5.0), (-83.6, -3.6), fontsize=8, arrowprops=dict(arrowstyle="->"))
fig.text(0.5, 0.005, "Seen from the top wall looking toward the bottom wall. Yellow: the door, one separate print. The rod snaps down into both clips (0.25 mm per side).", ha="center", fontsize=8.5)
fig.tight_layout(rect=(0, 0.015, 1, 1)); figs.append(fig)
# page 2: from inside (back case off): plan at z -7 and the knob through the wall
fig, axs = plt.subplots(1, 2, figsize=(13, 6.5), dpi=110)
for ax, th, t in ((axs[0], 0.0, "From inside (back off), cut at the knob (z −3.2): at rest"), (axs[1], PRESS, "Knob slid toward USB-C: pressed")):
    F = lambda p: np.c_[p[:, 1], -p[:, 0]]
    reg = box(48, 70, -90, -66, -16, 6)
    polys((cov ^ reg).slice(-3.2), ax, F, fc="#d9d3c5", ec="#555", lw=0.6)
    polys((cov ^ reg).slice(-11.5), ax, F, fc="none", ec="#999", lw=0.6, ls="--")
    polys((mcu ^ reg).slice(-8.4), ax, F, fc="#c9e6b8", ec="#4a8a2a", lw=0.6)
    polys((mcu ^ reg).slice(-7.0), ax, F, fc="#e9a07a", ec="#a04a1a", lw=0.6)
    polys((sps ^ reg).slice(-7.0), ax, F, fc="#bfe0dc", ec="#2a8a80", lw=0.6)
    polys(dp.door(th).slice(-3.2), ax, F, fc="#f0c419", ec="#8a6d00", lw=1.0)
    ax.set_xlim(-88, -70); ax.set_ylim(-68.5, -48); ax.set_aspect("equal"); ax.set_title(t, fontsize=9.5)
    ax.set_xlabel("y (mm)", fontsize=8); ax.set_ylabel("−x (mm): up = toward the top wall", fontsize=8)
    ax.text(-79, -64.2, "bottom wall", fontsize=8, ha="center", color="#555")
axs[0].annotate("knob 2.0 wide,\n2.0 mm out of the wall", (-77.6, -66.4), (-74.5, -67.8), fontsize=8, arrowprops=dict(arrowstyle="->"))
axs[0].annotate("rod and clips (dashed:\ncut at z −11.5)", (-76.6, -61.5), (-75.2, -56.5), fontsize=8, arrowprops=dict(arrowstyle="->"))
axs[0].annotate("S2 Mini, button 0", (-81.5, -58.8), (-87.5, -52), fontsize=8, arrowprops=dict(arrowstyle="->"))
axs[1].annotate("slide ←", (-79.2, -66.3), (-85.0, -67.6), fontsize=9, arrowprops=dict(arrowstyle="->", lw=1.3))
fig.tight_layout(); figs.append(fig)
# page: fitting
fig, axs = plt.subplots(1, 2, figsize=(13, 5.6), dpi=110)
for ax, dz, t in ((axs[0], dp.DROP, f"Fitting 1: lowered in 4.5 mm short of the wall, then the knob\nslid out through the slot, rod {dp.DROP:.2f} mm above the clips"), (axs[1], 0.0, "Fitting 2: press the rod down into both clips")):
    for X, ls in ((53.8, "-"),):
        f = lambda p: np.c_[p[:, 1], p[:, 0]]
        polys(sec_x(cov, X), ax, f, fc="#d9d3c5", ec="#555", lw=0.6)
        polys(sec_x(dp.door(0).translate([0, 0, dz]), X), ax, f, fc="#f0c419", ec="#8a6d00", lw=1.0)
    s2 = (cov ^ box(63.5, 66, -90, -66, -16, 6)).rotate([0, 90, 0]).slice(-64.6)
    ax.set_xlim(-84, -70); ax.set_ylim(-14, 4); ax.set_aspect("equal"); ax.set_title(t, fontsize=9.5)
    ax.set_xlabel("y (mm), cut through the clip on the side guide", fontsize=8)
fig.text(0.5, 0.01, f"Before the S2 Mini goes in. The slot in the bottom wall is taller by the same {bi.DOOR_DROP:.2f} mm so the knob can come down with the door.", ha="center", fontsize=8.5)
fig.tight_layout(rect=(0, 0.03, 1, 1)); figs.append(fig)
# page 3: bottom wall from outside
fig, ax = plt.subplots(figsize=(13, 4.8), dpi=110)
s = (cov ^ box(63.5, 66, -105, -55, -16, 6)).rotate([0, 90, 0]).slice(-64.6)
polys(s, ax, lambda p: np.c_[p[:, 1], p[:, 0]], fc="#e6e1d6", ec="#555", lw=0.6)
polys((dp.door(0) ^ box(64.9, 70, -90, -70, -16, 6)).rotate([0, 90, 0]).slice(-65.5), ax, lambda p: np.c_[p[:, 1], p[:, 0]], fc="#f0c419", ec="#8a6d00", lw=1)
ax.annotate("slide toward USB-C to press", (-78.6, -3.0), (-86.0, -12.5), fontsize=9, arrowprops=dict(arrowstyle="->", lw=1.3))
ax.set_xlim(-104, -56); ax.set_ylim(-15.5, 5); ax.set_aspect("equal")
ax.set_title("Bottom wall from outside: the knob (yellow) in its slot; USB-C on the left", fontsize=10)
ax.set_xlabel(f"y (mm). Slot {abs(dp.slot_cut().bounding_box()[4]-dp.slot_cut().bounding_box()[1]):.1f} × {abs(dp.slot_cut().bounding_box()[5]-dp.slot_cut().bounding_box()[2]):.1f} mm, R0.5; slash vent area {bi.usb_slash_section().area():.0f} mm²", fontsize=8.5)
fig.tight_layout(); figs.append(fig)
DOCS = bi.ENC / "docs"
figs[0].savefig(DOCS / "button-door.png")
figs[2].savefig(DOCS / "button-door-fitting.png")
with PdfPages(DOCS / "button-door.pdf") as pdf:
    for f in figs:
        pdf.savefig(f)
print(f"wrote {DOCS / 'button-door.pdf'}, button-door.png and button-door-fitting.png")
