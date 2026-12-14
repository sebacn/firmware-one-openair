"""Black-and-white A4 drawings of the indoor enclosure at 1:1, for printing: docs/drawings-A4.pdf.

Page 1: front cover, outside and inside. Page 2: back case, outside and inside. Page 3: the closed
enclosure from above, below and both sides. Visible edges only (hidden lines removed): each view is
rasterised with a depth buffer at 24 px/mm and edges are drawn where depth or surface direction jumps.
Print at 100 % ("actual size"), then check the 100 mm scale bar on each page.
Also docs/bottom-wall-A4.pdf: one page, the bottom wall from outside and inside with every hole dimensioned.

    python3 hardware/modular/indoor/enclosure/tools/drawings_pdf.py
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from scipy import ndimage

import build_indoor as bi

PX = 24.0                      # px per mm
A4 = (297.0, 210.0)            # landscape, mm
DOCS = bi.ENC / "docs"

# view frames as rows (u, v, d) of a rotation: u right, v up, d toward the viewer
VIEWS = {
    "front": np.array([[0, -1, 0], [-1, 0, 0], [0, 0, -1]], float),   # from the room
    "back": np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1]], float),      # from behind (wall side)
    "top": np.array([[0, -1, 0], [0, 0, 1], [-1, 0, 0]], float),      # from above, room side at the bottom
    "bottom": np.array([[0, -1, 0], [0, 0, -1], [1, 0, 0]], float),   # from below, room side at the top
    "right": np.array([[0, 0, 1], [-1, 0, 0], [0, -1, 0]], float),    # right side seen from the room (USB side)
    "left": np.array([[0, 0, -1], [-1, 0, 0], [0, 1, 0]], float),
}


def render(tris, view):
    """Visible-edge line image of triangles (N, 3, 3) seen along VIEWS[view]. Returns image, (u0, u1, v0, v1)."""
    R = VIEWS[view]
    t = tris @ R.T
    u0, v0 = t[..., 0].min(), t[..., 1].min()
    u1, v1 = t[..., 0].max(), t[..., 1].max()
    W, H = int(np.ceil((u1 - u0) * PX)) + 4, int(np.ceil((v1 - v0) * PX)) + 4
    X = (t[..., 0] - u0) * PX + 2
    Y = (v1 - t[..., 1]) * PX + 2
    D = t[..., 2]
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    ln = np.linalg.norm(n, axis=1)
    keep = (n[:, 2] > 1e-9 * np.maximum(ln, 1e-12)) & (ln > 1e-12)        # facing the viewer
    n = n / np.maximum(ln, 1e-12)[:, None]
    depth = np.full((H, W), -np.inf)
    fid = np.full((H, W), -1, int)
    for i in np.nonzero(keep)[0]:
        xs, ys, ds = X[i], Y[i], D[i]
        x0, x1 = int(max(np.floor(xs.min()), 0)), int(min(np.ceil(xs.max()), W - 1))
        y0, y1 = int(max(np.floor(ys.min()), 0)), int(min(np.ceil(ys.max()), H - 1))
        if x1 < x0 or y1 < y0:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        (ax_, bx, cx), (ay, by, cy) = xs, ys
        den = (by - cy) * (ax_ - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-12:
            continue
        w0 = ((by - cy) * (gx - cx) + (cx - bx) * (gy - cy)) / den
        w1 = ((cy - ay) * (gx - cx) + (ax_ - cx) * (gy - cy)) / den
        w2 = 1 - w0 - w1
        inside = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
        if not inside.any():
            continue
        d = w0 * ds[0] + w1 * ds[1] + w2 * ds[2]
        sub = depth[y0:y1 + 1, x0:x1 + 1]
        upd = inside & (d > sub)
        sub[upd] = d[upd]
        fid[y0:y1 + 1, x0:x1 + 1][upd] = i
    nrm = np.where(fid[..., None] >= 0, n[np.maximum(fid, 0)], 0.0)
    bg = fid < 0
    edge = np.zeros((H, W), bool)
    for dy, dx in ((0, 1), (1, 0)):
        a = (slice(0, H - dy), slice(0, W - dx))
        b = (slice(dy, H), slice(dx, W))
        diff_bg = bg[a] != bg[b]
        both = ~bg[a] & ~bg[b]
        dd = np.abs(np.where(both, np.nan_to_num(depth[a] - depth[b]), 0.0))
        cos = np.sum(nrm[a] * nrm[b], axis=-1)
        e = diff_bg | (both & ((dd > 0.35) | (cos < np.cos(np.radians(22)))))
        edge[a] |= e
    edge = ndimage.binary_dilation(edge, iterations=1)
    return ~edge, (u0 - 2 / PX, u1 + (W - (u1 - u0) * PX - 2) / PX, v0 - (H - (v1 - v0) * PX - 2) / PX, v1 + 2 / PX)


class Page:
    """An A4 landscape page in mm: overlay axes 0..297 x 0..210."""

    def __init__(self, pdf, title):
        self.pdf = pdf
        self.fig = plt.figure(figsize=(A4[0] / 25.4, A4[1] / 25.4))
        self.ax = self.fig.add_axes([0, 0, 1, 1], zorder=2)
        self.ax.set_xlim(0, A4[0]); self.ax.set_ylim(0, A4[1]); self.ax.axis("off")
        self.ax.patch.set_alpha(0)
        self.ax.text(12, 198, title, fontsize=13, weight="bold", va="center")
        self.ax.text(285, 198, "scale 1:1 (print at 100 %, actual size)", fontsize=8.5, ha="right", va="center")
        self.ax.plot([12, 112], [12, 12], color="k", lw=0.8)
        for x in range(12, 113, 10):
            self.ax.plot([x, x], [12, 13.5 if (x - 12) % 50 else 15], color="k", lw=0.6)
        self.ax.text(62, 16.5, "100 mm: check before use", fontsize=7.5, ha="center")
        self.ax.text(285, 12, "Modular indoor monitor enclosure, from AirGradient's DIY PRO (CC BY-SA 4.0). mm.",
                     fontsize=7, ha="right", va="bottom")

    def view(self, img, ext, x, y, label):
        """Place a view with its lower-left (u0, v0) at page (x, y) mm; returns a mapper from view mm to page mm."""
        u0, u1, v0, v1 = ext
        a = self.fig.add_axes([x / A4[0], y / A4[1], (u1 - u0) / A4[0], (v1 - v0) / A4[1]], zorder=1)
        a.imshow(img, cmap="gray", vmin=0, vmax=1, interpolation="none", extent=(u0, u1, v0, v1), aspect="auto")
        a.axis("off")
        self.ax.text(x + (u1 - u0) / 2, y + (v1 - v0) + 4, label, fontsize=9, ha="center", va="bottom")
        return lambda u, v: (x + u - u0, y + v - v0)

    def hdim(self, p, q, y, text=None):
        (x0, _), (x1, _) = p, q
        self.ax.annotate("", (x0, y), (x1, y), arrowprops=dict(arrowstyle="<->", lw=0.5, shrinkA=0, shrinkB=0))
        for x, yy in (p, q):
            self.ax.plot([x, x], [yy, y + (1.2 if y > yy else -1.2)], color="k", lw=0.3)
        self.ax.text((x0 + x1) / 2, y + 0.8, text or f"{abs(x1 - x0):.1f}", fontsize=7, ha="center", va="bottom",
                     bbox=dict(fc="white", ec="none", pad=0.3))

    def vdim(self, p, q, x, text=None):
        (_, y0), (_, y1) = p, q
        self.ax.annotate("", (x, y0), (x, y1), arrowprops=dict(arrowstyle="<->", lw=0.5, shrinkA=0, shrinkB=0))
        for xx, y in (p, q):
            self.ax.plot([xx, x + (1.2 if x > xx else -1.2)], [y, y], color="k", lw=0.3)
        self.ax.text(x + (0.8 if x > p[0] else -0.8), (y0 + y1) / 2, text or f"{abs(y1 - y0):.1f}", fontsize=7,
                     ha="left" if x > p[0] else "right", va="center", rotation=90, bbox=dict(fc="white", ec="none", pad=0.3))

    def note(self, x, y, text, **kw):
        self.ax.text(x, y, text, fontsize=7.5, va="top", **kw)

    def close(self):
        self.pdf.savefig(self.fig); plt.close(self.fig)


def window_hole(cover):
    """The display window's through-opening in the front face (x0, x1, y0, y1)."""
    for poly in cover.slice(cover.bounding_box()[2] + 0.4).to_polygons():
        q = np.asarray(poly)
        if np.ptp(q[:, 0]) < 60 and q[:, 0].min() > 10:
            return q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max()


def main():
    cover, back = bi.front_cover(), bi.back_case()
    ft, bt = bi.tris_of(cover), bi.tris_of(back)
    both = np.vstack([ft, bt])
    X0, Y0, Z0, X1, Y1, Z1 = cover.bounding_box()           # top, right wall (y), front face ... bottom, left wall, seam
    ZB = back.bounding_box()[5]                              # outer face of the back
    out = DOCS / "drawings-A4.pdf"

    def place(pg, tris, view, x, y, label):
        img, ext = render(tris, view)
        m = pg.view(img, ext, x, y, label)
        return lambda px, py, pz: m(*(VIEWS[view] @ np.array([px, py, pz]))[:2])

    with PdfPages(out) as pdf:
        # page 1: front cover
        pg = Page(pdf, "Front cover: outside (from the room) and inside (from behind)")
        P = place(pg, ft, "front", 12, 100, "outside: front face, as it hangs")
        tl, tr_, bl = P(X0, Y1, Z0), P(X0, Y0, Z0), P(X1, Y1, Z0)
        pg.hdim(tl, tr_, tl[1] + 9)
        pg.vdim(tl, bl, tl[0] - 5)
        wx0, wx1, wy0, wy1 = window_hole(cover)
        a, b = P(wx0, wy1, Z0), P(wx1, wy0, Z0)               # window top-left, bottom-right on the page
        pg.hdim((a[0], bl[1]), (b[0], bl[1]), bl[1] - 6)
        pg.hdim((b[0], bl[1]), (tr_[0], bl[1]), bl[1] - 6)
        pg.vdim((b[0], a[1]), (b[0], b[1]), tr_[0] + 5)
        pg.vdim((tr_[0], tr_[1]), (b[0], a[1]), tr_[0] + 5)
        pg.note(12, 84, f"Display window {wx1 - wx0:.1f} × {wy1 - wy0:.1f} mm (AirGradient's, for the 1.3\" OLED), "
                        "with a glass pocket and PCB recess inside.\nThe USB-C opening is in the bottom wall, the vents "
                        "in the top, bottom and both side walls: see page 3.", ha="left")
        P = place(pg, ft, "back", 155, 100, "inside: back case off")
        s = [P(sx, sy, Z1) for sx, sy in bi.CASE_SCREWS]       # top-right, bottom-right, top-left, bottom-left (back view)
        L, R_ = min(s, key=lambda q: q[0])[0], max(s, key=lambda q: q[0])[0]
        T, B = max(q[1] for q in s), min(q[1] for q in s)
        ttl, ttr, bbl = P(X0, Y0, Z1), P(X0, Y1, Z1), P(X1, Y0, Z1)
        pg.hdim((L, T), (R_, T), ttl[1] + 9)
        pg.vdim((R_, T), (R_, B), ttr[0] + 5)
        pg.hdim((ttl[0], B), (L, B), bbl[1] - 6)
        edge_to_post = ttr[1] - T
        pg.note(155, 84, "Case screw posts: 4 × M2 self-tapping (1.35 mm pilot), centres as dimensioned.\n"
                         "Clips, U-channels and the dust trays under the top vents print with the cover:\n"
                         f"front face on the bed, no supports. Cover height {Z1 - Z0:.1f} mm. Post centres are "
                         f"{edge_to_post:.1f} mm from\nthe outer top and bottom edges.", ha="left")
        pg.close()

        # page 2: back case
        pg = Page(pdf, "Back case: outside (wall side) and inside")
        P = place(pg, bt, "back", 12, 100, "outside: flat back, against the wall")
        tl, tr_, bl = P(X0, Y0, ZB), P(X0, Y1, ZB), P(X1, Y0, ZB)
        pg.hdim(tl, tr_, tl[1] + 9)
        pg.vdim(tl, bl, tl[0] - 5)
        k = bi.KEYHOLE
        kc = P(k["x"], k["y"], ZB)
        pg.vdim((kc[0], tl[1]), kc, kc[0] + 16)
        pg.hdim((tl[0], bl[1]), (kc[0], bl[1]), bl[1] - 6)
        s = [P(sx, sy, ZB) for sx, sy in bi.CASE_SCREWS]
        L, R_ = min(q[0] for q in s), max(q[0] for q in s)
        T, B = max(q[1] for q in s), min(q[1] for q in s)
        pg.hdim((L, B), (R_, B), bl[1] - 12)
        pg.vdim((R_, T), (R_, B), tr_[0] + 5)
        pg.note(12, 78, f"Keyhole (dimensioned to the head centre): head Ø{2 * k['head_r']:.0f} mm, slot "
                        f"{k['slot_w']:.1f} mm wide running {k['slot_l']:.1f} mm up.\nHang it on a pan-head screw, "
                        "head Ø 6 to 8.5 mm, shank ≤ 4 mm, standing about 3 mm out of the wall.\n"
                        "4 × M2 countersunk holes for the case screws, centres as dimensioned.", ha="left")
        P = place(pg, bt, "front", 155, 100, "inside: seen from the front cover side")
        pg.note(155, 78, f"Flat {bi.BACK_T} mm back with a 2 mm rim: {ZB - bi.SEAM:.1f} mm deep at the edge. "
                         f"A {bi.SEAM_LIP['h']} mm lip inside the rim\ndrops into the front cover, notched "
                         "around the four screw posts. The box in the middle is the\nkeyhole's closed "
                         "screw-head pocket. Print with the flat back on the bed.", ha="left")
        pg.close()

        # page 3: closed enclosure, edges
        pg = Page(pdf, "Closed enclosure: top, bottom and sides")
        P = place(pg, both, "top", 12, 150, "top, from above (room side at the bottom)")
        f1 = P(X0, Y0, ZB)
        pg.vdim(P(X0, Y0, Z0), P(X0, Y0, ZB), P(X0, Y0, Z0)[0] - 5, f"{ZB - Z0:.1f}")
        pg.ax.plot([P(X0, Y0, bi.SEAM)[0], P(X0, Y1, bi.SEAM)[0]], [P(X0, Y0, bi.SEAM)[1]] * 2, color="k", lw=0.4, ls=(0, (4, 2)))
        y0, y1 = bi.SEAM_SLOTS[0]
        a, b = P(X0, y1, -2.0), P(X0, y0, 2.0)
        pg.hdim((a[0], f1[1]), (b[0], f1[1]), f1[1] + 8, f"slot {y1 - y0:.1f}")
        P = place(pg, both, "bottom", 155, 150, "bottom, from below (room side at the top)")
        pg.ax.plot([P(X1, Y0, bi.SEAM)[0], P(X1, Y1, bi.SEAM)[0]], [P(X1, Y0, bi.SEAM)[1]] * 2, color="k", lw=0.4, ls=(0, (4, 2)))
        P = place(pg, both, "left", 40, 55, "left side")
        sa, sb = P(X0, Y0, bi.SEAM), P(X1, Y0, bi.SEAM)
        pg.ax.plot([sa[0], sb[0]], [sa[1], sb[1]], color="k", lw=0.4, ls=(0, (4, 2)))
        ft_, bk = P(X1, Y0, Z0), P(X1, Y0, ZB)
        pg.hdim(ft_, sb, ft_[1] - 6)
        pg.hdim(sb, bk, ft_[1] - 6)
        def side_vents(sbd, Y, label):
            v = bi.SCD41_VENTS
            tt = np.tan(np.radians(v["slope"]))
            xc = (sbd["x0"] + sbd["x1"]) / 2 + abs(bi.SIDE_WALL_OUT - bi.SIDE_BOARD["wall"]) * tt     # outer openings, lower
            span = (v["n"] - 1) * v["pitch"] + v["w"] * np.hypot(1.0, tt)
            va, vb = P(xc - span / 2, Y, v["z1"]), P(xc + span / 2, Y, v["z0"])
            fb = P(X1, Y, Z0)
            side = max(P(x, Y, z)[0] for x in (X0, X1) for z in (Z0, ZB)) + 6
            pg.vdim((vb[0], va[1]), (vb[0], vb[1]), side)
            pg.vdim((vb[0], vb[1]), (vb[0], fb[1]), side)
            pg.hdim((va[0], vb[1]), (vb[0], vb[1]), vb[1] - 5)
            pg.hdim((vb[0], vb[1]), (fb[0], vb[1]), vb[1] - 5)
            pg.note(side + 7, (va[1] + vb[1]) / 2 + 6, f"{label} vents:\n{v['n']} slits, {v['pitch']} mm pitch,\n"
                    f"{v['z1'] - v['z0']:.0f} mm long, sloping\ndown {v['slope']:.0f}° to the outside\n({v['w']} mm passage)", ha="left")
            return fb

        ft_ = side_vents(bi.SIDE_BOARD, Y0, "SCD41")
        P = place(pg, both, "right", 165, 55, "right side, SHT45 vents")
        sa, sb = P(X0, Y1, bi.SEAM), P(X1, Y1, bi.SEAM)
        pg.ax.plot([sa[0], sb[0]], [sa[1], sb[1]], color="k", lw=0.4, ls=(0, (4, 2)))
        side_vents(bi.SIDE_BOARD_SHT45, Y1, "SHT45")
        u = bi.USB_CUT
        pg.note(12, 36, f"Front cover {bi.SEAM - Z0:.1f} mm + back case {ZB - bi.SEAM:.1f} mm deep; dashed: the seam. "
                        f"Vents: 5 + 5 rounded slots, {bi.SEAM_SLOTS[0][1] - bi.SEAM_SLOTS[0][0]:.1f} × 4 mm, {bi.SLOT_GAP:.1f} mm apart, "
                        "in the top wall (the dust trays show through them). Bottom wall: the SGP41 grille, the SPS30's\n"
                        "inlet and outlet holes (1 + 1, each 1 mm bigger than its port) and the USB-C opening; "
                        "7 sloping slits each for the SCD41 (left side wall seen from the room)\nand the SHT45 (right side wall). "
                        f"USB-C opening {u['y1'] - u['y0']:.0f} × {u['z1'] - u['z0']:.0f} mm (R{u['r']}) in the bottom wall, in line with the "
                        "S2 Mini's USB-C socket.", ha="left")
        pg.close()
    print("wrote", out)



def bottom_holes():
    """Holes through the bottom wall: (id, y0, y1, z0, z1, kind), in model mm."""
    holes, k = [], 1
    for i, (y0, y1) in enumerate(bi.SEAM_SLOTS):
        if (1, i) in bi.VENT_SKIP:
            continue
        holes.append((k, y0, y1, -2.0, 2.0, "vent")); k += 1
        if (1, i) not in bi.VENT_SKIP_LOWER:
            holes.append((k, y0, y1, bi.VENT_Z - bi.VENT_H / 2, bi.VENT_Z + bi.VENT_H / 2, "vent")); k += 1
    u = bi.USB_CUT
    holes.append((k, u["y0"], u["y1"], u["z0"], u["z1"], "USB-C")); k += 1
    sl = bi.SLIDER["slot"]
    holes.append((k, sl["y"][0], sl["y"][1], sl["z"][0], sl["z"][1], "button slot")); k += 1
    sy0, sz0, sy1, sz1 = bi.usb_slash_section().bounds()
    holes.append((k, sy0, sy1, sz0, sz1, "USB-C slashes")); k += 1
    gy0, gz0, gy1, gz1 = bi.sgp41_grille_section().bounds()
    holes.append((k, gy0, gy1, gz0, gz1, "SGP41 grille")); k += 1
    v, c = bi.MODULES["SPS30"], bi.SPS30_CHAMBER
    for port, s0, s1, z0, z1 in bi.sps30_holes():
        holes.append((k, s0, s1, z0, z1, f"SPS30 {port}")); k += 1
    y0, y1, z0, z1 = bi.sps30_clip_vent_rect()
    holes.append((k, y0, y1, z0, z1, "SPS30 clip vent")); k += 1
    holes.sort(key=lambda h: (-h[2], h[3]))                 # from the left end (y max), front row first
    return [(n + 1,) + h[1:] for n, h in enumerate(holes)]


def bottom_wall_pdf():
    cover, back = bi.front_cover(), bi.back_case()
    X0, Y0, Z0, X1, Y1, Z1 = cover.bounding_box()
    ZB = back.bounding_box()[5]
    both = np.vstack([bi.tris_of(cover), bi.tris_of(back)])
    inner = bi.tris_of(cover ^ bi.box(56.0, 80, -200, 50, -30, 30))      # the bottom wall and what stands on it
    out = DOCS / "bottom-wall-A4.pdf"
    holes = bottom_holes()
    with PdfPages(out) as pdf:
        pg = Page(pdf, "Bottom wall: vent holes, 1:1")
        img, ext = render(both, "bottom")
        m = pg.view(img, ext, 12, 140, "outside, from below (front face at the top, back at the bottom)")
        P = lambda x, y, z: m(*(VIEWS["bottom"] @ np.array([x, y, z]))[:2])
        tl, tr_ = P(X1, Y0, Z0), P(X1, Y1, Z0)              # left end is the y-max wall (left seen from the room)
        if tl[0] > tr_[0]:
            tl, tr_ = tr_, tl
        bl = (tl[0], P(X1, Y0, ZB)[1])
        pg.hdim(tl, tr_, tl[1] + 9)
        pg.vdim(tl, bl, tl[0] - 5)
        sy = P(X1, Y1, bi.SEAM)[1]
        pg.ax.plot([tl[0], tr_[0]], [sy, sy], color="k", lw=0.4, ls=(0, (4, 2)))
        pg.ax.text(tr_[0] + 1.5, sy, "seam", fontsize=7, va="center")
        pg.ax.text(tl[0] - 1.5, tl[1] + 3.5, "left end", fontsize=7, ha="left")
        for h in holes:
            k, y0, y1, z0, z1, kind = h
            a, b = P(X1, y1, z0), P(X1, y0, z1)
            cx, cy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            pg.ax.text(cx, cy, str(k), fontsize=6.5, ha="center", va="center")
        # inside view
        img, ext = render(inner, "top")
        m2 = pg.view(img, ext, 12, 92, "inside, from above (front face at the bottom)")
        # table
        y = 62
        pg.ax.text(12, y, "Hole", fontsize=8, weight="bold")
        pg.ax.text(26, y, "from left end, mm", fontsize=8, weight="bold")
        pg.ax.text(62, y, "length", fontsize=8, weight="bold")
        pg.ax.text(80, y, "from front face, mm", fontsize=8, weight="bold")
        pg.ax.text(116, y, "height", fontsize=8, weight="bold")
        pg.ax.text(134, y, "", fontsize=8)
        for h in holes:
            k, y0, y1, z0, z1, kind = h
            l0, l1 = sorted((abs(P(X1, y1, 0)[0] - tl[0]), abs(P(X1, y0, 0)[0] - tl[0])))
            y -= 4.2
            pg.ax.text(12, y, str(k), fontsize=8)
            pg.ax.text(26, y, f"{l0:.1f} – {l1:.1f}", fontsize=8)
            pg.ax.text(62, y, f"{l1 - l0:.1f}", fontsize=8)
            pg.ax.text(80, y, f"{z0 - Z0:.1f} – {z1 - Z0:.1f}", fontsize=8)
            pg.ax.text(116, y, f"{z1 - z0:.1f}", fontsize=8)
        pg.note(155, 62, "SGP41 grille and USB-C slashes: overall size given. Grille: 16 round-ended slits 1.2 mm\nwide, centred on the sensor. Slashes: 11, 2 mm wide at 45 degrees, round ends.\nSPS30 holes: R1 corners, 1 mm outside fillet; USB-C opening: R1.5 corners;\nbutton slot: R0.5 corners (the knob of the button-0 slider).\n"
                         "Left end: the side wall on the left seen from the room (SCD41 side).\n"
                         f"Wall 2.0 mm thick; enclosure {Y1 - Y0:.1f} × {ZB - Z0:.1f} mm here.\n\n"
                         "The two SPS30 holes match its outlet and inlets, 1 mm bigger. The SPS30 lies\n"
                         "right on the wall, so its face closes the wall between the two holes.", ha="left")
        pg.close()
    print("wrote", out)


if __name__ == "__main__":
    main()
    bottom_wall_pdf()
