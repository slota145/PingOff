"""Three funny rival ships (the lower row of docs/references/sea_new_rivals.jpg) with their sailors and flags:
tub      a bathtub on golden feet, full of foam, with a rubber duck (node Duck) and a cloud under the shower (node Foam0) -> rival_tub.glb, crew_hippo.glb, trophy_tub.glb
pumpkin  a pumpkin with leaves for sails -> rival_pumpkin.glb, crew_raccoon.glb, trophy_pumpkin.glb
shark    a submarine with the face of a shark; SpinZ0 = its propeller, SpinY0 = the head of the periscope -> rival_shark.glb, crew_mole.glb, trophy_shark.glb
Axes and parts: sea_hull.py and sea_rivals.py (y up, the bow towards +z, port = +x, y = 0 is the water), the sailors: sea_crew.py (Blender axes, front -Y).
Usage: tools/blender/build.sh "sea_rivals_3.py [tub pumpkin shark hippo raccoon mole flags]" """
import json
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kart_soft as K  # noqa: E402
import sea_crew as C  # noqa: E402
from football_keepers import cone, curve, ell, skin  # noqa: E402
from sea_hull import FOLDER, TAU, WALL, A, Hull, Mesh, ball, box, lathe, lin, mix, slab, smooth, steps, sweep, torus, tube, unit  # noqa: E402
from sea_rivals import BOOK, SIDE, Rival, flip  # noqa: E402

GOLD, GOLD_DARK, GOLD_LIGHT = "#e9b23c", "#a8701a", "#ffdf86"


# --- round hulls ---

def power(a, n):
    """cos and sin of a rounded rectangle."""
    c, s = math.cos(a), math.sin(a)
    return math.copysign(abs(c) ** (2 / n), c), math.copysign(abs(s) ** (2 / n), s)


class Round(Hull):
    """Seen from above a rounded shape: size(y) -> how wide and how long it is at that height (1 = the most), n: 2 = an ellipse, more = like a box."""

    def __init__(self, length, beam, sheer, keel, size, n):
        super().__init__(length, beam, sheer, keel)
        self.size, self.n = size, n

    def half(self, z, y):
        w, l = self.size(min(max(y, self.keel), self.high))
        q = abs(z) / max(l * self.length / 2, 0.01)
        return 0.0 if q >= 1 else self.beam / 2 * w * (1 - q ** self.n) ** (1 / self.n)

    def around(self, a, y=None):
        """A point of the edge: a = 0 is the stern, PI / 2 port, PI the bow. y: default the top of the side."""
        c, s = power(a, self.n)
        high = y
        if y is None:
            high = self.high
            for _ in range(4):
                high = self.top(-c * self.length / 2 * self.size(high)[1])
        w, l = self.size(high)
        return A((s * self.beam / 2 * w, high, -c * self.length / 2 * l))

    def edge(self, a0, a1, many, up=0.0, inside=0.0):
        """The edge from angle to angle."""
        out = []
        for a in np.linspace(a0, a1, many):
            p, q = self.around(a), self.around(a + 0.02) - self.around(a - 0.02)
            d = unit((q[2], 0, -q[0]))
            d = d if np.dot(d, (p[0], 0, p[2])) > 0 else -d
            out.append(p - d * inside + A((0, up, 0)))
        return out


class Toy(Rival):
    """What these three have in common."""
    blocks = ()     # nodes that stand in the way of those who walk

    def _tree(self, names, walls=False):
        return super()._tree([*names, *[b for b in self.blocks if b in self.nodes or b in self.more]], walls)

    def loft(self, rings, colors, name="Hull", closed=True, flat=False, turned=False, caps=(False, False)):
        """A skin over rings of points (all of the same number); colors: one, f(ring, number, point) for every point, or ("face", f(ring, number, middle)) for every face."""
        m, n = len(rings), len(rings[0])
        v = [p for r in rings for p in r]
        f = [(i * n + k, (i + 1) * n + k, (i + 1) * n + (k + 1) % n, i * n + (k + 1) % n) for i in range(m - 1) for k in range(n if closed else n - 1)]
        if isinstance(colors, tuple) and colors[0] == "face":
            c = [colors[1](q[0] // n, q[0] % n, np.mean([v[i] for i in q], 0)) for q in f]
        else:
            c = [colors(i // n, i % n, v[i]) for i in range(len(v))] if callable(colors) else [lin(colors)] * len(v)
        for on, i in zip(caps, (0, m - 1)):
            if on:
                f.append(tuple(range(i * n, i * n + n))[::1 if i == 0 else -1])
                if len(c) != len(v):
                    c.append(c[0 if i == 0 else -1])
        mesh = Mesh(v, [q[::-1] for q in f] if turned else f, c, flat)
        self.add(name, mesh)
        return mesh

    def boards(self, y, zs, half, board=0.62, color="deck", note=True):
        """A floor of boards along the ship; half(z) = how far it reaches to the side."""
        zs = list(zs)
        if note:
            self.decks.append((y, zs[0], zs[-1]))
        wall, m = [max(half(z), 0.0) for z in zs], len(zs)
        self.add("Hull", Mesh([(s * w, y - 0.03, z) for z, w in zip(zs, wall) for s in (-1, 1)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(m - 1)], self.color("deck_seam"), True))
        n = int(math.ceil(max(wall) / board))
        for k in range(-n, n):
            v, c, f = [], [], []
            tone, cut = self.vary(color, 0.08), self.rnd.randrange(1, max(m - 1, 2))
            for j, (z, w) in enumerate(zip(zs, wall)):
                a, b = min(max(k * board, -w), w), min(max((k + 1) * board - 0.05, -w), w)
                v += [(a, y, z), (b, y, z)]
                if j == cut:
                    tone = self.vary(color, 0.08)
                if j < m - 1:
                    c.append(tone)
                    f.append((2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1))
            keep = [i for i, q in enumerate(f) if abs(v[q[0]][0] - v[q[3]][0]) + abs(v[q[1]][0] - v[q[2]][0]) > 0.03]
            if keep:
                self.add("Hull", Mesh(v, [f[i] for i in keep], [c[i] for i in keep], True))

    def rim_gun(self, side, number, z, floor, size=1.0, out=0.75):
        """A cannon without a wagon: it lies in a golden fork on the edge. Node and spots like Ship.gun()."""
        name, s = "Gun%s%d" % ("L" if side > 0 else "R", number), size
        edge = self.hull.half(z, self.hull.top(z))
        top, long = self.hull.top(z) + 0.18, 1.62 * s
        x0, y = edge + out - long, top + 0.40 * s
        self.origin(name, (side * x0, floor, z))
        iron, dark = lin(self.color("iron")), lin(self.color("iron_dark"))
        m = [lathe([(0.0, -0.14), (0.09, -0.10), (0.06, 0.0), (0.24, 0.06), (0.30, 0.26), (0.27, 0.42), (0.225, 0.46), (0.20, 1.20), (0.29, 1.27), (0.29, 1.44), (0.19, 1.48)], (0, 0, 0),
                   [dark, iron, dark, iron, iron * 1.2, iron, dark, iron * 1.1, iron * 1.2, iron * 1.1, dark], (1, 0, 0), 10, False)]
        m[0].v = m[0].v * s + A((0.14 * s, y - floor, 0))
        m.append(Mesh([A((0.14 * s + 1.475 * s, y - floor + 0.195 * s * math.cos(a), 0.195 * s * math.sin(a))) for a in np.linspace(0, TAU, 11)[:-1]], [tuple(range(10))[::-1]], self.color("bore")))
        if np.cross(m[1].v[1] - m[1].v[0], m[1].v[2] - m[1].v[0])[0] > 0:
            m[1].f = [m[1].f[0][::-1]]
        x = edge - 0.02 - x0
        m += [ball((0.34 * s, 0.17, 0.34 * s), (x, top - floor - 0.02, 0), GOLD, 8, 4, GOLD_DARK)]
        for q in (-1, 1):
            m.append(tube([(x, top - floor, q * 0.18 * s), (x, top - floor + 0.2 * s, q * 0.30 * s), (x, y - floor + 0.06 * s, q * 0.27 * s)], [0.10 * s, 0.10 * s, 0.08 * s], [lin(GOLD_DARK), lin(GOLD), lin(GOLD_LIGHT)], 6))
        for q in m:
            if side < 0:
                q.mirror()
            q.move((side * x0, floor, z))
        self.add(name, *m)
        self.ports[side].append([side * (edge + out), y, z])
        self.gunners[side].append([side * (x0 - 0.62), floor, z, side * SIDE])

    def soft3(self, name, heap, at, yaw=0.0, size=1.0, tilt=0.0):
        """A soft thing made in its own axes (front -Y) set down on the ship."""
        self.soft(name, K.Heap().set(heap, tuple(at), yaw, size, tilt=tilt))

    snowy = 99.0    # no lumps of snow on the side in front of this

    def splat(self, z, y, size, side, seed=0):
        return super().splat(z if z < self.snowy else z - 6.5, y, size, side, seed)

    def rivets(self, points, r=0.065, color=GOLD_LIGHT, out=None):
        for p in points:
            self.add("Hull", ball(r, p, color, 5, 3))

    def done(self, crew, helm, **more):
        """crew: [(x, z, yaw)]; the order of the book stays as it is."""
        self.finish({"helm": helm, "crew": [[x, 0.0, z, yaw] for x, z, yaw in crew]}, BOOK, self.name)
        book = os.path.join(FOLDER, BOOK)
        data = json.load(open(book))
        data[self.name].update({"beam": round(self.wide, 2), **more})
        with open(book, "w") as f:
            f.write("{\n" + ",\n".join("%s: %s" % (json.dumps(k), json.dumps(v, separators=(",", ":"))) for k, v in data.items()) + "\n}\n")


def dome(at, r, high, rnd, low="#8fbfe8", top="#ffffff", around=8):
    """Half a soap bubble: foam is made of many."""
    v, c, n, a0 = [], [], [], rnd.uniform(0, 1)
    for b, k in ((0.0, 0.0), (0.42, 0.50), (0.92, 0.95)):
        for i in range(around):
            a = TAU * (i + a0) / around
            d = A((math.cos(b) * math.cos(a), math.sin(b), math.cos(b) * math.sin(a)))
            v.append(A(at, float) + d * A((r, high, r)))
            n.append(unit(d * A((1, r / high, 1)) + A((0, 0.25, 0))))
            c.append(mix(low, top, k))
    v.append(A(at, float) + A((0, high, 0)))
    n.append(A((0, 1.0, 0)))
    c.append(lin(top))
    f = [(i * around + k, (i + 1) * around + k, (i + 1) * around + (k + 1) % around, i * around + (k + 1) % around) for i in range(2) for k in range(around)]
    f += [(2 * around + k, 3 * around, 2 * around + (k + 1) % around) for k in range(around)]
    return Mesh(v, f, c, n=n)


def cloud(at, balls, low="#93c2ea"):
    """Balls of foam round a place."""
    return [ball(r, A(at, float) + A((x, y, z)), "#ffffff", 9, 6, low) for x, y, z, r in balls]


# --- the bathtub ---

def duck():
    """A rubber duck, 1.44 high, sitting on z = 0."""
    yellow = "#ffc414"
    body = C.melt(0.16, ell((0, 0.04, 0.42), (0.53, 0.68, 0.44)), cone((0, 0.46, 0.50), (0, 0.84, 0.86), 0.27, 0.05), cone((0, -0.24, 0.62), (0, -0.31, 0.95), 0.33, 0.28))
    body = C.melt(0.05, body, ell((0, -0.33, 1.08), (0.375, 0.375, 0.36)))
    wings = [C.melt(0.10, ell((s * 0.49, 0.03, 0.50), (0.12, 0.33, 0.21), C.turn(rx=0.18)), cone((s * 0.52, 0.18, 0.54), (s * 0.53, 0.38, 0.66), 0.12, 0.07)) for s in (-1, 1)]
    f = C.melt(0.03, body, *wings)
    h = K.Heap().pieces(skin(f, (-0.8, -0.85, -0.1), (0.8, 1.0, 1.55), 0.055, 820, yellow), field=f, soft=[((s * 0.27, -0.60, 0.98), (0.09, 0.12, 0.07), "#ff9d3c") for s in (-1, 1)])
    for s in (-1, 1):     # feathers drawn on the wings
        for k in (0, 1):
            h.pieces(K.rope([(s * 0.66, 0.16 + 0.10 * k, 0.47 + 0.05 * k), (s * 0.675, 0.26 + 0.09 * k, 0.50 + 0.07 * k), (s * 0.655, 0.34 + 0.07 * k, 0.56 + 0.08 * k)], [0.008, 0.016, 0.006], "#d99a12", 5, 4, (0, 0, 1)))
    up = C.melt(0.05, ell((0, -0.74, 1.045), (0.19, 0.20, 0.055)), ell((0, -0.68, 1.08), (0.11, 0.13, 0.07)))
    low = ell((0, -0.70, 0.965), (0.145, 0.155, 0.05))
    h.pieces(skin(up, (-0.3, -1.0, 0.9), (0.3, -0.4, 1.2), 0.035, 170, "#ff8a1e"), field=up).pieces(skin(low, (-0.3, -0.95, 0.85), (0.3, -0.45, 1.08), 0.035, 90, "#e8641a"), field=low)
    C.eyes(f, 0.185, 1.20, 0.062, h, tall=1.3, front=0.45)
    return h


def paw():
    """A golden foot of a bathtub: a shell above, a lion's paw below; its back is at +Y, it stands on z = 0."""
    parts = [ell((0, 0.02, 1.34), (0.19, 0.15, 0.46))] + [ell((s * 0.27, 0.03, 1.22), (0.16, 0.14, 0.40), C.turn(ry=s * 0.50)) for s in (-1, 1)] + [ell((s * 0.42, 0.05, 1.00), (0.13, 0.12, 0.28), C.turn(ry=s * 1.0)) for s in (-1, 1)]
    f = C.melt(0.05, *parts)
    f = C.melt(0.14, f, cone((0, 0.0, 1.0), (0, -0.20, 0.35), 0.27, 0.20), ell((0, -0.34, 0.16), (0.32, 0.34, 0.18)))
    f = C.melt(0.04, f, *[ell((x, -0.60 + 0.9 * abs(x) ** 1.5, 0.12), (0.125, 0.17, 0.125)) for x in (-0.25, 0.0, 0.25)])
    return K.Heap().pieces(skin(f, (-0.75, -0.95, -0.1), (0.75, 0.4, 1.95), 0.065, 420, GOLD, [(lambda p: 0.0 - p[:, 1] - 0.13, GOLD)]), field=f)


def tub():
    """15 m: a white bathtub full of foam."""
    def size(y):
        t = min(max((y + 1.0) / 4.35, 0.0), 1.25)
        r = (1 - (1 - min(t / 0.72, 1)) ** 2.3) ** 0.5
        return r * (0.80 + 0.20 * t ** 1.5), r ** 0.9 * (0.83 + 0.17 * t ** 1.5)
    foam, back, wall = 2.5, 2.97, -2.7
    hull = Round(14.5, 7.0, [(-7.3, 4.05), (-5.6, 3.95), (-0.5, 3.38), (3.5, 3.32), (7.3, 3.45)], -1.0, size, 2.5)
    s = Toy("rival_tub", hull, {"trim": "#b9743f", "trim_dark": "#87502a", "wood": "#a9683a", "wood_dark": "#77462a", "deck": "#cd9156", "deck_seam": "#7d4c2b", "iron": "#8b9bb5", "iron_dark": "#566580", "steel": "#b9c6d8"})
    s.wide = 7.5
    s.blocks = ("Duck",)
    white, shade = "#fbfdff", "#a9c3df"
    # outside, the rolled edge, inside
    n = 44
    rows = (0.0, 0.03, 0.09, 0.18, 0.30, 0.45, 0.62, 0.80, 0.94, 1.0)
    rings = []
    for t in rows:
        ring = []
        for k in range(n):
            top = hull.around(TAU * k / n)[1]
            ring.append(hull.around(TAU * k / n, hull.keel + (top - hull.keel) * max(t, 0.004)))
        rings.append(ring)

    def china(i, k, p):
        shine = math.exp(-((p[2] - 3.2) / 0.9) ** 2 - ((p[1] - 1.45) / 0.55) ** 2) + 0.7 * math.exp(-((p[2] - 1.7) / 0.35) ** 2 - ((p[1] - 1.5) / 0.5) ** 2)
        return mix(shade, white, 0.25 + 0.62 * float(smooth(-0.4, 2.6, p[1])) + 0.5 * shine)
    s.loft(rings, china, caps=(True, False))
    edge = hull.edge(0, TAU, n + 1)[:-1]
    s.add("Hull", sweep(edge, [(0.27 * math.cos(a) * 1.1 - 0.06, 0.06 + 0.20 * math.sin(a)) for a in np.linspace(0, TAU, 9)[:-1]], lambda k, p: mix(shade, white, (0.75, 0.97, 1, 1, 0.85, 0.55, 0.3, 0.45)[k]), closed=True))
    inner = [[p * A((0.965, 1, 0.98)) for p in edge], [A((q[0] * 0.95, foam - 0.2, q[2] * 0.97)) for q in (hull.around(TAU * k / n, foam - 0.2) for k in range(n))]]
    s.loft(inner, lambda i, k, p: lin("#eef4fb") if i == 0 else lin("#bcd2ea"))
    s.rails.append((A(hull.edge(0, math.pi, 14, 0.24)), 0.42))
    # feet
    foot = paw()
    for z in (4.35, -4.55):
        for side in (1, -1):
            p, m = hull.skin(z, 1.15, side)
            s.soft3("Hull", foot, p * A((1, 0, 1)) + A((0, -0.28, 0)) - unit((m[0], 0, m[2])) * 0.06, math.atan2(m[0], m[2]), 1.12)
    # foam: one can walk on it
    rnd = random.Random(11)
    s.decks.append((foam, -2.4, 4.4))
    zs = np.linspace(wall - 0.1, 5.9, 14)
    s.add("Hull", Mesh([(q * hull.half(z, foam) * 0.93, foam - 0.02, z) for z in zs for q in (-1, 1)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(13)], "#9cc8ee"))
    spots = []
    for _ in range(4000):
        x, z = rnd.uniform(-3.3, 3.3), rnd.uniform(-2.5, 6.7)
        w = 0.0
        for q in np.arange(0.1, 1.3, 0.1):      # how far it is to the wall
            if all(hull.half(z + (q + 0.26) * math.sin(a), foam - 0.05) - 0.24 > abs(x + q * math.cos(a)) for a in np.linspace(0, TAU, 9)[:-1]):
                w = q
            else:
                break
        if w > 0.05 and all((x - a) ** 2 + (z - b) ** 2 > 0.62 ** 2 for a, b, _ in spots):
            spots.append((x, z, w))
    for x, z, w in spots:
        if w < 0.55:    # thick along the walls
            r = min(rnd.uniform(0.42, 0.60), w + 0.18)
            s.add("Hull", dome((x, foam - 0.05, z), r, r * rnd.uniform(0.85, 1.25), rnd))
        else:
            s.add("Hull", dome((x, foam - 0.05, z), min(rnd.uniform(0.58, 0.80), w + 0.12), rnd.uniform(0.12, 0.24), rnd, "#a3cbee"))
    for a in (1.95, 2.02, -2.42, -1.12):      # it runs over the edge
        p = hull.around(a)
        d = unit((p[0], 0, p[2]))
        for o, y, r in ((-0.35, 0.15, 0.48), (0.18, 0.12, 0.42), (0.34, -0.28, 0.33), (0.22, -0.62, 0.20)):
            t = unit((-d[2], 0, d[0])) * rnd.uniform(-0.2, 0.2)
            s.add("Hull", ball(r, p + d * o + t + A((0, y, 0)), "#ffffff", 8, 5, "#93c2ea"))
    # the wooden deck behind
    za = -math.cos(0.12) * 7.0
    zs = [za, -6.75, -6.4, -5.9, -5.2, -4.3, -3.4, wall]
    s.boards(back, zs, lambda z: hull.half(z, back) - 0.10, 0.60)
    w = hull.half(wall, back - 0.7) - 0.12
    s.add("Hull", box((2 * w, 0.6, 0.06), (0, back - 0.38, wall - 0.02), s.color("wood_dark")))
    for k in range(6):
        x0, x1 = -w + 2 * w * k / 6, -w + 2 * w * (k + 1) / 6
        s.add("Hull", box((x1 - x0 - 0.04, 0.62, 0.10), ((x0 + x1) / 2, back - 0.36, wall + 0.02), s.vary("wood"), s.color("trim")))
    s.add("Hull", box((2 * w, 0.14, 0.24), (0, back - 0.05, wall + 0.06), s.color("trim")), box((2.9, 0.10, 0.44), (-1.55, back - 0.20, wall + 0.34), s.color("wood"), s.color("deck")))
    path = hull.edge(-1.03, 1.03, 13, 0.20, 0.02)
    s.posts(path, 0.62, 0.55, "wood", "trim", 0.30)
    helm = s.wheel(-4.35, back, 0.50)
    # the shower
    steel, dark, light = lin(s.color("steel")), lin("#8496b0"), lin("#e8f0fa")
    z0, high, r = -2.28, 11.5, 1.45
    arc = [(0, high + r * math.sin(a), z0 + r - r * math.cos(a)) for a in np.linspace(0, 2.55, 9)]
    pipe = [(0, foam - 0.1, z0), (0, 5.0, z0), (0, 8.0, z0)] + arc
    s.add("Hull", tube(pipe, 0.20, [steel, light, steel] + [light if k in (3, 4, 5) else steel for k in range(9)], 10))
    s.add("Hull", lathe([(0.42, 0), (0.42, 0.10), (0.26, 0.20), (0.22, 0.34)], (0, foam, z0), [dark, light, steel, dark], around=10, closed=False))
    y = 5.4     # the tap
    s.add("Hull", lathe([(0.21, -0.42), (0.31, -0.38), (0.31, -0.22), (0.27, -0.18), (0.27, 0.18), (0.31, 0.22), (0.31, 0.38), (0.21, 0.42)], (0, y, z0), [dark, light, steel, dark, steel, dark, light, steel], around=10, closed=False))
    for q in (-1, 1):
        s.add("Hull", tube([(q * 0.2, y, z0), (q * 0.66, y, z0)], 0.13, steel, 8), ball(0.17, (q * 0.70, y, z0), light, 8, 5), tube([(q * 0.72, y - 0.44, z0), (q * 0.72, y, z0), (q * 0.72, y + 0.44, z0)], [0.10, 0.07, 0.10], light, 6),
              ball(0.085, (q * 0.86, y, z0), "#e8483c" if q > 0 else "#3f8fe0", 6, 4))
    e, d = A(arc[-1]), unit(A(arc[-1]) - A(arc[-2]))
    s.add("Hull", lathe([(0.26, -0.15), (0.28, 0.02), (0.20, 0.10), (0.34, 0.26), (0.78, 0.50), (0.98, 0.78), (1.0, 0.94), (0.92, 0.97), (0.0, 0.92)], e, [dark, light, dark, steel, light, steel, light, dark, lin("#a8b6ca")], d, 16, False))
    a = unit(np.cross(d, (1, 0, 0)))
    for rr, many in ((0.35, 5), (0.68, 9)):
        for k in range(many):
            o = e + d * 0.955 + (A((1.0, 0, 0)) * math.cos(TAU * k / many) + a * math.sin(TAU * k / many)) * rr
            s.add("Hull", ball((0.065, 0.065, 0.065), o, "#50607c", 5, 3))
    # warm water and the cloud of foam under it (node Foam0, may bob)
    mid = e + d * 1.0 + A((0, -1.75, 0.45))
    s.origin("Foam0", mid)
    s.add("Foam0", *cloud(mid, [(0, 0, 0, 0.78), (0.62, 0.10, 0.10, 0.52), (-0.60, 0.05, 0.20, 0.55), (0.25, 0.42, -0.35, 0.50), (-0.30, 0.45, 0.10, 0.48), (0.30, -0.30, 0.55, 0.48), (-0.35, -0.35, -0.35, 0.50), (0.05, -0.62, 0.05, 0.42), (0.45, -0.30, -0.45, 0.42), (-0.20, 0.0, 0.68, 0.42)]))
    for k in range(9):
        t = TAU * k / 9
        o = A((math.cos(t), 0, math.sin(t)))
        s.add("Foam0", tube([e + d * 0.95 + (o[0] * A((1.0, 0, 0)) + o[2] * a) * 0.55, mid + o * 0.5 + A((0, 0.35, 0))], [0.035, 0.05], "#bfe4fb", 3, False))
    for x, y, z, r in ((1.35, 0.3, 0.5, 0.20), (-1.25, -0.6, 0.7, 0.15), (0.75, -1.05, 0.9, 0.24), (-0.5, -1.15, 0.2, 0.13), (1.0, -0.7, -0.6, 0.11)):     # bubbles
        o = mid + A((x, y, z))
        s.add("Foam0", ball(r, o, "#d8f0ff", 8, 6, "#8fc4ee"), ball((r * 0.30, r * 0.36, r * 0.16), o + A((-0.35, 0.50, 0.70)) * r, "#ffffff", 5, 4))
    s.rails.append((A([p + A((0, 0.18, 0)) for p in arc[2:8]]), 0.36))
    # the duck at the bow
    o = A((0, 2.95, 5.85))
    s.origin("Duck", o)
    s.soft3("Duck", duck(), o, 0, 1.85)
    for side in (1, -1):
        for k, z in enumerate((2.0, -0.7)):
            s.rim_gun(side, k, z, foam, 1.05)
    s.snow(3)
    s.done([(1.3, 3.0, 0.4), (-1.4, 2.6, -0.5), (1.7, 0.6, 0.9), (-1.7, -0.4, -1.1), (1.0, -5.3, 0.4)], helm, length=15.0, wake=[1.5, 2.5, 1.5])


# --- the pumpkin ---

GREEN, GREEN_DARK, GREEN_LIGHT = "#62a835", "#3a7524", "#a3cf5e"


def spiral(at, r, turns, side, ahead, start=0.0):
    """A curl at the end of a vine, in the plane of two directions."""
    out = []
    for t in np.linspace(0, 1, int(7 * turns) + 3):
        a = start + t * turns * TAU
        q = r * (1 - 0.80 * t)
        out.append(A(at, float) + A(side, float) * q * math.cos(a) + A(ahead, float) * q * math.sin(a))
    return out


def vine(s, points, curl=None, r=0.085, name="Hull", count=None, thin=0.45):
    pts = curve(points, count or len(points) * 2)
    if curl is not None:
        pts = A([*pts, *curl])
    k = np.linspace(0, 1, len(pts))
    s.add(name, tube(pts, list(r * (1 - (1 - thin) * k)), [mix(GREEN_DARK, GREEN, 0.3 + 0.5 * (i % 2)) for i in range(len(pts))], 5))


def leaf_grid(corner, rows, cols):
    """Points of a leaf (corner(u -1..1, v 0..1)) and the same surface as it is drawn, with its flat pieces."""
    us, vs = np.linspace(-1, 1, cols + 1), np.linspace(0, 1, rows + 1)
    grid = A([[corner(u, v) for u in us] for v in vs])

    def shape(u, v):
        u, v = min(max(u, -1.0), 1.0), min(max(v, 0.0), 1.0)
        x, y = (u + 1) / 2 * cols, v * rows
        i, j = min(int(x), cols - 1), min(int(y), rows - 1)
        a, b = x - i, y - j
        p00, p10, p01, p11 = grid[j, i], grid[j, i + 1], grid[j + 1, i], grid[j + 1, i + 1]
        return p00 + (p11 - p01) * a + (p01 - p00) * b if b > a else p00 + (p10 - p00) * a + (p11 - p10) * b
    return us, vs, grid, shape


def leaf_sail(s, name, o, corner, rows, cols, veins, tone):
    """A sail made of a leaf with its veins on both sides."""
    us, vs, grid, shape = leaf_grid(corner, rows, cols)
    v, c = [], []
    for j, q in enumerate(vs):
        for i, u in enumerate(us):
            v.append(o + grid[j, i])
            c.append(tone(u, q))
    m = cols + 1
    f = [(j * m + i, (j + 1) * m + i, (j + 1) * m + i + 1, j * m + i + 1) for j in range(rows) for i in range(cols)]
    s.add(name, Mesh(v, f, c), kind="both")
    for line, wide in veins:
        line = [A(p) for p in line]
        pts = [line[0] + (line[-1] - line[0]) * t + (A(line[1]) - (line[0] + line[-1]) / 2) * 4 * t * (1 - t) * (len(line) > 2) for t in np.linspace(0, 1, 9)]
        s.decal(name, shape, o, [pts], GREEN_LIGHT, wide, (1.0, 0.35))
    return shape


def pumpkin():
    """14 m: a pumpkin that learned to sail."""
    def size(y):
        if y < 1.05:
            w = max(1 - ((1.05 - y) / 3.15) ** 2.5, 0.0) ** (1 / 2.3)
        else:
            w = 1 - 0.055 * ((y - 1.05) / 1.9) ** 2
        return w, w
    main, back, wall = 2.3, 3.35, -2.5
    hull = Round(13.4, 7.9, [(-6.7, 3.85), (-2.5, 3.85), (-1.2, 2.85), (3.0, 2.85), (6.7, 3.1)], -2.1, size, 2.25)
    s = Toy("rival_pumpkin", hull, {"trim": "#a5693c", "trim_dark": "#75452a", "wood": "#9a6038", "wood_dark": "#6b3f26", "deck": "#c48a54", "deck_seam": "#774a2c", "mast": "#8d5a38", "rope": "#d8b37a", "inside": "#9a6038", "iron": "#7f8798", "iron_dark": "#454a58", "flag": "#f08a24"})
    s.wide = 8.0
    ribs, per = 18, 4
    n = ribs * per
    rows = (0.0, 0.05, 0.14, 0.26, 0.40, 0.54, 0.68, 0.82, 0.94, 1.0)
    deep = {0: 0.105, 1: 0.022, 2: 0.0, 3: 0.022}
    rings = []
    for t in rows:
        ring = []
        for k in range(n):
            a = TAU * (k + 0.5 * per) / n
            y = hull.keel + (hull.around(a)[1] - hull.keel) * max(t, 0.005)
            p = hull.around(a, y)
            # where the decks are behind it the grooves are flat, or the boards would look out of them
            flat = float(smooth(1.6, 2.25, y)) * float(smooth(-3.6, -2.7, p[2])) + float(smooth(2.7, 3.25, y)) * float(smooth(-2.7, -3.6, p[2]))
            ring.append(p * (A((1, 1, 1)) - A((1, 0, 1)) * deep[k % per] * (1 - 0.82 * flat)))
        rings.append(ring)

    def peel(i, k, p):
        c = mix("#ff9a24", "#cf5a10", (0.95, 0.24, 0.0, 0.24)[k % per])
        return mix("#b84a12", c, 0.35 + 0.65 * float(smooth(-1.0, 1.3, p[1]))) * (1.06 if k % per == 2 and i == 6 else 1.0)
    s.loft(rings, peel, caps=(True, False))
    # a belt of wood round its upper edge, the walls inside
    a_step = [a for a in np.linspace(0, math.pi, 120) if -2.9 < hull.around(a)[2] < -0.9]
    angles = sorted(set(np.round(np.concatenate([np.linspace(0, math.pi, 17), np.linspace(a_step[0], a_step[-1], 6)]), 3)))
    angles = [a for i, a in enumerate(angles) if i == 0 or a - angles[i - 1] > 0.03]
    port = [hull.edge(a, a, 1)[0] for a in angles]
    path = port + [p * A((-1, 1, 1)) for p in port[-2:0:-1]]
    dark, light = lin(s.color("trim_dark")), lin(s.color("trim"))
    belt = sweep(path, [(0.15, -0.60), (0.20, -0.48), (0.20, -0.02), (0.13, 0.10), (-0.20, 0.10), (-0.24, 0.02), (-0.24, -0.20)], lambda k, p: (light, light, light, light * 1.12, light * 1.12, light, dark)[k], closed=True)
    out = belt.v.reshape(-1, 7, 3)
    if np.linalg.norm(out[9, 0, [0, 2]]) < np.linalg.norm(out[9, 6, [0, 2]]):      # the other way round
        belt = sweep(path, [(-x, y) for x, y in [(0.15, -0.60), (0.20, -0.48), (0.20, -0.02), (0.13, 0.10), (-0.20, 0.10), (-0.24, 0.02), (-0.24, -0.20)]], lambda k, p: (dark, light, light, light * 1.12, light * 1.12, light, dark)[k], closed=True)
    s.add("Hull", belt)
    s.rails.append((A([p + A((0, 0.08, 0)) for p in port]), 0.42))
    walls = [[p * A((0.985, 1, 0.985)) for p in path], [A((p[0] * 0.97, (main if p[2] > wall - 0.3 else back) - 0.05, p[2] * 0.97)) for p in path]]
    s.loft(walls, lambda i, k, p: lin(s.color("inside")) * (1.0 if i == 0 else 0.72))
    wide = lambda y: lambda z: hull.half(z, y + 0.3) - 0.16  # noqa: E731
    far = hull.around(math.pi, main)[2]
    s.boards(main, [wall, -1.2, 0.3, 1.8, 3.2, 4.3, 5.1, 5.7, far - 0.22], wide(main))
    s.boards(back, [-hull.around(0.0, back)[2] * -1 + 0.22, -5.6, -5.1, -4.3, -3.4, wall], wide(back))
    s.bulkhead(wall, main, back, board=0.7)
    s.stairs(1.9, wall, wall + 1.5, main, back, 1.35)
    s.keep_free = [(wall, wall + 1.8, main)]
    s.posts([(-2.9, back, wall + 0.02), (1.0, back, wall + 0.02)], 0.62, 0.62)
    s.posts([p + A((0, 0.08, 0)) for p in hull.edge(-1.16, 1.16, 15, 0, 0.02)], 0.60, 0.62, "wood", "trim", 0.28)
    for side in (1, -1):
        s.posts([p * A((side, 1, 1)) + A((0, 0.08, 0)) for p in hull.edge(1.72, 2.92, 9, 0, 0.02)], 0.52, 0.62, "wood", "trim", 0.28)
    helm = s.wheel(-3.75, back, 0.48)
    # the mast: a trunk, sawn off
    z = 0.75
    trunk = [(0.0, main, z), (0.05, 4.6, z), (-0.06, 7.2, z + 0.04), (0.04, 9.6, z), (0.0, 12.0, z - 0.05), (0.10, 12.9, z - 0.08)]
    bark = lin(s.color("mast"))
    s.add("Hull", tube(trunk, [0.40, 0.33, 0.30, 0.29, 0.31, 0.35], [bark * k for k in (0.8, 1.05, 0.92, 1.05, 0.95, 1.1)], 9, False))
    for r, c, u in ((0.35, "#e0b07c", 0.0), (0.22, "#b98150", 0.015), (0.11, "#e0b07c", 0.03)):
        s.add("Hull", lathe([(r, 0), (0, 0.01)], A(trunk[-1]) + A((0, u, 0)), c, (0.1, 1, 0), 9, False))
    s.add("Hull", torus((0, main + 0.10, z), 0.44, 0.13, s.color("rope"), (0, 1, 0), 10, 5), torus((0, main + 0.32, z), 0.42, 0.11, s.color("rope"), (0, 1, 0), 10, 5))
    for y in (11.0, 11.22, 11.44):
        s.add("Hull", torus((0.02, y, z - 0.03), 0.33, 0.09, s.color("rope"), (0.05, 1, 0.1 * (y - 11.2)), 9, 4))
    s.yard(10.55, z + 0.42, 6.6, 0.17)
    for x in (-2.65, 0.0, 2.65):    # tied on with green stalks
        s.add("Hull", torus((x, 10.52, z + 0.42), 0.23, 0.075, GREEN, (1, 0.15, 0), 9, 5))
    o = A((0, 10.35, z + 0.44))
    s.origin("Sail0", o)
    table_v, table_w = (0, 0.07, 0.16, 0.30, 0.45, 0.60, 0.74, 0.86, 0.94, 1.0), (2.35, 2.62, 2.86, 3.0, 2.84, 2.42, 1.80, 1.05, 0.48, 0.02)

    def big(u, v):
        row = int(round(v * 15))
        jag = (0.13 if row % 2 else -0.08) * (0 < row < 15) * abs(u) ** 6
        w = float(np.interp(v, table_v, table_w)) + jag * (1 if v < 0.85 else 0.5)
        hang = -0.42 * math.sin(math.pi * 2 * abs(u) ** 1.1) ** 2 * (1 - v) ** 3 if abs(u) < 1 else 0
        y = -5.45 * v + hang + 0.55 * abs(u) ** 2 * math.sin(math.pi * min(v * 1.1, 1)) - 0.05 * jag
        return A((u * w, y, 0.10 + 1.15 * math.sin(math.pi * min(v, 1) ** 0.8) ** 0.8 * (1 - 0.55 * u * u) + 0.12 * (1 - abs(u)) ** 3 * (v < 0.99)))
    veins = [([(0, 0.0), (0, 0.99)], 0.040)]
    for v0, reach, drop in ((0.05, 0.84, 0.10), (0.20, 0.86, 0.16), (0.37, 0.84, 0.18), (0.54, 0.80, 0.17), (0.70, 0.70, 0.14)):
        for q in (-1, 1):
            veins.append(([(0, v0), (q * reach * 0.5, v0 + drop * 0.72), (q * reach, v0 + drop)], 0.020))
            veins.append(([(q * reach * 0.45, v0 + drop * 0.62), (q * reach * 0.62, v0 + drop * 0.72 + 0.07)], 0.010))
    leaf_sail(s, "Sail0", o, big, 15, 8, veins, lambda u, v: mix("#356f22", "#66a93a", 0.55 + 0.45 * math.cos(u * 2.2) * (1 - 0.25 * v) + 0.25 * v))
    # the small leaf in front: it hangs on the rope to the bowsprit; its own z points to the side
    a, b, c = A((0, 9.0, 1.75)), A((0, 4.55, 7.9)), A((0, 3.95, 3.3))
    s.origin("Sail1", a, SIDE)

    def small(u, v):
        k = (u + 1) / 2
        row = int(round(v * 11))
        front, rear = a + (b - a) * v, a + (c - a) * v
        rear = rear + A((0, 0, -0.55 * math.sin(math.pi * v) - (0.16 if row % 2 else -0.04) * (0 < row < 11)))
        p = front + (rear - front) * k
        low = A((0, 0.55 * math.sin(math.pi * k) * v ** 4 + (0.18 if int(round(k * 8)) % 2 else 0) * v ** 12, 0))
        return p + low + A((0.55 * math.sin(math.pi * k) * math.sin(math.pi * (0.08 + 0.84 * v)), 0, 0)) - a
    veins = [([(-0.3, 0.0), (0.0, 0.97)], 0.045)]
    for v0 in (0.22, 0.42, 0.62):
        veins += [([(-0.27 + 0.3 * v0, v0), (0.35, v0 + 0.16), (0.85, v0 + 0.20)], 0.022), ([(-0.27 + 0.3 * v0, v0), (-0.55, v0 + 0.13), (-0.85, v0 + 0.16)], 0.020)]
    leaf_sail(s, "Sail1", a, small, 11, 8, veins, lambda u, v: mix("#356f22", "#5fa136", 0.50 + 0.45 * math.cos(u * 2.0) + 0.1 * v))
    s.flag("Flag0", (0.05, 12.75, z - 0.35), 1.5, 0.7)
    # bow
    s.bowsprit((0, 2.75, 5.3), (0, 4.45, 9.0), 0.30)
    e = unit(A((0, 1.7, 3.7)))
    for r, c_, u in ((0.215, "#e0b07c", 0.24), (0.12, "#b98150", 0.25)):
        s.add("Hull", lathe([(r, 0.0), (0.0, 0.02)], A((0, 4.45, 9.0)) + e * u, c_, e, 9, False))
    ys = (3.45, 3.1, 2.5, 1.7, 0.9, 0.2)
    s.add("Hull", tube([(0, y, hull.around(math.pi, min(y, 3.1))[2] + 0.06 + (0.28 if y > 3.3 else 0)) for y in ys], [0.30, 0.36, 0.33, 0.26, 0.17, 0.05], [bark * k for k in (1.1, 0.95, 1.05, 0.9, 1.0, 0.85)], 8))
    s.rope((0, 11.2, z + 0.2), (0, 4.75, 8.5), r=0.05)
    for q in (-1, 1):
        s.rope((q * 0.1, 11.2, z), (q * 3.75, 3.0, -1.0), r=0.045)
        s.rope((q * 3.1, 10.6, z + 0.42), (q * 0.1, 11.3, z), r=0.04)
    # vines
    r = lambda p: A(p, float)  # noqa: E731
    vine(s, [(0.05, 12.2, z - 0.3), (-0.5, 12.9, z + 0.1), (-0.95, 12.85, z + 0.3)], spiral((-1.45, 13.15, z + 0.3), 0.45, 1.5, (1, 0, 0), (0, -1, 0), 0.6), 0.08, count=7)
    for zz in (7.6, 7.85, 8.35):
        t = (zz - 5.3) / 3.7
        s.add("Hull", torus((0, 2.75 + 1.7 * t, zz), 0.30, 0.075, GREEN if zz < 8 else GREEN_DARK, (0, 0.5, 1), 9, 4))
    vine(s, [(0.28, 4.25, 8.35), (0.35, 3.2, 8.35), (0.30, 2.55, 7.9), (0.28, 3.2, 7.4), (0.30, 3.75, 7.3)], None, 0.075, count=10, thin=0.8)
    for side in (1, -1):
        def on(a, y, out=0.12):
            p = hull.around(a, y)
            return (p + unit((p[0], 0, p[2])) * out) * A((side, 1, 1))
        a0 = 2.82 if side > 0 else 2.90
        pts = [r((side * 0.25, 3.2, 6.75)), on(a0, 2.35), on(a0 - 0.30, 1.75), on(a0 - 0.62, 1.75), on(a0 - 0.88, 2.25), on(a0 - 1.02, 2.9, 0.26), on(a0 - 1.06, 3.15, 0.1)]
        vine(s, pts, None, 0.10, count=18, thin=0.7)
        for aa, yy, rr in ((a0 - 0.42, 1.25, 0.30), (a0 - 0.74, 1.35, 0.25)):
            p, d = on(aa, yy), on(aa - 0.05, yy) - on(aa, yy)
            vine(s, [on(aa + 0.06, 1.74), on(aa + 0.02, 1.70)], spiral(p, rr, 1.3, (0, 1, 0), unit(d), 0.1), 0.065, count=2)
        for aa, l in ((0.62, 1.5), (0.95, 1.15)):     # hanging from the stern
            p, d = on(aa, 2.95 - l, 0.13), unit(on(aa + 0.05, 2.5) - on(aa, 2.5))
            vine(s, [on(aa + 0.02, 3.95, 0.28), on(aa + 0.05, 3.5, 0.26), on(aa - 0.03, 3.4 - l * 0.5, 0.14)], spiral(p, 0.26, 1.4, (0, 1, 0), d * (1 if aa < 0.8 else -1), 0.1), 0.07, count=7)
            for up, turn_, big_ in ((0.10, 0.5, 1.15), (-0.35, -0.6, 0.85)):     # leaves on it
                q = on(aa - 0.03, 3.4 - l * 0.5 + up, 0.20)
                m = unit(q * A((1, 0, 1)))
                w = np.cross((0, 1, 0), m)
                outline = [(0, 0.0), (0.16, 0.10), (0.34, 0.02), (0.30, -0.16), (0.36, -0.30), (0.18, -0.40), (0.0, -0.62), (-0.18, -0.40), (-0.36, -0.30), (-0.30, -0.16), (-0.34, 0.02), (-0.16, 0.10)]
                c_, s_ = math.cos(turn_) * big_, math.sin(turn_) * big_
                pts = [q + w * (x * c_ - y * s_) + A((0, x * s_ + y * c_, 0)) + m * g for x, y, g in [(0, -0.2, 0.10)] + [(x, y, 0.02 * (-1) ** i) for i, (x, y) in enumerate(outline)]]
                s.add("Hull", Mesh(pts, [(0, i, i % 12 + 1) for i in range(1, 13)], [GREEN_LIGHT] + [GREEN] * 12), kind="both")
        s.gun(side, 0, 0.35, main, 1.0)
    for g in (3.25, 1.05, -1.15):
        s.port_gun(g, 1.02, 1.15)
    # the lantern on its post
    p = hull.edge(-0.42, -0.42, 1)[0]
    s.add("Hull", tube([p + A((0, 0.1, 0)), p + A((0, 1.15, 0))], 0.07, s.color("iron_dark"), 6), lathe([(0.10, 0), (0.24, 0.06), (0.24, 0.12)], p + A((0, 1.12, 0)), s.color("iron_dark"), around=8))
    s.lantern(p + A((0, 2.42, 0)), 1.45)
    s.snow()
    s.done([(1.2, 4.2, 0.4), (-1.3, 3.8, -0.5), (2.0, 2.3, 0.9), (-2.0, -0.6, -1.1), (1.15, -4.6, 0.4)], helm, length=14.0)


# --- the submarine ---

BRASS, BRASS_DARK, BRASS_LIGHT, SEA_GREEN = "#dfae48", "#94641f", "#ffdc86", "#3fa7a5"


class Fish(Hull):
    """A body that is round across."""
    mid = 1.05
    radii = ((-8.5, 0.34), (-7.9, 0.66), (-7.0, 1.14), (-6.0, 1.60), (-4.8, 2.03), (-3.2, 2.36), (-1.2, 2.52), (1.0, 2.55), (3.4, 2.55), (5.2, 2.45), (6.8, 1.95), (8.0, 1.2), (9.0, 0.0))

    def r(self, z):
        return float(np.interp(z, [q[0] for q in self.radii], [q[1] for q in self.radii]))

    def point(self, z, a, out=0.0):
        """a = 0: port side, PI / 2: top."""
        r = self.r(z) + out
        return A((1.22 * r * math.cos(a), self.mid + 0.98 * r * math.sin(a), z))

    def half(self, z, y):
        r = self.r(z)
        q = (y - self.mid) / max(0.98 * r, 0.01)
        return 0.0 if abs(q) >= 1 else 1.22 * r * math.sqrt(1 - q * q)

    def top(self, z):
        return self.mid + 0.98 * self.r(z)


def fin(s, name, outline, thick, place, color=BRASS):
    """A plump fin: outline [(along, out)]; place(along, out, aside) -> point on the ship."""
    m = np.mean(outline, 0)
    n = len(outline)
    v, c = [], []
    for k, h in ((1.0, 0.0), (0.80, 1.0), (0.80, -1.0), (1.0, 0.0)):
        if h or not v:
            for p in outline:
                q = m + (A(p) - m) * k
                v.append(place(q[0], q[1], h * thick / 2))
                c.append(lin(BRASS_DARK) * 1.25 if not h else lin(color))
    v += [place(m[0], m[1], thick * 0.58), place(m[0], m[1], -thick * 0.58)]
    c += [lin(BRASS_LIGHT)] * 2
    f = []
    for i in range(n):
        j = (i + 1) % n
        f += [(i, j, n + j, n + i), (j, i, 2 * n + i, 2 * n + j), (n + i, n + j, 3 * n), (2 * n + j, 2 * n + i, 3 * n + 1)]
    s.add(name, Mesh(v, f, c, solid=True))


def shark():
    """18 m: a submarine with a big grin."""
    hull = Fish(18.0, 6.22, [(-9, 3.5), (9, 3.5)], -1.5)
    s = Toy("rival_shark", hull, {"trim": BRASS, "trim_dark": BRASS_DARK, "iron": "#c99a3e", "iron_dark": "#7f581f", "wood": "#a9683a", "wood_dark": "#77462a", "deck": "#c98f58", "deck_seam": "#7a4a2b", "flag": "#e8483c", "glow": "#ffe79a"})
    s.wide = 6.5
    mid, main = hull.mid, 3.62
    # body: sea green above, brass below
    n = 28
    cut = 3.35
    zs = (-8.5, -7.9, -7.0, -6.0, -4.8, -3.2, -1.2, 1.0, cut)

    def skin_(i, k, p):
        low = p[1] < mid - 0.55 or p[2] < -6.9
        return lin(BRASS if low else SEA_GREEN) * (0.92 + 0.16 * float(smooth(0.2, 3.2, p[1])))
    s.loft([[hull.point(z, TAU * (k + 0.5) / n) for k in range(n)] for z in zs], ("face", skin_), turned=True, caps=(True, False))
    for z, wide in ((cut - 0.05, 0.46), (1.0, 0.16), (-1.4, 0.16), (-3.7, 0.16), (-6.6, 0.42)):   # hoops with rivets
        up = 0.07 if wide > 0.3 else 0.03
        s.loft([[hull.point(z + d, TAU * k / n, u) for k in range(n)] for d, u in ((-wide / 2, -0.02), (-wide / 2, up), (wide / 2, up), (wide / 2, -0.02))], lambda i, k, p: lin(BRASS) * (0.8 if i in (0, 3) else 1.08), turned=True)
        if wide > 0.3:
            s.rivets([hull.point(z, a, up) for a in np.linspace(-0.35, math.pi + 0.35, 17) if abs(math.cos(a)) > 0.62 or z < -5])
    for side in (1, -1):        # the seam between green and brass
        pts = []
        for z in np.linspace(-6.4, cut - 0.3, 9):
            r = hull.r(z)
            pts.append(hull.point(z, math.asin(max(-0.58 / (0.98 * r), -1)), 0.01) * A((side, 1, 1)))
        s.add("Hull", tube(pts, 0.06, lin(BRASS_DARK) * 1.3, 5))
        # portholes
        for z in (2.15, -0.2, -2.55):
            a = 0.16
            p = hull.point(z, a) * A((side, 1, 1))
            q = hull.point(z, a, 1.0) * A((side, 1, 1)) - p
            yaw, pitch = math.atan2(q[0], q[2]), -math.atan2(q[1], math.hypot(q[0], q[2]))
            m = [lathe([(0.84, -0.10), (0.84, 0.06), (0.76, 0.14), (0.60, 0.14), (0.54, 0.05)], (0, 0, 0), [BRASS_DARK, BRASS, BRASS_LIGHT, BRASS, BRASS_DARK], (0, 0, 1), 14, False),
                 Mesh([(0, 0, 0.09)] + [(0.56 * math.cos(t), 0.56 * math.sin(t), 0.05) for t in np.linspace(0, TAU, 15)[:-1]], [(0, i + 1, (i + 1) % 14 + 1) for i in range(14)], ["#8fd3ee"] + ["#4f9fcc"] * 14)]
            m += [Mesh([(x0, y0, 0.10), (x0 + 0.13 * w, y0 - 0.0, 0.10), (x0 + 0.13 * w - 0.28, y0 - 0.48, 0.10), (x0 - 0.28, y0 - 0.48, 0.10)], [(0, 3, 2, 1)], "#e4f7ff") for x0, y0, w in ((0.10, 0.34, 1.0), (0.32, 0.28, 0.6))]
            m += [ball(0.05, (0.69 * math.cos(t), 0.69 * math.sin(t), 0.15), BRASS_DARK, 4, 3) for t in np.linspace(0, TAU, 9)[:-1]]
            for q in m:
                s.add("Hull", q.move(p, yaw, pitch=pitch))
        # a fin at the side
        out = lambda a, o, h, side=side: A((side * (2.55 + o), 0.42 - 0.16 * o + h, a))  # noqa: E731
        fin(s, "Hull", [(2.6, -0.2), (2.45, 0.5), (1.7, 1.55), (1.0, 1.95), (0.55, 1.75), (0.45, 0.9), (0.4, -0.2)], 0.34, out)
        fin(s, "Hull", [(-6.5, -0.2), (-6.9, 0.7), (-7.7, 1.5), (-8.3, 1.7), (-8.5, 1.4), (-8.3, 0.5), (-8.1, -0.3)], 0.26, lambda a, o, h, side=side: A((side * (0.75 + o), mid + h, a)))
    fin(s, "Hull", [(-5.9, -0.3), (-6.7, 0.9), (-7.6, 2.0), (-8.3, 2.35), (-8.6, 2.1), (-8.45, 1.0), (-8.2, -0.4)], 0.30, lambda a, o, h: A((h, mid + 1.0 + o, a)))
    fin(s, "Hull", [(-6.6, -0.2), (-7.3, 0.8), (-8.1, 1.4), (-8.5, 1.2), (-8.3, -0.2)], 0.28, lambda a, o, h: A((h, mid - 0.8 - o, a)))
    # the propeller
    o = A((0, mid, -8.78))
    s.origin("SpinZ0", o)
    s.add("Hull", lathe([(0.40, 0), (0.44, -0.10), (0.30, -0.22)], (0, mid, -8.45), BRASS_DARK, (0, 0, 1), 10))
    s.add("SpinZ0", lathe([(0.32, 0.12), (0.34, -0.16), (0.24, -0.38), (0.0, -0.50)], o, [BRASS, BRASS_LIGHT, BRASS, BRASS_DARK], (0, 0, 1), 10))
    for k in range(4):
        t = TAU * (k + 0.5) / 4
        u, w = A((math.cos(t), math.sin(t), 0)), A((-math.sin(t), math.cos(t), 0))
        fin(s, "SpinZ0", [(-0.16, 0.15), (-0.34, 0.75), (-0.36, 1.15), (-0.14, 1.42), (0.14, 1.42), (0.36, 1.15), (0.34, 0.75), (0.16, 0.15)], 0.13, lambda a, q, h, u=u, w=w: o + u * q + unit(w + A((0, 0, 0.55))) * a + unit(A((0, 0, 1)) - w * 0.55) * h)
    s.snowy = 2.4
    shark_head(s, cut)
    # the deck on its back
    wide, front, rear = 2.32, 5.15, -6.0
    shape = [(0.0, -7.0), (0.95, -6.85), (1.65, -6.45), (2.05, rear + 0.2), (wide, -5.0), (wide, -3.0), (wide, 0.5), (wide, 3.2), (2.14, 4.0), (1.66, 4.65), (0.95, 5.05), (0.0, front)]

    def half(z):
        return float(np.interp(z, [q[1] for q in shape], [q[0] for q in shape]))
    loop = shape + [(-x, z) for x, z in shape[-2:0:-1]]

    def foot(x, z):     # where the deck house meets the body
        y = float(np.interp(z, (-7.0, -4.5), (1.55, 2.25)))
        return A((math.copysign(min(abs(x) * 1.20, hull.half(z * 0.985, y) * 0.96 if z < 3 else 9), x), y, z * 0.985 if z < -6 else z * 1.01))
    s.loft([[foot(x, z) for x, z in loop], [A((x * 1.02, main - 0.34, z)) for x, z in loop], [A((x, main - 0.10, z)) for x, z in loop]], lambda i, k, p: lin(SEA_GREEN if i < 2 else BRASS) * (0.72, 1.0, 1.0)[i])
    path = [(x, main - 0.16, z) for x, z in loop]
    s.add("Hull", sweep(path, [(0.10, 0), (0.13, 0.10), (0.06, 0.22), (-0.10, 0.22), (-0.14, 0.0)], lambda k, p: lin(BRASS) * (0.85, 1.0, 1.15, 1.15, 0.9)[k], closed=True))
    tz = -4.85
    s.boards(main, [-6.85, -6.5, -6.0, -5.2, -4.6, -3.6, -2.0, -0.4, 1.2, 2.6, 3.4, 4.1, 4.6, 4.95], lambda z: half(z) - 0.08, 0.54)
    s.decks[-1] = (main, -3.6, 4.9)
    rail = [A((x * 0.97, main + 0.05, z)) for x, z in loop if z > -4]
    rail = [A((wide * 0.97, main + 0.05, -3.5))] + [p for p in rail if p[2] > -3.4] + [A((-wide * 0.97, main + 0.05, -3.5))]
    s.add("Hull", tube([p + A((0, 0.55, 0)) for p in rail], 0.065, BRASS_LIGHT, 6))
    s.rails.append((A([p + A((0, 0.58, 0)) for p in rail[:len(rail) // 2 + 1]]), 0.2))
    for a, b in zip(rail, rail[1:]):
        m = max(int(round(np.linalg.norm(b - a) / 0.95)), 1)
        for k in range(m):
            p = a + (b - a) * k / m
            s.add("Hull", tube([p, p + A((0, 0.55, 0))], 0.045, BRASS, 5, False), ball(0.10, p + A((0, 0.56, 0)), BRASS, 6, 4))
    s.add("Hull", ball(0.10, rail[-1] + A((0, 0.56, 0)), BRASS, 6, 4), tube([rail[-1], rail[-1] + A((0, 0.55, 0))], 0.045, BRASS, 5, False))
    s.rivets([A((side * (wide * 1.03 + 0.02), main - 0.42, z)) for side in (1, -1) for z in np.linspace(-5.6, 3.0, 10)], 0.06)
    # the tower
    b, d, l = lin(BRASS), lin(BRASS_DARK), lin(BRASS_LIGHT)
    top = main + 2.75
    s.add("Hull", lathe([(1.58, 0.0), (1.58, 0.10), (1.50, 0.26), (1.36, 0.30), (1.17, 2.18), (1.28, 2.24), (1.28, 2.50), (1.18, 2.58), (0.62, 2.74), (0.0, 2.76)], (0, main - 0.02, tz), [d, b, l, b * 0.92, b * 1.05, d, l, b, b * 1.05, b], around=18, closed=False))
    s.rivets([(1.49 * math.cos(t), main + 0.27, tz + 1.49 * math.sin(t)) for t in np.linspace(0, TAU, 15)[:-1]], 0.07, BRASS)
    s.rivets([(1.30 * math.cos(t), main + 2.36, tz + 1.30 * math.sin(t)) for t in np.linspace(0, TAU, 13)[:-1]], 0.06, BRASS)
    for yaw in (0.0, math.pi / 2, -math.pi / 2):
        face = A((math.sin(yaw), 0, math.cos(yaw)))
        rows_ = (1.0, 1.72) if yaw == 0 else (1.25,)
        if yaw == 0:      # a wide window for the captain
            v = []
            m = []
            for grow, out, c in ((1.0, 0.05, BRASS_LIGHT), (0.82, 0.10, "#6fbfe2")):
                v = []
                for x in np.linspace(-0.72 * grow, 0.72 * grow, 7):
                    for y in (1.10 + 0.13 * (1 - grow) * 2, 1.86 - 0.13 * (1 - grow) * 2):
                        r = 1.36 - 0.19 * (y - 0.3) / 1.88 + out
                        v.append((r * math.sin(x / 1.25), main + y, tz + r * math.cos(x / 1.25)))
                m.append(Mesh(v, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(6)], c))
            s.add("Hull", *m)
            e = [A(p) for p in m[0].v]
            ring = [e[i] for i in range(0, 14, 2)] + [e[i] for i in range(13, 0, -2)]
            s.add("Hull", tube(ring + ring[:2], 0.085, BRASS, 6, False))
            w = [A(p) for p in m[1].v]
            for i, k in ((2, 0.30), (4, 0.16)):
                p, q = w[i * 2 + 1], w[i * 2]
                side = unit(w[i * 2 + 2] - w[i * 2]) * k
                out = A((p[0], 0, p[2] - tz))
                out = unit(out) * 0.03
                s.add("Hull", Mesh([q + out, q + side + out, p + side + out + side * 0.4, p + out + side * 0.4], [(0, 1, 2, 3)], "#dff5ff"))
        else:
            p = A((0, main + 1.28, tz)) + face * 1.30
            m = [lathe([(0.52, -0.12), (0.52, 0.06), (0.46, 0.12), (0.36, 0.12), (0.32, 0.04)], (0, 0, 0), [d, b, l, b, d], (0, 0, 1), 12, False),
                 Mesh([(0, 0, 0.07)] + [(0.34 * math.cos(t), 0.34 * math.sin(t), 0.04) for t in np.linspace(0, TAU, 13)[:-1]], [(0, i + 1, (i + 1) % 12 + 1) for i in range(12)], ["#9adcf4"] + ["#5aaad4"] * 12)]
            for q in m:
                s.add("Hull", q.move(p, yaw, pitch=-0.10))
    s.rails.append((A([(1.10 * math.cos(t), top - 0.14, tz + 1.10 * math.sin(t)) for t in np.linspace(-1.2, 4.2, 12)]), 0.40))
    # periscope and aerial
    py = top + 1.75
    s.add("Hull", lathe([(0.52, -0.06), (0.52, 0.10), (0.38, 0.18), (0.30, 0.20), (0.30, 1.30), (0.38, 1.33), (0.38, 1.50), (0.28, 1.54)], (0, top, tz), [d, l, b, d, b, d, l, b], around=12, closed=False))
    s.origin("SpinY0", (0, top + 1.5, tz))
    bend = [(0, top + 1.45, tz)] + [(0, py + 0.05 + 0.55 * math.sin(t), tz + 0.55 - 0.55 * math.cos(t)) for t in np.linspace(0, math.pi / 2, 5)] + [(0, py + 0.60, tz + 0.95)]
    s.add("SpinY0", tube(bend, 0.30, [b, b, l, b, l, b, b], 12, False), lathe([(0.38, -0.02), (0.38, 0.10)], (0, top + 1.62, tz), [b, l], around=12),
          lathe([(0.30, -0.10), (0.42, -0.04), (0.44, 0.10), (0.58, 0.16), (0.62, 0.42), (0.56, 0.52), (0.46, 0.52), (0.43, 0.42)], (0, py + 0.60, tz + 0.95), [d, b, d, b, l, l, b, d], (0, 0, 1), 14, False),
          Mesh([(0, py + 0.60, tz + 1.47)] + [(0.45 * math.cos(t), py + 0.60 + 0.45 * math.sin(t), tz + 1.38) for t in np.linspace(0, TAU, 15)[:-1]], [(0, i + 1, (i + 1) % 14 + 1) for i in range(14)], ["#a5e2f8"] + ["#5aaad4"] * 14),
          ball((0.10, 0.14, 0.04), (-0.15, py + 0.76, tz + 1.47), "#ffffff", 6, 4))
    a = A((-0.75, top - 0.12, tz - 0.55))
    s.add("Hull", tube([a, a + A((0, 1.9, 0))], 0.055, b, 6), lathe([(0.14, 0), (0.14, 0.12), (0.07, 0.18)], a, [d, l, b], around=8, closed=False), ball(0.13, a + A((0, 1.95, 0)), l, 7, 5))
    s.flag("Flag0", tuple(a + A((0, 1.80, -0.06))), 1.25, 0.60)
    helm = s.wheel(-1.45, main, 0.48)
    # cannons on the deck, tubes in the sides
    true = hull.half
    hull.half = lambda z, y: wide + 0.05
    for side in (1, -1):
        s.gun(side, 0, -2.75, main, 0.95, 0.50)
    hull.half = true
    for side in (1, -1):
        for z in (0.98, -1.38):
            q = hull.point(z, 0.05)
            s.add("Hull", lathe([(0.36, -0.15), (0.36, 0.16), (0.27, 0.20), (0.25, 0.48), (0.33, 0.52), (0.33, 0.68), (0.22, 0.70)], q * A((side, 1, 1)), [d, b, d, b, l, b, d], (side, 0, 0), 10, False),
                  Mesh([(side * (q[0] + 0.69), q[1] + 0.23 * math.cos(t), z + side * 0.23 * math.sin(t)) for t in np.linspace(0, TAU, 11)[:-1]], [tuple(range(10))], s.color("bore")))
            s.ports[side].append([side * (q[0] + 0.70), q[1], z])
    s.snow(6)
    s.done([(0.9, 3.9, 0.4), (-1.0, 3.5, -0.5), (1.3, 1.7, 0.9), (-1.3, 0.6, -1.1), (0.95, -1.75, 0.4)], helm, wake=[2.1, 2.7, 1.1])


def shark_head(s, cut):
    """Brass, with a grin from side to side. Ship axes: q = (x, y, z)."""
    k = 3.0
    mid = Fish.mid
    parts = [ell((0, -3.6 / k, mid / k), (3.11 / k, 4.3 / k, 2.50 / k)), ell((0, -6.0 / k, 1.95 / k), (2.05 / k, 3.05 / k, 1.32 / k)), ell((0, -5.6 / k, 0.20 / k), (2.35 / k, 2.65 / k, 1.38 / k))]
    f = C.melt(0.28, *parts)
    brows = [ell((side * 2.12 / k, -5.85 / k, 2.45 / k), (0.62 / k, 0.80 / k, 0.80 / k)) for side in (1, -1)]
    f = C.melt(0.14, f, *brows)
    f0 = f
    back, tip = 4.35, 8.6     # where the corner of the mouth is, where it is widest

    def upper(z):
        t = np.clip((z - back) / (tip - back), 0, 1)
        return 1.85 - 0.92 * t ** 0.70

    def lower(z):
        t = np.clip((z - back) / (tip - back), 0, 1)
        return 1.85 - 2.25 * t ** 0.45

    def mouth(p):
        y, z = p[:, 2] * k, -p[:, 1] * k
        return np.maximum.reduce([y - upper(z), lower(z) - y, back - z]) / k
    piece = skin(f, (-1.15, -3.15, -0.75), (1.15, -0.85, 1.25), 0.055, 2300, BRASS, [(mouth, "#8c2f33")], clip=lambda p: cut / k + p[:, 1] - 0.02)
    g = mouth(piece.v)
    piece.v = piece.v - piece.n * np.clip(-g * 1.6, 0, 0.14)[:, None]       # hollow
    h = K.Heap().pieces(piece, field=f)

    def onto(a, y):
        """The point of the skin in the direction a (0 = ahead) at the height y(z)."""
        lo, hi = 0.0, 1.9
        for _ in range(30):
            m = (lo + hi) / 2
            p = A((m * math.sin(a), -4.2 / k - m * math.cos(a), 0.0))
            p[2] = y(-p[1] * k) / k
            lo, hi = (m, hi) if f0(p[None])[0] < 0 else (lo, m)
        return p
    far = 1.50
    for y, many, size in ((upper, 9, 1.0), (lower, 8, -0.85)):
        line = [onto(a, y) for a in np.linspace(-far, far, 33)]
        line = [p for p in line if -p[1] * k > back + 0.05]
        h.pieces(K.rope(line, [0.022, 0.032, 0.032, 0.032, 0.022], BRASS_LIGHT if size > 0 else BRASS, len(line), 6, (0, 0, 1)))
        for a in np.linspace(-far * 0.80, far * 0.80, many):
            p = onto(a, y)
            z = -p[1] * k
            gap = float(upper(z) - lower(z))
            n = C.slope(f0, p[None])[0]
            n[2] = 0
            n /= np.linalg.norm(n)
            t = A((-n[1], n[0], 0))
            long, w = min(0.42 * gap, 0.50) / k * size, 0.27 / k * min(gap + 0.15, 1)
            base = p - n * 0.012
            v = [base + t * w, base + n * 0.035, base - t * w, base - n * 0.05, base + A((0, 0, -long)) - n * 0.008]
            v[0][2] += 0.01 * size
            v[2][2] += 0.01 * size
            face = [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]
            h.faces(v, face if size < 0 else [q[::-1] for q in face], ["#fff3d2"] * 4 + ["#ffffff"])
    line = [onto(a, lambda z: lower(z) + 0.30) for a in np.linspace(-0.55, 0.55, 7)]
    h.pieces(K.rope([p * A((0.80, 1, 1)) + (0, 0.16, 0.0) for p in line], [0.05, 0.10, 0.115, 0.10, 0.05], "#f08792", 11, 7, (0, 0, 1)))       # its tongue
    for side in (1, -1):    # the corner of the smile, eyes, nostrils
        c = onto(side * far * 0.985, lambda z: 1.88)
        h.pieces(K.rope([c + (0, 0.0, -0.10), c + (side * 0.02, 0.05, 0.02), c + (side * 0.0, 0.02, 0.14)], [0.02, 0.045, 0.02], BRASS_LIGHT, 7, 6, (0, 1, 0)))
        o = A((side * 2.5, 2.50, 6.20))
        p = flip(o) / k
        for _ in range(40):
            p = p - C.slope(f, p[None])[0] * np.clip(f(p[None])[0], -0.05, 0.05)
        n = C.slope(f, p[None])[0]
        n = n * 0.70 + A((0, -1.0, 0.0)) * 0.30
        n /= np.linalg.norm(n)
        yaw = math.atan2(n[0], -n[1])
        r = C.turn(rz=yaw)
        disc = lambda cx, cz, q: lambda e: np.where(e[:, 1] < 0, np.hypot(e[:, 0] - cx, e[:, 2] - cz) - q, 1.0)  # noqa: E731
        q = 0.215
        h.pieces(K.ball(p - n * 0.01, (q * 1.20, q * 0.50, q * 1.20), BRASS_DARK, r, 14, 8))
        h.pieces(K.ball(p + n * 0.03, (q, q * 0.55, q), "#fff8e8", r, 16, 9, [(disc(-side * 0.012, 0.0, q * 0.84), "#8a5423"), (disc(-side * 0.012, 0.0, q * 0.60), "#1a1210"), (disc(-0.07, 0.075, q * 0.27), "#ffffff"), (disc(0.06, -0.07, q * 0.13), "#ffffff")]))
        brow = [p + A((side * a, b, c)) for a, b, c in ((-0.07, -0.10, 0.225), (0.0, 0.0, 0.285), (0.03, 0.14, 0.235))]
        h.pieces(K.rope(brow, [0.02, 0.040, 0.02], BRASS_LIGHT, 8, 6, (0, 0, 1)))
        a = onto(side * 0.50, lambda z: 2.15)
        h.pieces(K.ball(a, (0.040, 0.030, 0.026), "#5e3d14", C.turn(rz=side * 0.6), 8, 5))
    # seams of the plates and rivets
    def top(x, z):
        p = A((x / k, -z / k, 1.15))
        for _ in range(80):
            p[2] -= np.clip(f(p[None])[0], -0.02, 0.04)
        return p
    for line in ([(0.0, 5.0), (0, 6.0), (0, 7.0), (0, 7.8), (0, 8.5)], [(-1.55, 6.9), (-0.8, 7.05), (0, 7.1), (0.8, 7.05), (1.55, 6.9)]):
        h.pieces(K.rope([top(*q) for q in line], 0.010, BRASS_DARK, 11, 4, (1, 0.3, 0)))
    for x, z in [(q * 0.22, z) for q in (-1, 1) for z in (5.6, 6.3, 7.5, 8.1)]:
        h.pieces(K.ball(top(x, z), (0.022,) * 3, BRASS_LIGHT, None, 5, 3))
    s.rails.append((A([(0, top(0, z)[2] * k - 0.04, z) for z in np.linspace(5.7, 8.5, 6)]), 0.85))
    s.soft("Hull", K.Heap().set(h, size=k))


# --- the sailors ---

def both_arms(left, at):
    return {"ArmL": (left, at), "ArmR": (C.mirrored(left), (-at[0], *at[1:]))}


def hippo(q=1.0):
    coat, light, pink = "#9c8ba6", "#c0aec4", "#e79aa6"
    f = C.melt(0.16, ell((0, 0.04, 0.60), (0.50, 0.46, 0.49)), ell((0, 0, 0.98), (0.35, 0.31, 0.25)), *[cone((s * 0.23, 0, 0.32), (s * 0.25, -0.03, 0.14), 0.20, 0.17) for s in (-1, 1)], *[ell((s * 0.25, -0.10, 0.09), (0.18, 0.22, 0.10)) for s in (-1, 1)])
    f = C.cut(0.03, f, lambda p: -p[:, 2])
    one = K.Heap().pieces(C.body(f, (-0.7, -0.6, -0.05), (0.7, 0.65, 1.35), 0.07, 360, coat, [], q), field=f, soft=[((0, -0.44, 0.60), (0.30, 0.22, 0.36), light)] * 2)
    for s in (-1, 1):
        for k in (-1, 0, 1):
            one.pieces(K.ball((s * 0.25 + 0.095 * k, -0.305 + 0.03 * abs(k), 0.055), (0.042, 0.035, 0.045), "#f6e6ea", None, 6, 3))
    one.pieces(K.rope([(0, 0.44, 0.45), (0.03, 0.60, 0.50), (0.05, 0.68, 0.60)], [0.06, 0.045, 0.05], "#6f6488", 5, 5))
    neck = (0, -0.02, 1.14)
    head = C.melt(0.10, ell((0, -0.02, 1.44), (0.32, 0.30, 0.31)), cone((0, 0, 1.10), (0, -0.02, 1.3), 0.28, 0.29))
    snout = C.melt(0.08, ell((0.13, -0.37, 1.33), (0.19, 0.20, 0.155)), ell((-0.13, -0.37, 1.33), (0.19, 0.20, 0.155)))
    g = C.melt(0.12, head, snout)
    ears = [ell((s * 0.355, 0.02, 1.53), (0.085, 0.05, 0.08), C.turn(ry=s * 0.7)) for s in (-1, 1)]
    g = C.melt(0.04, g, *ears)
    inner = lambda p: np.where((p[:, 1] < 0.02) & (np.abs(p[:, 0]) > 0.31), np.hypot(np.abs(p[:, 0]) - 0.37, p[:, 2] - 1.54) - 0.045, 1.0)  # noqa: E731
    two = K.Heap().pieces(C.body(g, (-0.5, -0.7, 1.0), (0.5, 0.4, 1.85), 0.055, 320, coat, [(inner, pink)], q), field=g, soft=[((s * 0.27, -0.20, 1.40), (0.07, 0.1, 0.06), "#f0a3b4") for s in (-1, 1)])
    jaw = C.melt(0.05, ell((0, -0.33, 1.075), (0.245, 0.215, 0.080), C.turn(rx=0.32)), ell((0, -0.12, 1.13), (0.2, 0.15, 0.1)))
    two.pieces(C.body(jaw, (-0.35, -0.65, 0.95), (0.35, 0.1, 1.35), 0.05, 110, light, [(lambda p: 1.095 - p[:, 2] - 0.32 * (p[:, 1] + 0.3), "#b8434f")], q), field=jaw)
    two.pieces(K.ball((0, -0.35, 1.125), (0.14, 0.13, 0.045), "#f08a94", C.turn(rx=0.3), 8, 4))
    for s in (-1, 1):
        two.pieces(K.rope([(s * 0.155, -0.455, 1.05), (s * 0.155, -0.475, 1.19)], [0.040, 0.034], "#fffaf0", 2, 6, (0, 1, 0)))
        two.pieces(K.ball(C.onto(g, [s * 0.115], [1.43])[0], (0.036, 0.03, 0.026), "#5e5170", C.turn(rz=s * 0.3), 7, 4))
    C.eyes(g, 0.155, 1.555, 0.056, two, q, tall=1.25, front=0.7)
    hat = C.hat(0.30, q=0.5)
    y = -0.400      # a fish bone, nothing scary
    bone = [[(-0.075, 0.0), (-0.055, 0.028), (-0.02, 0.0), (-0.055, -0.028)], [(-0.02, -0.006), (-0.02, 0.006), (0.08, 0.006), (0.08, -0.006)], [(0.075, 0.0), (0.105, 0.032), (0.095, 0.0), (0.105, -0.032)]] + [[(x, -r), (x, r), (x + 0.012, r), (x + 0.012, -r)] for x, r in ((0.005, 0.036), (0.03, 0.030), (0.054, 0.022))]
    for one_ in bone:
        hat.faces([(x * 1.25, y - 0.25 * (z + 0.02), 0.095 + z * 1.25) for x, z in one_], [(0, 1, 2), (0, 2, 3)], [C.GOLD] * 4, "paint_both")
    two.set(hat, (0, 1.69, -0.03))
    at = (0.34, -0.02, 1.02)
    w = C.melt(0.07, cone(at, (0.53, -0.10, 0.68), 0.125, 0.125), ell((0.56, -0.14, 0.56), (0.13, 0.15, 0.135)))
    left = K.Heap().pieces(C.body(w, (0.1, -0.4, 0.3), (0.85, 0.2, 1.3), 0.05, 110, coat, [], q), field=w)
    return {"Body": (one, (0, 0, 0)), "Head": (two, neck), **both_arms(left, at)}


def raccoon(q=1.0):
    grey, dark, light, mask = "#a3a5b0", "#45434f", "#f6f3ee", "#34313d"
    f = C.melt(0.12, ell((0, 0.02, 0.48), (0.27, 0.24, 0.27)), cone((0, 0, 0.55), (0, -0.01, 0.84), 0.22, 0.16), *[cone((s * 0.13, 0, 0.30), (s * 0.14, -0.02, 0.10), 0.125, 0.095) for s in (-1, 1)], *[ell((s * 0.14, -0.08, 0.06), (0.10, 0.16, 0.065)) for s in (-1, 1)])
    vest = lambda p: np.maximum.reduce([0.40 - p[:, 2], p[:, 2] - 0.86, np.where(p[:, 1] < 0, 0.10 - np.abs(p[:, 0]) - 0.10 * (p[:, 2] - 0.5), -1.0)])  # noqa: E731
    one = K.Heap().pieces(C.body(f, (-0.4, -0.4, -0.02), (0.4, 0.35, 1.05), 0.048, 260, light, [(vest, "#2f86b5"), (lambda p: p[:, 2] - 0.36, "#8f2f35"), (lambda p: p[:, 2] - 0.14, mask)], q), field=f)
    one.pieces(C.band(f, (0, 0, 0.385), 0, 0.036, "#7d4b28", q))
    y = float(C.onto(f, [0.0], [0.385])[0][1]) - 0.045
    one.pieces(K.rope([(x, y, z) for x, z in ((-0.05, 0.34), (0.05, 0.34), (0.05, 0.43), (-0.05, 0.43), (-0.05, 0.34), (0.05, 0.34))], 0.014, C.GOLD, 6, 4, (0, 1, 0.01)))
    many, around = 12, 7     # a bushy tail with rings
    tail = K.rope([(0.02, 0.16, 0.27), (0.14, 0.38, 0.26), (0.26, 0.54, 0.44), (0.30, 0.58, 0.72), (0.27, 0.54, 0.98)], [0.07, 0.13, 0.155, 0.15, 0.125, 0.03], grey, many, around)
    row = np.concatenate([np.repeat(np.arange(many - 1), 2), [0, many - 2]])
    tail.c[:] = A([lin(dark) if (q // 2) % 2 or q == many - 2 else lin(grey) for q in np.tile(row, around)])
    one.pieces(tail)
    neck = (0, -0.02, 0.88)
    head = C.melt(0.09, ell((0, -0.02, 1.10), (0.30, 0.25, 0.235)), ell((0, -0.24, 1.03), (0.115, 0.14, 0.085)), *[ell((s * 0.22, -0.06, 1.02), (0.12, 0.12, 0.11)) for s in (-1, 1)])
    ears = [cone((s * 0.20, 0.0, 1.27), (s * 0.235, 0.01, 1.40), 0.095, 0.05) for s in (-1, 1)]
    g = C.melt(0.04, head, *ears)
    at = lambda x, z, a, b, r: lambda p: np.where(p[:, 1] < 0.02, np.hypot(((np.abs(p[:, 0]) - x) * math.cos(r) + (p[:, 2] - z) * math.sin(r)) / a, ((p[:, 2] - z) * math.cos(r) - (np.abs(p[:, 0]) - x) * math.sin(r)) / b) - 1, 1.0) * b  # noqa: E731
    two = K.Heap().pieces(C.body(g, (-0.45, -0.45, 0.8), (0.45, 0.3, 1.55), 0.045, 320, grey,
                                 [(lambda p: np.where(p[:, 1] < -0.05, p[:, 2] - 1.20, 1.0), light), (at(0.15, 1.095, 0.155, 0.080, 0.28), mask), (at(0.215, 1.35, 0.045, 0.055, 0.0), "#f3c3c0")], q), field=g)
    two.pieces(K.ball((0, -0.385, 1.06), (0.045, 0.033, 0.033), C.INK, None, 7, 4))
    C.lines(g, [(0.0, 0.995), (0.045, 0.975), (0.09, 0.995)], two, 0.010, "#584a5c", count=4)
    C.eyes(g, 0.125, 1.11, 0.060, two, q, True, tall=1.15)
    # a striped bandana
    mid, tilt = A((0, -0.03, 1.225)), 0.20
    n, side = A((0, math.sin(tilt), math.cos(tilt))), A((0, math.cos(tilt), -math.sin(tilt)))
    cloth = C.grow(head, 0.032)
    rings = []
    for b in np.linspace(0.0, 1.0, 7)[:-1]:
        for a in np.linspace(0, TAU, 15)[:-1]:
            d = (A((1.0, 0, 0)) * math.cos(a) + side * math.sin(a)) * math.cos(b * math.pi / 2) + n * math.sin(b * math.pi / 2)
            lo, hi = 0.0, 0.6
            for _ in range(20):
                m = (lo + hi) / 2
                lo, hi = (m, hi) if cloth((mid + d * m)[None])[0] < 0 else (lo, m)
            rings.append(mid + d * lo)
    top = mid + n * max((q - mid) @ n for q in rings) * 1.02
    quads = [(i * 14 + k, i * 14 + (k + 1) % 14, (i + 1) * 14 + (k + 1) % 14, (i + 1) * 14 + k) for i in range(5) for k in range(14)]
    two.faces([*rings, top], quads + [(70 + k, 70 + (k + 1) % 14, 84) for k in range(14)], [C.RED if (q // 14) % 2 == 0 else "#fff6ec" for q in range(70)] + [C.RED] * 14, shade=0.25)
    two.pieces(C.band(cloth, mid, tilt, 0.024, C.RED, q))
    C.knot((0.27, 0.09, 1.21), C.RED, two, 0.10, (0.8, 0.5, -0.3))
    arm_at = (0.195, -0.01, 0.77)
    w = C.melt(0.04, cone(arm_at, (0.32, -0.05, 0.50), 0.080, 0.070), ell((0.34, -0.07, 0.42), (0.08, 0.09, 0.088)))
    left = K.Heap().pieces(C.body(w, (0.05, -0.25, 0.25), (0.5, 0.15, 0.95), 0.04, 100, grey, [(lambda p: 0.62 - p[:, 2], light), (lambda p: p[:, 2] - 0.475, mask)], q), field=w)
    return {"Body": (one, (0, 0, 0)), "Head": (two, neck), **both_arms(left, arm_at)}


def mole(q=1.0):
    coat, light, pink, yellow = "#7a5b52", "#b3917f", "#f2a7a2", "#f7bf2e"
    f = C.melt(0.16, ell((0, 0.03, 0.44), (0.40, 0.37, 0.43)), cone((0, 0, 0.6), (0, -0.01, 0.95), 0.30, 0.24), ell((0, 0.38, 0.22), (0.07, 0.12, 0.06)))
    f = C.cut(0.03, f, lambda p: 0.02 - p[:, 2])
    one = K.Heap().pieces(C.body(f, (-0.55, -0.5, -0.05), (0.55, 0.65, 1.2), 0.06, 270, coat, [], q), field=f, soft=[((0, -0.34, 0.42), (0.25, 0.18, 0.30), light)] * 2)
    for s in (-1, 1):
        foot = C.melt(0.03, ell((s * 0.19, -0.26, 0.055), (0.12, 0.16, 0.055)), *[ell((s * 0.19 + 0.075 * k, -0.40 + 0.03 * abs(k), 0.045), (0.036, 0.06, 0.036)) for k in (-1, 0, 1)])
        one.pieces(C.body(foot, (s * 0.19 - 0.2, -0.55, -0.03), (s * 0.19 + 0.2, -0.05, 0.16), 0.035, 80, pink, [], q), field=foot)
    one.pieces(K.rope([(0, 0.42, 0.20), (0, 0.58, 0.22), (0.03, 0.68, 0.32)], [0.045, 0.032, 0.014], pink, 5, 5))
    neck = (0, -0.02, 0.90)
    g = C.melt(0.12, ell((0, -0.04, 1.14), (0.30, 0.28, 0.27)), cone((0, -0.20, 1.10), (0, -0.44, 1.12), 0.17, 0.075), *[ell((s * 0.10, -0.27, 1.05), (0.12, 0.12, 0.09)) for s in (-1, 1)], cone((0, 0, 0.88), (0, -0.02, 1.05), 0.25, 0.26))
    cheeks = lambda p: np.where(p[:, 1] < -0.22, p[:, 2] - 1.105 + 0.6 * np.maximum(np.abs(p[:, 0]) - 0.14, 0) ** 1.0, 1.0)  # noqa: E731
    two = K.Heap().pieces(C.body(g, (-0.45, -0.6, 0.7), (0.45, 0.35, 1.5), 0.05, 230, coat, [(cheeks, light)], q), field=g, soft=[((s * 0.21, -0.26, 1.08), (0.06, 0.08, 0.05), "#e58f88") for s in (-1, 1)])
    two.pieces(K.ball((0, -0.515, 1.135), (0.075, 0.055, 0.058), "#f5868e", None, 9, 6), K.ball((-0.022, -0.562, 1.158), (0.018, 0.010, 0.014), "#ffffff", None, 5, 3))
    C.lines(g, [(0.0, 1.025), (0.06, 0.995), (0.125, 1.02)], two, 0.013, "#3d2a2a", count=4)
    for s in (-1, 1):
        p = C.onto(g, [s * 0.031], [0.992])[0]
        two.pieces(K.rope([p + (0, 0.0, 0.03), p + (0, -0.012, -0.055)], [0.031, 0.029], "#fffdf4", 2, 5, (1, 0, 0)))
        for z, d in ((1.085, 0.04), (1.055, -0.02)):
            e = C.onto(g, [s * 0.14], [z])[0]
            two.pieces(K.rope([e, e + (s * 0.16, -0.06, d)], [0.007, 0.003], "#2f2222", 2, 3))
    C.eyes(g, 0.125, 1.195, 0.050, two, q, tall=1.25)
    # a miner's helmet with its lamp
    rot = C.turn(rx=-0.10)
    c = A((0, 0.0, 1.30))
    hat = K.Heap()
    hat.set(K.lathe([(0.375, -0.012), (0.400, 0.015), (0.325, 0.045), (0.312, 0.10), (0.265, 0.20), (0.16, 0.275), (0.0, 0.30)], ["#d9951a", "#ffd558", yellow, yellow, yellow, "#ffd558", "#ffe07a"], 16))
    hat.set(K.lathe([(0.0, -0.015), (0.375, -0.012)], ["#8a5a1a"] * 2, 16))
    hat.pieces(K.rope([(0, -0.325, 0.05), (0, -0.28, 0.20), (0, -0.14, 0.295), (0, 0.06, 0.305), (0, 0.24, 0.225), (0, 0.325, 0.05)], 0.034, "#ffd558", 9, 5, (1, 0, 0)))
    hat.pieces(C.band(lambda p: np.hypot(p[:, 0], p[:, 1]) - 0.322, (0, 0, 0.075), 0, 0.026, "#7a4a28", q))
    hat.pieces(K.rope([(0, -0.27, 0.15), (0, -0.40, 0.155)], [0.088, 0.098], "#9aa4b4", 2, 10, (0, 0, 1)), K.ball((0, -0.445, 0.155), (0.082, 0.040, 0.082), "#fff3b0", None, 10, 5))
    two.set(turned(hat, rot, c))
    at = (0.29, -0.03, 0.78)
    w = C.melt(0.06, cone(at, (0.42, -0.12, 0.52), 0.095, 0.085), ell((0.445, -0.15, 0.42), (0.085, 0.11, 0.11)))
    w = C.melt(0.02, w, *[cone((0.445 + 0.0 * k, -0.15 + 0.065 * k, 0.36), (0.45, -0.165 + 0.080 * k, 0.255), 0.032, 0.012) for k in (-1, 0, 1)])
    left = K.Heap().pieces(C.body(w, (0.1, -0.4, 0.15), (0.7, 0.15, 1.0), 0.038, 170, coat, [(lambda p: p[:, 2] - 0.50, pink)], q), field=w)
    return {"Body": (one, (0, 0, 0)), "Head": (two, neck), **both_arms(left, at)}


def turned(heap, rot, at):
    out = K.Heap()
    for kind, parts in heap.parts.items():
        for v, t, n, c in parts:
            out.put(kind, v @ rot.T + at, t, n @ rot.T, c)
    return out


# --- the flags of the beaten ships ---

def flags():
    """Like trophy() in sea_things.py: (along, up, half width, half height, roll, colour)."""
    from sea_things import banner, save
    yellow, orange = "#ffcb1f", "#ff8f1f"
    for kind, (color, dark, rim, drops) in {
        "tub": ("#57b9ee", "#3a90cc", "#ffffff", [(0.02, -0.12, 0.27, 0.17, 0, yellow), (0.25, 0.0, 0.10, 0.07, 0.7, yellow), (-0.12, 0.13, 0.145, 0.14, 0, yellow), (-0.29, 0.10, 0.085, 0.04, 0, "#ff7a1a"), (0.06, -0.11, 0.12, 0.07, 0.3, "#f2b010"), (-0.15, 0.17, 0.03, 0.035, 0, "#26304a")]),
        "pumpkin": ("#63b53e", "#438f2c", "#fff2c8", [(0.0, 0.21, 0.04, 0.09, 0.2, "#4f7a26"), (-0.20, -0.05, 0.13, 0.19, 0, "#f07d15"), (0.20, -0.05, 0.13, 0.19, 0, "#f07d15"), (-0.105, -0.05, 0.13, 0.205, 0, "#fb8a1a"), (0.105, -0.05, 0.13, 0.205, 0, "#fb8a1a"), (0.0, -0.05, 0.10, 0.215, 0, "#ffa02e")]),
        "shark": ("#2f9c9c", "#1f7478", "#ffd978", [(-0.03, 0.0, 0.29, 0.14, 0, "#e9b94e"), (0.03, 0.15, 0.06, 0.11, -0.5, "#e9b94e"), (0.30, 0.09, 0.05, 0.13, -0.6, "#e9b94e"), (0.30, -0.08, 0.05, 0.12, 0.6, "#e9b94e"), (-0.20, -0.055, 0.10, 0.045, 0, "w"), (-0.16, 0.05, 0.032, 0.035, 0, "#26304a")]),
    }.items():
        C.reset()
        h = K.Heap()
        banner(h, color, dark, rim)
        for k, (along, up, a, b, roll, tone) in enumerate(drops):
            tone = "#ffffff" if tone == "w" else tone
            t = (0.75 + along * 1.15) / 1.5
            h.set(K.lump((0.075 + 0.012 * k, a * 1.1, b * 1.1), tone, tone, 1, 10, 4, 0, low=-1), (0.10 * math.sin(t * 6.2) * t, 2.3 - 0.60 + up * 1.15, 0.04 + 1.5 * t), tilt=roll)
        save("trophy_" + kind, Trophy=h)


SHIPS = {f.__name__: f for f in (tub, pumpkin, shark)}
CREWS = {f.__name__: f for f in (hippo, raccoon, mole)}

if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for one_ in names or [*SHIPS, *CREWS, "flags"]:
        if one_ in SHIPS:
            SHIPS[one_]()
        elif one_ in CREWS:
            C.reset()
            C.nodes(CREWS[one_]())
            C.save("crew_" + one_)
        else:
            flags()
