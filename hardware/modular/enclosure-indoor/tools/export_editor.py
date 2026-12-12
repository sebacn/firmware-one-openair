"""Data for the module layout editor (viewer/editor.html): viewer/editor.json.

The housing is exported bare (front cover without the module clips, holders and the SPS30 holes, and the
back case), and every module as its own movable piece, in the viewer's hanging frame (right = -y, up = -x,
toward the viewer = -z, centred). The editor reports moved modules back in the build script's frame.

    python3 hardware/modular/enclosure-indoor/tools/export_editor.py
"""
import json

import numpy as np

import build_indoor as bi
from export_viewer import to_three, pack, COLORS

OUT = bi.ENC / "viewer"

LABELS = {"SPS30": "SPS30 particle sensor", "SCD41": "SCD41 CO2 sensor", "MCU": "LOLIN S2 Mini (ESP32-S2)",
          "OLED": "OLED (optional)", "SHT45": "SHT45 temperature / humidity", "SGP41": "SGP41 VOC / NOx"}
KEYS = {"SPS30": "sps30", "SCD41": "scd41", "MCU": "mcu", "OLED": "oled", "SHT45": "sht45", "SGP41": "sgp41"}


def main():
    bi.BARE = True
    front, back = bi.front_cover(), bi.back_case()
    bi.BARE = False
    housing = [("front", "Front cover (shell)", bi.tris_of(front), COLORS["front"]),
               ("back", "Back case", bi.tris_of(back), COLORS["back"])]
    mods = []
    outlines = dict(bi.module_outlines())
    for name, t in outlines.items():
        if name == "SPS30":
            pieces = [(bi.tris_of(m), bi.SPS30_COLORS[k], 0.55 if k == "metal" else 0.0) for k, m in bi.sps30_model().items()]
        else:
            pieces = [(t, COLORS[KEYS[name]], 0.0)]
        mods.append((name, pieces))
    allv = np.concatenate([to_three(t).reshape(-1, 3) for _, _, t, _ in housing] +
                          [to_three(p[0]).reshape(-1, 3) for _, ps in mods for p in ps])
    centre = (allv.min(0) + allv.max(0)) / 2

    def file_bbox(tris):
        v = np.asarray(tris).reshape(-1, 3)
        lo, hi = v.min(0), v.max(0)
        return dict(x0=round(float(lo[0]), 2), x1=round(float(hi[0]), 2), y0=round(float(lo[1]), 2),
                    y1=round(float(hi[1]), 2), z0=round(float(lo[2]), 2), z1=round(float(hi[2]), 2))

    out = dict(housing=[], modules=[])
    for key, label, t, color in housing:
        p = pack(to_three(t), centre)
        p.update(key=key, label=label, color=color)
        out["housing"].append(p)
    for name, pieces in mods:
        ps = []
        for t, color, metal in pieces:
            p = pack(to_three(t), centre)
            p.update(color=color, metal=metal)
            ps.append(p)
        allt = np.concatenate([np.asarray(t).reshape(-1, 3) for t, _, _ in pieces])
        out["modules"].append(dict(name=name, key=KEYS[name], label=LABELS[name], pieces=ps, bbox=file_bbox(allt)))
    lo, hi = allv.min(0) - centre, allv.max(0) - centre
    # inside of the enclosure, in the build frame (inner faces of the walls, front face to the back plate)
    inner = dict(x0=bi.TOP_IN, x1=62.8, y0=bi.SIDE_WALLS[1], y1=bi.SIDE_WALLS[0], z0=bi.FACE, z1=bi.BACK_IN)
    out["meta"] = dict(size=[round(float(x), 1) for x in hi - lo], centre=[round(float(c), 4) for c in centre],
                       inner=inner, seam=bi.SEAM)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "editor.json").write_text(json.dumps(out, separators=(",", ":")))
    print(f"wrote {OUT / 'editor.json'} ({(OUT / 'editor.json').stat().st_size / 1e6:.2f} MB)")


if __name__ == "__main__":
    main()
