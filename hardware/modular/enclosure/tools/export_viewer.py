#!/usr/bin/env python3
"""Export the modular enclosure assembly for the 3D viewer.

Run from the repository root:

    python3 hardware/modular/enclosure/tools/export_viewer.py

Writes hardware/modular/enclosure/viewer/assembly.json, which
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
import build_part_a as b  # noqa: E402
import build_v2 as v2  # noqa: E402
import build_holder as holder  # noqa: E402

OUT = b.ENC / "viewer"

COLORS = {"part_a": "#9aa3ad", "part_b": "#c9c6bd", "part_c": "#c9b48a", "sps30": "#2e9e99",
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

    def add(name, key, label, group, variants, tris, lift, opacity=1.0, metal=0.0):
        p = pack(to_three(tris, lift))
        p.update(name=name, key=key, label=label, group=group, variants=variants,
                 color=COLORS[key], opacity=opacity, metal=metal)
        parts.append(p)
        print(f"{name:20s} {p['tris']:7d} tris")

    V1 = ["v1-lolin32-s3", "v1-s2-mini"]
    labels = {"SPS30": ("sps30", "SPS30 particle sensor, inlets/outlet down"),
              "SHT45": ("sht45", "SHT45 temperature / humidity"),
              "SGP41": ("sgp41", "SGP41 VOC / NOx"),
              "SCD41": ("scd41", "SCD41 CO2"),
              "M8": ("m8", "M8 panel connector, 5 V in")}
    # v2 (current): LOLIN32 standing, sensors flat, egg-topped Part C
    plate, feats = v2.build_part_a_v2()
    part_a2 = np.vstack([plate] + feats)
    lift = -b.rot_x180(part_a2)[..., 2].min()
    add("part_a_v2", "part_a", "Part A v2 (LOLIN32 standing, sensors flat)", "a", ["v2"], part_a2, lift)
    shell, bosses = v2.build_part_c_v2()
    add("part_c_v2", "part_c", "Part C v2, egg top, 70 mm inside", "c", ["v2"],
        np.vstack([v2.fix_winding(shell)] + [v2.fix_winding(x) for x in bosses]), lift)
    for name, t in v2.module_outlines():
        if name == "MCU":
            add("mcu_v2", "mcu", "LOLIN32 on its USB end, antenna up (outline)", "mods", ["v2"], t, lift)
        else:
            key, label = labels[name]
            add(f"{key}_v2", key, label, "mods", ["v2"], t, lift, metal=0.4 if key == "m8" else 0.0)
    # v1: boards on edge, AirGradient Part C
    for mcu, tag in (("lolin32-s3", "LOLIN32 / ESP32-S3"), ("s2-mini", "LOLIN S2 Mini")):
        b.holders = b.__dict__["_holders_v1"]
        b.new_holes = b.__dict__["_new_holes_v1"]
        plate, feats = b.build_part_a(mcu)
        add(f"part_a_v1_{mcu}", "part_a", f"Part A v1 ({tag})", "a", [f"v1-{mcu}"], np.vstack([plate] + feats), lift)
        for name, t in b.module_outlines(mcu):
            if name == "MCU":
                add(f"mcu_v1_{mcu}", "mcu", f"{tag} controller (outline)", "mods", [f"v1-{mcu}"], t, lift)
    for name, t in b.module_outlines("lolin32-s3"):
        if name in labels:
            key, label = labels[name]
            add(f"{key}_v1", key, label, "mods", V1, t, lift, metal=0.4 if key == "m8" else 0.0)
    add("part_c_v1", "part_c", "Part C, housing (AirGradient)", "c", V1,
        b.load_stl(b.BASE / "AirGradient Outdoor DIY Top Part C.stl"), lift)
    Bt = b.load_stl(b.BASE / "AirGradient Outdoor DIY Bottom Part B.stl")
    add("part_b", "part_b", "Part B, ring and rain skirt (AirGradient)", "b", V1, Bt, lift)
    add("part_b_v2", "part_b", "Part B, AirGradient's with 2 M4 holes for the wall holder", "b", ["v2"],
        holder.drill_b(Bt, [(-holder.HOLE_Y, holder.HOLE_Z), (holder.HOLE_Y, holder.HOLE_Z)]), lift)
    hp, _ = holder.build_holder(Bt)
    add("holder_v2", "holder", "Wall holder: U channel, 100 mm arm, wall flange with 2 M5", "b", ["v2"],
        np.vstack(hp), lift)

    allv = np.concatenate([np.frombuffer(base64.b64decode(p["pos"]), np.int16).reshape(-1, 3) / 100 for p in parts])
    lo, hi = allv.min(0), allv.max(0)
    meta = dict(
        bbox=[lo.round(1).tolist(), hi.round(1).tolist()],
        size=[round(float(v), 1) for v in hi - lo],
        plate=[71.5, 71.2],
        part_a_height=20.5,
        part_c_v2_inside=70.0,
        variants={"v2": "v2: LOLIN32 standing, egg top", "v1-lolin32-s3": "v1: LOLIN32 / ESP32-S3", "v1-s2-mini": "v1: LOLIN S2 Mini"},
    )
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "assembly.json").write_text(json.dumps(dict(meta=meta, parts=parts), separators=(",", ":")))
    print(f"wrote {OUT / 'assembly.json'} ({(OUT / 'assembly.json').stat().st_size / 1e6:.2f} MB), size {meta['size']}")


if __name__ == "__main__":
    main()
