#!/usr/bin/env python3
"""Render PNG views of the modular enclosure into hardware/modular/outdoor/enclosure/docs/.

Run from the repository root after build_enclosure.py:

    python3 hardware/modular/outdoor/enclosure/tools/render_views.py

Writes assembly.png, part-a.png and part-c.png. Views are in the hanging
orientation (plate at the bottom), the same as the STLs. draw() and COL are
also used by render_holder.py.
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import Rectangle

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_enclosure as v  # noqa: E402
import meshlib as b  # noqa: E402

DOCS = b.DOCS
COL = {"Part A": (0.62, 0.66, 0.72), "Part B": (0.80, 0.80, 0.80), "Part C": (0.80, 0.72, 0.55),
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




def scene(with_c):
    plate, feats = v.build_part_a()
    part_a = np.vstack([plate] + feats)
    lift = -b.rot_x180(part_a)[..., 2].min()
    objs = [("Part A", v.oriented(part_a, lift)),
            ("Part B", v.oriented(__import__("build_holder").part_b(b.load_stl(b.BASE / "AirGradient Outdoor DIY Bottom Part B.stl")), lift))]
    if with_c:
        shell, bosses = v.build_part_c()
        objs.append(("Part C", v.oriented(np.vstack([v.fix_winding(shell)] + [v.fix_winding(x) for x in bosses]), lift)))
    for name, t in v.module_outlines():
        objs.append((name, v.oriented(t, lift)))
    return objs, plate, part_a, lift


def main():
    DOCS.mkdir(parents=True, exist_ok=True)
    objs, plate, part_a, lift = scene(with_c=True)
    keys = ["SPS30", "SHT45", "SGP41", "SCD41", "MCU", "M8", "Part A", "Part B", "Part C"]
    legend = [Rectangle((0, 0), 1, 1, fc=COL[k]) for k in keys]
    names = ["SPS30", "SHT45", "SGP41", "SCD41", "LOLIN32", "M8", "Part A", "Part B", "Part C"]

    fig = plt.figure(figsize=(16, 8), dpi=110)
    draw(fig.add_subplot(1, 3, 1), [o for o in objs if o[0] != "Part C"], 30, -60, "Modules on Part A (Part B see-through)", alpha={"Part B": 0.35})
    draw(fig.add_subplot(1, 3, 2), [o for o in objs if o[0] != "Part C"], 90, -90, "From above")
    draw(fig.add_subplot(1, 3, 3), objs, 15, -60, "Closed (Parts B and C see-through)", alpha={"Part C": 0.16, "Part B": 0.3})
    fig.legend(legend, names, loc="lower center", ncol=9, fontsize=9, frameon=False)
    fig.suptitle("Modular enclosure: LOLIN32 standing, sensors flat, egg-topped Part C", fontsize=13)
    fig.tight_layout(rect=(0, 0.05, 1, 0.95))
    fig.savefig(DOCS / "assembly.png", facecolor="white"); plt.close(fig)

    fig = plt.figure(figsize=(15, 7), dpi=110)
    draw(fig.add_subplot(1, 2, 1), [objs[0]], 35, -60, "Part A, inside face")
    draw(fig.add_subplot(1, 2, 2), [("Part A", plate)], 35, -60, "Outer face (bottom): vents and M8 hole")
    fig.tight_layout(); fig.savefig(DOCS / "part-a.png", facecolor="white"); plt.close(fig)

    shell, bosses = v.build_part_c()
    pc = np.vstack([v.fix_winding(shell)] + [v.fix_winding(x) for x in bosses])
    pc_print = pc.copy(); pc_print[..., 2] = pc_print[..., 2].max() - pc_print[..., 2]; pc_print[..., 1] *= -1
    up = v.oriented(pc, lift)
    fig = plt.figure(figsize=(15, 7), dpi=110)
    draw(fig.add_subplot(1, 2, 1), [("Part C", up)], 15, -60, "Part C, as mounted")
    draw(fig.add_subplot(1, 2, 2), [("Part C", pc_print)], 55, -60, "Inside, from the opening (print orientation)")
    fig.tight_layout(); fig.savefig(DOCS / "part-c.png", facecolor="white"); plt.close(fig)


if __name__ == "__main__":
    main()
