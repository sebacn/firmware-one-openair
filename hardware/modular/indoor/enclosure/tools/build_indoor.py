#!/usr/bin/env python3
"""Build the modular indoor enclosure from AirGradient's DIY PRO enclosure.

Run from the repository root:

    python3 hardware/modular/indoor/enclosure/tools/build_indoor.py

Needs numpy and manifold3d (pip install manifold3d). Writes, under
hardware/modular/indoor/enclosure/:

    stl/front-cover.stl     AirGradient's Upper Case with a USB opening, seven
                            extra vent slots and clips for every module
    stl/front-cover-gy302.stl  the same front cover with the optional GY-302 light sensor
                            mount and window (LIGHT_SENSOR)
    stl/back-case.stl       back case: AirGradient's Lower Case cut just above
                            the seam, a straight wall band, and a flat 2.5 mm
                            back out to the outer edges; one keyhole
    stl/assembly.stl        both parts with module outlines
    stl/assembly-open.stl   the front cover with module outlines

There are two parts: no carrier plate and no cable box.

Coordinates are the base STLs' own axes, in which the parts are assembled.
The front cover's outer face is z = -15.6 and its inner face z = -13.0; the
two parts meet at z = 0, and the back case's outer face is z = +9.0. Hanging on the wall, -x points up and
+x down (the keyhole opens toward -x), and -z faces the room.

Layout (x down / y across, as seen from the back with the back case off):

    SPS30     flat, inlet/outlet face toward the bottom wall (+x), its seam vents
    SGP41     flat against the bottom wall, sensor facing it (down), over a vent
    SCD41     upright against the side wall beside the SPS30, sensor toward the wall
    SHT45     upright against the other side wall, sensor toward it, held and vented like the SCD41
    S2 Mini   WEMOS LOLIN S2 Mini (D1 mini size, 34.3 x 25.4), flat, 4.1 mm up, upright with its
              USB-C socket right at the bottom wall (the cable plugs straight in from below)
    OLED      optional 1.3" module in the front window, located by four corner guides (taped)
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
STANDOFFS = [(-22.0, -22.66), (22.0, -22.66), (-22.0, -143.06), (22.0, -143.06)]   # DIY PRO board posts, removed
WINDOW_AG = dict(x0=15.0, x1=52.0, y0=-119.2, y1=-81.0)        # AirGradient's window, pocket and PCB recess (all inside this)
# The OLED and its window move (bottom edge in line with the S2 Mini's; it was centred on the longer
# LOLIN32 and stays where it was): AirGradient's window is filled and cut again at this offset.
OLED_SHIFT = (3.5, -14.65)                                       # (x, y), mm
# The enclosure is made shorter: slabs are taken out of both parts where their cross-section is the
# same on both sides of the cut, and the top piece moves down (+x) each time. First 40 mm between
# x = -50 and x = -10, then 27 mm between x = -12 and x = 15 of the result (this one also takes out
# AirGradient's shallow recess band in the middle of the side walls). The top wall's inside then sits
# 11.8 mm above the highest clip. Everything below is in the shortened coordinates.
SHRINK = [dict(a=-50.0, d=40.0), dict(a=-12.0, d=27.0)]
SHRINK_D = sum(sl["d"] for sl in SHRINK)               # 67 mm in all
TOP_IN_AG = -62.8 + SHRINK_D                           # inside face of the top wall after the two slabs
# A third, 5 mm slab is taken out of the front face and walls once AirGradient's window, the DIY PRO
# standoffs and the old screw posts are gone (the section is then the same from x = 28 to 38); it is cut
# after those clean-ups and before anything is added, so no module, clip or window moves.
LIFT = dict(a=28.0, d=5.0)     # 5 mm (was 10): room under the top wall for the dust trays
TOP_IN = TOP_IN_AG + LIFT["d"]                         # inside face of the top wall
AG_SCREWS = [(-59.51 + SHRINK_D, -52.5), (59.49, -52.5), (-59.51 + SHRINK_D, -112.5), (59.49, -112.5)]   # case screw posts
# all four posts move out into the corners, mirrored top-bottom and left-right, each tucked into the
# corner's curve (centre 3.3 mm from the inside face, with a web to the side wall)
MOVED_SCREWS = {(59.49, -52.5): (56.7, -25.6),      # bottom right corner, beside the SPS30
                (59.49, -112.5): (56.7, -139.4),    # bottom left corner, mirror of the right one
                (-59.51 + SHRINK_D, -52.5): (10.3 + LIFT["d"], -25.6),     # top right corner, mirror of the bottom right
                (-59.51 + SHRINK_D, -112.5): (10.3 + LIFT["d"], -139.4)}   # top left corner
SIDE_WALLS = (-19.64, -145.36)    # inside faces of the side walls (y)
# AirGradient's side walls lean (their inside face moves about 0.3 mm from the front face to z -3), while the
# walls run straight up from there: that left a crease along each side wall. Both inside faces are made one
# flat plane, in line with the straight part, over the straight length of the wall (between the corner curves).
FLAT_SIDES = dict(y=(-19.70, -145.30), x=(19.5, 52.5))
CASE_SCREWS = [MOVED_SCREWS.get(s, s) for s in AG_SCREWS]
POST_R, PILOT_R, POST_TOP = 2.5, 0.68, -0.05       # front cover screw post (as AirGradient's), 1.35 mm pilot

# ---------------------------------------------------------------- slim back case
BACK_CUT = 3.0                # keep AirGradient's Lower Case below this: the seam, its vents and screw bosses
BACK_IN = 6.5                 # inside face of the flat back: a straight wall band from BACK_CUT up to here
BACK_T = 2.5                  # flat back plate, out to the outer edges: outer face at z = 9.0
BACK_WALL = 2.8               # side wall thickness of the band
SCREW_R = 1.2                 # M2 clearance (AirGradient's case screws), countersunk from the back
SCREW_HEAD_R = 2.1
KEYHOLE = dict(x=-6.0 + 27.0 + LIFT["d"], y=-82.5, head_r=4.5, slot_w=4.4, slot_l=9.5)   # slot runs up (toward -x)
KEYHOLE_POCKET = dict(x0=-20.5 + 27.0 + LIFT["d"], x1=0.0 + 27.0 + LIFT["d"], y0=-88.0, y1=-77.0, z0=3.0)     # room for the screw head inside
KEYHOLE_WALL = 1.6
# The seam is moved back from AirGradient's (z = 0, with its vents half in each part) to SEAM, 2 mm in
# front of the flat back's inside face. Its edges are straight: the front cover's walls run up to SEAM
# (2.8 mm thick, as AirGradient's), so all the vents are in the front cover, and the back case keeps a
# 2 mm rim with a straight lip inside it that drops into the front cover to line the two up.
SEAM = BACK_IN - 2.0          # 4.5
WALL = 2.8                    # wall thickness, front cover and back rim
SEAM_LIP = dict(h=1.5, t=1.2, gap=0.2)    # back case lip: height below SEAM, thickness, gap to the wall

CLR, ARM_T, ARM_L, LIP = 0.3, 1.2, 4.0, 0.5
# Modules whose holders keep their locating corners, shelves and peg but have no snap lips: they are held
# with double-sided tape or a dab of glue instead (the clips' snap lips made fitting and removing hard).
NO_SNAP = {"OLED", "MCU", "SPS30"}
# ... and to make up for the lips, their corner guides stand 2 mm higher than the board's top (toward the
# back case), and so do the S2 Mini's side guides; their shelves and the S2 Mini's peg stay as they are
GUIDE_RISE = {"OLED": 2.0, "MCU": 2.0, "SPS30": 2.0}

MODULES = {
    # name: x0, x1, y0, y1 (board outline), shelf height above the face, body thickness, lips
    # SPS30: against the bottom wall (1 mm gap), centred between two bottom vents; clips on the inner side only
    # 40.6 x 40.6 x 12.2 (Sensirion datasheet, fig. 7), base on the front face, lid (label side) toward the
    # back case (SPS30_LID); its opening face
    # rests against the chamber ribs on the bottom wall
    # short: its corner guide at the x0 / y1 corner is 2 mm shorter (2 mm) along its far face, by the JST
    # ZHR-5 socket there (y -45.4..-35.0) and the plug in it
    "SPS30": dict(x0=22.15, x1=62.75, y0=-73.0, y1=-32.4, shelf=1.0, t=12.2, lips="x0-end", short={(-1, 1): 2.0}),
    # the SGP41 stands flat against the bottom wall (WALL_BOARDS), the SHT45 and SCD41 against the side walls
    # (SIDE_BOARDS), not on the front face
    # WEMOS LOLIN S2 Mini (ESP32-S2, D1 mini form factor): 34.3 x 25.4 mm, 1.0 mm PCB, USB-C on one short
    # end, PCB antenna at the other. Upright between the OLED and the SPS30, its USB-C end down (+x), the
    # face of its USB-C socket 0.1 mm from the bottom wall's inside face (the socket stands 0.6 mm past the
    # board's end, so the board ends 0.7 mm from the wall); the cable plugs straight in through the opening; 4.1 mm up
    # so it clears the OLED clip under its corner. The 0 and RST buttons sit at both USB-C-end corners and
    # stick out past the long edges, so there are no clips there: one guide on each long edge 6.5-10 mm
    # from the USB-C end (MCU_SIDE_CLIPS), a peg through the mounting hole on the SPS30 side (MCU_PEG) and
    # a corner guide at that top corner (no snap lips: NO_SNAP). The other top corner and its hole lie over the OLED.
    "MCU": dict(x0=27.8, x1=62.1, y0=-105.75, y1=-80.35, shelf=4.1, t=1.0, lips=True,
                skip=[(-1, -1), (1, -1), (1, 1)]),
    # optional 1.3" OLED (OLED_MODULE): glass in its pocket in the window, PCB 0.7 mm off the front face,
    # placed so its viewing area is centred in the window. Wired without header pins: the S2 Mini lies
    # over its back, 2.4 mm above the PCB
    "OLED": dict(x0=17.74, x1=51.24, y0=-132.43, y1=-97.03, shelf=0.7, t=1.0, lips=True),   # see OLED_MODULE
}
MCU_USB = dict(y=-93.05, w=9.0, h=3.3, over=0.6)         # USB-C receptacle on top, centred on the board's end (x1)
# 0 and RST: side-actuated buttons on top at both USB-C-end corners, about 0.8-5.8 mm from that end,
# body 2.6 mm in from the edge, actuator 1.6 mm out past it (from photos of the board)
# 1.3" I2C OLED, SH1106 or SSD1306, 128 x 64 (vendor drawing WP013xL102B-01A). PCB 33.5 (x) x 35.4 (y) x 1.0
# with 4 holes d3.1 2.5 mm from the edges, 4 pins (VSS VDD SCK SDA, 2.54 pitch, centred) 2.1 mm from one long
# edge (here x1, toward the bottom wall), and a 14 x 4 mm notch in the other where the panel's flex wraps round.
# Glass 23.0 x 34.5 x 1.5, centred across, 5.25 mm from the pin edge; viewing area 16.70 x 31.42, 6.35 mm from
# it. Glass and PCB are 0.8 mm apart (foam tape): 3.3 mm from the glass front to the PCB back.
# The viewing area is centred in the window (centre x 36.54, y -114.73; window 17.0 x 31.5), which places the
# PCB in MODULES. The glass lies in a pocket (OLED_POCKET, glass + 0.3 mm) on the window's 0.4 mm front skin,
# so the PCB front stands 0.7 mm off the inside face, on the clips' corner shelves.
OLED_MODULE = dict(t=1.0, glass=(23.0, 34.5), glass_t=1.5, foam=0.8, glass_from_pins=5.25,
                   va=(16.70, 31.42), va_from_pins=6.35, pins=dict(n=4, pitch=2.54, edge=2.10),
                   holes=dict(d=3.1, edge=2.5), notch=(14.0, 4.0), window_c=(36.54, -114.73))
OLED_POCKET = dict(floor=-14.6, clr=0.3)        # floor: the window's front skin (outer face at -15.0)
# room for the panel's flex beside the glass, toward the top wall (x0), at the pocket's depth: the pocket
# made 2 mm longer across its whole width, and a 16 mm wide bay in its middle 6 mm past its edge
OLED_FLEX_ROOM = dict(strip=2.0, bay_w=16.0, bay=6.0)


def oled_glass_box():
    """(x0, x1, y0, y1) of the OLED's glass."""
    v, o = MODULES["OLED"], OLED_MODULE
    yc = (v["y0"] + v["y1"]) / 2
    x1 = v["x1"] - o["glass_from_pins"]
    return x1 - o["glass"][0], x1, yc - o["glass"][1] / 2, yc + o["glass"][1] / 2


MCU_BUTTONS = dict(x=(0.8, 5.8), inset=2.6, out=1.6, h=1.8)
MCU_SIDE_CLIPS = dict(from_end=(6.5, 10.0))              # one snap clip on each long edge, clear of the buttons
# Mounting holes: two Ø2.0, 2.5 mm in from the long edges (20.4 mm apart), about 3 mm from the antenna end.
# The one on the SPS30 side (y1) takes a locating peg on a standoff; the other is over the OLED.
MCU_HOLES = dict(d=2.0, edge=2.5, end=3.0)
MCU_PEG = dict(d=1.8, pad=3.6, above=0.8)
# USB opening in the bottom wall under the S2 Mini (x = 62.8 inside), centred on its USB-C socket; it takes
# the place of the lower-row vent there (VENT_SKIP_LOWER)
USB_CUT = dict(x0=61.8, x1=66.0, y0=-99.55, y1=-86.55, z0=-10.25, z1=-2.25, r=1.5)

# SGP41 flat against the bottom wall, sensor facing it (down), 3.6 mm from it, over its grille; the board
# slides into U-channels standing on the front face and rests on it
WALL_BOARDS = {"SGP41": dict(y0=-135.9, y1=-110.5)}
WALL_BOARD = dict(x0=57.6, t=1.6, z0=FACE + 0.1, h=17.8)      # board face toward the room at x0, 17.8 high
# STEMMA QT / JST SH sockets at both short ends of the SHT45 and SGP41 boards, on the sensor side (toward
# the wall), centred on the end, flush with it: 6.3 wide, 3.8 deep, 3.3 tall. Both boards sit 3.6 mm from
# their wall (sensor side), so a socket clears the wall by 0.3 mm; the holder posts are notched round them.
# Wires are soldered to the pads, so no room is kept for plugs.
BOARD_SOCKETS = dict(w=6.3, d=3.8, h=3.3, clr=0.3)
# SCD41 stands flat against the side wall beside the SPS30 (between it and the wall), sensor toward the
# wall, its 21.6 mm length along the wall and 13.4 mm up from the front face; held in U-channel posts
SIDE_BOARD = dict(name="SCD41", x0=27.0, x1=48.6, y0=-28.7, t=1.6, z0=FACE + 0.1, h=13.4,
                  sensor=10.1, sensor_h=6.5, wall=-19.64, s=1)    # y0: the board's back face (toward the SPS30)
# SHT45 the same way against the other side wall (s = -1: the wall is toward -y), 25.4 mm along the wall,
# 17.8 mm up, its sensor 2.6 mm from the wall, with the same sloping slits and post holes as the SCD41
SIDE_BOARD_SHT45 = dict(name="SHT45", x0=21.8, x1=47.2, y0=-140.1, t=1.6, z0=FACE + 0.1, h=17.8,
                        sensor=3.0, sensor_h=1.0, wall=-145.36, s=-1, sockets=True)
SIDE_BOARDS = [SIDE_BOARD, SIDE_BOARD_SHT45]
# Vents for the SCD41: seven round-ended slits through the side wall, between its two U-channel posts;
# long side front-to-back, from 2.6 mm behind the front face's inside to 3 mm in front of the seam. They
# slope down 45 deg from the inside to the outside (1.2 mm passage, about 1.7 mm tall openings on the
# faces), the inner openings in front of its sensor, the outer ones 2.7 mm lower.
SCD41_VENTS = dict(n=7, w=1.2, pitch=2.6, z0=-11.5, z1=1.5, slope=45.0)
# Outer walls are 2 mm: the outside is taken in, the inside stays. Side, top and bottom walls lose 0.8 mm
# (AirGradient's are 2.8), the front face 0.6 mm (2.6) keeping its 1 mm edge round, the flat back 0.7 mm (2.7).
OUTER = dict(side=0.8, front=0.6, back=0.7, round=1.0, front_z=-15.6, back_z=9.0)
SIDE_WALL_OUT = -16.9 - OUTER["side"]          # outside face of that side wall (y)
# Small round vents through the SCD41's top U-channel post, in the gap between the board and the side
# wall, so air coming in through the wall slits can rise past the sensor and out at the top
SCD41_POST_VENTS = dict(d=2.0, y=(-24.6, -21.9), z=(-10.0, -6.5, -3.0))
POST_VENTS = {"SCD41": SCD41_POST_VENTS, "SHT45": dict(d=2.0, y=(-143.5,), z=(-10.0, -6.5, -3.0))}   # SHT45: mid-gap
CHANNEL = dict(depth=1.5, side=2.5, slot=0.1, top=-1.4)
# Vent holes through the SGP41's two posts (along y), in the 3 mm gap between its sensor side and the bottom
# wall, so air reaches the sensor from the sides too: one column, x 61.0 (mid-gap), three heights, like
# the SCD41's post holes
WALL_POST_VENTS = dict(d=2.0, x=61.0, z=(-10.0, -6.5, -3.5))       # U-channel posts at the boards' side edges (below the back case's tongue)

# Extra vents in the front cover's top and bottom walls: the same rounded 4 mm slots as the seam
# vents (AirGradient's, half in each part), in line with them, centred 7.5 mm in front of the seam.
# Dust trays: a shelf inside under each top-wall vent pair, standing on the front face (printed with it),
# parallel to the top wall with an air gap: dust falling straight in lands on it, air goes round its
# ends and over its back edge. Cut short where the keyhole's screw-head pocket is (the pocket shields that).
TRAY = dict(gap=2.5, t=1.6, over=1.0, z1=3.0)
# Top-wall vents: five round-ended slots (R2), 16 mm long, in each of the two rows, spread evenly over the
# same span as AirGradient's four (y -137.06 to -27.93): about 7.3 mm of wall between slots
SLOT_SPAN, SLOT_N, SLOT_LEN = (-137.06, -27.93), 5, 16.0
_slot_len = SLOT_LEN
SLOT_GAP = (SLOT_SPAN[1] - SLOT_SPAN[0] - SLOT_N * SLOT_LEN) / (SLOT_N - 1)
SEAM_SLOTS = [(round(SLOT_SPAN[0] + i * (_slot_len + SLOT_GAP), 2), round(SLOT_SPAN[0] + i * (_slot_len + SLOT_GAP) + _slot_len, 2))
              for i in range(SLOT_N)]   # y ranges
VENT_Z, VENT_H = -7.5, 4.0
# (wall, slot) pairs to leave out: the bottom ones under the SGP41 (its grille), the S2 Mini (the USB-C
# opening) and the SPS30 (its two holes)
VENT_SKIP = [(1, i) for i in range(SLOT_N)]
VENT_SKIP_LOWER = []          # lower-row slots only
# Grille in the bottom wall under the SGP41, centred on its sensor: four L-shaped slits round the centre,
# an inner ring of four corner brackets and an outer ring of four corner brackets and four side slits.
# Slits 1.2 mm wide with round ends, at least 1.2 mm of wall between neighbours in a ring.
SGP41_GRILLE = dict(w=1.2, gap=1.2, centre=dict(s=1.6, arm=0.6),
                    rings=[dict(a=3.8, b=3.8, r=2.5, gaps="sides"),          # square: the sides match
                           dict(a=6.2, b=6.2, r=4.0, gaps="sides+corners")])  # the top and bottom
# Under the SPS30 the bottom wall has one hole for its outlet and one for its inlets instead of the plain
# vents. It lies right on the wall, so its own face closes the wall between the two holes and the air it
# blows out can't be drawn straight back in.
# From the datasheet (fig. 7), on its opening face, in mm from the end with the small opening and across
# from its lid: the small opening (the outlet) 2.2..8.8 by 7.2..10.7, the two long slits (the inlets)
# 20.4..35.2 by 4.8..9.55, and a plastic fixation clip 5.2..15.2 along, 1.2 deep from the lid edge,
# standing 0.6 proud of the face. Sensirion's mechanical design guidelines: two air inlets and one outlet.
# Which way up it lies (SPS30_LID) decides which end the small opening is at, since the sensor isn't
# symmetric: lid toward the back case puts it at its y0 end (toward the middle), lid on the front face
# at its y1 end (toward the SCD41 corner).
SPS30_LID = "back"
SPS30_PORTS = dict(outlet=(2.2, 8.8), inlet=(20.4, 35.2))
SPS30_PORTS_ACROSS = dict(outlet=(7.2, 10.7), inlet=(4.8, 9.55))
SPS30_FIX_CLIP = dict(d=(5.2, 15.2), depth=1.2, proud=0.6)
# chamber insides and slots in mm from that end (the outlet chamber reaches past the fixation clip so
# no rib crosses it); slots two rows 4 mm high, longer than the ports
SPS30_CHAMBER = dict(rib=0.8, inside=dict(outlet=(0.8, 15.8), inlet=(18.6, 37.0)),
                     grow=0.5, r=1.0, top=(-2.0, -1.2))   # one hole per port, 0.5 mm bigger all round; top rib clear of the clip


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
def clips(x0, x1, y0, y1, shelf, t, lips, base=FACE, only_y0=False, skip=(), snap=True, short=None, rise=0.0):
    """Corner clips for a board or body standing on the face at z = base. snap=False: locating corners
    (and shelves) only, as high as the board, with no snap lips. short: {(sx, sy): mm} shortens that corner's
    arm along the board's x end face (the one running along y). rise: a guide without a lip stands this much
    higher than the board's top."""
    out = []
    x0, x1, y0, y1 = x0 - CLR, x1 + CLR, y0 - CLR, y1 + CLR
    top = shelf + t + (1.0 if lips else 0.0)
    for sx, xc in ((-1, x0), (1, x1)):
        for sy, yc in ((-1, y0), (1, y1)):
            if lips == "x0-end" and sx == 1:
                continue                      # this side rests against the case wall: no clip
            if only_y0 and sy == 1:
                continue                      # no corner clips at this end
            if (sx, sy) in skip:
                continue
            lip = snap and (lips is True or lips == "x0-end" or (lips == "usb-end" and sx == 1)
                            or (lips == "y1-end" and sy == 1) or (lips == "y0-end" and sy == -1))
            ht = top if lip else shelf + t + rise
            xo, yo = xc - sx * ARM_L, yc - sy * ARM_L
            yo_x = yc - sy * (ARM_L - (short or {}).get((sx, sy), 0.0))
            out.append(box(*sorted((xc, xo)), *sorted((yc, yc + sy * ARM_T)), base - 0.4, base + ht))
            out.append(box(*sorted((xc, xc + sx * ARM_T)), *sorted((yc + sy * ARM_T, yo_x)), base - 0.4, base + ht))
            if shelf >= 0.5:
                out.append(box(*sorted((xc, xc - sx * 3.0)), *sorted((yc, yc - sy * 3.0)), base - 0.4, base + shelf))
            if lip:
                lz0 = base + shelf + t + 0.15
                out.append(box(*sorted((xc, xo)), *sorted((yc, yc - sy * LIP)), lz0, base + ht))
                out.append(box(*sorted((xc, xc - sx * LIP)), *sorted((yc, yo_x)), lz0, base + ht))
    return out


def shorten(man):
    """Take the SHRINK slabs out along x in turn and close each gap: the top piece moves down (+x)."""
    for sl in SHRINK:
        a, d = sl["a"], sl["d"]
        top = (man ^ box(-200, a + 0.01, -300, 100, -100, 100)).translate([d, 0, 0])
        bottom = man ^ box(a + d, 200, -300, 100, -100, 100)
        man = top + bottom
    return man


def lift(man):
    """Take the LIFT slab out and move everything above it down (+x)."""
    a, d = LIFT["a"], LIFT["d"]
    return (man ^ box(-200, a + 0.01, -300, 100, -100, 100)).translate([d, 0, 0]) + (man ^ box(a + d, 200, -300, 100, -100, 100))


def mcu_holders():
    """S2 Mini: a clip on each long edge clear of the buttons (a snap clip unless "MCU" is in NO_SNAP), and
    a peg through its SPS30-side hole."""
    v, base = MODULES["MCU"], FACE
    snap = "MCU" not in NO_SNAP
    xa, xb = v["x1"] - MCU_SIDE_CLIPS["from_end"][1], v["x1"] - MCU_SIDE_CLIPS["from_end"][0]
    top = v["shelf"] + v["t"] + (1.0 if snap else GUIDE_RISE.get("MCU", 0.0))     # no lip: 2 mm above the board
    out = []
    for sy, yc in ((-1, v["y0"] - CLR), (1, v["y1"] + CLR)):
        out.append(box(xa, xb, *sorted((yc, yc + sy * ARM_T)), base - 0.4, base + top))         # arm
        out.append(box(xa, xb, *sorted((yc, yc - sy * 3.0)), base - 0.4, base + v["shelf"]))     # shelf under the edge
        if snap:
            out.append(box(xa, xb, *sorted((yc, yc - sy * LIP)), base + v["shelf"] + v["t"] + 0.15, base + top))   # snap lip
    h, g = MCU_HOLES, MCU_PEG
    px, py = v["x0"] + h["end"], v["y1"] - h["edge"]
    out.append(m3.Manifold.cylinder(v["shelf"] + 0.4, g["pad"] / 2, g["pad"] / 2, 32).translate([px, py, base - 0.4]))
    pin = v["t"] + g["above"]
    out.append(m3.Manifold.cylinder(pin, g["d"] / 2, g["d"] / 2 - 0.35, 24).translate([px, py, base + v["shelf"]]))
    return out


def usb_cut():
    """Rounded rectangle (R in y-z) through the bottom wall for the S2 Mini's USB-C plug."""
    u = USB_CUT
    r = u["r"]
    parts = [box(u["x0"], u["x1"], u["y0"] + r, u["y1"] - r, u["z0"], u["z1"]),
             box(u["x0"], u["x1"], u["y0"], u["y1"], u["z0"] + r, u["z1"] - r)]
    for yc in (u["y0"] + r, u["y1"] - r):
        for zc in (u["z0"] + r, u["z1"] - r):
            parts.append(m3.Manifold.cylinder(u["x1"] - u["x0"], r, r, 24).rotate([0, 90, 0])
                         .translate([u["x0"], yc, zc]))
    return m3.Manifold.batch_boolean(parts, m3.OpType.Add)


def wall_board_holders():
    """U-channel posts on the front face that hold the SHT45 and SGP41 boards against the bottom wall."""
    b, c = WALL_BOARD, CHANNEL
    xa, xb = b["x0"] - 1.4, 62.7                      # posts from just inside the board to the wall
    out = []
    for v in WALL_BOARDS.values():
        for edge, sgn in ((v["y0"], -1), (v["y1"], 1)):
            ya, yb = sorted((edge + sgn * c["side"], edge - sgn * c["depth"]))
            post = box(xa, xb, ya, yb, FACE - 0.4, c["top"])
            slot = box(b["x0"] - c["slot"], b["x0"] + b["t"] + c["slot"],
                       *sorted((edge + sgn * 0.3, edge - sgn * (c["depth"] + 0.1))), FACE + 0.05, c["top"] + 1)
            pv = WALL_POST_VENTS
            holes = [m3.Manifold.cylinder(yb - ya + 2, pv["d"] / 2, pv["d"] / 2, 24).rotate([-90, 0, 0])
                     .translate([pv["x"], ya - 1, z]) for z in pv["z"]]
            sk, zc = BOARD_SOCKETS, b["z0"] + b["h"] / 2
            notch = box(b["x0"] + b["t"] - 0.05, 62.75, *sorted((edge + sgn * sk["clr"], edge - sgn * (sk["d"] + sk["clr"]))),
                        zc - sk["w"] / 2 - sk["clr"], zc + sk["w"] / 2 + sk["clr"])                 # room for the socket
            out.append(post - slot - notch - m3.Manifold.batch_boolean(holes, m3.OpType.Add))
    return out


def _local(b):
    """A side board in the frame where its wall is toward +y (s = -1 boards are mirrored in y)."""
    if b["s"] > 0:
        return b, (lambda m: m), (lambda y: y)
    lb = dict(b, y0=-b["y0"], wall=-b["wall"])
    return lb, (lambda m: m.mirror([0, 1, 0])), (lambda y: -y)


def side_board_holders():
    """U-channel posts on the front face that hold the SCD41 and SHT45 upright against the side walls."""
    out = []
    for b in SIDE_BOARDS:
        lb, back, fy = _local(b)
        out += [back(m) for m in _side_board_holder(lb, POST_VENTS[b["name"]], fy)]
    return out


def _side_board_holder(b, pv, fy):
    c = CHANNEL
    ya, yb = b["y0"] - 1.4, b["wall"] + 0.4           # posts from just behind the board into the wall
    out = []
    for edge, sgn in ((b["x0"], -1), (b["x1"], 1)):
        xa, xb = sorted((edge + sgn * c["side"], edge - sgn * c["depth"]))
        post = box(xa, xb, ya, yb, FACE - 0.4, c["top"])
        slot = box(*sorted((edge + sgn * 0.3, edge - sgn * (c["depth"] + 0.1))),
                   b["y0"] - c["slot"], b["y0"] + b["t"] + c["slot"], FACE + 0.05, c["top"] + 1)
        if sgn < 0:                                    # top post: vent holes through it, up-down (x)
            holes = [m3.Manifold.cylinder(c["side"] + c["depth"] + 2, pv["d"] / 2, pv["d"] / 2, 24).rotate([0, 90, 0])
                     .translate([xa - 1, fy(y), z]) for y in pv["y"] for z in pv["z"]]
            post = post - m3.Manifold.batch_boolean(holes, m3.OpType.Add)
        if b.get("sockets"):                           # room for the socket at this end, on the sensor side
            sk, zc = BOARD_SOCKETS, b["z0"] + b["h"] / 2
            post = post - box(*sorted((edge + sgn * sk["clr"], edge - sgn * (sk["d"] + sk["clr"]))),
                              b["y0"] + b["t"] - 0.05, b["wall"] - 0.05,
                              zc - sk["w"] / 2 - sk["clr"], zc + sk["w"] / 2 + sk["clr"])
        out.append(post - slot)
    return out


def scd41_vent_cuts():
    """Round-ended slits through the side walls beside the SCD41 and the SHT45, sloping down toward the outside."""
    cuts = []
    for b in SIDE_BOARDS:
        lb, back, _ = _local(b)
        cuts.append(back(_side_vent_cuts(lb)))
    return m3.Manifold.batch_boolean(cuts, m3.OpType.Add)


def _side_vent_cuts(b):
    v = SCD41_VENTS
    xc = (b["x0"] + b["x1"]) / 2
    r = v["w"] / 2
    t = np.tan(np.radians(v["slope"]))                      # down (+x) per mm outward (+y)
    ya, yb = b["wall"] - 0.6, b["wall"] + (SIDE_WALL_OUT - SIDE_BOARD["wall"]) + 0.6
    length = (yb - ya) * np.hypot(1.0, t)
    tilt = -np.degrees(np.arctan2(t, 1.0))                  # turn the +y axis toward +x
    cuts = []
    for i in range(v["n"]):
        x_in = xc + (i - (v["n"] - 1) / 2) * v["pitch"]       # slit centre on the inside face
        x_a = x_in + (ya - b["wall"]) * t
        ends = [m3.Manifold.cylinder(length, r, r, 24).rotate([-90, 0, 0]).rotate([0, 0, tilt]).translate([x_a, ya, z])
                for z in (v["z0"] + r, v["z1"] - r)]
        cuts.append(m3.Manifold.batch_hull(ends))
    return m3.Manifold.batch_boolean(cuts, m3.OpType.Add)


def sgp41_grille_centre():
    """(y, z) of the SGP41's sensor, the grille's centre."""
    v, b = WALL_BOARDS["SGP41"], WALL_BOARD
    return (v["y0"] + v["y1"]) / 2, b["z0"] + b["h"] / 2


def _stroke(points, r):
    """2D round-ended stroke along a polyline (u, v), r = half its width."""
    dots = [m3.CrossSection.circle(r, 20).translate([float(u), float(v)]) for u, v in points]
    if len(dots) == 1:
        return dots[0]
    return m3.CrossSection.batch_boolean([m3.CrossSection.batch_hull([a, b]) for a, b in zip(dots, dots[1:])], m3.OpType.Add)


def _rounded_rect_path(a, b, r, step=0.25):
    """Points round a rounded rectangle (half sizes a, b, corner r), counter-clockwise from the middle of the
    +u side, with their arc length and where the side middles and corner middles are."""
    pts, marks = [], []
    segs = []                                      # (kind, start, end or centre data)
    for k, (cu, cv) in enumerate(((a - r, b - r), (-(a - r), b - r), (-(a - r), -(b - r)), (a - r, -(b - r)))):
        segs.append(k)
    out = []
    def line(p, q):
        n = max(2, int(np.hypot(q[0] - p[0], q[1] - p[1]) / step) + 1)
        return [(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t) for t in np.linspace(0, 1, n)]
    def arc(cu, cv, t0):
        n = max(3, int(r * np.pi / 2 / step) + 1)
        return [(cu + r * np.cos(t), cv + r * np.sin(t)) for t in np.linspace(t0, t0 + np.pi / 2, n)]
    corners = [(a - r, b - r, 0.0), (-(a - r), b - r, np.pi / 2), (-(a - r), -(b - r), np.pi), (a - r, -(b - r), 1.5 * np.pi)]
    side_mid = [(a, 0.0), (0.0, b), (-a, 0.0), (0.0, -b)]
    start = side_mid[0]
    for k, (cu, cv, t0) in enumerate(corners):
        p0 = arc(cu, cv, t0)[0]
        out += line(start, p0)
        marks.append(("side", len(out) - len(line(start, p0))))
        out += arc(cu, cv, t0)
        start = arc(cu, cv, t0)[-1]
        out += line(start, side_mid[(k + 1) % 4])
        start = side_mid[(k + 1) % 4]
    P = np.array(out)
    keep = np.r_[True, np.hypot(*np.diff(P, axis=0).T) > 1e-6]
    P = P[keep]
    S = np.r_[0.0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    total = S[-1]
    sides = [0.0]
    corner_mid = []
    for cu, cv, t0 in corners:                     # nearest path point to each corner middle and side middle
        q = (cu + r * np.cos(t0 + np.pi / 4), cv + r * np.sin(t0 + np.pi / 4))
        corner_mid.append(S[np.argmin(np.hypot(P[:, 0] - q[0], P[:, 1] - q[1]))])
    for q in side_mid[1:]:
        sides.append(S[np.argmin(np.hypot(P[:, 0] - q[0], P[:, 1] - q[1]))])
    return P[:-1], S[:-1], total, sorted(sides), sorted(corner_mid)


def sgp41_grille_section():
    """The grille's slits as one 2D shape in (y, z), in model coordinates."""
    g = SGP41_GRILLE
    yc, zc = sgp41_grille_centre()
    hw = g["w"] / 2
    shapes = []
    c = g["centre"]
    for su in (-1, 1):
        for sv in (-1, 1):
            corner = (su * c["s"], sv * c["s"])
            shapes.append(_stroke([(su * (c["s"] - c["arm"]), sv * c["s"]), corner, (su * c["s"], sv * (c["s"] - c["arm"]))], hw))
    for ring in g["rings"]:
        P, S, total, sides, cmid = _rounded_rect_path(ring["a"], ring["b"], ring["r"])
        gaps = sides + (cmid if "corners" in ring["gaps"] else [])
        gaps = sorted(gaps)
        half = (g["gap"] + g["w"]) / 2                 # path length cut out each side of a gap's centre
        for k, gs in enumerate(gaps):
            ge = gaps[(k + 1) % len(gaps)] + (total if k + 1 == len(gaps) else 0.0)
            a0, a1 = gs + half, ge - half
            sel = [(P[i % len(P)]) for i in range(len(P) * 2) if a0 <= (S[i % len(P)] + (total if i >= len(P) else 0.0)) <= a1]
            if sel:
                shapes.append(_stroke(sel, hw))
    sec = m3.CrossSection.batch_boolean(shapes, m3.OpType.Add)
    return sec.translate([yc, zc])


# 45-degree slashes round the USB-C opening in the bottom wall (seen from below they rise toward the
# back as they go toward the SPS30): a band above the opening and a field each side of it. Edges keep
# 1.2 mm of wall to the opening, 0.6 mm under the seam lip, clear of the SGP41 holder post (left) and the
# SPS30 (right). 2 mm wide, 4.5 mm apart along the wall (1.2 mm webs).
USB_SLASHES = dict(w=2.0, pitch=4.5, phase=3.0, min_len=2.0,
                   areas=[(-106.0, -74.3, -1.05, 2.8),          # (y0, y1, z0, z1) edges: band above the opening
                          (-106.0, -100.75, -10.5, 2.8),        # left of it
                          (-85.35, -74.3, -10.5, 2.8)])         # right of it


# Button-0 door: the S2 Mini's button 0 is side-pressed (along the bottom wall), at its USB-C-end corner on
# the SPS30 side. A separately printed door, a 2 mm plate standing beside the button, turns on a rod along
# its lower edge, held in two clips on the front face's inside: one built onto the outer face of the S2 Mini's
# side guide, one by the bottom wall (the door is cut away above it). The door's corner by the bottom wall
# goes out through a slot as the knob, 2 mm out, higher than the button: sliding it toward the USB-C opening
# swings the door's top onto the button's actuator. At the knob (z -3.2, 8.7 mm above the rod) that is
# 1.8 x the movement at the button (z -7.0): 0.25 mm takes up the 0.15 mm gap, about 0.8 mm presses it, and
# the slot's end stops it there. The button's own spring swings it back. Fitting, before the S2 Mini: the
# knob out through the slot with the rod 2.35 mm above the clips, then the rod pressed down into both clips
# (0.25 mm snap on each side); the slot is that much taller.
DOOR = dict(y0=-78.6, t=2.0, x=(56.2, 62.6), ztop=-1.2,                 # plate; its face toward the button at y0
            rod=dict(x=(52.1, 62.6), z=-11.9, d=2.0),
            notch=dict(x=(60.2, 62.8), z=-9.5),                          # plate cut away above the wall-side clip
            arm=dict(x=(61.4, 66.8), z=(-5.2, -1.2)),                    # the knob, 2 mm out of the wall (64.8)
            travel=0.8,                                                  # knob travel to the slot's end
            clips=dict(x=((52.1, 55.6), (60.4, 62.6)), wall=1.0, clr=0.15, gap=1.5, top=1.25,
                       sps30_side=1.5,                           # jaw on the SPS30 side (+y) made this much thicker
                       wall_mcu_side=1.5),                       # the wall-side clip's other jaw (-y) too
            slot=dict(clr=0.15, r=0.5),
            # door v2 only: a fitting pad on the door's button side, 6 x 6 mm, 2 mm thick, centred on the
            # button's actuator. It is printed too thick on purpose: file or sand it down until the door, with
            # the S2 Mini fitted, rests just clear of the actuator (as printed it overlaps it by 1.85 mm, and
            # the button's body and the S2 Mini's edge by 0.25).
            pad=dict(w=6.0, h=6.0, d=1.0, c=(58.8, -7.0)),
            slash_clear=1.2)                                             # wall kept round the slot
DOOR_HY = DOOR["y0"] + DOOR["t"] / 2                                     # the rod's axis: y DOOR_HY, z rod z
DOOR_DROP = DOOR["clips"]["top"] + DOOR["rod"]["d"] / 2 + 0.1            # how far the door comes down to snap in


def door_angle(dy, z=None):
    """The door's angle (deg) when a point at height z (default: the knob's middle) has moved dy toward -y."""
    a, r = DOOR["arm"], DOOR["rod"]
    return float(np.degrees(np.arctan(dy / ((sum(a["z"]) / 2 if z is None else z) - r["z"]))))


def button_door_part(theta=0.0, pad=False):
    """The door in its place, turned theta degrees toward the button (0: at rest); pad: door v2."""
    g, r, n, a = DOOR, DOOR["rod"], DOOR["notch"], DOOR["arm"]
    y0, y1 = g["y0"], g["y0"] + g["t"]
    plate = box(*g["x"], y0, y1, r["z"], g["ztop"]) - box(*n["x"], y0 - 0.1, y1 + 0.1, r["z"] - 1.5, n["z"])
    rod = m3.Manifold.cylinder(r["x"][1] - r["x"][0], r["d"] / 2, r["d"] / 2, 32).rotate([0, 90, 0]) \
        .translate([r["x"][0], DOOR_HY, r["z"]])
    pd = g["pad"]
    pad_box = box(pd["c"][0] - pd["w"] / 2, pd["c"][0] + pd["w"] / 2, y0 - pd["d"], y0 + 0.01,
              pd["c"][1] - pd["h"] / 2, pd["c"][1] + pd["h"] / 2)
    m = plate + rod + box(*a["x"], y0, y1, *a["z"])
    if pad:
        m = m + pad_box
    return m.translate([0, -DOOR_HY, -r["z"]]).rotate([theta, 0, 0]).translate([0, DOOR_HY, r["z"]])


def door_clips():
    """The rod's two C-clips on the front face, open toward the back (the rod snaps down into them)."""
    r, c = DOOR["rod"], DOOR["clips"]
    ro, ri = r["d"] / 2 + c["clr"] + c["wall"], r["d"] / 2 + c["clr"]
    out = []
    for i, (xa, xb) in enumerate(c["x"]):
        bore = m3.Manifold.cylinder(xb - xa + 0.2, ri, ri, 40).rotate([0, 90, 0]).translate([xa - 0.1, DOOR_HY, r["z"]])
        ring = m3.Manifold.cylinder(xb - xa, ro, ro, 40).rotate([0, 90, 0]).translate([xa, DOOR_HY, r["z"]])
        ring = ring + box(xa, xb, DOOR_HY - ro, DOOR_HY + ro, FACE - 0.2, r["z"])
        if c.get("sps30_side"):                    # stiffer jaw toward the SPS30: its outer face moved out
            ring = ring + box(xa, xb, DOOR_HY + ri + 0.1, DOOR_HY + ro + c["sps30_side"], FACE - 0.2, r["z"] + c["top"])
        if i == 1 and c.get("wall_mcu_side"):      # the clip by the bottom wall: its S2 Mini-side jaw as well
            ring = ring + box(xa, xb, DOOR_HY - ro - c["wall_mcu_side"], DOOR_HY - ri - 0.1, FACE - 0.2, r["z"] + c["top"])
        ring = ring - bore - box(xa - 0.1, xb + 0.1, DOOR_HY - c["gap"] / 2, DOOR_HY + c["gap"] / 2, r["z"], r["z"] + 5)
        out.append(ring - box(xa - 0.1, xb + 0.1, DOOR_HY - 5, DOOR_HY + 5, r["z"] + c["top"], r["z"] + 5))
    return out


def door_slot_rect():
    """(y0, y1, z0, z1, r) of the knob's slot in the bottom wall."""
    g, a, s = DOOR, DOOR["arm"], DOOR["slot"]
    return (g["y0"] - g["travel"] - s["clr"], g["y0"] + g["t"] + s["clr"] + 0.2,
            a["z"][0] - 0.4, a["z"][1] + 0.4 + DOOR_DROP, s["r"])


def door_slot_cut():
    y0, y1, z0, z1, r = door_slot_rect()
    return m3.Manifold.batch_hull([m3.Manifold.cylinder(4.5, r, r, 20).rotate([0, 90, 0]).translate([61.5, y, z])
                                   for y in (y0 + r, y1 - r) for z in (z0 + r, z1 - r)])


def door_keepout():
    """(y0, y1, z0, z1) of the bottom wall the USB-C slashes keep clear of: the slot."""
    return [door_slot_rect()[:4]]


def _slash_clear(y, z, r):
    for y0, y1, z0, z1 in door_keepout():
        if np.hypot(max(y0 - y, 0, y - y1), max(z0 - z, 0, z - z1)) < r + DOOR["slash_clear"]:
            return False
    return True


def usb_slash_segments():
    """Centre lines (y, z) of the slashes round the USB-C opening."""
    g = USB_SLASHES
    r = g["w"] / 2
    areas = [(a + r, b - r, c + r, d - r) for a, b, c, d in g["areas"]]
    z_lo, z_hi = min(a[2] for a in areas), max(a[3] for a in areas)
    y_lo, y_hi = min(a[0] for a in areas), max(a[1] for a in areas)
    zs = np.linspace(z_lo, z_hi, int((z_hi - z_lo) / 0.01) + 1)
    segs = []
    for c in np.arange(y_lo - z_hi + g["phase"], y_hi - z_lo, g["pitch"]):        # lines y = z + c
        ys = zs + c
        ok = np.zeros(len(zs), bool)
        for a, b, lo, hi in areas:
            ok |= (ys >= a) & (ys <= b) & (zs >= lo) & (zs <= hi)
        runs, i = [], 0
        while i < len(ok):
            if ok[i]:
                j = i
                while j + 1 < len(ok) and ok[j + 1]:
                    j += 1
                runs.append((np.hypot(ys[j] - ys[i], zs[j] - zs[i]), ((ys[i], zs[i]), (ys[j], zs[j]))))
                i = j + 1
            else:
                i += 1
        kept = []                                       # runs along this line, in order; two runs closer
        for run in runs:                                # than a web keep only the longer one
            if run[0] < g["min_len"]:
                continue
            if kept and np.hypot(run[1][0][0] - kept[-1][1][1][0], run[1][0][1] - kept[-1][1][1][1]) < g["w"] + 1.2:
                if run[0] > kept[-1][0]:
                    kept[-1] = run
                continue
            kept.append(run)
        segs += [[tuple(map(float, p)) for p in seg] for _, seg in kept]
    # cut each slash back where it would come closer than DOOR["slash_clear"] to the button door's slot;
    # keep the pieces at least min_len long
    out = []
    for (ya, za), (yb, zb) in segs:
        ts = np.linspace(0.0, 1.0, 400)
        ok = [_slash_clear(ya + (yb - ya) * t, za + (zb - za) * t, r) for t in ts]
        i = 0
        while i < len(ts):
            if ok[i]:
                j = i
                while j + 1 < len(ts) and ok[j + 1]:
                    j += 1
                a = (ya + (yb - ya) * ts[i], za + (zb - za) * ts[i])
                b = (ya + (yb - ya) * ts[j], za + (zb - za) * ts[j])
                if np.hypot(b[0] - a[0], b[1] - a[1]) >= g["min_len"]:
                    out.append([tuple(map(float, a)), tuple(map(float, b))])
                i = j + 1
            else:
                i += 1
    return out


def usb_slash_section():
    return m3.CrossSection.batch_boolean([_stroke(sg, USB_SLASHES["w"] / 2) for sg in usb_slash_segments()], m3.OpType.Add)


def usb_slash_cut():
    return usb_slash_section().extrude(4.2).transform(np.array([[0, 0, 1, 61.8], [1, 0, 0, 0], [0, 1, 0, 0]], float))


def sgp41_grille_cut():
    """The grille cut through the bottom wall (x 61.8 to 66.0)."""
    return sgp41_grille_section().extrude(4.2).transform(np.array([[0, 0, 1, 61.8], [1, 0, 0, 0], [0, 1, 0, 0]], float))


def vent_cuts():
    """Rounded slots through the front cover's top (-x) and bottom (+x) walls."""
    r = VENT_H / 2
    out = []
    for wall in (-1, 1):
        x0 = 62.3 if wall > 0 else -67.0 + SHRINK_D + LIFT["d"]
        for i, (y0, y1) in enumerate(SEAM_SLOTS):
            if (wall, i) in VENT_SKIP or (wall, i) in VENT_SKIP_LOWER:
                continue
            out.append(box(x0, x0 + 4.7, y0 + r, y1 - r, VENT_Z - r, VENT_Z + r))
            for yc in (y0 + r, y1 - r):
                out.append(m3.Manifold.cylinder(4.7, r, r, 32).rotate([0, 90, 0]).translate([x0, yc, VENT_Z]))
    return m3.Manifold.batch_boolean(out, m3.OpType.Add)


def sps30_y(d):
    """y of a point d mm along the SPS30's opening face from its small-opening (outlet) end."""
    v = MODULES["SPS30"]
    return v["y0"] + d if SPS30_LID == "back" else v["y1"] - d


def sps30_z(h):
    """z of a point h mm across its opening face from its lid."""
    v = MODULES["SPS30"]
    z0 = FACE + v["shelf"]
    return z0 + v["t"] - h if SPS30_LID == "back" else z0 + h


def sps30_holes():
    """The bottom wall's hole for each SPS30 port: the port's outline on its face, 0.5 mm bigger all round
    (1 mm bigger each way). Returns [(port, y0, y1, z0, z1)] in model coordinates."""
    g = SPS30_CHAMBER["grow"]
    out = []
    for port, (a0, a1) in SPS30_PORTS.items():
        h0, h1 = SPS30_PORTS_ACROSS[port]
        y0, y1 = sorted((sps30_y(a0), sps30_y(a1)))
        z0, z1 = sorted((sps30_z(h0), sps30_z(h1)))
        out.append((port, y0 - g, y1 + g, z0 - g, z1 + g))
    return out


def sps30_chambers():
    """Rib frames in the gap between the SPS30's face and the bottom wall, and the slots inside them.
    Returns (ribs to add, slots to cut)."""
    v, c = MODULES["SPS30"], SPS30_CHAMBER
    ribs, slots = [], []
    # it lies right on the wall (0.05 mm off), so its face seals the holes: no ribs. A pocket in the wall
    # takes its fixation clip, which stands 0.6 mm proud of the face.
    f = SPS30_FIX_CLIP
    cy0, cy1 = sorted((sps30_y(f["d"][0] - 0.3), sps30_y(f["d"][1] + 0.3)))
    cz0, cz1 = sorted((sps30_z(-0.3), sps30_z(f["depth"] + 0.3)))
    slots.append(box(v["x1"] - 0.1, v["x1"] + f["proud"] + 0.3, cy0, cy1, cz0, cz1))
    slots.append(sps30_clip_vent())
    # AirGradient's wall leans in slightly toward the front face (62.62 at the bottom, 62.8 higher up): a
    # flat seat, 62.8 from the front face up past its back, so the whole face lies on the wall
    z0 = FACE + v["shelf"]
    slots.append(box(v["x1"] - 0.4, 62.8, v["y0"] - 0.3, v["y1"] + 0.3, z0 - 0.2, z0 + v["t"] + 0.3))
    for port, y0, y1, z0, z1 in sps30_holes():                 # one rounded-rectangle hole per port
        r = c["r"]
        corners = [m3.Manifold.cylinder(4.7, r, r, 32).rotate([0, 90, 0]).translate([62.3, y, z])
                   for y in (y0 + r, y1 - r) for z in (z0 + r, z1 - r)]
        slots.append(m3.Manifold.batch_hull(corners))
    return ribs, slots


# Outside edges: a 1 mm round fillet on the SPS30's two holes in the bottom wall (outer face x 64.8), and a
# 0.3 x 0.3 mm 45-degree chamfer round the OLED window in the front face (outer face z -15.0). The face there
# is only about 0.39 mm thick in front of the display's glass pocket, so the see-through opening keeps its
# size; and as the cover prints face down, a 45-degree chamfer's second layer overhangs only about 0.2 mm.
EDGE_FILLET = dict(r=1.0, steps=10, wall_out=64.8)
OLED_BEVEL = dict(w=0.3, d=0.3, face=-15.0)


# The pocket for the SPS30's fixation clip also goes right through the bottom wall as a third vent, at the
# pocket's size (10.6 x 1.8 mm) with R0.5 corners. The SPS30's body covers it on the inside, so it vents
# the case, not the sensor.
SPS30_CLIP_VENT = dict(r=0.5)


def sps30_clip_vent_rect():
    """(y0, y1, z0, z1) of the third vent: the fixation clip's pocket."""
    f = SPS30_FIX_CLIP
    cy0, cy1 = sorted((sps30_y(f["d"][0] - 0.3), sps30_y(f["d"][1] + 0.3)))
    cz0, cz1 = sorted((sps30_z(-0.3), sps30_z(f["depth"] + 0.3)))
    return cy0, cy1, cz0, cz1


def sps30_clip_vent():
    y0, y1, z0, z1 = sps30_clip_vent_rect()
    r = SPS30_CLIP_VENT["r"]
    return m3.Manifold.batch_hull([m3.Manifold.cylinder(4.7, r, r, 24).rotate([0, 90, 0]).translate([62.3, y, z])
                                   for y in (y0 + r, y1 - r) for z in (z0 + r, z1 - r)])


def sps30_hole_fillets():
    """Round 1 mm fillets on the outside edges of the SPS30's holes (cuts): its two ports and the third vent
    through its fixation clip's pocket."""
    f, c = EDGE_FILLET, SPS30_CHAMBER
    rf, xo = f["r"], f["wall_out"]
    holes = [(y0, y1, z0, z1, c["r"]) for _, y0, y1, z0, z1 in sps30_holes()]
    holes.append((*sps30_clip_vent_rect(), SPS30_CLIP_VENT["r"]))
    out = []
    for y0, y1, z0, z1, r in holes:

        def slab(d):
            g = rf - np.sqrt(max(rf * rf - (rf - d) ** 2, 0.0))       # growth at depth d into the wall
            return [m3.Manifold.cylinder(0.01, r + g, r + g, 32).rotate([0, 90, 0]).translate([xo - d - 0.01, y, z])
                    for y in (y0 + r, y1 - r) for z in (z0 + r, z1 - r)]

        ds = [rf * i / f["steps"] for i in range(f["steps"] + 1)]
        out += [m3.Manifold.batch_hull(slab(a) + slab(b)) for a, b in zip(ds, ds[1:])]
        out.append(m3.Manifold.batch_hull([m.translate([0.6, 0, 0]) for m in slab(0.0)] + slab(0.0)))   # past the face
    return out


def oled_window_bevel(opening):
    """45-degree chamfer round the OLED window's outside edge (cut). opening: the window cut, already shifted."""
    b = OLED_BEVEL
    sec = opening.slice(b["face"] + 0.05)                          # the see-through outline at the face
    outer = sec.offset(b["w"], m3.JoinType.Round, 2.0, 32)
    top = sec.extrude(0.01).translate([0, 0, b["face"] + b["d"] - 0.01])
    low = outer.extrude(0.01).translate([0, 0, b["face"] - 0.01])
    past = outer.extrude(0.6).translate([0, 0, b["face"] - 0.6])
    return m3.Manifold.batch_hull([top, low]) + past


def cover_base():
    """AirGradient's Upper Case after the two slabs, its window, standoffs and moved posts removed,
    before the LIFT slab. Also returns the window's empty shape, to cut again at OLED_SHIFT."""
    cover = shorten(to_manifold(load_stl(BASE / FRONT)))
    # move the OLED window: fill AirGradient's (up to its outer face) and cut the same shape at OLED_SHIFT
    w = WINDOW_AG
    region = box(w["x0"], w["x1"], w["y0"], w["y1"], -20.0, FACE)
    opening = region - cover
    cover = cover + (region ^ cover.hull())
    # remove the DIY PRO board's four standoffs and the case screw post that the SPS30 now covers
    gone = []
    for sx, sy in [st for st in STANDOFFS if st[0] > 0]:    # the top two go with the removed slab
        y0, y1 = (-28.0, -19.9) if sy > -80 else (-145.4, -137.2)
        gone.append(box(sx - 5.5, sx + 5.5, y0, y1, FACE, 0.5))
    for ox, oy in MOVED_SCREWS:
        x0, x1 = (ox - 2.6, 62.5) if ox > 30 else (TOP_IN_AG + 0.3, ox + 2.6)    # up to the bottom or top wall
        gone.append(box(x0, x1, oy - 6.3, oy + 6.3, FACE, 0.5))
    cover = cover - m3.Manifold.batch_boolean(gone, m3.OpType.Add)
    # fill the shallow pilot dimples the old posts leave in the inside face
    cover = cover + m3.Manifold.batch_boolean(
        [m3.Manifold.cylinder(1.5, 1.6, 1.6, 32).translate([ox, oy, FACE - 1.5]) for ox, oy in MOVED_SCREWS], m3.OpType.Add)
    # and the DIY PRO standoffs' screw holes in the face
    cover = cover + m3.Manifold.batch_boolean(
        [m3.Manifold.cylinder(1.6, 1.7, 1.7, 32).translate([sx, sy, FACE - 1.6]) for sx, sy in STANDOFFS if sx > 0], m3.OpType.Add)
    return cover, opening


def flatten_sides(cover):
    """Make the inside faces of both side walls flat (FLAT_SIDES): trim what leans in, fill what leans out."""
    f = FLAT_SIDES
    xa, xb = f["x"]
    (yl, yr), o = f["y"], OUTER["side"]
    trim = [box(xa, xb, yl - 1.5, yl, FACE, SEAM + 1), box(xa, xb, yr, yr + 1.5, FACE, SEAM + 1)]
    fill = [box(xa, xb, yl, SIDE_WALLS[0] + 2.8, FACE - 0.5, SEAM), box(xa, xb, SIDE_WALLS[1] - 2.8, yr, FACE - 0.5, SEAM)]
    return cover - m3.Manifold.batch_boolean(trim, m3.OpType.Add) + m3.Manifold.batch_boolean(fill, m3.OpType.Add)


# "Ag" (AirGradient) engraved in the front face, read from the front: DejaVu Sans Bold (it comes with
# matplotlib), capital 22 mm high, 0.6 mm deep (1.4 mm of the 2 mm face left), centred in the plain part of
# the face left of the OLED window (over the SPS30 and S2 Mini: no openings there). It prints face down,
# so the letters are recesses in the first layers: no supports. The islands inside the letters (the A's
# triangle, the g's bowl) are separate patches on the bed in those layers; at this size they are 26 and
# 52 mm^2 (11 and 21 at 14 mm), big enough to stick. Paint or a paint marker rubbed into the letters and
# wiped off the face gives contrast.
FRONT_MARK = dict(text="Ag", cap=22.0, depth=0.6, centre=(38.2, -59.0))   # centre: (x, y) of the text's box


def front_mark_outline():
    """The mark's outline as a CrossSection in the build frame's (x, y): read from the front, its right is
    -y and its up is -x."""
    from matplotlib.font_manager import FontProperties
    from matplotlib.textpath import TextPath
    fm = FRONT_MARK
    fp = FontProperties(family="DejaVu Sans", weight="bold")
    cap = TextPath((0, 0), "H", size=100, prop=fp).get_extents().height
    path = TextPath((0, 0), fm["text"], size=100.0 * fm["cap"] / cap, prop=fp)
    polys = [np.asarray(p) for p in path.to_polygons() if len(p) >= 3]
    lo, hi = np.min([p.min(0) for p in polys], 0), np.max([p.max(0) for p in polys], 0)
    uc, vc = (lo + hi) / 2
    xc, yc = fm["centre"]
    out = [[(xc - (v - vc), yc - (u - uc)) for u, v in p] for p in polys]
    return m3.CrossSection(out, m3.FillRule.EvenOdd)


def front_mark_cut():
    fm = FRONT_MARK
    return m3.Manifold.extrude(front_mark_outline(), fm["depth"] + 0.1).translate([0, 0, -15.1])


# LED bar (firmware LED_BAR_PIN GPIO18, LED_BAR_COUNT 11): 11 LEDs of a 2.7 mm wide WS2812B-2020 strip
# (160 LEDs/m, 6.25 mm pitch), lying LEDs-down on the front face in the band between the dust trays and the
# modules, centred left-right on the front. Each LED sits in its own pocket in the face, which locates the
# strip and keeps the colours apart; window "skin": the pocket stops 0.4 mm short of the outer face (2 layers,
# printed first, face down: the light shows through in white or light filament, the bar is hidden when off);
# "open": the pocket goes through (any filament). The strip is held with dots of hot glue on its back
# (no hooks).
LED_BAR = dict(n=11, pitch=6.25, yc=-82.5, x=14.8, fpc=(2.7, 0.15), led=(2.0, 0.85), pocket=(2.4, 3.0),
               window="skin", skin=0.4)


def led_bar_y():
    lb = LED_BAR
    return [lb["yc"] + (k - (lb["n"] - 1) / 2) * lb["pitch"] for k in range(lb["n"])]


def led_bar_fpc():
    lb = LED_BAR
    w, _ = lb["fpc"]
    ys = led_bar_y()
    return lb["x"] - w / 2, lb["x"] + w / 2, min(ys) - 3.5, max(ys) + 3.5      # x0, x1, y0, y1 (pads past the ends)


def led_bar_cuts():
    lb = LED_BAR
    px, py = lb["pocket"]
    z0 = -15.0 + lb["skin"] if lb["window"] == "skin" else -16.0
    return [box(lb["x"] - px / 2, lb["x"] + px / 2, y - py / 2, y + py / 2, z0, FACE + 0.01) for y in led_bar_y()]


def led_bar_model():
    """The strip in place: FPC on the face, LEDs in their pockets (for the viewer and the assembly)."""
    lb = LED_BAR
    x0, x1, y0, y1 = led_bar_fpc()
    lw, lh = lb["led"]
    parts = [box(x0, x1, y0, y1, FACE, FACE + lb["fpc"][1])]
    parts += [box(lb["x"] - lw / 2, lb["x"] + lw / 2, y - lw / 2, y + lw / 2, FACE - lh, FACE) for y in led_bar_y()]
    return m3.Manifold.batch_boolean(parts, m3.OpType.Add)


# Optional light sensor (front cover variant stl/front-cover-gy302.stl): a GY-302 module (ROHM BH1750,
# 18.5 x 13.9 mm, 1.6 mm PCB) lying flat on the inside face under the S2 Mini (which stands 4.1 mm off the
# face), components and sensor toward the front, between the side of the "Ag" mark and the OLED. Its two
# 3 mm mounting holes (2.6 mm from the end, 2.5 mm from the long edges) go over pegs on 1.2 mm standoffs,
# its header end (5 pads) toward the bottom wall rests on two small corner standoffs; the BH1750 sits
# centred across the board, 6.9 mm from the hole end, behind a cone through the front wall (2.5 mm across
# inside, 5.5 mm outside). Fix it with a dot of hot glue; solder wires to the pads.
LIGHT_SENSOR = dict(board=(18.5, 13.9, 1.6), x0=32.9, yc=-88.25, stand=1.2,
                    holes=dict(end=2.6, edge=2.5, d=3.0), peg=dict(d=2.6, pad=4.0, above=1.2),
                    chip=dict(from_end=6.9, size=(3.0, 1.6, 0.75)), ldo=(2.9, 1.6, 1.1),
                    corner=1.0, window=dict(d_in=2.5, d_out=5.5))


def light_sensor_rect():
    ls = LIGHT_SENSOR
    L, W, _ = ls["board"]
    return ls["x0"], ls["x0"] + L, ls["yc"] - W / 2, ls["yc"] + W / 2


def light_sensor_window_centre():
    ls = LIGHT_SENSOR
    return ls["x0"] + ls["chip"]["from_end"], ls["yc"]


def light_sensor_parts():
    """Standoffs with pegs through the two mounting holes, and two corner standoffs at the header end."""
    ls = LIGHT_SENSOR
    x0, x1, y0, y1 = light_sensor_rect()
    h, g, st = ls["holes"], ls["peg"], ls["stand"]
    out = []
    for y in (y0 + h["edge"], y1 - h["edge"]):
        x = x0 + h["end"]
        out.append(m3.Manifold.cylinder(st + 0.4, g["pad"] / 2, g["pad"] / 2, 40).translate([x, y, FACE - 0.4]))
        out.append(m3.Manifold.cylinder(st + g["above"] + 0.4, g["d"] / 2, g["d"] / 2, 32).translate([x, y, FACE - 0.4]))
    c = ls["corner"]
    out.append(box(x1 - c, x1, y0, y0 + c, FACE - 0.4, FACE + st))
    out.append(box(x1 - c, x1, y1 - c, y1, FACE - 0.4, FACE + st))
    return out


def light_sensor_cut():
    w = LIGHT_SENSOR["window"]
    x, y = light_sensor_window_centre()
    h = (FACE + 0.01) - (-15.1)
    k = (w["d_out"] - w["d_in"]) / 2 / (FACE - (-15.0))                 # radius change per mm
    r_lo = w["d_out"] / 2 + 0.1 * k
    r_hi = w["d_in"] / 2 - 0.01 * k
    return m3.Manifold.cylinder(h, r_lo, r_hi, 64).translate([x, y, -15.1])


def light_sensor_model():
    """The GY-302 in place: PCB on its standoffs, BH1750 and regulator toward the face (viewer and assembly)."""
    ls = LIGHT_SENSOR
    x0, x1, y0, y1 = light_sensor_rect()
    t, st = ls["board"][2], ls["stand"]
    pcb = box(x0, x1, y0, y1, FACE + st, FACE + st + t)
    for y in (y0 + ls["holes"]["edge"], y1 - ls["holes"]["edge"]):
        pcb = pcb - m3.Manifold.cylinder(t + 1, ls["holes"]["d"] / 2, ls["holes"]["d"] / 2, 32).translate([x0 + ls["holes"]["end"], y, FACE + st - 0.5])
    cx, cy = light_sensor_window_centre()
    cl, cw, ch = ls["chip"]["size"]
    chip = box(cx - cw / 2, cx + cw / 2, cy - cl / 2, cy + cl / 2, FACE + st - ch, FACE + st)
    ll, lw, lh = ls["ldo"]
    ldo = box(x1 - 6.0, x1 - 6.0 + lw, y1 - 4.5 - ll, y1 - 4.5, FACE + st - lh, FACE + st)
    return m3.Manifold.batch_boolean([pcb, chip, ldo], m3.OpType.Add)


BARE = False        # True: front_cover() without the module clips, holders and the SPS30 holes (editor shell)


def front_cover_ag():
    """AirGradient's Upper Case: USB opening and extra vents in its walls, clips on the inside face."""
    cover, opening = cover_base()
    window = opening.translate([OLED_SHIFT[0], OLED_SHIFT[1], 0.0])
    cover = lift(cover) - window - oled_window_bevel(window) - usb_cut() - vent_cuts()
    # AirGradient's glass pocket and PCB recess are for their module: fill them and cut a pocket for this one
    p = OLED_POCKET
    gx0, gx1, gy0, gy1 = oled_glass_box()
    cover = cover + box(18.0, 56.0, -134.0, -95.5, p["floor"], FACE)
    cover = cover - box(gx0 - p["clr"], gx1 + p["clr"], gy0 - p["clr"], gy1 + p["clr"], p["floor"], FACE + 0.05)
    fr, px0, gyc = OLED_FLEX_ROOM, gx0 - p["clr"], (gy0 + gy1) / 2
    cover = cover - box(px0 - fr["strip"], px0 + 0.1, gy0 - p["clr"], gy1 + p["clr"], p["floor"], FACE + 0.05)
    cover = cover - box(px0 - fr["bay"], px0 + 0.1, gyc - fr["bay_w"] / 2, gyc + fr["bay_w"] / 2, p["floor"], FACE + 0.05)
    # the fill's face and the pocket's floor meet at the floor height and leave a zero-thickness skin over
    # the window: cut the window's see-through outline through it again
    see = window.slice(p["floor"] - 0.02)
    cover = cover - m3.Manifold.extrude(see, 0.6).translate([0, 0, p["floor"] - 0.1])
    cover = flatten_sides(cover)
    # new posts for those screws
    for nx, ny in MOVED_SCREWS.values():
        post = m3.Manifold.cylinder(POST_TOP - FACE + 0.4, POST_R, POST_R, 48).translate([nx, ny, FACE - 0.4])
        pilot = m3.Manifold.cylinder(POST_TOP - FACE - 2.0, PILOT_R, PILOT_R, 24).translate([nx, ny, FACE + 2.5])
        wall = SIDE_WALLS[0] if ny > -82.5 else SIDE_WALLS[1]
        web = box(nx - 0.8, nx + 0.8, *sorted((ny, wall + (0.4 if wall > ny else -0.4))), FACE - 0.4, -1.4)   # below the back case's tongue
        cover = cover + ((post + web) - pilot)
    if BARE:                                    # the shell only, for the module layout editor
        return cover
    parts = [cover] + wall_board_holders() + side_board_holders() + mcu_holders()
    for name, v in MODULES.items():
        parts += clips(v["x0"], v["x1"], v["y0"], v["y1"], v["shelf"], v["t"], v["lips"], only_y0=v.get("only_y0"), skip=v.get("skip", ()),
                       snap=name not in NO_SNAP, short=v.get("short"), rise=GUIDE_RISE.get(name, 0.0))
    return m3.Manifold.batch_boolean(parts, m3.OpType.Add)


# Two 30 x 10 x 2 mm block magnets in the back, to hang the monitor on a steel surface. Each sits in a
# pocket sunk into the back plate from the inside, 1 mm larger than the magnet (0.5 mm all round), that
# stops MAGNETS["skin"] short of the outer face, so only that much plastic is between magnet and wall; the
# plate is thinner than the magnet, so a low rim on the inner face (MAGNETS["wall"] wide) makes up the
# rest and the magnet ends flush with it. Long side up-down, left and right of the keyhole, over the
# SPS30 and over the OLED. Glue them in.
MAGNETS = dict(l=30.0, w=10.0, t=2.0, clr=0.5, wall=1.2, skin=0.6, centres=((36.0, -40.5), (36.0, -124.5)))
BACK_OUT_Z = OUTER["back_z"] - OUTER["back"]          # the back's outer face (8.3)
MAGNET_TOP = BACK_OUT_Z - MAGNETS["skin"]               # the magnet's outer face (7.7)
MAGNET_BOTTOM = MAGNET_TOP - MAGNETS["t"]               # its inner face, flush with the rim (5.7)


def magnet_rims():
    g = MAGNETS
    L, W = g["l"] + 2 * g["clr"], g["w"] + 2 * g["clr"]
    return [box(cx - L / 2 - g["wall"], cx + L / 2 + g["wall"], cy - W / 2 - g["wall"], cy + W / 2 + g["wall"],
                MAGNET_BOTTOM, BACK_IN) for cx, cy in g["centres"]]


def magnet_pockets():
    g = MAGNETS
    L, W = g["l"] + 2 * g["clr"], g["w"] + 2 * g["clr"]
    return [box(cx - L / 2, cx + L / 2, cy - W / 2, cy + W / 2, MAGNET_BOTTOM - 0.1, MAGNET_TOP) for cx, cy in g["centres"]]


def magnet_models():
    g = MAGNETS
    return [box(cx - g["l"] / 2, cx + g["l"] / 2, cy - g["w"] / 2, cy + g["w"] / 2, MAGNET_BOTTOM, MAGNET_TOP)
            for cx, cy in g["centres"]]


def back_case_ag():
    """Slim back case: AirGradient's Lower Case below z = BACK_CUT, closed by a flat back plate.

    The seam with the front cover, its vents and the screw bosses are AirGradient's. The plate covers
    the whole outline at the seam, so the back is flat out to straight outer edges. One keyhole at the
    top, with a closed pocket inside for the screw head; four countersunk M2 holes for the case screws.
    """
    lower = shorten(to_manifold(load_stl(BASE / BACK)))
    keep = lower ^ box(-80, 80, -170, 10, -5, BACK_CUT)
    for ox, oy in MOVED_SCREWS:
        x0, x1 = (ox - 4.8, 62.3) if ox > 30 else (TOP_IN_AG + 0.5, ox + 4.8)
        keep = keep - box(x0, x1, oy - 6.5, oy + 6.5, -5, BACK_CUT + 1)      # old boss
    keep, lower = lift(keep), lift(lower)
    outline = lower.slice(BACK_CUT - 0.5)
    outline = m3.CrossSection.hull(outline)                      # outer outline at the seam, no holes
    top = BACK_IN + BACK_T
    band = (outline - outline.offset(-BACK_WALL, m3.JoinType.Round)).extrude(BACK_IN - BACK_CUT + 0.4)
    band = band.translate([0, 0, BACK_CUT - 0.2])
    plate = outline.extrude(BACK_T + 0.2).translate([0, 0, BACK_IN - 0.2])
    bosses = [m3.Manifold.cylinder(BACK_IN - POST_TOP, POST_R + 0.3, POST_R + 0.3, 48).translate([sx, sy, POST_TOP + 0.05])
              for sx, sy in CASE_SCREWS]                   # from the front cover's posts up to the back
    p, w = KEYHOLE_POCKET, KEYHOLE_WALL
    boss = box(p["x0"] - w, p["x1"] + w, p["y0"] - w, p["y1"] + w, p["z0"] - w, BACK_IN)
    case = m3.Manifold.batch_boolean([keep, band, plate, boss] + bosses + magnet_rims(), m3.OpType.Add)
    k = KEYHOLE
    key = (m3.CrossSection.circle(k["head_r"], 64).translate([k["x"], k["y"]])
           + m3.CrossSection.square([k["slot_l"], k["slot_w"]]).translate([k["x"] - k["slot_l"], k["y"] - k["slot_w"] / 2])
           + m3.CrossSection.circle(k["slot_w"] / 2, 32).translate([k["x"] - k["slot_l"], k["y"]]))
    cuts = [key.extrude(BACK_T + 1).translate([0, 0, BACK_IN - 0.5]),
            box(p["x0"], p["x1"], p["y0"], p["y1"], p["z0"], BACK_IN + 0.01)] + magnet_pockets()
    for sx, sy in CASE_SCREWS:
        cuts.append(m3.Manifold.cylinder(top + 5, SCREW_R, SCREW_R, 32).translate([sx, sy, -5]))
        cuts.append(m3.Manifold.cylinder(SCREW_HEAD_R - SCREW_R + 0.01, SCREW_R, SCREW_HEAD_R + 0.01, 48)
                    .translate([sx, sy, top - (SCREW_HEAD_R - SCREW_R)]))
    return case - m3.Manifold.batch_boolean(cuts, m3.OpType.Add)


def seam_outline():
    """Outer outline of the walls (AirGradient's Lower Case at the old seam, shortened)."""
    return m3.CrossSection.hull(lift(shorten(to_manifold(load_stl(BASE / BACK)))).slice(BACK_CUT - 0.5))


def seam_slot_cuts():
    """AirGradient's seam vents (4 mm high, round-ended, at z = -2..2, half in each part before) as
    closed slots through the front cover's top and bottom walls."""
    cuts = []
    for xa, xb in ((TOP_IN - WALL - 1.0, TOP_IN + 0.5), (62.3, 62.8 + WALL + 1.0)):
        for i, (y0, y1) in enumerate(SEAM_SLOTS):
            if xa > 30 and (1, i) in VENT_SKIP:
                continue
            ends = [m3.Manifold.cylinder(xb - xa, 2.0, 2.0, 32).rotate([0, 90, 0]).translate([xa, y, 0.0])
                    for y in (y0 + 2.0, y1 - 2.0)]
            cuts.append(m3.Manifold.batch_hull(ends))
    return cuts


def outer_skin():
    """The new outside: the walls' outline taken in by OUTER["side"], from the front face (taken in by
    OUTER["front"], with its edge rounded again, in 0.1 mm steps) to the flat back (taken in by OUTER["back"])."""
    o, r = OUTER, OUTER["round"]
    outline = seam_outline()
    zf, zb = o["front_z"] + o["front"], o["back_z"] - o["back"]
    layers = [outline.offset(-o["side"], m3.JoinType.Round).extrude(zb - (zf + r)).translate([0, 0, zf + r])]
    n = 10
    for k in range(n):                                   # the front edge's round, a step per 0.1 mm
        z0 = zf + k * r / n
        dz = (zf + r) - (z0 + r / n / 2)
        inset = r - np.sqrt(max(r * r - dz * dz, 0.0))
        layers.append(outline.offset(-o["side"] - inset, m3.JoinType.Round).extrude(r / n + 0.001).translate([0, 0, z0]))
    return m3.Manifold.batch_boolean(layers, m3.OpType.Add)


def front_cover(light_sensor=False):
    """Front cover with its walls run straight up to SEAM: all the vents are in it. light_sensor: the
    variant with the GY-302 standoffs and window (LIGHT_SENSOR)."""
    cover_ag = front_cover_ag()
    outer = seam_outline()
    inner = outer.offset(-WALL, m3.JoinType.Round)
    band = (outer - inner).extrude(SEAM + 3.0).translate([0, 0, -3.0])
    parts = [cover_ag, band]
    pilots = []
    for nx, ny in MOVED_SCREWS.values():          # posts and their webs up to the seam
        wall = SIDE_WALLS[0] if ny > -82.5 else SIDE_WALLS[1]
        parts.append(m3.Manifold.cylinder(SEAM - POST_TOP + 0.1, POST_R, POST_R, 48).translate([nx, ny, POST_TOP - 0.1]))
        parts.append(box(nx - 0.8, nx + 0.8, *sorted((ny, wall + (0.4 if wall > ny else -0.4))), -1.5, SEAM))
        pilots.append(m3.Manifold.cylinder(SEAM - FACE, PILOT_R, PILOT_R, 24).translate([nx, ny, FACE + 2.5]))
    tr, p, w = TRAY, KEYHOLE_POCKET, KEYHOLE_WALL
    pocket_room = box(p["x0"] - w - 0.25, p["x1"] + w + 0.25, p["y0"] - w - 0.25, p["y1"] + w + 0.25, p["z0"] - w - 0.25, 20)
    for y0, y1 in SEAM_SLOTS:
        x0 = TOP_IN + tr["gap"]
        parts.append(box(x0, x0 + tr["t"], y0 - tr["over"], y1 + tr["over"], FACE - 0.4, tr["z1"]) - pocket_room)
    ch_ribs, ch_slots = sps30_chambers() if not BARE else ([], [])
    if not BARE:
        ch_slots += sps30_hole_fillets() + [door_slot_cut()]
        ch_ribs = ch_ribs + door_clips()
    parts += ch_ribs
    if light_sensor:
        parts += light_sensor_parts()
    cuts = ([light_sensor_cut()] if light_sensor else []) + led_bar_cuts() + seam_slot_cuts() + pilots + ch_slots + [usb_cut(), vent_cuts(), scd41_vent_cuts(), sgp41_grille_cut(), usb_slash_cut(),
                                                 front_mark_cut()]
    cover = m3.Manifold.batch_boolean(parts, m3.OpType.Add) - m3.Manifold.batch_boolean(cuts, m3.OpType.Add)
    return cover ^ outer_skin()


def back_case():
    """Back case: the flat back with a 2 mm rim above SEAM, a straight lip inside the rim, the keyhole's
    screw-head pocket and short bosses for the four case screws."""
    back_ag = back_case_ag()
    keep = back_ag ^ box(-80, 80, -170, 10, SEAM, 20)
    p, w = KEYHOLE_POCKET, KEYHOLE_WALL
    pocket = back_ag ^ box(p["x0"] - w - 0.1, p["x1"] + w + 0.1, p["y0"] - w - 0.1, p["y1"] + w + 0.1, -5, SEAM + 0.01)
    inner = seam_outline().offset(-WALL, m3.JoinType.Round)
    g, t = SEAM_LIP["gap"], SEAM_LIP["t"]
    lip = (inner.offset(-g, m3.JoinType.Round) - inner.offset(-g - t, m3.JoinType.Round)).extrude(SEAM_LIP["h"] + 0.01)
    lip = lip.translate([0, 0, SEAM - SEAM_LIP["h"]])
    lip = lip + (inner - inner.offset(-g - t, m3.JoinType.Round)).extrude(BACK_IN - SEAM + 0.05).translate([0, 0, SEAM])
    notches = []
    for nx, ny in MOVED_SCREWS.values():          # around the front cover's posts and webs
        wall = SIDE_WALLS[0] if ny > -82.5 else SIDE_WALLS[1]
        notches.append(m3.Manifold.cylinder(SEAM_LIP["h"] + 0.5, POST_R + 0.4, POST_R + 0.4, 48).translate([nx, ny, SEAM - SEAM_LIP["h"] - 0.5]))
        notches.append(box(nx - 1.2, nx + 1.2, *sorted((ny, wall + (1 if wall > ny else -1))), SEAM - SEAM_LIP["h"] - 0.5, SEAM))
    lip = lip - m3.Manifold.batch_boolean(notches, m3.OpType.Add)
    back = m3.Manifold.batch_boolean([keep, pocket, lip], m3.OpType.Add)
    return back ^ outer_skin()


SPS30_COLORS = dict(lid="#7ab929", base="#2b2d31", metal="#c2c6cb", label="#f3f3ef", dark="#1b1c1f",
                    connector="#ebe6d8", screw="#9aa0a6")


def sps30_model():
    """A detailed SPS30 after Sensirion's datasheet (fig. 7): 40.6 x 40.6 x 12.2 body, green lid and black base,
    metal opening face with the inlet and outlet slits, the fixation clip, latch windows, the label with a QR
    pattern, the lid screw, the logo plate, and the JST ZHR-5 socket in the opposite face. Built in its own
    frame (w from the opening face, a from the small-opening end, h from the lid; right-handed, so the real
    part, not its mirror image) and turned 180 degrees about z into place at MODULES["SPS30"].
    Returns {colour key: Manifold} in model coordinates."""
    L, T = 40.6, 12.2
    lb = box
    body = rounded_rect(0, L, 0, L, 1.0).extrude(T)
    H_SPLIT, M_TOP = 7.4, 2.6
    metal = body ^ lb(0, 0.5, 0, L, M_TOP, T)
    lid = (body ^ lb(-1, L + 1, -1, L + 1, 0, H_SPLIT)) - metal
    base = (body ^ lb(-1, L + 1, -1, L + 1, H_SPLIT, T)) - metal
    dark, label, conn, screw, cuts = [], [], [], [], []
    slits = [(*SPS30_PORTS["inlet"], 4.8, 6.4), (*SPS30_PORTS["inlet"], 7.95, 9.55),
             (*SPS30_PORTS["outlet"], 7.2, 8.5), (*SPS30_PORTS["outlet"], 9.4, 10.7)]
    for a0, a1, h0, h1 in slits:                       # recessed slits, dark at the bottom
        cuts.append(lb(-0.1, 3.0, a0, a1, h0, h1))
        dark.append(lb(2.6, 3.0, a0, a1, h0, h1))
    for a in (2.2, 17.3, 25.0, 35.3):                  # latch windows, both faces
        cuts.append(lb(-0.1, 0.6, a - 0.65, a + 0.65, 1.0, 2.3))
        cuts.append(lb(L - 0.6, L + 0.1, a - 0.65, a + 0.65, 1.0, 2.3))
    c0, c1, ch0, ch1 = 27.4, 38.2, 4.6, 8.6            # JST ZHR-5 socket opening in the far face
    cuts.append(lb(L - 4.0, L + 0.1, c0, c1, ch0, ch1))
    housing = lb(L - 4.0, L - 0.3, c0 + 0.2, c1 - 0.2, ch0 + 0.2, ch1 - 0.2)
    cavity = lb(L - 2.6, L, c0 + 0.9, c1 - 0.9, ch0 + 0.8, ch1 - 0.8)
    conn.append(housing - cavity)
    dark.append(lb(L - 2.65, L - 2.55, c0 + 0.9, c1 - 0.9, ch0 + 0.8, ch1 - 0.8))
    screw += [lb(L - 2.55, L - 1.2, 32.8 + (i - 2) * 1.5 - 0.25, 32.8 + (i - 2) * 1.5 + 0.25, 6.35, 6.85) for i in range(5)]
    # lid face (h = 0), after the datasheet drawing and a photo of a real one: the black panel round the
    # label (stepped), the label with a QR pattern, three text lines and the serial number, the lid screw at
    # the panel's corner, the embossed logo plate, and the filter window at the fixation clip
    cuts += [lb(0.3, 18.8, 21.2, 40.3, -0.1, 0.3), lb(18.8, 28.7, 24.7, 40.3, -0.1, 0.3)]
    dark += [lb(0.3, 18.8, 21.2, 40.3, -0.02, 0.3), lb(18.8, 28.7, 24.7, 40.3, -0.02, 0.3)]
    label.append(lb(4.2, 17.6, 22.4, 34.6, -0.12, -0.01))
    rng = np.random.default_rng(30)
    cell = 0.62
    for i in range(8):
        for j in range(8):
            finder = (i < 2 and j < 2) or (i < 2 and j > 5) or (i > 5 and j < 2)
            if finder or rng.random() < 0.45:
                dark.append(lb(10.6 + i * cell, 10.6 + (i + 1) * cell, 23.2 + j * cell, 23.2 + (j + 1) * cell, -0.17, -0.11))
    for w0, a1 in ((15.6, 32.0), (13.6, 32.6), (11.6, 32.6)):          # SPS30 / year / date
        dark.append(lb(w0, w0 + 0.8, 29.4, a1, -0.17, -0.11))
    dark.append(lb(5.2, 6.0, 23.2, 33.8, -0.17, -0.11))                # serial number
    screw.append(m3.Manifold.cylinder(0.25, 1.5, 1.5, 32).translate([22.2, 21.9, -0.2]))
    dark.append(lb(22.1, 22.3, 20.8, 23.0, -0.25, -0.18))
    logo = rounded_rect(31.7, 36.4, 6.2, 30.1, 1.2).extrude(0.1).translate([0, 0, -0.1])
    cuts.append(lb(-0.1, 3.0, 4.5, 15.5, -0.1, 0.8))                    # filter window over the fixation clip
    label.append(lb(0.2, 3.0, 4.5, 15.5, 0.7, 0.8))
    f = SPS30_FIX_CLIP                                  # fixation clip on the opening face, at the lid edge
    clip = lb(-f["proud"], 0.01, f["d"][0], f["d"][1], 0, f["depth"])
    cut = m3.Manifold.batch_boolean(cuts, m3.OpType.Add)
    darkm = m3.Manifold.batch_boolean(dark, m3.OpType.Add)
    parts = dict(lid=(lid - cut) + clip + logo, base=base - cut, metal=metal - cut, dark=darkm,
                 label=m3.Manifold.batch_boolean(label, m3.OpType.Add) - darkm,
                 connector=m3.Manifold.batch_boolean(conn, m3.OpType.Add),
                 screw=m3.Manifold.batch_boolean(screw, m3.OpType.Add) - darkm)
    v = MODULES["SPS30"]
    if SPS30_LID == "back":                             # turned over about y: lid toward the back case
        place = lambda m: m.rotate([0, 180, 0]).translate([v["x1"], v["y0"], FACE + v["shelf"] + v["t"]])
    else:                                               # turned about z: lid on the front face
        place = lambda m: m.rotate([0, 0, 180]).translate([v["x1"], v["y1"], FACE + v["shelf"]])
    return {k: place(m) for k, m in parts.items() if not m.is_empty()}


def module_outlines():
    """Simple solids standing in for the modules (not models of the real boards)."""
    out = []
    for name, v in MODULES.items():
        z = FACE + v["shelf"]
        body = [box(v["x0"], v["x1"], v["y0"], v["y1"], z, z + v["t"])]
        if name == "MCU":
            yc, t, e = (v["y0"] + v["y1"]) / 2, v["t"], v["x1"]                                # e: the USB-C end
            body.append(box(e - 21.0, e - 14.0, yc - 3.5, yc + 3.5, z + t, z + t + 0.9))         # ESP32-S2 (7 x 7 QFN)
            bt = MCU_BUTTONS                                                                      # buttons 0 and RST
            for sy, edge in ((-1, v["y0"]), (1, v["y1"])):
                body.append(box(e - bt["x"][1], e - bt["x"][0], *sorted((edge, edge - sy * bt["inset"])), z + t, z + t + bt["h"]))
                body.append(box(e - 4.3, e - 2.3, *sorted((edge, edge + sy * bt["out"])), z + t + 0.4, z + t + 1.4))
            u = MCU_USB
            body.append(box(e - 7.3, e + u["over"], u["y"] - u["w"] / 2, u["y"] + u["w"] / 2,
                            z + t, z + t + u["h"]))                                               # USB-C
        if name == "SPS30":
            body = list(sps30_model().values())
        if name == "OLED":
            o, fl = OLED_MODULE, OLED_POCKET["floor"]
            yc = (v["y0"] + v["y1"]) / 2
            pcb = box(v["x0"], v["x1"], v["y0"], v["y1"], z, z + v["t"])
            nw, nd = o["notch"]
            cut = [box(v["x0"] - 0.1, v["x0"] + nd, yc - nw / 2, yc + nw / 2, z - 0.1, z + v["t"] + 0.1)]
            h = o["holes"]
            cut += [m3.Manifold.cylinder(v["t"] + 0.2, h["d"] / 2, h["d"] / 2, 24).translate([hx, hy, z - 0.1])
                    for hx in (v["x0"] + h["edge"], v["x1"] - h["edge"]) for hy in (v["y0"] + h["edge"], v["y1"] - h["edge"])]
            pcb = pcb - m3.Manifold.batch_boolean(cut, m3.OpType.Add)
            pn = o["pins"]
            px = v["x1"] - pn["edge"]
            pins = [box(px - 0.32, px + 0.32, yc + (i - (pn["n"] - 1) / 2) * pn["pitch"] - 0.32,
                        yc + (i - (pn["n"] - 1) / 2) * pn["pitch"] + 0.32, z + v["t"], z + v["t"] + 1.0) for i in range(pn["n"])]
            body = [pcb, box(*oled_glass_box(), fl, fl + o["glass_t"])] + pins                 # glass on the pocket floor
        shape = m3.Manifold.batch_boolean(body, m3.OpType.Add)
        if name == "MCU":                                                                     # mounting holes
            h = MCU_HOLES
            for hy in (v["y0"] + h["edge"], v["y1"] - h["edge"]):
                shape = shape - m3.Manifold.cylinder(v["t"] + 1, h["d"] / 2, h["d"] / 2, 24).translate([v["x0"] + h["end"], hy, z - 0.5])
        out.append((name, tris_of(shape)))
    b = WALL_BOARD
    for name, v in WALL_BOARDS.items():
        yc, zc = (v["y0"] + v["y1"]) / 2, b["z0"] + b["h"] / 2
        body = [box(b["x0"], b["x0"] + b["t"], v["y0"], v["y1"], b["z0"], b["z0"] + b["h"]),
                box(b["x0"] + b["t"], b["x0"] + b["t"] + 1.0, yc - 1.5, yc + 1.5, zc - 1.5, zc + 1.5)]   # sensor, facing the wall
        sk = BOARD_SOCKETS
        for ya, yb in ((v["y0"], v["y0"] + sk["d"]), (v["y1"] - sk["d"], v["y1"])):              # sockets at both ends
            body.append(box(b["x0"] + b["t"], b["x0"] + b["t"] + sk["h"], ya, yb, zc - sk["w"] / 2, zc + sk["w"] / 2))
        out.append((name, tris_of(m3.Manifold.batch_boolean(body, m3.OpType.Add))))
    for b in SIDE_BOARDS:
        s, back, _ = _local(b)
        xc, zc, r = (s["x0"] + s["x1"]) / 2, s["z0"] + s["h"] / 2, s["sensor"] / 2
        y1 = s["y0"] + s["t"]
        body = [box(s["x0"], s["x1"], s["y0"], y1, s["z0"], s["z0"] + s["h"]),
                box(xc - r, xc + r, y1, y1 + s["sensor_h"], zc - r, zc + r)]              # sensor, facing the wall
        if s.get("sockets"):
            sk = BOARD_SOCKETS
            for xa, xb in ((s["x0"], s["x0"] + sk["d"]), (s["x1"] - sk["d"], s["x1"])):
                body.append(box(xa, xb, y1, y1 + sk["h"], zc - sk["w"] / 2, zc + sk["w"] / 2))
        out.append((s["name"], tris_of(back(m3.Manifold.batch_boolean(body, m3.OpType.Add)))))
    return out


def main():
    cover = front_cover()
    cover_ls = front_cover(light_sensor=True)
    back = back_case()
    for name, man in (("front cover", cover), ("front cover with GY-302", cover_ls), ("back case", back)):
        print(f"{name}: {man.num_tri()} triangles, genus {man.genus()}, volume {man.volume() / 1000:.2f} cm3, "
              f"status {man.status().name}")
    # the OLED window must be open: no faces (not even a zero-thickness skin) inside its viewing area
    o, v = OLED_MODULE, MODULES["OLED"]
    vx1, vyc = v["x1"] - o["va_from_pins"], (v["y0"] + v["y1"]) / 2
    for cv in (cover, cover_ls):
        cen = tris_of(cv).mean(1)
        inside = (abs(cen[:, 0] - (vx1 - o["va"][0] / 2)) < o["va"][0] / 2 - 0.5) & (abs(cen[:, 1] - vyc) < o["va"][1] / 2 - 0.5)
        assert not inside.any(), f"OLED window closed: {inside.sum()} faces across it"
    # the GY-302 window must be open, and the module must not touch the cover
    wx, wy = light_sensor_window_centre()
    cen = tris_of(cover_ls).mean(1)
    assert not ((abs(cen[:, 0] - wx) < 1.0) & (abs(cen[:, 1] - wy) < 1.0)).any(), "GY-302 window closed"
    ls_man = light_sensor_model()
    pegs = m3.Manifold.batch_boolean([m3.Manifold.cylinder(5, LIGHT_SENSOR["peg"]["d"] / 2, LIGHT_SENSOR["peg"]["d"] / 2, 32)
                                      .translate([light_sensor_rect()[0] + LIGHT_SENSOR["holes"]["end"], y, FACE])
                                      for y in (light_sensor_rect()[2] + 2.5, light_sensor_rect()[3] - 2.5)], m3.OpType.Add)
    assert ((cover_ls - pegs) ^ ls_man).volume() < 1e-3, "GY-302 overlaps the cover"
    cover_t, back_t = tris_of(cover), tris_of(back)
    cover_ls_t = tris_of(cover_ls)
    mods = module_outlines()

    # print orientations: front cover face down, back case outer face down
    c = cover_t.copy(); c[..., 2] -= c[..., 2].min()
    save_stl(OUT / "front-cover.stl", c,
             "Indoor front cover with module clips and USB opening, from AirGradient DIY PRO Upper Case")
    c2 = cover_ls_t.copy(); c2[..., 2] -= c2[..., 2].min()
    save_stl(OUT / "front-cover-gy302.stl", c2,
             "Indoor front cover, variant with the GY-302 (BH1750) light sensor mount and window")
    bk = back_t.copy()
    bk = np.stack([bk[..., 0], -bk[..., 1], -bk[..., 2]], -1)       # 180 deg about x: outer face down
    bk[..., 2] -= bk[..., 2].min()
    save_stl(OUT / "back-case.stl", bk, "Indoor back case, from AirGradient DIY PRO Lower Case")
    sps = np.vstack([tris_of(m) for m in sps30_model().values()])
    save_stl(OUT / "sps30.stl", sps, "Sensirion SPS30 after the datasheet outline, in its place in the enclosure")
    door_t = tris_of(button_door_part())
    # print orientation: lying flat on its SPS30-side face (the rod is as thick as the plate), no supports
    dp = np.stack([door_t[..., 0], door_t[..., 2], -door_t[..., 1]], -1)
    dp -= dp.reshape(-1, 3).min(0)
    save_stl(OUT / "button-door.stl", dp, "Indoor enclosure button-0 door v1, lying flat (no supports)")
    door2_t = tris_of(button_door_part(pad=True))
    dp2 = np.stack([door2_t[..., 0], door2_t[..., 2], -door2_t[..., 1]], -1)
    dp2 -= dp2.reshape(-1, 3).min(0)                         # lying on the same face: the pad on top
    save_stl(OUT / "button-door-v2.stl", dp2, "Indoor enclosure button-0 door v2 (fitting pad), lying flat (no supports)")
    led_t = tris_of(led_bar_model())
    save_stl(OUT / "assembly.stl", np.vstack([cover_t, back_t, door_t, led_t] + [t for _, t in mods]), "Modular indoor assembly")
    save_stl(OUT / "assembly-open.stl", np.vstack([cover_t, door_t, led_t] + [t for _, t in mods]),
             "Modular indoor assembly without the back case")
    return dict(cover=cover_t, cover_ls=cover_ls_t, back=back_t, mods=mods, door=door_t, door2=door2_t, ledbar=led_t,
                gy302=tris_of(ls_man), magnets=tris_of(m3.Manifold.batch_boolean(magnet_models(), m3.OpType.Add)))


if __name__ == "__main__":
    main()
