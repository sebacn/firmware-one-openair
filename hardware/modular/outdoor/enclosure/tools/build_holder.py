#!/usr/bin/env python3
"""Wall holders for the enclosure, and Part B with three M4 holes for them.

Run from the repository root:

    python3 hardware/modular/outdoor/enclosure/tools/build_holder.py

Coordinates are the shared assembly frame of the base STLs: +z points down
when the enclosure hangs (dome up), Part B's bottom edge is at z = 22, and
the existing screw hole of Part B is on the -x side. The new holes and the
holder are on the +x side.

The holder is one piece:
- a U channel that Part B's bottom rim drops into: an outer leg, an inner
  leg inside the skirt, and a base under the rim. Both legs follow Part B's
  wall. Two M4 screws go through the outer leg, Part B and the inner leg,
  with nuts on the inside;
- a horizontal arm, 100 mm from Part B's outer face to the wall;
- a wall flange going down from the arm, with two M5 holes, and a gusset;
- a stiffening rib under the arm along its whole length, with a V cross
  section (45 degree flanks) and a rounded bottom edge, so the part still
  prints on its side; its end at the U channel curves up into the arm.
The wall flange has rounded bottom corners.

It also writes stl/holder-wall-slim.stl: the same holder with its arm cut on both sides (SLIM).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy.interpolate import RegularGridInterpolator
from scipy.spatial import Delaunay

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_enclosure as v  # noqa: E402
import meshlib as b  # noqa: E402

OUT = b.STL

# Part B holes (+x side)
HOLE_Y = 12.0          # two holes at y = +-12 (24 mm apart)
HOLE_Z = 17.5          # 4.5 mm above Part B's bottom edge (z = 22)
M4_R = 2.15            # 4.3 mm clearance hole
B_BOTTOM = 22.0

# Holder
CLR = 0.3              # gap between the U and Part B's wall, each side
LEG_T = 4.0
BASE_T = 5.0           # base of the U and the arm
HALF_W = 22.0          # holder is 44 mm wide (y = +-22)
OUTER_TOP = 13.0       # Part C's edge and Part B's outer step end above this
INNER_TOP = 14.0       # Part B's inside lip ends at about z = 13.5
ARM_L = 100.0          # Part B outer face to the wall
FLANGE_T = 5.0
FLANGE_H = 40.0        # wall flange, from the top of the arm down
FLANGE_HALF_W = 22.0
M5_R = 2.75            # 5.5 mm clearance hole
M5_Y = 14.0            # two M5 holes 28 mm apart
M5_DOWN = 27.0         # hole centres 27 mm below the top of the arm
HOLE_YS = (-HOLE_Y, HOLE_Y)   # the holder's M4 holes (Part B) and M5 holes (wall); narrow_holder() changes them
M5_YS = (-M5_Y, M5_Y)
# Narrow holder (stl/holder-wall-narrow.stl): the same holder NARROW_W wide throughout (U channel, arm,
# gusset, wall flange; the rib is unchanged), with one M4 and one M5 hole on the centre line. Part B gets a
# third M4 hole at y = 0 for it, so one Part B fits every holder.
NARROW_W = 25.0
PART_B_HOLE_YS = (-HOLE_Y, 0.0, HOLE_Y)
GUSSET = 12.0          # full-width gusset under the arm, clear of the M5 screw heads
GUSSET_HALF_T = HALF_W  # full width, so it prints on its side without support
RIB_D = 9.25           # sharp-V depth; with the R3 tip the rib is 8 mm deep below the arm
RIB_HALF_W = 9.25       # half width at the arm; 45 deg flanks print on the side without support
RIB_TIP_R = 3.0        # rounded bottom edge of the rib
RIB_END_R = 15.0       # the rib's end at the U channel curves up into the arm
FLANGE_R = 6.0         # rounded bottom corners of the wall flange
CURVED_BASE_END = True  # the U base's end under the inner leg follows that leg's curve (no straight ledge)
BASE_END_R = 2.0       # ...and its bottom edge is rounded
# Part B's bottom edge is rounded off on both sides from about z 21.25 down. The legs' faces toward Part B
# follow that, but their other faces (the inner leg's inside, the outer leg's outside) are kept straight
# below LEG_STRAIGHT_Z, so they meet the base without a notch at their roots.
LEG_STRAIGHT_Z = 21.0
LEG_TOP_R = 2.0        # the legs' top edges on those outer faces are rounded
# Slim holder (stl/holder-wall-slim.stl, the original holder-wall.stl stays): the arm cut on both sides to
# SLIM["half"] * 2 wide between the U channel and the gusset, from x0 to x1, with R curves into the full
# width at both ends. The rib under the arm (RIB_HALF_W) is untouched. Printed on its side like the
# original, the cut part of the arm starts 10 mm above the bed: it needs supports there.
SLIM = dict(x0=50.0, x1=118.0, half=12.0, r=8.0)   # with 45-degree chamfers at the cut's ends, tangent to the R curves


def load_b():
    return b.load_stl(b.BASE / "AirGradient Outdoor DIY Bottom Part B.stl")


# ----------------------------------------------------------------- Part B wall

def x_hits(T, y, z):
    """x of every crossing of the line (y, z) along x with triangles T."""
    a, bb, c = T[:, 0], T[:, 1], T[:, 2]

    def cr(p, q, r):
        return (q[..., 1] - p[..., 1]) * (r[..., 2] - p[..., 2]) - (q[..., 2] - p[..., 2]) * (r[..., 1] - p[..., 1])

    P = np.array([0.0, y, z])
    with np.errstate(divide="ignore", invalid="ignore"):
        d = cr(a, bb, c)
        w0 = cr(P, bb, c) / d
        w1 = cr(a, P, c) / d
        w2 = 1 - w0 - w1
    m = (w0 >= 0) & (w1 >= 0) & (w2 >= 0) & (np.abs(d) > 1e-12)
    return np.sort(w0[m] * a[m, 0] + w1[m] * bb[m, 0] + w2[m] * c[m, 0])


def wall_surfaces(Bt):
    """Interpolators for Part B's +x wall: inner x(y, z) and outer x(y, z)."""
    sel = Bt[Bt[..., 0].max(1) > 25]
    ys = np.arange(-HALF_W - 1, HALF_W + 1.01, 0.5)
    zs = np.arange(OUTER_TOP - 0.5, B_BOTTOM + 0.01, 0.25)
    inner = np.zeros((len(ys), len(zs)))
    outer = np.zeros_like(inner)
    for i, y in enumerate(ys):
        for j, z in enumerate(zs):
            h = x_hits(sel, y, min(z, B_BOTTOM - 0.05))
            h = h[h > 25]
            inner[i, j], outer[i, j] = h.min(), h.max()
    kw = dict(bounds_error=False, fill_value=None)
    return (RegularGridInterpolator((ys, zs), inner, **kw),
            RegularGridInterpolator((ys, zs), outer, **kw))


# ------------------------------------------------------------- Part B holes

def circle(yc, zc, r, n=36):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return np.c_[yc + r * np.cos(t), zc + r * np.sin(t)]


def interp_x(tris, pts):
    """x on the surface `tris` (projected on y, z) at 2D points `pts`."""
    out = np.full(len(pts), np.nan)
    A, B_, C = tris[:, 0, 1:], tris[:, 1, 1:], tris[:, 2, 1:]
    for k, p in enumerate(pts):
        v0, v1, v2 = B_ - A, C - A, p - A
        den = v0[:, 0] * v1[:, 1] - v1[:, 0] * v0[:, 1]
        with np.errstate(divide="ignore", invalid="ignore"):
            s = (v2[:, 0] * v1[:, 1] - v1[:, 0] * v2[:, 1]) / den
            t = (v0[:, 0] * v2[:, 1] - v2[:, 0] * v0[:, 1]) / den
        m = (s >= -1e-7) & (t >= -1e-7) & (s + t <= 1 + 1e-7) & (np.abs(den) > 1e-12)
        i = np.flatnonzero(m)[0]
        out[k] = tris[i, 0, 0] + s[i] * (tris[i, 1, 0] - tris[i, 0, 0]) + t[i] * (tris[i, 2, 0] - tris[i, 0, 0])
    return out


def drill_b(Bt, centres, r=M4_R, half=3.4):
    """Drill holes along x through Part B's +x wall at (y, z) centres."""
    for yc, zc in centres:
        for axis, c in ((1, yc - half), (1, yc + half), (2, zc - half), (2, zc + half)):
            Bt = b.split_by_line(Bt, axis, c)
    V, F = b.weld(Bt, dec=6)
    F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
    C = V[F].mean(1)
    N = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    drop = np.zeros(len(F), bool)
    new = []
    for yc, zc in centres:
        sq = (np.abs(C[:, 1] - yc) < half) & (np.abs(C[:, 2] - zc) < half) & (C[:, 0] > 25)
        faces = {"outer": sq & (N[:, 0] > 0.5), "inner": sq & (N[:, 0] < -0.5)}
        if (faces["outer"] | faces["inner"]).sum() != sq.sum():
            raise RuntimeError("unexpected faces inside the hole square")
        circ = circle(yc, zc, r)
        xs = {}
        for side, m in faces.items():
            sub = F[m]
            loops = b.boundary_loops(sub)
            if len(loops) != 1:
                raise RuntimeError(f"{side} face: {len(loops)} boundary loops")
            loop = loops[0]
            L2 = V[loop][:, 1:]
            if b.signed_area(L2) < 0:
                loop, L2 = loop[::-1], L2[::-1]
            P, T, split, nb = b.triangulate_region(L2, [circ[::-1]], maxlen=1e9, grid=100.0)
            if any(split.values()):
                raise RuntimeError("boundary edges were split")
            x = np.empty(len(P))
            x[:len(loop)] = V[loop, 0]
            x[len(loop):] = interp_x(V[sub], P[len(loop):])
            P3 = np.c_[x, P]
            tri = P3[T]          # counter-clockwise in (y, z): normal +x
            new.append(tri if side == "outer" else tri[:, [0, 2, 1]])
            xs[side] = x[len(loop):len(loop) + len(circ)][::-1]  # circle in its original order
            drop |= m
        # hole wall: normals toward the hole axis
        n = len(circ)
        for k in range(n):
            k1 = (k + 1) % n
            po = [xs["outer"][k], *circ[k]], [xs["outer"][k1], *circ[k1]]
            pi = [xs["inner"][k], *circ[k]], [xs["inner"][k1], *circ[k1]]
            quad = np.array([[po[0], pi[0], pi[1]], [po[0], pi[1], po[1]]])
            nn = np.cross(quad[0, 1] - quad[0, 0], quad[0, 2] - quad[0, 0])
            mid = quad[0].mean(0)
            if nn[1:] @ (np.array([yc, zc]) - mid[1:]) < 0:
                quad = quad[:, [0, 2, 1]]
            new.append(quad)
    return np.vstack([V[F[~drop]]] + new)


# ------------------------------------------------------------------ holder

def plate(xa, xb, y0, y1, z0, z1, holes=(), maxlen=1.0, outline=None):
    """Closed plate over the (y, z) rectangle with round holes along x.

    xa, xb: functions (y, z) -> x of its two faces, xa < xb everywhere.
    outline: optional counter-clockwise (y, z) polygon instead of the rectangle.
    """
    rect = np.array([[y0, z0], [y1, z0], [y1, z1], [y0, z1]], float) if outline is None else np.asarray(outline, float)
    hl = [circle(yc, zc, r)[::-1] for yc, zc, r in holes]
    P, T, split, nb = b.triangulate_region(rect, hl, maxlen=maxlen, grid=maxlen)
    e1, e2 = P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]
    T = T[np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) > 1e-9]   # drop flat slivers on the boundary
    lo, hi = xa(P), xb(P)
    A = np.c_[lo, P]
    B_ = np.c_[hi, P]
    tris = [B_[T], A[T][:, [0, 2, 1]]]
    # side walls: boundary loops in order (outer counter-clockwise, holes clockwise)
    start = 0
    loops = []
    for L in [rect] + hl:
        cnt = len(L) + sum(len(split.get((len(loops), i), [])) for i in range(len(L)))
        loops.append(list(range(start, start + cnt)))
        start += cnt
    for loop in loops:
        for i in range(len(loop)):
            p, q = loop[i], loop[(i + 1) % len(loop)]
            # region on the left of p->q; wall faces to the right
            quad = np.array([[A[p], A[q], B_[q]], [A[p], B_[q], B_[p]]])
            d = P[q] - P[p]
            right = np.array([d[1], -d[0]])
            nn = np.cross(quad[0, 1] - quad[0, 0], quad[0, 2] - quad[0, 0])
            if nn[1:] @ right < 0:
                quad = quad[:, [0, 2, 1]]
            tris.append(quad)
    return np.vstack(tris)


def cube(x0, x1, y0, y1, z0, z1):
    V = np.array([[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0],
                  [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]])
    f = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4),
         (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]
    return v.fix_winding(V[np.array(f)])


def prism_xz(poly, y0, y1):
    """Prism of a convex (x, z) polygon between y0 and y1."""
    n = len(poly)
    a = np.c_[poly[:, 0], np.full(n, y0), poly[:, 1]]
    c = np.c_[poly[:, 0], np.full(n, y1), poly[:, 1]]
    t = [[a[0], a[i], a[i + 1]] for i in range(1, n - 1)] + [[c[0], c[i + 1], c[i]] for i in range(1, n - 1)]
    for i in range(n):
        j = (i + 1) % n
        t += [[a[i], c[i], c[j]], [a[i], c[j], a[j]]]
    t = np.array(t)
    return v.fix_winding(t)


def prism_x(poly, x0, x1):
    """Prism of a convex (y, z) polygon between x0 and x1."""
    n = len(poly)
    a = np.c_[np.full(n, x0), poly]
    c = np.c_[np.full(n, x1), poly]
    t = [[a[0], a[i], a[i + 1]] for i in range(1, n - 1)] + [[c[0], c[i + 1], c[i]] for i in range(1, n - 1)]
    for i in range(n):
        j = (i + 1) % n
        t += [[a[i], c[i], c[j]], [a[i], c[j], a[j]]]
    return v.fix_winding(np.array(t))


def flange_outline(n=10):
    """Wall flange in (y, z), counter-clockwise, bottom corners rounded."""
    y0, y1 = -FLANGE_HALF_W, FLANGE_HALF_W
    z0 = B_BOTTOM + CLR
    z1 = z0 + FLANGE_H
    r = FLANGE_R
    a = np.linspace(0, np.pi / 2, n)
    c1 = np.c_[y1 - r + r * np.cos(a), z1 - r + r * np.sin(a)]
    c2 = np.c_[y0 + r + r * np.cos(a + np.pi / 2), z1 - r + r * np.sin(a + np.pi / 2)]
    return np.vstack([[[y0, z0], [y1, z0]], c1, c2])


def rib_section(zr, ov, n=12):
    """V section with a rounded tip, (y, z) with z measured down from the arm (zr)."""
    w, d, r = RIB_HALF_W, RIB_D, RIB_TIP_R
    cz = d - r * np.sqrt(2)
    t = np.linspace(np.pi / 4, 3 * np.pi / 4, n)
    arc = np.c_[r * np.cos(t), cz + r * np.sin(t)]
    pts = np.vstack([[[-(w + ov), -ov], [w + ov, -ov]], arc])
    return pts[:, 0], zr + pts[:, 1], zr - ov


def rib_solid(x0, x1, zr, ov, n_end=12):
    """Rib along x; its depth eases from zero at x0 to full over RIB_END_R."""
    y, z, ztop = rib_section(zr, ov)
    xs = np.r_[x0 + RIB_END_R * (1 - np.cos(np.linspace(0, np.pi / 2, n_end))), x1]
    secs = []
    for x in xs:
        u = min((x - x0) / RIB_END_R, 1.0)
        sc = max(np.sqrt(max(1 - (1 - u) ** 2, 0.0)), 0.04)
        secs.append(np.c_[np.full(len(y), x), y, ztop + (z - ztop) * sc])
    m = len(y)
    t = []
    for A, B_ in zip(secs, secs[1:]):
        for i in range(m):
            j = (i + 1) % m
            t += [[A[i], B_[i], B_[j]], [A[i], B_[j], A[j]]]
    for S, flip in ((secs[0], False), (secs[-1], True)):
        for i in range(1, m - 1):
            f = [S[0], S[i], S[i + 1]]
            t.append(f[::-1] if flip else f)
    t = np.array(t)
    # make every face point outward: test against the solid's centre line
    return v.fix_winding(t)


def build_holder(Bt):
    inner, outer = wall_surfaces(Bt)

    def f(interp, off):
        return lambda P: interp(np.asarray(P)) + off

    zb = B_BOTTOM + CLR                     # top of the U base
    holes = [(y, HOLE_Z, M4_R) for y in HOLE_YS]
    ov = 0.4                                # legs run into the base, for the slicer to merge
    def straight(interp, off, top, sign):
        """Offset face that stops following Part B below LEG_STRAIGHT_Z, with its top edge (z = top) rounded
        by LEG_TOP_R; sign is the direction the rounding moves the face (toward the leg's middle)."""
        r = LEG_TOP_R

        def face(P):
            P = np.asarray(P)
            x = interp(np.c_[P[:, 0], np.minimum(P[:, 1], LEG_STRAIGHT_Z)]) + off
            d = np.clip(top + r - P[:, 1], 0.0, r)                      # into the rounded edge
            return x + sign * (r - np.sqrt(np.maximum(r * r - d * d, 0.0)))
        return face

    leg_out = plate(f(outer, CLR), straight(outer, CLR + LEG_T, OUTER_TOP, -1.0), -HALF_W, HALF_W, OUTER_TOP, zb + ov,
                    holes, maxlen=0.35)
    leg_in = plate(straight(inner, -CLR - LEG_T, INNER_TOP, 1.0), f(inner, -CLR), -HALF_W, HALF_W, INNER_TOP, zb + ov,
                   holes, maxlen=0.35)
    x_in = min(leg_in[..., 0].min(), 1e9)
    zs = np.linspace(OUTER_TOP + 0.5, B_BOTTOM - 0.05, 40)
    face = float(outer(np.c_[np.zeros_like(zs), zs]).max())   # Part B's outer face at y = 0, furthest out
    x_wall = face + ARM_L
    if CURVED_BASE_END:
        # the base starts flush with the inner leg's inside face at its bottom edge, so its end follows the
        # same curve as the legs instead of standing out as a straight ledge
        z_leg = LEG_STRAIGHT_Z                 # the inner leg's inside face, straight from here down
        r_e, z_bot = BASE_END_R, zb + BASE_T

        def curve(y):
            return inner(np.c_[y, np.full(len(y), z_leg)]) - CLR - LEG_T

        def base_x0(P):
            P = np.asarray(P)
            dz = np.clip(P[:, 1] - (z_bot - r_e), 0.0, r_e)           # into the rounded bottom edge
            return curve(P[:, 0]) + r_e - np.sqrt(np.maximum(r_e * r_e - dz * dz, 0.0))

        base_arm = v.fix_winding(plate(base_x0, lambda P: np.full(len(P), x_wall), -HALF_W, HALF_W, zb, z_bot,
                                       maxlen=0.25))
        yy = np.linspace(-RIB_HALF_W - ov, RIB_HALF_W + ov, 25)
        x_rib = float(curve(yy).max()) + r_e          # the rib starts behind the rounded edge
    else:
        base_arm = cube(x_in, x_wall, -HALF_W, HALF_W, zb, zb + BASE_T)
        x_rib = x_in
    flange_holes = [(y, zb + M5_DOWN, M5_R) for y in M5_YS]
    flange = plate(lambda P: np.full(len(P), x_wall - FLANGE_T), lambda P: np.full(len(P), x_wall),
                   -FLANGE_HALF_W, FLANGE_HALF_W, zb, zb + FLANGE_H, flange_holes, outline=flange_outline())
    g = np.array([[x_wall - FLANGE_T + ov, zb + BASE_T - ov], [x_wall - FLANGE_T - GUSSET, zb + BASE_T - ov],
                  [x_wall - FLANGE_T + ov, zb + BASE_T + GUSSET]])
    gusset = prism_xz(g, -GUSSET_HALF_T, GUSSET_HALF_T)
    zr = zb + BASE_T
    rib = rib_solid(x_rib, x_wall - FLANGE_T + ov, zr, ov)
    parts = [v.fix_winding(leg_out), v.fix_winding(leg_in), base_arm, v.fix_winding(flange), gusset, rib]
    info = dict(x_wall=x_wall, face=face, x_in=x_in, zb=zb, x_rib=x_rib)
    return parts, info


def to_manifold(t):
    import manifold3d as m3
    V, F = b.weld(v.fix_winding(t), dec=5)
    return m3.Manifold(m3.Mesh(vert_properties=np.asarray(V, np.float32), tri_verts=np.asarray(F, np.uint32)))


def slim_holder(parts):
    """The holder's pieces with the arm cut on both sides (SLIM). Like the original, the pieces stay
    separate closed solids that overlap, for the slicer to merge; only the ones the cut reaches change."""
    import manifold3d as m3
    g, r = SLIM, SLIM["r"]
    side = m3.CrossSection.batch_hull([m3.CrossSection.circle(r, 64).translate([g["x0"] + r, g["half"] + r]),
                                       m3.CrossSection.circle(r, 64).translate([g["x1"] - r, g["half"] + r]),
                                       m3.CrossSection.square([g["x1"] - g["x0"], 1.0]).translate([g["x0"], HALF_W + 5.0])])
    # 45-degree chamfers at both ends instead of square outside corners: each runs from the arm's full-width
    # edge straight into the R curve, tangent to it, so the cut ends as a chamfer plus a short arc
    c = HALF_W - g["half"] - 2 * r + r * np.sqrt(2)                # chamfer leg along the edge (5.3 mm)
    for xe, sx in ((g["x0"], -1), (g["x1"], 1)):
        cx, cy = xe - sx * r, g["half"] + r                         # centre of that end's R curve
        tx, ty = cx + sx * r / np.sqrt(2), cy - r / np.sqrt(2)      # where the chamfer meets the curve
        pts = [(xe + sx * (c + 0.5), HALF_W + 0.5), (tx, ty), (cx, cy), (cx, HALF_W + 0.5)]
        area = sum(pts[k][0] * pts[(k + 1) % 4][1] - pts[(k + 1) % 4][0] * pts[k][1] for k in range(4))
        side = side + m3.CrossSection([pts if area > 0 else pts[::-1]])
    cut = side.extrude(100.0).translate([0, 0, -10.0])
    cut = cut + cut.mirror([0, 1, 0])
    out = []
    for p in parts:
        m = to_manifold(p)
        if (m ^ cut).volume() < 1e-6:
            out.append(p)
            continue
        m = m - cut
        if m.status() != m3.Error.NoError:
            raise RuntimeError(f"slim holder: {m.status()}")
        mesh = m.to_mesh()
        V = np.asarray(mesh.vert_properties)[:, :3].astype(float)
        out.append(V[np.asarray(mesh.tri_verts)])
    return out


# Split slim holder (stl/holder-wall-slim-half-a.stl and -half-b.stl; holder-wall-slim.stl stays): the slim
# holder cut lengthwise at y = 0. Every piece crosses that plane, so each half prints on its cut face without
# supports. The halves are lined up with 1.75 mm filament pins in SPLIT_PIN_R holes, SPLIT_PIN_D deep each
# side, at (x, depth below the arm's top), and glued.
SPLIT_PINS = [(46.0, 2.5), (84.0, 6.0), (128.0, 2.5), (138.0, 35.0)]
SPLIT_PIN_R = 1.0
SPLIT_PIN_D = 6.0


def split_slim(slim_parts, zb):
    """Cut each slim holder piece at y = 0; returns (half A pieces, y <= 0; half B pieces, y >= 0)."""
    import manifold3d as m3
    pins = [m3.Manifold.cylinder(2 * SPLIT_PIN_D, SPLIT_PIN_R, SPLIT_PIN_R, 32).rotate([90, 0, 0])
            .translate([x, SPLIT_PIN_D, zb + d]) for x, d in SPLIT_PINS]
    halves = ([], [])
    for p in slim_parts:
        M = to_manifold(p)
        for pin in pins:
            M = M - pin
        for k, y0 in enumerate((-30.0, 0.0)):
            H = M ^ m3.Manifold.cube([400.0, 30.0, 300.0]).translate([-100.0, y0, -100.0])
            if H.volume() < 1e-6:
                continue
            r = H.to_mesh()
            V = np.asarray(r.vert_properties)[:, :3].astype(float)
            halves[k].append(V[np.asarray(r.tri_verts)])
    return halves


def narrow_holder(Bt):
    """The holder NARROW_W wide, with its M4 and M5 holes on the centre line: (parts, info)."""
    g = globals()
    keep = {k: g[k] for k in ("HALF_W", "FLANGE_HALF_W", "GUSSET_HALF_T", "HOLE_YS", "M5_YS")}
    g.update(HALF_W=NARROW_W / 2, FLANGE_HALF_W=NARROW_W / 2, GUSSET_HALF_T=NARROW_W / 2,
             HOLE_YS=(0.0,), M5_YS=(0.0,))
    try:
        return build_holder(Bt)
    finally:
        g.update(keep)


def check_closed(name, t):
    V, F = b.weld(t, dec=5)
    o, nm = b.edge_stats(F)
    vol = np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() / 6
    print(f"{name}: {len(t)} triangles, open {o}, non-manifold {nm}, volume {vol / 1000:.2f} cm3")
    return o == 0 and nm == 0 and vol > 0


# ------------------------------------------------------- Part B notch filled
# AirGradient's Part B has its upper edge (the tongue that goes into Part C) 2.7 mm lower, without its inner
# ledge, over about 21 mm on the -x side (y -27.5 to -6.5 here). Nothing in the modular build needs it, so it
# is filled with a mirrored copy (y -> -y) of the same wall from the other end of that side. Where the ledge
# would meet Part A's features (the SGP41's corner guide), it is cut back with NOTCH_FILL["clr"] clearance.
# The fill is a separate closed solid overlapping Part B (a boolean union leaves near-coincident faces),
# for the slicer to merge, like Part A's holders; Part B's own triangles stay AirGradient's.
NOTCH_FILL = dict(x=(-42.0, -30.0), y=(-27.8, -6.2), z=(-5.0, -0.8), clr=0.3)


def fill_notch(Bt):
    import manifold3d as m3
    g = NOTCH_FILL
    M = to_manifold(Bt)
    lo = np.array([g["x"][0], g["y"][0], g["z"][0]])
    hi = np.array([g["x"][1], g["y"][1], g["z"][1]])
    box = m3.Manifold.cube(list(hi - lo)).translate(list(lo))
    add = M.mirror([0, 1, 0]) ^ box
    _, feats = v.build_part_a()
    for f in feats:                                   # keep clear of Part A's features
        f = np.asarray(f).reshape(-1, 3)
        flo, fhi = f.min(0) - g["clr"], f.max(0) + g["clr"]
        if np.all(fhi > lo) and np.all(flo < hi):
            add = add - m3.Manifold.cube(list(fhi - flo)).translate(list(flo))
    r = add.to_mesh()
    V = np.asarray(r.vert_properties)[:, :3].astype(float)
    return V[np.asarray(r.tri_verts)]


def part_b_pieces(Bt):
    """Part B with the M4 holes for the wall holders, and the notch fill (separate, overlapping)."""
    Bh = drill_b(Bt, [(y, HOLE_Z) for y in PART_B_HOLE_YS])
    return Bh, fill_notch(Bh)


def part_b(Bt):
    return np.vstack(part_b_pieces(Bt))


def main():
    Bt = load_b()
    Bh, fill = part_b_pieces(Bt)
    ok = check_closed("Part B with M4 holes", Bh)
    ok &= check_closed("Part B notch fill", fill)
    Bh = np.vstack([Bh, fill])
    parts, info = build_holder(Bt)
    for n, p in zip(["outer leg", "inner leg", "base and arm", "wall flange", "gusset", "rib"], parts):
        ok &= check_closed(n, p)
    print("wall at x = %.2f (Part B face %.2f), inner leg from x = %.2f" % (info["x_wall"], info["face"], info["x_in"]))
    holder = np.vstack(parts)

    plate_a, feats = v.build_part_a()
    part_a = np.vstack([plate_a] + feats)
    lift = -b.rot_x180(part_a)[..., 2].min()
    b.save_stl(OUT / "part-b-holder-holes.stl", v.oriented(Bh, lift),
               "Part B with 3x M4 holes for the wall holders, notch filled, from AirGradient Outdoor DIY Part B, CC BY-SA 4.0")
    # print on its side: the y = -22 face on the bed
    hp = holder.copy()
    hp = np.stack([hp[..., 0], hp[..., 2], hp[..., 1]], -1)   # (x, y, z) -> (x, z, y): mirror, so flip faces
    hp = hp[:, [0, 2, 1]]
    hp_min = hp.reshape(-1, 3).min(0)
    hp = hp - hp_min
    b.save_stl(OUT / "holder-wall.stl", hp, "Wall holder for the modular enclosure, print on its side")
    slim_parts = slim_holder(parts)
    for n, p in zip(["slim: outer leg", "inner leg", "base and arm", "wall flange", "gusset", "rib"], slim_parts):
        ok &= check_closed(n, p)
    slim = np.vstack(slim_parts)
    sp = np.stack([slim[..., 0], slim[..., 2], slim[..., 1]], -1)[:, [0, 2, 1]]
    sp[..., 0] -= hp_min[0]
    sp[..., 1] -= hp_min[1]
    sp[..., 2] -= hp_min[2]
    b.save_stl(OUT / "holder-wall-slim.stl", sp,
               "Slim wall holder (arm cut on both sides), print on its side with supports under the arm")
    narrow, _ = narrow_holder(Bt)
    for n, p in zip(["narrow: outer leg", "inner leg", "base and arm", "wall flange", "gusset", "rib"], narrow):
        ok &= check_closed(n, p)
    nt = np.vstack(narrow)
    nt = np.stack([nt[..., 0], nt[..., 2], nt[..., 1]], -1)[:, [0, 2, 1]]   # on its side, like holder-wall.stl
    nt = nt - nt.reshape(-1, 3).min(0)
    b.save_stl(OUT / "holder-wall-narrow.stl", nt,
               "Narrow wall holder, 25 mm wide, one M4 and one M5 on the centre line; print on its side")
    half_a, half_b = split_slim(slim_parts, info["zb"])
    for name, pieces, s in (("holder-wall-slim-half-a.stl", half_a, -1), ("holder-wall-slim-half-b.stl", half_b, 1)):
        for k, p in enumerate(pieces):
            ok &= check_closed(f"{name} piece {k}", p)
        t = np.vstack(pieces)
        t = np.stack([t[..., 0], t[..., 2], s * t[..., 1]], -1)    # the cut face (y = 0) on the bed
        if s > 0:
            t = t[:, [0, 2, 1]]                                      # (x, z, y) is a mirror: flip faces
        t = t - t.reshape(-1, 3).min(0)
        b.save_stl(OUT / name, t, "Slim wall holder, one half: print on its cut face, no supports")
    shell, bosses = v.build_part_c()
    part_c = np.vstack([v.fix_winding(shell)] + [v.fix_winding(x) for x in bosses])
    b.save_stl(OUT / "assembly-wall.stl", v.oriented(np.vstack([part_a, Bh, part_c, holder]), lift),
               "Modular enclosure on its wall holder")
    if not ok:
        raise SystemExit("mesh check failed")
    return Bh, holder, info, lift


if __name__ == "__main__":
    main()
