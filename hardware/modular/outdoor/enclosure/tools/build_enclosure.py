#!/usr/bin/env python3
"""Build the modular enclosure: Part A for the standing-LOLIN32 layout and an
egg-topped Part C. Part B is AirGradient's (build_holder.py adds the holder holes).

Run from the repository root:

    python3 hardware/modular/outdoor/enclosure/tools/build_enclosure.py

Needs numpy, scipy and matplotlib. Writes, under hardware/modular/outdoor/enclosure/:

    stl/part-a-lolin32.stl        Part A, print with the outer face on the bed
    stl/part-a-lolin32-ribs.stl   the same with ribs across the SPS30 holes (SPS30_RIBS)
    stl/part-c-egg.stl            Part C, print with the opening on the bed
    stl/assembly.stl              Part A + Part B + module outlines
    stl/assembly-closed.stl       the same with Part C

Layout (mm, x/y as on the 1:1 drawing: looking down on the plate from inside,
origin at the plate centre):

    SPS30     standing, inlets/outlet down on a vented collar, x -9.2..32.2
    LOLIN32   standing on its USB end, antenna up, no header pins, board
              plane y = -14.5, ESP32 side toward the SPS30
    SHT45     flat, sensor down, on corner guides (no snap lips), top centre (6.0, 21.9)
    SGP41     flat, sensor down, on corner guides, left
    SCD41     flat, sensor down, on 8.5 mm corner guides, bottom left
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
# As in the indoor enclosure (NO_SNAP / GUIDE_RISE): the flat sensors' corner guides have no snap lips (they
# made fitting and removing the boards hard) and stand GUIDE_RISE above the board's top instead; the boards
# are held with double-sided foam tape on the shelves or a dab of hot glue. SNAP_LIPS = True restores the lips.
SNAP_LIPS = False
GUIDE_RISE = 2.0
WALLS = [(-8.2, 20.2, 10.3, 11.5), (-11.3, -10.1, -5.5, 22.9), (-23.4, -12.2, -6.9, -5.7), (-5.6, -4.4, -31.9, -7.3)]
WALL_H = 12.0
M8 = dict(x=9.9, y=-26.0, r=4.1)
# Vents under the flat sensors (SHT45, SGP41, SCD41), the same grille as under the indoor enclosure's
# SGP41 (hardware/modular/indoor/enclosure, SGP41_GRILLE), centred under each sensor: four L-shaped
# slits round the centre, an inner ring of four corner brackets and an outer ring of four corner
# brackets and four side slits, about 13.6 mm square overall. Slits 1.2 mm wide with round ends, at
# least 1.2 mm of plate between neighbours. VENT_STYLE "slots" gives the earlier three straight slots.
VENT_STYLE = "grille"
# SPS30 vents, as in the indoor enclosure: SPS30_VENTS "ports" stands it right on the plate (no collar), so
# its own face seals the plate round two holes, one per port (its outlet and its inlets, from the
# datasheet's fig. 7, 0.5 mm bigger all round, R1 corners), and its air can't go straight from the outlet
# back to the inlets. Its fixation clip (0.6 mm proud of the face) drops into a third, through-hole vent
# (10.6 x 1.8 mm, R0.5) like the indoor one. Positions in mm along the face from the outlet end and across
# it from the lid; SPS30_OUTLET_END is which end of the opening the outlet is at, SPS30_LID_SIDE which side
# the lid faces. "slots": the earlier 3 mm collar over 11 slots.
SPS30_VENTS = "ports"
SPS30_OUTLET_END = "-x"            # the small outlet hole toward the plate's centre
SPS30_LID_SIDE = "-y"              # lid toward the LOLIN32 ("+y": toward the SHT45)
SPS30_BODY = dict(l=40.6, t=12.2)
SPS30_PORTS = dict(outlet=((2.2, 8.8), (7.2, 10.7)), inlet=((20.4, 35.2), (4.8, 9.55)))
SPS30_FIX_CLIP = dict(d=(5.2, 15.2), depth=1.2, proud=0.6)
SPS30_HOLE = dict(grow=0.5, r=1.0, clip_r=0.5, clip_clr=0.3)
# Part A variant with ribs (stl/part-a-lolin32-ribs.stl): ribs across the SPS30's two holes, flush with
# the outer face, 0.4 mm wide and 0.6 mm thick (the first three layers on the bed), evenly spaced so the
# openings between them are equal: 6 across the inlets hole (1.91 mm openings), 2 across the outlet hole
# (2.27 mm). They keep larger insects and debris out; the holes keep about 1.6 x the SPS30's own slit
# area open. None across the fixation clip's vent.
SPS30_RIBS = dict(w=0.4, t=0.6, n=dict(inlet=6, outlet=2), into=0.4)
GRILLE = dict(w=1.2, gap=1.2, centre=dict(s=1.6, arm=0.6),
              rings=[dict(a=3.8, b=3.8, r=2.5, gaps="sides"),
                     dict(a=6.2, b=6.2, r=4.0, gaps="sides+corners")])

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
    if SPS30_VENTS == "slots":
        out += [box(s["x0"], s["x1"], s["y0"], s["y0"] + COLLAR_W, 0, COLLAR_H),
            box(s["x0"], s["x1"], s["y1"] - COLLAR_W, s["y1"], 0, COLLAR_H),
            box(s["x0"], s["x0"] + COLLAR_W, s["y0"] + COLLAR_W, s["y1"] - COLLAR_W, 0, COLLAR_H),
                box(s["x1"] - COLLAR_W, s["x1"], s["y0"] + COLLAR_W, s["y1"] - COLLAR_W, 0, COLLAR_H)]
    if SPS30_VENTS == "ports":
        # low end stops, so the ports stay over their holes (0.4 mm play each end); the +x one stays inside
        # the rebuilt plate (R_HALF)
        out += [box(s["x0"] - 1.2, s["x0"], s["y0"], s["y1"], 0, 3.0),
                box(s["x1"], b.R_HALF - 0.05, s["y0"], s["y1"], 0, 3.0)]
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
    # flat sensors, sensor side down: four corner guides each (L arms, shelf; snap lips only with SNAP_LIPS)
    for v in SENSORS.values():
        x0, x1 = v["cx"] - v["w"] / 2 - CLR, v["cx"] + v["w"] / 2 + CLR
        y0, y1 = v["cy"] - v["d"] / 2 - CLR, v["cy"] + v["d"] / 2 + CLR
        top = v["hs"] + 1.6 + (1.0 if SNAP_LIPS else GUIDE_RISE)
        for sx, xc in ((-1, x0), (1, x1)):
            for sy, yc in ((-1, y0), (1, y1)):
                xo, yo = xc - sx * ARM_L, yc - sy * ARM_L      # arm ends, toward the board centre
                # arms outside the board outline
                out.append(box(*sorted((xc, xo)), *sorted((yc, yc + sy * ARM_T)), 0, top))
                out.append(box(*sorted((xc, xc + sx * ARM_T)), *sorted((yc + sy * ARM_T, yo)), 0, top))
                # shelf under the board corner
                out.append(box(*sorted((xc, xc - sx * 2.5)), *sorted((yc, yc - sy * 2.5)), 0, v["hs"]))
                if not SNAP_LIPS:
                    continue
                # snap lips over the board edge
                lz0, lz1 = v["hs"] + 1.6 + 0.15, top
                out.append(box(*sorted((xc, xo)), *sorted((yc, yc - sy * LIP)), lz0, lz1))
                out.append(box(*sorted((xc, xc - sx * LIP)), *sorted((yc, yo)), lz0, lz1))
    for w in WALLS:
        out.append(box(w[0], w[1], w[2], w[3], 0, WALL_H))
    return out


def _stroke(points, r):
    """2D round-ended stroke along a polyline (u, v), r = half its width."""
    import manifold3d as m3
    dots = [m3.CrossSection.circle(r, 20).translate([float(u), float(v)]) for u, v in points]
    if len(dots) == 1:
        return dots[0]
    return m3.CrossSection.batch_boolean([m3.CrossSection.batch_hull([p, q]) for p, q in zip(dots, dots[1:])],
                                         m3.OpType.Add)


def _rounded_rect_path(a, b_, r, step=0.25):
    """Points round a rounded rectangle (half sizes a, b_, corner r) with their arc length, and the arc
    lengths of the side middles and corner middles."""
    corners = [(a - r, b_ - r, 0.0), (-(a - r), b_ - r, np.pi / 2), (-(a - r), -(b_ - r), np.pi),
               (a - r, -(b_ - r), 1.5 * np.pi)]
    side_mid = [(a, 0.0), (0.0, b_), (-a, 0.0), (0.0, -b_)]

    def line(p, q):
        n = max(2, int(np.hypot(q[0] - p[0], q[1] - p[1]) / step) + 1)
        return [(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t) for t in np.linspace(0, 1, n)]

    def arc(cu, cv, t0):
        n = max(3, int(r * np.pi / 2 / step) + 1)
        return [(cu + r * np.cos(t), cv + r * np.sin(t)) for t in np.linspace(t0, t0 + np.pi / 2, n)]

    out, start = [], side_mid[0]
    for k, (cu, cv, t0) in enumerate(corners):
        ar = arc(cu, cv, t0)
        out += line(start, ar[0]) + ar + line(ar[-1], side_mid[(k + 1) % 4])
        start = side_mid[(k + 1) % 4]
    P = np.array(out)
    P = P[np.r_[True, np.hypot(*np.diff(P, axis=0).T) > 1e-6]]
    S = np.r_[0.0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    near = lambda q: S[np.argmin(np.hypot(P[:, 0] - q[0], P[:, 1] - q[1]))]
    sides = sorted([0.0] + [near(q) for q in side_mid[1:]])
    cmid = sorted(near((cu + r * np.cos(t0 + np.pi / 4), cv + r * np.sin(t0 + np.pi / 4))) for cu, cv, t0 in corners)
    return P[:-1], S[:-1], S[-1], sides, cmid


def grille_polys(cx, cy):
    """The grille's slits as closed outlines in plan coordinates, centred on (cx, cy)."""
    import manifold3d as m3
    g = GRILLE
    hw = g["w"] / 2
    shapes = []
    c = g["centre"]
    for su in (-1, 1):
        for sv in (-1, 1):
            shapes.append(_stroke([(su * (c["s"] - c["arm"]), sv * c["s"]), (su * c["s"], sv * c["s"]),
                                   (su * c["s"], sv * (c["s"] - c["arm"]))], hw))
    for ring in g["rings"]:
        P, S, total, sides, cmid = _rounded_rect_path(ring["a"], ring["b"], ring["r"])
        gaps = sorted(sides + (cmid if "corners" in ring["gaps"] else []))
        half = (g["gap"] + g["w"]) / 2
        for k, gs in enumerate(gaps):
            ge = gaps[(k + 1) % len(gaps)] + (total if k + 1 == len(gaps) else 0.0)
            a0, a1 = gs + half, ge - half
            sel = [P[i % len(P)] for i in range(len(P) * 2)
                   if a0 <= S[i % len(P)] + (total if i >= len(P) else 0.0) <= a1]
            if sel:
                shapes.append(_stroke(sel, hw))
    sec = m3.CrossSection.batch_boolean(shapes, m3.OpType.Add).translate([cx, cy])
    out = []
    for p in sec.to_polygons():
        p = np.asarray(p)
        keep = [p[0]]
        for q in p[1:]:                            # drop points closer than 0.08 mm to the last one kept
            if np.hypot(*(q - keep[-1])) > 0.08:
                keep.append(q)
        if np.hypot(*(keep[0] - keep[-1])) <= 0.08:
            keep.pop()
        out.append(np.array(keep))
    return out


def sps30_seat():
    """Height of the SPS30's opening face above the plate."""
    return COLLAR_H if SPS30_VENTS == "slots" else 0.0


def sps30_xy(along, across):
    """Plan (x, y) of a point on the SPS30's opening face, along it from the outlet end, across it from the lid."""
    s, B = SPS, SPS30_BODY
    xc, yc = (s["x0"] + s["x1"]) / 2, (s["y0"] + s["y1"]) / 2
    x = xc + (B["l"] / 2 - along) * (1 if SPS30_OUTLET_END == "+x" else -1)
    y = yc + (B["t"] / 2 - across) * (1 if SPS30_LID_SIDE == "+y" else -1)
    return x, y


def rounded_rect(x0, x1, y0, y1, r, n=8):
    """Closed outline of a rounded rectangle, counter-clockwise."""
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -np.pi / 2), (x1 - r, y1 - r, 0.0), (x0 + r, y1 - r, np.pi / 2), (x0 + r, y0 + r, np.pi)):
        for a in np.linspace(a0, a0 + np.pi / 2, n):
            pts.append((cx + r * np.cos(a), cy + r * np.sin(a)))
    return np.array(pts)


def sps30_port_rects():
    """[(name, x0, x1, y0, y1, r)] of the SPS30's plate holes, in plan coordinates."""
    g = SPS30_HOLE
    out = []
    for name, ((a0, a1), (h0, h1)) in SPS30_PORTS.items():
        (xa, ya), (xb, yb) = sps30_xy(a0, h0), sps30_xy(a1, h1)
        out.append((name, min(xa, xb) - g["grow"], max(xa, xb) + g["grow"], min(ya, yb) - g["grow"], max(ya, yb) + g["grow"], g["r"]))
    f, c = SPS30_FIX_CLIP, g["clip_clr"]
    (xa, ya), (xb, yb) = sps30_xy(f["d"][0] - c, -0.2), sps30_xy(f["d"][1] + c, f["depth"] + c)   # up to the side wall
    out.append(("clip", min(xa, xb), max(xa, xb), min(ya, yb), max(ya, yb), g["clip_r"]))
    return out


def raw_box(x0, x1, y0, y1, z0, z1):
    """Closed box in file coordinates, outward normals."""
    v = np.array([[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0],
                  [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]])
    f = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4),
         (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]
    return v[np.array(f)]


def sps30_rib_rects():
    """[(port, x0, x1, y0, y1)] of the ribs across the SPS30's holes, in plan coordinates (each reaches
    SPS30_RIBS["into"] into the plate at both sides of its hole)."""
    g = SPS30_RIBS
    out = []
    for port, x0, x1, y0, y1, r in sps30_port_rects():
        k = g["n"].get(port, 0)
        if not k:
            continue
        gap = (x1 - x0 - k * g["w"]) / (k + 1)
        assert gap > r, f"{port}: first rib inside the hole's corner radius"
        for i in range(k):
            xa = x0 + gap * (i + 1) + g["w"] * i
            out.append((port, xa, xa + g["w"], y0 - g["into"], y1 + g["into"]))
    return out


def sps30_ribs():
    """The ribs as closed boxes, from the outer face (b.Z_TOP) SPS30_RIBS["t"] into the plate."""
    t = SPS30_RIBS["t"]
    out = []
    for _, x0, x1, y0, y1 in sps30_rib_rects():
        ya, yb = sorted((fy(y0), fy(y1)))
        out.append(raw_box(x0, x1, ya, yb, b.Z_TOP - t, b.Z_TOP))
    return out


def holes():
    holes = []
    s = SPS
    xa, xb = s["x0"] + COLLAR_W + 0.8, s["x1"] - COLLAR_W - 0.8
    n = 11 if SPS30_VENTS == "slots" else 0
    for _, x0, x1, y0, y1, r in (sps30_port_rects() if SPS30_VENTS == "ports" else []):
        o = rounded_rect(x0, x1, y0, y1, r)
        holes.append(np.c_[o[:, 0], fy(o[:, 1])])
    for i in range(n):
        xc = xa + 1.0 + i * (xb - xa - 2.0) / (n - 1)
        holes.append(rect_hole(xc - 1.0, xc + 1.0, s["y0"] + COLLAR_W + 0.6, s["y1"] - COLLAR_W - 0.6))
    for v in SENSORS.values():
        if VENT_STYLE == "grille":
            holes += [np.c_[p[:, 0], fy(p[:, 1])] for p in grille_polys(v["cx"], v["cy"])]
            continue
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
    m.append(("SPS30", box(s["x0"] + 0.2, s["x1"] - 0.2, s["y0"] + 0.2, s["y1"] - 0.2, max(sps30_seat(), 0.01), sps30_seat() + 41.0)))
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
    if SPS30_VENTS == "ports":
        ribs = sps30_ribs()
        print("Part A with ribs: %d ribs across the SPS30 holes" % len(ribs))
        b.save_stl(OUT / "part-a-lolin32-ribs.stl", oriented(np.vstack([part_a] + ribs), lift),
                   "Modular Part A, ribs across the SPS30 holes, from AirGradient Outdoor DIY Part A, CC BY-SA 4.0")

    shell, bosses = build_part_c()
    shell = fix_winding(shell)
    V, F = b.weld(shell)
    print("Part C shell: %d triangles, open %d, non-manifold %d; %d boss pieces" % (len(shell), *b.edge_stats(F), len(bosses)))
    bosses = [fix_winding(x) for x in bosses]
    part_c = np.vstack([shell] + bosses)
    # print Part C with its opening on the bed: z flipped back to the file frame, mouth down
    pc = part_c.copy(); pc[..., 2] = pc[..., 2].max() - pc[..., 2]; pc[..., 1] *= -1  # rotate 180 deg about x
    b.save_stl(OUT / "part-c-egg.stl", pc, "Modular Part C (egg top), from AirGradient Outdoor DIY Part C, CC BY-SA 4.0")

    import build_holder  # Part B as printed: M4 holes and the notch filled (build_holder imports this module)
    Bt = build_holder.part_b(b.load_stl(b.BASE / "AirGradient Outdoor DIY Bottom Part B.stl"))
    mods = module_outlines()
    b.save_stl(OUT / "assembly.stl", oriented(np.vstack([part_a, Bt] + [t for _, t in mods]), lift),
               "Modular assembly: Part A, Part B, module outlines")
    b.save_stl(OUT / "assembly-closed.stl", oriented(np.vstack([part_a, Bt, part_c] + [t for _, t in mods]), lift),
               "Modular assembly with Part C")
    return part_a, part_c, lift, mods


if __name__ == "__main__":
    main()
