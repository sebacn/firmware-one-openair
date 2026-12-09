#!/usr/bin/env python3
"""Export the modular indoor enclosure for the 3D viewer.

Run from the repository root after build_indoor.py (it rebuilds the parts):

    python3 hardware/modular/enclosure-indoor/tools/export_viewer.py

Writes hardware/modular/enclosure-indoor/viewer/assembly.json for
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
COLORS = {"front": "#d8d2c4", "back": "#c9c6bd", "cable": "#b9b5aa", "plate": "#9aa3ad", "sps30": "#2e9e99",
          "sht45": "#3373d9", "sgp41": "#8c59cc", "scd41": "#33a64d", "mcu": "#d9593f", "oled": "#3f4247"}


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
    keys = {"SPS30": ("sps30", "SPS30 particle sensor, inlet/outlet toward the bottom vents"),
            "SHT45": ("sht45", "SHT45 temperature / humidity"), "SGP41": ("sgp41", "SGP41 VOC / NOx"),
            "SCD41": ("scd41", "SCD41 CO2"), "MCU": ("mcu", "LOLIN32, USB at the bottom (outline)"),
            "OLED": ("oled", "Optional 1.3\" OLED behind the front window (outline)")}
    items = [("front", "Front cover (AirGradient DIY PRO, with USB opening)", "front", r["cover"]),
             ("plate", "Carrier plate (new)", "plate", r["plate"]),
             ("back", "Back case (AirGradient DIY PRO, unchanged)", "back", r["back"]),
             ("cable", "Cable box (AirGradient DIY PRO, unchanged)", "back", r["cable"])]
    for name, t in r["mods"]:
        k, label = keys[name]
        items.append((k, label, "oled" if k == "oled" else "mods", t))
    allv = np.concatenate([to_three(t).reshape(-1, 3) for *_, t in items])
    centre = (allv.min(0) + allv.max(0)) / 2
    parts = []
    for key, label, group, t in items:
        p = pack(to_three(t), centre)
        p.update(key=key, label=label, group=group, color=COLORS[key], opacity=1.0, metal=0.0)
        parts.append(p)
        print(f"{key:7s} {p['tris']:7d} tris")
    lo, hi = allv.min(0) - centre, allv.max(0) - centre
    meta = dict(bbox=[lo.round(1).tolist(), hi.round(1).tolist()], size=[round(float(x), 1) for x in hi - lo])
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "assembly.json").write_text(json.dumps(dict(meta=meta, parts=parts), separators=(",", ":")))
    print(f"wrote {OUT / 'assembly.json'} ({(OUT / 'assembly.json').stat().st_size / 1e6:.2f} MB), size {meta['size']}")


if __name__ == "__main__":
    main()
