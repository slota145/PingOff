"""Three more rival ships (docs/references/sea_new_rivals.jpg, upper row) with their sailors and flags: assets/models/sea/rival_{ghost,cake,turtle}.glb (entries in rivals.json),
crew_{ghost,mouse,frog}.glb and trophy_{ghost,cake,turtle}.glb. Axes and parts: sea_hull.py, sea_rivals.py, sea_crew.py.
Nodes that move: Sail*, Flag*, Gun*; ghost: GhostA, GhostB (float up and down); cake: FlameA..C (origin at the wick); turtle: Head, FlipperFL, FlipperFR, FlipperBL, FlipperBR (origin in the
neck and the shoulders). Nobody has a Wheel: on the turtle and the cake `helm` is only the place of the captain.
Usage: tools/blender/build.sh "sea_rivals_2.py [ghost cake turtle crew_ghost crew_mouse crew_frog trophy_ghost trophy_cake trophy_turtle]" """
import json
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kart_soft as K  # noqa: E402
import sea_crew as C  # noqa: E402
from sea_creatures import grin, pull  # noqa: E402
from sea_hull import FOLDER, TAU, WALL, A, Hull, Mesh, ball, block, box, lathe, lin, mix, rot, slab, smooth, torus, tube, unit  # noqa: E402
from sea_rivals import BOOK, SIDE, Rival, Side, begin, curl, flip  # noqa: E402

CREAM, PINK, PINK_DARK, SPONGE = "#ffefc8", "#ff8fb4", "#e4618f", "#f3bd68"
MIX = ("#ff6f91", "#5fc3e4", "#7ed06a", "#ffd24a", "#b58be8", "#ff9a4a")


class Foe(Rival):
    def done(self, crew, helm, **more):
        """Like Rival.done(), but other ships in the book keep their places."""
        self.finish({"helm": helm, "crew": [[x, 0.0, z, yaw] for x, z, yaw in crew]}, BOOK, self.name)
        book = os.path.join(FOLDER, BOOK)
        data = json.load(open(book))
        data[self.name]["beam"] = round(self.wide, 2)
        data[self.name].update(more)
        with open(book, "w") as f:
            f.write("{\n" + ",\n".join("%s: %s" % (json.dumps(k), json.dumps(v, separators=(",", ":"))) for k, v in data.items()) + "\n}\n")

    def _corners(self, heaps, strength=0.5, far=1.1):
        super()._corners({k: h for k, h in heaps.items() if not k.startswith(("Ghost", "Flame"))}, strength, far)
        for kind, m in self.nodes["Hull"]:
            if getattr(m, "plain", False):
                heaps["Hull"].faces(flip(m.v), m.f, m.c, kind)

    def heaps(self):
        """What is marked as plain (the smooth floor of icing) gets no soft shadows, they would lie on it as long streaks: it comes back in _corners()."""
        all_ = self.nodes["Hull"]
        self.nodes["Hull"] = [q for q in all_ if not getattr(q[1], "plain", False)]
        out = super().heaps()
        self.nodes["Hull"] = all_
        return out


# --- candy ---

def candy(s, path, r, colors, around=10, twist=0.5, bands=2, name="Hull", caps=True):
    """A stick with stripes running round it. twist: columns per step, bands: how often the colours come round."""
    p = A(path, float)
    way = np.gradient(p, axis=0)
    d = unit(way[0])
    side = np.cross(d, (0, 1, 0) if abs(d[1]) < 0.9 else (0, 0, 1))
    wide = around // (bands * len(colors))
    rr = r if hasattr(r, "__len__") else [r] * len(p)
    v, f, c = [], [], []
    for i, q in enumerate(p):
        d = unit(way[i])
        side = unit(side - d * np.dot(side, d))
        up = np.cross(side, d)
        for k in range(around):
            a = TAU * (k + twist * i) / around
            v.append(q + rr[i] * (side * math.cos(a) + up * math.sin(a)))
    for i in range(len(p) - 1):
        for k in range(around):
            j = (k + 1) % around
            f.append((i * around + k, i * around + j, (i + 1) * around + j, (i + 1) * around + k))
            c.append(lin(colors[(k // wide) % len(colors)]))
    if caps:
        f += [tuple(range(around))[::-1], tuple((len(p) - 1) * around + k for k in range(around))]
        c += [lin(colors[-1])] * 2
    if len(f) == len(v):
        v.append(p[0])
    s.add(name, Mesh(v, f, c, solid=True))


def straight(a, b, n):
    return [A(a, float) + (A(b, float) - A(a, float)) * t for t in np.linspace(0, 1, n)]


def beads(s, path, size, colors, slant=0.6, around=7, rings=4):
    """A twisted rope of cream: fat slanted drops along a closed or open way. size: (half long, half high, half deep)."""
    for i, (a, b) in enumerate(zip(path, path[1:])):
        d = A(b) - A(a)
        s.add("Hull", ball((size[2], size[1], size[0]), (0, 0, 0), colors[i % len(colors)], around, rings).move((A(a) + b) / 2, math.atan2(d[0], d[2]), pitch=slant))


def flame(s, name, at, size=1.0):
    """A soft drop of fire on a wick."""
    at = A(at, float)
    s.add("Hull", tube([at - A((0, 0.05, 0)), at + A((0, 0.30 * size, 0))], 0.05 * size, "#5a3a2c", 5))
    o = at + A((0, 0.22 * size, 0))
    s.origin(name, o)
    rows = [(0.0, 0.0), (0.17, 0.10), (0.29, 0.32), (0.30, 0.52), (0.21, 0.82), (0.10, 1.12), (0.0, 1.45)]
    tones = ["#ff9a2e", "#ffc04a", "#fff0a8", "#ffe88a", "#ffc63e", "#ff9d2c", "#ff7a1e"]
    m = lathe(rows, (0, 0, 0), tones, around=9, closed=False)
    m.v[:, 0] += 0.10 * np.sin(m.v[:, 1] * 3.2) * (m.v[:, 1] > 0.5) * (m.v[:, 1] - 0.5)
    s.add(name, m.move(o, size=size * 1.25), kind="glow")


def waffle(s, name, f, corners, gap, cell="#efab55", light="#ffd88e", dark="#c47c34", rim="#eeb05c", grid=(8, 6), wide=0.075, seed=1):
    """A thin waffle: f(x, y) -> a point of the ship for (x, y) in the convex outline `corners` (in metres on the cloth). Its first two corners are the upper edge."""
    p = A(corners, float)
    nu, nv = grid
    tri = len(p) == 3

    def at(u, v):
        if tri:
            return p[0] * (1 - v) + (p[1] * (1 - u) + p[2] * u) * v
        return (p[0] * (1 - u) + p[1] * u) * (1 - v) + (p[3] * (1 - u) + p[2] * u) * v

    def out(q):
        e = 0.05
        return unit(np.cross(A(f(q[0] + e, q[1])) - f(q[0] - e, q[1]), A(f(q[0], q[1] + e)) - f(q[0], q[1] - e)))
    pts = [at(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]
    v = [A(f(*q)) for q in pts]
    faces = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    s.add(name, Mesh(v, faces, cell, n=[out(q) for q in pts]), kind="both")
    low, high = p.min(0), p.max(0)
    for way, turn_ in ((A((0.707, 0.707)), 1), (A((0.707, -0.707)), -1)):
        across = A((way[1], -way[0])) * turn_
        k0, k1 = sorted((min(p @ across), max(p @ across)))
        for k in np.arange(k0 + gap * 0.5, k1, gap):
            a = across * k + way * (((low + high) / 2) @ way)
            t0, t1 = -99.0, 99.0
            for i in range(len(p)):     # cut by the outline
                e = p[(i + 1) % len(p)] - p[i]
                n = A((-e[1], e[0]))
                n = n if (p.mean(0) - p[i]) @ n > 0 else -n
                x, y = (a - p[i]) @ n, way @ n
                if abs(y) > 1e-9:
                    t0, t1 = (max(t0, -x / y), t1) if y > 0 else (t0, min(t1, -x / y))
            if t1 - t0 < 0.15:
                continue
            m = max(int((t1 - t0) / 0.85), 1) + 1
            for color, off, lift in ((dark, -0.055, 0.05), (light, 0.0, 0.08)):
                vv, nn = [], []
                for t in np.linspace(t0, t1, m):
                    for side in (-1, 1):
                        q = a + way * t + A((across[0], across[1])) * side * wide / 2 + A((0, 1)) * off
                        nn.append(out(a + way * t))
                        vv.append(A(f(*q)) + nn[-1] * lift)
                s._twice(name, vv, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(m - 1)], nn, color, lift)
    rnd, ring = random.Random(seed), []
    for i in range(len(p)):
        a, b = p[i], p[(i + 1) % len(p)]
        n = max(int(np.linalg.norm(b - a) / 0.42), 2)
        for k in range(n):
            q = a + (b - a) * k / n
            ring.append(A(f(*(q + (q - p.mean(0)) * 0.018 * rnd.uniform(-1, 1)))))
    s.add(name, tube(ring + ring[:2], 0.095, [lin(rim) * rnd.uniform(0.92, 1.06) for _ in range(len(ring) + 2)], 5, False))


# --- rags ---

def rags(s, name, f, cols, rows, color, ends, holes=(), seed=1, torn=0.22, start=0.62, scallop=0.03, sides=0.05, ties=3):
    """Torn cloth: f(u, v) -> point of the ship, u -1..1, v 0 (at the spar) .. 1. ends: (upper, lower colour). holes: cells (column, row) of two by two with a star-shaped hole."""
    rnd = random.Random(seed)
    long = [1 + (torn * 0.45 * rnd.random() if i % 2 else -torn * (0.35 + 0.65 * rnd.random())) for i in range(cols + 1)]
    edge = [1 - sides * rnd.random() * (j % 2) for j in range(rows + 1)]
    us, vs = np.linspace(-1, 1, cols + 1), np.linspace(0, 1, rows + 1)

    def at(x, y):
        """x, y in cells."""
        u, v = np.interp(x, range(cols + 1), us), np.interp(y, range(rows + 1), vs)
        u *= np.interp(y, range(rows + 1), edge) if abs(u) > 0.99 else 1
        v = v + (np.interp(x, range(cols + 1), long) - 1) * max(v - start, 0) / (1 - start)
        v += scallop * math.sin(math.pi * (u + 1) / 2 * ties) ** 2 * (1 - v)
        return A(f(u, v)), u, v

    def tone(u, v, x):
        c = mix(ends[0], ends[1], smooth(0.05, 0.95, v)) * (1 - 0.10 * (x % 2 > 0.5)) * (0.94 + 0.10 * math.sin(u * 7))
        return c if color is None else c * lin(color)
    points, c, faces, known = [], [], [], {}

    def point(x, y):
        key = (round(x, 3), round(y, 3))
        if key not in known:
            p, u, v = at(x, y)
            known[key] = len(points)
            points.append(p)
            c.append(tone(u, v, x))
        return known[key]
    taken = {(a + i, b + j) for a, b in holes for i in (0, 1) for j in (0, 1)}
    for j in range(rows):
        for i in range(cols):
            if (i, j) not in taken:
                faces.append((point(i, j), point(i + 1, j), point(i + 1, j + 1), point(i, j + 1)))
    for a, b in holes:
        ring = [(0, 0), (1, 0), (2, 0), (2, 1), (2, 2), (1, 2), (0, 2), (0, 1)]
        star = [(0.62, 0.66), (1.05, 0.18), (1.32, 0.66), (1.62, 0.95), (1.30, 1.26), (0.95, 1.86), (0.70, 1.28), (0.35, 1.02)]
        for k in range(8):
            q = (k + 1) % 8
            faces.append((point(a + ring[k][0], b + ring[k][1]), point(a + ring[q][0], b + ring[q][1]), point(a + star[q][0], b + star[q][1]), point(a + star[k][0], b + star[k][1])))
    s.add(name, Mesh(points, faces, c), kind="both")


def square(s, z, top, bottom, wide_top, wide_bottom, deep):
    """f for rags(): a square sail under its yard."""
    soft = s.cloth(top, bottom, wide_top, wide_bottom, deep)
    return lambda u, v: A((0, top, z)) + soft(u, min(v, 1.0)) - A((0, (top - bottom) * max(v - 1, 0), 0))


def spar(s, a, b, r):
    a, b = s.up(a), s.up(b)
    s.add("Hull", tube([a, (a + b) / 2, b], [r * 0.75, r, r * 0.7], s.color("mast"), 6))
    s.spars.append((a + A((0, r * 0.7, 0)), b + A((0, r * 0.6, 0)), r))


def spook(q=1.0, tail=True, seed=0):
    """A ghost in one piece, 1.5 high round its middle, front -Y."""
    parts = [K.ell((0, 0, 0.28), (0.44, 0.38, 0.46)), K.cone((0, 0.0, 0.15), (0, 0.06, -0.38), 0.40, 0.42)]
    parts += [K.cone((0.02, 0.06, -0.40), (-0.34, 0.20, -0.80), 0.34, 0.06)] if tail else []
    f = K.melt(0.14, *parts)
    f = K.cut(0.05, f, lambda p: -0.60 + 0.055 * np.sin(4 * np.arctan2(p[:, 0], -p[:, 1]) + 0.9) - p[:, 2] - (0.5 * np.clip(-p[:, 0] - 0.0, 0, 1) if tail else 0))
    arms = [K.cone((s * 0.36, -0.04, 0.02), (s * 0.66, -0.14, 0.10), 0.12, 0.085) for s in (-1, 1)]
    g = K.melt(0.07, f, *arms)
    one = K.Heap().pieces(C.body(g, (-0.9, -0.6, -1.0), (0.9, 0.6, 0.9), 0.065, 420, "#ffffff", [], q), field=g, soft=[])
    one.paint(lambda v, n, c: c * (A((1.0, 1.0, 1.0)) + (A((0.66, 0.93, 0.95)) - 1) * smooth(0.10, -0.75, v[:, 2])[:, None]))
    C.eyes(f, 0.145, 0.34, 0.062, one, tall=1.45)
    one.set(K.dots(f, [(s * 0.245, -0.34, 0.215, 0.052) for s in (-1, 1)], "#ffbccb", 0.006, 10))
    grin(f, one, 0, 0.23, 0.105, 0.125, 0.25, 0.045, "#3a2c44")
    return one


# --- the ships ---

def ghost():
    """18 m: a pale old galleon with torn sails, warm lanterns and two ghosts of its own."""
    main, back, wall = 2.2, 3.45, -3.9
    hull = Side(18.0, 6.5, [(-9, 4.15), (-3.7, 3.85), (-2.3, 2.75), (4.2, 2.75), (9.0, 3.9)], planks=7, line=(1.7, 0.65), stern=0.78, bow=0.62)
    colors = {"hull": "#a3d8d3", "hull_low": "#74b4b6", "seam": "#4f8a90", "trim": "#dcfbfa", "trim_dark": "#a5dde0", "deck": "#c3e6d0", "deck_seam": "#78b0a2", "inside": "#a6d8cc", "wood": "#bfe9e4", "wood_dark": "#74aeaa",
              "mast": "#86bab8", "iron": "#6f929c", "iron_dark": "#4f6f7b", "rope": "#b8966a", "flag": "#b4ece6", "gold": "#dcfbfa"}
    Ship_, begin.__globals__["Rival"] = begin.__globals__["Rival"], Foe
    s = begin("ghost", hull, colors, main, back, wall, 8.2, 0.6, stairs=(1.75, -1.75), many=12, steps_long=1.8)
    begin.__globals__["Rival"] = Ship_
    s.wale(0.45, "trim", 0.16)
    s.wale(2.35, "trim", 0.16, z1=-3.5, rise=0)
    s.back_windows((-1.25, 0, 1.25), 2.55, 0.6, 0.86)
    for q in (-1, 1):
        for g in (-7.5, -6.1):
            s.window(g, 2.62, 0.62, 0.86, (q,))
        p, n = hull.skin(-6.8, 2.42, q)
        s.add("Hull", block((2.9, 0.2, 0.42), (0, 0, 0.02), s.color("trim"), 0.06).move(p, math.atan2(n[0], n[2])))
    helm = [0.0, back, -6.4, 0.0]
    # a low rail round the bow
    side = [hull.rim(t, 1, WALL / 2, 0.12) for t in (0.76, 0.84, 0.91, 0.96, 0.995)]
    s.posts(side + [p * A((-1, 1, 1)) for p in side[-2::-1]], 0.5, 0.75, wide=0.22)
    # rigging
    fore, mid, aft = 4.6, -0.3, -5.3
    s.big(1.55, 1.30, 3.9, fore)
    s.mast(0, fore, main, 10.9, 0.25, 0.14)
    s.mast(0, mid, main, 13.4, 0.29, 0.14)
    s.mast(0, aft, back, 9.9, 0.21, 0.12)
    mint, green, lilac, white = "#effff0", "#b9ead0", "#cdd3f6", "#e2fbf7"
    for name, z, top, low, w0, w1, deep, ends, holes, seed in (
            ("Sail1", fore + 0.33, 6.9, 4.35, 3.9, 4.3, 0.75, (mint, green), ((2, 1), (8, 2)), 3), ("Sail1", fore + 0.33, 9.3, 7.35, 2.7, 3.3, 0.5, (mint, green), ((7, 1),), 4),
            ("Sail0", mid + 0.36, 8.0, 4.7, 4.7, 5.1, 0.9, (white, lilac), ((1, 1), (9, 2)), 5), ("Sail0", mid + 0.36, 11.0, 8.7, 3.2, 3.9, 0.6, (mint, green), ((8, 1),), 6)):
        s.yard(top + 0.06, z, w0 + 0.7, 0.11)
        if name not in s.origins:
            s.origin(name, (0, top if name == "Sail1" else top, z))
        rags(s, name, square(s, z, top, low, w0, w1, deep), 12, 5, None, ends, holes, seed)
    a, b = A((0, 9.0, fore + 0.4)), A((0, 4.55, 10.7))
    s.rope(a + (a - b) * 0.08, b, r=0.045)
    s.origin("Sail2", a, SIDE)
    drop = lambda u: 2.9 * math.sin(math.pi * min((u + 1) / 2 * 0.80 + 0.03, 1)) ** 0.8 * (0.45 + 0.55 * (1 - abs(u)))  # noqa: E731
    rags(s, "Sail2", lambda u, v: a + (b - a) * (0.16 + 0.76 * (u + 1) / 2) + A((0.35 * math.sin(math.pi * min(v, 1)) * (1 - u * u), -drop(u) * v, -0.5 * v * (1 - u * u))), 10, 4, None, (mint, green), ((2, 1), (6, 1)), 7, 0.35, 0.45, 0.0)
    # the sail behind
    p, q = A((0.0, 6.2, aft - 0.1)), A((0.0, 9.1, aft - 3.9))
    spar(s, p + (p - q) * 0.08, q + (q - p) * 0.05, 0.10)
    s.origin("Sail3", p, SIDE)
    rags(s, "Sail3", lambda u, v: p + (q - p) * (0.05 + 0.9 * (u + 1) / 2) + A((0.4 * math.sin(math.pi * min(v, 1)) * (1 - 0.5 * u * u), -(1.5 + 1.1 * (u + 1) / 2) * v, 0.55 * v)), 8, 4, None, (mint, green), ((4, 1),), 8, 0.35, 0.5)
    s.nest(0, mid, 11.9, 0.80, 0.68, 0.0)
    s.flag("Flag0", (0, 13.3, mid - 0.1), 2.3, 0.95)
    s.bowsprit((0, 3.45, 7.9), (0, 4.5, 11.4), 0.21, "mast")
    s.lantern((0, 4.18, 11.15), 1.25)
    curl(s, (0, 2.75, 9.25), 0.62)
    s.rope((0, 10.6, fore), (0, 12.2, mid), 0.45, 0.04)
    way = s.rope((0, 12.2, mid), (0, 9.6, aft), 0.35, 0.04)
    s.lantern(way[4], 1.35)
    for q in (-1, 1):
        s.ratlines((q * (hull.half(3.6, 2.8) + 0.05), 2.75, 3.6), (q * 0.2, 9.2, fore - 0.1), 1.5, 9)
        s.ratlines((q * (hull.half(-1.5, 2.8) + 0.05), 2.95, -1.5), (q * 0.2, 11.2, mid - 0.1), 1.5, 11)
        for z in (3.6, -1.5):
            s.add("Hull", box((0.34, 0.14, 1.7), (q * (hull.half(z, 2.5) + 0.12), 2.62, z), s.color("mast")))
        s.rope((q * 2.2, 8.06, mid + 0.36), (0, 9.5, mid))
        s.rope((q * 1.8, 6.96, fore + 0.33), (0, 8.2, fore))
        s.add("Hull", tube([(q * 2.45, 4.1, -8.75), (q * 2.5, 5.35, -8.85)], 0.08, s.color("mast"), 6))
        s.lantern((q * 2.5, 6.35, -8.85), 1.25)
        s.gun(q, 0, 1.55, main)
        anchor(s, q, 5.7, 1.95)
        # light shines through the cracks
        for pts in (((4.55, 2.2), (4.35, 1.85), (4.55, 1.6), (4.25, 1.2), (4.45, 0.9), (4.2, 0.55)), ((-3.1, 2.0), (-3.3, 1.7), (-3.05, 1.45), (-3.3, 1.1)), ((7.1, 2.75), (6.95, 2.4), (7.15, 2.15))):
            v = []
            for i, (z, y) in enumerate(pts):
                e, n = hull.skin(z, y, q)
                w = 0.075 * math.sin(math.pi * (i + 0.35) / (len(pts) - 0.3))
                v += [e + n * 0.075 + A((0, 0, w)), e + n * 0.075 - A((0, 0, w))]
            m = Mesh(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(pts) - 1)], "#a8fff2")
            if np.dot(np.cross(m.v[1] - m.v[0], m.v[3] - m.v[0]), (q, 0, 0)) < 0:
                m.f = [k[::-1] for k in m.f]
            s.add("Glow", m, kind="glow")
    for g in (3.1, 1.2, -0.7, -2.6):
        s.port_gun(g, 1.3, 1.0)
    # its own ghosts
    for name, at, size, yaw in (("GhostA", s.up((0.0, 6.6, mid + 2.6)) + A((0.5, 0, 0)), 1.75, 0.12), ("GhostB", A((1.9, back + 2.9, -8.0)), 1.35, 0.25)):
        s.origin(name, at)
        s.soft(name, K.Heap().set(spook(), tuple(at), yaw, size))
    s.snow()
    s.done([(1.0, 6.3, 0.45), (-1.2, 5.9, -0.5), (1.7, 3.2, 0.9), (-1.7, -0.5, -1.1), (0.9, -6.9, 0.4)], helm)


def anchor(s, side, z, y):
    """Hangs on the side; y = its middle."""
    p, n = s.hull.skin(z, y, side)
    c, yaw = lin(s.color("iron")), math.atan2(n[0], n[2])
    hook = [(0.62 * math.sin(a), -0.28 - 0.5 * math.cos(a), 0.14) for a in np.linspace(-1.25, 1.25, 7)]
    m = [tube([(0, 0.62, 0.14), (0, -0.78, 0.14)], [0.08, 0.11], c, 6), tube(hook, [0.05, 0.09, 0.11, 0.12, 0.11, 0.09, 0.05], c, 5), torus((0, 0.76, 0.14), 0.15, 0.05, c, (0, 0, 1), 8, 4), tube([(-0.36, 0.42, 0.14), (0.36, 0.42, 0.14)], 0.075, c, 6)]
    for q in (-1, 1):
        m.append(slab([(-0.19, 0.0), (0.19, 0.0), (0.0, 0.34)], 0.12, c * 0.9).move((q * 0.60, -0.50, 0.14), roll=-q * 0.45))
    for one in m:
        s.add("Hull", one.move(p, yaw, pitch=-0.10))


class Oval(Hull):
    """A cake: straight walls on an ellipse."""

    def __init__(self, a, b, top, keel=-1.3):
        super().__init__(2 * a, 2 * b, [(-a, top), (a, top)], keel)
        self.a, self.b, self.high = a, b, top

    def half(self, z, y):
        return self.b * math.sqrt(max(1 - (z / self.a) ** 2, 0.0)) * (1 - 0.06 * max(0.2 - y, 0))

    def on(self, angle, r=1.0, y=0.0):
        """angle 0 = the bow, towards port."""
        return A((self.b * r * math.sin(angle), y, self.a * r * math.cos(angle)))

    def ring(self, r, y, n, a0=0.0, a1=TAU):
        """Points at equal distances."""
        t = np.linspace(a0, a1, 400)
        p = A([self.on(q, r, y) for q in t])
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        return [self.on(np.interp(q, d, t), r, y) for q in np.linspace(0, d[-1], n)]


def cake():
    """14 m: a birthday cake with candles for masts and sails of waffle."""
    top = 3.1
    hull = Oval(7.0, 5.0, top)
    s = Foe("rival_cake", hull, {"trim": PINK, "trim_dark": PINK_DARK, "iron": "#8a5236", "iron_dark": "#5f3522", "bore": "#2c1712", "wood": "#a8643c", "wood_dark": "#7b4527", "mast": "#b5653a", "rope": "#d9a86a", "gold": "#ffd24a",
                                 "flag": PINK, "hull": SPONGE, "hull_low": "#dc9c4c"})
    rnd = random.Random(6)
    s.decks.append((top, -7.0, 7.0))
    # sponge in two layers
    n, v, c = 44, [], []
    rows = [(-1.3, 0.90, "#c98a42"), (0.0, 0.965, "#dc9c4c"), (0.55, 0.985, SPONGE), (1.2, 0.985, SPONGE), (1.52, 0.955, "#cf8c3e"), (1.85, 0.98, SPONGE), (2.5, 0.985, "#f8ca7c"), (2.95, 0.97, "#f8ca7c")]
    for y, r, tone in rows:
        for k in range(n):
            v.append(hull.on(TAU * k / n, r, y))
            c.append(lin(tone) * rnd.uniform(0.93, 1.05))
    s.add("Hull", Mesh(v, [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in range(len(rows) - 1) for k in range(n)], c, solid=True))
    for k in range(46):     # its pores
        a, y = TAU * (k + rnd.random() * 0.8) / 46, rnd.choice((rnd.uniform(0.75, 1.15), rnd.uniform(1.85, 2.1)))
        w, h = rnd.uniform(0.05, 0.10), rnd.uniform(0.04, 0.08)
        p = hull.on(a, 0.992, y)
        yaw = math.atan2(p[0] / 25, p[2] / 49)
        s.add("Hull", Mesh([(w * math.cos(t), h * math.sin(t), 0.02) for t in np.linspace(0, TAU, 6)[:-1]], [(0, 1, 2, 3, 4)], "#d08f45").move(p, yaw))
    # icing: the floor, its round edge and what runs down
    n = 112
    rnd_ = [rnd.uniform(0.75, 1.1) for _ in range(16)]
    lobes = 16
    drop = lambda k: 0.78 * (0.5 - 0.5 * math.cos(TAU * k * lobes / n)) ** 0.9 * rnd_[int(k * lobes / n) % lobes] + 0.42  # noqa: E731
    v, c, f = [(0, top, 0)], ["#fff0cc"], []
    prof = [(0.60, 0.0, 0, 1.0), (0.94, 0.0, 0, 1.0), (0.985, -0.07, 0, 1.04), (1.012, -0.24, 0, 1.0), (1.022, -0.12, 0.55, 0.97), (1.020, 0.02, 0.92, 0.95), (0.995, 0.05, 1.0, 0.72)]
    for r, y, d, light in prof:
        for k in range(n):
            v.append(hull.on(TAU * k / n, r, top + y - drop(k) * d))
            c.append(np.clip(lin(CREAM) * light, 0, 1))
    f = [(0, 1 + k, 1 + (k + 1) % n) for k in range(0, n)]
    for j in range(len(prof) - 1):
        f += [(1 + j * n + k, 1 + (j + 1) * n + k, 1 + (j + 1) * n + (k + 1) % n, 1 + j * n + (k + 1) % n) for k in range(n)]
    m = Mesh(v, f, c)
    m.plain = True
    s.add("Hull", m)
    # the pink wave and the rope of cream at the water
    m = 108
    path = [hull.on(TAU * k / m, 0.985, 1.50 + 0.19 * math.sin(TAU * k * 16 / m)) for k in range(m + 1)]
    s.add("Hull", tube(path, 0.17, PINK, 6, False))
    beads(s, hull.ring(1.0, 0.12, 45), (0.66, 0.33, 0.38), (PINK, CREAM), 0.72)
    # the cabin: a cupcake
    o, high, big = A((0.0, top, -4.35)), 2.25, 1.75
    s.add("Hull", lathe([(big, 0), (big + 0.05, 0.5), (big + 0.05, 1.6), (big - 0.05, high + 0.2)], o, ["#e0a252", SPONGE, "#f8ca7c", "#f3bd68"], around=20, closed=False))
    beads(s, [o + A(((big + 0.10) * math.sin(a), 0.17, (big + 0.10) * math.cos(a))) for a in np.linspace(0.34, TAU - 0.34, 17)], (0.40, 0.20, 0.20), (PINK, CREAM, "#7fd0ea", CREAM, "#ffd24a", CREAM), 0.5)
    lobes = 16
    for i in range(lobes):      # the awning
        v, f = [], []
        for j, (r, y, d) in enumerate(((big - 0.05, high + 0.30, 0), (big + 0.30, high + 0.14, 0), (big + 0.44, high - 0.16, 0.3), (big + 0.42, high - 0.24, 1.0), (big + 0.10, high - 0.20, 1.0))):
            for k in range(4):
                a = TAU * (i + k / 3) / lobes
                bulge = math.sin(math.pi * k / 3)
                v.append(o + A(((r + 0.07 * bulge) * math.sin(a), y - 0.24 * d * bulge, (r + 0.07 * bulge) * math.cos(a))))
        f = [(j * 4 + k, (j + 1) * 4 + k, (j + 1) * 4 + k + 1, j * 4 + k + 1) for j in range(4) for k in range(3)]
        s.add("Hull", Mesh(v, f, PINK if i % 2 else CREAM))
    # frosting wound up like a snail
    around, turns = 18, 4
    v, c, count = [], [], turns * 3 * around
    for i in range(count + around):
        t = i / around      # rows; three of them to a turn
        u = min(t / (turns * 3), 1.15)
        r = (big + 0.10) * (1 - u) ** 0.62 if u < 1 else 0.0
        ridge = (0.0, 1.0, 0.75)[int(t) % 3]
        ridge = ridge + ((1.0, 0.75, 0.0)[int(t) % 3] - ridge) * (t % 1)
        r = max(r * (0.90 + 0.10 * ridge) + 0.10 * ridge * (u < 0.95), 0.02)
        a = TAU * i / around
        v.append(o + A((r * math.sin(a), high + 0.22 + 1.62 * u + 0.05 * ridge, r * math.cos(a))))
        c.append(mix("#f2d3a0", "#fff6e2", 0.15 + 0.9 * ridge))
    s.add("Hull", Mesh(v, [(i, i + 1, i + around + 1, i + around) for i in range(count - 1)], c, solid=True))
    for k in range(12):
        a = TAU * (k + 0.5) / 12
        s.add("Hull", ball(0.15, o + A(((big + 0.18) * math.sin(a), high + 0.38, (big + 0.18) * math.cos(a))), ("#d8384e", "#5faa4a", "#8f4fb0", "#ff9a4a")[k % 4], 7, 5))
    for k in range(22):     # sprinkles on it
        a, t = rnd.uniform(0, TAU), rnd.uniform(0.12, 0.62)
        r = (big + 0.10) * (1 - t) ** 0.62 * 0.99 + 0.07
        sprinkle(s, o + A((r * math.sin(a), high + 0.27 + 1.62 * t, r * math.cos(a))), a, rnd.uniform(-1.5, 1.5), 0.8 + 0.3 * t, rnd.choice(MIX))
    # door and windows
    z = o[2] + big
    door = s.arch(1.0, 1.55, 9)
    s.add("Hull", slab(door, 0.16, "#8a5230", "#6f3f24").move((0, top, z + 0.0)))
    for x in (-0.25, 0.0, 0.25):
        s.add("Hull", box((0.03, 1.38 if x == 0 else 1.2, 0.03), (x, top + (0.70 if x == 0 else 0.62), z + 0.085), "#5f3522"))
    s.add("Hull", ball(0.06, (0.33, top + 0.7, z + 0.12), "#ffd24a", 6, 4))
    bow = [(-0.58, 0.0), (-0.58, 0.5), (-0.58, 1.0)] + [(0.58 * math.cos(a), 1.0 + 0.58 * math.sin(a)) for a in np.linspace(math.pi, 0, 9)[1:-1]] + [(0.58, 1.0), (0.58, 0.5), (0.58, 0.0)]
    candy(s, K.curve([(x, top + y, z + 0.06) for x, y in bow], 20), 0.115, (PINK_DARK, "#fffaf0"), 8, 1.0)
    for a in (1.05, -1.05, 2.4, -2.4):
        s._pane(0.62, 0.86, o + A(((big + 0.02) * math.sin(a), 0.85, (big + 0.02) * math.cos(a))), a, colors=("#6fd3ea", "#8fe2f2"))
    # candy canes as a railing round the back
    path = hull.ring(0.925, top, 15, TAU * 0.335, TAU * 0.665)
    for k, p in enumerate(path):
        candy(s, straight(p, p + A((0, 0.72, 0)), 5), 0.075, (PINK_DARK, "#fffaf0"), 4, 0.8, 1, caps=False)
    candy(s, [p + A((0, 0.76, 0)) for p in hull.ring(0.925, top, 40, TAU * 0.328, TAU * 0.672)], 0.12, (PINK_DARK, "#fffaf0"), 8, 1.0)
    half = [p + A((0, 0.86, 0)) for p in hull.ring(0.925, top, 9, TAU * 0.335, TAU * 0.49)]
    s.rails.append((A(half), 0.22))
    s.rails.append((A([p for p in hull.ring(0.985, top, 14, 0.25, TAU * 0.33)]), 0.42))
    s.rails.append((A([o + A(((big + 0.34) * math.sin(a), high + 0.18, (big + 0.34) * math.cos(a))) for a in np.linspace(0.3, 2.9, 9)]), 0.42))
    # kisses of meringue round the edge
    for k, p in enumerate(hull.ring(0.87, top, 21, -TAU * 0.312, TAU * 0.312)):
        if abs(abs(p[0]) - 0) < 0.35 and p[2] > 0 or abs(p[2] - 1.5) < 0.62:
            continue
        kiss(s, p, PINK if k % 2 else CREAM, 1.0 + 0.10 * (k % 3), k)
    for side in (1, -1):
        s.gun(side, 0, 1.5, top, 1.0, 0.30)
    for _ in range(75):
        a, r = rnd.uniform(0, TAU), math.sqrt(rnd.uniform(0, 1)) * 0.93
        p = hull.on(a, r, top + 0.012)
        if math.hypot(p[0], p[2] - o[2]) > big + 0.35:
            sprinkle(s, p, rnd.uniform(0, TAU), None, 1.25, rnd.choice(MIX))
    # candles
    fore, mid = 3.9, -0.5
    blue = ("#4fb2dc", "#fff3d0")
    for name, z, y0, y1, r, tones in (("FlameA", mid, top, 11.0, 0.36, (PINK_DARK, "#fff3d0")), ("FlameB", fore, top, 8.9, 0.33, blue), ("FlameC", o[2], top + high + 1.3, top + high + 3.5, 0.29, ("#ff9a4a", "#fff3d0"))):
        candy(s, straight((0, y0, z), (0, y1, z), int((y1 - y0) / 0.31) + 1), r, tones, 12, 1.1, 3)
        s.add("Hull", lathe([(r, -0.02), (r + 0.03, 0.08), (r * 0.7, 0.13), (0.0, 0.10)], (0, y1 - 0.03, z), "#fff3d0", around=10, closed=False))
        flame(s, name, (0, y1 + 0.02, z), 1.15 if name != "FlameC" else 0.95)
        if name != "FlameC":
            s.add("Hull", lathe([(r + 0.28, 0.0), (r + 0.22, 0.10), (r + 0.04, 0.12)], (0, top, z), "#e8b878", around=12, closed=False))
    # waffles
    for name, z, y1, y0, w in (("Sail0", mid + 0.46, 9.7, 5.35, 5.7), ("Sail1", fore + 0.44, 7.8, 4.85, 4.4)):
        s.yard(y1 + 0.14, z, w + 0.9, 0.14)
        s.origin(name, (0, y1, z))
        tall = y1 - y0
        f = lambda x, y, z=z, y1=y1, tall=tall, w=w: A((x * (1 + 0.04 * y / tall), y1 - y, z + 0.06 + 0.75 * math.sin(math.pi * min(max(y / tall, 0), 1) * 0.86) * (1 - 0.55 * (2 * x / w) ** 2)))  # noqa: E731
        waffle(s, name, f, [(-w / 2, 0), (w / 2, 0), (w / 2, tall), (-w / 2, tall)], 0.86, grid=(7, 5), wide=0.10, seed=int(w * 10))
        for q in (-0.36, -0.12, 0.12, 0.36):
            s.add("Hull", torus((q * w, y1 + 0.08, z), 0.20, 0.05, s.color("rope"), (1, 0, 0), 8, 4))
    a, b, e = A((0, 7.5, fore + 0.95)), A((0, 4.25, 10.0)), A((0, 3.95, fore + 1.35))
    s.origin("Sail2", a, SIDE)
    zz = lambda x, y: A((0.34 * math.sin(math.pi * min(max((7.5 - y) / 3.4, 0), 1)), y, x))  # noqa: E731
    waffle(s, "Sail2", zz, [(a[2], a[1]), (b[2], b[1]), (e[2], e[1])], 0.74, grid=(4, 5), wide=0.09, seed=4)
    # the bow
    p, q = A((0, 2.45, 6.2)), A((0, 4.0, 10.7))
    candy(s, straight(p, q, 17), np.linspace(0.34, 0.25, 17), (PINK_DARK, "#fff3d0"), 12, 1.1, 3)
    d = unit(q - p)
    s.add("Hull", tube([p + d * 0.55, p + d * 0.95], 0.44, "#a8643c", 10), ball(0.27, q, "#fff3d0", 8, 5), tube([q - d * 0.55, q - d * 0.40], 0.31, s.color("rope"), 8))
    s.spars.append((p + d * 1.1 + A((0, 0.3, 0)), q - d * 0.6 + A((0, 0.24, 0)), 0.2))
    curve = [A((0, 1.45, 7.35)) + A((0, 0.62 * (1 - 0.72 * t) * math.sin(-0.9 + 7.4 * t), 0.62 * (1 - 0.72 * t) * math.cos(-0.9 + 7.4 * t))) for t in np.linspace(0, 1, 18)]
    candy(s, [A((0, 0.55, 7.0)), A((0, 0.66, 7.45)), *curve], [0.14, 0.17] + [0.17] * 18, (PINK_DARK, "#fff3d0"), 8, 0.8)
    for x in (-1, 1):
        s.rope(q - d * 0.48 - A((0, 0.25, 0)), (x * 1.3, 2.2, 6.95), 0.8, 0.055, 9)
    s.rope((0, 8.0, fore + 0.42), q - d * 0.45 + A((0, 0.2, 0)), r=0.045)
    for g in (2.9, 0.4, -2.1):
        s.port_gun(g, 0.99, 1.0)
    s.snow()
    s.done([(1.3, 4.9, 0.4), (-1.4, 4.4, -0.5), (2.6, 2.5, 0.9), (-2.7, -0.4, -1.1), (0.9, -1.75, 0.3)], [0.9, top, -1.75, 0.0], wake=[2.9, 4.6, 2.6])


def sprinkle(s, at, yaw, tilt, size, color):
    """A tiny stick of sugar; lying on the floor (tilt None) or stuck on the cream that looks along yaw."""
    w, l, h = 0.055 * size, 0.15 * size, 0.055 * size
    v = [(-w, 0, -l * 0.7), (w, 0, -l * 0.7), (w, 0, l * 0.7), (-w, 0, l * 0.7), (0, h, -l * 0.75), (0, h, l * 0.75), (0, 0, -l), (0, 0, l)]
    f = [(3, 5, 4, 0), (1, 4, 5, 2), (2, 5, 7), (7, 5, 3), (0, 4, 6), (6, 4, 1)]
    m = Mesh(v, f, color)
    if tilt is not None:    # its back to the wall
        m.v = m.v @ rot(tilt).T
        m.v = np.stack([m.v[:, 0], m.v[:, 2], m.v[:, 1]], 1)
        m.f = [q[::-1] for q in m.f]
        m.v = m.v @ rot(0, -0.5).T
    m.move(at, yaw)
    m.thin = True
    s.add("Hull", m)


def kiss(s, at, color, size=1.0, seed=0):
    """A drop of meringue with folds."""
    c, n = lin(color), 10
    v, col = [], []
    prof = [(0.36, 0.0), (0.42, 0.14), (0.30, 0.36), (0.13, 0.55), (0.0, 0.74)]
    for j, (r, y) in enumerate(prof):
        for k in range(n):
            a = TAU * (k + 0.9 * j) / n + seed
            fold = k % 2
            q = r * (1 - 0.17 * fold)
            v.append(A(at) + size * A((q * math.sin(a), y, q * math.cos(a))))
            col.append(c * (0.82 if fold else 1.0) * (0.86 + 0.14 * min(j, 1)))
    s.add("Hull", Mesh(v, [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in range(4) for k in range(n)], col, solid=True))


class Shell(Hull):
    """The back of a turtle: an oval dome."""
    low, tall, wide, long, middle = 0.45, 3.15, 5.2, 6.0, -2.3
    fort = (3.2, 4.1)   # half width and half length of the fort, round `middle`
    floor = 4.7

    def rise(self, r):
        return self.low + self.tall * max(1 - (max(r, 0) / 1.12) ** 2.2, 0) ** 0.7

    def on(self, a, r):
        """A point of the dome; a = 0: the front, towards port. r > 1: the rim."""
        return A((self.wide * r * math.sin(a), self.rise(r), self.middle + self.long * r * math.cos(a)))

    def out(self, a, r):
        e = 0.02
        n = np.cross(self.on(a + e, r) - self.on(a - e, r), self.on(a, r - e) - self.on(a, r + e))
        return unit(n if n @ (self.on(a, r) - A((0, -2, self.middle))) > 0 else -n)

    def over(self, x, z):
        return self.rise(math.hypot(x / self.wide, (z - self.middle) / self.long))

    def top(self, z):
        return 3.3

    def half(self, z, y):
        if y > 4.2:
            return self.fort[0] + 0.05 if abs(z - self.middle) < self.fort[1] else 0.0
        y = max(y, self.low)
        r = 1.12 * (1 - ((y - self.low) / self.tall) ** (1 / 0.7)) ** (1 / 2.2)
        return self.wide * math.sqrt(max(r * r - ((z - self.middle) / self.long) ** 2, 0.0))


def plate(s, a0, a1, r0, r1, tones, high=0.20, points=16, levels=((1.0, -0.02), (0.96, 0.6), (0.86, 1.0), (0.66, 1.12), (0.44, 1.18)), corner=0.5, name="Hull"):
    """One scale of the shell with its rings, between two angles and two radii."""
    h = s.hull
    v, f, c = [], [], []
    for size, up in levels:
        for k in range(points):
            t = TAU * (k + 0.5) / points
            x, y = (math.copysign(abs(q) ** corner, q) for q in (math.cos(t), math.sin(t)))
            m = max(abs(x), abs(y), 1.0)
            a, r = (a0 + a1) / 2 + (a1 - a0) / 2 * size * x / m * 0.97, (r0 + r1) / 2 + (r1 - r0) / 2 * size * y / m * 0.95
            v.append(h.on(a, r) + h.out(a, r) * high * up)
    v.append(h.on((a0 + a1) / 2, (r0 + r1) / 2) + h.out((a0 + a1) / 2, (r0 + r1) / 2) * high * 1.2)
    for j in range(len(levels) - 1):
        for k in range(points):
            q = (k + 1) % points
            f.append((j * points + k, j * points + q, (j + 1) * points + q, (j + 1) * points + k))
            c.append(lin(tones[j % len(tones)]))
    top = (len(levels) - 1) * points
    f += [(top + k, top + (k + 1) % points, len(v) - 1) for k in range(points)]
    c += [lin(tones[(len(levels) - 1) % len(tones)])] * points
    m = Mesh(v, f, c)
    q = m.f[0]
    if np.cross(m.v[q[1]] - m.v[q[0]], m.v[q[2]] - m.v[q[0]]) @ (m.v[q[0]] - m.v[-1]) < 0:
        m.f = [q[::-1] for q in m.f]
    s.add(name, m)


def turtle():
    """18 m with its head: a smiling sea turtle that carries a wooden fort."""
    hull = Shell(18.0, 11.0, [(-9, 3.3), (9, 3.3)], keel=-1.6)
    wood = {"hull": "#a8703f", "trim": "#c98c50", "trim_dark": "#99612f", "deck": "#cf9a62", "wood": "#b87a48", "wood_dark": "#744526", "iron": "#dba63a", "iron_dark": "#a87420", "rope": "#dcbf8c", "flag": "#c3cad6", "mast": "#a8683c"}
    s = Foe("rival_turtle", hull, wood)
    mid, w, l, floor = hull.middle, *hull.fort, hull.floor
    light, green, dark, belly = "#b5da78", "#7fbf58", "#4c9647", "#f0dfa0"
    rnd = random.Random(3)
    s.decks.append((floor, mid - l, mid + l))
    # under everything: the dark dome, the pale belly
    n = 30
    v = [hull.on(TAU * k / n, r) - hull.out(TAU * k / n, r) * 0.02 for r in (1.10, 0.97, 0.8, 0.6, 0.35) for k in range(n)]
    s.add("Hull", Mesh(v, [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in range(4) for k in range(n)] + [tuple(4 * n + k for k in range(n))], "#5b3820", solid=True))
    v, c = [], []
    for r, y, q in ((1.07, 0.85, 0.72), (1.02, 0.35, 0.95), (0.95, -0.2, 1.0), (0.75, -0.9, 0.9), (0.4, -1.4, 0.8)):
        for k in range(n):
            a = TAU * k / n
            v.append((hull.wide * r * math.sin(a), y, mid + hull.long * r * math.cos(a)))
            c.append(lin(belly) * q)
    s.add("Hull", Mesh(v, [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in range(4) for k in range(n)] + [tuple(4 * n + k for k in range(n))], c, solid=True))
    browns = (("#8a5530", "#bd8048", "#a46c3a", "#c88a4e", "#b0743d"), ("#834f2b", "#b3763c", "#9a6433", "#be8045", "#a66c36"))
    for i in range(10):
        a = TAU * (i + 0.5) / 10
        plate(s, a - TAU / 20, a + TAU / 20, 0.56, 0.955, browns[i % 2], 0.24)
    for i in range(6):
        a = TAU * (i + 0.5) / 6
        plate(s, a - TAU / 12, a + TAU / 12, 0.24, 0.57, browns[i % 2], 0.22, 12)
    for i in range(26):
        a = TAU * (i + 0.5) / 26
        plate(s, a - TAU / 52, a + TAU / 52, 0.95, 1.125, (("#9a6838", "#d6a266", "#c48e52"), ("#936031", "#ca955a", "#b88348"))[i % 2], 0.26, 10, ((1.0, -0.05), (0.94, 0.6), (0.74, 1.0)), 0.42)
    # the fort: walls, posts, a wide floor with battlements
    for side, (x, z, yaw, long) in enumerate(((w, mid, SIDE, 2 * l), (-w, mid, -SIDE, 2 * l), (0, mid + l, 0.0, 2 * w), (0, mid - l, math.pi, 2 * w))):
        turn = rot(yaw)
        o = A((x, 0, z))
        rows = np.arange(floor - 0.45, 1.0, -0.36)
        s.add("Hull", Mesh([(-long / 2, 1.0, -0.03), (long / 2, 1.0, -0.03), (long / 2, floor - 0.3, -0.03), (-long / 2, floor - 0.3, -0.03)], [(0, 1, 2, 3)], "#4a2c1a").move(o, yaw))
        for y in rows:
            cuts = sorted([-long / 2, long / 2] + [rnd.uniform(-0.38, 0.38) * long])
            for p, q in zip(cuts, cuts[1:]):
                if all(hull.over(*(o + turn @ A((e, 0, 0)))[[0, 2]]) > y + 0.25 for e in (p, (p + q) / 2, q)):
                    continue
                tone = s.vary("hull", 0.09)
                m = Mesh([(p, y - 0.36, 0), (q - 0.03, y - 0.36, 0), (q - 0.03, y - 0.32, 0.05), (p, y - 0.32, 0.05), (q - 0.03, y, 0.03), (p, y, 0.03), (q, y - 0.36, 0), (q, y, 0)], [(0, 1, 2, 3), (3, 2, 4, 5), (1, 6, 7, 4)],
                         [s.color("wood_dark")] * 2 + [tone * 0.95] * 2 + [tone * 1.05] * 2 + [s.color("wood_dark")] * 2)
                s.add("Hull", m.move(o, yaw))
        for e in ((-0.30, 0.30) if side < 2 else (-0.24, 0.24)):       # small dark windows
            p = o + turn @ A((e * long, 0, 0))
            y = floor - 1.28
            if hull.over(p[0], p[2]) < y + 0.1:
                s.add("Hull", slab(s.arch(0.62, 0.86, 7), 0.16, s.color("trim"), s.color("trim_dark")).move(p + A((0, y, 0)), yaw), slab(s.arch(0.40, 0.68, 7), 0.20, "#2e1c14").move(p + A((0, y + 0.08, 0)), yaw))
        # the parapet
        t, out = 0.30, 0.18
        across = long + 2 * out + (t if side < 2 else -t)
        c = o + turn @ A((0, 0, out))
        for y0, y1 in ((floor - 0.52, floor - 0.10), (floor - 0.10, floor + 0.30)):
            s.add("Hull", block((across, y1 - y0 - 0.02, t), (0, (y0 + y1) / 2, 0), s.vary("wood", 0.05), 0.04).move(c, yaw))
        many = 7 if side < 2 else 4
        for k in range(many):
            e = (k / (many - 1) - 0.5) * (across - 0.78) if side < 2 else ((k + 1) / (many + 1) - 0.5) * (across + 0.1)
            s.add("Hull", block((0.78 if side < 2 else 0.74, 0.44, t), (e, floor + 0.30 + 0.21, 0), s.vary("wood", 0.06), 0.05).move(c, yaw), box((0.84 if side < 2 else 0.78, 0.07, t + 0.08), (e, floor + 0.76, 0), s.color("trim")).move(c, yaw))
            s.spars.append((c + turn @ A((e - 0.36, floor + 0.80, 0)), c + turn @ A((e + 0.36, floor + 0.80, 0)), 0.10)) if k % 2 == side % 2 else None
    for x in (-1, 1):
        for z in (-1, 1):
            p = A((x * (w + 0.02), 0, mid + z * (l + 0.02)))
            y0 = hull.over(p[0], p[2]) - 0.1
            s.add("Hull", tube([p + A((0, y0, 0)), p + A((0, floor - 0.3, 0))], 0.27, s.color("trim"), 8, False))
            for k in range(3):
                s.add("Hull", torus(p + A((0, floor - 0.78 - 0.15 * k, 0)), 0.29, 0.085, s.color("rope"), (0, 1, 0), 9, 4))
            e = p + A((x * 0.24, 0, z * 0.24))
            s.add("Hull", tube([e + A((0, floor - 1.05, 0)), e + A((x * 0.05, floor - 1.5, 0)), e + A((x * 0.02, floor - 1.9, 0))], [0.07, 0.075, 0.05], s.color("rope"), 5), ball((0.11, 0.16, 0.11), e + A((x * 0.02, floor - 1.95, 0)), s.color("rope"), 6, 4))
    # boards to walk on
    zs = np.linspace(mid - l, mid + l, 4)
    many = 12
    s.add("Hull", Mesh([(-w, floor - 0.03, zs[0]), (-w, floor - 0.03, zs[-1]), (w, floor - 0.03, zs[-1]), (w, floor - 0.03, zs[0])], [(0, 1, 2, 3)], s.color("deck_seam")))
    for k in range(many):
        x0, x1 = -w + 2 * w * k / many, -w + 2 * w * (k + 1) / many - 0.05
        cut = rnd.uniform(mid - l * 0.7, mid + l * 0.7)
        for a, b in ((zs[0], cut - 0.025), (cut + 0.025, zs[-1])):
            s.add("Hull", Mesh([(x0, floor, a), (x0, floor, b), (x1, floor, b), (x1, floor, a)], [(0, 1, 2, 3)], s.vary("deck", 0.08)))
    s.grating(0, mid - 0.2, floor + 0.0, 1.2, 1.2, 4)
    # flag at the back
    z = mid - l - 0.18
    s.add("Hull", tube([(0, floor - 0.2, z), (0, floor + 3.6, z)], [0.11, 0.08], s.color("mast"), 8), ball(0.15, (0, floor + 3.68, z), s.color("trim"), 7, 5))
    s.flag("Flag0", (0, floor + 3.5, z - 0.07), 2.1, 1.05)
    # brass guns look out of the shell
    for side in (1, -1):
        for k, z in enumerate((-0.35, -4.25)):
            y = 2.25
            x = hull.half(z, y)
            p, n = hull.skin(z, y, 1)
            yaw, lean = math.atan2(n[0], n[2]), -math.asin(n[1])
            frame = [box((0.18, 1.42, 0.62), (q * 0.66, 0, 0.10), s.color("trim")) for q in (-1, 1)] + [box((1.5, 0.18, 0.66), (0, q * 0.66, 0.10), s.color("trim")) for q in (-1, 1)]
            frame += [box((1.2, 1.2, 0.2), (0, 0, 0.16), "#2e1c14")] + [ball(0.06, (e * 0.66, q * 0.66, 0.44), s.color("iron"), 5, 3) for e in (-1, 1) for q in (-1, 1)]
            for m in frame:
                m.move(p, yaw, pitch=lean)
                s.add("Hull", m.mirror() if side < 0 else m)
            name, tip = "Gun%s%d" % ("L" if side > 0 else "R", k), 0.10
            o = A((side * (x - 0.35), y + 0.02, z))
            s.origin(name, o)
            iron = lin(s.color("iron"))
            g = [lathe([(0.37, 0), (0.36, 0.72), (0.44, 0.78), (0.44, 0.96), (0.34, 1.0), (0.30, 1.72), (0.38, 1.80), (0.46, 1.92), (0.46, 2.12), (0.30, 2.14), (0.28, 1.85)], (0, 0, 0), [iron * q for q in (0.8, 0.95, 1.1, 1.15, 0.9, 1.0, 1.1, 1.2, 1.15, 0.8, 0.3)], (1, 0, 0), 12, False),
                 Mesh([(1.92, 0.29 * math.cos(a), 0.29 * math.sin(a)) for a in np.linspace(0, TAU, 11)[:-1]], [tuple(range(10))], "#1d1512")]
            for m in g:
                m.move((0, 0, 0), roll=tip)
                if side < 0:
                    m.mirror()
                s.add(name, m.move(o))
            s.ports[side].append([side * (x + 1.8), y + 0.24, z])
            s.gunners[side].append([side * (w - 1.0), floor, z, side * SIDE])
    # tail
    s.soft("Hull", K.Heap().pieces(K.rope(flip([(0, 0.7, mid - 5.6), (0, 0.55, mid - 6.6), (0, 0.75, mid - 7.3)]), [0.62, 0.36, 0.05], green, 6, 7)))
    # the head
    joint, k = A((0, 0.75, 2.5)), 3.75
    f = K.melt(0.20, K.cone((0, 0.30, -0.02), (0, -0.80, 0.42), 0.42, 0.34), K.ell((0, -1.10, 0.68), (0.48, 0.50, 0.44)), K.ell((0, -1.42, 0.53), (0.40, 0.34, 0.31)))
    cells = [(x, y, z) for x, y, z, _ in scales()]
    rs = A([q[3] for q in scales()])
    places = A(cells)

    def spots(v, nn, c):
        """Dark scales on the top of the head, a pale chin."""
        pale = smooth(0.42, 0.20, v[:, 2] + 0.10 * (v[:, 1] + 1.0))
        return c * (1 - pale[:, None]) + (c * A((1.28, 1.12, 1.22))) * pale[:, None]
    one = K.Heap().pieces(C.body(f, (-0.7, -1.9, -0.6), (0.7, 0.8, 1.3), 0.056, 1150, "#a6d672"), field=f, soft=[((q * 0.34, -1.40, 0.46), (0.09, 0.12, 0.06), "#ffae8a") for q in (-1, 1)])
    one.paint(spots)
    laugh(f, one)
    for p, r in zip(places, rs):
        for q in (-1, 1) if abs(p[0]) > 0.03 else (1,):
            one.set(K.dots(f, [(q * p[0], p[1], p[2], r)], dark if (p[1] * 7) % 1 > 0.4 else "#5aa34c", 0.010, 6))
    for q in (-1, 1):
        at = pull(f, (q * 0.42, -1.34, 0.80))[0]
        nn = K.slope(f, at[None])[0]
        nn = unit(nn * A((1, 1, 0.5)) + A((0, -0.35, 0.05)))
        look_out(one, big_eye(0.155), at - nn * 0.03, nn)
        one.pieces(K.ball(pull(f, (q * 0.085, -1.76, 0.67))[0], (0.022, 0.014, 0.022), dark, None, 6, 4))
    s.origin("Head", joint)
    s.soft("Head", K.Heap().set(one, tuple(joint), 0, k))
    # flippers
    for name, at, size, shape in (("FlipperFL", A((3.9, 0.45, 1.5)), 3.3, "front"), ("FlipperBL", A((3.3, 0.35, -6.6)), 2.5, "back")):
        fin = flipper(shape, light, green, dark)
        s.origin(name, at)
        s.soft(name, K.Heap().set(fin, tuple(at), 0, size))
        other = name[:-1] + "R"
        s.origin(other, at * A((-1, 1, 1)))
        s.soft(other, K.Heap().set(C.mirrored(fin), tuple(at * A((-1, 1, 1))), 0, size))
    ring = [hull.on(a, 1.03) + A((0, 0.16, 0)) for a in np.linspace(0.45, 2.9, 15)]
    s.rails.append((A(ring), 0.55))
    s.rails.append((A([hull.on(a, 0.78) + A((0, 0.22, 0)) for a in np.linspace(0.5, 2.7, 13)]), 0.6))
    s.snow(9)
    s.done([(1.5, mid + 2.9, 0.45), (-1.5, mid + 2.6, -0.5), (2.0, mid + 0.6, 1.0), (-2.0, mid - 0.9, -1.1), (0.0, mid - 2.9, 0.2)], [0.0, floor, mid - 2.7, 0.0], wake=[1.2, 5.4, 3.6])


def big_eye(r, n=18, iris=("#7a4a22", "#a5682f"), lid=("#7fb657", "#8cc564")):
    """An eye with clean round rings, looking along +Z: lid, white, brown, black and a light."""
    rows = [(1.02, -0.55, lid[0]), (1.16, -0.02, lid[0]), (1.12, 0.16, lid[1]), (0.99, 0.24, lid[1])] if lid else [(0.99, -0.20, "#ffffff")]
    rows += [(0.97, 0.22, "#ffffff"), (0.86, 0.38, "#ffffff"), (0.70, 0.50, "#ffffff"), (0.70, 0.50, iris[0]), (0.48, 0.60, iris[1]), (0.48, 0.60, C.INK), (0.0, 0.68, C.INK)]
    h = K.Heap()
    v = [(r * q * math.cos(TAU * i / n), r * q * 1.10 * math.sin(TAU * i / n), r * z) for q, z, _ in rows for i in range(n)]
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(rows) - 1) for i in range(n)]
    h.faces(v, f, A([lin(c) for _, _, c in rows for _ in range(n)]))
    for x, y, q in ((-0.20, 0.26, 0.20), (0.20, -0.20, 0.10)):
        h.faces([(r * (x + q * math.cos(a)), r * (y + q * math.sin(a)), r * (0.72 - 0.15 * math.hypot(x, y))) for a in np.linspace(0, TAU, 10)[:-1]], [tuple(range(9))], ["#ffffff"] * 9)
    return h


def look_out(heap, part, at, n):
    """Sets down a part that looks along +Z so that it looks along n, its +Y upwards."""
    x = unit(np.cross((0, 0, 1.0), n))
    m = np.stack([x, np.cross(n, x), n], 1)
    for kind, parts in part.parts.items():
        for v, t, nn, c in parts:
            heap.put(kind, v @ m.T + at, t, nn @ m.T, c)


def laugh(f, heap, wide=1.12, many=27, rows=5):
    """The open mouth of the turtle with its tongue: it runs round the snout up to the cheeks."""
    def sheet(reach, n, m, upper, tone, lift):
        """Painted on the skin between a = -reach .. reach; upper(a): where it begins, 0 = the upper lip, 1 = the lower one."""
        v, c = [], []
        for j in range(m + 1):
            for a in np.linspace(-reach, reach, n):
                t = upper(a) + (1 - upper(a)) * j / m
                z = 0.50 + 0.21 * a * a - 0.185 * (1 - a * a) ** 0.62 * t
                d = A((math.sin(a * wide), -math.cos(a * wide), 0))
                lo, hi = 0.0, 1.2
                for _ in range(22):
                    q = (lo + hi) / 2
                    lo, hi = (q, hi) if f((A((0, -1.05, z)) + d * q)[None])[0] < 0 else (lo, q)
                v.append(A((0, -1.05, z)) + d * lo)
                c.append(tone(t))
        v, k = A(v), K.slope(f, A(v))
        heap.faces(v + k * lift, [(j * n + i, (j + 1) * n + i, (j + 1) * n + i + 1, j * n + i + 1) for j in range(m) for i in range(n - 1)], A(c), normals=k)
        return v[:n]
    lip = sheet(1.0, many, rows, lambda a: 0.0, lambda t: mix("#64182a", "#a0323c", t), 0.007)
    sheet(0.62, 17, 3, lambda a: 1 - 0.55 * math.sqrt(max(1 - (a / 0.62) ** 2, 0)), lambda t: mix("#ff7f80", "#ffa09a", t), 0.016)
    heap.pieces(K.rope(lip, [0.004, 0.014, 0.014, 0.014, 0.004], "#5d9a45", many, 5, (0, 0, 1)))


def scales():
    """Where the dark scales of the head are: x (also mirrored), y, z, size."""
    return [(0.0, -1.22, 1.08, 0.09), (0.0, -1.43, 0.98, 0.065), (0.18, -1.12, 1.06, 0.085), (0.13, -1.34, 0.95, 0.065), (0.0, -0.99, 1.06, 0.09), (0.17, -0.88, 1.00, 0.085), (0.31, -0.98, 0.94, 0.07), (0.0, -0.76, 0.95, 0.08), (0.32, -0.80, 0.86, 0.065),
            (0.29, -1.20, 1.02, 0.055), (0.43, -0.94, 0.78, 0.06), (0.36, -0.68, 0.70, 0.05)]


def flipper(shape, light, green, dark):
    """A port flipper round its shoulder, pale with dark scales."""
    flat = 0.42 if shape == "front" else 0.36
    if shape == "front":
        ways = [(0.0, 0.0), (0.42, -0.20), (0.82, -0.12), (1.18, 0.20), (1.45, 0.62)]
        size = [0.30, 0.27, 0.29, 0.24, 0.10]
        fall = lambda x: 0.10 * x * x  # noqa: E731
    else:
        ways = [(0.0, 0.0), (0.40, 0.22), (0.80, 0.50), (1.05, 0.72)]
        size = [0.24, 0.20, 0.30, 0.20]
        fall = lambda x: 0.05 * x * x  # noqa: E731
    parts = [K.cone((*a, 0.0), (*b, 0.0), ra, rb) for a, b, ra, rb in zip(ways, ways[1:], size, size[1:])]
    g = K.melt(0.10, *parts)

    def f(p):
        q = A(p, float).copy()
        q[:, 2] = (q[:, 2] + fall(q[:, 0])) / flat
        return g(q) * 0.55
    fin = K.Heap().pieces(C.body(f, (-0.45, -0.6, -0.5), (1.75, 1.05, 0.3), 0.07, 340, light), field=None)
    fin.paint(lambda v, n, c: c * (1 - 0.6 * np.clip(1 - np.abs(n[:, 2]) * 1.35, 0, 1)[:, None]) + lin(green) * (0.6 * np.clip(1 - np.abs(n[:, 2]) * 1.35, 0, 1))[:, None])
    rnd = random.Random(5)
    spots = []
    for x in np.arange(0.16, 1.7, 0.155):
        for j, y in enumerate(np.arange(-0.55, 1.0, 0.155)):
            p = (x + 0.05 * rnd.uniform(-1, 1), y + 0.078 * (int(x / 0.155) % 2) + 0.03 * rnd.uniform(-1, 1))
            deep = g(A([(p[0], p[1], 0.0)]))[0]
            if deep < -0.055:
                spots.append((p[0], p[1], 0.3, min(0.072, -deep * 0.75)))
    for x, y, z, r in spots:
        fin.set(K.dots(f, [(x, y, 0.06 - fall(x), r)], dark if rnd.random() < 0.6 else "#5da64e", 0.010, 6))
    return fin


# --- the sailors ---

def crew_ghost(q=1.0):
    wave = lambda p: 0.11 + 0.065 * np.sin(5 * np.arctan2(p[:, 0], -p[:, 1]) + 0.8) - p[:, 2]  # noqa: E731
    f = K.cut(0.05, K.melt(0.12, K.cone((0, 0, 0.75), (0, 0.03, 0.36), 0.315, 0.375), K.cone((0, 0.10, 0.30), (0.10, 0.44, 0.16), 0.26, 0.05)), wave)
    shade = lambda v, n, c: c * (A((1.0, 1.0, 1.0)) + (A((0.62, 0.92, 0.95)) - 1) * smooth(0.75, 0.05, v[:, 2])[:, None])  # noqa: E731
    one = K.Heap().pieces(C.body(f, (-0.6, -0.6, -0.05), (0.6, 0.7, 1.1), 0.055, 330, "#ffffff", [], q), field=f).paint(shade)
    neck = (0, 0, 0.74)
    g = K.ell((0, 0, 1.00), (0.365, 0.335, 0.36))
    both = K.melt(0.02, f, g)
    two = K.Heap().pieces(C.body(g, (-0.5, -0.5, 0.3), (0.5, 0.5, 1.5), 0.055, 300, "#ffffff", [], q), field=both).paint(shade)
    C.eyes(g, 0.115, 1.065, 0.050, two, q, tall=1.5)
    two.set(K.dots(g, [(s * 0.205, -0.28, 0.955, 0.042) for s in (-1, 1)], "#ffbccb", 0.005, 10))
    grin(g, two, 0, 0.965, 0.085, 0.10, 0.25, 0.04, "#3a2c44")
    arm_at = (0.29, -0.02, 0.68)
    w = K.melt(0.05, K.cone(arm_at, (0.44, -0.06, 0.50), 0.095, 0.085), K.ell((0.47, -0.07, 0.42), (0.085, 0.09, 0.11)))
    left = K.Heap().pieces(C.body(w, (0.05, -0.3, 0.2), (0.7, 0.2, 0.9), 0.042, 90, "#ffffff", [], q), field=w).paint(lambda v, n, c: c * A((0.93, 0.98, 1.0)))
    return {"Body": (one, (0, 0, 0)), "Head": (two, neck), "ArmL": (left, arm_at), "ArmR": (C.mirrored(left), (-arm_at[0], *arm_at[1:]))}


def crew_mouse(q=1.0):
    fur, pale, coat, rose = "#b3a8a2", "#e6dcd4", "#fdfbf7", "#ffb3b5"
    f = K.melt(0.10, K.ell((0, 0.02, 0.42), (0.27, 0.25, 0.27)), K.cone((0, 0, 0.5), (0, -0.01, 0.78), 0.215, 0.155), *[K.cone((s * 0.12, 0, 0.26), (s * 0.13, -0.01, 0.08), 0.10, 0.075) for s in (-1, 1)], *[K.ell((s * 0.135, -0.09, 0.05), (0.09, 0.15, 0.055)) for s in (-1, 1)])
    one = K.Heap().pieces(C.body(f, (-0.4, -0.4, -0.02), (0.4, 0.4, 1.0), 0.045, 260, fur, [(lambda p: 0.235 - p[:, 2], coat)], q), field=f)
    one.pieces(C.band(f, (0, 0, 0.245), 0, 0.022, "#e6ddd4", q))
    for s in (-1, 1):
        for z in (0.40, 0.52, 0.64):
            one.pieces(K.ball(C.onto(f, [s * 0.075], [z])[0], (0.022, 0.016, 0.022), "#4a4450", None, 6, 4))
    one.pieces(K.rope(C.onto(f, [0.0, 0.0, 0.0], [0.30, 0.50, 0.72]), 0.008, "#cfc8c4", 4, 4))
    ring = [(0.165 * math.sin(a), -0.01 - 0.165 * math.cos(a), 0.80) for a in np.linspace(0, TAU, 9)[:-1]]
    one.pieces(K.rope(ring + ring[:2], 0.05, "#e8455a", 10, 4, (0, 0.05, 1)), K.ball((0, -0.20, 0.775), (0.05, 0.04, 0.045), "#e8455a", None, 6, 4))
    one.pieces(K.rope([(0.0, 0.22, 0.24), (0.05, 0.44, 0.16), (0.22, 0.60, 0.24), (0.26, 0.62, 0.48), (0.16, 0.60, 0.62)], [0.045, 0.036, 0.03, 0.024, 0.012], rose, 12, 5, (0.3, 0, 1)))
    neck = (0, -0.01, 0.84)
    head = K.melt(0.10, K.ell((0, -0.03, 1.04), (0.275, 0.25, 0.235)), K.ell((0, -0.24, 0.975), (0.135, 0.15, 0.10)))
    two = K.Heap().pieces(C.body(head, (-0.45, -0.5, 0.7), (0.45, 0.35, 1.5), 0.045, 260, fur, [(lambda p: np.hypot(p[:, 0] / 0.15, (p[:, 2] - 0.94) / 0.085) - 1 + 9 * (p[:, 1] > -0.1), pale)], q), field=head,
                          soft=[((s * 0.20, -0.22, 0.96), (0.055, 0.08, 0.04), "#ffa3a3") for s in (-1, 1)])
    for s in (-1, 1):
        r = K.turn(0.0, 0, 0.30 * s)
        two.pieces(K.ball((s * 0.305, 0.0, 1.20), (0.175, 0.055, 0.175), fur, r, 12, 6), K.ball((s * 0.315, -0.038, 1.20), (0.125, 0.035, 0.125), rose, r, 10, 4))
    two.pieces(K.ball((0, -0.395, 1.01), (0.042, 0.035, 0.034), "#e86f86", None, 7, 5))
    C.eyes(head, 0.110, 1.095, 0.055, two, q, tall=1.3)
    grin(head, two, 0, 0.945, 0.082, 0.062, 0.5, 0.022)
    two.faces([(-0.026, -0.372, 0.948), (0.026, -0.372, 0.948), (0.024, -0.372, 0.908), (-0.024, -0.372, 0.908)], [(0, 3, 2, 1)], ["#ffffff"] * 4, "paint_both")
    # the cook's hat
    two.pieces(K.rope([(0, -0.01, 1.20), (0, 0.0, 1.30), (0, 0.01, 1.40)], [0.185, 0.175, 0.18], "#ffffff", 4, 12, (1, 0, 0)))
    puff = K.melt(0.05, K.ell((0, 0.01, 1.47), (0.20, 0.20, 0.13)), *[K.ell((0.155 * math.cos(a), 0.01 + 0.155 * math.sin(a), 1.475), (0.115, 0.115, 0.10)) for a in np.linspace(0, TAU, 7)[:-1]])
    two.pieces(C.body(puff, (-0.4, -0.4, 1.25), (0.4, 0.4, 1.75), 0.045, 190, "#ffffff", [], q), field=puff)
    arm_at = (0.19, -0.01, 0.72)
    w = K.melt(0.04, K.cone(arm_at, (0.31, -0.05, 0.48), 0.080, 0.072), K.ell((0.33, -0.065, 0.40), (0.07, 0.08, 0.08)))
    left = K.Heap().pieces(C.body(w, (0.05, -0.25, 0.2), (0.5, 0.15, 0.9), 0.04, 90, fur, [(lambda p: 0.455 - p[:, 2], coat)], q), field=w)
    return {"Body": (one, (0, 0, 0)), "Head": (two, neck), "ArmL": (left, arm_at), "ArmR": (C.mirrored(left), (-arm_at[0], *arm_at[1:]))}


def crew_frog(q=1.0):
    green, pale, vest_, dark = "#69bf45", "#e2f0a4", "#c93a3a", "#3f8f34"
    f = K.melt(0.12, K.ell((0, 0.02, 0.44), (0.30, 0.27, 0.30)), K.cone((0, 0, 0.55), (0, -0.01, 0.80), 0.22, 0.18), *[K.ell((s * 0.24, 0.02, 0.20), (0.14, 0.20, 0.15), K.turn(rz=-0.4 * s)) for s in (-1, 1)])
    f = K.cut(0.03, f, lambda p: 0.03 - p[:, 2])
    tum = lambda p: np.maximum(np.hypot(p[:, 0] / 0.19, (p[:, 2] - 0.46) / 0.36) - 1, p[:, 1] + 0.05)  # noqa: E731
    vest = lambda p: np.maximum.reduce([0.34 - p[:, 2], p[:, 2] - 0.86, np.where(p[:, 1] < 0, 0.115 - np.abs(p[:, 0]) - 0.06 * (p[:, 2] - 0.5), -1.0)])  # noqa: E731
    one = K.Heap().pieces(C.body(f, (-0.5, -0.4, -0.02), (0.5, 0.45, 1.0), 0.048, 320, green, [(tum, pale), (vest, vest_)], q), field=f)
    one.pieces(C.band(f, (0, 0, 0.35), 0, 0.034, "#7b4a2a", q))
    one.pieces(K.rope([(-0.05, -0.325, 0.31), (0.05, -0.325, 0.31), (0.05, -0.325, 0.40), (-0.05, -0.325, 0.40), (-0.05, -0.325, 0.31), (0.05, -0.325, 0.31)], 0.013, C.GOLD, 6, 4, (0, 1, 0.01)))
    for s in (-1, 1):       # wide feet with round toes
        x = s * 0.25
        one.pieces(K.ball((x, -0.17, 0.045), (0.10, 0.17, 0.05), green, K.turn(rz=0.35 * s), 8, 4))
        for a in (-0.45, 0.0, 0.45):
            b = a + 0.35 * s
            one.pieces(K.ball((x + 0.20 * math.sin(b), -0.16 - 0.19 * math.cos(b), 0.04), (0.052, 0.052, 0.04), green, None, 6, 4))
    neck = (0, -0.01, 0.83)
    head = K.melt(0.08, K.ell((0, -0.04, 1.03), (0.35, 0.28, 0.215)), K.ell((0, -0.16, 0.985), (0.27, 0.20, 0.15)), *[K.ell((s * 0.165, -0.15, 1.20), (0.118, 0.115, 0.118)) for s in (-1, 1)])
    chin = lambda p: p[:, 2] - 0.985 - 0.5 * p[:, 0] ** 2 + 3 * np.maximum(p[:, 1] + 0.1, 0)  # noqa: E731
    two = K.Heap().pieces(C.body(head, (-0.5, -0.5, 0.7), (0.5, 0.35, 1.5), 0.045, 380, green, [(chin, "#b7dd72")], q), field=head, soft=[((s * 0.26, -0.24, 1.02), (0.05, 0.08, 0.04), "#ffa48c") for s in (-1, 1)])
    grin(head, two, 0, 1.035, 0.185, 0.145, 0.38, 0.045)
    for s in (-1, 1):
        look_out(two, big_eye(0.083, 12, ("#c98a1e", "#f0c040"), None), A((s * 0.168, -0.228, 1.195)), unit(A((0.20 * s, -1.0, 0.06))))
        two.pieces(K.ball(C.onto(head, [s * 0.035], [1.085])[0], (0.010, 0.008, 0.010), dark, None, 5, 3))
    two.set(C.moved(C.hat(0.275, q=q), (0, 0, 0)), (0, 1.345, -0.045))
    arm_at = (0.225, -0.01, 0.74)
    w = K.melt(0.04, K.cone(arm_at, (0.37, -0.05, 0.46), 0.072, 0.056), K.ell((0.39, -0.065, 0.40), (0.07, 0.065, 0.065)), *[K.ell((0.395 + 0.065 * k, -0.075, 0.325 + 0.02 * abs(k)), (0.034, 0.034, 0.048)) for k in (-1, 0, 1)])
    left = K.Heap().pieces(C.body(w, (0.05, -0.25, 0.15), (0.6, 0.15, 0.95), 0.035, 150, green, [(lambda p: 0.63 - p[:, 2], "#fbf7ee")], q), field=w)
    return {"Body": (one, (0, 0, 0)), "Head": (two, neck), "ArmL": (left, arm_at), "ArmR": (C.mirrored(left), (-arm_at[0], *arm_at[1:]))}


# --- the flags of those who were beaten ---

FLAGS = {  # as in sea_things.trophy(): (along, up, half width, half height, roll, colour); 0, 0 = the middle of the cloth
    "ghost": ("#4fb8b4", "#35918f", "#dff8f4", [(0, 0.10, 0.19, 0.19, 0, "w"), (0, -0.08, 0.185, 0.15, 0, "w"), (-0.12, -0.20, 0.065, 0.08, 0, "w"), (0.0, -0.21, 0.065, 0.08, 0, "w"), (0.12, -0.20, 0.065, 0.08, 0, "w"), (-0.07, 0.12, 0.032, 0.055, 0, "k"),
                                                (0.07, 0.12, 0.032, 0.055, 0, "k"), (0, 0.0, 0.05, 0.035, 0, "#ff8fa8")]),
    "cake": ("#ff8fb4", "#e4618f", "#fff1d2", [(0, -0.17, 0.27, 0.12, 0, "#f3bd68"), (0, -0.06, 0.25, 0.075, 0, "#fff6e0"), (-0.13, -0.11, 0.05, 0.07, 0, "#fff6e0"), (0.04, -0.12, 0.05, 0.08, 0, "#fff6e0"), (0.16, -0.10, 0.045, 0.06, 0, "#fff6e0"),
                                               (0, 0.09, 0.04, 0.12, 0, "#5fc3e4"), (0, 0.27, 0.05, 0.08, 0, "#ffb02e")]),
    "turtle": ("#ffd15c", "#e8a52e", "#5f9f3c", [(0.24, 0.0, 0.11, 0.10, 0, "#6dbb4a"), (-0.17, -0.15, 0.13, 0.055, 0.5, "#6dbb4a"), (0.14, -0.17, 0.13, 0.055, -0.5, "#6dbb4a"), (-0.03, 0.02, 0.22, 0.17, 0, "#8a5a34"), (-0.03, 0.05, 0.12, 0.09, 0, "#b8824a"),
                                                 (0.27, 0.03, 0.025, 0.035, 0, "k")]),
}


def trophy(kind):
    import sea_things as T
    color, dark, rim, drops = FLAGS[kind]
    h = T.Heap()
    T.banner(h, color, dark, rim)
    for k, (along, up, a, b, roll, tone) in enumerate(drops):
        tone = {"w": "#ffffff", "k": "#26304a"}.get(tone, tone)
        t = (0.75 + along * 1.15) / 1.5
        h.set(T.lump((0.075 + 0.012 * k, a * 1.1, b * 1.1), tone, tone, 1, 10, 4, 0, low=-1), (0.10 * math.sin(t * 6.2) * t, 2.3 - 0.60 + up * 1.15, 0.04 + 1.5 * t), tilt=roll)
    T.save("trophy_" + kind, Trophy=h)


def sailor(make):
    C.nodes(make())
    C.save(make.__name__)


ALL = {"ghost": ghost, "cake": cake, "turtle": turtle, **{f.__name__: (lambda f=f: sailor(f)) for f in (crew_ghost, crew_mouse, crew_frog)}, **{"trophy_" + k: (lambda k=k: trophy(k)) for k in FLAGS}}

if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for one in names or ALL:
        C.reset()
        ALL[one]()
