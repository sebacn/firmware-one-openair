#!/usr/bin/env python3
"""Render PNG views of the modular Part A and its assembly.

Run from the repository root after build_part_a.py:

    python3 hardware/modular/enclosure/tools/render_views.py

Writes PNGs to hardware/modular/enclosure/docs/. Views are in the hanging
orientation (plate at the bottom), the same as the STLs.
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import Circle, Rectangle

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_part_a as b  # noqa: E402

DOCS = b.ENC / "docs"
COL = {"Part A": (0.62, 0.66, 0.72), "Part B": (0.80, 0.80, 0.80), "Part C": (0.85, 0.85, 0.85),
       "SPS30": (0.18, 0.62, 0.60), "SHT45": (0.20, 0.45, 0.85), "SGP41": (0.55, 0.35, 0.80),
       "SCD41": (0.20, 0.65, 0.30), "MCU": (0.85, 0.35, 0.25), "M8": (0.25, 0.25, 0.25)}


def basis(elev, azim):
    e, a = np.radians(elev), np.radians(azim)
    fwd = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])
    up0 = np.array([0, 0, 1.0]) if abs(np.sin(e)) < 0.99 else np.array([-np.cos(a), -np.sin(a), 0.0])
    right = np.cross(up0, fwd); right /= np.linalg.norm(right)
    return right, np.cross(fwd, right), fwd


def draw(ax, objs, elev, azim, title, alpha=None):
    right, up, fwd = basis(elev, azim)
    polys, cols, depth = [], [], []
    light = fwd + 0.6 * up + 0.3 * right; light /= np.linalg.norm(light)
    for name, t in objs:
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


def oriented(t, lift):
    t = b.rot_x180(t); t[..., 2] += lift
    return t


def scene(mcu, with_c=False):
    plate, feats = b.build_part_a(mcu)
    part = np.vstack([plate] + feats)
    lift = -b.rot_x180(part)[..., 2].min()
    objs = [("Part A", oriented(part, lift))]
    objs.append(("Part B", oriented(b.load_stl(b.BASE / "AirGradient Outdoor DIY Bottom Part B.stl"), lift)))
    if with_c:
        objs.append(("Part C", oriented(b.load_stl(b.BASE / "AirGradient Outdoor DIY Top Part C.stl"), lift)))
    for name, t in b.module_outlines(mcu):
        objs.append((name, oriented(t, lift)))
    return objs


def plan(ax, mcu):
    """2D layout seen from inside, looking down at the plate (hanging orientation)."""
    flip = lambda y: -y  # rot_x180 mirrors y
    ax.add_patch(Rectangle((-35.5, -35.5), 71.5, 71.0, fc="#eef0f3", ec="#9aa3ad", lw=1, zorder=0))
    ax.add_patch(Rectangle((-b.R_HALF, -b.R_HALF), 2 * b.R_HALF, 2 * b.R_HALF, fill=False, ec="#c3c9d0", ls=":", lw=0.8))
    for px, py in b.POSTS:
        ax.add_patch(Circle((px, flip(py)), 3.85, fc="#9aa3ad", ec="none"))
    for h in b.new_holes():
        ax.fill(h[:, 0], flip(h[:, 1]), fc="white", ec="#555", lw=0.4)
    s = b.SPS30

    def rect(x0, x1, y0, y1, name, label, ls="-"):
        ya, yb = sorted((flip(y0), flip(y1)))
        ax.add_patch(Rectangle((x0, ya), x1 - x0, yb - ya, fill=False, ec=COL[name], lw=1.6, ls=ls))
        if label:
            ax.text((x0 + x1) / 2, (ya + yb) / 2, label, ha="center", va="center", fontsize=7.5, color=COL[name], weight="bold")

    rect(s["x0"], s["x1"], s["y0"], s["y1"], "SPS30", "SPS30 (vertical)\ninlets/outlet down")
    for n, v in b.VERT.items():
        L = {"SHT45": 25.3, "SGP41": 25.4, "SCD41": 13.4}[n]
        rect(v["x"] - L / 2, v["x"] + L / 2, v["y"] - 0.8, v["y"] + 0.8, n, None)
        ax.text(v["x"] + L / 2 + 1.0, flip(v["y"]), n, va="center", fontsize=7.5, color=COL[n], weight="bold")
    L = {"lolin32-s3": 58.0, "s2-mini": 34.3}[mcu]
    m = b.MCU[mcu]
    rect(-L / 2, L / 2, m["y"] - 0.8, m["y"] + 0.8, "MCU", None)
    ax.text(0, flip(m["y"]) + 2.6, {"lolin32-s3": "LOLIN32 / ESP32-S3 (vertical)", "s2-mini": "LOLIN S2 Mini (vertical)"}[mcu],
            ha="center", fontsize=7.5, color=COL["MCU"], weight="bold")
    ax.add_patch(Circle((b.M8["x"], flip(b.M8["y"])), 7.5, fill=False, ec=COL["M8"], ls="--", lw=0.8))
    ax.text(b.M8["x"], flip(b.M8["y"]) - 9.5, "M8 ⌀8.2", ha="center", fontsize=7.5, color=COL["M8"], weight="bold")
    ax.set_xlim(-38, 38); ax.set_ylim(-38, 38); ax.set_aspect("equal")
    ax.set_xticks(range(-35, 36, 5)); ax.set_yticks(range(-35, 36, 5)); ax.tick_params(labelsize=7)
    ax.grid(alpha=0.25)
    ax.set_title("Layout seen from inside (mm)", fontsize=11)


def main():
    DOCS.mkdir(parents=True, exist_ok=True)
    for mcu in b.MCU:
        objs = scene(mcu)
        fig = plt.figure(figsize=(15, 7.6), dpi=110)
        ax1 = fig.add_subplot(1, 2, 1); plan(ax1, mcu)
        ax2 = fig.add_subplot(1, 2, 2); draw(ax2, objs, 30, -60, "Assembly without Part C", alpha={"Part B": 0.35})
        handles = [Rectangle((0, 0), 1, 1, fc=COL[k]) for k in ["SPS30", "SHT45", "SGP41", "SCD41", "MCU", "M8", "Part A", "Part B"]]
        fig.legend(handles, ["SPS30", "SHT45", "SGP41", "SCD41", "MCU", "M8", "Part A", "Part B"], loc="lower center", ncol=8, fontsize=9, frameon=False)
        fig.suptitle(f"Modular Part A — {'LOLIN32 / ESP32-S3' if mcu == 'lolin32-s3' else 'LOLIN S2 Mini'}", fontsize=13)
        fig.tight_layout(rect=(0, 0.04, 1, 0.96))
        fig.savefig(DOCS / f"layout-{mcu}.png", facecolor="white"); plt.close(fig)
    # Part A alone, two angles
    objs = scene("lolin32-s3")
    fig = plt.figure(figsize=(15, 7), dpi=110)
    draw(fig.add_subplot(1, 2, 1), [objs[0]], 35, -60, "Modular Part A, inside face")
    plate, _ = b.build_part_a("lolin32-s3")   # plate only: holders are behind it in this view
    draw(fig.add_subplot(1, 2, 2), [("Part A", plate)], 35, -60, "Outer face (bottom): vents and M8 hole")
    fig.tight_layout(); fig.savefig(DOCS / "part-a-modular.png", facecolor="white"); plt.close(fig)
    # closed assembly, Part C see-through
    objs = scene("lolin32-s3", with_c=True)
    fig = plt.figure(figsize=(8, 8.5), dpi=110)
    draw(fig.add_subplot(1, 1, 1), objs, 20, -60, "Closed assembly (Part C see-through)", alpha={"Part C": 0.18, "Part B": 0.35})
    fig.tight_layout(); fig.savefig(DOCS / "assembly-closed.png", facecolor="white"); plt.close(fig)


if __name__ == "__main__":
    main()
