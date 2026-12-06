#!/usr/bin/env python3
"""Build the modular Part A from AirGradient's Outdoor DIY Bottom Part A.

Run from the repository root:

    python3 hardware/modular/enclosure/tools/build_part_a.py

Needs numpy, scipy and matplotlib. Writes, under hardware/modular/enclosure/:

    modular/part-a-modular-lolin32-s3.stl   Part A for the LOLIN32 / ESP32-S3 boards
    modular/part-a-modular-s2-mini.stl      Part A for the LOLIN S2 Mini
    assembly/assembly-lolin32-s3.stl        Part A + Part B + module outlines
    assembly/assembly-s2-mini.stl           same, S2 Mini
    assembly/assembly-closed-lolin32-s3.stl adds Part C, for a fit check

How Part A is changed:

* Every original triangle outside |x|, |y| <= 32.8 mm (the rim that sits on
  Part B) and around the four screw posts is kept as it is.
* Inside that square the plate is re-triangulated as a flat 2.5 mm plate. The
  old grille, slot and holes are closed, and the new vents and the M8 hole are
  cut. The PMS5003 cradle and the other old ribs under the plate are removed.
* The module holders are separate closed boxes that overlap the plate by
  0.4 mm. Slicers merge overlapping shells of one object.

Coordinates below are the base STL's own axes (the assembly frame of the three
parts). The plate's outer face is z = +0.5 and its inner face is z = -2.0.
"depth" is distance below the inner face, into the enclosure. Output STLs are
turned 180 degrees about X so the plate is at the bottom, as the monitor
hangs; that also puts the outer face on the print bed.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from matplotlib.path import Path as MPath
from scipy.spatial import Delaunay

HERE = Path(__file__).resolve().parent
ENC = HERE.parent
BASE = ENC / "base"

Z_TOP, Z_BOT = 0.5, -2.0          # plate faces
R_HALF = 32.8                     # rebuilt square, half size
OVERLAP = 0.4                     # holder boxes reach this far into the plate
POSTS = [(-28.077, -27.722), (-28.077, 27.722), (28.242, -27.722), (28.242, 27.722)]

# ---------------------------------------------------------------- layout
# Board planes are vertical (boards stand on an edge). Values in mm.
SPS30 = dict(x0=-13.45, x1=27.95, y0=-0.4, y1=12.2)   # 41.0 x 12.2 body + 0.2 clearance
M8 = dict(x=-25.5, y=6.0, r=4.1)                       # 8.2 mm hole, M8x0.5 thread
VERT = {
    # name: board length incl. clearance, board-plane centre y, x centre, vent half-length
    "SHT45": dict(L=25.8, y=29.0, x=0.0, vent=10.0),
    "SGP41": dict(L=25.9, y=19.5, x=0.0, vent=10.0),
    "SCD41": dict(L=13.9, y=-28.0, x=0.0, vent=5.0),
}
MCU = {"lolin32-s3": dict(L=58.5, y=-13.2), "s2-mini": dict(L=34.8, y=-13.2)}
SLOT = 1.8        # PCB slot width (1.6 mm boards)
JAW = 1.5         # jaw thickness either side of the slot
SEAT = 2.5        # board edge sits this far below the plate
GUIDE_TOP = 7.0   # guides stop here, below USB and JST connectors
GRIP = 2.0        # board end inside the guide
END = 1.5         # end wall behind the board end


def box(x0, x1, y0, y1, d0, d1):
    """Closed box, outward normals. d is depth below the inner face."""
    z1 = Z_BOT + (OVERLAP if d0 <= 0 else -d0)
    z0 = Z_BOT - d1
    v = np.array([[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0],
                  [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]])
    f = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4),
         (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]
    return v[np.array(f)]


def guide_pair(xc, L, yc):
    """Card guides holding both ends of a vertical board."""
    out = []
    for s in (-1, 1):
        e = xc + s * L / 2                      # board end
        a, b = sorted((e - s * GRIP, e))        # slot part
        c, dd = sorted((e, e + s * END))        # end wall
        ylo, yhi = yc - SLOT / 2 - JAW, yc + SLOT / 2 + JAW
        x0, x1 = min(a, c), max(b, dd)
        out.append(box(x0, x1, ylo, yhi, 0, SEAT))                         # seat
        out.append(box(a, b, ylo, yc - SLOT / 2, SEAT, GUIDE_TOP))         # jaw
        out.append(box(a, b, yc + SLOT / 2, yhi, SEAT, GUIDE_TOP))         # jaw
        out.append(box(c, dd, ylo, yhi, SEAT, GUIDE_TOP))                  # end wall
    return out


def sps30_holder():
    s = SPS30
    out = []
    w = 1.2   # collar width
    # collar: the SPS30 inlet/outlet face rests on it, 3 mm above the plate
    out += [box(s["x0"], s["x1"], s["y0"], s["y0"] + w, 0, 3),
            box(s["x0"], s["x1"], s["y1"] - w, s["y1"], 0, 3),
            box(s["x0"], s["x0"] + w, s["y0"] + w, s["y1"] - w, 0, 3),
            box(s["x1"] - w, s["x1"], s["y0"] + w, s["y1"] - w, 0, 3)]
    t = 1.8   # wall thickness
    windows = [(-1.0, 3.0), (15.0, 19.0)]       # zip-tie windows, depth 11-15
    for ya, yb in ((s["y0"] - t, s["y0"]), (s["y1"], s["y1"] + t)):
        out.append(box(s["x0"], s["x1"], ya, yb, 0, 11))
        xs = [s["x0"]] + [v for wdw in windows for v in wdw] + [s["x1"]]
        for i in range(0, len(xs), 2):
            out.append(box(xs[i], xs[i + 1], ya, yb, 11, 15))
        out.append(box(s["x0"], s["x1"], ya, yb, 15, 18))
    for xa, xb in ((s["x0"] - t, s["x0"]), (s["x1"], s["x1"] + t)):
        out.append(box(xa, xb, s["y0"] - t, s["y1"] + t, 0, 10))
    return out


def holders(mcu):
    out = sps30_holder()
    for v in VERT.values():
        out += guide_pair(v["x"], v["L"], v["y"])
    m = MCU[mcu]
    out += guide_pair(0.0, m["L"], m["y"])
    return out


_holders_v1 = holders


def rect_poly(x0, x1, y0, y1):
    return np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]])


def circle_poly(cx, cy, r, n=48):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return np.c_[cx + r * np.cos(a), cy + r * np.sin(a)]


def new_holes():
    """Vents and the M8 hole, as counter-clockwise polygons."""
    holes = []
    s = SPS30
    # SPS30 vents inside the collar: 11 slots, 2.0 x 9.0 mm, about 198 mm2.
    # Sensirion asks for more than ~45 mm2 per inlet and outlet.
    xa, xb = s["x0"] + 1.2 + 0.8, s["x1"] - 1.2 - 0.8
    n = 11
    for i in range(n):
        xc = xa + 1.0 + i * (xb - xa - 2.0) / (n - 1)
        holes.append(rect_poly(xc - 1.0, xc + 1.0, s["y0"] + 1.8, s["y1"] - 1.8))
    # Sensor vents: one slot on each side of each board plane
    for v in VERT.values():
        for dy in (-1, 1):
            yc = v["y"] + dy * 2.6
            holes.append(rect_poly(v["x"] - v["vent"], v["x"] + v["vent"], yc - 0.7, yc + 0.7))
    holes.append(circle_poly(M8["x"], M8["y"], M8["r"]))
    return holes


_new_holes_v1 = new_holes


# ---------------------------------------------------------------- mesh io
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


def weld(tris, dec=5):
    v = np.round(tris.reshape(-1, 3), dec)
    V, idx = np.unique(v, axis=0, return_inverse=True)
    return V, idx.reshape(-1, 3)


def edge_stats(F):
    e = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), axis=1)
    _, c = np.unique(e, axis=0, return_counts=True)
    return int((c == 1).sum()), int((c > 2).sum())


def boundary_loops(F):
    """Directed boundary edges (u->v as they appear in faces) chained into loops."""
    he = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
    key = {tuple(e) for e in map(tuple, he)}
    bnd = [e for e in map(tuple, he) if (e[1], e[0]) not in key]
    nxt = {}
    for u, v in bnd:
        assert u not in nxt, "boundary vertex used twice"
        nxt[u] = v
    loops, seen = [], set()
    for s in list(nxt):
        if s in seen:
            continue
        loop, u = [], s
        while u not in seen:
            seen.add(u)
            loop.append(u)
            u = nxt[u]
        loops.append(loop)
    return loops


# ---------------------------------------------------------------- triangulation
def seg_split_points(p, q, maxlen):
    n = int(np.ceil(np.linalg.norm(q - p) / maxlen))
    return [p + (q - p) * k / n for k in range(1, n)]


def triangulate_region(outer, holes, maxlen=0.7, grid=0.9):
    """Triangulate a 2D polygon with holes.

    outer/holes: lists of 2D point arrays (closed implicitly). Returns
    (points, triangles, split) where the first len(boundary) points are the
    boundary points in order and `split` maps each original boundary edge
    index to the inserted points on it.
    """
    loops = [outer] + holes
    pts, segs, split = [], [], {}
    for li, L in enumerate(loops):
        start = len(pts)
        ids = []
        for i in range(len(L)):
            p, q = L[i], L[(i + 1) % len(L)]
            pid = len(pts)
            pts.append(p)
            ids.append(pid)
            extra = seg_split_points(p, q, maxlen)
            split[(li, i)] = list(range(len(pts), len(pts) + len(extra)))
            for e in extra:
                ids.append(len(pts))
                pts.append(e)
        for a, b in zip(ids, ids[1:] + ids[:1]):
            segs.append((a, b))
    nb = len(pts)
    P = np.array(pts)
    paths = [MPath(np.asarray(L)) for L in loops]

    class _Region:   # even-odd over all loops (matplotlib ignores holes in compound paths)
        @staticmethod
        def contains_points(q):
            q = np.asarray(q)
            inside = np.zeros(len(q), bool)
            for pth in paths:
                inside ^= pth.contains_points(q)
            return inside

    region = _Region()
    lo, hi = P.min(0), P.max(0)
    gx, gy = np.meshgrid(np.arange(lo[0], hi[0], grid), np.arange(lo[1], hi[1], grid))
    G = np.c_[gx.ravel(), gy.ravel()]
    G = G[region.contains_points(G)]
    # keep interior points away from boundary
    from scipy.spatial import cKDTree
    if len(G):
        dist, _ = cKDTree(P).query(G)
        G = G[dist > 0.45 * grid]
    allp = np.vstack([P, G])
    for _ in range(6):
        tri = Delaunay(allp)
        T = tri.simplices
        c = allp[T].mean(1)
        T = T[region.contains_points(c)]
        E = {tuple(sorted(e)) for t in T for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))}
        missing = [s for s in segs if tuple(sorted(s)) not in E]
        if not missing:
            break
        # add points near missing segments' midpoints, slightly inside
        add = [(allp[a] + allp[b]) / 2 for a, b in missing]
        raise RuntimeError(f"{len(missing)} boundary segments not recovered, e.g. {missing[:3]}")
    # orient counter-clockwise
    a, b, cpt = allp[T[:, 0]], allp[T[:, 1]], allp[T[:, 2]]
    cross = (b[:, 0] - a[:, 0]) * (cpt[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (cpt[:, 0] - a[:, 0])
    T[cross < 0] = T[cross < 0][:, [0, 2, 1]]
    return allp, T, split, nb


def signed_area(L):
    x, y = L[:, 0], L[:, 1]
    return 0.5 * np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)


# ---------------------------------------------------------------- part A
def split_by_line(tris, axis, c):
    """Split triangles crossing the plane coord[axis] == c. Surface unchanged."""
    s = tris[:, :, axis] - c
    s = np.where(np.abs(s) < 1e-9, 0.0, s)
    cross = (s.min(1) < 0) & (s.max(1) > 0)
    out = [tris[~cross]]

    def cut(p, q):
        # same point for an edge whichever triangle asks
        a, b = (p, q) if tuple(p) < tuple(q) else (q, p)
        t = (c - a[axis]) / (b[axis] - a[axis])
        r = a + t * (b - a)
        r[axis] = c
        return r

    for tri, sv in zip(tris[cross], s[cross]):
        # rotate so that vertex 0 is alone on its side
        for k in range(3):
            a, b, d = np.roll(np.arange(3), -k)
            if (sv[a] > 0) != (sv[b] > 0) and (sv[a] > 0) != (sv[d] > 0) and sv[b] != 0 and sv[d] != 0:
                break
        else:
            # one vertex on the line: split into two
            k = int(np.flatnonzero(sv == 0)[0])
            a, b, d = np.roll(np.arange(3), -k)
            m = cut(tri[b], tri[d])
            out.append(np.array([[tri[a], tri[b], m], [tri[a], m, tri[d]]]))
            continue
        pab, pad = cut(tri[a], tri[b]), cut(tri[a], tri[d])
        out.append(np.array([[tri[a], pab, pad], [pab, tri[b], tri[d]], [pab, tri[d], pad]]))
    return np.vstack(out)


# Rebuilt region: the plate inside |x|,|y| <= R_HALF, minus the four corner
# squares that hold the screw posts (kept exactly as AirGradient drew them).
CX, CY = 22.7, 22.3


def in_region(x, y):
    ax, ay = np.abs(x), np.abs(y)
    return (ax < R_HALF) & (ay < R_HALF) & ~((ax > CX) & (ay > CY))


def region_outline():
    R = R_HALF
    return np.array([[CX, -R], [CX, -CY], [R, -CY], [R, CY], [CX, CY], [CX, R],
                     [-CX, R], [-CX, CY], [-R, CY], [-R, -CY], [-CX, -CY], [-CX, -R]])


def components(F):
    """Connected components of faces sharing an edge."""
    parent = np.arange(len(F))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    owner = {}
    for fi, f in enumerate(F):
        for e in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])):
            k = (min(e), max(e))
            if k in owner:
                ra, rb = find(owner[k]), find(fi)
                if ra != rb:
                    parent[ra] = rb
            else:
                owner[k] = fi
    return np.array([find(i) for i in range(len(F))])


def build_part_a(mcu):
    tris = load_stl(BASE / "AirGradient Outdoor DIY Bottom Part A.stl")
    for axis, c in ((0, CX), (0, -CX), (0, R_HALF), (0, -R_HALF),
                    (1, CY), (1, -CY), (1, R_HALF), (1, -R_HALF), (2, Z_BOT)):
        tris = split_by_line(tris, axis, c)
    V, F = weld(tris, dec=6)
    F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
    C = V[F].mean(1)
    zmin = V[F][:, :, 2].min(1)
    # underside pieces: faces below the plate, grouped; keep the four posts
    below = zmin < Z_BOT - 1e-4
    comp = np.full(len(F), -1)
    idx = np.flatnonzero(below)
    comp[idx] = components(F[idx])
    feature = np.zeros(len(F), bool)
    for c_id in np.unique(comp[idx]):
        m = comp == c_id
        cx, cy = C[m, 0].mean(), C[m, 1].mean()
        if min(np.hypot(cx - px, cy - py) for px, py in POSTS) > 1.5:
            feature |= m
    plate_band = (C[:, 2] > Z_BOT - 1e-4) & (C[:, 2] < Z_TOP + 1e-4)
    drop = feature | (in_region(C[:, 0], C[:, 1]) & plate_band)
    keep = F[~drop]

    loops = boundary_loops(keep)
    planes = {}
    for L in loops:
        z = V[L, 2]
        zz = round(float(z.mean()), 3)
        if np.ptp(z) > 1e-3:
            raise RuntimeError(f"non-planar boundary loop at z {z.min():.3f}..{z.max():.3f}")
        planes.setdefault(zz, []).append(L)
    assert set(planes) == {Z_TOP, Z_BOT}, planes.keys()

    new_tris = [V[keep]]
    split_faces = {}  # face index in keep -> list of (edge (u,v), inserted 3D points)
    holes2d = new_holes()
    def is_post_loop(L):
        return False   # posts sit in the kept corner squares; no loops around them

    for z, Ls in list(planes.items()):
        Ls = sorted(Ls, key=lambda L: -abs(signed_area(V[L, :2])))
        # loops that are neither the main boundary nor around a post are old
        # rib footprints outside the square: fill each as its own small region
        extra = [L for L in Ls[1:] if not is_post_loop(L)]
        for L in extra:
            loop = L if signed_area(V[L, :2]) > 0 else L[::-1]
            P, T, split, nb = triangulate_region(V[loop, :2], [], grid=0.3)
            P3 = np.c_[P, np.full(len(P), z)]
            tri = P3[T] if z == Z_TOP else P3[T][:, [0, 2, 1]]
            new_tris.append(tri)
            for i in range(len(loop)):
                ins = split.get((0, i), [])
                if ins:
                    u, v = loop[i], loop[(i + 1) % len(loop)]
                    split_faces.setdefault((u, v), P3[ins])
                    split_faces.setdefault((v, u), P3[ins][::-1])
        planes[z] = [Ls[0]] + [L for L in Ls[1:] if is_post_loop(L)]

    for z, Ls in planes.items():
        outer, inner = Ls[0], Ls[1:]
        # outer must be the region boundary (CCW for the region), inner loops are holes
        loops2d = [V[outer, :2]] + [V[L, :2] for L in inner]
        loops2d = [L if (signed_area(L) > 0) == (i == 0) else L[::-1] for i, L in enumerate(loops2d)]
        idx_loops = [outer] + inner
        idx_loops = [L if (signed_area(V[L, :2]) > 0) == (i == 0) else L[::-1] for i, L in enumerate(idx_loops)]
        hl = [h if signed_area(h) < 0 else h[::-1] for h in holes2d]
        P, T, split, nb = triangulate_region(loops2d[0], loops2d[1:] + hl)
        P3 = np.c_[P, np.full(len(P), z)]
        tri = P3[T]
        if z == Z_BOT:
            tri = tri[:, [0, 2, 1]]   # bottom face looks down (-z)
        new_tris.append(tri)
        # record inserted points on original boundary edges
        for li, L in enumerate(idx_loops):
            for i in range(len(L)):
                ins = split.get((li, i), [])
                if ins:
                    u, v = L[i], L[(i + 1) % len(L)]
                    split_faces.setdefault((u, v), P3[ins])
                    split_faces.setdefault((v, u), P3[ins][::-1])
        # walls of the new holes (from the top face pass only)
        if z == Z_TOP:
            off = sum(len(L) for L in loops2d)
            hole_pts = []
            k = off
            # rebuild each hole's densified ring in order
            for li in range(len(loops2d), len(loops2d) + len(hl)):
                ring = []
                L = hl[li - len(loops2d)]
                for i in range(len(L)):
                    ring.append(L[i])
                    ring += [P[j] for j in split[(li, i)]]
                hole_pts.append(np.array(ring))
            for ring in hole_pts:
                a = np.c_[ring, np.full(len(ring), Z_TOP)]
                b = np.c_[ring, np.full(len(ring), Z_BOT)]
                a2, b2 = np.roll(a, -1, 0), np.roll(b, -1, 0)
                # ring is clockwise (hole); wall normal points into the hole
                new_tris.append(np.stack([a, b, b2], 1))
                new_tris.append(np.stack([a, b2, a2], 1))

    # split kept faces that border densified boundary edges (centroid fan)
    kept = new_tris[0]
    out = []
    for f, tri in zip(keep, kept):
        es = [(f[0], f[1]), (f[1], f[2]), (f[2], f[0])]
        if not any(e in split_faces for e in es):
            out.append(tri[None])
            continue
        ring = []
        for (u, v), p in zip(es, tri):
            ring.append(p)
            if (u, v) in split_faces:
                ring += list(split_faces[(u, v)])
        ring = np.array(ring)
        c = tri.mean(0)
        out.append(np.stack([np.broadcast_to(c, ring.shape), ring, np.roll(ring, -1, 0)], 1))
    plate = np.vstack(out + new_tris[1:])
    feats = holders(mcu)
    return plate, feats


def rot_x180(t):
    t = t.copy()
    t[..., 1] *= -1
    t[..., 2] *= -1
    return t


# ---------------------------------------------------------------- module outlines
def module_outlines(mcu):
    """Simple solids standing in for the modules, for the assembly view."""
    m = []
    s = SPS30
    m.append(("SPS30", box(s["x0"] + 0.2, s["x1"] - 0.2, s["y0"] + 0.2, s["y1"] - 0.2, 3.0, 44.0)))
    def board(name, xc, L, yc, H, comp=None):
        parts = [box(xc - L / 2, xc + L / 2, yc - 0.8, yc + 0.8, SEAT, SEAT + H)]
        if comp:
            w, t, h, dz = comp
            parts.append(box(xc - w / 2, xc + w / 2, yc + 0.8, yc + 0.8 + t, SEAT + dz, SEAT + dz + h))
        m.append((name, np.vstack(parts)))
    board("SHT45", VERT["SHT45"]["x"], 25.3, VERT["SHT45"]["y"], 17.8, (8, 1.0, 6, 6))
    board("SGP41", VERT["SGP41"]["x"], 25.4, VERT["SGP41"]["y"], 17.8, (8, 1.0, 6, 6))
    board("SCD41", VERT["SCD41"]["x"], 13.4, VERT["SCD41"]["y"], 21.6, (10.1, 6.5, 10.1, 6))
    if mcu == "lolin32-s3":
        board("MCU", 0.0, 58.0, MCU[mcu]["y"], 25.4, (18.0, 3.2, 25.5, 0))
    else:
        board("MCU", 0.0, 34.3, MCU[mcu]["y"], 25.4, (15.4, 3.2, 20.5, 2))
    # M8 panel connector: thread through the plate, nut inside, body outside
    cyl = []
    for (r, za, zb) in ((M8["r"] - 0.1, Z_TOP + 12.0, Z_BOT - 18.0), (6.0, Z_BOT, Z_BOT - 2.5)):
        a = np.linspace(0, 2 * np.pi, 33)
        ring = np.c_[M8["x"] + r * np.cos(a), M8["y"] + r * np.sin(a)]
        for i in range(32):
            p, q = ring[i], ring[i + 1]
            cyl += [[[*p, za], [*q, zb], [*q, za]], [[*p, za], [*p, zb], [*q, zb]],
                    [[M8["x"], M8["y"], za], [*q, za], [*p, za]], [[M8["x"], M8["y"], zb], [*p, zb], [*q, zb]]]
    m.append(("M8", np.array(cyl)))
    return m


def main():
    out = ENC
    for mcu in MCU:
        plate, feats = build_part_a(mcu)
        V, F = weld(plate)
        b, nm = edge_stats(F)
        print(f"{mcu}: plate {len(plate)} triangles, open edges {b}, non-manifold {nm}; holders {len(feats)} boxes")
        part = np.vstack([plate] + feats)
        lift = -rot_x180(part)[..., 2].min()
        pa = rot_x180(part); pa[..., 2] += lift
        save_stl(out / "modular" / f"part-a-modular-{mcu}.stl", pa,
                 f"Modular Part A ({mcu}), from AirGradient Outdoor DIY Part A, CC BY-SA 4.0")
        Bt = load_stl(BASE / "AirGradient Outdoor DIY Bottom Part B.stl")
        mods = module_outlines(mcu)
        asm = np.vstack([part, Bt] + [t for _, t in mods])
        asm = rot_x180(asm); asm[..., 2] += lift
        save_stl(out / "assembly" / f"assembly-{mcu}.stl", asm,
                 f"Modular assembly ({mcu}): Part A, Part B, module outlines")
        if mcu == "lolin32-s3":
            Ct = load_stl(BASE / "AirGradient Outdoor DIY Top Part C.stl")
            full = rot_x180(np.vstack([part, Bt, Ct] + [t for _, t in mods])); full[..., 2] += lift
            save_stl(out / "assembly" / f"assembly-closed-{mcu}.stl", full,
                     f"Modular assembly ({mcu}) with Part C")


if __name__ == "__main__":
    main()
