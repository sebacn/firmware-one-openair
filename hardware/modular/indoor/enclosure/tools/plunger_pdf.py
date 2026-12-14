"""Drawings of the button-0 plunger: a cut at the button's height at rest and pushed home, how to fit it, cuts
across the stem with the part and its sizes, and the bottom wall from outside. Writes docs/button-plunger.pdf
(4 pages), docs/button-plunger.png (page 1) and docs/button-plunger-fitting.png (page 2).

    python3 hardware/modular/indoor/enclosure/tools/plunger_pdf.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_indoor as bi  # noqa: E402
import manifold3d as m3  # noqa: E402
import numpy as np  # noqa: E402
box = bi.box
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path
from matplotlib.patches import PathPatch, Rectangle, FancyBboxPatch
from matplotlib.backends.backend_pdf import PdfPages
cov = bi.front_cover()
mods = dict(bi.module_outlines())
def man(t):
    t = np.asarray(t, np.float64).reshape(-1, 3)
    v, inv = np.unique(np.round(t, 5), axis=0, return_inverse=True)
    return m3.Manifold(m3.Mesh(vert_properties=v.astype(np.float32), tri_verts=inv.reshape(-1, 3).astype(np.uint32)))
mcu, sps = man(mods["MCU"]), man(mods["SPS30"])
def polys(cs, ax, f, **kw):
    verts, codes = [], []
    for poly in cs.to_polygons():
        p = f(np.asarray(poly)); verts += list(p) + [p[0]]; codes += [Path.MOVETO] + [Path.LINETO] * (len(p) - 1) + [Path.CLOSEPOLY]
    if verts: ax.add_patch(PathPatch(Path(verts, codes), **kw))
PLAN = lambda p: np.c_[p[:, 1], -p[:, 0]]       # y across, up = into the case (-x)
REG = box(50, 68, -86, -68, -16, 6)
figs = []
T = bi.PLUNGER["travel"]
# page 1: plan section at the button's height, rest and pushed
fig, axs = plt.subplots(1, 2, figsize=(14, 7.6), dpi=110)
for ax, t, title in ((axs[0], 0.0, "At rest"), (axs[1], T, f"Pushed {T} mm: end flush with the wall")):
    z = -6.9
    polys((cov ^ REG).slice(z), ax, PLAN, fc="#d9d3c5", ec="#555", lw=0.6)
    polys((cov ^ REG).slice(-10.0), ax, PLAN, fc="none", ec="#999", lw=0.5, ls="--")
    polys((mcu ^ REG).slice(-8.4), ax, PLAN, fc="#c9e6b8", ec="#4a8a2a", lw=0.6)
    polys((mcu ^ REG).slice(z), ax, PLAN, fc="#e9a07a", ec="#a04a1a", lw=0.7)
    polys((sps ^ REG).slice(z), ax, PLAN, fc="#bfe0dc", ec="#2a8a80", lw=0.6)
    polys(bi.plunger_part(t).slice(z), ax, PLAN, fc="#f0c419", ec="#8a6d00", lw=1.0, alpha=0.95)
    ax.set_xlim(-85, -70); ax.set_ylim(-67.5, -54); ax.set_aspect("equal"); ax.set_title(title, fontsize=11)
    ax.set_xlabel("y (mm)   ← S2 Mini          SPS30 →", fontsize=8.5); ax.set_ylabel("−x (mm), up = into the case", fontsize=8.5)
    ax.text(-83.5, -58.6, "S2 Mini\n(PCB)", fontsize=8.5, color="#2f6a14")
    ax.text(-82.8, -60.4, "button 0", fontsize=8, color="#a04a1a")
    ax.text(-73.3, -60, "SPS30", fontsize=8.5, color="#1e6a62")
    ax.text(-77.35, -64.0, "bottom wall", fontsize=8, ha="center", color="#555")
    ax.annotate("push", (-76.1, -65.6), (-76.1, -67.2), ha="center", fontsize=9, arrowprops=dict(arrowstyle="->", lw=1.4)) if t == 0 else None
axs[0].annotate("45° wedge", (-79.4, -60.8), (-83.5, -62.6), fontsize=8.5, arrowprops=dict(arrowstyle="->"))
axs[0].annotate("wedge block rests on the wall:\nthe outward stop", (-79.6, -62.4), (-84.6, -64.6), fontsize=8, arrowprops=dict(arrowstyle="->"))
axs[0].annotate("0.15 gap", (-78.68, -59.0), (-83.8, -56.0), fontsize=8, arrowprops=dict(arrowstyle="->"))
axs[1].annotate("actuator pushed in 0.4 mm\n(ramp takes 0.3 of the travel up first)", (-79.0, -60.1), (-84.6, -56.0), fontsize=8, arrowprops=dict(arrowstyle="->"))
fig.text(0.5, 0.01, "Cut at the button's height (z −6.9), seen from the back. Yellow: the push plunger (separate print). Dashed grey: the floor it slides on (z −10).\n"
         "No inner stop or hook any more: the end stands 0.7 mm out at rest and is flush with the wall when pushed home.", ha="center", fontsize=8.5)
fig.tight_layout(rect=(0, 0.03, 1, 1)); figs.append(fig)
# page 2: cross sections across the stem, and the part
fig, axs = plt.subplots(1, 3, figsize=(15, 6.2), dpi=110)
for ax, X, title in ((axs[0], 58.3, "Cut across at x 58.3 (button): stem on the floor, ridge in its groove"),
                     (axs[1], 60.5, "Cut across at x 60.5 (the wedge) at rest")):
    reg = box(X - 1, X + 1, -86, -68, -16, 6)
    f = lambda p: np.c_[p[:, 1], p[:, 0]]
    polys((cov ^ reg).rotate([0, 90, 0]).slice(-X), ax, f, fc="#d9d3c5", ec="#555", lw=0.6)
    polys((mcu ^ reg).rotate([0, 90, 0]).slice(-X), ax, f, fc="#c9e6b8", ec="#4a8a2a", lw=0.6)
    ax.axhline(-7.0, color="r", lw=0.6, ls=":")
    polys((bi.plunger_part(0) ^ reg).rotate([0, 90, 0]).slice(-X), ax, f, fc="#f0c419", ec="#8a6d00", lw=1.0)
    polys((sps ^ reg).rotate([0, 90, 0]).slice(-X), ax, f, fc="#bfe0dc", ec="#2a8a80", lw=0.6)
    ax.set_xlim(-84, -71); ax.set_ylim(-13.5, -1.0); ax.set_aspect("equal"); ax.set_title(title, fontsize=9.5)
    ax.set_xlabel("y (mm)", fontsize=8.5); ax.set_ylabel("z (mm), front face at −13", fontsize=8.5)
axs[0].annotate("ridge 1.0 wide in a 1.4 × 0.8 groove", (-76.1, -7.5), (-82.8, -11.6), fontsize=8, arrowprops=dict(arrowstyle="->"))
axs[0].annotate("stem 5.0 × 5.0, centred on\nthe button (z −7.0)", (-77.8, -5.5), (-83.5, -2.6), fontsize=8, arrowprops=dict(arrowstyle="->"))
axs[1].annotate("wedge", (-79.2, -6.0), (-82.5, -3.0), fontsize=8, arrowprops=dict(arrowstyle="->"))
axs[1].annotate("S2 Mini PCB edge", (-80.6, -8.4), (-82.7, -11.5), fontsize=8, arrowprops=dict(arrowstyle="->"))
ax = axs[2]
pl = bi.plunger_part(0)
polys(pl.slice(-6.7), ax, PLAN, fc="#f0c419", ec="#8a6d00", lw=1.0)
ax.set_xlim(-81.5, -72); ax.set_ylim(-67, -56); ax.set_aspect("equal"); ax.set_title("The plunger (print it lying flat on this face)", fontsize=9.5)
def d(p0, p1, t, off=(0.2, 0)):
    ax.annotate("", p0, p1, arrowprops=dict(arrowstyle="<->", lw=0.8, color="r")); ax.text((p0[0] + p1[0]) / 2 + off[0], (p0[1] + p1[1]) / 2 + off[1], t, color="r", fontsize=8)
d((-73.1, -57.0), (-73.1, -65.5), "8.5", (0.2, 0))
d((-78.6, -56.5), (-73.6, -56.5), "5.0", (-0.4, 0.25))
d((-80.25, -63.2), (-78.6, -63.2), "1.65", (-0.4, -0.5))
d((-80.9, -59.95), (-80.9, -62.6), "2.65", (-0.6, -0.1))
ax.text(-76.1, -63.5, "thickness 5.0 (z)\ngroove 1.4 × 0.8\nunderneath, full length", ha="center", fontsize=8)
ax.text(-80.2, -59.6, "45°", fontsize=8.5, color="r"); ax.text(-81.3, -65.3, "left face: file to fit\nthe button if needed", fontsize=7.5, color="#8a6d00")
fig.tight_layout(); figs.append(fig)
# page 3: bottom wall from outside
fig, ax = plt.subplots(figsize=(13, 5.0), dpi=110)
s = (cov ^ box(63.5, 66, -105, -55, -16, 6)).rotate([0, 90, 0]).slice(-64.6)
polys(s, ax, lambda p: np.c_[p[:, 1], p[:, 0]], fc="#e6e1d6", ec="#555", lw=0.6)
polys((bi.plunger_part(0) ^ box(64.5, 70, -90, -70, -16, 6)).rotate([0, 90, 0]).slice(-65.5), ax, lambda p: np.c_[p[:, 1], p[:, 0]], fc="#f0c419", ec="#8a6d00", lw=1)
ax.set_xlim(-104, -56); ax.set_ylim(-15.5, 5); ax.set_aspect("equal")
ax.set_title("Bottom wall from outside: plunger end (yellow) in its 5.4 × 5.4 hole (R0.4); USB-C slashes cut back round it", fontsize=10)
ax.text(-93.0, -3, "USB-C", ha="center", fontsize=9); ax.text(-76.1, -3.4, "button", ha="center", fontsize=9)
ax.set_xlabel(f"y (mm); the end stands 0.7 mm out at rest, flush when pushed home. Slash vent area {bi.usb_slash_section().area():.0f} mm² (104 with the slider).", fontsize=8.5)
fig.tight_layout(); figs.append(fig)
# page: the hook over the wedge block, and fitting, seen from the S2 Mini side (cut at y -79.4, through the wedge block)
fig, axs = plt.subplots(1, 3, figsize=(15, 5.6), dpi=110)
Y = -79.4
steps = [(2.7, 5.0, "1  Back case off, S2 Mini not fitted yet:\nlower the plunger in, 2.7 mm short of the wall"),
         (2.7, 0.0, "2  Down on the floor, groove on the ridge\n(the ridge and stem are behind this cut)"),
         (0.0, 0.0, "3  Slide it to the wall: the end goes out\nthrough the hole, the wedge block under the hook")]
for ax, (t, dz, title) in zip(axs, steps):
    reg = box(50, 68, Y - 0.01, Y + 0.01, -16, 6)
    f = lambda p: np.c_[-p[:, 0], p[:, 1]]
    sec = lambda m: (m ^ box(50, 68, Y - 1, Y + 1, -16, 10)).rotate([90, 0, 0]).slice(Y)
    polys(sec(cov), ax, lambda p: np.c_[p[:, 0], -p[:, 1]] , fc="#d9d3c5", ec="#555", lw=0.6)
    pl = bi.plunger_part(t).translate([0, 0, dz])
    polys(sec(pl), ax, lambda p: np.c_[p[:, 0], -p[:, 1]], fc="#f0c419", ec="#8a6d00", lw=1.0)
    s2 = (pl ^ box(50, 68, -77.6, -77.4, -16, 10)).rotate([90, 0, 0]).slice(-77.5)
    polys(s2, ax, lambda p: np.c_[p[:, 0], -p[:, 1]], fc="none", ec="#8a6d00", lw=0.8, ls="--")
    ax.set_xlim(51, 67); ax.set_ylim(-14, 2.5); ax.set_aspect("equal"); ax.set_title(title, fontsize=9)
    ax.set_xlabel("x (mm), bottom wall on the right", fontsize=8); ax.set_ylabel("z (mm), front face at −13", fontsize=8)
axs[2].annotate("hook on the wall\n(over the wedge block)", (61.6, -3.8), (53.0, 0.8), fontsize=8, arrowprops=dict(arrowstyle="->"))
axs[2].annotate("wedge block\nrests on the wall", (61.8, -7.0), (52.5, -11.5), fontsize=8, arrowprops=dict(arrowstyle="->"))
axs[2].annotate("0.7 out", (65.2, -7.0), (64.2, -12.0), fontsize=8, arrowprops=dict(arrowstyle="->"))
fig.text(0.5, 0.01, "Cut through the wedge block (y −79.4), seen from the S2 Mini side; dashed: the stem's outline further in (with its hole in the wall). Then fit the S2 Mini.", ha="center", fontsize=8.5)
fig.tight_layout(rect=(0, 0.03, 1, 1)); figs.insert(1, fig)
figs[2], figs[3] = figs[3], figs[2]
DOCS = bi.ENC / "docs"
figs[0].savefig(DOCS / "button-plunger.png")
figs[1].savefig(DOCS / "button-plunger-fitting.png")
with PdfPages(DOCS / "button-plunger.pdf") as pdf:
    for f in figs:
        pdf.savefig(f)
print(f"wrote {DOCS / 'button-plunger.pdf'}, button-plunger.png and button-plunger-fitting.png")
