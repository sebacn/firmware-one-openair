#!/usr/bin/env python3
"""Render PNG views of the v2 enclosure into hardware/modular/enclosure/docs/.

Run from the repository root after build_v2.py:

    python3 hardware/modular/enclosure/tools/render_v2.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_part_a as b  # noqa: E402
import build_v2 as v  # noqa: E402
from render_views import COL, draw  # noqa: E402

DOCS = b.ENC / "docs"
COL.update({"Part C": (0.80, 0.72, 0.55)})


def scene(with_c):
    plate, feats = v.build_part_a_v2()
    part_a = np.vstack([plate] + feats)
    lift = -b.rot_x180(part_a)[..., 2].min()
    objs = [("Part A", v.oriented(part_a, lift)),
            ("Part B", v.oriented(b.load_stl(b.BASE / "AirGradient Outdoor DIY Bottom Part B.stl"), lift))]
    if with_c:
        shell, bosses = v.build_part_c_v2()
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
    fig.suptitle("Modular enclosure v2: LOLIN32 standing, sensors flat, egg-topped Part C", fontsize=13)
    fig.tight_layout(rect=(0, 0.05, 1, 0.95))
    fig.savefig(DOCS / "v2-assembly.png", facecolor="white"); plt.close(fig)

    fig = plt.figure(figsize=(15, 7), dpi=110)
    draw(fig.add_subplot(1, 2, 1), [objs[0]], 35, -60, "Part A v2, inside face")
    draw(fig.add_subplot(1, 2, 2), [("Part A", plate)], 35, -60, "Outer face (bottom): vents and M8 hole")
    fig.tight_layout(); fig.savefig(DOCS / "v2-part-a.png", facecolor="white"); plt.close(fig)

    shell, bosses = v.build_part_c_v2()
    pc = np.vstack([v.fix_winding(shell)] + [v.fix_winding(x) for x in bosses])
    pc_print = pc.copy(); pc_print[..., 2] = pc_print[..., 2].max() - pc_print[..., 2]; pc_print[..., 1] *= -1
    up = v.oriented(pc, lift)
    fig = plt.figure(figsize=(15, 7), dpi=110)
    draw(fig.add_subplot(1, 2, 1), [("Part C", up)], 15, -60, "Part C v2, as mounted")
    draw(fig.add_subplot(1, 2, 2), [("Part C", pc_print)], 55, -60, "Inside, from the opening (print orientation)")
    fig.tight_layout(); fig.savefig(DOCS / "v2-part-c.png", facecolor="white"); plt.close(fig)


if __name__ == "__main__":
    main()
