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

OUT = b.ENC / "viewer"

COLORS = {"part_a": "#9aa3ad", "part_b": "#c9c6bd", "part_c": "#aeb6c9", "sps30": "#2e9e99",
          "sht45": "#3373d9", "sgp41": "#8c59cc", "scd41": "#33a64d", "mcu": "#d9593f", "m8": "#3f4247"}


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

    def add(name, key, label, group, variant, tris, lift, opacity=1.0, metal=0.0):
        p = pack(to_three(tris, lift))
        p.update(name=name, key=key, label=label, group=group, variant=variant,
                 color=COLORS[key], opacity=opacity, metal=metal)
        parts.append(p)
        print(f"{name:16s} {p['tris']:7d} tris")

    lift = None
    for mcu, tag in (("lolin32-s3", "LOLIN32 / ESP32-S3"), ("s2-mini", "LOLIN S2 Mini")):
        plate, feats = b.build_part_a(mcu)
        part = np.vstack([plate] + feats)
        if lift is None:
            lift = -b.rot_x180(part)[..., 2].min()
        add(f"part_a_{mcu}", "part_a", f"Part A, modular ({tag})", "a", mcu, part, lift)
        for name, t in b.module_outlines(mcu):
            if name == "MCU":
                add(f"mcu_{mcu}", "mcu", f"{tag} controller (outline)", "mods", mcu, t, lift)
    add("part_b", "part_b", "Part B, ring and rain skirt (AirGradient)", "b", "",
        b.load_stl(b.BASE / "AirGradient Outdoor DIY Bottom Part B.stl"), lift)
    add("part_c", "part_c", "Part C, housing (AirGradient)", "c", "",
        b.load_stl(b.BASE / "AirGradient Outdoor DIY Top Part C.stl"), lift)
    labels = {"SPS30": ("sps30", "SPS30 particle sensor, inlets/outlet down"),
              "SHT45": ("sht45", "SHT45 temperature / humidity"),
              "SGP41": ("sgp41", "SGP41 VOC / NOx"),
              "SCD41": ("scd41", "SCD41 CO2"),
              "M8": ("m8", "M8 panel connector, 5 V in")}
    for name, t in b.module_outlines("lolin32-s3"):
        if name in labels:
            key, label = labels[name]
            add(key, key, label, "mods", "", t, lift, metal=0.4 if key == "m8" else 0.0)

    allv = np.concatenate([np.frombuffer(base64.b64decode(p["pos"]), np.int16).reshape(-1, 3) / 100 for p in parts])
    lo, hi = allv.min(0), allv.max(0)
    meta = dict(
        bbox=[lo.round(1).tolist(), hi.round(1).tolist()],
        size=[round(float(v), 1) for v in hi - lo],
        plate=[71.5, 71.2],
        part_a_height=20.5,
        variants={"lolin32-s3": "LOLIN32 / ESP32-S3", "s2-mini": "LOLIN S2 Mini"},
    )
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "assembly.json").write_text(json.dumps(dict(meta=meta, parts=parts), separators=(",", ":")))
    print(f"wrote {OUT / 'assembly.json'} ({(OUT / 'assembly.json').stat().st_size / 1e6:.2f} MB), size {meta['size']}")


if __name__ == "__main__":
    main()
