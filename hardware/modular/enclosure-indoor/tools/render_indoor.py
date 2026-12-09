#!/usr/bin/env python3
"""Render PNG views of the modular indoor enclosure into ../docs/.

Run from the repository root (it rebuilds the parts):

    python3 hardware/modular/enclosure-indoor/tools/render_indoor.py

Writes docs/assembly.png (3D views) and docs/layout.png (plan of the carrier
plate with the modules). Views are as the monitor hangs on the wall.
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
COL = {"Front cover": (0.85, 0.82, 0.77), "Back case": (0.79, 0.78, 0.74), "Cable box": (0.73, 0.71, 0.67),
       "Carrier plate": (0.60, 0.64, 0.68), "SPS30": (0.18, 0.62, 0.60), "SHT45": (0.20, 0.45, 0.85),
       "SGP41": (0.55, 0.35, 0.80), "SCD41": (0.20, 0.65, 0.30), "MCU": (0.85, 0.35, 0.25), "OLED": (0.25, 0.25, 0.27)}
NAMES = {"MCU": "LOLIN32", "OLED": "OLED (optional)"}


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
    case = [("Front cover", hang(r["cover"])), ("Back case", hang(r["back"])), ("Cable box", hang(r["cable"]))]
    inner = [("Carrier plate", hang(r["plate"]))] + [(n, hang(t)) for n, t in r["mods"]]
    keys = ["SPS30", "SHT45", "SGP41", "SCD41", "MCU", "OLED", "Carrier plate", "Front cover", "Back case"]
    legend = [Rectangle((0, 0), 1, 1, fc=COL[k]) for k in keys]

    fig = plt.figure(figsize=(18, 11), dpi=100)
    draw(fig.add_subplot(2, 3, 1), case, 18, -62, "Closed, front")
    draw(fig.add_subplot(2, 3, 2), case, -80, -100, "From below: USB opening in the bottom seam vents")
    draw(fig.add_subplot(2, 3, 3), [("Front cover", hang(r["cover"]))] + inner, 0, -90,
         "Front, cover see-through", alpha={"Front cover": 0.22})
    draw(fig.add_subplot(2, 3, 4), [("Front cover", hang(r["cover"]))] + inner, 22, 118,
         "Back case removed: modules on the carrier plate")
    ex = {"Front cover": (0, -45, 0), "OLED": (0, -25, 0), "Carrier plate": (0, -8, 0),
          "Back case": (0, 40, 0), "Cable box": (0, 40, 0)}
    draw(fig.add_subplot(2, 3, (5, 6)), case + inner, 12, -28, "Exploded", offset=ex)
    fig.legend(legend, [NAMES.get(k, k) for k in keys], loc="lower center", ncol=9, fontsize=9, frameon=False)
    fig.suptitle("Modular indoor monitor: AirGradient DIY PRO enclosure with a carrier plate", fontsize=14)
    fig.tight_layout(rect=(0, 0.04, 1, 0.95))
    fig.savefig(DOCS / "assembly.png", facecolor="white"); plt.close(fig)

    # Plan, looking at the back of the carrier plate (back case off). In this view right = +y, up = -x.
    fig, ax = plt.subplots(figsize=(13, 13), dpi=100)
    draw(ax, [("Front cover", hang(r["cover"]))] + inner, 0, 89.999, "")
    ax.axis("on"); ax.grid(True, lw=0.3); ax.set_xlabel("mm"); ax.set_ylabel("mm")
    for name, v in bi.MODULES.items():
        cx, cz = (v["y0"] + v["y1"]) / 2, -(v["x0"] + v["x1"]) / 2
        w, h = v["y1"] - v["y0"], v["x1"] - v["x0"]
        ax.text(cx, cz, f"{NAMES.get(name, name)}\n{w:.1f} × {h:.1f}", ha="center", va="center", fontsize=10,
                color="white", weight="bold")
    p = bi.WINDOW_POCKET
    ax.add_patch(Rectangle((p["y0"], -p["x1"]), p["y1"] - p["y0"], p["x1"] - p["x0"], fc="none", ec="k", ls="--"))
    ax.text((p["y0"] + p["y1"]) / 2, -p["x1"] - 1.5, "front window (OLED, optional,\nbetween plate and front)",
            ha="center", va="top", fontsize=8)
    u = bi.USB_CUT
    ax.add_patch(Rectangle((u["y0"], -64.5), u["y1"] - u["y0"], 2.0, fc="red", ec="red"))
    ax.text((u["y0"] + u["y1"]) / 2, -66.5, "new USB opening", ha="center", va="top", color="red", fontsize=9)
    ax.text(-80, -66.5, "bottom wall: seam vents", fontsize=9, va="top")
    ax.text(-130, 66.5, "top wall: seam vents", fontsize=9)
    ax.add_patch(FancyArrow(-135, 40, 0, 14, width=1.2, head_width=4, color="k"))
    ax.text(-131, 47, "UP", fontsize=11, weight="bold")
    for sx, sy in bi.STANDOFFS:
        ax.plot(sy, -sx, "o", ms=6, mfc="none", mec="k")
    ax.set_title("Back of the carrier plate (back case removed), as it hangs; the view is mirrored "
                 "left-right against the front", fontsize=11)
    fig.tight_layout(); fig.savefig(DOCS / "layout.png", facecolor="white"); plt.close(fig)
    print("wrote", DOCS / "assembly.png", DOCS / "layout.png")


if __name__ == "__main__":
    main()
