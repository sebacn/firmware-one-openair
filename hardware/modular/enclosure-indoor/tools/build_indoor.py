#!/usr/bin/env python3
"""Build the modular indoor enclosure from AirGradient's DIY PRO enclosure.

Run from the repository root:

    python3 hardware/modular/enclosure-indoor/tools/build_indoor.py

Needs numpy and manifold3d (pip install manifold3d). Writes, under
hardware/modular/enclosure-indoor/:

    stl/front-cover-usb.stl   AirGradient's Upper Case with a USB opening
    stl/carrier-plate.stl     new plate that holds every module
    stl/assembly.stl          front cover, carrier plate, back case, cable box, modules
    stl/assembly-open.stl     the same without the back case and cable box

Coordinates are the base STLs' own axes, in which the three parts are
assembled. The front cover's outer face is z = -15.6 and its inner face
z = -13.1; the back case's wall face is z = +20.6. Hanging on the wall,
-x points up and +x down (the keyholes open toward -x), and -z faces the
room. The DIY PRO board's four standoffs on the front cover end at
z = -9.7; the carrier plate sits on them.

Layout (mm, x down / y across, looking at the back of the plate):

    SPS30     flat, inlet/outlet face toward the bottom wall (+x), its seam vents
    SHT45     flat, sensor toward the back case, bottom, next to the SPS30
    SGP41     flat, the same, below the SHT45 in y
    SCD41     flat, top left
    LOLIN32   flat, USB end at the bottom wall, through a new opening
    OLED      optional 1.3" module between the plate and the front window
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
CABLE = "Cable Area 11AUG22.stl"

# ---------------------------------------------------------------- base geometry (measured)
STANDOFF_TOP = -9.7                                   # DIY PRO board standoffs on the front cover
STANDOFFS = [(-22.0, -22.66), (22.0, -22.66), (-22.0, -143.06), (22.0, -143.06)]
SIDE_POSTS = [(-59.85, -52.42), (59.85, -52.42), (-59.8, -112.42), (59.8, -112.42)]   # case screws
INSIDE = dict(x0=-62.8, x1=62.8, y0=-145.8, y1=-19.7, r=13.0)   # inside outline near the plate
WINDOW_POCKET = dict(x0=23.5, x1=47.5, y0=-119.0, y1=-81.5)     # display glass recess in the front

# ---------------------------------------------------------------- carrier plate
PLATE_T = 2.0
PLATE_INSET = 0.6              # gap to the inside walls
POST_CLEAR = 3.8               # notch radius around the case screw posts
SCREW_HOLE_R = 1.4             # M2.5 into the DIY PRO standoffs
Z0 = STANDOFF_TOP + PLATE_T    # back face of the plate: modules sit above this

CLR, ARM_T, ARM_L, LIP = 0.3, 1.2, 4.0, 0.5

MODULES = {
    # name: x0, x1, y0, y1 (board outline), shelf height above Z0, body thickness, lips
    # SPS30: corner guides only 6.5 mm tall (they must stay below the cable box and the case
    # screw boss), plus a zip tie over its back through two slot pairs in the plate
    "SPS30": dict(x0=13.4, x1=54.4, y0=-67.0, y1=-26.0, shelf=1.0, t=12.2, lips=False, clip_h=6.5),
    "SHT45": dict(x0=29.0, x1=54.4, y0=-88.3, y1=-70.5, shelf=1.5, t=1.6, lips=True),
    "SGP41": dict(x0=29.0, x1=54.4, y0=-108.8, y1=-91.0, shelf=1.5, t=1.6, lips=True),
    "SCD41": dict(x0=-50.0, x1=-36.6, y0=-51.6, y1=-30.0, shelf=1.5, t=1.6, lips=True),
    "MCU": dict(x0=-1.0, x1=57.0, y0=-141.1, y1=-115.7, shelf=2.6, t=1.6, lips="usb-end"),
}
MCU_USB = dict(y=-128.4, w=7.6, h=2.6)                   # micro-USB, centred on the board's end
USB_CUT = dict(x0=61.5, x1=67.0, y0=-134.4, y1=-122.4, z0=-6.6, z1=0.1)
OLED_HEADER_CUT = dict(x0=13.5, x1=17.5, y0=-106.0, y1=-95.0)
ZIP_SLOTS = [(x, y) for x in (29.0, 45.0) for y in (-24.6, -68.6)]   # 4 x 1.6 mm slots for the SPS30 zip tie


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
def front_cover():
    """AirGradient's Upper Case with the bottom seam slot deepened for a micro-USB plug."""
    cover = to_manifold(load_stl(BASE / FRONT))
    u = USB_CUT
    return cover - box(u["x0"], u["x1"], u["y0"], u["y1"], u["z0"], u["z1"])


def clips(x0, x1, y0, y1, shelf, t, lips, clip_h=None):
    """Corner clips for a board or body on the plate's back face (z = Z0)."""
    out = []
    x0, x1, y0, y1 = x0 - CLR, x1 + CLR, y0 - CLR, y1 + CLR
    top = shelf + t + (1.0 if lips else 0.0)
    for sx, xc in ((-1, x0), (1, x1)):
        for sy, yc in ((-1, y0), (1, y1)):
            lip = lips is True or (lips == "usb-end" and sx == 1)
            ht = top if lip else (clip_h or shelf + t)
            xo, yo = xc - sx * ARM_L, yc - sy * ARM_L
            out.append(box(*sorted((xc, xo)), *sorted((yc, yc + sy * ARM_T)), Z0 - 0.4, Z0 + ht))
            out.append(box(*sorted((xc, xc + sx * ARM_T)), *sorted((yc + sy * ARM_T, yo)), Z0 - 0.4, Z0 + ht))
            out.append(box(*sorted((xc, xc - sx * 3.0)), *sorted((yc, yc - sy * 3.0)), Z0 - 0.4, Z0 + shelf))
            if lip:
                lz0 = Z0 + shelf + t + 0.15
                out.append(box(*sorted((xc, xo)), *sorted((yc, yc - sy * LIP)), lz0, Z0 + ht))
                out.append(box(*sorted((xc, xc - sx * LIP)), *sorted((yc, yo)), lz0, Z0 + ht))
    return out


def carrier_plate():
    i = INSIDE
    outline = rounded_rect(i["x0"], i["x1"], i["y0"], i["y1"], i["r"]).offset(-PLATE_INSET, m3.JoinType.Round)
    for px, py in SIDE_POSTS:
        outline = outline - m3.CrossSection.circle(POST_CLEAR, 48).translate([px, py])
    for px, py in STANDOFFS:
        outline = outline - m3.CrossSection.circle(SCREW_HOLE_R, 32).translate([px, py])
    h = OLED_HEADER_CUT
    outline = outline - m3.CrossSection.square([h["x1"] - h["x0"], h["y1"] - h["y0"]]).translate([h["x0"], h["y0"]])
    for zx, zy in ZIP_SLOTS:
        outline = outline - m3.CrossSection.square([4.0, 1.6]).translate([zx - 2.0, zy - 0.8])
    plate = outline.extrude(PLATE_T).translate([0, 0, STANDOFF_TOP])
    parts = [plate]
    for v in MODULES.values():
        parts += clips(v["x0"], v["x1"], v["y0"], v["y1"], v["shelf"], v["t"], v["lips"], v.get("clip_h"))
    out = m3.Manifold.batch_boolean(parts, m3.OpType.Add)
    # keep the holders inside the plate outline (the LOLIN32's USB end is near the corner)
    return out ^ outline.extrude(40).translate([0, 0, STANDOFF_TOP - 1])


def module_outlines():
    """Simple solids standing in for the modules (not models of the real boards)."""
    out = []
    for name, v in MODULES.items():
        z = Z0 + v["shelf"]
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
        out.append((name, tris_of(m3.Manifold.batch_boolean(body, m3.OpType.Add))))
    # optional 1.3" OLED between the plate and the front window: glass in the pocket, PCB behind it
    p = WINDOW_POCKET
    yc = (p["y0"] + p["y1"]) / 2
    oled = [box(p["x0"] + 0.5, p["x1"] - 0.5, yc - 17.25, yc + 17.25, -14.5, -13.05),
            box(14.0, 47.5, yc - 17.7, yc + 17.7, -12.95, -11.35),
            box(14.0, 16.5, yc - 5.1, yc + 5.1, -11.35, -4.0)]                                     # header pins
    out.append(("OLED", tris_of(m3.Manifold.batch_boolean(oled, m3.OpType.Add))))
    return out


def main():
    cover = front_cover()
    plate = carrier_plate()
    for name, man in (("front cover", cover), ("carrier plate", plate)):
        print(f"{name}: {man.num_tri()} triangles, genus {man.genus()}, volume {man.volume() / 1000:.2f} cm3, "
              f"status {man.status().name}")
    cover_t, plate_t = tris_of(cover), tris_of(plate)
    back_t, cable_t = load_stl(BASE / BACK), load_stl(BASE / CABLE)
    mods = module_outlines()

    # print orientations: front cover face down (as drawn), plate front face down
    c = cover_t.copy(); c[..., 2] -= c[..., 2].min()
    save_stl(OUT / "front-cover-usb.stl", c,
             "Indoor front cover with USB opening, from AirGradient DIY PRO Upper Case")
    p = plate_t.copy(); p[..., 2] -= p[..., 2].min()
    save_stl(OUT / "carrier-plate.stl", p, "Indoor carrier plate for the modular monitor")
    save_stl(OUT / "assembly.stl", np.vstack([cover_t, plate_t, back_t, cable_t] + [t for _, t in mods]),
             "Modular indoor assembly")
    save_stl(OUT / "assembly-open.stl", np.vstack([cover_t, plate_t] + [t for _, t in mods]),
             "Modular indoor assembly without the back case")
    return dict(cover=cover_t, plate=plate_t, back=back_t, cable=cable_t, mods=mods)


if __name__ == "__main__":
    main()
