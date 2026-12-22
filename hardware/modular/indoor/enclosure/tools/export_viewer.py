#!/usr/bin/env python3
"""Export the modular indoor enclosure for the 3D viewer.

Run from the repository root after build_indoor.py (it rebuilds the parts):

    python3 hardware/modular/indoor/enclosure/tools/export_viewer.py

Writes hardware/modular/indoor/enclosure/viewer/assembly.json for
viewer/index.html. Meshes are as the monitor hangs on the wall, in three.js
axes: X = right, Y = up, Z = toward the viewer (out of the front face).
Positions are int16 in 0.01 mm, indices uint32, both base64.
"""
from __future__ import annotations

import base64
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_indoor as bi  # noqa: E402

OUT = bi.ENC / "viewer"
COLORS = {"front": "#d8d2c4", "back": "#b8bec8", "sps30": "#7ab929",
          "sht45": "#3373d9", "sgp41": "#8c59cc", "scd41": "#33a64d", "mcu": "#d9593f", "oled": "#3f4247", "door": "#e0a030", "door2": "#e07a30", "ledbar": "#f0c040", "front_ls": "#d8d2c4", "gy302": "#2f5fc4", "magnets": "#8f959c"}


def to_three(t):
    """File frame -> hanging frame: right = -y, up = -x, toward the viewer = -z."""
    t = np.asarray(t, float)
    return np.stack([-t[..., 1], -t[..., 0], -t[..., 2]], axis=-1)


def pack(t, centre):
    v = np.round((t.reshape(-1, 3) - centre) * 100).astype(np.int32)
    V, idx = np.unique(v, axis=0, return_inverse=True)
    return dict(pos=base64.b64encode(V.astype(np.int16).tobytes()).decode(),
                idx=base64.b64encode(idx.astype(np.uint32).tobytes()).decode(), tris=len(t))


def main():
    r = bi.main()
    keys = {"SPS30": ("sps30", "SPS30 particle sensor (datasheet model), inlet and outlet facing the bottom-wall chambers"),
            "SHT45": ("sht45", "SHT45 temperature / humidity"), "SGP41": ("sgp41", "SGP41 VOC / NOx"),
            "SCD41": ("scd41", "SCD41 CO2"), "MCU": ("mcu", "LOLIN S2 Mini, USB-C down (outline)"),
            "OLED": ("oled", "Optional 1.3\" OLED in the front window (outline)")}
    items = [("front", "Front cover: AirGradient DIY PRO, with module clips and a USB opening", "front", r["cover"]),
             ("front_ls", "Front cover with GY-302: the same cover with the light sensor's standoffs and window", "front", r["cover_ls"]),
             ("back", "Back case: AirGradient DIY PRO, hole closed, top keyhole only", "back", r["back"]),
             ("door", "Button-0 door v1 (separate print): turns on its rod in two clips, knob through the bottom wall", "mods", r["door"]),
             ("door2", "Button-0 door v2: v1 with a 6 x 6 x 2 mm fitting pad on its button side, to sand to fit", "mods", r["door2"]),
             ("ledbar", "LED bar: 11 LEDs of a 2.7 mm WS2812B-2020 strip, LEDs in pockets behind a 0.4 mm skin", "mods", r["ledbar"]),
             ("gy302", "GY-302 light sensor (BH1750), optional: flat under the S2 Mini, sensor behind the window", "mods", r["gy302"]),
             ("magnets", "Two 30 x 10 x 2 mm magnets in pockets in the back case, 0.6 mm from the outside", "back", r["magnets"])]
    for name, t in r["mods"]:
        k, label = keys[name]
        if name == "SPS30":                    # the detailed model, one mesh per colour
            for part, man in bi.sps30_model().items():
                items.append((k, label, "mods", bi.tris_of(man), bi.SPS30_COLORS[part], 0.55 if part == "metal" else 0.0))
            continue
        items.append((k, label, "mods", t))
    items = [it if len(it) == 6 else (*it, COLORS[it[0]], 0.0) for it in items]
    allv = np.concatenate([to_three(it[3]).reshape(-1, 3) for it in items])
    centre = (allv.min(0) + allv.max(0)) / 2
    parts = []
    for key, label, group, t, color, metal in items:
        p = pack(to_three(t), centre)
        p.update(key=key, label=label, group=group, color=color, opacity=1.0, metal=metal)
        parts.append(p)
        print(f"{key:7s} {p['tris']:7d} tris")
    lo, hi = allv.min(0) - centre, allv.max(0) - centre
    meta = dict(bbox=[lo.round(1).tolist(), hi.round(1).tolist()], size=[round(float(x), 1) for x in hi - lo])
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "assembly.json").write_text(json.dumps(dict(meta=meta, parts=parts), separators=(",", ":")))
    print(f"wrote {OUT / 'assembly.json'} ({(OUT / 'assembly.json').stat().st_size / 1e6:.2f} MB), size {meta['size']}")


if __name__ == "__main__":
    main()
