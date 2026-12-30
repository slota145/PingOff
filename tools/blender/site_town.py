"""The new buildings of the penguin town (docs/references/site_town.jpg): assets/models/site/t_{flats,icecream,pool,play,museum,fountain}.glb.
A crane puts them together: nodes Part0 (the lowest) .. Part3, each with its origin in the middle of its bottom, standing where it belongs. Water is a node
of its own, the seats of the swings are SwaySwing0 and SwaySwing1 with their origin at the beam. The front is -Y, a door is 1.9 m high.
Usage: tools/blender/build.sh "site_town.py [id ...]" """
import math
import os
import sys

import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_clay import SNOW, TAU, Clay, arch, build, disc, made, mix, rect, shrink, smooth  # noqa: E402

EXTRA = {}
Vector_ = np.array
FRONT, BACK, RIGHT, LEFT = 0.0, math.pi, math.pi / 2, -math.pi / 2
CREAM, CREAM_DARK, CREAM_LIGHT = "#f6e6c4", "#d9bf90", "#fff6e2"
GLASS, GLASS_LIGHT, GLASS_DARK = "#79bde3", "#c9ecfa", "#3f7fae"
GOLD, GOLD_DARK, GOLD_LIGHT = "#f7b92f", "#cf8b1a", "#ffdf72"
STONE, STONE_LIGHT, STONE_DARK = "#e4dccb", "#f6f0e3", "#b9ad97"
WATER, WATER_LIGHT, WATER_DEEP = "#4fbce8", "#b4ecfb", "#2f95cf"
GREY, GREY_LIGHT, GREY_DARK = "#a3adc0", "#c8d0de", "#7a859b"
WOOD, WOOD_LIGHT, WOOD_DARK = "#b0713e", "#d09a5e", "#7d4a28"


def sun(p, n, c):
    return mix(mix(c, "#4b3468", 0.16 * max(0.0, -n.z)), "#fff6e0", 0.10 * max(0.0, n.z))


class Parts:
    """Collects the parts of a building; heights go into things.json."""

    def __init__(self, id_):
        self.id, self.heights, self.last = id_, [], None

    def add(self, clay, z):
        self.last = made("Part%d" % len(self.heights), [clay.part()], (0, 0, z))
        self.heights.append(round(z, 3))
        EXTRA[self.id] = {"parts": self.heights}
        return self.last


def pane(c, outline, y, low=GLASS, high=GLASS_LIGHT):
    """Glass: painted, light at the top left."""
    z0, z1 = min(z for _, z in outline), max(z for _, z in outline)
    x0, x1 = min(x for x, _ in outline), max(x for x, _ in outline)
    c.face([(x, y, z) for x, z in outline], [mix(low, high, 0.75 * (z - z0) / (z1 - z0) + 0.35 * (x1 - x) / (x1 - x0) - 0.2) for x, z in outline], out=(0, -1, 0), kind="lit")


def ring_frame(c, outline, y, thick, out, color, edge, n0=0):
    """A soft frame standing out of the wall round an outline; n0 = from which point on (for doors)."""
    big = shrink(outline, -thick)
    n = len(outline)
    mid = Vector((sum(q[0] for q in outline) / n, sum(q[1] for q in outline) / n))
    idx = range(n0, n) if n0 else range(n)
    for i in idx:
        k = (i + 1) % n
        a, b, p, q = Vector(outline[i]), Vector(outline[k]), Vector(big[i]), Vector(big[k])
        da, db = (a - mid).normalized(), (b - mid).normalized()
        f = Vector((0, -1, 0))
        oa, ob = Vector((da.x, 0, da.y)), Vector((db.x, 0, db.y))
        c.face([(a.x, y - out, a.y), (b.x, y - out, b.y), (q.x, y - out, q.y), (p.x, y - out, p.y)], [color, color, edge, edge], [f - oa * 0.5, f - ob * 0.5, f + ob * 0.6, f + oa * 0.6])
        c.face([(p.x, y - out, p.y), (q.x, y - out, q.y), (q.x, y, q.y), (p.x, y, p.y)], color, [oa + f * 0.3, ob + f * 0.3, ob, oa])
        c.face([(a.x, y - out, a.y), (b.x, y - out, b.y), (b.x, y + 0.02, b.y), (a.x, y + 0.02, a.y)], mix(color, "#6b5b70", 0.25), [-oa, -ob, -ob, -oa])


def round_window(c, x, z, y, r=0.40, frame=CREAM, cross=True):
    ring = disc(x, z, r, 14)
    pane(c, ring, y - 0.012)
    ring_frame(c, ring, y, 0.10, 0.08, frame, mix(frame, "#ffffff", 0.5))
    if cross:
        c.box((x, y - 0.03, z), (0.055, 0.05, 2 * r), frame, 0.0, skip=("+y", "+z", "-z"))
        c.box((x, y - 0.034, z), (2 * r, 0.05, 0.055), frame, 0.0, skip=("+y", "+x", "-x"))


def bunting(c, a, b, sag, colors, count=6, wide=0.20, thick=0.018):
    """A cord with small flags."""
    a, b = Vector(a), Vector(b)

    def at(t):
        return a + (b - a) * t - Vector((0, 0, sag * 4 * t * (1 - t)))
    c.tube([at(k / 8) for k in range(9)], thick, "#b98a4a", 4, caps=False)
    d = (b - a).normalized()
    side = Vector((-d.y, d.x, 0)).normalized()
    for k in range(count):
        t = (k + 0.7) / (count + 0.4)
        p = at(t)
        q = [p - d * wide / 2, p + d * wide / 2, p - Vector((0, 0, wide * 1.25))]
        for s in (-1, 1):
            c.face(q, colors[k % len(colors)], out=side * s)


FLAGS = ("#3fb8a6", "#ffc23c", "#ff6f91", "#5aa9e6")


# --- the flats ---

def t_flats():
    """6.4 x 5.4 m, three floors of 2.5 m and a roof."""
    parts = Parts("t_flats")
    w, d, h = 6.0, 5.0, 2.5
    teal, coral, yellow = ("#4fc0ab", "#3aa391", "#7fd8c6"), ("#f47c78", "#dd5f60", "#ff9d97"), ("#ffd057", "#eeb136", "#ffe08a")

    def floor(z, colors, foot=0.30):
        c = Clay(sun)
        main, dark, light = colors
        c.box((0, 0, z + h / 2), (w, d, h), main, 0.12, light, skip=())
        c.box((0, 0, z + foot / 2 + 0.01), (w + 0.32, d + 0.32, foot), main, 0.08, light)
        c.box((0, 0, z + h - 0.07), (w + 0.10, d + 0.10, 0.14), dark, 0.03)
        return c

    def windows(c, z, skip=(), frame=CREAM, cross=True):
        for turn, half, xs in ((FRONT, d / 2, (-2.0, 0.0, 2.0)), (BACK, d / 2, (-2.0, 0.0, 2.0)), (RIGHT, w / 2, (-1.25, 1.25)), (LEFT, w / 2, (-1.25, 1.25))):
            c.at(turn=(0, 0, turn))
            for x in xs:
                if (turn, x) not in skip:
                    round_window(c, x, z + 1.38, -half, 0.40, frame, cross and turn != BACK)
        c.at()
    c = floor(0, teal, 0.36)
    windows(c, 0.05, ((FRONT, 0.0),), "#dfe7ee", False)
    y = -d / 2
    door = arch(-0.60, 0.36, 0.60, 2.18, 8)
    c.at()
    c.plate(door, (), y - 0.02, "#f2a92c")
    ring_frame(c, door, y, 0.17, 0.14, GOLD, GOLD_LIGHT, 1)
    for x in (-0.20, 0.20):
        c.face([(x - 0.012, y - 0.025, 0.36), (x + 0.012, y - 0.025, 0.36), (x + 0.012, y - 0.025, 2.0), (x - 0.012, y - 0.025, 2.0)], GOLD_DARK, out=(0, -1, 0))
    win = arch(-0.30, 1.30, 0.30, 1.84, 6)
    pane(c, win, y - 0.05)
    ring_frame(c, win, y - 0.02, 0.05, 0.05, GOLD_LIGHT, "#ffffff")
    c.ball((0.42, y - 0.09, 1.05), 0.07, "#fff0b0", 8, 5)
    c.box((0, y - 0.36, 0.09), (1.9, 0.76, 0.18), "#c9ccd6", 0.04, "#e6e8ee", skip=("-z",))
    c.box((0, y - 0.26, 0.27), (1.6, 0.50, 0.18), "#d3d6df", 0.04, "#eceef3", skip=("-z",))
    parts.add(c, 0.0)
    c = floor(h, coral)
    windows(c, h, ((FRONT, 0.0),))
    door = arch(-0.36, h + 0.55, 0.36, h + 1.95, 7)
    pane(c, door, y - 0.015)
    ring_frame(c, door, y, 0.11, 0.09, CREAM, CREAM_LIGHT)
    c.box((0, y - 0.03, h + 1.2), (0.055, 0.05, 1.4), CREAM, 0.0, skip=("+y", "+z", "-z"))
    c.box((0, y - 0.34, h + 0.44), (1.90, 0.66, 0.20), "#ff9d97", 0.05, "#ffbdb6", skip=("+y",))
    for x in (-0.86, -0.52, -0.17, 0.17, 0.52, 0.86):
        c.box((x, y - 0.60, h + 0.78), (0.07, 0.07, 0.52), GOLD, 0.0, skip=("+z", "-z"))
    for s in (-1, 1):
        c.box((0.86 * s, y - 0.28, h + 0.78), (0.07, 0.07, 0.52), GOLD, 0.0, skip=("+z", "-z"))
        c.box((0.86 * s, y - 0.30, h + 1.06), (0.10, 0.62, 0.09), GOLD_LIGHT, 0.02)
    c.box((0, y - 0.60, h + 1.06), (1.86, 0.11, 0.10), GOLD_LIGHT, 0.03)
    parts.add(c, h)
    c = floor(2 * h, yellow)
    windows(c, 2 * h)
    parts.add(c, 2 * h)
    # the roof: red tiles falling to the front and the back, cut off flat at the top
    z = 3 * h
    c = Clay(sun)
    red, dark, pale = "#e8503f", "#b93430", "#f5745c"
    a, b, top, flat = w / 2 + 0.34, d / 2 + 0.34, 1.70, 1.05
    aw = a - 0.55
    c.box((0, 0, z + 0.09), (2 * a, 2 * b, 0.18), dark, 0.05, red)
    c.face([(-aw, -flat, z + top), (aw, -flat, z + top), (aw, flat, z + top), (-aw, flat, z + top)], pale, out=(0, 0, 1))
    for s in (-1, 1):  # the gables
        c.face([(s * (a - 0.12), -b + 0.12, z + 0.18), (s * (a - 0.12), b - 0.12, z + 0.18), (s * (aw - 0.05), flat, z + top - 0.05), (s * (aw - 0.05), -flat, z + top - 0.05)], "#d8443a", out=(s, 0, 0.3))
        for t in (-1, 1):
            c.tube([(s * (a - 0.06), t * (b - 0.06), z + 0.20), (s * aw, t * flat, z + top)], 0.10, pale, 6)
        c.tube([(s * aw, -flat, z + top), (s * aw, flat, z + top)], 0.10, pale, 6)
    rows, count = 5, 11
    for turn in (FRONT, BACK):
        c.at(turn=(0, 0, turn))
        for r in range(rows):
            p0, p1 = r / rows, (r + 1) / rows
            y0, y1 = -b + 0.06 + (b - 0.06 - flat) * p0, -b + 0.06 + (b - 0.06 - flat) * p1
            z0, z1 = z + 0.18 + (top - 0.18) * p0, z + 0.18 + (top - 0.18) * p1
            half0, half1 = a - 0.10 - 0.52 * p0, a - 0.10 - 0.52 * p1
            up = Vector((0, -(z1 - z0), y1 - y0)).normalized()
            down = Vector((0, y0 - y1, z0 - z1)).normalized() * 0.10
            for k in range(count):
                u0, u1 = 2 * k / count - 1, 2 * (k + 1) / count - 1
                um = (u0 + u1) / 2
                col = (red, "#dd4638", "#f05f4a")[(k + r) % 3]
                lift = up * 0.085

                def at(u, low):
                    return Vector((u * (half0 if low else half1), y0 if low else y1, z0 if low else z1)) + (lift if low else up * 0.01)
                f = (u1 - u0) * 0.22
                q = [at(u0, True), at(u0 + f, True) + down, at(u1 - f, True) + down, at(u1, True), at(u1, False), at(u0, False)]
                c.face(q, [col, pale, pale, col, col, col], out=up)
                for i in range(3):
                    c.face([q[i], q[i + 1], q[i + 1] - lift, q[i] - lift], dark, out=down)
        c.tube([(-aw, -flat, z + top), (aw, -flat, z + top)], 0.10, pale, 6)
    c.at()
    x, yy = -1.7, -0.45
    c.box((x, yy, z + top + 0.30), (0.95, 0.80, 0.95), "#d9775c", 0.04, "#e8927a")
    for turn, half, off in ((FRONT, 0.40, 0), (BACK, 0.40, 1), (RIGHT, 0.475, 1), (LEFT, 0.475, 0)):
        c.at((x, yy, 0), (0, 0, turn))
        for r in range(3):
            for k in range(2):
                m = (-0.02, 0.10)[(r + off) % 2]
                x0, x1 = ((-0.36, m - 0.02), (m + 0.02, 0.36))[k]
                c.face([(x0, -half - 0.006, z + top + 0.14 + r * 0.20), (x1, -half - 0.006, z + top + 0.14 + r * 0.20), (x1, -half - 0.006, z + top + 0.30 + r * 0.20), (x0, -half - 0.006, z + top + 0.30 + r * 0.20)],
                       ("#e88a6d", "#cf6a50", "#f09a7e")[(r + k + off) % 3], out=(0, -1, 0))
    c.at().box((x, yy, z + top + 0.84), (1.16, 1.0, 0.26), "#e9e3dc", 0.06, "#ffffff")
    c.face([(x - 0.30, yy - 0.22, z + top + 0.975), (x + 0.30, yy - 0.22, z + top + 0.975), (x + 0.30, yy + 0.22, z + top + 0.975), (x - 0.30, yy + 0.22, z + top + 0.975)], "#4b3f49", out=(0, 0, 1))
    c.snow((1.45, -0.15, z + top), (1.25, 0.75, 0.20), 0.5, 14)
    slope = math.atan2(top - 0.18, b - 0.06 - flat)
    for px, py, sx, seed in ((-2.6, -b + 0.55, 0.62, 1.0), (1.7, -b + 0.50, 0.85, 2.2), (0.8, b - 0.8, 0.9, 0.4)):
        s = 1 if py < 0 else -1
        zz = z + 0.18 + (abs(-b + 0.06 - (py if py < 0 else -py))) * math.tan(slope)
        c.at((px, py, zz + 0.07), (s * slope, 0, 0)).snow((0, 0, 0), (sx, 0.42, 0.17), seed, 12)
    c.at()
    bunting(c, (a - 0.10, -1.35, z + 1.35), (a - 0.10, 1.35, z + 1.35), 0.25, FLAGS, 5)
    parts.add(c, z)


# --- the ice cream parlour ---

def rounded(w, d, r, n=4):
    """A rectangle with round corners as (x, y), against the clock."""
    out = []
    for cx, cy, a0 in ((w / 2 - r, -d / 2 + r, -math.pi / 2), (w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, math.pi / 2), (-w / 2 + r, -d / 2 + r, math.pi)):
        out += [(cx + r * math.cos(a0 + math.pi / 2 * k / n), cy + r * math.sin(a0 + math.pi / 2 * k / n)) for k in range(n + 1)]
    return out


def lay(c, outline, z0, z1, color, bevel=0.06, edge=None, hole=None, bottom=True, top=True, kind="soft"):
    """A flat thing with this outline seen from above, from z0 to z1; hole = an outline cut out of it, with walls."""
    edge = color if edge is None else edge
    old = c.m
    c.m = old @ Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Diagonal((1, 1, -1, 1))
    # now (x, y, z) -> x stays, the local z is the old y, the local y is the height
    q = [tuple(p) for p in outline]
    in_ = shrink(q, bevel) if bevel else q
    n = len(q)
    for i in range(n if bevel else 0):
        k = (i + 1) % n
        da, db = _side(q, i), _side(q, k)
        up = Vector((0, 1, 0))
        c.face([(in_[i][0], z1, in_[i][1]), (in_[k][0], z1, in_[k][1]), (q[k][0], z1 - bevel, q[k][1]), (q[i][0], z1 - bevel, q[i][1])], edge, [up, up, db, da], kind=kind)
    for i in range(n):
        k = (i + 1) % n
        da, db = _side(q, i), _side(q, k)
        c.face([(q[i][0], z0, q[i][1]), (q[k][0], z0, q[k][1]), (q[k][0], z1 - bevel, q[k][1]), (q[i][0], z1 - bevel, q[i][1])], color, [da, db, db, da], kind=kind)
    holes = [hole] if hole else []
    if top:
        c.plate(in_, holes, z1, color, (0, 1, 0), kind=kind)
    if bottom:
        c.plate(q, holes, z0, color, (0, -1, 0), kind=kind)
    if hole:
        m = len(hole)
        for i in range(m):
            k = (i + 1) % m
            da, db = _side(hole, i), _side(hole, k)
            c.face([(hole[i][0], z0, hole[i][1]), (hole[k][0], z0, hole[k][1]), (hole[k][0], z1, hole[k][1]), (hole[i][0], z1, hole[i][1])], mix(color, "#5b4a60", 0.12), [-da, -db, -db, -da], kind=kind)
    c.m = old


def _side(q, i):
    """The normal of an outline at a point (soft where it bends a little)."""
    n = len(q)
    a, b, c = (Vector((q[k % n][0], 0, q[k % n][1])) for k in (i - 1, i, i + 1))
    s = 1 if sum(q[k][0] * q[(k + 1) % n][1] - q[(k + 1) % n][0] * q[k][1] for k in range(n)) > 0 else -1
    d, e = (b - a).normalized(), (c - b).normalized()
    m = d + e
    return Vector((m.z, 0, -m.x)).normalized() * s


def t_icecream():
    parts = Parts("t_icecream")
    pink, dark, pale = "#f58db8", "#de6c9f", "#ffb7d3"
    w, d, h = 5.9, 4.9, 2.9
    c = Clay(sun)
    # walls with a real entrance
    door = arch(-0.62, 0.0, 0.62, 2.15, 8)
    y = -d / 2
    out = rounded(w, d, 0.45)
    n = len(out)
    for i in range(n):
        k = (i + 1) % n
        if abs(out[i][1] - y) < 1e-6 and abs(out[k][1] - y) < 1e-6:
            continue
        da, db = _side(out, i), _side(out, k)
        c.face([(*out[i], 0), (*out[k], 0), (*out[k], h), (*out[i], h)], pink, [(da.x, da.z, 0), (db.x, db.z, 0), (db.x, db.z, 0), (da.x, da.z, 0)])
    half = w / 2 - 0.45
    c.plate([(-half, 0), (-0.62, 0), *door[2:][::-1], (0.62, 0), (half, 0), (half, h), (-half, h)], (), y, pink)
    c.wall(door, y, y + 1.5, ("#fbe9cf", "#8a5a48"), inside=True, closed=True)
    c.plate(door, (), y + 1.5, "#6d4437")
    c.box((0, y + 1.25, 0.62), (1.1, 0.3, 0.9), "#b0713e", 0.04, "#d09a5e", skip=("+y",))
    ring_frame(c, door, y, 0.15, 0.12, CREAM, CREAM_LIGHT, 1)
    # the foot of the walls
    for x0, x1 in ((-w / 2 + 0.3, -0.80), (0.80, w / 2 - 0.3)):
        c.box(((x0 + x1) / 2, y - 0.02, 0.24), (x1 - x0, 0.16, 0.48), dark, 0.05, pale, skip=("+y", "-z"))
    for turn, half_, long in ((RIGHT, w / 2, d - 0.5), (LEFT, w / 2, d - 0.5), (BACK, d / 2, w - 0.5)):
        c.at(turn=(0, 0, turn)).box((0, -half_ - 0.02, 0.24), (long, 0.16, 0.48), dark, 0.05, pale, skip=("+y", "-z"))
    c.at()
    for turn, half_, xs, wide in ((FRONT, d / 2, (-1.83, 1.83), 1.50), (RIGHT, w / 2, (0.0,), 3.5), (LEFT, w / 2, (0.0,), 3.5), (BACK, d / 2, (0.0,), 3.6)):
        c.at(turn=(0, 0, turn))
        for x in xs:
            q = [(x + a, b) for a, b in rect(-wide / 2, 0.80, wide / 2, 2.10, 0.18)]
            pane(c, q, -half_ - 0.012)
            for s in (-0.25, 0.1):  # shine
                c.face([(x + s * wide - 0.10, -half_ - 0.016, 0.9), (x + s * wide + 0.08, -half_ - 0.016, 0.9), (x + s * wide + 0.50, -half_ - 0.016, 1.95), (x + s * wide + 0.32, -half_ - 0.016, 1.95)], GLASS_LIGHT, out=(0, -1, 0), kind="lit")
            ring_frame(c, q, -half_, 0.10, 0.09, CREAM, CREAM_LIGHT)
    c.at().box((0, 0, h - 0.08), (w - 0.1, d - 0.1, 0.16), dark, 0.0)
    parts.add(c, 0.0)
    # the awnings and the rim of the roof
    c = Clay(sun)
    lay(c, rounded(w + 0.25, d + 0.25, 0.5), h, h + 1.0, CREAM, 0.12, CREAM_LIGHT, hole=rounded(w - 0.55, d - 0.55, 0.3))
    q = rounded(w - 0.5, d - 0.5, 0.3)
    c.face([(*p, h + 0.45) for p in q], "#efd9ae", out=(0, 0, 1))
    for turn, half_, long in ((FRONT, d / 2 + 0.12, w + 0.2), (RIGHT, w / 2 + 0.12, d + 0.2), (LEFT, w / 2 + 0.12, d + 0.2), (BACK, d / 2 + 0.12, w + 0.2)):
        c.at(turn=(0, 0, turn))
        m = 13 if long > 5.5 else 11
        out_, z0, z1 = 0.62, h + 0.22, h - 0.42
        for k in range(m):
            u0, u1 = 2 * k / m - 1, 2 * (k + 1) / m - 1
            a0, a1, b0, b1 = u0 * (long / 2 - 0.3), u1 * (long / 2 - 0.3), u0 * long / 2, u1 * long / 2
            col, low = ("#f2649a", "#d64c84") if k % 2 == 0 else ("#fffaf2", "#e6dccb")
            y0, y1 = -half_ + 0.02, -half_ - out_
            up = Vector((0, -0.45, 1))
            c.face([(a0, y0, z0), (a1, y0, z0), (b1, y1, z1), (b0, y1, z1)], col, out=up)
            e = (b1 - b0) / 2
            hang = [(b0, z1)] + [(b0 + e - e * math.cos(math.pi * i / 4), z1 - 0.12 - 0.16 * math.sin(math.pi * i / 4)) for i in range(5)] + [(b1, z1)]
            c.face([(x, y1, z) for x, z in hang], col, out=(0, -1, 0))
            c.face([(x, y1 + 0.01, z) for x, z in hang], low, out=(0, 1, 0))
            c.face([(a0, y0, z0 - 0.05), (a1, y0, z0 - 0.05), (b1, y1, z1 - 0.05), (b0, y1, z1 - 0.05)], low, out=-up)
        for s in (-1, 1):
            c.face([(s * (long / 2 - 0.3), -half_, z0), (s * long / 2, -half_ - out_, z1), (s * long / 2, -half_ - out_, z1 - 0.12), (s * (long / 2 - 0.3), -half_, z1 - 0.12)], "#f2649a", out=(s, 0, 0))
    c.at()
    for x in (-1, 1):  # posts for the little flags
        for yy in (-1, 1):
            c.stick((x * (w / 2 - 0.12), yy * (d / 2 - 0.12), h + 0.9), (x * (w / 2 - 0.12), yy * (d / 2 - 0.12), h + 1.95), 0.06, WOOD, 6)
            c.ball((x * (w / 2 - 0.12), yy * (d / 2 - 0.12), h + 2.0), 0.10, WOOD_LIGHT, 8, 5)
    parts.add(c, h)
    # the giant cone
    z = h + 0.45
    c = Clay(sun)
    c.lathe([(0.75, z), (0.75, z + 0.12), (0.65, z + 0.20), (0.16, z + 0.24), (0.15, z + 1.4)], [WOOD, WOOD_LIGHT, WOOD_LIGHT, WOOD], 14, caps=False)
    c.lathe([(0.0, z), (0.75, z)], WOOD_DARK, 14, caps=False)
    lean = 0.55
    c.at((-1.05, -0.10, z + 0.12), (0, lean, 0))
    waffle, line = "#eda750", "#cf8431"
    rows, m = 7, 14
    long, wide = 2.85, 0.90

    def spot(i, k, r_=0.0):
        t = i / rows
        r = 0.10 + (wide - 0.10) * t + r_
        a = TAU * (k + 0.5 * i) / m
        return Vector((r * math.cos(a), r * math.sin(a), long * t))
    for i in range(rows):
        for k in range(m):
            p, q, s, u = spot(i, k), spot(i, k + 1), spot(i + 1, k), spot(i + 1, k - 1)
            col = (waffle, "#f6bb6a")[(k + i) % 2]
            for tri in ((p, q, s), (p, s, u)):
                c.face(tri, col if tri[1] == q else mix(col, line, 0.35), [Vector((v.x, v.y, -0.3)) for v in tri])
    c.ball((0, 0, 0.02), 0.11, waffle, 8, 5)
    c.lathe([(wide - 0.02, long - 0.35), (wide + 0.10, long - 0.33), (wide + 0.22, long + 0.12), (wide + 0.16, long + 0.18), (0.2, long + 0.16)], [line, "#f2b25d", "#ffd08a", "#e29a45"], 18, caps=False)

    from football_keepers import cone as rod, ell, melt, skin

    def scoop(at, r, color, seed):
        """A ball with a melting skirt."""
        parts_ = [ell((0, 0, 0), (r, r, r * 0.97))]
        for k in range(9):
            t = TAU * k / 9 + seed
            low = r * (0.42 + 0.22 * math.sin(k * 2.3 + seed) + 0.10 * math.sin(k * 4.1))
            u, v = r * 0.93 * math.cos(t), r * 0.93 * math.sin(t)
            parts_ += [rod((u, v, -0.18 * r), (u * 0.99, v * 0.99, -0.18 * r - low), 0.17 * r, 0.12 * r)]
        big = r * 1.25
        f = melt(0.13 * r / 0.7, *parts_)
        c.piece(skin(lambda q: f(q - Vector_(at)), [at[0] - big, at[1] - big, at[2] - big], [at[0] + big, at[1] + big, at[2] + big], 0.075, 430, color))
        for k in range(7):  # sprinkles
            t, u = 2.4 * k + seed, 0.35 + 0.12 * k
            v = Vector((math.cos(t) * math.cos(u), math.sin(t) * math.cos(u), math.sin(u)))
            c.ball(tuple(Vector(at) + v * (r + 0.01)), (0.10, 0.04, 0.04), ("#ff5f7a", "#ffd54a", "#5ad0a5", "#6ab4ff", "#ff9b3d")[k % 5], 5, 3, rot=(0.4 * k, 0.9 * k, t))
    scoop((-0.46, -0.30, long + 0.50), 0.72, "#ff9cc2", 0.4)
    scoop((0.52, -0.34, long + 0.48), 0.70, "#8fe3bd", 1.6)
    scoop((0.05, 0.32, long + 0.60), 0.72, "#e9b98a", 2.9)
    scoop((0.06, -0.08, long + 1.36), 0.78, "#fff0c4", 2.2)
    top = Vector_((0.06, -0.08, long + 1.36))
    cap = melt(0.12, *[ell(top + Vector_((0.44 * math.cos(t), 0.44 * math.sin(t), 0.55 - 0.10 * math.sin(3 * t + 1))), (0.26, 0.26, 0.17 + 0.05 * math.sin(3 * t + 1))) for t in [TAU * k / 7 for k in range(7)]],
               ell(top + Vector_((0, 0, 0.62)), (0.56, 0.56, 0.28)))
    c.piece(skin(cap, top - 1.0, top + 1.1, 0.075, 420, SNOW))
    c.ball((0.12, -0.08, long + 2.38), 0.27, "#e0213f", 12, 8, "shine")
    c.tube([(0.12, -0.08, long + 2.60), (0.16, -0.08, long + 2.85), (0.36, -0.06, long + 3.02)], 0.035, "#8a5a2e", 5, steps=3)
    c.at()
    for x, yy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        bunting(c, (x * (w / 2 - 0.12), yy * (d / 2 - 0.12), h + 1.95), (0.35 * x + (0.35 if x > 0 else 0.0), 0.15 * yy, h + 2.75), 0.35, ("#ff7fae", "#ffc23c", "#4cc7a4"), 6)
    parts.add(c, z)


# --- the pool ---

def t_pool():
    parts = Parts("t_pool")
    w, d, h = 6.9, 5.9, 1.05
    teal, dark, pale = "#5cc6cf", "#3aa4b4", "#c5eef0"
    tile, tile_low = "#d3f1f0", "#9cd3d8"
    outer = rounded(w, d, 1.1, 5)
    # an L of water: the place at the back left is a floor for the tower
    pool = [(0.35, 2.35), (0.35, 0.35), (-2.85, 0.35), (-2.85, -1.75), (-2.6, -2.2), (-2.15, -2.4), (2.15, -2.4), (2.65, -2.2), (2.9, -1.75), (2.9, 1.75), (2.65, 2.2), (2.2, 2.35)]
    c = Clay(sun)
    lay(c, rounded(w - 0.16, d - 0.16, 1.05, 5), 0.0, h - 0.24, teal, 0.0, top=False)
    lay(c, outer, h - 0.24, h, tile, 0.08, "#eefbfa", hole=pool)
    n = len(outer)
    for i in range(n):  # joints of the stones on the rim
        k = (i + 1) % n
        a, b = Vector((*outer[i], 0)), Vector((*outer[k], 0))
        m = max(1, round((b - a).length / 0.62))
        for j in range(m):
            p = a + (b - a) * (j / m)
            s = _side(outer, i) if j == 0 else Vector(((b - a).y, 0, -(b - a).x)).normalized()
            s = Vector((s.x, s.z, 0))
            t = Vector((-s.y, s.x, 0)) * 0.018
            c.face([p - s * 0.10 - t + Vector((0, 0, h + 0.004)), p - s * 0.10 + t + Vector((0, 0, h + 0.004)), p - s * 0.44 + t + Vector((0, 0, h + 0.004)), p - s * 0.44 - t + Vector((0, 0, h + 0.004))], tile_low, out=(0, 0, 1))
            c.face([p + s * 0.004 - t + Vector((0, 0, h - 0.23)), p + s * 0.004 + t + Vector((0, 0, h - 0.23)), p + s * 0.004 + t + Vector((0, 0, h - 0.09)), p + s * 0.004 - t + Vector((0, 0, h - 0.09))], tile_low, out=s)
    for i in range(5):  # tiles of the floor under the tower
        for x0, y0, x1, y1 in ((-2.9 + 0.64 * i, 0.42, -2.88 + 0.64 * i, 2.5), (-3.0, 0.62 + 0.45 * i, 0.28, 0.64 + 0.45 * i)):
            c.face([(x0, y0, h + 0.003), (x1, y0, h + 0.003), (x1, y1, h + 0.003), (x0, y1, h + 0.003)], tile_low, out=(0, 0, 1))
    m = len(pool)
    for i in range(m):  # the walls and the bottom under water
        k = (i + 1) % m
        c.face([(*pool[i], 0.3), (*pool[k], 0.3), (*pool[k], h - 0.24), (*pool[i], h - 0.24)], [WATER_DEEP, WATER_DEEP, "#7fd6e6", "#7fd6e6"], out=(-(pool[k][1] - pool[i][1]), pool[k][0] - pool[i][0], 0))
    c.face([(-2.9, -2.45, 0.3), (2.95, -2.45, 0.3), (2.95, 2.4, 0.3), (-2.9, 2.4, 0.3)], "#3fa9d6", out=(0, 0, 1))
    for k, (x, z0) in enumerate(((0.0, 0.35), (0.42, 0.70))):  # steps outside at the right front
        c.at((2.2, -d / 2 + 0.05, 0))
        c.box((0, -0.55 + x, z0 / 2), (1.3, 0.50, z0), tile, 0.05, "#eefbfa", skip=("-z",))
    c.at().snow((2.75, -d / 2 - 0.35, 0.0), (0.62, 0.34, 0.12), 1.4, 12)
    for x in (-2.35, -1.75):  # the ladder, silver
        c.tube([(x, -1.95, h - 0.75), (x, -1.95, h + 0.55), (x, -2.12, h + 0.80), (x, -2.38, h + 0.80), (x, -2.58, h + 0.55), (x, -2.58, h - 0.02)], 0.055, "#d9e2ec", 6, steps=2, kind="shine", up=(1, 0, 0))
    for z in (h - 0.35, h - 0.02, h + 0.28):
        c.stick((-2.35, -1.95, z), (-1.75, -1.95, z), 0.04, "#c3cedb", 5, kind="shine", caps=False)
    body = parts.add(c, 0.0)
    water = Clay()
    level = h - 0.17
    from mathutils.geometry import tessellate_polygon
    for t in tessellate_polygon([[Vector((x, y, 0)) for x, y in pool]]):
        water.face([(*pool[i], level) for i in t], [mix(WATER, WATER_LIGHT, 0.25 + 0.25 * math.sin(pool[i][0] * 2 + pool[i][1])) for i in t], out=(0, 0, 1))
    for x, y, long, turn in ((-1.6, -1.2, 0.9, 0.1), (0.2, -1.5, 1.1, -0.15), (1.6, -0.6, 0.8, 0.3), (-0.4, -0.5, 0.7, 0.2), (1.2, 1.3, 0.7, -0.3), (-2.2, -0.4, 0.5, 0.0), (1.9, -1.8, 0.8, 0.1)):
        a = [(-long / 2 + long * i / 4, 0.09 * math.sin(i * 1.7)) for i in range(5)]
        ca, sa = math.cos(turn), math.sin(turn)
        for i in range(4):
            p, q = a[i], a[i + 1]
            e0, e1 = 0.035 * (i > 0), 0.035 * (i < 3)
            pts = [(p[0], p[1] - e0), (q[0], q[1] - e1), (q[0], q[1] + e1), (p[0], p[1] + e0)]
            water.face([(x + u * ca - g * sa, y + u * sa + g * ca, level + 0.008) for u, g in pts], "#c9f3fd", out=(0, 0, 1))
    made("Water", [water.part()], (0, 0, level), body)
    # the tower
    c = Clay(sun)
    x0, x1, y0, y1, top = -2.75, 0.0, 0.62, 2.5, 3.55
    for x in (x0 + 0.2, x1 - 0.2):
        for y in (y0 + 0.2, y1 - 0.2):
            c.stick((x, y, h), (x, y, top), 0.15, "#f3b843", 10, caps=False)
    c.box(((x0 + x1) / 2, (y0 + y1) / 2, top + 0.16), (x1 - x0, y1 - y0, 0.34), dark, 0.07, teal)
    c.box(((x0 + x1) / 2, (y0 + y1) / 2, top + 0.35), (x1 - x0 - 0.3, y1 - y0 - 0.3, 0.05), "#8fe0de", 0.0, skip=("-z",))
    deck = top + 0.33

    def railing(a, b, z, tall, count):
        a, b = Vector((*a, 0)), Vector((*b, 0))
        for k in range(count + 1):
            p = a + (b - a) * k / count
            c.stick((p.x, p.y, z), (p.x, p.y, z + tall), 0.045, "#f3b843", 5, caps=False)
        c.stick((a.x, a.y, z + tall), (b.x, b.y, z + tall), 0.075, "#ffcb5c", 6)
    e = 0.12
    railing((x0 + e, y0 + e), (x1 - e, y0 + e), deck, 0.85, 7)
    railing((x0 + e, y1 - e), (x1 - e, y1 - e), deck, 0.85, 7)
    railing((x0 + e, y0 + e), (x0 + e, y1 - e), deck, 0.85, 5)
    railing((x0 + 0.2, y1 - 0.2), (x1 - 0.2, y1 - 0.2), h, 0.9, 6)
    railing((x0 + 0.2, y0 + 0.2), (x0 + 0.2, y1 - 0.2), h, 0.9, 4)
    for k in range(8):  # a ladder up at the left
        c.stick((x0 - 0.06, 1.2, h + 0.25 + 0.36 * k), (x0 - 0.06, 1.8, h + 0.25 + 0.36 * k), 0.04, "#ffcb5c", 5, caps=False)
    for y in (1.2, 1.8):
        c.stick((x0 - 0.06, y, h), (x0 - 0.06, y, deck + 0.8), 0.05, "#f3b843", 6)
    c.snow((x0 + 0.5, y0 + e, deck + 0.88), (0.5, 0.12, 0.10), 0.3, 10, drip=0.1)
    c.snow((-0.9, y1 - e, deck + 0.88), (0.6, 0.12, 0.10), 1.3, 10, drip=0.1)
    c.snow((-0.7, 1.0, deck + 0.05), (0.45, 0.25, 0.10), 2.3, 10)
    parts.add(c, h)
    # the slide: a spiral trough round a post
    c = Clay(sun)
    cx, cy, r = 1.75, 1.15, 0.98
    c.stick((cx, cy, 0.35), (cx, cy, deck + 1.0), 0.14, "#f3b843", 10)
    c.ball((cx, cy, deck + 1.02), 0.17, "#ffd680", 8, 5)
    blue, deep, light = "#3a9be6", "#2578c4", "#7cc6fa"
    path = [Vector((x1 - 0.15, 1.56, deck + 0.10)), Vector((x1 + 0.45, 1.75, deck + 0.02))]
    a0, turns, m = math.pi * 0.83, 1.42, 26
    for k in range(m + 1):
        a = a0 - TAU * turns * k / m
        t = k / m
        path.append(Vector((cx + r * math.cos(a), cy + r * math.sin(a), deck - 0.08 - (deck - h - 0.42) * t)))
    a = a0 - TAU * turns
    way = Vector((math.sin(a), -math.cos(a), 0))
    path += [path[-1] + way * 0.45 + Vector((0, 0, -0.16)), path[-1] + way * 0.85 + Vector((0, 0, -0.20))]
    prof = [(-0.46, 0.34), (-0.44, 0.10), (-0.26, -0.10), (0.0, -0.16), (0.26, -0.10), (0.44, 0.10), (0.46, 0.34)]
    rows = []
    for i, p in enumerate(path):
        f = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)])
        f.z = 0
        f.normalize()
        s = Vector((f.y, -f.x, 0))
        rows.append([(p + s * u + Vector((0, 0, v)), s, v) for u, v in prof] + [s])
    z = Vector((0, 0, 1))
    for i in range(len(rows) - 1):
        for k in range(6):
            q = [rows[i][k][0], rows[i][k + 1][0], rows[i + 1][k + 1][0], rows[i + 1][k][0]]

            def norm(row, j):
                u = prof[j][0]
                return (row[-1] * (-u * 1.9) + z * (1.0 if abs(u) < 0.4 else 0.35)).normalized()
            nn = [norm(rows[i], k), norm(rows[i], k + 1), norm(rows[i + 1], k + 1), norm(rows[i + 1], k)]
            wet = k in (2, 3)
            c.face(q, [WATER_LIGHT if wet and (i + k) % 3 == 0 else "#5cb4f2" if wet else light if k in (0, 5) else blue] * 4, nn)
            down = [v - (n * 0.055) for v, n in zip(q, nn)]
            c.face(down, blue if k in (0, 5) else deep, [-n for n in nn])
        for k in (0, 6):  # the thick upper edge
            c.tube([rows[i][k][0], rows[i + 1][k][0]], 0.06, light, 5, caps=i in (0, len(rows) - 2))
    end = path[-1]
    for k in range(9):  # splash
        aa = TAU * k / 9
        c.ball((end.x + 0.36 * math.cos(aa), end.y + 0.36 * math.sin(aa), level + 0.05), (0.13, 0.13, 0.12 + 0.07 * (k % 2)), "#eafaff", 6, 4)
    for i in (9, 17, 24):
        p, s = rows[i][6][0], rows[i][-1]
        c.at(tuple(p + Vector((0, 0, 0.03))), (0, 0, math.atan2(s.y, s.x) + math.pi / 2)).snow((0, 0, 0), (0.30, 0.10, 0.09), i, 9, drip=0.1)
    c.at()
    parts.add(c, h)


# --- the playground ---

def t_play():
    parts = Parts("t_play")
    w, d, g = 6.9, 5.9, 0.16
    green, sand = "#8fd16b", "#f0d197"
    c = Clay(sun)
    lay(c, rounded(w, d, 0.6), 0.0, g, green, 0.06, "#b5e894")
    for bx, by, rx, ry, seed in ((-0.5, -1.95, 1.75, 0.85, 0.6), (1.75, -0.55, 1.35, 0.95, 2.0)):
        ring = [(bx + rx * (1 + 0.09 * math.sin(3 * a + seed)) * math.cos(a), max(by + ry * (1 + 0.12 * math.sin(2 * a + seed)) * math.sin(a), -d / 2 + 0.10)) for a in [TAU * k / 18 for k in range(18)]]
        c.face([(*p, g + 0.006) for p in ring], "#dcb677", out=(0, 0, 1))
        in_ = shrink(ring, 0.07)
        c.face([(*p, g + 0.012) for p in in_], sand, out=(0, 0, 1))
    # the sandpit: four beams, a heap of sand, a bucket
    px, py = -2.35, -1.95
    for turn in (FRONT, BACK, RIGHT, LEFT):
        c.at((px, py, g), (0, 0, turn)).box((0, -0.72, 0.10), (1.56, 0.17, 0.22), WOOD, 0.04, WOOD_LIGHT, skip=("-z",))
    c.at((px, py, g))
    c.face([(-0.68, -0.68, 0.10), (0.68, -0.68, 0.10), (0.68, 0.68, 0.10), (-0.68, 0.68, 0.10)], sand, out=(0, 0, 1))
    c.lathe([(0.50, 0.10), (0.34, 0.24), (0.15, 0.36), (0.0, 0.40)], "#f8dfa8", 12, caps=False, sharp=80)
    c.at((px + 0.42, py - 0.40, g + 0.10)).lathe([(0.11, 0.0), (0.16, 0.24), (0.13, 0.24), (0.10, 0.06), (0.0, 0.06)], ["#ff5f57", "#ff8d80", "#c53c3e", "#c53c3e"], 10, caps=False)
    c.at()
    for k in range(16):  # blades of grass
        x, y = 3.2 * math.sin(k * 2.7), 2.6 * math.cos(k * 1.9)
        if y > 0.4 or abs(x) > 2.9:
            for s in (-1, 1):
                c.face([(x - 0.05, y, g), (x + 0.05, y, g), (x + 0.07 * s, y, g + 0.16)], "#6fb84c", out=(0, s, 0))
    parts.add(c, 0.0)
    # the frame: a tower at the left, a bridge, a small platform and stairs
    c = Clay(sun)
    blue = "#3f86d6"

    def posts(xs, ys, z1):
        for x in xs:
            for y in ys:
                c.stick((x, y, g), (x, y, g + 0.20), 0.18, blue, 10, 0.16)
                c.stick((x, y, g + 0.18), (x, y, z1), 0.12, WOOD, 8)
    tx0, tx1, ty0, ty1, fl = -2.7, -1.0, 0.35, 2.05, 2.05
    posts((tx0, tx1), (ty0, ty1), 4.0)
    c.box(((tx0 + tx1) / 2, (ty0 + ty1) / 2, fl), (tx1 - tx0 + 0.40, ty1 - ty0 + 0.40, 0.22), blue, 0.05, "#6aa8ec")
    c.box(((tx0 + tx1) / 2, ty0 + 0.02, fl + 0.62), (tx1 - tx0 - 0.2, 0.10, 0.85), "#ef4f4a", 0.03, "#ff8078")
    for x in (-2.25, -1.85, -1.45):
        for s in (-1, 1):
            c.at(((x), ty0 + 0.02, fl + 0.62), (0, 0, 0 if s < 0 else math.pi)).face([(-0.07, -0.056, -0.24), (0.07, -0.056, -0.24), (0.07, -0.056, 0.24), (-0.07, -0.056, 0.24)], "#8f2a35", out=(0, -1, 0))
    c.at()
    c.box(((tx0 + tx1) / 2, ty1 - 0.02, fl + 0.62), (tx1 - tx0 - 0.2, 0.10, 0.85), "#ffc23c", 0.03, "#ffdf86")
    # the bridge to the small platform
    sx0, sx1, sy0, sy1, sl = 0.35, 1.45, 0.75, 1.95, 1.75
    posts((sx0, sx1), (sy0, sy1), 3.0)
    c.box(((sx0 + sx1) / 2, (sy0 + sy1) / 2, sl), (sx1 - sx0 + 0.3, sy1 - sy0 + 0.3, 0.20), WOOD, 0.04, WOOD_LIGHT)
    c.box(((sx0 + sx1) / 2, sy1, sl + 0.62), (sx1 - sx0 - 0.2, 0.10, 0.85), "#43b26b", 0.03, "#7cd79c")
    c.box((sx1, (sy0 + sy1) / 2, sl + 0.62), (0.10, sy1 - sy0 - 0.2, 0.85), blue, 0.03, "#6aa8ec")
    n = 7
    for k in range(n):
        t = (k + 0.5) / n
        c.box((tx1 + 0.1 + (sx0 - tx1 - 0.2) * t, 1.35, fl + 0.05 + (sl - fl) * t - 0.10 * 4 * t * (1 - t)), ((sx0 - tx1 - 0.2) / n - 0.025, 1.05, 0.09), (WOOD, WOOD_LIGHT)[k % 2], 0.0)
    for y in (0.86, 1.84):
        for up in (0.35, 0.82):
            c.tube([(tx1, y, fl + up), (tx1 + 0.45, y, fl + up - 0.17), (sx0 - 0.4, y, sl + up - 0.05), (sx0, y, sl + up + 0.08)], 0.035, "#d8b878", 5, steps=2, caps=False)
        for k in range(4):
            x = tx1 + 0.22 + 0.30 * k
            c.stick((x, y, fl - 0.10 - 0.05 * k), (x, y, fl + 0.64 - 0.05 * k), 0.025, "#d8b878", 4, caps=False)
    for k in range(5):  # stairs at the back of the small platform
        c.box((0.9, sy1 + 0.75 - 0.14 * k, g + 0.27 + 0.31 * k), (0.90, 0.22, 0.07), WOOD_LIGHT, 0.0)
    for x in (0.42, 1.38):
        c.stick((x, sy1 + 0.88, g), (x, sy1 + 0.12, sl), 0.07, WOOD, 6)
    parts.add(c, g)
    # the roof of the tower
    c = Clay(sun)
    z0, mx, my, half = 3.85, (tx0 + tx1) / 2, (ty0 + ty1) / 2, 1.30
    red = ("#ee5549", "#e24438", "#f56d5e")
    c.box((mx, my, z0 + 0.05), (2 * half, 2 * half, 0.12), "#c93a34", 0.03, "#e24438")
    rows = 5
    for turn in (FRONT, BACK, RIGHT, LEFT):
        c.at((mx, my, 0), (0, 0, turn))
        for r in range(rows):
            a, b = r / rows, (r + 1) / rows
            curve = lambda t: half * (1 - t) ** 1.18  # noqa: E731
            h0, h1 = curve(a) + 0.05, max(curve(b), 0.02)
            zz0, zz1 = z0 + 0.10 + 2.0 * a, z0 + 0.10 + 2.0 * b
            m = max(1, 5 - r)
            up = Vector((0, -(zz1 - zz0), h0 - h1)).normalized()
            for k in range(m):
                u0, u1 = 2 * k / m - 1, 2 * (k + 1) / m - 1
                col = red[(k + r + int(turn > 0)) % 3]
                c.face([(u0 * h0, -h0, zz0), (u1 * h0, -h0, zz0), (u1 * h1, -h1, zz1), (u0 * h1, -h1, zz1)], [mix(col, "#ffb0a0", 0.25), mix(col, "#ffb0a0", 0.25), col, col], out=up)
            c.face([(-h0, -h0, zz0), (h0, -h0, zz0), (h0 - 0.06, -h0 + 0.06, zz0 - 0.03), (-h0 + 0.06, -h0 + 0.06, zz0 - 0.03)], "#a82c2c", out=(0, 0, -1))
    c.at().ball((mx, my, z0 + 2.12), 0.11, GOLD, 8, 6)
    for turn, seed in ((FRONT, 0.5), (RIGHT, 1.7), (LEFT, 2.7)):
        c.at((mx, my, 0), (0, 0, turn))
        t = 0.34
        y = -half * (1 - t) ** 1.18
        c.at((mx + y * -math.sin(turn), my + y * math.cos(turn), z0 + 0.14 + 2.0 * t), (0, 0, turn))
        c.m = c.m @ Matrix.Rotation(1.02, 4, "X")
        c.snow((0.1 * math.sin(seed * 3), 0, 0.03), (0.42, 0.50, 0.14), seed, 12)
    c.at()
    parts.add(c, z0)
    # the slide (a yellow tube) and the swings
    c = Clay(sun)
    yellow, pale, deep = "#ffc22e", "#ffe07a", "#e09a14"
    way = [(-2.7, 1.2, fl + 0.62), (-3.0, 0.95, fl + 0.45), (-3.0, 0.2, fl + 0.02), (-2.85, -0.45, 1.55), (-2.3, -0.95, 1.12), (-1.55, -1.25, 0.80), (-0.85, -1.55, 0.74), (-0.35, -1.80, 0.71)]
    from site_clay import _curve
    pts, rad, _ = _curve([Vector(p) for p in way], [0.50] * len(way), yellow, 3, False)
    pts = [np.array(p, float) for p in pts]
    c.tube(pts, 0.50, [yellow, "#ffcb48"] * 20, 12, caps=False)
    c.tube(pts[::-1], 0.44, deep, 12, caps=False)  # turned inside out below
    inner = c.faces[-len(pts[1:]) * 12:]
    c.faces = c.faces[:-len(inner)] + [(p[::-1], [-v for v in n[::-1]], q[::-1], k) for p, n, q, k in inner]
    for i in range(3, len(pts) - 1, 3):
        p, f = Vector(pts[i]), Vector(pts[min(i + 1, len(pts) - 1)] - pts[i - 1]).normalized()
        c.tube([p - f * 0.08, p - f * 0.06, p + f * 0.06, p + f * 0.08], [0.49, 0.55, 0.55, 0.49], pale, 12, caps=False)
    p, f = Vector(pts[-1]), Vector(pts[-1] - pts[-2]).normalized()
    side = Vector((f.y, -f.x, 0)).normalized()
    up = side.cross(f)
    ahead = Vector((f.x, f.y, 0.0)).normalized()
    for k in range(12):  # the lip
        a, b = TAU * k / 12, TAU * (k + 1) / 12

        def lip(t, r, low):
            longer = 0.55 * max(0.0, -math.sin(t)) ** 0.7
            return p + side * math.cos(t) * r + up * math.sin(t) * r + ahead * (longer * low)
        c.face([lip(a, 0.50, 0), lip(b, 0.50, 0), lip(b, 0.52, 1), lip(a, 0.52, 1)], yellow, [side * math.cos(a) + up * math.sin(a), side * math.cos(b) + up * math.sin(b)] * 1 + [side * math.cos(b) + up * math.sin(b), side * math.cos(a) + up * math.sin(a)])
        c.face([lip(a, 0.44, 0), lip(b, 0.44, 0), lip(b, 0.46, 1), lip(a, 0.46, 1)], pale, [-side * math.cos(a) - up * math.sin(a), -side * math.cos(b) - up * math.sin(b), -side * math.cos(b) - up * math.sin(b), -side * math.cos(a) - up * math.sin(a)])
        c.face([lip(a, 0.46, 1), lip(b, 0.46, 1), lip(b, 0.53, 1), lip(a, 0.53, 1)], pale, out=f)
    c.box((-0.95, -1.55, 0.13 + g / 2), (0.30, 0.30, 0.22), deep, 0.03)
    beam, bx0, bx1, by = 2.72, 1.35, 3.15, -0.45
    c.stick((bx0 - 0.95, by, beam), (bx1 + 0.05, by, beam), 0.11, WOOD, 8)
    for x in (bx0 - 0.85, bx1):
        for s in (-1, 1):
            c.stick((x, by + s * 0.12, beam + 0.05), (x, by + s * 0.78, g), 0.105, WOOD, 8)
            c.stick((x, by + s * 0.76, g), (x, by + s * 0.755, g + 0.20), 0.17, blue, 10)
        c.stick((x, by - 0.48, 1.15), (x, by + 0.48, 1.15), 0.07, WOOD_LIGHT, 6)
        s = 1 if x > 2 else -1
        c.stick((x + 0.10 * s, by, beam), (x + 0.20 * s, by, beam), 0.24, GOLD, 12)
    last = parts.add(c, g)
    for i, x in enumerate((1.12, 2.45)):
        s = Clay(sun)
        for q in (-0.34, 0.34):
            s.stick((x + q, by, beam), (x + q, by, 0.78), 0.028, "#e6cf9c", 4, caps=False)
            s.tube([(x + q, by + 0.15 * math.cos(t), beam + 0.15 * math.sin(t)) for t in [TAU * k / 8 for k in range(8)]], 0.032, "#e6cf9c", 4, closed=True, up=(1, 0, 0))
        s.box((x, by, 0.74), (0.86, 0.36, 0.09), "#ef4f4a", 0.03, "#ff8078")
        made("SwaySwing%d" % i, [s.part()], (x, by, beam), last)


# --- the museum ---

def t_museum():
    """The base 6.4 x 6 m: the building stands at its back, before it 1.3 m are free; the skeleton stands on the ground beside the steps or before them."""
    parts = Parts("t_museum")
    w, d, h = 6.4, 5.8, 0.75
    c = Clay(sun)
    c.box((0, 0.1, h / 2 - 0.05), (w, d, h - 0.1), "#d8cfbd", 0.05, STONE_LIGHT, skip=("-z",))
    c.box((0, 0.1, h - 0.10), (w + 0.16, d + 0.16, 0.20), STONE, 0.06, "#fffaf0")
    for turn, half, long, off in ((FRONT, d / 2 - 0.1, w, 0), (BACK, d / 2 + 0.1, w, 1), (RIGHT, w / 2, d - 0.2, 1), (LEFT, w / 2, d - 0.2, 0)):
        c.at(turn=(0, 0, turn))
        for k in range(7):  # a few darker stones
            x, z = -long / 2 + long * (k + 0.5) / 7 + 0.1 * math.sin(k * 3 + off), (0.14, 0.34, 0.24)[(k + off) % 3]
            if turn == FRONT and abs(x) < 1.5:
                continue
            c.face([(x - 0.22, -half - 0.006, z), (x + 0.22, -half - 0.006, z), (x + 0.22, -half - 0.006, z + 0.13), (x - 0.22, -half - 0.006, z + 0.13)], ("#c5baa4", "#e6dece")[k % 2], out=(0, -1, 0))
    c.at()
    y0 = -d / 2 + 0.1
    for k in range(4):  # steps
        c.box((0, y0 - 0.12 - 0.26 * k, (h - 0.04 - 0.18 * k) / 2), (2.3, 0.30, h - 0.04 - 0.18 * k), ("#e4dccb", "#d9d0bd")[k % 2], 0.03, "#fffaf0", skip=("-z",))
    for s in (-1, 1):
        side = [(y0 + 0.05, 0.0), (y0 - 1.10, 0.0), (y0 - 1.10, 0.30), (y0 - 0.95, 0.38), (y0 - 0.05, h + 0.12), (y0 + 0.05, h + 0.12)]
        c.at((s * 1.32, 0, 0), (0, 0, math.pi / 2)).block([(q, z) for q, z in side], -0.16, 0.16, STONE, STONE_LIGHT, bevel=0.03, edge="#fffaf0")
    c.at()
    c.snow((2.4, y0 + 0.5, h), (0.55, 0.32, 0.10), 0.7, 12)
    parts.add(c, 0.0)
    # the building
    bw, y1, y2, top = 5.4, -0.75, 2.75, 4.35
    c = Clay(sun)
    door = arch(-0.72, h, 0.72, h + 2.25, 8)
    half = bw / 2
    for x0, y_0, x1, y_1, out in ((half, y1, half, y2, (1, 0, 0)), (half, y2, -half, y2, (0, 1, 0)), (-half, y2, -half, y1, (-1, 0, 0))):
        c.face([(x0, y_0, h), (x1, y_1, h), (x1, y_1, top), (x0, y_0, top)], [mix(STONE, "#8f7f78", 0.18)] * 2 + [STONE] * 2, out=out)
    c.plate([(-half, h), (-0.72, h), *door[2:][::-1], (0.72, h), (half, h), (half, top), (-half, top)], (), y1, STONE)
    c.wall(door, y1, y1 + 1.3, ("#d9cdb8", "#5d5058"), inside=True)
    c.plate(door, (), y1 + 1.3, "#4a3f4a")
    ring_frame(c, door, y1, 0.20, 0.10, STONE_LIGHT, "#fffaf0", 1)
    c.block([(-0.13, h + 2.20), (0.13, h + 2.20), (0.20, h + 2.62), (-0.20, h + 2.62)], y1 - 0.20, y1, STONE_LIGHT, back=False)
    c.box((0, (y1 + y2) / 2, h + 0.12), (bw + 0.20, y2 - y1 + 0.20, 0.24), STONE_DARK, 0.05, STONE, skip=("-z", "-y"))
    for turn, xs, off in ((RIGHT, (0.1, 1.9), half), (LEFT, (-0.1, -1.9), half), (BACK, (-1.5, 0.0, 1.5), y2)):
        c.at(turn=(0, 0, turn))
        for x in xs:
            for z in (h + 0.55, h + 1.95):
                q = arch(x - 0.26, z, x + 0.26, z + 0.95, 6)
                c.face([(a, -off - 0.012, b) for a, b in q], ["#5c5866", "#5c5866"] + ["#8d95a8"] * 7, out=(0, -1, 0))
                ring_frame(c, q, -off, 0.09, 0.07, STONE_LIGHT, "#fffaf0", 1)
                c.box((x, -off - 0.06, z - 0.05), (0.80, 0.14, 0.11), STONE_LIGHT, 0.02, skip=("+y",))
    c.at()
    front = -1.95
    for x in (-2.35, -1.25, 1.25, 2.35):  # columns with flutes
        c.at((x, front + 0.35, 0))
        c.box((0, 0, h + 0.10), (0.74, 0.74, 0.20), STONE_LIGHT, 0.03, skip=("-z",))
        c.lathe([(0.33, h + 0.20), (0.35, h + 0.27), (0.30, h + 0.35)], STONE_LIGHT, 14, caps=False)
        c.lathe([(0.27, h + 0.33), (0.235, top - 0.40)], lambda i, k: (STONE_LIGHT, "#cfc4ae")[k % 2], 18, caps=False)
        c.lathe([(0.25, top - 0.42), (0.35, top - 0.24), (0.35, top - 0.18)], STONE_LIGHT, 14, caps=False)
        c.box((0, 0, top - 0.10), (0.78, 0.78, 0.18), STONE_LIGHT, 0.03)
    c.at()
    ym = (front + y2) / 2
    long = y2 - front
    c.box((0, ym, top + 0.17), (bw + 0.40, long + 0.30, 0.34), STONE, 0.05, STONE_LIGHT)
    c.box((0, ym, top + 0.44), (bw + 0.62, long + 0.52, 0.22), STONE_LIGHT, 0.05, "#fffaf0")
    for k in range(15):  # small teeth under the edge
        c.box((-2.66 + 0.38 * k, front - 0.19, top + 0.26), (0.19, 0.10, 0.14), "#fffaf0", 0.0, skip=("+y",))
    parts.add(c, h)
    # the roof with the golden gable
    z = top + 0.55
    c = Clay(sun)
    hw, y_f, y_b, peak = bw / 2 + 0.34, front - 0.36, y2 + 0.36, 1.65
    blue, deep, pale = "#2f82d6", "#2362a8", "#5aa5ec"
    for y, s in ((y_f + 0.22, -1), (y_b - 0.22, 1)):
        c.face([(-hw + 0.25, y, z), (hw - 0.25, y, z), (0, y, z + peak - 0.16)], STONE, out=(0, s, 0))
    c.face([(-hw + 0.2, y_f + 0.22, z), (hw - 0.2, y_f + 0.22, z), (hw - 0.2, y_b - 0.22, z), (-hw + 0.2, y_b - 0.22, z)], STONE_DARK, out=(0, 0, -1))
    y = y_f + 0.22
    tri = [(-hw + 0.75, z + 0.14), (hw - 0.75, z + 0.14), (0, z + peak - 0.42)]
    c.plate(tri, (), y - 0.012, "#f4ead2")
    for i in range(3):
        a, b = tri[i], tri[(i + 1) % 3]
        c.tube([(a[0], y - 0.03, a[1]), (b[0], y - 0.03, b[1])], 0.055, GOLD, 5, up=(0, 1, 0))
    medal = disc(0, z + 0.56, 0.27, 14)
    c.plate(medal, (), y - 0.05, GOLD)
    ring_frame(c, medal, y - 0.02, 0.07, 0.08, GOLD_LIGHT, "#fff3c0")
    for s in (-1, 1):
        q = [(s * 0.52, z + 0.27), (s * 1.62, z + 0.27), (s * 0.52, z + 0.74)]
        c.plate(q, (), y - 0.03, GOLD_LIGHT)
        c.wall(q, y - 0.03, y, GOLD)
        a = math.atan2(peak, hw)
        n = Vector((s * math.sin(a), 0, math.cos(a)))
        low, high = Vector((s * (hw + 0.06), 0, z - 0.08)), Vector((0, 0, z + peak))
        t = n * 0.18
        m = 4
        for k in range(m):  # big blue plates
            ya, yb = y_f + (y_b - y_f) * k / m, y_f + (y_b - y_f) * (k + 1) / m
            col = blue if k % 2 else "#388bdc"
            Y = Vector((0, 1, 0))
            c.face([low + t + Y * ya, low + t + Y * yb, high + t + Y * yb, high + t + Y * ya], [mix(col, deep, 0.25)] * 2 + [mix(col, pale, 0.35)] * 2, out=n)
        for yy, out in ((y_f, (0, -1, 0)), (y_b, (0, 1, 0))):
            Y = Vector((0, yy, 0))
            c.face([low + Y, low + t + Y, high + Vector((0, 0, 0.18 / math.cos(a))) + Y, high + Y], pale, out=out)
        Y0, Y1 = Vector((0, y_f, 0)), Vector((0, y_b, 0))
        c.face([low + Y0, low + Y1, low + t + Y1, low + t + Y0], deep, out=(s, 0, -0.3))
        c.face([low + Y0, low + Y1, high + Y1, high + Y0], deep, out=-n)
        for px, py, sx, sy, seed in (((0.20, 1.4, 0.75, 0.85, 0.5), (0.74, -1.5, 0.50, 0.60, 1.8), (0.80, 1.9, 0.48, 0.55, 3.0)) if s > 0 else ((0.78, -1.6, 0.45, 0.65, 0.9), (0.55, 1.6, 0.6, 0.8, 2.4))):
            p = high + (low - high) * px + n * 0.17 + Vector((0, py, 0))
            c.at(tuple(p), (0, s * a, 0)).snow((0, 0, 0), (sx, sy, 0.15), seed, 13)
        c.at()
    c.tube([(0, y_f, z + peak + 0.19), (0, y_b, z + peak + 0.19)], 0.09, pale, 6)
    fy = y_f + 0.45
    c.stick((0, fy, z + peak), (0, fy, z + peak + 1.55), 0.05, "#c8893f", 6)
    c.ball((0, fy, z + peak + 1.60), 0.11, GOLD, 8, 6)
    q = [(0.05 + 0.95 * i / 6, 0.07 * math.sin(i * 1.3)) for i in range(7)]
    for i in range(6):
        col = ("#35b7c4", "#ffd34f", "#ff6a6a")[i // 2]
        (xa, ya), (xb, yb) = q[i], q[i + 1]
        za, zb = z + peak + 0.95, z + peak + 1.48
        for s in (-1, 1):
            if i == 5:
                c.face([(xa, fy + ya, za), (xb, fy + yb, za), (xb - 0.14, fy + yb, (za + zb) / 2), (xa, fy + ya, (za + zb) / 2)], col, out=(0, s, 0))
                c.face([(xa, fy + ya, (za + zb) / 2), (xb - 0.14, fy + yb, (za + zb) / 2), (xb, fy + yb, zb), (xa, fy + ya, zb)], col, out=(0, s, 0))
            else:
                c.face([(xa, fy + ya, za), (xb, fy + yb, za), (xb, fy + yb, zb), (xa, fy + ya, zb)], col, out=(0, s, 0))
    parts.add(c, z)


# --- the fountain ---

def falls(c, r0, z0, r1, z1, count, turn=0.0, wide=0.17):
    """Streams of water from one bowl into the next."""
    for k in range(count):
        a = TAU * k / count + turn
        c.at(turn=(0, 0, a))
        pts = [(r0 - 0.12, z0 + 0.03), (r0 + 0.10, z0 - 0.02), (r0 + (r1 - r0) * 0.75, z0 - (z0 - z1) * 0.35), (r1, z1)]
        w = wide * (1.0 if k % 2 == 0 else 0.6)
        for i in range(3):
            (ra, za), (rb, zb) = pts[i], pts[i + 1]
            n = Vector((za - zb, 0, rb - ra)).normalized() + Vector((0.3, 0, 0))
            for s in (-1, 1):
                col = "#9fe3f8" if s < 0 else "#d9f7ff"
                m0, m1 = Vector((ra, 0, za)), Vector((rb, 0, zb))
                c.face([m0 + Vector((0.05, 0, 0)), m1 + Vector((0.05, 0, 0)), m1 + Vector((0, s * w, 0)), m0 + Vector((0, s * w, 0))], [col, "#eafcff", "#8fd9f3", "#8fd9f3"], [n, n, n + Vector((0, s * 1.4, 0)), n + Vector((0, s * 1.4, 0))])
                c.face([m0 - Vector((0.03, 0, 0)), m1 - Vector((0.03, 0, 0)), m1 + Vector((0, s * w, 0)), m0 + Vector((0, s * w, 0))], "#7fcdea", out=-n)
        for i in range(5):  # foam where it falls
            b = TAU * i / 5
            c.ball((r1 + 0.13 * math.cos(b), 0.17 * math.sin(b), z1 + 0.02), (0.085, 0.085, 0.05), "#f2fdff", 5, 3)
    c.at()


def pool_of(c, r, z, around=24, rings=True):
    """Round water."""
    c.lathe([(r, z), (r * 0.55, z + 0.02), (0.0, z + 0.02)], [lambda i, k: (WATER, "#63c8ee")[k % 2], lambda i, k: ("#63c8ee", "#7fd6f3")[k % 2]], around, caps=False, sharp=60)
    if rings:
        for q in (0.80, 0.62):
            c.lathe([(r * q + 0.05, z + 0.024), (r * q, z + 0.024)], "#c4f1fc", around, caps=False)


def t_fountain():
    parts = Parts("t_fountain")
    c = Clay(sun)
    r, n = 2.68, 28

    def stones(shift, a, b):
        return lambda i, k: (a, b, a, mix(a, "#ffffff", 0.12))[((k + shift) // 2) % 4]
    c.lathe([(r + 0.02, 0.0), (r + 0.04, 0.30), (r - 0.10, 0.36), (r - 0.10, 0.72), (r + 0.02, 0.76), (r + 0.06, 0.82), (r + 0.06, 1.0), (r, 1.06), (r - 0.44, 1.06), (r - 0.48, 1.0), (r - 0.48, 0.45)],
            [stones(0, GREY, "#96a1b6"), GREY_LIGHT, stones(1, GREY, "#aab4c6"), GREY_LIGHT, GREY_LIGHT, stones(0, GREY_LIGHT, "#b7c0d0"), "#e3e8f0", stones(0, "#c8d0de", "#b9c2d2"), GREY_LIGHT, "#7fb7d6"], n, caps=False, sharp=35)
    c.lathe([(r - 0.48, 0.5), (0.0, 0.5)], "#3f9cc9", n, caps=False)
    for a, s in ((-2.2, 0.62), (-0.55, 0.55), (0.75, 0.60), (2.5, 0.66)):
        c.at(((r - 0.19) * math.cos(a), (r - 0.19) * math.sin(a), 1.055), (0, 0, a + math.pi / 2)).snow((0, 0, 0), (s, 0.28, 0.15), a, 13)
    c.at()
    body = parts.add(c, 0.0)
    water = Clay()
    pool_of(water, r - 0.47, 0.84, n)
    made("Water", [water.part()], (0, 0, 0.84), body)
    # the big bowl on its foot
    c = Clay(sun)
    z = 0.5
    pale = ("#c0c9d8", "#abb5c8")
    flute = lambda i, k: pale[k % 2]  # noqa: E731
    c.lathe([(0.92, z), (0.92, z + 0.50), (0.84, z + 0.58), (0.50, z + 0.82), (0.44, z + 1.05), (0.56, z + 1.22), (1.05, z + 1.42), (1.36, z + 1.70), (1.44, z + 1.74), (1.44, z + 1.92), (1.38, z + 1.97), (1.24, z + 1.97), (1.20, z + 1.80)],
            [GREY, GREY_LIGHT, flute, flute, GREY_LIGHT, flute, flute, GREY_LIGHT, "#dde3ec", "#eef1f6", "#dde3ec", GREY], 20, sharp=35)
    pool_of(c, 1.21, z + 1.88, 20, False)
    falls(c, 1.44, z + 1.93, 1.78, 0.86, 8, 0.25)
    parts.add(c, z)
    # the small bowl
    c = Clay(sun)
    z2 = z + 1.80
    c.lathe([(0.46, z2), (0.46, z2 + 0.20), (0.28, z2 + 0.36), (0.25, z2 + 0.60), (0.36, z2 + 0.74), (0.70, z2 + 0.96), (0.76, z2 + 1.0), (0.76, z2 + 1.12), (0.70, z2 + 1.16), (0.60, z2 + 1.16), (0.58, z2 + 1.05)],
            [GREY_LIGHT, flute, flute, GREY_LIGHT, flute, GREY_LIGHT, "#dde3ec", "#eef1f6", "#dde3ec", GREY], 18, sharp=35)
    pool_of(c, 0.58, z2 + 1.09, 18, False)
    falls(c, 0.76, z2 + 1.11, 0.96, z + 1.90, 6, 0.0, 0.14)
    parts.add(c, z2)
    # the golden fish: looks to the left (-X), its mouth full of water
    c = Clay(lambda p, n, col: mix(mix(col, "#b8650f", 0.45 * smooth(0.2, -0.9, n.z)), "#fff3b0", 0.35 * smooth(0.4, 1.0, n.z)))
    z3 = z2 + 1.08
    c.lathe([(0.40, z3), (0.40, z3 + 0.08), (0.24, z3 + 0.24), (0.22, z3 + 0.38), (0.32, z3 + 0.50), (0.34, z3 + 0.64)], GOLD, 14, kind="shine", sharp=60, caps=False)
    m = z3 + 1.18
    from football_keepers import cut, ell, melt, skin
    from football_keepers import cone as rod
    f = melt(0.22, ell((0.0, 0, m), (0.86, 0.50, 0.66)), rod((-0.55, 0, m + 0.10), (-0.92, 0, m + 0.22), 0.36, 0.20), rod((0.55, 0, m - 0.02), (1.05, 0, m + 0.26), 0.34, 0.12))
    mouth = rod((-0.90, 0, m + 0.24), (-1.4, 0, m + 0.36), 0.115, 0.14)
    f2 = cut(0.03, f, lambda p: -mouth(p))
    body = skin(f2, (-1.35, -0.7, m - 0.85), (1.3, 0.7, m + 0.85), 0.07, 900, GOLD, [(lambda p: mouth(p) - 0.005, "#a5520e")])
    c.piece(body, "shine")
    lip = [Vector((-1.085, 0, m + 0.275)) + Vector((-0.10 * math.sin(t), 0.165 * math.cos(t), 0.17 * math.sin(t))) for t in [TAU * k / 12 for k in range(12)]]
    c.tube(lip, 0.055, GOLD_LIGHT, 6, closed=True, up=(1, 0, 0), kind="shine")
    for s in (-1, 1):  # scales, an eye, a fin
        for i in range(4):
            for k in range(4 - i % 2):
                x, zz = -0.20 + 0.22 * i, m - 0.30 + 0.20 * k + 0.10 * (i % 2)
                inside = 1 - (x / 0.86) ** 2 - ((zz - m) / 0.66) ** 2
                if inside < 0.2:
                    continue
                y = 0.50 * math.sqrt(inside)
                nn = Vector((x / 0.74, s * y / 0.25, (zz - m) / 0.44)).normalized()
                c.at((x, s * (y + 0.012), zz))
                pts = [Vector((0.115 * math.cos(b), 0, 0.115 * math.sin(b))) for b in [math.pi / 2 - math.pi * j / 6 for j in range(7)]]
                pts = [q - nn * q.dot(nn) for q in pts]
                c.face([(q.x, q.y + 0.010 * s, q.z) for q in pts], [GOLD_LIGHT] * 2 + ["#e59a1f"] * 3 + [GOLD_LIGHT] * 2, out=nn, kind="shine")
        c.at()
        c.ball((-0.56, s * 0.40, m + 0.24), (0.15, 0.08, 0.15), GOLD_LIGHT, 12, 6, "shine", rot=(0, 0, -0.35 * s))
        c.ball((-0.58, s * 0.45, m + 0.24), (0.085, 0.06, 0.085), "#5a3410", 9, 5, "shine", rot=(0, 0, -0.35 * s))
        c.ball((-0.61, s * 0.50, m + 0.27), (0.028, 0.02, 0.028), "#fffbe0", 6, 4, "shine")
        fan(c, (-0.12, s * 0.46, m - 0.22), [(0.42, s * 0.22, -0.10), (0.44, s * 0.24, -0.26), (0.32, s * 0.22, -0.40), (0.16, s * 0.16, -0.42)], 0.05)
        fan(c, (1.02, 0, m + 0.25), [(0.62, s * 0.10, 0.72), (0.66, s * 0.10, 0.45), (0.52, s * 0.06, 0.22), (0.66, s * 0.08, 0.02), (0.60, s * 0.08, -0.22), (0.36, s * 0.04, -0.20)] if s > 0 else [(0.44, 0, 0.62), (0.58, 0, 0.30)], 0.05)
    fan(c, (0.12, 0, m + 0.55), [(-0.45, 0, 0.18), (-0.18, 0, 0.42), (0.10, 0, 0.44), (0.36, 0, 0.30), (0.42, 0, 0.02)], 0.06)
    fan(c, (0.20, 0, m - 0.58), [(-0.20, 0, -0.10), (0.0, 0, -0.22), (0.24, 0, -0.18), (0.34, 0, 0.06)], 0.05)
    jet = [(-1.02, 0, m + 0.27), (-1.35, 0, m + 0.36), (-1.66, 0, m + 0.18), (-1.86, 0, m - 0.22), (-1.95, 0, m - 0.62)]
    c.shade = None
    c.tube(jet, [0.10, 0.13, 0.12, 0.08, 0.02], "#a9e8fa", 7, up=(0, 1, 0), steps=3)
    for x, y, zz, q in ((-1.55, 0.16, m + 0.42, 0.06), (-1.90, -0.18, m + 0.20, 0.07), (-2.05, 0.10, m - 0.25, 0.06), (-1.75, 0.18, m - 0.55, 0.07), (-1.98, -0.05, m - 0.90, 0.08), (-1.36, -0.12, m + 0.56, 0.05)):
        c.ball((x, y, zz), (q, q, q * 1.5), "#d3f5ff", 6, 4)
    parts.add(c, z3)


def fan(c, root, ends, thick):
    """A fin: rays from the root to the ends (relative), a little thick."""
    root = Vector(root)
    pts = [root + Vector(e) for e in ends]
    n = (pts[0] - root).cross(pts[-1] - root).normalized()
    t = n * thick / 2
    for s in (-1, 1):
        for i in range(len(pts) - 1):
            c.face([root + t * s, pts[i] + t * s * 0.3, pts[i + 1] + t * s * 0.3], [GOLD, GOLD_LIGHT, "#f0a526"], out=n * s, kind="shine")
    ring = [root, *pts]
    for i in range(len(ring)):
        a, b = ring[i], ring[(i + 1) % len(ring)]
        ta, tb = (t if i == 0 else t * 0.3), (t if (i + 1) % len(ring) == 0 else t * 0.3)
        mid = sum(ring, Vector()) / len(ring)
        c.face([a - ta, b - tb, b + tb, a + ta], GOLD_LIGHT, out=(a + b) / 2 - mid, kind="shine")


TOWN = {f.__name__: f for f in (t_flats, t_icecream, t_pool, t_play, t_museum, t_fountain)}

if __name__ == "__main__":
    build(TOWN, EXTRA)
