#!/usr/bin/env python3
"""Render PNG views of the modular indoor enclosure into ../docs/.

Run from the repository root (it rebuilds the parts):

    python3 hardware/modular/indoor/enclosure/tools/render_indoor.py

Writes docs/layout.png (plan of the modules on the front cover),
docs/back-case.png (back case, outside and section) and docs/vents.png. The
3D sheet docs/assembly.png comes from render_3d.py. Views are as the monitor hangs on the wall.
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import FancyArrow, Rectangle

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_indoor as bi  # noqa: E402

DOCS = bi.ENC / "docs"
COL = {"Front cover": (0.80, 0.78, 0.74), "Back case": (0.72, 0.74, 0.78), "SPS30": (0.18, 0.62, 0.60), "SHT45": (0.20, 0.45, 0.85),
       "SGP41": (0.55, 0.35, 0.80), "SCD41": (0.20, 0.65, 0.30), "MCU": (0.85, 0.35, 0.25), "OLED": (0.25, 0.25, 0.27)}
NAMES = {"MCU": "S2 Mini", "OLED": "OLED (optional)"}


def hang(t):
    """File frame -> drawing frame: x right (= -y), y into the wall (= z), z up (= -x)."""
    t = np.asarray(t, float)
    return np.stack([-t[..., 1], t[..., 2], -t[..., 0]], axis=-1)


def basis(elev, azim):
    e, a = np.radians(elev), np.radians(azim)
    fwd = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])
    up0 = np.array([0, 0, 1.0]) if abs(np.sin(e)) < 0.99 else np.array([-np.cos(a), -np.sin(a), 0.0])
    right = np.cross(up0, fwd); right /= np.linalg.norm(right)
    return right, np.cross(fwd, right), fwd


def draw(ax, objs, elev, azim, title, alpha=None, offset=None):
    right, up, fwd = basis(elev, azim)
    polys, cols, depth = [], [], []
    light = fwd + 0.6 * up + 0.3 * right; light /= np.linalg.norm(light)
    for name, t in objs:
        if offset and name in offset:
            t = t + np.asarray(offset[name])
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        vis = n @ fwd > -1e-6 if not (alpha and name in alpha) else np.ones(len(t), bool)
        t, n = t[vis], n[vis]
        k = 0.35 + 0.65 * np.abs(n @ light)
        c = np.clip(np.array(COL[name])[None] * k[:, None], 0, 1)
        a = np.full((len(t), 1), alpha.get(name, 1.0) if alpha else 1.0)
        polys.append(np.stack([t @ right, t @ up], -1)); cols.append(np.c_[c, a]); depth.append((t @ fwd).mean(1))
    P, Cc, D = np.concatenate(polys), np.concatenate(cols), np.concatenate(depth)
    o = np.argsort(D)
    ax.add_collection(PolyCollection(P[o], facecolors=Cc[o], edgecolors=Cc[o], linewidths=0.1))
    pts = P.reshape(-1, 2)
    lo, hi = pts.min(0), pts.max(0); pad = 0.05 * (hi - lo).max()
    ax.set_xlim(lo[0] - pad, hi[0] + pad); ax.set_ylim(lo[1] - pad, hi[1] + pad)
    ax.set_aspect("equal"); ax.axis("off"); ax.set_title(title, fontsize=11)


def main():
    DOCS.mkdir(parents=True, exist_ok=True)
    r = bi.main()
    inner = [(n, hang(t)) for n, t in r["mods"]]

    # Plan, looking at the inside of the front cover (back case off). In this view right = +y, up = -x.
    fig, ax = plt.subplots(figsize=(13, 13), dpi=100)
    draw(ax, [("Front cover", hang(r["cover"]))] + inner, 0, 89.999, "")
    ax.axis("on"); ax.grid(True, lw=0.3); ax.set_xlabel("mm"); ax.set_ylabel("mm")
    for name, v in bi.MODULES.items():
        cx, cz = (v["y0"] + v["y1"]) / 2, -(v["x0"] + v["x1"]) / 2
        w, h = v["y1"] - v["y0"], v["x1"] - v["x0"]
        sep = "\n"
        if name == "OLED":            # only its top strip shows above the S2 Mini
            cz, sep = -v["x0"] - 4.0, "  "
        if name == "MCU":
            cz = -v["x1"] + 7.0
        ax.text(cx, cz, f"{NAMES.get(name, name)}{sep}{w:.1f} × {h:.1f}", ha="center", va="center", fontsize=10,
                color="white", weight="bold")
    gx0, gx1, gy0, gy1 = bi.oled_glass_box()
    c = bi.OLED_POCKET["clr"]
    p = dict(x0=gx0 - c, x1=gx1 + c, y0=gy0 - c, y1=gy1 + c)
    ax.add_patch(Rectangle((p["y0"], -p["x1"]), p["y1"] - p["y0"], p["x1"] - p["x0"], fc="none", ec="k", ls="--"))
    ax.text((p["y0"] + p["y1"]) / 2, -p["x1"] - 1.5, "OLED glass pocket", ha="center", va="top", fontsize=8)
    fx0, fx1, fy0, fy1 = bi.led_bar_fpc()                # LED strip, on the face under the dust trays
    ax.add_patch(Rectangle((fy0, -fx1), fy1 - fy0, fx1 - fx0, fc="#f0c040", ec="#9a7a10", lw=0.8, zorder=5))
    for ly in bi.led_bar_y():
        ax.add_patch(Rectangle((ly - 1.0, -bi.LED_BAR["x"] - 1.0), 2.0, 2.0, fc="white", ec="#555", lw=0.5, zorder=6))
    ax.text(fy0, -fx1 - 0.8, "LED bar: 11 LEDs, 2.7 mm WS2812B-2020 strip", ha="left", va="top", fontsize=9,
            color="#7a5a00", zorder=7, bbox=dict(fc="white", ec="none", alpha=0.85, pad=1.0))
    u = bi.USB_CUT
    ax.add_patch(Rectangle((u["y0"], -64.8), u["y1"] - u["y0"], 2.0, fc="red", ec="red"))
    ax.text(u["y1"] + 1.0, -65.6, "USB-C opening", ha="left", va="center", color="red", fontsize=9)
    b = bi.WALL_BOARD
    for name, v in bi.WALL_BOARDS.items():
        ax.add_patch(Rectangle((v["y0"], -b["x0"] - b["t"]), v["y1"] - v["y0"], b["t"], fc=COL[name], ec="k", lw=0.6))
        ax.annotate(f"{name}: flat on the bottom wall,\nsensor down, {v['y1'] - v['y0']:.1f} × {b['h']:.1f}",
                    ((v["y0"] + v["y1"]) / 2, -b["x0"] - 1.6), ((v["y0"] + v["y1"]) / 2, -74),
                    ha="center", va="center", fontsize=8.5, color=COL[name], arrowprops=dict(arrowstyle="->", color=COL[name]))
    for s in bi.SIDE_BOARDS:
        n, d = s["name"], s["s"]
        y0, y1 = sorted((s["y0"], s["y0"] + d * s["t"]))
        ax.add_patch(Rectangle((y0, -s["x1"]), s["t"], s["x1"] - s["x0"], fc=COL[n], ec="k", lw=0.6))
        ys = s["y0"] + d * s["t"]
        ax.add_patch(Rectangle((min(ys, ys + d * s["sensor_h"]), -(s["x0"] + s["x1"]) / 2 - s["sensor"] / 2), s["sensor_h"], s["sensor"],
                               fc=COL[n], ec="k", lw=0.6, alpha=0.6))
        ax.annotate(f"{n}: upright against the side wall,\nsensor to the wall, {s['x1'] - s['x0']:.1f} × {s['h']:.1f},\nsloping vent slits",
                    (s["y0"] + d * 0.8, -(s["x0"] + s["x1"]) / 2), (-46 if d > 0 else -108, -4.0), ha="center", va="center", fontsize=8.5,
                    color=COL[n], arrowprops=dict(arrowstyle="->", color=COL[n]))
    ax.text(-55, -66.5, "bottom wall: seam vents", fontsize=9, va="top")
    tr = bi.TRAY
    for y0, y1 in bi.SEAM_SLOTS:
        ax.add_patch(Rectangle((y0 - tr["over"], -(bi.TOP_IN + tr["gap"] + tr["t"])), y1 - y0 + 2 * tr["over"], tr["t"],
                               fc="#EF9F27", ec="#854F0B", lw=0.5))
    ax.text(-55, -(bi.TOP_IN + tr["gap"] + tr["t"]) - 5.6, "dust trays under the top vents", ha="center", va="center",
            fontsize=8.5, color="#854F0B")
    ax.text(-93, -bi.TOP_IN + 3.7, "top wall: seam vents", fontsize=9)
    ax.add_patch(FancyArrow(-79.5, -34, 0, 11, width=1.2, head_width=4, color="k"))
    ax.text(-77.5, -30, "UP", fontsize=11, weight="bold")
    for sx, sy in bi.CASE_SCREWS:
        ax.plot(sy, -sx, "o", ms=9, mfc="none", mec="b")
    for (ox, oy), (nx, ny) in bi.MOVED_SCREWS.items():
        ax.annotate("case screw post\nmoved to the corner", (ny, -nx), (ny + (-3 if ny < -82 else 3), -nx - 14 if nx > 30 else -nx + 13), color="b",
                    fontsize=9, ha="center", va="center", arrowprops=dict(arrowstyle="->", color="b"))
    m = bi.MODULES["MCU"]
    ax.annotate("USB-C plugs in straight from below", (bi.MCU_USB["y"], -m["x1"] - 0.5), (-93, -71.0),
                color="r", fontsize=9, ha="center", arrowprops=dict(arrowstyle="->", color="r"))
    ax.set_ylim(-78, ax.get_ylim()[1])
    ax.set_title("Inside of the front cover (back case removed), as it hangs; seen from behind, so "
                 "mirrored left-right against the front", fontsize=11)
    fig.tight_layout(); fig.savefig(DOCS / "layout.png", facecolor="white"); plt.close(fig)
    # Back case drawing: outside (as you hang it) and a section through the keyhole
    import manifold3d as m3
    from matplotlib.patches import Polygon as Poly
    back = bi.back_case()
    top = bi.OUTER["back_z"] - bi.OUTER["back"]                  # outer face of the back
    FZ = bi.OUTER["front_z"] + bi.OUTER["front"]                  # outer front face
    YL, YW = -148.1 + bi.OUTER["side"], 131.2 - 2 * bi.OUTER["side"]
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(17, 9), dpi=100, gridspec_kw=dict(width_ratios=[1.25, 1]))
    def outline(sec, ax, tf, **kw):
        for poly in sec.to_polygons():
            q = np.asarray(poly)
            ax.add_patch(Poly(tf(q), closed=True, **kw))
    view = lambda q: np.c_[q[:, 1], -q[:, 0]]    # from behind: right = +y, up = -x
    outline(back.slice(top - 0.05), ax, view, fc=COL["Back case"], ec="k", lw=0.8)
    outline(back.slice(bi.SEAM + 0.3), ax, view, fc="none", ec="#555", lw=0.6, ls=":")
    k = bi.KEYHOLE
    bb = back.bounding_box()
    x0, y0, x1, y1 = bb[0], bb[1], bb[3], bb[4]
    ax.annotate("", (y0, -x0 + 4), (y1, -x0 + 4), arrowprops=dict(arrowstyle="<->"))
    ax.text((y0 + y1) / 2, -x0 + 6, f"{y1 - y0:.1f}", ha="center")
    ax.annotate("", (y0 - 4, -x0), (y0 - 4, -x1), arrowprops=dict(arrowstyle="<->"))
    ax.text(y0 - 6, 0, f"{x1 - x0:.1f}", rotation=90, va="center", ha="right")
    ax.annotate("", (k["y"] + 12, -x0), (k["y"] + 12, -k["x"]), arrowprops=dict(arrowstyle="<->", color="r"))
    ax.text(k["y"] + 13, (-x0 - k["x"]) / 2, f"{k['x'] - x0:.1f}", color="r", va="center")
    ax.text(k["y"], -k["x"] - 8, f"keyhole: head Ø{2 * k['head_r']:.0f}, slot {k['slot_w']:.1f} wide,\n"
            f"{k['slot_l']:.1f} up; centred left-right", ha="center", va="top", color="r", fontsize=9)
    for sx, sy in bi.CASE_SCREWS:
        ax.add_patch(plt.Circle((sy, -sx), bi.SCREW_HEAD_R, fc="none", ec="b", lw=0.8))
    ax.text(bi.CASE_SCREWS[1][1] - 12, -bi.CASE_SCREWS[1][0] + 5, "4× M2 countersunk\n(AirGradient's case screws)",
            ha="center", va="bottom", color="b", fontsize=9)
    ax.add_patch(FancyArrow(y0 + 8, -x0 - 40, 0, 14, width=1.2, head_width=4, color="k"))
    ax.text(y0 + 12, -x0 - 34, "UP", weight="bold")
    ax.set_aspect("equal"); ax.set_xlim(y0 - 14, y1 + 6); ax.set_ylim(-x1 - 6, -x0 + 12); ax.axis("off")
    ax.set_title("Back case from behind (wall side): flat back, straight outer edges", fontsize=11)
    # section at y = keyhole y, x across (up = -x to the left)
    T = bi.tris_of(back ^ bi.box(-80, 80, k["y"] - 0.05, k["y"] + 0.05, -10, 10))
    ax2.add_collection(PolyCollection(np.stack([T[..., 0], T[..., 2]], -1), fc=COL["Back case"], ec=COL["Back case"]))
    Tf = bi.tris_of(bi.front_cover() ^ bi.box(-80, 80, k["y"] - 0.05, k["y"] + 0.05, -20, 10))
    ax2.add_collection(PolyCollection(np.stack([Tf[..., 0], Tf[..., 2]], -1), fc=COL["Front cover"], ec=COL["Front cover"]))
    ax2.text(34, -12.0, "front cover", ha="center", fontsize=8)
    ax2.set_xlim(-6, 96); ax2.set_ylim(-16.5, 12.5); ax2.set_aspect("equal"); ax2.grid(True, lw=0.3)
    ax2.axhline(bi.SEAM, color="k", lw=0.6, ls="--"); ax2.text(68, bi.SEAM - 1.6, "seam with the front cover", fontsize=8)
    ax2.axhline(top, color="k", lw=0.6); ax2.text(68, top + 0.4, f"back, z = {top:.1f} (on the wall)", fontsize=8)
    ax2.set_xlabel("mm (left = top of the monitor)"); ax2.set_ylabel("mm")
    ax2.set_title(f"Section through the keyhole: back case {top - bi.SEAM:.1f} mm deep (2 mm rim + 2 mm back), lip {bi.SEAM_LIP['h']} mm;\n"
                  f"whole enclosure {top - FZ:.1f} mm deep, walls 2 mm", fontsize=11)
    fig.tight_layout(); fig.savefig(DOCS / "back-case.png", facecolor="white"); plt.close(fig)
    # Vents: the top and bottom walls, seen from outside, with the seam vents, the new vents and the USB opening
    from matplotlib.patches import FancyBboxPatch
    fig, axs = plt.subplots(2, 1, figsize=(15, 7.5), dpi=100)
    r = bi.VENT_H / 2
    for ax, wall, name in ((axs[0], -1, "Top wall, seen from above"), (axs[1], 1, "Bottom wall, seen from below")):
        sgn = 1 if wall > 0 else -1
        ax.add_patch(Rectangle((YL, FZ), YW, bi.SEAM - FZ, fc=COL["Front cover"], ec="k", lw=0.8))
        ax.add_patch(Rectangle((YL, bi.SEAM), YW, top - bi.SEAM, fc=COL["Back case"], ec="k", lw=0.8))
        for i, (y0, y1) in enumerate(bi.SEAM_SLOTS):
            if (wall, i) in bi.VENT_SKIP:
                continue
            ax.add_patch(FancyBboxPatch((y0 + r, -r), y1 - y0 - 2 * r, 2 * r, boxstyle=f"round,pad=0,rounding_size={r}",
                                        mutation_aspect=1, fc="white", ec="k", lw=0.8))
            if (wall, i) not in bi.VENT_SKIP_LOWER:
                ax.add_patch(FancyBboxPatch((y0 + r, bi.VENT_Z - r), y1 - y0 - 2 * r, 2 * r,
                                            boxstyle=f"round,pad=0,rounding_size={r}", fc="white", ec="r", lw=1.2))
        if wall > 0:                                   # the SGP41 grille (purple)
            from matplotlib.patches import Polygon as _Poly
            for poly in bi.sgp41_grille_section().to_polygons():
                ax.add_patch(_Poly(poly, fc="white", ec="#534AB7", lw=1.0))
            for poly in bi.usb_slash_section().to_polygons():          # slashes round the USB-C opening
                ax.add_patch(_Poly(poly, fc="white", ec="#3B6D11", lw=1.0))
            y0, y1, z0, z1, r = bi.door_slot_rect()                        # button-0 door's knob slot
            ax.add_patch(FancyBboxPatch((y0 + r, z0 + r), y1 - y0 - 2 * r, z1 - z0 - 2 * r, boxstyle=f"round,pad={r}",
                                        fc="white", ec="#b9770e", lw=1.2))
            ax.text((y0 + y1) / 2, z0 - 0.6, "button", color="#b9770e", ha="center", va="top", fontsize=7.5)
            gy, gz = bi.sgp41_grille_centre()
            ax.text(gy, -11.4, "SGP41 grille", color="#534AB7", ha="center", va="top", fontsize=8.5)
        if wall > 0:                                   # the USB-C opening (green)
            u = bi.USB_CUT
            ax.add_patch(FancyBboxPatch((u["y0"] + u["r"], u["z0"] + u["r"]), u["y1"] - u["y0"] - 2 * u["r"], u["z1"] - u["z0"] - 2 * u["r"],
                                        boxstyle=f"round,pad={u['r']}", fc="white", ec="#3B6D11", lw=1.2))
            ax.text((u["y0"] + u["y1"]) / 2, u["z0"] - 0.6, "USB-C", color="#3B6D11", ha="center", va="top", fontsize=8.5)
        if wall > 0:                                   # the SPS30's two chambers: their own slots (blue)
            v, c = bi.MODULES["SPS30"], bi.SPS30_CHAMBER
            for port, s0, s1, z0, z1 in bi.sps30_holes():
                rr = c["r"]
                ax.add_patch(FancyBboxPatch((s0 + rr, z0 + rr), s1 - s0 - 2 * rr, z1 - z0 - 2 * rr, boxstyle=f"round,pad={rr}",
                                            fc="white", ec="#185FA5", lw=1.2))
                ax.text((s0 + s1) / 2, z1 + 0.5, f"SPS30 {port}", color="#185FA5", ha="center", va="bottom", fontsize=8.5)
            s0, s1, z0, z1 = bi.sps30_clip_vent_rect()
            rr = bi.SPS30_CLIP_VENT["r"]
            ax.add_patch(FancyBboxPatch((s0 + rr, z0 + rr), s1 - s0 - 2 * rr, z1 - z0 - 2 * rr, boxstyle=f"round,pad={rr}",
                                        fc="white", ec="#185FA5", lw=1.2))
            ax.text((s0 + s1) / 2, z1 + 0.5, "SPS30 clip vent", color="#185FA5", ha="center", va="bottom", fontsize=8.5)
        if wall < 0:                                   # slot size and row spacing (the bottom wall has no slots left)
            y0, y1 = bi.SEAM_SLOTS[0]
            ax.annotate("", (y0, bi.VENT_Z - 3.2), (y1, bi.VENT_Z - 3.2), arrowprops=dict(arrowstyle="<->", color="r"))
            ax.text((y0 + y1) / 2, bi.VENT_Z - 3.6, f"{y1 - y0:.1f} × {bi.VENT_H:.0f}, R{r:.0f}", color="r", ha="center", va="top", fontsize=9)
            ax.annotate("", (-20, 0), (-20, bi.VENT_Z), arrowprops=dict(arrowstyle="<->", color="r"))
            ax.text(-19, bi.VENT_Z / 2, f"{-bi.VENT_Z:.1f}", color="r", va="center", fontsize=9)
        ax.axhline(bi.SEAM, color="k", lw=0.6, ls="--")
        ax.text(-147, bi.SEAM + 0.4, "seam (straight)", fontsize=8)
        ax.text(-147, -15.1, "front face", fontsize=8)
        ax.text(-147, top - 1.6, "back", fontsize=8)
        ax.set_xlim(-150, -14); ax.set_ylim(-17, top + 1); ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(f"{name}: five 16 mm slots in each row (seam row black, second row red), all in the front cover" if wall < 0 else
                     f"{name}: the SGP41 grille, the USB-C opening with its slashes, the button door's knob slot and the SPS30's three holes", fontsize=11)
    fig.tight_layout(); fig.savefig(DOCS / "vents.png", facecolor="white"); plt.close(fig)
    # Dust tray: section through a top vent pair
    yc = sum(bi.SEAM_SLOTS[0]) / 2
    fig, ax = plt.subplots(figsize=(9, 6), dpi=110)
    for man, col in ((bi.front_cover(), COL["Front cover"]), (back, COL["Back case"])):
        T = bi.tris_of(man ^ bi.box(-80, 80, yc - 0.05, yc + 0.05, -20, 12))
        ax.add_collection(PolyCollection(np.stack([T[..., 2], -T[..., 0]], -1), fc=col, ec=col))
    tr = bi.TRAY
    xt = bi.TOP_IN + tr["gap"]
    for z in (-7.5, -1.0):
        ax.annotate("", (z, -xt + 0.3), (z, -bi.TOP_IN + bi.WALL + 3), arrowprops=dict(arrowstyle="->", color="#BA7517", lw=1.4))
    ym = -(bi.TOP_IN + tr["gap"] / 2 + 0.3)
    ax.plot([4.0, 4.0, 1.0, 1.0], [-xt - 6, ym, ym, -bi.TOP_IN + 0.5], color="#1D9E75", lw=1.4)
    ax.annotate("", (1.0, -bi.TOP_IN + bi.WALL + 2.5), (1.0, -bi.TOP_IN + 0.4), arrowprops=dict(arrowstyle="->", color="#1D9E75", lw=1.4))
    ax.text(-15, -bi.TOP_IN + bi.WALL + 3.6, "dust falling in (amber) lands on the tray", color="#854F0B", fontsize=9)
    ax.text(-15, -xt - 4.2, f"tray {tr['t']} mm, {tr['gap']} mm under the top wall, on the front face;\n"
            "air (green) goes round its ends and over its back edge", color="#0F6E56", fontsize=9, va="top")
    ax.set_xlim(-17, 11); ax.set_ylim(-bi.TOP_IN - 16, -bi.TOP_IN + bi.WALL + 6); ax.set_aspect("equal")
    ax.set_xlabel("mm (left = front face, right = back)"); ax.set_ylabel("mm (up)"); ax.grid(True, lw=0.3)
    ax.set_title("Section through a top vent pair: dust tray under the vents", fontsize=11)
    fig.tight_layout(); fig.savefig(DOCS / "dust-tray.png", facecolor="white"); plt.close(fig)
    # SPS30 chambers: the bottom wall seen from inside (from the SPS30), y across, z up = back
    v, c = bi.MODULES["SPS30"], bi.SPS30_CHAMBER
    fig, ax = plt.subplots(figsize=(12, 5.2), dpi=110)
    ax.add_patch(Rectangle((-80, bi.FACE), 55, bi.SEAM - bi.FACE, fc=COL["Front cover"], ec="k", lw=0.6))
    ax.add_patch(Rectangle((v["y0"], bi.FACE + v["shelf"]), v["y1"] - v["y0"], v["t"], fc="none", ec=COL["SPS30"], lw=1.4, ls="--"))
    ax.text(v["y1"] - 0.5, bi.FACE + v["shelf"] + v["t"] + 0.4,
            f"SPS30 opening face (dashed), right on the wall; lid toward the {bi.SPS30_LID if bi.SPS30_LID == 'back' else 'front face'}", color="#0F6E56",
            ha="right", va="bottom", fontsize=9)
    zl = bi.FACE + v["shelf"]                                  # its lid side
    f = bi.SPS30_FIX_CLIP
    yy = bi.sps30_y
    sp = lambda a, b: (min(yy(a), yy(b)), abs(yy(b) - yy(a)))     # (start, length) on the drawing
    fz0, fz1 = sorted((bi.sps30_z(0), bi.sps30_z(f["depth"])))
    ax.add_patch(Rectangle((sp(*f["d"])[0], fz0), sp(*f["d"])[1], fz1 - fz0, fc="none", ec="#0F6E56", hatch="////", lw=0.6))
    ax.text(yy((f["d"][0] + f["d"][1]) / 2), fz1 + 0.3, "fixation clip", color="#0F6E56", ha="center",
            va="bottom", fontsize=8)
    for name, (pa, pb) in bi.SPS30_PORTS.items():
        qa, qb = bi.SPS30_PORTS_ACROSS[name]
        pz0, pz1 = sorted((bi.sps30_z(qa), bi.sps30_z(qb)))
        ax.add_patch(Rectangle((sp(pa, pb)[0], pz0), pb - pa, pz1 - pz0, fc=COL["SPS30"], alpha=0.45, ec="#0F6E56", lw=0.8))
        _, s0, s1, z0, z1 = next(h for h in bi.sps30_holes() if h[0] == name)
        rr = c["r"]
        ax.add_patch(FancyBboxPatch((s0 + rr, z0 + rr), s1 - s0 - 2 * rr, z1 - z0 - 2 * rr, boxstyle=f"round,pad={rr}",
                                    fc="none", ec="k", lw=1.1))
        ax.text((yy(pa) + yy(pb)) / 2, bi.FACE - 0.6,
                f"{name}{'s (two long slits)' if name == 'inlet' else ' (small opening)'} {pb - pa:.1f} × {qb - qa:.2f}: hole {s1 - s0:.1f} × {z1 - z0:.2f}",
                ha="center", va="top", fontsize=9)
    hs = sorted(bi.sps30_holes(), key=lambda h: h[1])
    gap0, gap1 = hs[0][2], hs[1][1]
    ax.annotate("", (gap0, -9.2), (gap1, -9.2), arrowprops=dict(arrowstyle="<->", lw=0.6))
    ax.text((gap0 + gap1) / 2, -8.8, f"closed wall\n{gap1 - gap0:.1f}", ha="center", va="bottom", fontsize=8.5)
    ax.text(-79, bi.SEAM - 0.4, "SPS30 ports (green, datasheet fig. 7), its face on the wall; the hatched pocket takes its fixation clip;"
            " one hole per port, 1 mm bigger than the port (outline)", fontsize=9, va="top")
    ax.set_xlim(-80, -25); ax.set_ylim(bi.FACE - 2.6, bi.SEAM + 0.4); ax.set_aspect("equal")
    ax.set_xlabel("mm along the bottom wall (seen from inside: left = toward the middle)"); ax.set_ylabel("mm, front face to seam")
    ax.set_title("Bottom wall under the SPS30: one hole per port, the sensor's face on the wall between them", fontsize=11)
    fig.tight_layout(); fig.savefig(DOCS / "sps30-chambers.png", facecolor="white"); plt.close(fig)
    print("wrote", DOCS / "layout.png", DOCS / "back-case.png", DOCS / "vents.png", DOCS / "dust-tray.png", DOCS / "sps30-chambers.png")


if __name__ == "__main__":
    main()
