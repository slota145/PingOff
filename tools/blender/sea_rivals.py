"""The six rival ships (docs/references/sea_rivals.jpg) without their crews: assets/models/sea/rival_{gull,walrus,crab,fox,bear,octopus}.glb and rivals.json.
Axes and parts: sea_hull.py (as in Godot: y up, the bow towards +z, port = +x). They are seen from some way off, so they are lighter than the player's ships.
Usage: tools/blender/build.sh "sea_rivals.py [gull walrus crab fox bear octopus]" """
import json
import math
import os
import random
import sys

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kart_soft as K  # noqa: E402
from football_keepers import cone, ell, skin  # noqa: E402
from sea_hull import BUNTING, FOLDER, TAU, WALL, A, Hull, Mesh, Ship, ball, bar, block, box, card, lathe, lin, mix, slab, smooth, sweep, torus, tube, unit  # noqa: E402,F401

SIDE = math.pi / 2
BOOK = "rivals.json"


def flip(p):
    """Ship axes -> Blender axes."""
    p = np.asarray(p, float)
    return np.stack([p[..., 0], -p[..., 2], p[..., 1]], -1)


class Side(Hull):
    """A hull with fewer ribs."""

    def columns(self, many=22):
        s = set(np.round(np.linspace(0, 1, min(many, 11) + 1)[:-1], 4)) | {0.965, 0.99, 1.0}
        for (a, p), (b, q) in zip(self.sheer, self.sheer[1:]):
            if abs(p - q) > 0.25 and b - a < self.length * 0.2:
                s |= {round((a + (b - a) * k - self.back) / self.length, 4) for k in (0, 0.33, 0.67, 1)}
        out = []
        for q in sorted(s):
            if not out or q - out[-1] > 0.012 or q == 1.0:
                out.append(q)
        return out


class Rival(Ship):
    """A ship with fewer triangles, places for its crew instead of a walking grid, and soft skins (more) next to the parts of the kit."""

    def __init__(self, name, hull, colors=None, seed=5):
        super().__init__(name, hull, colors, seed)
        self.more = {}      # node -> Heap in Blender axes, in the place where it is on the ship
        self.wide = hull.beam

    def corners(self, color="trim", r=0.13):
        """Posts where the sides meet the stern."""
        h = self.hull
        top = h.top(h.back)
        path = [(h.at(0, y) - 0.02, y, h.z(0, y) + 0.02) for y in top - (top - h.keel) * A((0, 0.2, 0.4, 0.6, 0.78, 0.92, 1))]
        self.add("Hull", tube(path, r, self.color(color), 5, False), both_sides=True)

    def back_windows(self, xs, y, wide=0.5, high=0.7):
        """Lit windows in the stern."""
        h = self.hull
        lean = math.atan2(h.z(0, y) - h.z(0, y + high), high)
        for x in xs:
            self._pane(wide, high, A((x, y, h.z(0, y) - 0.04)), math.pi, lean)

    # cheaper parts

    def deck(self, y, z0, z1, board=0.62, color="deck", edge=True):
        """Boards on a dark ground that shows between them."""
        h = self.hull
        self.decks.append((y, z0, z1))
        zs = list(np.linspace(z0, z1, max(int((z1 - z0) / 1.3), 2) + 1))
        wall = [max(h.half(z, y) - WALL * 0.6, 0.0) for z in zs]
        n = int(math.ceil(max(wall) / board))
        m = len(zs)
        self.add("Hull", Mesh([(s * w, y - 0.03, z) for z, w in zip(zs, wall) for s in (-1, 1)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(m - 1)], self.color("deck_seam"), True))
        for k in range(-n, n):
            v, c, f = [], [], []
            tone, cut = self.vary(color, 0.08), self.rnd.randrange(1, max(m - 1, 2))
            for j, (z, w) in enumerate(zip(zs, wall)):
                a, b = min(max(k * board, -w), w), min(max((k + 1) * board - 0.055, -w), w)
                v += [(a, y, z), (b, y, z)]
                if j == cut:
                    tone = self.vary(color, 0.08)
                if j < m - 1:
                    c.append(tone)
                    f.append((2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1))
            keep = [i for i, q in enumerate(f) if abs(v[q[0]][0] - v[q[3]][0]) + abs(v[q[1]][0] - v[q[2]][0]) > 0.03]
            if keep:
                self.add("Hull", Mesh(v, [f[i] for i in keep], [c[i] for i in keep], True))

    def rim(self, wide=0.36, high=0.2, color="trim"):
        dark, light = lin(self.color(color + "_dark") if color + "_dark" in self.colors else self.color(color)), lin(self.color(color))
        path = self.loop(up=-0.04)
        w = wide / 2
        self.add("Hull", sweep(path, [(-w, 0), (-w, high * 0.6), (-w * 0.6, high), (w * 0.6, high), (w, high * 0.6), (w, 0)][::-1], lambda k, p: light if k in (1, 2, 3, 4) else light * 0.6 + dark * 0.4, closed=True))
        self.rails.append((A([p + A((0, high - 0.02, 0)) for p in path[:len(path) // 2 + 1]]), wide))

    def wale(self, y, color="trim", high=0.2, thick=0.09, rise=None, z0=None, z1=None, stern=True):
        h = self.hull
        rise = h.line_[1] if rise is None else rise
        path = []
        for s in h.columns(9):
            z = h.back + h.length * s
            if (h.back if z0 is None else z0) - 0.01 <= z <= (h.front if z1 is None else z1):
                q = y + rise * abs(z / h.front) ** 2.2
                path.append((h.at(s, q) + 0.03, q, h.z(s, q)))
        a, b = lin(self.color(color)), lin(self.color(color + "_dark") if color + "_dark" in self.colors else self.color(color)) * 0.85
        # `aside` is to the right of the way, the left side is wanted
        m = sweep(path, [(0.05, -high / 2), (-thick, -high * 0.35), (-thick, high * 0.35), (0.05, high / 2)], lambda k, p: a if k in (2, 3) else b, caps=False)
        self.add("Hull", m, both_sides=True)
        if stern and z0 is None:
            q = y + rise
            self.add("Hull", box((2 * h.at(0, q) + 0.16, high, thick * 2), (0, q, h.z(0, q) - 0.03), self.color(color)))

    def mast(self, x, z, low, high, r=0.27, thin=0.12, collar=True, knob="gold"):
        c = lin(self.color("mast"))
        high = self.up((x, high, z))[1]
        ys = np.linspace(low, high, 4)
        self.add("Hull", tube([(x, y, z) for y in ys], list(np.linspace(r, thin, 4)), [c * k for k in (0.85, 1.03, 0.97, 1.0)], 8))
        if collar:
            self.add("Hull", lathe([(r + 0.20, 0), (r + 0.16, 0.14), (r, 0.26)], (x, low, z), self.color("iron"), around=8, closed=False),
                     lathe([(r, 0), (r + 0.06, 0.03), (r + 0.06, 0.24), (r, 0.27)], (x, low + 1.05, z), self.color("rope"), around=8, closed=False))
        if knob:
            self.add("Hull", ball(thin * 1.6, (x, high + thin, z), self.color(knob), 7, 5))
        self.tops = max(self.tops, high)

    def yard(self, y, z, long, r=0.10, x=0.0):
        h, y = self.up((long / 2, y, z))[:2]
        c, t = lin(self.color("mast")), lin(self.color("rope"))
        self.add("Hull", tube([(x - h, y, z), (x, y, z), (x + h, y, z)], [r * 0.75, r, r * 0.75], c, 6))
        for q, w in ((-0.86 * h, 0.07), (0.86 * h, 0.07), (0, 0.2)):
            self.add("Hull", tube([(x + q - w, y, z), (x + q + w, y, z)], [r * 1.3, r * 1.3], t, 6, abs(q) > 9))
        self.add("Hull", box((0.2, 0.16, 0.34), (x, y, z - 0.18), t))
        self.spars.append((A((x - h, y + r * 0.7, z)), A((x + h, y + r * 0.7, z)), r))

    def nest(self, x, z, y, r=1.02, high=0.72, shift=0.32):
        y = self.up((x, y, z))[1]
        c, n = (x, y, z + shift), 10
        dark, wood, trim = self.color("wood_dark"), self.color("wood"), self.color("trim")
        self.add("Hull", lathe([(0.2, -0.36), (r * 0.80, -0.03), (r * 0.86, 0.0), (r * 0.99, high)], c, [dark, dark, lin(wood) * 0.85, wood], around=n, closed=False))
        inner = lathe([(r * 0.76, 0.02), (r * 0.92, high)], c, dark, around=n, closed=False)
        inner.f = [q[::-1] for q in inner.f]
        inner.solid = False
        self.add("Hull", inner, Mesh([A(c) + A((r * 0.8 * math.sin(a), 0.03, r * 0.8 * math.cos(a))) for a in np.linspace(0, TAU, n + 1)[:-1]], [tuple(range(n))], dark))
        self.add("Hull", torus((x, y + high, z + shift), r * 0.96, 0.085, wood, (0, 1, 0), n, 4), torus((x, y + 0.12, z + shift), r * 0.88, 0.06, trim, (0, 1, 0), n, 3))
        self.nest_at = (c, r, high)

    def wheel(self, z, floor, r=0.52, x=0.0, up=0.98):
        o = A((x, floor + up, z))
        self.origin("Wheel", o)
        c = lin(self.color("wood"))
        m = [torus(o, r, 0.065, c * 0.9, (0, 0, 1), 12, 4), ball((0.13, 0.13, 0.12), o, self.color("trim"), 6, 4)]
        for k in range(4):
            a = TAU * k / 8
            d = A((math.cos(a), math.sin(a), 0))
            m.append(tube([o - d * (r + 0.24), o + d * (r + 0.24)], 0.042, c, 4))
        self.add("Wheel", *m)
        self.add("Hull", box((0.30, up + 0.14, 0.24), (x, floor + up / 2, z + 0.24), c * 0.9), box((0.6, 0.16, 0.5), (x, floor + 0.08, z + 0.24), self.color("wood_dark")))
        return [x, floor, z - 0.80, 0.0]

    def gun(self, side, number, z, floor, size=1.0, out=0.42, along=None):
        """Like the kit's, with a third of its triangles."""
        name = "Gun%s%d" % ("L" if side > 0 else "R", number)
        wall, s = self.hull.half(z, floor + 0.4), size
        long = 1.42 * s
        x0, y = wall + out - long, 0.80 * s
        self.origin(name, (side * x0, floor, z))
        iron, dark = lin(self.color("iron")), self.color("iron_dark")
        x1 = min(wall - WALL - 0.14 - x0, 1.0 * s)
        cut = lathe([(0.0, -0.10), (0.07, 0.0), (0.20, 0.08), (0.245, 0.28), (0.20, 0.36), (0.175, 1.10), (0.24, 1.18), (0.24, 1.30), (0.14, 1.30)], (0.12, 0, 0), [dark, dark, iron, iron * 1.15, iron, iron, iron * 1.15, iron, dark], (1, 0, 0), 8, False)
        cut.v = cut.v * s + A((0, y, 0))
        hole = Mesh([A((1.415, y / s, 0)) * s + A((0, 0.145 * s * math.cos(a), 0.145 * s * math.sin(a))) for a in np.linspace(0, TAU, 9)[:-1]], [tuple(range(8))[::-1]], self.color("bore"))
        hole.f = [q[::-1] for q in hole.f] if np.cross(hole.v[1] - hole.v[0], hole.v[2] - hole.v[0])[0] > 0 else hole.f
        m = [cut, hole, box((x1, 0.12 * s, 0.5 * s), (x1 / 2, 0.26 * s, 0), self.color("wood_dark"))]
        for q in (-1, 1):
            m.append(slab([(0, 0.17), (x1 / s, 0.17), (x1 / s, 0.80), (0.55, 0.78), (0.0, 0.42)], 0.12, self.color("wood")).move((0, 0, q * 0.27 * s), size=s))
            for x in (0.18 * s, x1 - 0.16 * s):
                m.append(lathe([(0.17 * s, 0), (0.17 * s, 0.11 * s)], (x, 0.17 * s, q * 0.33 * s - (0.11 * s if q < 0 else 0)), self.color("wood_dark"), (0, 0, 1), 6))
        for q in m:
            if side < 0:
                q.mirror()
            q.move((side * x0, floor, z))
        self.add(name, *m)
        self.ports[side].append([side * (x0 + long), floor + y, z])
        self.gunners[side].append([side * (x0 - 0.62), floor, z, side * SIDE])

    def muzzle(self, p, yaw, size=1.0, frame="trim", mirror=False):
        """A window with a muzzle in it; it looks along yaw."""
        s, iron = size, lin(self.color("iron"))
        m = [box((0.60 * s, 0.56 * s, 0.10), (0, 0, 0.09), self.color("bore"))]
        for q in (-1, 1):
            m += [box((0.12 * s, 0.78 * s, 0.2), (q * 0.35 * s, 0, 0.05), self.color(frame)), box((0.60 * s, 0.12 * s, 0.2), (0, q * 0.33 * s, 0.05), self.color(frame))]
        m += [lathe([(0.17 * s, 0.1), (0.17 * s, 0.30), (0.225 * s, 0.33), (0.225 * s, 0.45), (0.13 * s, 0.45)], (0, 0, 0), [iron, iron, iron * 1.15, iron * 1.1, iron * 0.7], (0, 0, 1), 8, False),
              Mesh([(0.135 * s * math.cos(a), 0.135 * s * math.sin(a), 0.445) for a in np.linspace(0, TAU, 9)[:-1]], [tuple(range(8))], self.color("bore"))]
        for q in m:
            q.move(p, yaw)
            self.add("Hull", q.mirror() if mirror else q)

    def port_gun(self, z, y, size=1.0, lid=None, sides=(1, -1)):
        for side in sides:
            p, n = self.hull.skin(z, y, 1)
            n = unit((n[0], 0, n[2]))
            self.muzzle(p, math.atan2(n[0], n[2]), size, "trim", side < 0)
            e = p + n * 0.45
            self.ports[side].append([side * e[0], e[1], e[2]])

    def lantern(self, at, size=1.0, arm=None, glow=None):
        s, iron, at = size, self.color("iron_dark"), A(at, float)
        m = [lathe([(0.03, 0.03), (0.09, -0.13), (0.25, -0.27), (0.24, -0.33)], (0, 0, 0), iron, around=6), lathe([(0.12, -0.82), (0.18, -0.78), (0.16, -0.69)], (0, 0, 0), iron, around=6)]
        for k in range(3):
            d = A((math.cos(TAU * k / 3), 0, math.sin(TAU * k / 3)))
            m.append(tube([d * 0.215 + A((0, -0.30, 0)), d * 0.165 + A((0, -0.72, 0))], 0.024, iron, 3, False))
        for q in m:
            self.add("Hull", q.move(at, size=s))
        self.add("Glow", lathe([(0.14, -0.71), (0.175, -0.52), (0.20, -0.31)], (0, 0, 0), [self.color("glow_edge"), "#fff2c0", self.color("glow")], around=6).move(at, size=s), kind="glow")
        if arm is not None:
            arm = A(arm, float)
            self.add("Hull", tube([arm, (arm + at) / 2 + A((0, 0.22, 0)), at], 0.04, iron, 4))

    def edge(self, name, shape, o, color="emblem", wide=0.022):
        """A golden line along the border of a square sail."""
        for a, b in (((-0.9, 0.06), (0.9, 0.06)), ((0.9, 0.06), (0.9, 0.93)), ((0.9, 0.93), (-0.9, 0.93)), ((-0.9, 0.93), (-0.9, 0.06))):
            self.decal(name, shape, o, [[A(a) + (A(b) - a) * t for t in np.linspace(0, 1, 7)]], self.color(color), wide)

    def heap(self, path, wide, high, seed=0, rag=0.25):
        """Soft snow along a line, with fewer sides than the kit's."""
        rnd = random.Random(seed)
        path = [A(p, float) for p in path]
        if len(path) == 5:
            path = [path[0], path[1], path[3], path[4]]
        n = len(path)
        v, c, f = [], [], []
        up = A((0, 1.0, 0))
        prof = [(-0.52, -0.12), (-0.36, 0.86), (0.36, 0.86), (0.52, -0.12)]
        for i in range(n):
            d = path[min(i + 1, n - 1)] - path[max(i - 1, 0)]
            side = unit(np.cross(up, unit(d)))
            k = math.sin(math.pi * (0.06 + 0.88 * i / (n - 1))) ** 0.5 * (1 + rag * rnd.uniform(-1, 1))
            for q, h in prof:
                hang = 0.6 * rnd.random() * high if h < 0 else 0
                v.append(path[i] + side * q * wide * (0.6 + 0.4 * k) + up * (h * high * k - hang))
                c.append(lin(self.color("snow")) if h > 0 else mix(self.color("snow_low"), self.color("snow"), 0.2))
        m = len(prof)
        f = [(i * m + k, i * m + k + m, i * m + k + m + 1, i * m + k + 1) for i in range(n - 1) for k in range(m - 1)]
        f += [tuple(range(m)), tuple((n - 1) * m + k for k in range(m))[::-1]]
        return Mesh(v, f, c, solid=True)

    def posts(self, path, up=0.6, gap=0.8, color="wood", rail="trim", wide=0.24):
        """A light balustrade."""
        self.balustrade(path, up, gap, color, rail, wide, 4)

    def round_the_stern(self, y, z_front, up=0.55, color="wood", rail="trim", gap=0.85):
        """Posts and rail on the walls of the back deck; y is the top of the wall there."""
        h = self.hull
        n = 4
        zs = np.linspace(z_front, h.back + 0.12, n)
        side = [A((h.half(z + 0.05, y) - WALL / 2, y + 0.12, z)) for z in zs]
        self.posts(side + [p * A((-1, 1, 1)) for p in side[::-1]], up, gap, color, rail)

    def bowsprit(self, a, b, r=0.18, color="mast"):
        a, b = A(a, float), A(b, float)
        m = a + (b - a) * 0.35
        self.add("Hull", tube([a, m, b], [r, r * 0.95, r * 0.7], self.color(color), 8), ball(r * 0.9, b, self.color("rope"), 6, 4), tube([m, m + (b - a) * 0.10], r * 1.22, self.color("rope"), 8))
        self.spars.append((m + A((0, r, 0)), b + A((0, r * 0.6, 0)), r))

    def gaff(self, name, z, low, high, long, boom, still=False, deep=0.35, stripes=None, rake=0.55, color=None):
        """The sail behind the last mast (at z): under a slanted spar, over a boom. low/high: heights of the spar at the mast and at its end, boom: height of the lower spar."""
        c = self.color("mast")
        a, b = A((0.0, low, z - 0.12)), A((0.0, high, z - long))
        p, q = A((0.0, boom, z - 0.12)), A((0.0, boom + 0.35, z - long * 0.92))
        e, g, h, i = (self.up(o) for o in (a, b, p, q))
        self.add("Hull", tube([e + (e - g) * 0.12, e, g + (g - e) * 0.06], [0.06, 0.08, 0.055], c, 6), tube([h, i + (i - h) * 0.08], [0.075, 0.05], c, 6))
        self.spars.append((e + A((0, 0.07, 0)), g + A((0, 0.05, 0)), 0.09))
        node = "Hull" if still else name
        if not still:
            self.origin(name, a, SIDE)
        n, m = 5, 6
        v, col, f = [], [], []
        base = lin(self.color("sail"))
        fold = lin(self.color("sail_fold"))
        inset = A((0, -0.09, 0))
        for i in range(n + 1):
            for k in range(m + 1):
                t, s = i / n, k / m
                x = (a + inset) * (1 - s) * (1 - t) + (b + inset) * s * (1 - t) + (p - inset) * (1 - s) * t + (q - inset) * s * t
                x = x + A((deep * math.sin(math.pi * s) * math.sin(math.pi * (0.1 + 0.8 * t)), 0, 0.10 * long * math.sin(math.pi * t) * s))
                v.append(x)
                tone = base if stripes is None else lin(self.color(stripes[min(int(s * 0.999 * len(stripes)), len(stripes) - 1)]))
                col.append(tone * (1 - 0.14 * abs(2 * t - 1) ** 2) if stripes else mix(base, fold, 0.6 * abs(2 * t - 0.9) ** 2))
        for i in range(n):
            for k in range(m):
                o = i * (m + 1) + k
                f.append((o, o + m + 1, o + m + 2, o + 1))
        if stripes:     # hard edges between the stripes
            cc = [col_ for i in range(n) for k in range(m) for col_ in [lin(self.color(stripes[int((k + 0.5) / m * len(stripes))]))]]
            self.add(node, Mesh(v, f, cc), kind="both", cloth=True)
        else:
            self.add(node, Mesh(v, f, col), kind="both", cloth=True)
        return lambda s, t: v[int(round(t * n)) * (m + 1) + int(round(s * m))]

    def sheet(self, name, shape, o, grid, color, lift=0.045):
        """Something painted on a billowing sail that follows its bend: rows of (u, v)."""
        n = [self.away(shape, *q) for row in grid for q in row]
        v = [o + shape(*q) + a * lift for q, a in zip([q for row in grid for q in row], n)]
        m = len(grid[0])
        self._twice(name, v, [(i * m + k, (i + 1) * m + k, (i + 1) * m + k + 1, i * m + k + 1) for i in range(len(grid) - 1) for k in range(m - 1)], n, self.color(color))

    def sew(self, name, shape, o, u, q, wide, high, color, tilt=0.0, thread="#6d5a44"):
        """A patch with its stitches on a square sail."""
        def at(x, y):
            c, s = math.cos(tilt), math.sin(tilt)
            return (u + wide * (x * c - y * s), q + high * (x * s + y * c))
        k = 4 if wide > 0.13 else 2
        self.sheet(name, shape, o, [[at(x * (1 + 0.05 * y * y), y * (1 - 0.06 * x)) for x in np.linspace(-1, 1, k)] for y in np.linspace(-1, 1, k)], color)
        lines = []
        for k in (-0.6, 0.0, 0.6):
            lines += [[at(k, -1.28), at(k, -0.74)], [at(k, 0.74), at(k, 1.28)], [at(-1.28, k), at(-0.74, k)], [at(0.74, k), at(1.28, k)]]
        for a in lines:
            v = [o + shape(*p) + self.away(shape, *p) * 0.06 for p in a]
            d = unit(np.cross(v[1] - v[0], self.away(shape, *a[0]))) * 0.022
            self.add(name, Mesh([v[0] - d, v[0] + d, v[1] + d, v[1] - d], [(0, 1, 2, 3)], thread), kind="both")

    def plank(self, z0, z1, y, high, color, side=1, out=0.07, slope=0.0):
        """A board nailed onto the outer side."""
        v, f = [], []
        n = 4
        for i in range(n + 1):
            z = z0 + (z1 - z0) * i / n
            yy = y + slope * (i / n - 0.5)
            for w in (-0.5, 0.5):
                p, m = self.hull.skin(z, yy + w * high, 1)
                v += [p, p + m * out]
        for i in range(n):
            a, b = i * 4, i * 4 + 4
            f += [(a + 1, b + 1, b + 3, a + 3)[::-1], (a + 2, a + 3, b + 3, b + 2), (a, b, b + 1, a + 1)]
        f = [q if i % 3 == 0 else q[::-1] for i, q in enumerate(f)] + [(0, 2, 3, 1), (n * 4, n * 4 + 1, n * 4 + 3, n * 4 + 2)]
        m = Mesh(v, f, self.color(color), True, solid=True)
        self.add("Hull", m if side > 0 else m.mirror())
        for z in (z0 + 0.08 * (z1 - z0), z1 - 0.08 * (z1 - z0)):
            p, k = self.hull.skin(z, y, side)
            self.add("Hull", ball(0.055, p + k * out, self.color("iron"), 4, 3))

    # soft things

    def soft(self, name, heap):
        self.more.setdefault(name, K.Heap()).set(heap)

    def heaps(self):
        out = super().heaps()
        for name, heap in self.more.items():
            o = self.origins.setdefault(name, A((0.0, 0, 0)))
            out.setdefault(name, K.Heap()).set(heap, tuple(-o))
        return out

    def _tree(self, names, walls=False):
        v, f = [], []
        for name in names:
            for _, m in self.nodes.get(name, []):
                f += [tuple(len(v) + i for i in q) for q in m.f]
                v += [tuple(p) for p in m.v]
            for parts in self.more[name].parts.values() if name in self.more else ():
                for w, t, *_ in parts:
                    f += [tuple(len(v) + i for i in q) for q in t.tolist()]
                    v += [(p[0], p[2], -p[1]) for p in w]
        return BVHTree.FromPolygons(v, f)

    # the end

    def walk(self, start, step=0.25):
        self.ground = self._tree(["Hull"])
        grid = Ship.walk(self, start, step)  # for the boarding party
        print("model   room for feet: %d places" % (self.grid > -90).sum())
        return grid

    def _report(self, walk):
        pass

    def floor(self, walk, x, z):
        high = max((d[0] for d in self.decks if d[1] - 0.01 <= z <= d[2] + 0.01), default=self.decks[0][0])
        hit = self.ground.ray_cast(Vector((x, max(high, getattr(self, "roof", 0.0)) + 0.6, z)), Vector((0, -1, 0)), 6.0)
        return -99.0 if hit[0] is None else hit[0].y

    def snow(self, sides=6, edge=0.24, seed=3):
        super().snow(sides, edge, seed)

    def done(self, crew, helm, **more):
        """crew: [(x, z, yaw)]."""
        self.finish({"helm": helm, "crew": [[x, 0.0, z, yaw] for x, z, yaw in crew]}, BOOK, "rival_" + self.name[6:])
        book = os.path.join(FOLDER, BOOK)
        data = json.load(open(book))
        one = data[self.name]
        one["beam"] = round(self.wide, 2)
        one.update(more)
        order = ["rival_" + k for k in SHIPS]
        with open(book, "w") as f:
            f.write("{\n" + ",\n".join("%s: %s" % (json.dumps(k), json.dumps(data[k], separators=(",", ":"))) for k in sorted(data, key=lambda k: order.index(k) if k in order else 99)) + "\n}\n")


def begin(name, hull, colors, main, back, wall, front, back_rail=0.55, stairs=(1.35,), many=13, stem="trim", steps_long=1.5, gap=0.9):
    """Hull, two decks, the wall between them and stairs: what all of them have."""
    s = Rival("rival_" + name, hull, colors)
    s.shell(many, main, 0.5)
    s.rim()
    s.stem(stem)
    s.deck(main, wall, front)
    s.deck(back, hull.back + 0.15, wall)
    s.bulkhead(wall, main, back, board=0.7)
    for x in stairs:
        s.stairs(x, wall, wall + steps_long, main, back, 1.25)
    s.keep_free = [(wall, wall + steps_long + 0.3, main)]
    if back_rail:
        s.round_the_stern(hull.top(hull.back), wall + 0.15, back_rail, gap=gap)
    s.rudder(1.2, 0.85)
    s.corners(stem)
    return s


# --- the ships ---

def gull():
    """13 m: old boards, sails full of patches."""
    main, back, wall = 1.98, 3.1, -2.6
    hull = Side(13.0, 5.4, [(-6.5, 3.15), (-2.5, 3.15), (-1.3, 2.4), (3.0, 2.4), (6.5, 3.15)], planks=6, line=(1.55, 0.55), stern=0.78, bow=0.55)
    s = begin("gull", hull, {"hull": "#b5793f", "hull_low": "#93592f", "trim": "#c98f45", "trim_dark": "#8f5f2c", "deck": "#cfa066", "sail": "#f3e6c8", "blue": "#7f97a8", "blue_sail": "#6d9cc0",
                             "ochre": "#e0ac4c", "red": "#d5706a", "green": "#7db46c", "lilac": "#9c86a6"}, main, back, wall, 5.9, stairs=(1.45,))
    s.wale(0.5)
    s.back_windows((-0.8, 0.8), 1.75, 0.46, 0.64)
    helm = s.wheel(-3.7, back, 0.46)
    z = 0.8
    s.big(1.65, 1.35, 3.2, z)
    s.mast(0, z, main, 11.2, 0.25, 0.11, knob=None)
    s.yard(7.7, z + 0.34, 5.6, 0.11)
    shape, o = s.sail("Sail0", z + 0.34, 7.65, 3.95, 4.9, 5.1, 0.95)
    for u, q, w, h, c, t in ((0.18, 0.24, 0.20, 0.125, "ochre", 0.05), (-0.72, 0.55, 0.15, 0.115, "blue_sail", -0.10), (0.45, 0.72, 0.17, 0.10, "red", 0.12), (-0.62, 0.15, 0.10, 0.06, "green", 0.4), (-0.28, 0.38, 0.09, 0.06, "sail_fold", 0.1), (0.55, 0.10, 0.08, 0.05, "lilac", 0.0)):
        s.sew("Sail0", shape, o, u, q, w, h, c, t)
    s.nest(0, z, 8.6, 0.80, 0.62, 0.0)
    s.flag("Flag0", (0, 11.15, z - 0.1), 1.8, 0.85, "#d8473f")
    for t, y, c in ((0.15, -0.2, "#3f9f8a"), (0.42, -0.5, "#e98a4a"), (0.62, -0.22, "#3f9f8a")):   # its own patches
        for x in (0.02, -0.02):
            q = A((0.10 * math.sin(t * 5.2) * t ** 0.5 + x * 1.2, 11.15 + y, z - 0.1 - 1.8 * t))
            s.add("Flag0", Mesh([q + A((0, a, b)) for a, b in ((-0.12, -0.15), (-0.12, 0.13), (0.13, 0.15), (0.12, -0.13))], [(0, 1, 2, 3)], c), kind="both")
    # mast behind with its sail
    y = -3.0
    s.mast(0, y, back, 8.3, 0.19, 0.10, knob=None)
    s.gaff("Sail1", y, 6.0, 7.5, 2.7, 4.7)
    for (a, b), c in (((0.55, 0.3), "blue_sail"), ((0.25, 0.75), "green"), ((0.8, 0.72), "ochre")):
        zz, yy = y - 0.15 - 2.5 * a, (6.0 + 1.4 * a) * (1 - b) + (4.8 + 0.3 * a) * b
        for x in (0.40, 0.33):
            s.add("Sail1", Mesh([(x * (1 - 0.35 * abs(2 * a - 1)), yy + p, zz + q) for p, q in ((-0.28, -0.3), (-0.3, 0.28), (0.27, 0.3), (0.3, -0.27))], [(0, 1, 2, 3)], s.color(c)), kind="both")
    s.bowsprit((0, 2.95, 5.4), (0, 4.1, 8.5), 0.17)
    s.jib("Sail2", (0, 7.4, 1.5), (0, 4.15, 8.2), (0, 3.5, 3.7), 0.3)
    for a, b, c in ((0.62, 0.30, "blue_sail"), (0.80, 0.62, "red")):      # patches of the jib
        p = A((0, 7.4, 1.5)) * (1 - a) + (A((0, 4.15, 8.2)) * (1 - b) + A((0, 3.5, 3.7)) * b) * a
        for x in (0.30, 0.23):
            s.add("Sail2", Mesh([p + A((x * 0.9, q, w)) for q, w in ((-0.30, -0.34), (-0.26, 0.32), (0.32, 0.30), (0.30, -0.30))], [(0, 1, 2, 3)], s.color(c)), kind="both")
    s.rope((0, 11.0, z), (0, 4.15, 8.3))
    s.bunting((0, 10.4, z), (0, 8.2, y), 0.35, 5, 0.6, ("#e4b04a", "#4f9aa8", "#d5605a"))
    for q in (-1, 1):
        s.rope((q * 2.5, 7.75, z + 0.34), (0, 8.5, z))
        s.rope((q * 2.5, 4.1, z + 0.5), (q * 2.45, 2.5, -0.6))
    # mended sides
    for side in (1, -1):
        s.plank(1.2, 3.4, 1.25, 0.34, "blue", side, slope=0.1)
        s.plank(-1.9, -0.4, 0.42, 0.34, "blue", side)
        s.plank(-4.6, -3.3, 1.55, 0.36, "lilac", side)
        s.plank(3.6, 4.9, 0.8, 0.32, "trim", side, slope=-0.12)
        p, n = hull.skin(-0.7, 2.25, side)
        s.add("Hull", Mesh([p + n * 0.12 + A((0, a, b)) for a, b in ((0.25, -0.4), (0.25, 0.4), (-0.45, 0.33), (-0.28, 0.1), (-0.55, -0.1), (-0.35, -0.33))], [(0, 1, 2, 3, 4, 5)], s.color("green")), kind="both")
        loop = []
        for t in np.linspace(0, 1, 9):
            zz = 2.6 + 3.2 * t
            p, n = hull.skin(zz, 2.35 + 0.5 * t - 1.0 * math.sin(math.pi * t), side)
            loop.append(p + n * 0.08)
        s.add("Hull", tube(loop, 0.05, s.color("rope"), 5))
        s.window(-4.9, 2.0, 0.42, 0.6, (side,))
        s.window(-3.7, 2.0, 0.42, 0.6, (side,))
        s.gun(side, 0, 1.5, main, 0.95)
    p, n = hull.skin(3.4, 1.3, 1)
    s.barrel(p + n * 0.38 + A((0, -0.35, 0)), 0.30, 0.6)
    for g in (2.3, -0.9):
        s.port_gun(g, 0.98, 0.95)
    s.snow()
    s.done([(0.75, 4.3, 0.5), (-0.95, 3.6, -0.5), (1.55, 2.6, 0.9), (-1.45, 0.2, -1.2), (0.9, -4.9, 0.4)], helm)


def walrus():
    """15 m: thick logs and ice."""
    main, back, wall = 2.0, 3.2, -3.4
    hull = Side(15.0, 6.0, [(-7.5, 3.5), (-3.3, 3.5), (-2.0, 2.65), (3.4, 2.65), (7.5, 3.35)], planks=5, line=(1.6, 0.5), stern=0.86, bow=0.46)
    ice, light, deep = "#a9d8ee", "#e4f5fd", "#74b6d8"
    s = begin("walrus", hull, {"hull": "#9a6440", "hull_low": "#7b4c30", "trim": ice, "trim_dark": deep, "deck": "#b98a60", "wood": "#a06a42", "mast": "#a06a40", "sail": "#f1e4c8", "stone": "#8f99a6"}, main, back, wall, 6.9,
              0, stairs=(1.6,), stem="wood_dark")
    for x in (-1.2, 1.2):
        s.add("Hull", box((1.5, 0.8, 0.2), (x, 2.4, hull.z(0, 2.4) - 0.02), deep), box((1.0, 0.42, 0.26), (x, 2.45, hull.z(0, 2.4) - 0.02), light))
    helm = s.wheel(-4.6, back, 0.5)
    # a rim of ice with icicles
    path = s.loop(up=0.08)
    s.add("Hull", sweep(path, [(-0.32, 0), (-0.34, 0.16), (-0.18, 0.28), (0.18, 0.28), (0.34, 0.16), (0.32, 0)][::-1], lambda k, p: lin(light) if k in (2, 3) else lin(ice), closed=True))
    rnd = random.Random(4)
    for i in range(20):
        z = -7.0 + 13.6 * i / 19
        for side in (1, -1):
            y = hull.top(z) + 0.08
            p, n = hull.skin(z, y - 0.1, side)
            r, l = rnd.uniform(0.13, 0.22), rnd.uniform(0.35, 0.9) * (0.6 if i % 2 else 1)
            s.add("Hull", tube([p + n * 0.14, p + n * 0.13 - A((0, l * 0.5, 0)), p + n * 0.10 - A((0, l, 0))], [r * 1.3, r * 0.75, 0.01], [lin(light), lin(ice), lin(light)], 4, False))
    # bundles of logs along the sides
    for side in (1, -1):
        for z, y, w, h in ((5.2, 1.7, 1.3, 0.7), (4.0, 1.2, 0.9, 0.45), (6.1, 1.0, 0.8, 0.8)):    # sheets of ice at the bow
            p, n = hull.skin(z, y, side)
            s.add("Hull", slab([(-0.5 * w, -0.2 * h), (-0.2 * w, -0.5 * h), (0.15 * w, -0.3 * h), (0.5 * w, -0.45 * h), (0.42 * w, 0.2 * h), (0.1 * w, 0.5 * h), (-0.35 * w, 0.4 * h)], 0.14, ice, light).move(p, math.atan2(n[0], n[2])))
        for k, (y, out) in enumerate(((0.05, 0.38), (0.62, 0.42), (1.19, 0.34))):
            a, b = -5.6 + 0.35 * (k % 2), 3.3 - 0.3 * (k % 2)
            zs = np.linspace(a, b, 6)
            w = [hull.half(z, y) + out - 0.10 for z in zs]
            pts = [(side * q, y, z) for q, z in zip(w, zs)]
            s.add("Hull", tube(pts, 0.31, [s.vary("wood", 0.12) for _ in zs], 7, False))
            for e, d in ((pts[0], -1), (pts[-1], 1)):
                for r, c, u in ((0.31, "#d9ab74", 0.0), (0.20, "#bf8a55", 0.012), (0.13, "#d9ab74", 0.02)):
                    s.add("Hull", Mesh([A(e) + A((r * math.cos(t), r * math.sin(t), d * u)) for t in np.linspace(0, TAU, 9)[:-1]], [tuple(range(8))[::d]], c, True))
        for z in (-4.9, 2.6):
            for q in (0, 0.16):
                w = hull.half(z, 0.7)
                s.add("Hull", tube([(side * (w - 0.1), 1.62, z + q), (side * (w + 0.45), 1.58, z + q), (side * (w + 0.68), 1.15, z + q), (side * (w + 0.70), 0.0, z + q), (side * (w + 0.3), -0.4, z + q)], 0.06, s.color("rope"), 4))
        for z in (-2.6, -0.95, 1.05):   # bands of stone
            w = hull.half(z, 0.7)
            s.add("Hull", tube([(side * (hull.half(z, 2.6) + 0.04), 2.75, z), (side * (hull.half(z, 1.6) + 0.10), 1.62, z), (side * (w + 0.66), 1.28, z), (side * (w + 0.70), -0.3, z)], 0.19, s.color("stone"), 4))
        s.gun(side, 0, 0.05, main, 1.05)
        for z in (-5.9, -4.5):         # panes of ice in the back
            p, n = hull.skin(z, 2.65, side)
            s.add("Hull", block((1.15, 0.72, 0.16), (0, 0, 0), deep, 0.05).move(p, math.atan2(n[0], n[2])), block((0.7, 0.36, 0.20), (0, 0.05, 0), light, 0.05).move(p, math.atan2(n[0], n[2])))
    for g in (-1.75, 0.1, 1.8):
        for side in (1, -1):
            w = hull.half(g, 0.62) + 0.62
            s.muzzle((side * w, 0.66, g), side * SIDE, 1.05, "stone")
            s.ports[side].append([side * (w + 0.5), 0.66, g])
    # a block of ice round the foot of the bow
    for x, y, z, r, k in ((0, 0.3, 6.6, 1.0, 1), (0.95, 0.0, 5.7, 0.95, 2), (-0.95, 0.05, 5.7, 0.95, 3), (0.35, -0.2, 7.5, 0.7, 4), (-0.45, -0.15, 7.3, 0.7, 5), (1.7, -0.2, 4.6, 0.8, 6), (-1.7, -0.2, 4.6, 0.8, 7)):
        s.soft("Hull", K.Heap().set(K.lump((r, r, r * 1.25), ice, "#5fa9cf", k, 6, 3, 0.18, True), (x, y - 0.9, z), k * 1.3))
    # masts with snow caps
    s.big(1.7, 1.35, 3.6, 3.4)
    for z, top, r in ((3.4, 9.6, 0.33), (-0.9, 11.8, 0.36)):
        s.mast(0, z, main, top, r, r * 0.82, True, None)
        s.add("Hull", lathe([(r * 0.85, -0.55), (r * 1.02, -0.25), (r * 1.0, 0.10), (r * 0.8, 0.16), (0.0, 0.17)], s.up((0, top, z)), [ice, light, light, "#ffffff", "#ffffff"], around=9, closed=False))
    s.yard(8.3, 3.85, 4.6, 0.15)
    s.yard(9.9, -0.42, 5.2, 0.15)
    s.sail("Sail1", 3.85, 8.2, 4.4, 4.0, 4.3, 0.85, panels=4)
    s.sail("Sail0", -0.42, 9.8, 5.2, 4.6, 4.9, 0.9, panels=4)
    s.nest(0, -0.9, 10.5, 0.82, 0.70, 0.0)
    s.mast(0, -4.0, back, 8.2, 0.2, 0.13, knob=None)
    s.gaff("Sail2", -4.0, 6.7, 8.1, 2.8, 5.2)
    s.bowsprit((0, 3.0, 5.9), (0, 3.9, 9.1), 0.34)
    e = unit(A((0, 0.9, 3.2)))
    for r, c, u in ((0.27, "#d9ab74", 0.30), (0.17, "#bf8a55", 0.315)):
        s.add("Hull", lathe([(r, 0.0), (0.0, 0.02)], A((0, 3.9, 9.1)) + e * u, c, e, 10, False))
    s.rope((0, 8.6, 3.5), (0, 4.1, 8.7), r=0.05)
    for q in (-1, 1):
        s.rope((q * 2.0, 4.5, 4.0), (q * 1.9, 2.8, 4.6), r=0.04)
        s.rope((q * 2.3, 5.3, -0.3), (q * 2.75, 2.8, -1.8), r=0.04)
    s.flag("Flag0", (0, 11.4, -1.25), 1.5, 0.7, "#c9553f")
    s.lantern((0, 4.4, -7.9), 0.9, (0, 3.6, -7.4))
    s.snow()
    s.done([(0.95, 5.2, 0.4), (-1.0, 4.4, -0.5), (1.65, 1.9, 1.0), (-1.6, 1.4, -1.1), (0.9, -5.6, 0.4)], helm)


def fox():
    """16 m: white and gold with purple sails."""
    main, back, wall = 2.2, 3.4, -3.4
    hull = Side(16.0, 5.8, [(-8, 3.75), (-3.2, 3.5), (-2.0, 2.65), (3.6, 2.65), (8.0, 3.55)], planks=7, line=(1.7, 0.6), stern=0.76, bow=0.72)
    s = begin("fox", hull, {"hull": "#f1ece6", "hull_low": "#cdc6cc", "seam": "#a99ca8", "trim": "#e9b84a", "trim_dark": "#b98527", "deck": "#e6d9c8", "deck_seam": "#a9978a", "inside": "#d9cfcc", "wood": "#efe8e2", "wood_dark": "#b7a9b4",
                            "mast": "#e6dcd6", "rope": "#c9a566", "sail": "#6b3aa8", "sail_fold": "#4d2684", "emblem": "#f0be4e", "flag": "#7a43bb", "lilac": "#a58bd0", "lilac_dark": "#8068b0"}, main, back, wall, 7.4, stairs=(1.45,))
    s.wale(0.35, "lilac", 0.2)
    s.wale(1.75, "lilac", 0.2, stern=False)
    s.wale(2.15, z1=-3.0, rise=0, high=0.15)
    s.back_windows((-1.0, 0, 1.0), 2.45, 0.46, 0.72)
    helm = s.wheel(-4.6, back, 0.48)
    main_z, fore = -0.2, 4.3
    s.big(1.75, 1.35, 3.6, fore)
    s.mast(0, main_z, main, 13.2, 0.24, 0.10)
    s.mast(0, fore, main, 11.0, 0.21, 0.09)
    for y, z, long in ((7.7, main_z + 0.33, 5.0), (10.6, main_z + 0.33, 3.8), (6.7, fore + 0.3, 4.3), (9.1, fore + 0.3, 3.2)):
        s.yard(y, z, long, 0.09)
        for q in (-1, 1):
            s.add("Hull", ball(0.13, s.up((q * long / 2, y, z)), s.color("trim"), 6, 4))
    shape, o = s.sail("Sail0", main_z + 0.33, 7.65, 4.5, 4.4, 4.7, 0.9, panels=4, rows=6)
    s.edge("Sail0", shape, o)
    s.edge("Sail0", *s.sail("Sail0", main_z + 0.33, 10.55, 8.05, 3.3, 4.1, 0.65, panels=4, rows=5))
    whole_fish(s, "Sail0", shape, o, 2.3, 2 / 4.3, 1 / 3.15)
    s.edge("Sail1", *s.sail("Sail1", fore + 0.3, 6.65, 4.3, 3.7, 4.0, 0.7, panels=4, rows=5))
    s.edge("Sail1", *s.sail("Sail1", fore + 0.3, 9.05, 7.0, 2.7, 3.4, 0.5, panels=4, rows=5))
    s.jib("Sail2", (0, 7.7, 5.2), (0, 4.6, 10.0), (0, 4.0, 6.6), 0.28)
    s.nest(0, main_z, 11.1, 0.72, 0.6, 0.0)
    s.flag("Flag0", (0, 13.1, main_z - 0.1), 1.9, 0.85)
    s.mast(0, -4.0, back, 8.9, 0.17, 0.09)
    s.gaff("Sail3", -4.0, 6.9, 8.3, 2.6, 5.2, True)
    s.bowsprit((0, 3.2, 7.0), (0, 4.6, 10.4), 0.17)
    s.add("Hull", ball(0.2, (0, 4.62, 10.42), s.color("trim"), 7, 5))
    curl(s, (0, 2.5, 8.35), 0.62)
    s.rope((0, 10.8, fore), (0, 4.65, 10.2))
    s.rope((0, 12.6, main_z), (0, 8.7, -4.0), 0.5)
    for q in (-1, 1):
        s.rope((q * 1.6, 9.15, fore + 0.3), (0, 10.0, fore))
        s.rope((q * 2.1, 7.75, main_z + 0.33), (0, 8.6, main_z))
        # golden garlands at the bow
        for k in range(3):
            pts = []
            for t in np.linspace(0, 1, 7):
                p, n = hull.skin(3.4 + 1.35 * (k + t), hull.top(3.4 + 1.35 * (k + t)) - 0.12 - 0.42 * math.sin(math.pi * t), q)
                pts.append(p + n * 0.06)
            s.add("Hull", tube(pts, 0.05, s.color("trim"), 4, False))
        for g in (-6.7, -5.5, -4.3):
            s.window(g, 2.45, 0.46, 0.72, (q,))
        s.gun(q, 0, 1.3, main)
        s.lantern((q * 2.3, 4.95, -7.9), 0.9)
        s.add("Hull", tube([(q * 2.2, 4.2, -7.75), (q * 2.3, 5.05, -7.9)], 0.04, s.color("trim"), 5))
    for g in (3.2, 1.5, -0.3, -2.0):
        s.port_gun(g, 1.15, 0.85)
    s.snow()
    s.done([(0.95, 5.6, 0.45), (-1.0, 5.2, -0.5), (1.5, 2.6, 0.9), (-1.6, -1.0, -1.1), (1.0, -5.6, 0.5)], helm)


def whole_fish(s, name, shape, o, size, ku, kv, middle=0.5):
    """A golden fish on a sail."""
    at = lambda x, y: (x * size * ku, middle - y * size * kv)  # noqa: E731
    c = s.color("emblem")
    xs = [-0.5, -0.46, -0.36, -0.22, -0.06, 0.10, 0.22, 0.32, 0.42, 0.54]
    up = [0.0, 0.07, 0.15, 0.20, 0.27, 0.17, 0.06, 0.09, 0.16, 0.25]        # with the fin on its back and the tail
    low = [0.0, 0.07, 0.15, 0.195, 0.19, 0.13, 0.06, 0.09, 0.16, 0.25]
    s.sheet(name, shape, o, [[at(x - (0.10 * (1 - abs(q)) if x > 0.5 else 0), (a if q > 0 else b) * q) for x, a, b in zip(xs, up, low)] for q in (1, 0.5, 0, -0.5, -1)], c)
    dark = s.color("sail_fold")
    s.decal(name, lambda u, q: shape(u, q) + A((0, 0, 0.03)), o, [[at(-0.27 + 0.06 * math.sin(t), 0.16 * math.cos(t)) for t in np.linspace(0.3, 2.8, 5)]], dark, 0.012)
    p = [at(-0.37 + 0.03 * math.cos(a), 0.05 + 0.03 * math.sin(a)) for a in np.linspace(0, TAU, 7)[:-1]]
    n = [s.away(shape, *q) for q in p]
    s._twice(name, [o + shape(*q) + a * 0.07 for q, a in zip(p, n)], [tuple(range(6))], n, dark)


def curl(s, at, size, color="trim"):
    """A golden scroll under the bowsprit."""
    pts = []
    for t in np.linspace(0, 1, 13):
        a = -0.6 + t * 8.2
        r = size * (1 - 0.78 * t)
        pts.append(A(at) + A((0, r * math.sin(a), r * math.cos(a))))
    s.add("Hull", tube(pts, list(np.linspace(0.17, 0.09, 13)), s.color(color), 5), tube([A(at) + A((0, -0.9, -0.75)), A(at) + A((0, -0.75, 0.1)), pts[0]], [0.10, 0.15, 0.17], s.color(color), 6))


def bear():
    """14 m: a round barrel of a ship, honey runs over its rim."""
    main, back, wall = 2.2, 3.3, -2.9
    honey, light = "#f2a81d", "#ffc94a"
    hull = Side(14.0, 7.4, [(-7, 3.75), (-3.0, 3.75), (-1.7, 2.75), (2.9, 2.75), (7, 3.5)], planks=6, line=(1.6, 0.35), stern=0.80, bow=0.44, rake=(3.6, 2.2), tumble=0.16)
    s = begin("bear", hull, {"hull": "#dd9a3f", "hull_low": "#b8692c", "seam": "#8a4c20", "trim": "#eda92a", "trim_dark": "#c77f17", "deck": "#c98a55", "deck_seam": "#7c4a2a", "wood": "#b8763f", "inside": "#c98a3f", "mast": "#a4663a",
                             "sail": "#fdf0cf", "sail_fold": "#ecd6a2", "honey": "#f6b93c", "flag": "#f5a623"}, main, back, wall, 6.4, 0, stairs=(2.0,), stem="wood")
    s.wale(0.2, "wood", 0.3, 0.05)
    s.wale(1.25, "wood", 0.3, 0.05)
    # a thick rim of honey
    path = s.loop(up=0.0)
    s.add("Hull", sweep(path, [(-0.30, -0.12), (-0.40, 0.05), (-0.30, 0.24), (0, 0.33), (0.30, 0.24), (0.40, 0.05), (0.30, -0.12)][::-1], lambda k, p: lin(light) if k in (2, 3, 4) else lin(honey), closed=True))
    rnd = random.Random(8)
    for k, z in enumerate((6.2, 5.55, 4.8, 4.1, 3.2, -4.0, -5.0)):     # drops running down
        for side in (1, -1):
            l = (1.0, 1.55, 1.0, 1.15, 0.6, 0.8, 1.1)[k] * (1 if side > 0 else 0.8)
            y = hull.top(z)
            pts, r = [], []
            for t in np.linspace(0, 1, 5):
                p, n = hull.skin(z, y + 0.1 - l * t, side)
                pts.append(p + n * 0.07)
                r.append((0.42, 0.30, 0.20, 0.22, 0.25)[int(round(t * 4))] * (1.0, 1.35, 1.25, 1.15, 1, 1, 1.1)[k])
            m = tube(pts, r, [lin(honey), lin(light), lin(honey), lin(light), lin(light)], 7, False)
            p, n = hull.skin(z, y - l * 0.5, side)
            c = A(pts[len(pts) // 2])
            m.v = m.v - np.outer((m.v - c) @ n, n) * 0.55
            s.add("Hull", m, ball((0.24, 0.24, 0.14), (0, 0, 0), light, 8, 5).move(pts[-1], math.atan2(n[0], n[2])))
    s.back_windows((-1.1, 1.1), 1.9, 0.6, 0.8)
    helm = s.wheel(-4.1, back, 0.5)
    z = 0.9
    s.big(1.7, 1.35, 3.8, z)
    s.mast(0, z, main, 12.0, 0.29, 0.13, knob=None)
    s.yard(9.0, z + 0.4, 6.0, 0.13)
    stripes = lambda p, u, q: "honey" if p % 2 == 0 else None  # noqa: E731
    s.sail("Sail0", z + 0.4, 8.95, 4.7, 5.2, 5.5, 1.1, stripes, panels=5)
    s.nest(0, z, 9.7, 0.86, 0.68, 0.0)
    s.flag("Flag0", (0, 11.95, z - 0.12), 1.9, 0.85)
    s.mast(0, -3.5, back, 8.6, 0.2, 0.11, knob=None)
    s.gaff("Sail1", -3.5, 6.6, 8.3, 2.9, 5.3, False, 0.4, ("sail", "honey", "sail"))
    s.bowsprit((0, 3.2, 6.0), (0, 4.3, 9.0), 0.19)
    s.jib("Sail2", (0, 8.4, 1.8), (0, 4.4, 8.7), (0, 3.9, 4.4), 0.32)
    s.rope((0, 11.6, z), (0, 4.4, 8.8))
    s.rope((0, 11.2, z), (0, 8.5, -3.5), 0.4)
    for q in (-1, 1):
        s.rope((q * 2.8, 9.05, z + 0.4), (0, 9.6, z))
        s.rope((q * 2.7, 4.8, z + 0.5), (q * 3.2, 2.9, -0.8))
        s.gun(q, 0, 1.6, main, 1.05)
        # a honey barrel hangs at the stern
        s.barrel((q * 3.45, 2.2, -6.4), 0.52, 1.25)
        s.rope((q * 3.45, 3.5, -6.4), (q * 2.6, 4.0, -6.5), r=0.05)
        s.window(-5.0, 2.0, 0.5, 0.7, (q,))
    for g in (2.7, 0.7, -1.3):
        s.port_gun(g, 0.75, 1.0)
    s.posts([(-3.0, back, wall + 0.02), (1.2, back, wall + 0.02)], 0.62, 0.7)
    s.snow()
    s.done([(1.1, 4.3, 0.4), (-1.1, 4.0, -0.5), (2.2, 2.9, 0.9), (-2.2, 0.0, -1.1), (1.2, -5.2, 0.4)], helm)


def crab():
    """14 m: half ship, half giant crab."""
    main, back, wall = 2.0, 3.3, -1.7
    red, dark, belly = "#e2402f", "#b0261f", "#eccb98"
    hull = Side(11.0, 5.0, [(-5.5, 3.75), (-1.6, 3.6), (0.4, 2.2), (5.5, 2.2)], planks=6, line=(1.6, 0.45), stern=0.84, bow=0.5)
    s = Rival("rival_crab", hull, {"hull": "#a96f42", "hull_low": "#83502f", "trim": "#d5392f", "trim_dark": "#a3261f", "deck": "#c4915c", "sail": "#fbf0dc", "sail_fold": "#e6d2b0", "red": "#dd3f35", "flag": "#e0382f", "wood": "#b87a48"})
    s.wide = 9.4
    s.shell(12, main, 0.5)
    s.rim()
    s.deck(main, wall, 0.6)
    s.deck(back, hull.back + 0.15, wall)
    s.bulkhead(wall, main, back, board=0.7)
    s.stairs(1.3, wall, wall + 1.3, main, back, 1.2)
    s.keep_free = [(wall, wall + 1.6, main)]
    s.round_the_stern(3.72, wall + 0.15, 0.55, "trim")
    s.wale(0.6, stern=True)
    s.corners()
    s.back_windows((-0.8, 0.8), 2.2)
    helm = s.wheel(-2.7, back, 0.46)
    # the crab itself, modelled three times smaller
    k = 3.0
    c = A((0, 2.0, 1.35)) / k                           # its middle (x, z of the ship, height)
    base = lambda p: np.stack([p[:, 0], -p[:, 1] - c[1], p[:, 2] - c[2]], 1)  # noqa: E731
    dome = ell((0, 0, 0), (1.20, 1.28, 0.58))
    upper = lambda p: K.cut(0.05, lambda q: dome(base(q)), lambda q: 0.02 - (q[:, 2] - c[2]))(p)  # noqa: E731
    under = lambda p: K.cut(0.05, ell((0, -c[1], c[2] - 0.02), (1.05, 1.13, 0.72)), lambda q: (q[:, 2] - c[2]) - 0.03)(p)  # noqa: E731
    box_ = ((-1.4, -c[1] - 1.5, c[2] - 0.9), (1.4, -c[1] + 1.5, c[2] + 0.8))

    shell_ = K.Heap().pieces(skin(upper, *box_, 0.085, 560, red), field=upper)
    lines = [[(0.52 * math.cos(a), 0.52 * math.sin(a)) for a in np.linspace(0, TAU, 19)]]      # gaps between the plates, from above
    lines += [[(q * math.cos(a), q * math.sin(a)) for q in (0.53, 0.70, 0.85, 0.97)] for a in np.linspace(0, TAU, 10)[:-1] + 0.16]
    for line in lines:
        pts = A([(1.2 * x, -c[1] - 1.28 * y, c[2] + 0.05 + 0.58 * math.sqrt(max(1 - x * x - y * y, 0))) for x, y in line])
        for _ in range(30):
            pts = pts - K.slope(upper, pts) * np.clip(upper(pts), -0.04, 0.04)[:, None]
        shell_.pieces(K.rope(pts, 0.014, "#93201c", len(pts), 3, (0.02, 0.01, 1)))
    shell_.pieces(skin(under, *box_, 0.10, 260, belly), field=under)
    for side in (-1, 1):   # its mouth
        pts = [A((side * x, -c[1] - 1.5, c[2] + z)) for x, z in ((0.0, -0.17), (0.10, -0.21), (0.20, -0.16), (0.32, -0.20), (0.45, -0.12), (0.56, -0.17))]
        pts = [onto_front(under, p) for p in pts]
        shell_.pieces(K.rope(pts, [0.02, 0.026, 0.026, 0.010], "#8d6240", 9, 4, (0, 0, 1)))
    for i in range(18):    # small points along the edge of the shell
        a = TAU * (i + 0.5) / 18
        x, y = math.sin(a), -math.cos(a)
        if y > 0.72:
            continue
        p = A((1.19 * x, -c[1] + 1.27 * y, c[2] + 0.04))
        shell_.pieces(K.rope([p - (0.05 * x, 0.05 * y, 0), p + (0.12 * x, 0.12 * y, -0.01)], [0.085, 0.02], dark, 2, 4, (0, 0, 1)))
    s.soft("Hull", K.Heap().set(shell_, size=k))
    # eyes
    for side in (-1, 1):
        o = A((side * 1.35, 4.05, 4.45))
        s.add("Hull", tube([o + A((0, -1.7, -0.6)), o + A((0, -0.9, -0.25)), o], [0.36, 0.30, 0.34], red, 8), ball((0.74, 0.80, 0.70), o + A((0, 0, -0.12)), red, 10, 6))
        yaw = side * 0.16
        s.add("Hull", ball((0.60, 0.66, 0.52), (0, 0, 0), "#ffffff", 10, 7).move(o + A((side * 0.03, 0, 0.16)), yaw), ball((0.34, 0.40, 0.16), (0, 0, 0.42), "#17151c", 9, 5).move(o + A((side * 0.03, -0.02, 0.16)), yaw),
              ball((0.11, 0.13, 0.06), (-0.12, 0.16, 0.56), "#ffffff", 6, 3).move(o + A((side * 0.03, -0.02, 0.16)), yaw))
    # claws with wooden pincers
    for side, letter in ((1, "L"), (-1, "R")):
        name = "Claw" + letter
        a = A((2.35, 0.95, 4.2))
        s.origin(name, a * A((side, 1, 1)))
        m = [tube([a, (3.1, 1.15, 5.0)], [0.36, 0.40], red, 8), tube([(3.02, 1.12, 4.9), (3.22, 1.18, 5.12)], 0.45, "#4d4a55", 8), tube([(3.15, 1.15, 5.05), (3.30, 1.0, 5.75)], [0.42, 0.5], red, 8)]
        m += [ball((1.0, 1.06, 1.08), (3.30, 0.95, 6.30), red, 10, 7, dark)]
        for up, wide, tip, bend in ((0.44, 0.60, 2.05, 0.55), (-0.44, 0.48, 1.60, -0.45)):
            pts = [A((3.25, 0.95 + up * 0.8, 6.8)), A((3.10, 0.95 + up * 1.9, 7.4)), A((2.90, 0.95 + up * 1.8, 8.05 if up > 0 else 7.9)), A((2.75, 0.95 + up * 0.55, 8.6 if up > 0 else 8.3))]
            m.append(tube(pts, [wide, wide * 0.82, wide * 0.52, 0.05], ["#a9683a", "#b97843", "#c98d53", "#d9a56c"], 8))
        m.append(torus((3.28, 0.95, 6.78), 0.90, 0.12, dark, (-0.1, 0, 1), 10, 4))
        for t in (0.6, 2.5, 3.9, 5.6):
            d = A((math.cos(t), math.sin(t), 0)) * 0.94
            m.append(ball(0.10, A((3.30, 0.95, 6.45)) + d * A((0.97, 1.0, 1)), "#a8adb8", 6, 4))
        for q in m:
            s.add(name, q.mirror() if side < 0 else q)
    # legs
        for i, (z, spread) in enumerate(((2.9, 0.5), (1.2, 0.0), (-0.5, -0.6))):
            name = "Leg%s%d" % (letter, i)
            a = A((3.0, 1.05, z))
            s.origin(name, a * A((side, 1, 1)))
            b, d, e = A((4.05, 1.75, z + spread * 0.7)), A((4.75, 0.75, z + spread * 1.2)), A((4.62, -1.25, z + spread * 1.5))
            m = [tube([a, a + (b - a) * 0.5, b], [0.22, 0.33, 0.24], red, 7), tube([b - (b - a) * 0.06, b + (d - b) * 0.10], 0.20, "#4d4a55", 6), tube([b + (d - b) * 0.08, b + (d - b) * 0.55, d], [0.22, 0.30, 0.20], red, 7),
                 tube([d, d + (e - d) * 0.35, e], [0.17, 0.23, 0.04], dark, 7)]
            for q in m:
                s.add(name, q.mirror() if side < 0 else q)
    # masts
    z = 0.6
    s.big(1.8, 1.35, 3.6, z)
    s.mast(0, z, 2.9, 11.4, 0.23, 0.10, False, None)
    s.yard(6.7 + 0.5, z + 0.34, 4.6, 0.11)
    s.yard(10.0, z + 0.34, 3.3, 0.09)
    stripe = lambda p, u, q: "red" if p % 2 == 0 else None  # noqa: E731
    s.sail("Sail0", z + 0.34, 7.15, 4.35, 4.0, 4.3, 0.8, stripe, panels=7, rows=5)
    s.sail("Sail0", z + 0.34, 9.95, 7.6, 2.8, 3.5, 0.55, stripe, panels=7, rows=4)
    s.flag("Flag0", (0, 11.35, z - 0.1), 1.7, 0.8)
    s.mast(0, -2.2, back, 8.2, 0.17, 0.09, knob=None)
    s.gaff("Sail1", -2.2, 6.3, 7.7, 2.5, 5.0, True, 0.35, ("red", "sail", "red"))
    s.rope((0, 11.0, z), (0, 8.1, -2.2), 0.4)
    for q in (-1, 1):
        s.window(-4.4, 2.35, 0.46, 0.66, (q,))
        s.window(-3.2, 2.35, 0.46, 0.66, (q,))
        s.lantern((q * 2.85, 3.6, -5.6), 1.05, (q * 2.0, 3.9, -5.3))
    s.roof = 3.6
    s.ground = s._tree(["Hull"])
    for q in (-1, 1):      # cannons on the shell
        y = s.floor({}, q * 2.0, 1.6)
        shell_gun(s, q, 0, (q * 1.45, y + 0.02, 1.7))
    ring = [(3.45 * math.sin(a), 1.75, 2.0 + 3.65 * math.cos(a)) for a in np.linspace(0.5, 2.4, 8)]
    s.rails.append((A(ring), 0.5))
    s.rails.append((A([(2.4 * math.sin(a), 2.66, 2.0 + 2.5 * math.cos(a)) for a in np.linspace(0.3, 2.3, 7)]), 0.5))
    s.snow(3)
    s.done([(1.0, 3.5, 0.35), (-1.1, 3.1, -0.45), (2.25, 2.7, 0.8), (-1.5, 0.35, -1.0), (0.85, -4.0, 0.4)], helm, length=14.0, wake=[3.2, 3.4, 2.0])


def onto_front(f, p):
    """Moves a point backwards (+Y in Blender) until it touches the skin."""
    p = A([p], float)
    for _ in range(200):
        p[:, 1] += np.clip(f(p), -0.02, 0.03) * 0.8
    return p[0] - A((0, 0.004, 0))


def shell_gun(s, side, number, at):
    """A cannon standing on the round shell (see Ship.gun)."""
    half = s.hull.half
    s.hull.half = lambda z, y: abs(at[0]) + 1.45     # as if the wall were there
    s.gun(side, number, at[2], at[1], 1.0, 0.15)
    s.hull.half = half


def octopus():
    """20 m: the ship of the great pink octopus, who sits in the middle of it."""
    main, back, wall = 2.45, 3.75, -5.2
    hull = Side(20.0, 7.4, [(-10, 4.0), (-5.0, 3.9), (-3.4, 2.95), (4.8, 2.95), (10, 3.9)], planks=6, line=(1.9, 0.6), stern=0.78, bow=0.66, keel=-1.8)
    s = begin("octopus", hull, {"hull": "#a9683c", "hull_low": "#85502f", "trim": "#dcaa45", "trim_dark": "#a4752a", "deck": "#c4915c", "sail": "#fbf0d8", "sail_fold": "#dfcba4", "emblem": "#e2834f", "flag": "#e2553f", "roof": "#6fa0a8"},
              main, back, wall, 9.0, stairs=(2.05,), gap=1.25)
    s.wale(0.45, "wood_dark", 0.24)
    s.back_windows((-0.95, 0.95), 2.55, 0.6, 0.85)
    helm = s.wheel(-6.5, back, 0.52)
    main_z, fore = -3.1, 5.6
    s.big(1.75, 1.35, 4.9, fore)
    s.mast(0, main_z, main, 15.0, 0.28, 0.12)
    s.mast(0, fore, main, 13.3, 0.24, 0.10)
    for y, z, long in ((10.6, main_z + 0.4, 6.0), (13.2, main_z + 0.4, 4.3), (8.9, fore + 0.33, 5.0), (11.5, fore + 0.33, 3.8)):
        s.yard(y, z, long, 0.11)
    s.sail("Sail0", main_z + 0.4, 10.5, 7.2, 5.2, 5.5, 0.85, emblem=2.4, panels=4, rows=5)
    s.sail("Sail0", main_z + 0.4, 13.15, 10.95, 3.7, 4.6, 0.6, panels=3, rows=4)
    s.sail("Sail1", fore + 0.33, 8.85, 6.0, 4.3, 4.6, 0.8, emblem=2.1, panels=4, rows=5)
    s.sail("Sail1", fore + 0.33, 11.45, 9.25, 3.2, 4.0, 0.55, panels=3, rows=4)
    s.nest(0, main_z, 13.4, 0.76, 0.62, 0.0)
    s.flag("Flag0", (0, 14.9, main_z - 0.12), 2.0, 0.9)
    s.mast(0, -6.2, back, 10.4, 0.19, 0.10)
    s.gaff("Sail3", -6.2, 7.6, 9.3, 3.1, 5.8, True, 0.4, ("sail", "#efc79a", "sail"))
    s.bowsprit((0, 3.5, 8.8), (0, 5.0, 12.6), 0.2)
    s.jib("Sail2", (0, 9.4, 6.6), (0, 5.0, 12.2), (0, 4.4, 8.2), 0.32)
    s.rope((0, 13.0, fore), (0, 5.1, 12.4))
    s.bunting((0, 13.0, fore), (0, 14.4, main_z), 0.9, 6, 0.6)
    curl(s, (0, 2.75, 10.3), 0.66)
    for q in (-1, 1):
        for g in (-7.7,):
            s.window(g, 2.75, 0.55, 0.78, (q,))
            p, n = hull.skin(g, 3.72, q)
            s.add("Hull", box((1.15, 0.12, 0.42), (0, 0, 0.14), s.color("roof")).move(p, math.atan2(n[0], n[2]), pitch=0.45))
        s.lantern((q * 2.9, 5.2, -10.0), 1.05, (q * 2.4, 4.3, -9.7))
        s.gun(q, 0, 4.0, main, 1.05)
        for k in range(2):
            pts = []
            for t in np.linspace(0, 1, 5):
                zz = 5.0 + 1.5 * (k + t)
                p, n = hull.skin(zz, hull.top(zz) - 0.12 - 0.45 * math.sin(math.pi * t), q)
                pts.append(p + n * 0.06)
            s.add("Hull", tube(pts, 0.05, s.color("trim"), 4, False))
    for g in (3.3, -2.6):
        s.port_gun(g, 1.3, 1.0)
    # the captain
    import sea_creatures as C
    size = 2.55
    o = A((0.35, main - 0.35, 0.9))
    head, _ = C.octopus_head(0.61)
    s.origin("Head", o)
    s.soft("Head", K.Heap().set(head, tuple(o), 0, size))
    for i, (side, front) in enumerate(((1, True), (-1, True), (1, False), (-1, False))):
        zz = o[2] + (1.0 if front else -0.9)
        a = A((side * 0.75, main + 0.55, zz))
        ways = []
        far = zz + (1.4 if front else -0.9)
        w = hull.half(far, 3.1)
        ways = [a, (side * (w * 0.62), main + 1.05, zz + (0.5 if front else -0.3)), (side * (w - 0.05), 4.0, far), (side * (w + 0.70), 2.7, far + (0.35 if front else -0.1)), (side * (hull.half(far, 1.4) + 0.42), 1.5, far + (0.9 if front else -0.35)),
                (side * (hull.half(far, 0.7) + 0.60), 0.85, far + (1.9 if front else -1.2)), (side * (hull.half(far + 2.6 * (1 if front else -0.7), 1.4) + 0.75), 1.55, far + (2.6 if front else -1.9))]
        name = "Arm%d" % i
        s.origin(name, a)
        pts = K.curve(ways, 13)
        r = np.interp(np.linspace(0, 1, 13), np.linspace(0, 1, 7), [0.85, 0.72, 0.60, 0.48, 0.36, 0.25, 0.07])
        arm = K.Heap().pieces(K.rope(flip(pts), r, C.PINK, 13, 7, (0, 1, 0.01)))
        d = np.gradient(pts, axis=0)
        for j in range(6, 12):
            t = unit(d[j])
            u = A((side * 0.3, 0.2, 1.0 if front else -1.0))
            u = unit(u - t * np.dot(u, t))
            v = np.cross(t, u)
            for e in ((-1) ** j * 0.25,):
                p = pts[j] + (u * 0.90 + v * e) * r[j]
                arm.pieces(K.ball(flip(p), (r[j] * 0.36,) * 3, C.PINK_LIGHT, None, 5, 3))
        s.soft(name, arm)
    s.spars = s.spars[:5]
    s.snow(0)
    s.done([(1.2, 7.4, 0.4), (-1.3, 7.0, -0.4), (2.0, 4.9, 0.9), (-2.0, 4.6, -0.9), (1.3, -7.6, 0.4)], helm)


SHIPS = {f.__name__: f for f in (gull, walrus, crab, fox, bear, octopus)}

if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for one in names or SHIPS:
        SHIPS[one]()
