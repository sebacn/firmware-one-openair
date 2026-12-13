"""Drawings of the button-0 slider: bottom wall from below, a cut at button height, a cut across the slider with
the part itself, and how to fit it. Writes docs/button-slider.pdf (4 pages) and docs/button-slider.png.

    python3 hardware/modular/indoor/enclosure/tools/slider_pdf.py
"""
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, FancyArrowPatch
from matplotlib.backends.backend_pdf import PdfPages
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_indoor as bi  # noqa: E402

DOCS = bi.ENC / "docs"
cov, sl = bi.front_cover(), bi.slider_part()
G = bi.SLIDER
WALLC, SLC, BC, ACT = "#c9c3b6", "#f5cf8e", "#d7bde2", "#555555"
def polys(ax, sec, fc, ec="k", lw=0.5, tf=lambda p: p, **kw):
    for p in sec.to_polygons(): ax.add_patch(Polygon([tf(q) for q in p], fc=fc, ec=ec, lw=lw, **kw))
def dim(ax, a, b, off, text, horiz=True, fs=7, color="#a93226"):
    (x0, y0), (x1, y1) = a, b
    if horiz:
        y = off; ax.annotate("", (x0, y), (x1, y), arrowprops=dict(arrowstyle="<->", lw=0.6, color=color, shrinkA=0, shrinkB=0))
        ax.plot([x0, x0], [y0, y], lw=0.3, color=color); ax.plot([x1, x1], [y1, y], lw=0.3, color=color)
        ax.text((x0 + x1) / 2, y, text, ha="center", va="bottom", fontsize=fs, color=color)
    else:
        x = off; ax.annotate("", (x, y0), (x, y1), arrowprops=dict(arrowstyle="<->", lw=0.6, color=color, shrinkA=0, shrinkB=0))
        ax.plot([x0, x], [y0, y0], lw=0.3, color=color); ax.plot([x1, x], [y1, y1], lw=0.3, color=color)
        ax.text(x, (y0 + y1) / 2, " " + text, ha="left", va="center", fontsize=fs, color=color)
Tyz = np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0]], float)   # plane x=const -> (y, z)
Tzx = np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0]], float)   # plane y=const -> (z, x)
figs = []

# 1: bottom wall from below, before / after
fig, axs = plt.subplots(1, 1, figsize=(8.3, 3.8), dpi=120)
axs = [axs]
for ax, c, lab in ((axs[0], cov, "with the button-0 slider"),):
    polys(ax, c.transform(Tyz).slice(64.7), WALLC)
    if c is cov:
        polys(ax, sl.transform(Tyz).slice(65.5), SLC, ec="#9c640c")
        for yy in (-77.1, -76.6, -76.1): ax.plot([yy, yy], [-7.9, -5.9], color="#9c640c", lw=0.6)
        S = G["slot"]
        dim(ax, (S["y"][0], S["z"][1]), (S["y"][1], S["z"][1]), -4.2, f"slot {S['y'][1]-S['y'][0]:.2f}")
        dim(ax, (S["y"][1], S["z"][0]), (S["y"][1], S["z"][1]), -73.6, f"{S['z'][1]-S['z'][0]:.1f}", horiz=False)
        dim(ax, (-86.55, -11.3), (S["y"][0], -11.3), -11.6, f"{S['y'][0]+86.55:.2f} from USB-C opening")
        ax.annotate("knob slides this way\nto press button 0", (-77.4, -9.0), (-71.5, -12.4), fontsize=7, ha="center",
                    arrowprops=dict(arrowstyle="->", lw=0.6))
    ax.set_xlim(-108, -70); ax.set_ylim(-13.5, 4.8); ax.set_aspect("equal")
    ax.set_title(f"Bottom wall seen from below, {lab}  (SPS30 to the right, seam at the top)", fontsize=8.5)
    ax.tick_params(labelsize=6)
fig.text(0.01, 0.005, f"Slashes next to the slot and rails are cut back to keep {G['slash_clear']} mm of wall; slash vent area {bi.usb_slash_section().area():.0f} mm².", fontsize=7.5)
fig.tight_layout(rect=(0, 0.02, 1, 1)); figs.append(fig)

# 2: section at button height, from the back
fig, ax = plt.subplots(figsize=(8.3, 5.6), dpi=120)
z = -7.0
tf = lambda p: (p[1], -p[0])
polys(ax, cov.slice(z), WALLC, tf=tf)
polys(ax, sl.slice(z), SLC, ec="#9c640c", tf=tf)
v = bi.MODULES["MCU"]
ax.add_patch(Rectangle((v["y0"], -v["x1"]), v["y1"] - v["y0"], v["x1"] - v["x0"], fc=BC, ec="#6c3483", lw=0.6, alpha=0.6))
ax.add_patch(Rectangle((-82.95, -61.3), 2.6, 5.0, fc="#ddd", ec="k", lw=0.5)); ax.add_patch(Rectangle((-80.35, -59.8), 1.6, 2.0, fc=ACT))
ax.add_patch(Rectangle((-73.0, -62.75), 4.0, 40, fc="none", ec="#7f8c8d", ls="--", lw=0.7)); ax.text(-71.0, -54, "SPS30", rotation=90, fontsize=7, color="#7f8c8d", ha="center")
ax.text(-88, -53.2, "S2 Mini (corner)", fontsize=8, color="#6c3483"); ax.text(-82.3, -55.4, "button 0", fontsize=6.5, ha="center")
dim(ax, (-78.75, -58.4), (-78.6, -58.4), -56.6, "0.15", fs=6.5)
dim(ax, (-78.05, -64.8), (-77.6, -64.8), -67.6, "0.45 press", fs=6.5)
dim(ax, (-75.6, -64.8), (-74.8, -64.8), -66.9, "0.8", fs=6.5)
ax.set_xlim(-92, -68); ax.set_ylim(-68.5, -52); ax.set_aspect("equal")
ax.set_title("Cut at button height (z −7.0), seen from the back: finger 0.15 mm from button 0, knob through the slot", fontsize=8.5)
ax.tick_params(labelsize=6); fig.tight_layout(); figs.append(fig)

# 3: cut across the slider + slider part
fig, axs = plt.subplots(1, 2, figsize=(8.3, 5.2), dpi=120, gridspec_kw=dict(width_ratios=[1.2, 1]))
ax = axs[0]; y = -76.6
tf = lambda p: (p[0], -p[1])
polys(ax, cov.transform(Tzx).slice(y), WALLC, tf=tf)
polys(ax, sl.transform(Tzx).slice(y), SLC, ec="#9c640c", tf=tf)
ax.add_patch(Rectangle((-7.5, -59.8), 1.0, 2.0, fc="none", ec=ACT, ls="--", lw=0.8)); ax.text(-7.0, -57.3, "button 0\n(beside the cut)", fontsize=6, ha="center")
A, B, P = G["rail_a"], G["rail_b"], G["plate"]
dim(ax, (P["z"][1], -61.55), (A["lip_z"][0], -61.55), -60.0, f"lip A {P['z'][1]-A['lip_z'][0]:.2f}", fs=6)
dim(ax, (B["lip_z"][1], -61.55), (P["z"][0], -61.55), -60.0, f"lip B {B['lip_z'][1]-P['z'][0]:.2f}", fs=6)
ax.text(-3.0, -60.2, "rail A", fontsize=6, ha="left"); ax.text(-10.9, -60.2, "rail B", fontsize=6, ha="right")
ax.text(-6.8, -55.9, "both lips have 45° lead-ins", fontsize=6, ha="center")
ax.text(-6.8, -66.6, "the plate's two edges are snap tongues", fontsize=6, ha="center", color="#9c640c")
ax.set_xlim(-12, -1.5); ax.set_ylim(-67, -55.3); ax.set_aspect("equal")
ax.set_title("Cut across the slider (y −76.6)\nwall at the bottom, front face to the left", fontsize=8)
ax.tick_params(labelsize=6)
ax = axs[1]
polys(ax, sl.transform(Tyz).slice(62.0), SLC, ec="#9c640c")                 # plate outline (from inside)
polys(ax, sl.transform(Tyz).slice(59.0), "#e59866", ec="#9c640c")
dim(ax, (P["y"][0], P["z"][1]), (P["y"][1], P["z"][1]), -3.3, f"{P['y'][1]-P['y'][0]:.1f}", fs=6.5)
dim(ax, (P["y"][1], P["z"][0]), (P["y"][1], P["z"][1]), -74.1, f"{P['z'][1]-P['z'][0]:.1f}", horiz=False, fs=6.5)
ax.text(-76.6, -9.35, "tongue B (flexes)", fontsize=6, ha="center"); ax.text(-76.6, -4.95, "tongue A (flexes)", fontsize=6, ha="center"); ax.text(-77.8, -7.0, "finger", fontsize=6, ha="center", va="center")
ax.set_xlim(-80.5, -71.5); ax.set_ylim(-11, -2); ax.set_aspect("equal")
ax.set_title("Slider seen from inside: plate 1.05 thick,\nfinger 4 mm tall, knob 2 × 2 mm, 3.7 long", fontsize=8)
ax.tick_params(labelsize=6); fig.tight_layout(); figs.append(fig)

# 4: assembly, straight push
fig, axs = plt.subplots(1, 3, figsize=(8.3, 3.2), dpi=120)
for ax, dx, lab in zip(axs, (-3.0, -0.9, 0.0), ("1  knob lined up with the slot,\n finger toward the board", "2  press straight in: both tongues\n bend 0.35 mm on the lead-ins", "3  click: tongues under both lips,\n knob out through the slot")):
    polys(ax, cov.transform(Tzx).slice(-76.6), WALLC, tf=lambda p: (p[0], -p[1]))
    polys(ax, sl.translate([dx, 0, 0]).transform(Tzx).slice(-76.6), SLC, ec="#9c640c", tf=lambda p: (p[0], -p[1]))
    if dx < 0:
        ax.annotate("", (-6.8, -62.0 - dx), (-6.8, -58.6 - dx * 0.2), arrowprops=dict(arrowstyle="->", lw=1.0, color="#9c640c"))
    ax.set_xlim(-12, -1.5); ax.set_ylim(-67, -55.5); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
    ax.set_title(lab, fontsize=7.5)
fig.suptitle("Fitting the slider from inside the open front cover, before the S2 Mini and the SPS30", fontsize=8.5, y=0.99)
fig.tight_layout(rect=(0, 0, 1, 0.95)); figs.append(fig)

with PdfPages(DOCS / "button-slider.pdf") as pdf:
    for f in figs:
        pdf.savefig(f)
figs[1].savefig(DOCS / "button-slider.png")
print(f"wrote {DOCS / 'button-slider.pdf'} and button-slider.png")
