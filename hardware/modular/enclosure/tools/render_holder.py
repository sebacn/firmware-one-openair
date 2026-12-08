#!/usr/bin/env python3
"""Drawing sheet for the wall holder and Part B's new M4 holes.

Run from the repository root after build_holder.py:

    python3 hardware/modular/enclosure/tools/render_holder.py

Writes hardware/modular/enclosure/docs/v2-holder.png.
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon, Rectangle

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_holder as H  # noqa: E402
import build_part_a as b  # noqa: E402
import build_v2 as v  # noqa: E402
from render_views import COL, draw  # noqa: E402

COL.update({"Part C": (0.80, 0.72, 0.55), "Holder": (0.90, 0.55, 0.15), "Wall": (0.75, 0.75, 0.70)})
HC = "#e08a26"


def dim(ax, p, q, text, off=(0, 0), color="k", fs=9):
    ax.annotate("", p, q, arrowprops=dict(arrowstyle="<->", lw=0.8, color=color))
    ax.text((p[0] + q[0]) / 2 + off[0], (p[1] + q[1]) / 2 + off[1], text, ha="center", va="center",
            fontsize=fs, color=color)


def main():
    Bt = H.load_b()
    Bh = H.drill_b(Bt, [(-H.HOLE_Y, H.HOLE_Z), (H.HOLE_Y, H.HOLE_Z)])
    parts, info = H.build_holder(Bt)
    holder = np.vstack(parts)
    inner, outer = H.wall_surfaces(Bt)
    pa, feats = v.build_part_a_v2()
    part_a = np.vstack([pa] + feats)
    lift = -b.rot_x180(part_a)[..., 2].min()
    shell, bosses = v.build_part_c_v2()
    part_c = np.vstack([v.fix_winding(shell)] + [v.fix_winding(x) for x in bosses])
    xw, zb = info["x_wall"], info["zb"]
    wall = H.cube(xw, xw + 3, -70, 70, -110, 80)
    O = lambda t: v.oriented(t, lift)  # noqa: E731
    up = lambda z: -z + lift           # noqa: E731  installed height of a file z
    objs = [("Part A", O(part_a)), ("Part B", O(Bh)), ("Part C", O(part_c)), ("Holder", O(holder))]

    fig = plt.figure(figsize=(21, 13), dpi=100)
    ax = fig.add_subplot(2, 3, 1)
    draw(ax, objs + [("Wall", O(wall))], 22, -55, "Installed on the wall", alpha={"Wall": 0.25})

    ax = fig.add_subplot(2, 3, 2)
    draw(ax, objs + [("Wall", O(wall))], 0, -90, "Side view", alpha={"Wall": 0.4})
    y = up(zb + H.FLANGE_H) - 6
    dim(ax, (info["face"], y), (xw, y), "100 mm, Part B to wall", (0, -4))

    # Part B, +x face, installed orientation
    ax = fig.add_subplot(2, 3, 3)
    draw(ax, [("Part B", O(Bh)), ("Part C", O(part_c))], 0, 0, "Part B (changed): 2 new M4 holes, +x side")
    ax.set_ylim(up(30), up(-8)); ax.set_xlim(-48, 48)
    for s in (-1, 1):
        ax.add_patch(Circle((s * H.HOLE_Y, up(H.HOLE_Z)), H.M4_R, fc="none", ec="red", lw=1.4))
    dim(ax, (-H.HOLE_Y, up(H.HOLE_Z) - 4.5), (H.HOLE_Y, up(H.HOLE_Z) - 4.5), "24", (0, -1.4), "red")
    dim(ax, (H.HOLE_Y + 9, up(H.B_BOTTOM)), (H.HOLE_Y + 9, up(H.HOLE_Z)), "4.5", (2.5, 0), "red")
    ax.plot([H.HOLE_Y, H.HOLE_Y + 10], [up(H.HOLE_Z)] * 2, "r:", lw=0.8)
    ax.text(0, up(H.B_BOTTOM) - 5.5, "2× Ø4.3 through, on the side opposite the existing hole",
            color="red", fontsize=9, ha="center", va="top")
    ax.text(46, up(-6), "Part C", ha="right", fontsize=9)

    # Section through the holder at y = 0 (file x horizontal, installed height vertical, 0 = Part B bottom)
    ax = fig.add_subplot(2, 3, (4, 5))
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Holder (new), section at the middle; mm, 0 = bottom of Part B", fontsize=11)
    h = lambda z: H.B_BOTTOM - z  # noqa: E731
    zs = np.linspace(H.OUTER_TOP, H.B_BOTTOM - 0.05, 30)
    xo = outer(np.c_[np.zeros_like(zs), zs]); xi = inner(np.c_[np.zeros_like(zs), zs])
    zi = zs[zs >= H.INNER_TOP]; xii = inner(np.c_[np.zeros_like(zi), zi])
    # Part B wall (grey) for reference
    ax.add_patch(Polygon(np.r_[np.c_[xi, h(zs)], np.c_[xo, h(zs)][::-1]], fc="#cccccc", ec="#888"))
    ax.text(xi.mean() - 0.2, h(H.OUTER_TOP) + 1.5, "Part B", ha="center", fontsize=8, color="#555")
    out_leg = np.r_[np.c_[xo + H.CLR, h(zs)], np.c_[xo + H.CLR + H.LEG_T, h(zs)][::-1]]
    in_leg = np.r_[np.c_[xii - H.CLR - H.LEG_T, h(zi)], np.c_[xii - H.CLR, h(zi)][::-1]]
    for P in (out_leg, in_leg):
        ax.add_patch(Polygon(P, fc=HC, ec="k", lw=0.8))
    x0 = info["x_in"]
    ax.add_patch(Rectangle((x0, h(zb + H.BASE_T)), xw - x0, H.BASE_T, fc=HC, ec="k", lw=0.8))
    ax.add_patch(Rectangle((xw - H.FLANGE_T, h(zb + H.FLANGE_H)), H.FLANGE_T, H.FLANGE_H, fc=HC, ec="k", lw=0.8))
    g = np.array([[xw - H.FLANGE_T, zb + H.BASE_T], [xw - H.FLANGE_T - H.GUSSET, zb + H.BASE_T],
                  [xw - H.FLANGE_T, zb + H.BASE_T + H.GUSSET]])
    zr = zb + H.BASE_T
    ys, zs_, zt = H.rib_section(zr, 0.0)
    depth = zs_.max() - zr
    xr = np.r_[x0 + H.RIB_END_R * (1 - np.cos(np.linspace(0, np.pi / 2, 20)))]
    dr = depth * np.sqrt(np.clip(1 - (1 - (xr - x0) / H.RIB_END_R) ** 2, 0, 1))
    prof = np.r_[np.c_[xr, h(zr + dr)], [[xw - H.FLANGE_T, h(zr + depth)], [xw - H.FLANGE_T, h(zr)], [x0, h(zr)]]]
    ax.add_patch(Polygon(prof, fc="#f3c48c", ec="k", lw=0.8))
    ax.add_patch(Polygon(np.c_[g[:, 0], h(g[:, 1])], fc="#f3c48c", ec="k", lw=0.8))
    ax.text((x0 + xw) / 2 + 2, h(zr + depth / 2), f"rib under the arm: V section {2 * H.RIB_HALF_W:.1f} wide, {depth:.0f} deep, R3 bottom edge",
            fontsize=8, ha="center", va="center")
    # screw axes
    ax.plot([x0 - 3, xo.max() + H.CLR + H.LEG_T + 6], [h(H.HOLE_Z)] * 2, "r--", lw=0.9)
    ax.text(xo.max() + 9, h(H.HOLE_Z), "M4 × 16-20 + nut inside", color="red", fontsize=9, va="center")
    ax.plot([xw - H.FLANGE_T - 4, xw + 6], [h(zb + H.M5_DOWN)] * 2, "b--", lw=0.9)
    ax.text(xw + 7, h(zb + H.M5_DOWN), "M5 to wall", color="blue", fontsize=9, va="center")
    ax.plot([xw + 1, xw + 1], [h(zb + H.FLANGE_H) - 4, h(H.OUTER_TOP) + 12], color="#777", lw=3)
    ax.text(xw + 2.5, h(H.OUTER_TOP) + 10, "wall", fontsize=9, color="#555")
    # dimensions
    dim(ax, (info["face"], h(H.OUTER_TOP) + 5), (xw, h(H.OUTER_TOP) + 5), "100", (0, 1.6))
    dim(ax, (x0 - 4, h(zb)), (x0 - 4, h(zb + H.BASE_T)), "5", (-2.2, 0))
    dim(ax, (x0 + H.RIB_END_R + 3, h(zr)), (x0 + H.RIB_END_R + 3, h(zr + depth)), f"{depth:.0f}", (3, 0))
    ax.text(x0 + 1, h(zr + depth) - 1, "R15", fontsize=8, va="top")
    dim(ax, (x0 - 9, 0), (x0 - 9, h(H.OUTER_TOP)), "9", (-2.2, 0))
    dim(ax, (x0 - 4, 0), (x0 - 4, h(H.HOLE_Z)), "4.5", (-2.8, 0), "red")
    dim(ax, (xw + 14, h(zb)), (xw + 14, h(zb + H.FLANGE_H)), "40", (3, 0))
    dim(ax, (xw - H.FLANGE_T - 2, h(zb)), (xw - H.FLANGE_T - 2, h(zb + H.M5_DOWN)), "27", (-3, 0), "blue")
    dim(ax, (xw - H.FLANGE_T - H.GUSSET, h(zb + H.BASE_T) - 2.5), (xw - H.FLANGE_T, h(zb + H.BASE_T) - 2.5),
        "12", (0, -1.8))
    ax.text(x0 + 2, h(zb + H.BASE_T + H.RIB_D) - 2.5, "U: legs 4, gap 0.3 each side,\nfollows Part B's wall", fontsize=8, va="top")
    ax.set_xlim(x0 - 16, xw + 34); ax.set_ylim(h(zb + H.FLANGE_H) - 10, h(H.OUTER_TOP) + 16)

    # Seen from the wall: flange and U legs
    ax = fig.add_subplot(2, 3, 6)
    ax.set_aspect("equal"); ax.axis("off"); ax.set_title("Holder seen from the wall side", fontsize=11)
    W = H.HALF_W
    fo = H.flange_outline()
    ax.add_patch(Polygon(np.c_[fo[:, 0], h(fo[:, 1])], fc=HC, ec="k"))
    ax.text(H.FLANGE_HALF_W - 4, h(zb + H.FLANGE_H) + 4, "R6", fontsize=8, ha="right")
    ax.add_patch(Rectangle((-W, h(zb + H.BASE_T)), 2 * W, zb + H.BASE_T - H.OUTER_TOP, fc="#f3c48c", ec="k", ls="--"))
    ry, rz, _ = H.rib_section(zb + H.BASE_T, 0.0)
    ax.add_patch(Polygon(np.c_[ry, h(rz)], fc="none", ec="k", ls=":"))
    ax.text(0, h(rz.max()) - 1.5, "rib (behind)", fontsize=8, ha="center", va="top")
    for s in (-1, 1):
        ax.add_patch(Circle((s * H.M5_Y, h(zb + H.M5_DOWN)), H.M5_R, fc="white", ec="b"))
        ax.add_patch(Circle((s * H.HOLE_Y, h(H.HOLE_Z)), H.M4_R, fc="none", ec="r", ls="--"))
    dim(ax, (-W, h(zb + H.FLANGE_H) - 4), (W, h(zb + H.FLANGE_H) - 4), "44", (0, -2))
    dim(ax, (-H.M5_Y, h(zb + H.M5_DOWN) + 5), (H.M5_Y, h(zb + H.M5_DOWN) + 5), "28, 2× Ø5.5", (0, 2), "blue")
    dim(ax, (-H.HOLE_Y, h(H.OUTER_TOP) + 3), (H.HOLE_Y, h(H.OUTER_TOP) + 3), "24, 2× Ø4.3 (behind)", (0, 2), "red")
    ax.text(0, h(zb + H.BASE_T) + 1.5, "U channel and arm (behind)", fontsize=8, ha="center")
    ax.set_xlim(-34, 34); ax.set_ylim(h(zb + H.FLANGE_H) - 12, h(H.OUTER_TOP) + 12)

    fig.suptitle("v2 wall holder: Part B gets 2× M4 holes, new holder with U channel, 100 mm arm, wall flange with 2× M5",
                 fontsize=14)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    out = b.ENC / "docs" / "v2-holder.png"
    fig.savefig(out, facecolor="white")
    print("wrote", out)


if __name__ == "__main__":
    main()
