#!/usr/bin/env python3
"""Build the modular enclosure: Part A for the standing-LOLIN32 layout and an
egg-topped Part C. Part B is AirGradient's (build_holder.py adds the holder holes).

Run from the repository root:

    python3 hardware/modular/outdoor/enclosure/tools/build_enclosure.py

Needs numpy, scipy and matplotlib. Writes, under hardware/modular/outdoor/enclosure/:

    stl/part-a-lolin32.stl        Part A, print with the outer face on the bed
    stl/part-c-egg.stl            Part C, print with the opening on the bed
    stl/assembly.stl              Part A + Part B + module outlines
    stl/assembly-closed.stl       the same with Part C

Layout (mm, x/y as on the 1:1 drawing: looking down on the plate from inside,
origin at the plate centre):

    SPS30     standing, inlets/outlet down on a vented collar, x -9.2..32.2
    LOLIN32   standing on its USB end, antenna up, no header pins, board
              plane y = -14.5, ESP32 side toward the SPS30
    SHT45     flat, sensor down, on corner clips, top centre (6.0, 21.9)
    SGP41     flat, sensor down, on corner clips, left
    SCD41     flat, sensor down, on 8.5 mm corner clips, bottom left
    M8        8.2 mm hole at (9.9, -26.0), behind the LOLIN32
    walls     1.2 mm, 12 mm tall, between the sensors

Part C keeps AirGradient's opening (everything up to 4 mm above the plate,
where it meets Part B) and replaces the rest: straight walls to 50 mm, then an
egg-shaped top; 70 mm inside above the plate. No inside ribs, no outside tab.
New screw bosses meet Part A's four posts.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meshlib as b  # noqa: E402

OUT = b.STL

# ---------------------------------------------------------------- layout (plan coordinates)
SPS = dict(x0=-9.2, x1=32.2, y0=-4.7, y1=7.9)      # SPS30 opening (41.0 x 12.2 + 0.2 clearance)
SPS_WALL, SPS_WALL_H, COLLAR_H, COLLAR_W = 1.8, 18.0, 3.0, 1.2
MCU = dict(x0=-3.0, x1=22.8, plane=-14.5)            # LOLIN32 25.4 wide + 0.2 clearance each side
MCU_SEAT, MCU_JAW_H = 1.2, 3.0                      # seat pads lift the board over the USB/battery sockets
SENSORS = {                                          # board size, centre, standoff (sensor side down)
    "SHT45": dict(w=25.4, d=17.8, cx=6.0, cy=21.9, hs=4.0),
    "SGP41": dict(w=17.8, d=25.4, cx=-22.6, cy=8.7, hs=4.0),
    "SCD41": dict(w=13.4, d=21.6, cx=-15.2, cy=-19.6, hs=8.5),
}
CLR, ARM_T, ARM_L, LIP = 0.3, 1.2, 4.0, 0.5         # clip fit
WALLS = [(-8.2, 20.2, 10.3, 11.5), (-11.3, -10.1, -5.5, 22.9), (-23.4, -12.2, -6.9, -5.7), (-5.6, -4.4, -31.9, -7.3)]
WALL_H = 12.0
M8 = dict(x=9.9, y=-26.0, r=4.1)

# Part C
H_IN, H_STRAIGHT, T_WALL = 70.0, 50.0, 2.5
H_CUT = 4.0                                          # keep AirGradient's Part C up to here
BOSS_R, BOSS_HOLE_R, BOSS_H = 3.85, 0.75, 14.0       # screw bosses above Part A's posts
POST_TOP = 8.9                                       # Part A post tops, above the plate inner face


def fy(y):
    """Plan y -> base-STL (file) y."""
    return -y


def box(x0, x1, y0, y1, d0, d1):
    """Holder box from plan coordinates; d = height above the plate inner face."""
    ya, yb = sorted((fy(y0), fy(y1)))
    return b.box(x0, x1, ya, yb, d0, d1)


def rect_hole(x0, x1, y0, y1):
    ya, yb = sorted((fy(y0), fy(y1)))
    return b.rect_poly(x0, x1, ya, yb)


# ---------------------------------------------------------------- Part A
def holders():
    out = []
    s = SPS
    # collar: the SPS30 inlet/outlet face rests on it
    out += [box(s["x0"], s["x1"], s["y0"], s["y0"] + COLLAR_W, 0, COLLAR_H),
            box(s["x0"], s["x1"], s["y1"] - COLLAR_W, s["y1"], 0, COLLAR_H),
            box(s["x0"], s["x0"] + COLLAR_W, s["y0"] + COLLAR_W, s["y1"] - COLLAR_W, 0, COLLAR_H),
            box(s["x1"] - COLLAR_W, s["x1"], s["y0"] + COLLAR_W, s["y1"] - COLLAR_W, 0, COLLAR_H)]
    # side walls (no end walls), two zip-tie windows at 11-15 mm
    win = [(1.0, 5.0), (19.0, 23.0)]
    for ya, yb in ((s["y0"] - SPS_WALL, s["y0"]), (s["y1"], s["y1"] + SPS_WALL)):
        out.append(box(s["x0"], s["x1"], ya, yb, 0, 11))
        xs = [s["x0"]] + [v for w in win for v in w] + [s["x1"]]
        for i in range(0, len(xs), 2):
            out.append(box(xs[i], xs[i + 1], ya, yb, 11, 15))
        out.append(box(s["x0"], s["x1"], ya, yb, 15, SPS_WALL_H))
    # LOLIN32 on its USB end: seat pads at the corners, back jaw along the bottom,
    # front jaws only at the corners (USB and battery sockets sit between them),
    # end stops at both long edges.
    m = MCU
    yb_, yf_ = m["plane"] - 0.8 - 0.1, m["plane"] + 0.8 + 0.1   # slot faces (1.8 mm slot)
    for xa, xb in ((m["x0"], m["x0"] + 4.0), (m["x1"] - 4.0, m["x1"])):
        out.append(box(xa, xb, yb_ - 1.4, yf_ + 1.4, 0, MCU_SEAT))                       # seat pad
    for xa, xb in ((m["x0"], m["x0"] + 3.0), (m["x1"] - 3.0, m["x1"])):
        out.append(box(xa, xb, yf_, yf_ + 1.4, MCU_SEAT, MCU_SEAT + MCU_JAW_H))          # front jaw
    out.append(box(m["x0"], m["x1"], yb_ - 1.4, yb_, 0, MCU_SEAT + MCU_JAW_H))
    out.append(box(m["x0"] - 1.2, m["x0"], yb_ - 1.4, yf_ + 1.4, 0, MCU_SEAT + 5.0))
    out.append(box(m["x1"], m["x1"] + 1.2, yb_ - 1.4, yf_ + 1.4, 0, MCU_SEAT + 5.0))
    # flat sensors, sensor side down: four corner clips each (L arms, shelf, snap lip)
    for v in SENSORS.values():
        x0, x1 = v["cx"] - v["w"] / 2 - CLR, v["cx"] + v["w"] / 2 + CLR
        y0, y1 = v["cy"] - v["d"] / 2 - CLR, v["cy"] + v["d"] / 2 + CLR
        top = v["hs"] + 1.6 + 1.0
        for sx, xc in ((-1, x0), (1, x1)):
            for sy, yc in ((-1, y0), (1, y1)):
                xo, yo = xc - sx * ARM_L, yc - sy * ARM_L      # arm ends, toward the board centre
                # arms outside the board outline
                out.append(box(*sorted((xc, xo)), *sorted((yc, yc + sy * ARM_T)), 0, top))
                out.append(box(*sorted((xc, xc + sx * ARM_T)), *sorted((yc + sy * ARM_T, yo)), 0, top))
                # shelf under the board corner
                out.append(box(*sorted((xc, xc - sx * 2.5)), *sorted((yc, yc - sy * 2.5)), 0, v["hs"]))
                # snap lips over the board edge
                lz0, lz1 = v["hs"] + 1.6 + 0.15, top
                out.append(box(*sorted((xc, xo)), *sorted((yc, yc - sy * LIP)), lz0, lz1))
                out.append(box(*sorted((xc, xc - sx * LIP)), *sorted((yc, yo)), lz0, lz1))
    for w in WALLS:
        out.append(box(w[0], w[1], w[2], w[3], 0, WALL_H))
    return out


def holes():
    holes = []
    s = SPS
    xa, xb = s["x0"] + COLLAR_W + 0.8, s["x1"] - COLLAR_W - 0.8
    n = 11
    for i in range(n):
        xc = xa + 1.0 + i * (xb - xa - 2.0) / (n - 1)
        holes.append(rect_hole(xc - 1.0, xc + 1.0, s["y0"] + COLLAR_W + 0.6, s["y1"] - COLLAR_W - 0.6))
    for v in SENSORS.values():
        along_x = v["w"] >= v["d"]
        L = min(16.0, (v["w"] if along_x else v["d"]) - 6.0)
        for k in (-4.0, 0.0, 4.0):
            if along_x:
                holes.append(rect_hole(v["cx"] - L / 2, v["cx"] + L / 2, v["cy"] + k - 0.7, v["cy"] + k + 0.7))
            else:
                holes.append(rect_hole(v["cx"] + k - 0.7, v["cx"] + k + 0.7, v["cy"] - L / 2, v["cy"] + L / 2))
    holes.append(b.circle_poly(M8["x"], fy(M8["y"]), M8["r"]))
    return [h if b.signed_area(h) > 0 else h[::-1] for h in holes]


def build_part_a():
    """Part A: (plate, holder boxes). The boxes overlap the plate by 0.4 mm."""
    return b.rebuild_plate(holes()), holders()


# ---------------------------------------------------------------- Part C
def z_of(h):
    return b.Z_BOT - h


def dome_ring(P, u):
    """Shrink a loop toward the axis and round it into a circle (egg top)."""
    r = np.linalg.norm(P, axis=1, keepdims=True)
    R = r.mean()
    m = min(u / 0.55, 1.0)
    s = np.sqrt(max(1 - u * u, 0.0)) * (1 - 0.10 * u * u)
    return s * ((1 - m) * P + m * P / r * R)


def build_part_c():
    tris = b.load_stl(b.BASE / "AirGradient Outdoor DIY Top Part C.stl")
    zc = z_of(H_CUT)
    tris = b.split_by_line(tris, 2, zc)
    V, F = b.weld(tris, dec=6)
    F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
    keep = F[V[F][:, :, 2].mean(1) > zc]
    loops = b.boundary_loops(keep)
    assert len(loops) == 2, f"expected outer and inner loops at the cut, got {len(loops)}"
    loops.sort(key=lambda L: -abs(b.signed_area(V[L, :2])))
    out = [V[keep]]
    for L, top in ((loops[0], H_IN + T_WALL), (loops[1], H_IN)):
        A = V[L]                                     # AirGradient's loop at the cut, kept exactly
        seg = np.linalg.norm(np.roll(A[:, :2], -1, 0) - A[:, :2], axis=1)
        tA = np.r_[0, np.cumsum(seg)[:-1]] / seg.sum()
        N = 256
        tB = np.arange(N) / N
        # evenly spaced points along the same outline (no tiny segments for the dome)
        P0 = np.c_[np.interp(tB, np.r_[tA, 1], np.r_[A[:, 0], A[0, 0]]), np.interp(tB, np.r_[tA, 1], np.r_[A[:, 1], A[0, 1]])]
        hs = [H_STRAIGHT] + list(H_STRAIGHT + (top - H_STRAIGHT) * np.sin(np.linspace(0, np.pi / 2, 41)[1:-1]))
        rings = []
        for h in hs:
            u = max(h - H_STRAIGHT, 0) / (top - H_STRAIGHT)
            P = P0 if u == 0 else dome_ring(P0, u)
            rings.append(np.c_[P, np.full(len(P), z_of(h))])
        out.append(zipper(A, tA, rings[0], tB))
        for ra, rb in zip(rings[:-1], rings[1:]):
            a1, b1 = np.roll(ra, -1, 0), np.roll(rb, -1, 0)
            out.append(np.stack([a1, ra, rb], 1))
            out.append(np.stack([a1, rb, b1], 1))
        apex = np.array([rings[-1][:, 0].mean(), rings[-1][:, 1].mean(), z_of(top)])
        last, l1 = rings[-1], np.roll(rings[-1], -1, 0)
        out.append(np.stack([l1, last, np.broadcast_to(apex, last.shape)], 1))
    shell = np.vstack(out)
    return shell, bosses_c()


def zipper(A, tA, B, tB):
    """Triangles joining loop A (parameters tA) to loop B (parameters tB), both in [0, 1)."""
    n, m = len(A), len(B)
    i = j = 0
    tris = []
    while i < n or j < m:
        ta_next = tA[i + 1] if i + 1 < n else 1.0
        tb_next = tB[j + 1] if j + 1 < m else 1.0
        if j >= m or (i < n and ta_next <= tb_next):
            tris.append([A[(i + 1) % n], A[i % n], B[j % m]]); i += 1
        else:
            tris.append([A[i % n], B[j % m], B[(j + 1) % m]]); j += 1
    return np.array(tris)


def tube(cx, cy, r0, r1, za, zb, n=40):
    """Closed annular tube between heights za (lower z) and zb."""
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    o = np.c_[cx + r1 * np.cos(t), cy + r1 * np.sin(t)]
    i = np.c_[cx + r0 * np.cos(t), cy + r0 * np.sin(t)]
    f = []
    for k in range(n):
        k1 = (k + 1) % n
        oa, ob, ia, ib = o[k], o[k1], i[k], i[k1]
        f += [[[*oa, za], [*ob, za], [*ob, zb]], [[*oa, za], [*ob, zb], [*oa, zb]],      # outer wall
              [[*ia, za], [*ib, zb], [*ib, za]], [[*ia, za], [*ia, zb], [*ib, zb]],      # inner wall
              [[*oa, zb], [*ob, zb], [*ib, zb]], [[*oa, zb], [*ib, zb], [*ia, zb]],      # end at zb
              [[*oa, za], [*ib, za], [*ob, za]], [[*oa, za], [*ia, za], [*ib, za]]]      # end at za
    return np.array(f)


def bosses_c():
    out = []
    za, zb = z_of(POST_TOP + BOSS_H), z_of(POST_TOP)
    for px, py in b.POSTS:
        t = tube(px, py, BOSS_HOLE_R, BOSS_R, za, zb)
        # tube() faces assume zb above za; flip winding if needed later by volume check
        out.append(t)
        sx, sy = np.sign(px), np.sign(py)
        # webs from the boss into the wall, along x and along y
        # inner wall here is a rounded square, half-size 39.5, exponent 4: end the webs 1 mm into the wall
        xw = 39.5 * (1 - (abs(py) / 39.5) ** 4) ** 0.25 + 1.0
        yw = 39.5 * (1 - (abs(px) / 39.5) ** 4) ** 0.25 + 1.0
        out.append(b.box(*sorted((px, sx * xw)), py - 1.0, py + 1.0, POST_TOP, POST_TOP + BOSS_H))
        out.append(b.box(px - 1.0, px + 1.0, *sorted((py, sy * yw)), POST_TOP, POST_TOP + BOSS_H))
    return out


# ---------------------------------------------------------------- module outlines (plan coords)
def module_outlines():
    m = []
    s = SPS
    m.append(("SPS30", box(s["x0"] + 0.2, s["x1"] - 0.2, s["y0"] + 0.2, s["y1"] - 0.2, COLLAR_H, COLLAR_H + 41.0)))
    pl = MCU["plane"]
    mcu = [box(-2.7, 22.7, pl - 0.8, pl + 0.8, MCU_SEAT, MCU_SEAT + 58.0),
           box(1.2, 19.2, pl + 0.8, pl + 4.0, MCU_SEAT + 33.0, MCU_SEAT + 58.0),     # ESP32 module, antenna at the top
           box(4.5, 12.5, pl + 0.8, pl + 3.8, MCU_SEAT - 1.0, MCU_SEAT + 5.0),       # micro-USB at the bottom end
           box(13.5, 19.5, pl + 0.8, pl + 6.4, MCU_SEAT, MCU_SEAT + 7.5)]            # battery JST at the bottom end
    m.append(("MCU", np.vstack(mcu)))
    for name, v in SENSORS.items():
        x0, x1 = v["cx"] - v["w"] / 2, v["cx"] + v["w"] / 2
        y0, y1 = v["cy"] - v["d"] / 2, v["cy"] + v["d"] / 2
        parts = [box(x0, x1, y0, y1, v["hs"], v["hs"] + 1.6)]
        if name == "SCD41":
            parts.append(box(v["cx"] - 5.05, v["cx"] + 5.05, v["cy"] - 5.05, v["cy"] + 5.05, v["hs"] - 6.5, v["hs"]))
        else:
            parts.append(box(v["cx"] - 1.5, v["cx"] + 1.5, v["cy"] - 1.5, v["cy"] + 1.5, v["hs"] - 1.0, v["hs"]))
        m.append((name, np.vstack(parts)))
    # M8: thread through the plate, nut inside, body inside and outside
    cyl = []
    for (r, za, zb) in ((M8["r"] - 0.1, b.Z_TOP + 12.0, b.Z_BOT - 20.0), (7.0, b.Z_BOT, b.Z_BOT - 2.5)):
        a = np.linspace(0, 2 * np.pi, 33)
        ring = np.c_[M8["x"] + r * np.cos(a), fy(M8["y"]) + r * np.sin(a)]
        for i in range(32):
            p, q = ring[i], ring[i + 1]
            cyl += [[[*p, za], [*q, zb], [*q, za]], [[*p, za], [*p, zb], [*q, zb]],
                    [[M8["x"], fy(M8["y"]), za], [*q, za], [*p, za]], [[M8["x"], fy(M8["y"]), zb], [*p, zb], [*q, zb]]]
    m.append(("M8", np.array(cyl)))
    return m


def oriented(t, lift):
    t = b.rot_x180(t)
    t[..., 2] += lift
    return t


def fix_winding(t):
    vol = np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2])).sum()
    return t if vol > 0 else t[:, [0, 2, 1]]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    plate, feats = build_part_a()
    V, F = b.weld(plate)
    print("Part A plate: %d triangles, open %d, non-manifold %d; %d holder boxes" % (len(plate), *b.edge_stats(F), len(feats)))
    part_a = np.vstack([plate] + feats)
    lift = -b.rot_x180(part_a)[..., 2].min()
    b.save_stl(OUT / "part-a-lolin32.stl", oriented(part_a, lift),
               "Modular Part A (LOLIN32 standing), from AirGradient Outdoor DIY Part A, CC BY-SA 4.0")

    shell, bosses = build_part_c()
    shell = fix_winding(shell)
    V, F = b.weld(shell)
    print("Part C shell: %d triangles, open %d, non-manifold %d; %d boss pieces" % (len(shell), *b.edge_stats(F), len(bosses)))
    bosses = [fix_winding(x) for x in bosses]
    part_c = np.vstack([shell] + bosses)
    # print Part C with its opening on the bed: z flipped back to the file frame, mouth down
    pc = part_c.copy(); pc[..., 2] = pc[..., 2].max() - pc[..., 2]; pc[..., 1] *= -1  # rotate 180 deg about x
    b.save_stl(OUT / "part-c-egg.stl", pc, "Modular Part C (egg top), from AirGradient Outdoor DIY Part C, CC BY-SA 4.0")

    Bt = b.load_stl(b.BASE / "AirGradient Outdoor DIY Bottom Part B.stl")
    mods = module_outlines()
    b.save_stl(OUT / "assembly.stl", oriented(np.vstack([part_a, Bt] + [t for _, t in mods]), lift),
               "Modular assembly: Part A, Part B, module outlines")
    b.save_stl(OUT / "assembly-closed.stl", oriented(np.vstack([part_a, Bt, part_c] + [t for _, t in mods]), lift),
               "Modular assembly with Part C")
    return part_a, part_c, lift, mods


if __name__ == "__main__":
    main()
