#!/usr/bin/env python3
"""Build the modular indoor enclosure from AirGradient's DIY PRO enclosure.

Run from the repository root:

    python3 hardware/modular/enclosure-indoor/tools/build_indoor.py

Needs numpy and manifold3d (pip install manifold3d). Writes, under
hardware/modular/enclosure-indoor/:

    stl/front-cover.stl     AirGradient's Upper Case with a USB opening and
                            clips for every module on its inside face
    stl/back-case.stl       AirGradient's Lower Case with the cable box hole
                            closed, only the top keyhole and only the
                            bottom half of the cable groove
    stl/assembly.stl        both parts with module outlines
    stl/assembly-open.stl   the front cover with module outlines

There are two parts: no carrier plate and no cable box.

Coordinates are the base STLs' own axes, in which the parts are assembled.
The front cover's outer face is z = -15.6 and its inner face z = -13.0; the
back case's outer face is z = +20.6. Hanging on the wall, -x points up and
+x down (the keyhole opens toward -x), and -z faces the room.

Layout (x down / y across, as seen from the back with the back case off):

    SPS30     flat, inlet/outlet face toward the bottom wall (+x), its seam vents
    SHT45     flat, sensor toward the back case, middle, beside the SPS30
    SGP41     flat, the same, below the SHT45
    SCD41     flat, top
    LOLIN32   flat on 7.9 mm risers, USB end at the bottom wall, through a new opening
    OLED      optional 1.3" module in the front window, held by four clips
"""
from __future__ import annotations

from pathlib import Path

import manifold3d as m3
import numpy as np

HERE = Path(__file__).resolve().parent
ENC = HERE.parent
BASE = ENC / "base"
OUT = ENC / "stl"

FRONT = "Upper Case 11AUG22.stl"
BACK = "Lower Case 11AUG22.stl"

# ---------------------------------------------------------------- base geometry (measured)
FACE = -13.0                                          # front cover's inside face: modules sit on it
STANDOFFS = [(-22.0, -22.66), (22.0, -22.66), (-22.0, -143.06), (22.0, -143.06)]   # DIY PRO board posts, kept
WINDOW_POCKET = dict(x0=23.5, x1=47.5, y0=-119.0, y1=-81.5)     # display glass recess in the front
BACK_OUTER = 20.6                                     # back case outer face
KEYHOLES = {"top": (-39.2, -82.5), "bottom": (43.8, -82.5), "side 1": (2.3, -52.5), "side 2": (2.3, -112.5)}
KEEP_KEYHOLE = "top"
CABLE_HOLE = dict(x0=-31.0, x1=13.5, y0=-104.6, y1=-60.4)     # opening for the cable box, closed here
GROOVE_TOP_X = -37.0          # cable groove: filled where x < this (the branch to the top edge)
GROOVE_EDGE_X = -56.0         # ... and x > this, short of the case screw hole at the edge

CLR, ARM_T, ARM_L, LIP = 0.3, 1.2, 4.0, 0.5

MODULES = {
    # name: x0, x1, y0, y1 (board outline), shelf height above the face, body thickness, lips
    "SPS30": dict(x0=13.4, x1=54.4, y0=-69.6, y1=-28.6, shelf=1.0, t=12.2, lips=True),
    "SHT45": dict(x0=-16.0, x1=9.4, y0=-43.8, y1=-26.0, shelf=1.5, t=1.6, lips=True),
    "SGP41": dict(x0=-16.0, x1=9.4, y0=-65.8, y1=-48.0, shelf=1.5, t=1.6, lips=True),
    "SCD41": dict(x0=-50.0, x1=-36.6, y0=-51.6, y1=-30.0, shelf=1.5, t=1.6, lips=True),
    "MCU": dict(x0=-1.0, x1=57.0, y0=-141.1, y1=-115.7, shelf=7.9, t=1.6, lips="usb-end"),
    # optional 1.3" OLED: PCB on the front face, glass in the window pocket
    "OLED": dict(x0=14.0, x1=47.5, y0=-117.95, y1=-82.55, shelf=0.05, t=1.6, lips=True),
}
MCU_USB = dict(y=-128.4, w=7.6, h=2.6)                   # micro-USB, centred on the board's end
USB_CUT = dict(x0=61.5, x1=67.0, y0=-134.4, y1=-122.4, z0=-6.6, z1=0.1)


# ---------------------------------------------------------------- mesh helpers
def load_stl(path):
    d = Path(path).read_bytes()
    n = int(np.frombuffer(d, "<u4", 1, 80)[0])
    rec = np.frombuffer(d, np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]), n, 84)
    return rec["v"].astype(np.float64)


def save_stl(path, tris, header):
    tris = np.asarray(tris, np.float32)
    nrm = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12
    rec = np.zeros(len(tris), np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]))
    rec["n"], rec["v"] = nrm, tris
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as f:
        f.write(header.encode()[:80].ljust(80, b" "))
        f.write(np.uint32(len(tris)).tobytes())
        f.write(rec.tobytes())


def to_manifold(tris, dec=5):
    v = np.round(tris.reshape(-1, 3), dec)
    V, idx = np.unique(v, axis=0, return_inverse=True)
    F = idx.reshape(-1, 3)
    F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
    man = m3.Manifold(m3.Mesh(vert_properties=V.astype(np.float32), tri_verts=F.astype(np.uint32)))
    if man.status() != m3.Error.NoError:
        raise RuntimeError(f"not a manifold mesh: {man.status()}")
    return man


def tris_of(man):
    m = man.to_mesh()
    V = np.asarray(m.vert_properties)[:, :3].astype(np.float64)
    return V[np.asarray(m.tri_verts)]


def box(x0, x1, y0, y1, z0, z1):
    return m3.Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def rounded_rect(x0, x1, y0, y1, r):
    core = m3.CrossSection.square([x1 - x0 - 2 * r, y1 - y0 - 2 * r]).translate([x0 + r, y0 + r])
    return core.offset(r, m3.JoinType.Round, circular_segments=64)


# ---------------------------------------------------------------- parts
def clips(x0, x1, y0, y1, shelf, t, lips, base=FACE):
    """Corner clips for a board or body standing on the face at z = base."""
    out = []
    x0, x1, y0, y1 = x0 - CLR, x1 + CLR, y0 - CLR, y1 + CLR
    top = shelf + t + (1.0 if lips else 0.0)
    for sx, xc in ((-1, x0), (1, x1)):
        for sy, yc in ((-1, y0), (1, y1)):
            lip = lips is True or (lips == "usb-end" and sx == 1)
            ht = top if lip else shelf + t
            xo, yo = xc - sx * ARM_L, yc - sy * ARM_L
            out.append(box(*sorted((xc, xo)), *sorted((yc, yc + sy * ARM_T)), base - 0.4, base + ht))
            out.append(box(*sorted((xc, xc + sx * ARM_T)), *sorted((yc + sy * ARM_T, yo)), base - 0.4, base + ht))
            if shelf >= 0.5:
                out.append(box(*sorted((xc, xc - sx * 3.0)), *sorted((yc, yc - sy * 3.0)), base - 0.4, base + shelf))
            if lip:
                lz0 = base + shelf + t + 0.15
                out.append(box(*sorted((xc, xo)), *sorted((yc, yc - sy * LIP)), lz0, base + ht))
                out.append(box(*sorted((xc, xc - sx * LIP)), *sorted((yc, yo)), lz0, base + ht))
    return out


def front_cover():
    """AirGradient's Upper Case: USB opening in the bottom seam vent, clips on the inside face."""
    cover = to_manifold(load_stl(BASE / FRONT))
    u = USB_CUT
    cover = cover - box(u["x0"], u["x1"], u["y0"], u["y1"], u["z0"], u["z1"])
    parts = [cover]
    for v in MODULES.values():
        parts += clips(v["x0"], v["x1"], v["y0"], v["y1"], v["shelf"], v["t"], v["lips"])
    return m3.Manifold.batch_boolean(parts, m3.OpType.Add)


def back_case():
    """AirGradient's Lower Case with three keyholes, the cable box hole and the top groove filled."""
    case = to_manifold(load_stl(BASE / BACK))
    hull = case.hull()
    recess = hull.slice(BACK_OUTER - 1.2) - case.slice(BACK_OUTER - 1.2)   # pockets in the outer face
    fills = []
    for name, (kx, ky) in KEYHOLES.items():
        if name == KEEP_KEYHOLE:
            continue
        sel = m3.CrossSection.square([20.0, 20.0]).translate([kx - 10.0, ky - 10.0])
        fills.append((recess ^ sel).offset(0.4, m3.JoinType.Miter).extrude(BACK_OUTER - 14.3).translate([0, 0, 14.3]))
    h = CABLE_HOLE
    sel = m3.CrossSection.square([h["x1"] - h["x0"], h["y1"] - h["y0"]]).translate([h["x0"], h["y0"]])
    fills.append((recess ^ sel).offset(0.4, m3.JoinType.Miter).extrude(BACK_OUTER - 17.8).translate([0, 0, 17.8]))
    sel = m3.CrossSection.square([GROOVE_TOP_X - GROOVE_EDGE_X, 30.0]).translate([GROOVE_EDGE_X, -125.0])
    fills.append((recess ^ sel).offset(0.4, m3.JoinType.Miter).extrude(BACK_OUTER - 15.3).translate([0, 0, 15.3]))
    fill = m3.Manifold.batch_boolean(fills, m3.OpType.Add) ^ hull
    return case + fill


def module_outlines():
    """Simple solids standing in for the modules (not models of the real boards)."""
    out = []
    for name, v in MODULES.items():
        z = FACE + v["shelf"]
        body = [box(v["x0"], v["x1"], v["y0"], v["y1"], z, z + v["t"])]
        if name == "MCU":
            body.append(box(v["x0"], v["x0"] + 18.0, v["y0"], v["y1"], z + 1.6, z + 4.7))          # ESP32 module, antenna end
            u = MCU_USB
            body.append(box(v["x1"] - 5.0, v["x1"] + 0.6, u["y"] - u["w"] / 2, u["y"] + u["w"] / 2,
                            z + 1.6, z + 1.6 + u["h"]))                                          # micro-USB
        if name == "SCD41":
            c = ((v["x0"] + v["x1"]) / 2, (v["y0"] + v["y1"]) / 2)
            body.append(box(c[0] - 5.05, c[0] + 5.05, c[1] - 5.05, c[1] + 5.05, z + 1.6, z + 8.1))
        if name in ("SHT45", "SGP41"):
            c = ((v["x0"] + v["x1"]) / 2, (v["y0"] + v["y1"]) / 2)
            body.append(box(c[0] - 1.5, c[0] + 1.5, c[1] - 1.5, c[1] + 1.5, z + 1.6, z + 2.6))
        if name == "OLED":
            p = WINDOW_POCKET
            yc = (p["y0"] + p["y1"]) / 2
            body = [box(v["x0"], v["x1"], v["y0"], v["y1"], z + 0.05, z + v["t"]),
                    box(p["x0"] + 0.5, p["x1"] - 0.5, yc - 17.25, yc + 17.25, -14.5, FACE - 0.05),   # glass
                    box(14.0, 16.5, yc - 5.1, yc + 5.1, z + v["t"], z + v["t"] + 8.5)]                # header pins
        out.append((name, tris_of(m3.Manifold.batch_boolean(body, m3.OpType.Add))))
    return out


def main():
    cover = front_cover()
    back = back_case()
    for name, man in (("front cover", cover), ("back case", back)):
        print(f"{name}: {man.num_tri()} triangles, genus {man.genus()}, volume {man.volume() / 1000:.2f} cm3, "
              f"status {man.status().name}")
    cover_t, back_t = tris_of(cover), tris_of(back)
    mods = module_outlines()

    # print orientations: front cover face down, back case outer face down
    c = cover_t.copy(); c[..., 2] -= c[..., 2].min()
    save_stl(OUT / "front-cover.stl", c,
             "Indoor front cover with module clips and USB opening, from AirGradient DIY PRO Upper Case")
    bk = back_t.copy()
    bk = np.stack([bk[..., 0], -bk[..., 1], -bk[..., 2]], -1)       # 180 deg about x: outer face down
    bk[..., 2] -= bk[..., 2].min()
    save_stl(OUT / "back-case.stl", bk, "Indoor back case, from AirGradient DIY PRO Lower Case")
    save_stl(OUT / "assembly.stl", np.vstack([cover_t, back_t] + [t for _, t in mods]), "Modular indoor assembly")
    save_stl(OUT / "assembly-open.stl", np.vstack([cover_t] + [t for _, t in mods]),
             "Modular indoor assembly without the back case")
    return dict(cover=cover_t, back=back_t, mods=mods)


if __name__ == "__main__":
    main()
