#!/usr/bin/env python3
"""Export the modular enclosure assembly for the 3D viewer.

Run from the repository root:

    python3 hardware/modular/outdoor/enclosure/tools/export_viewer.py

Writes hardware/modular/outdoor/enclosure/viewer/assembly.json, which
viewer/index.html loads. Meshes are in the hanging orientation (plate at the
bottom, Part C on top) in three.js axes: X = x, Y = up, Z = toward the
viewer. Y = 0 is the plate's outer face. Positions are int16 in 0.01 mm,
indices uint32, both base64.
"""
from __future__ import annotations

import base64
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_enclosure as enc  # noqa: E402
import build_holder as holder  # noqa: E402
import meshlib as b  # noqa: E402

OUT = b.ENC / "viewer"

COLORS = {"holder_slim": "#e08a26", "holder_narrow": "#d07a3a", "holder_split_a": "#e0a050", "holder_split_b": "#5a8fd0", "part_a": "#9aa3ad", "part_a_ribs": "#8e9aa6", "part_b": "#c9c6bd", "part_c": "#c9b48a", "sps30": "#2e9e99",
          "sht45": "#3373d9", "sgp41": "#8c59cc", "scd41": "#33a64d", "mcu": "#d9593f", "m8": "#3f4247",
          "holder": "#e08a26"}


def to_three(t, lift):
    t = b.rot_x180(np.asarray(t, float))
    t[..., 2] += lift
    return np.stack([t[..., 0], t[..., 2], -t[..., 1]], axis=-1)


def pack(t):
    v = np.round(t.reshape(-1, 3) * 100).astype(np.int32)
    uniq, idx = np.unique(v, axis=0, return_inverse=True)
    assert np.abs(uniq).max() < 32767
    idx = idx.reshape(-1).astype(np.uint32)
    return dict(pos=base64.b64encode(uniq.astype(np.int16).tobytes()).decode(),
                idx=base64.b64encode(idx.tobytes()).decode(), n=int(len(uniq)), tris=int(len(idx) // 3))


def main():
    parts = []

    def add(name, key, label, group, tris, lift, opacity=1.0, metal=0.0):
        p = pack(to_three(tris, lift))
        p.update(name=name, key=key, label=label, group=group,
                 color=COLORS[key], opacity=opacity, metal=metal)
        parts.append(p)
        print(f"{name:20s} {p['tris']:7d} tris")

    labels = {"SPS30": ("sps30", "SPS30 particle sensor, inlets/outlet down"),
              "SHT45": ("sht45", "SHT45 temperature / humidity"),
              "SGP41": ("sgp41", "SGP41 VOC / NOx"),
              "SCD41": ("scd41", "SCD41 CO2"),
              "M8": ("m8", "M8 panel connector, 5 V in")}
    plate, feats = enc.build_part_a()
    part_a = np.vstack([plate] + feats)
    lift = -b.rot_x180(part_a)[..., 2].min()
    add("part_a", "part_a", "Part A (LOLIN32 standing, sensors flat)", "a", part_a, lift)
    add("part_a_ribs", "part_a_ribs", "Part A with ribs across the SPS30 holes (6 inlet, 2 outlet, 0.4 x 0.6 mm)", "a",
        np.vstack([part_a] + enc.sps30_ribs()), lift)
    shell, bosses = enc.build_part_c()
    add("part_c", "part_c", "Part C, egg top, 70 mm inside", "c",
        np.vstack([enc.fix_winding(shell)] + [enc.fix_winding(x) for x in bosses]), lift)
    for name, t in enc.module_outlines():
        if name == "MCU":
            add("mcu", "mcu", "LOLIN32 on its USB end, antenna up (outline)", "mods", t, lift)
        else:
            key, label = labels[name]
            add(key, key, label, "mods", t, lift, metal=0.4 if key == "m8" else 0.0)
    Bt = b.load_stl(b.BASE / "AirGradient Outdoor DIY Bottom Part B.stl")
    add("part_b", "part_b", "Part B, AirGradient's with 3 M4 holes for the wall holders and its notch filled", "b",
        holder.part_b(Bt), lift)
    hp, _ = holder.build_holder(Bt)
    add("holder", "holder", "Wall holder: U channel, 100 mm arm, wall flange with 2 M5", "b", np.vstack(hp), lift)
    add("holder_slim", "holder_slim", "Slim wall holder: the arm cut to 24 mm between the U channel and the gusset", "b",
        np.vstack(holder.slim_holder(hp)), lift)
    add("holder_narrow", "holder_narrow", "Narrow wall holder: 25 mm wide, one M4 and one M5 on the centre line", "b",
        np.vstack(holder.narrow_holder(Bt)[0]), lift)
    half_a, half_b = holder.split_slim(holder.slim_holder(hp), holder.build_holder(Bt)[1]["zb"])
    add("holder_split_a", "holder_split_a", "Split slim wall holder, half A (glued to half B with 4 filament pins)", "b",
        np.vstack(half_a), lift)
    add("holder_split_b", "holder_split_b", "Split slim wall holder, half B", "b", np.vstack(half_b), lift)

    allv = np.concatenate([np.frombuffer(base64.b64decode(p["pos"]), np.int16).reshape(-1, 3) / 100 for p in parts])
    lo, hi = allv.min(0), allv.max(0)
    meta = dict(
        bbox=[lo.round(1).tolist(), hi.round(1).tolist()],
        size=[round(float(v), 1) for v in hi - lo],
        plate=[71.5, 71.2],
        part_a_height=20.5,
        part_c_inside=70.0,
    )
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "assembly.json").write_text(json.dumps(dict(meta=meta, parts=parts), separators=(",", ":")))
    print(f"wrote {OUT / 'assembly.json'} ({(OUT / 'assembly.json').stat().st_size / 1e6:.2f} MB), size {meta['size']}")


if __name__ == "__main__":
    main()
