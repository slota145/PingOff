"""More ships of the player (docs/references/sea_new_ships.jpg): assets/models/sea/ship_{viking,steamer,icebreaker,airship}.glb and their entries in ships.json.
Usage: tools/blender/build.sh "sea_ships_2.py [name ...]" . Axes and parts: sea_hull.py.
Parts that move: Spin<axis>* turns round its own x, y or z, WingL and WingR flap round z. Balloon = the cloth over the airship (another picture can be put on it).
Besides the usual things ships.json gets spots.smoke (the tops of the funnels) and "houses" ([half width, z0, z1, top]: what stands in the way of a camera)."""
import copy
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sea_hull import FOLDER, TAU, WALL, A, Hull, Mesh, Ship, ball, block, box, card, lathe, lin, mix, slab, sweep, torus, tube, unit  # noqa: E402

Ship.planks, Ship.figures = "Planks", "Figure"
RIGHT = math.pi / 2  # looking to port (+x)


class Round(Hull):
    """A hull with a round or pointed stern. aft, fore = (k, p) of the plan (1 - t^k)^p; curve(z): another line of the top (then the planks follow it)."""

    def __init__(self, *args, aft=(2.6, 0.5), fore=(2.5, 0.5), curve=None, **more):
        self.aft, self.fore, self.curve = aft, fore, curve
        super().__init__(*args, **more)

    def top(self, z):
        return self.curve(z) if self.curve else super().top(z)

    def line(self, z):
        return self.top(z) if self.curve else super().line(z)

    def at(self, s, y):
        h, m = self.level(y), self.wide_at
        s = min(max(s, 0.0), 1.0)
        wide = (1 - (1 - min(h / 0.6, 1)) ** 2.4) ** 0.55 * (1 - self.tumble * max((h - 0.6) / 0.4, 0) ** 2)
        t, (k, p) = ((1 - s / m), self.aft) if s < m else ((s - m) / (1 - m), self.fore)
        return self.beam / 2 * wide * max(1 - t ** k, 0) ** p

    def columns(self, many=12):
        out = []
        for q in sorted({0.0, 0.006, 0.022, 0.05, 0.10, 0.95, 0.978, 0.994} | set(super().columns(many))):
            if not out or q - out[-1] > 0.0055:
                out.append(q)
        return out

    def inset(self, s, y, by):
        """A point `by` metres inside the side at this height."""
        a, b = max(s - 0.002, 0), min(s + 0.002, 1)
        d = unit((self.at(b, y) - self.at(a, y), 0, self.z(b, y) - self.z(a, y)))
        n = A((0, 0, -1.0)) if s <= 0 else A((0, 0, 1.0)) if s >= 1 else A((d[2], 0, -d[0]))
        p = A((self.at(s, y), y, self.z(s, y))) - n * by
        p[0] = max(p[0], 0.0)
        return p

    def rim(self, s, side=1, inside=WALL / 2, up=0.0):
        p = self.inset(s, self.top(self.back + self.length * s), inside)
        return A((side * p[0], p[1] + up, p[2]))


class Yard(Ship):
    """A ship with things which the old ones do not have."""

    def __init__(self, *args):
        super().__init__(*args)
        self.smoke, self.houses = [], []
        self.feet = []  # the same houses at the deck: (half width, z0, z1)

    def dressed(self, colors, build):
        """build() with other colours."""
        old, self.colors = self.colors, {**self.colors, **colors}
        build()
        self.colors = old

    def loop(self, s0=0.0, up=0.0, inside=WALL / 2):
        if s0 or not isinstance(self.hull, Round):
            return super().loop(s0, up, inside)
        port = [self.hull.rim(s, 1, inside, up) for s in self.hull.columns()]
        return port + [p * A((-1, 1, 1)) for p in port[-2:0:-1]]

    def rim(self, *args, **more):
        super().rim(*args, **more)
        m = self.nodes["Hull"][-1][1]  # an open bar: its faces can not find out by themselves where outside is
        a, b, c = (m.v[i] for i in m.f[len(m.f) // 4 // 5 * 5 + 2][:3])
        if np.cross(b - a, c - a)[1] < 0:
            m.f = [q[::-1] for q in m.f]
        m.solid = False

    def ring(self, y, by=0.0):
        """Points of the whole side, port stern -> bow -> starboard; y: f(z along the top)."""
        h = self.hull
        port = [h.inset(s, y(h.back + h.length * s), by) for s in h.columns()]
        return port + [p * A((-1, 1, 1)) for p in port[-2:0:-1]]

    def plates(self, bands, floor):
        """A smooth painted side: bands from the keel up [(f(z) = y of the upper edge, colour, node, rows)], and its inner wall down to the floor."""
        h = self.hull
        low = lambda z: h.keel  # noqa: E731
        for i, (top, color, name, rows) in enumerate(bands):
            v, f, c, n = [], [], [], 0
            for r in range(rows + 1):
                q = (r / rows) ** (0.6 if i == 0 else 1)
                line = self.ring(lambda z, a=low, b=top: min(a(z), h.top(z)) * (1 - q) + min(b(z), h.top(z)) * q)
                n = len(line)
                v += line
                c += [lin(self.color(color)) * (0.80 + 0.2 * min(max((p[1] + 0.6) / 1.2, 0), 1)) for p in line]
            for r in range(rows):
                f += [(r * n + k, (r + 1) * n + k, (r + 1) * n + (k + 1) % n, r * n + (k + 1) % n) for k in range(n)]
            self.add(name, Mesh(v, f, c, solid=True))
            low = top
        v = self.ring(lambda z: floor - 0.05, WALL) + self.ring(h.top, WALL)
        n = len(v) // 2
        f = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
        p = A(v)
        if np.dot(np.cross(p[f[3][1]] - p[f[3][0]], p[f[3][2]] - p[f[3][0]]), (-1, 0, 0)) < 0:
            f = [q[::-1] for q in f]
        self.add("Hull", Mesh(v, f, [lin(self.color("inside")) * (0.84 if k < n else 1.0) for k in range(2 * n)]))

    def belt(self, y, s0, s1, high, thick, color, name="Hull", stern=False, soft=0.06):
        """A thick band round the bow (or the stern) from s0 to s1 on both sides; y: f(z)."""
        h = self.hull
        ss = [s0] + [s for s in h.columns() if s0 + 0.008 < s < s1 - 0.008] + [s1]
        line = [h.inset(s, y(h.back + h.length * s), 0.0) for s in ss]
        other = [p * A((-1, 1, 1)) for p in line]
        line = other[:0:-1] + line if stern else line + other[-2::-1]
        w, t = high / 2, thick
        self.add(name, sweep(line, [(0.08, -w), (0.08, w), (-t + soft, w), (-t, w - soft), (-t, -w + soft), (-t + soft, -w)], self.color(color)))

    def deck(self, y, z0, z1, board=0.42, color="deck", edge=True):
        """A floor of boards, also in a round hull."""
        h = self.hull
        if not isinstance(h, Round):
            return super().deck(y, z0, z1, board, color, edge)
        side = [h.inset(s, y, WALL * 0.6) for s in h.columns()]
        zz, xx = [p[2] for p in side], [p[0] for p in side]
        z0, z1 = max(z0, zz[0]), min(z1, zz[-1])
        self.decks.append((y, z0, z1))
        zs = sorted({round(float(q), 3) for q in list(np.linspace(z0, z1, max(int((z1 - z0) / 1.5), 3) + 1)) + [z for z in zz if z0 < z < z1 and (z < zz[0] + 1.5 or z > zz[-1] - 2.5)]})
        zs = [z for i, z in enumerate(zs) if i in (0, len(zs) - 1) or z - zs[i - 1] > 0.05]
        wall = [float(np.interp(z, zz, xx)) for z in zs]
        n = int(math.ceil(h.beam / 2 / board))
        dark = lin(self.color(color + "_seam"))
        for k in range(-n, n):
            x0, x1 = k * board, (k + 1) * board
            v, c, f = [], [], []
            tone, cut = self.vary(color, 0.07), self.rnd.randrange(2, 6)
            for j in range(len(zs) - 1):
                if j == cut:
                    tone = self.vary(color, 0.07)
                    cut += self.rnd.randrange(3, 6)
                    a, b = max(x0, -wall[j]), min(x1, wall[j])
                    if b - a > 0.2:
                        self.add("Hull", Mesh([(a, y + 0.005, zs[j] - 0.015), (a, y + 0.005, zs[j] + 0.015), (b, y + 0.005, zs[j] + 0.015), (b, y + 0.005, zs[j] - 0.015)], [(0, 1, 2, 3)], dark))
                for a, b, q in ((x0, x1 - 0.028, tone), (x1 - 0.028, x1, dark)):
                    w0, w1 = wall[j], wall[j + 1]
                    p = [min(max(a, -w0), w0), min(max(b, -w0), w0), min(max(b, -w1), w1), min(max(a, -w1), w1)]
                    if abs(p[0] - p[1]) + abs(p[2] - p[3]) > 0.01:
                        f.append(tuple(len(v) + i for i in (3, 2, 1, 0)))
                        v += [(p[0], y, zs[j]), (p[1], y, zs[j]), (p[2], y, zs[j + 1]), (p[3], y, zs[j + 1])]
                        c += [q] * 4
            if f:
                self.add("Hull", Mesh(v, f, c, True))

    def tower(self, rings, corner=4, cap=True):
        """A house with round corners: rings from below [(y, half width, z0, z1, radius, colour)]. Two rings at one place make a hard edge."""
        v, c, f = [], [], []
        n = 4 * (corner + 1)
        rings = list(rings) + ([rings[-1]] if cap else [])
        for y, hx, z0, z1, r, color in rings:
            r = min(r, hx, (z1 - z0) / 2)
            for k, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
                for i in range(corner + 1):
                    a = math.pi / 2 * (k + i / corner)
                    v.append((sx * (hx - r) + r * math.cos(a), y, (z1 - r if sz > 0 else z0 + r) + r * math.sin(a)))
                    c.append(lin(self.color(color)))
        for i in range(len(rings) - 1):
            f += [(i * n + k, (i + 1) * n + k, (i + 1) * n + (k + 1) % n, i * n + (k + 1) % n) for k in range(n)]
        if cap:
            f.append(tuple((len(rings) - 1) * n + k for k in range(n))[::-1])
        self.add("Hull", Mesh(v, f, c, solid=True))

    def pane(self, p, yaw, wide, high, pitch=0.0, frame="frame", r=0.08):
        """A square window with round corners, lit at night."""
        def plate(w, h, r):
            return [(sx * (w / 2 - r) + r * math.cos(a), sy * (h / 2 - r) + r * math.sin(a)) for sx, sy, t in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)) for a in np.linspace(t, t + 1, 3) * math.pi / 2]
        a = slab(plate(wide + 0.14, high + 0.14, r + 0.05), 0.10, self.color(frame))
        g = card([(x, y, 0.06) for x, y in plate(wide, high, r)], self.color("glow"), self.color("pane"))
        shine = Mesh([(wide * x, high * y, 0.072) for x, y in ((-0.34, -0.10), (-0.20, -0.10), (0.12, 0.36), (-0.02, 0.36))], [(0, 1, 2, 3)], "#ffffff")
        self.add("Hull", a.move(p, yaw, pitch=pitch))
        self.add("Glow", g.move(p, yaw, pitch=pitch), shine.move(p, yaw, pitch=pitch), kind="glow")

    def lamp(self, at, size=1.0):
        """A searchlight on a little post, looking ahead."""
        iron, s = self.color("iron"), size
        m = [lathe([(0.20, 0), (0.17, 0.07), (0.07, 0.10), (0.06, 0.42)], (0, 0, 0), iron, around=8),
             lathe([(0.10, -0.30), (0.24, -0.22), (0.27, 0.0), (0.27, 0.16), (0.33, 0.18), (0.33, 0.28), (0.27, 0.28), (0.25, 0.22)], (0, 0.66, 0), iron, (0, 0, 1), 12)]
        for q in m:
            self.add("Hull", q.move(at, size=s))
        self.add("Glow", card([(0.27 * math.cos(a), 0.27 * math.sin(a) + 0.66, 0.255) for a in np.linspace(0, TAU, 13)[:-1]], self.color("glow"), "#ffffff").move(at, size=s), kind="glow")

    def wall_door(self, p, yaw, wide=0.85, high=1.45, color="door"):
        """A painted door with a round top and a round window."""
        m = [slab(self.arch(wide + 0.2, high + 0.1, 9), 0.10, self.color("trim"), self.color("trim_dark")), slab(self.arch(wide, high, 9), 0.16, self.color(color)),
             torus((0, high - wide * 0.52, 0.09), 0.19, 0.05, self.color("trim"), (0, 0, 1), 10, 4), ball(0.055, (wide * 0.32, high * 0.42, 0.12), self.color("gold"), 6, 4)]
        for q in m:
            self.add("Hull", q.move(p, yaw))
        self.add("Glow", card([(0.18 * math.cos(t), high - wide * 0.52 + 0.18 * math.sin(t), 0.10) for t in np.linspace(0, TAU, 11)[:-1]], self.color("glow"), self.color("pane")).move(p, yaw), kind="glow")

    def rail(self, path, up=0.55, color="iron", gap=0.7):
        """Thin iron railing."""
        path = [A(p, float) for p in path]
        for h, r in ((up, 0.035), (up * 0.55, 0.022)):
            self.add("Hull", tube([p + A((0, h, 0)) for p in path], r, self.color(color), 4))
        for a, b in zip(path, path[1:]):
            n = max(int(round(np.linalg.norm(b - a) / gap)), 1)
            for k in range(n + (b is path[-1])):
                p = a + (b - a) * k / n
                self.add("Hull", tube([p, p + A((0, up, 0))], 0.03, self.color(color), 4, False))

    def pole(self, at, high, color="mast", flag="flag", long=1.5, tall=0.7, tails=True, r=0.06):
        """A flagpole with Flag0."""
        x, y, z = at
        self.add("Hull", tube([(x, y, z), (x, y + high, z)], [r, r * 0.65], self.color(color), 6), ball(r * 1.6, (x, y + high + 0.04, z), self.color("gold"), 7, 5))
        self.flag("Flag0", (x, y + high - 0.08, z - r * 0.6), long, tall, flag, tails)

    def _tree(self, names, walls=False):
        """Houses are solid for somebody who walks (the rays come from above and would fall through their roofs)."""
        tree, floor = [], self.decks[0][0]
        if walls:
            tree = [("paint", box((2 * x, 1.0, b - a), (0, floor + 0.5, (a + b) / 2), "#ffffff")) for x, a, b in self.feet]
        self.nodes["Hull"] += tree
        out = super()._tree(names, walls)
        del self.nodes["Hull"][len(self.nodes["Hull"]) - len(tree):]
        return out

    def finish(self, spots, **more):
        super().finish(spots, **more)
        book = os.path.join(FOLDER, "ships.json")
        with open(book) as f:
            ships = json.load(f)
        if self.smoke:
            ships[self.name]["spots"]["smoke"] = self.smoke
        if self.houses:
            ships[self.name]["houses"] = self.houses
        with open(book, "w") as f:
            f.write("{\n" + ",\n".join("%s: %s" % (json.dumps(k), json.dumps(v, separators=(",", ":"))) for k, v in ships.items()) + "\n}\n")


def worm(path, rx, ry, color, around=10):
    """A soft body along (y, z): rx = half width, ry = half height of every ring."""
    p = A([(0, y, z) for y, z in path], float)
    n = len(p)
    cc = color if isinstance(color, list) else [color] * n
    way = np.gradient(p, axis=0)
    v, c, f = [], [], []
    for i in range(n):
        d = unit(way[i])
        up = A((0, d[2], -d[1]))
        for k in range(around):
            a = TAU * k / around
            v.append(p[i] + A((1, 0, 0)) * rx[i] * math.cos(a) + up * ry[i] * math.sin(a))
            c.append(lin(cc[i]))
    for i in range(n - 1):
        f += [(i * around + k, i * around + (k + 1) % around, (i + 1) * around + (k + 1) % around, (i + 1) * around + k) for k in range(around)]
    for i in (0, n - 1):
        f += [(i * around + k, i * around + (k + 1) % around, len(v)) if i else (i * around + (k + 1) % around, i * around + k, len(v)) for k in range(around)]
        v.append(p[i] + unit(way[i]) * min(rx[i], ry[i]) * (0.5 if i else -0.5))
        c.append(lin(cc[i]))
    return Mesh(v, f, c, solid=True)


def upright(m):
    """A slab drawn as (z, y): turned so that its thickness goes across the ship."""
    m.v = np.stack([-m.v[:, 2], m.v[:, 1], m.v[:, 0]], 1)
    return m


def lay(path, a, b, long=0.55):
    """The piece a..b (0..1) of a way with even points."""
    path = A(path)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    q = np.linspace(a, b, max(int((b - a) * d[-1] / long) + 1, 4)) * d[-1]
    return np.stack([np.interp(q, d, path[:, i]) for i in range(3)], 1)


# --- the ship with the dragon ---

def viking():
    floor = 1.5
    hull = Round(14.0, 5.5, [(-7, 3.85), (7, 3.85)], keel=-1.35, planks=8, rake=(3.3, 2.8), wide_at=0.49, aft=(2.1, 0.78), fore=(2.1, 0.78), tumble=0.03, curve=lambda z: 2.02 + 1.83 * abs(z / 7) ** 3)
    s = Yard("viking", hull, {"hull": "#bf7f45", "hull_low": "#8f5a33", "inside": "#a96f3f", "deck": "#d6a064", "trim": "#cf9048", "trim_dark": "#a5692f", "wood": "#b97a42", "mast": "#a9683a", "sail": "#fff0d2", "rope": "#dcbd83"}, 8)
    s.shell(13, floor)
    s.rim(0.34, 0.2)
    s.deck(floor, -6.6, 6.6)
    # the timbers at both ends; the one behind curls up
    bow = [(0, y, hull.ends(y)[1] + 0.02) for y in np.linspace(hull.keel, 3.6, 9)] + [(0, 4.05, 7.08)]
    s.add("Hull", tube(bow, [0.2] * 8 + [0.27, 0.25], s.color("trim"), 8), ball((0.30, 0.20, 0.32), (0, 4.1, 7.08), s.color("trim"), 10, 6))
    aft = [(0, y, hull.ends(y)[0] - 0.02) for y in np.linspace(hull.keel, 3.5, 8)]
    o, r0 = A((0, 5.35, -7.85)), 0.92
    curl = []
    for t in np.linspace(0, 1, 20):
        a, r = -0.35 + t * (TAU * 1.28 + 0.35), r0 * (1 - 0.80 * t ** 0.9)
        curl.append(o + A((0, math.sin(a), math.cos(a))) * r)
    way = aft + [(0, 4.1, -7.02)] + curl
    s.add("Hull", tube(way, [0.2] * 7 + [0.25, 0.27] + list(np.linspace(0.27, 0.14, 20)), [lin(s.color("trim")) * (1 if i % 2 else 0.95) for i in range(len(way))], 9), ball(0.22, curl[-1], s.color("trim"), 9, 6))
    for y in (3.98, 4.14, 4.30):
        s.add("Hull", torus((0, y, -6.99), 0.29, 0.07, s.color("rope"), (0, 1, 0.1), 12, 4))
    helm = s.wheel(-4.1, floor, 0.5)
    # the sail
    z = 0.35
    s.mast(0, z, floor, 11.3, 0.25, 0.14, knob="trim")
    s.yard(9.7, z + 0.36, 8.0, 0.13)
    s.sail("Sail0", z + 0.36, 9.62, 3.75, 7.1, 7.6, 1.25, lambda p, u, v: "#e8483c" if p % 2 == 0 else "sail", panels=7, rows=6)
    for k in range(3):
        s.add("Hull", torus((0, 10.35 + 0.13 * k, z), 0.19, 0.06, s.color("rope"), (0, 1, 0), 10, 4))
    for q in (-1, 1):
        s.rope((q * 3.5, 9.8, z + 0.36), (0, 10.6, z))
        s.rope((q * 3.55, 3.8, z + 0.5), (q * 2.35, 2.25, -2.1))
        for g in (-0.95, -0.45, 0.05):
            s.rope((q * 2.62, 2.2, g), (0, 10.4, z), r=0.03)
    s.rope((0, 10.6, z), (0, 4.0, 6.75), r=0.036)
    s.rope((0, 10.6, z), (0, 4.14, -6.75), r=0.036)
    s.flag("Flag0", (0, 11.25, z - 0.12), 1.5, 0.65, "#f5bf35")
    s.grating(0, -1.55, floor, 1.25, 1.25)
    for i, g in enumerate((3.1, -2.75)):
        for q in (1, -1):
            s.gun(q, i, g, floor, 1.06, 0.50)
    # shields along both sides
    for g, one, two in ((4.3, "#3f8fe0", "#f7c948"), (2.0, "#e8483c", "#f7c948"), (0.95, "#f5bf35", "#3f8fe0"), (-0.10, "#e8483c", "#f5bf35"), (-1.15, "#6fb7ea", "#fff0d2"), (-3.95, "#56b84a", "#a8dc62")):
        for q in (1, -1):
            shield(s, g, q, one, two)
    s.chest((0, floor, 5.7), math.pi, 0.72)
    s.rudder(1.3, 0.85)
    s.bow_figure((0, 3.95, 7.05), 1.35)
    dragon_head(s, (0, 3.95, 7.05), 1.12)
    s.snow(8)
    s.finish({"helm": helm, "bow": [0, 0, 4.5, 0], "fish": [[1.75, 0, 1.2, RIGHT], [-1.75, 0, 1.2, -RIGHT], [1.0, 0, 4.15, RIGHT], [-1.0, 0, 4.15, -RIGHT]],
              "stand": [[0.95, 0, -3.35, 0.3], [-0.95, 0, -3.55, -0.3], [-1.2, 0, 1.1, -0.2], [0, 0, -2.3, 0], [1.2, 0, -1.2, 0.5], [-1.2, 0, -1.2, -0.5], [1.5, 0, 0.1, 0.6], [-1.5, 0, 0.1, -0.6], [1.0, 0, 2.1, 0.4], [-1.0, 0, 2.3, -0.4], [0, 0, 3.3, 0]]})


def shield(s, z, side, one, two):
    """A round shield on the rail: four fields, an iron rim and a knob."""
    p, n = s.hull.skin(z, s.hull.top(z) - 0.30, 1)
    yaw, r = math.atan2(n[0], n[2]), 0.54
    v, c, f = [], [], []
    for k in range(4):
        b = len(v)
        v.append((0, 0, 0.20))
        for i in range(5):
            a = TAU * (k + i / 4) / 4
            v.append((r * math.cos(a), r * math.sin(a), 0.11))
            if i:
                f.append((b, b + i, b + i + 1))
        c += [one if k % 2 else two] * 6
    m = [Mesh(v, f, c), lathe([(r + 0.01, 0.0), (r + 0.06, 0.05), (r + 0.06, 0.14), (r - 0.04, 0.16), (r - 0.05, 0.10)], (0, 0, 0), s.color("iron"), (0, 0, 1), 16, False), ball((0.14, 0.14, 0.10), (0, 0, 0.20), "#b9bcc4", 9, 5),
         lathe([(r, 0.02), (0.0, 0.0)], (0, 0, 0), s.color("wood_dark"), (0, 0, 1), 12)]
    for q in m:
        q.move(p + A((n[0], 0, n[2])) * 0.08, yaw)
        if side < 0:
            q.mirror()
        s.add("Hull", q)


def dragon_head(s, at, size=1.0):
    """Big and friendly: a long neck, a snout with a smile, horns and a mane."""
    gold, dark, light = lin("#dfa257"), lin("#b5763a"), lin("#f6cd86")
    way = [(-0.55, -0.16), (-0.1, -0.02), (0.45, 0.14), (1.0, 0.16), (1.5, 0.08), (1.95, 0.10), (2.25, 0.25)]
    m = [worm(way, [0.33, 0.37, 0.40, 0.40, 0.40, 0.42, 0.42], [0.36, 0.42, 0.44, 0.42, 0.41, 0.42, 0.40], gold, 12)]
    for k in range(8):  # belly
        t = k / 7 * 4.6
        i = min(int(t), 5)
        y, z = A(way[i]) + (A(way[i + 1]) - A(way[i])) * (t - i)
        m.append(ball((0.30, 0.17, 0.13), (0, y + 0.02, z + 0.36), light, 8, 5))
    m += [ball((0.62, 0.56, 0.66), (0, 2.42, 0.42), gold, 14, 9),
          worm([(2.38, 0.55), (2.30, 1.05), (2.24, 1.50), (2.22, 1.85), (2.19, 2.05)], [0.50, 0.44, 0.43, 0.42, 0.28], [0.38, 0.30, 0.28, 0.27, 0.16], [gold, gold, gold * 1.04, gold * 1.06, gold * 1.06], 14),
          worm([(2.02, 0.42), (1.80, 0.95), (1.66, 1.38), (1.62, 1.66)], [0.42, 0.38, 0.35, 0.22], [0.17, 0.14, 0.13, 0.09], [dark, gold * 0.97, gold, gold], 12),
          worm([(2.14, 0.55), (1.97, 1.02), (1.87, 1.42)], [0.38, 0.34, 0.27], [0.18, 0.13, 0.06], "#a8322f", 10),
          worm([(2.04, 0.75), (1.93, 1.15), (1.90, 1.5)], [0.19, 0.19, 0.12], [0.07, 0.07, 0.05], "#ff8f8f", 8)]
    for q in (-1, 1):
        m += [ball((0.17, 0.13, 0.17), (q * 0.22, 2.46, 1.82), gold * 1.06, 8, 5), ball((0.07, 0.055, 0.05), (q * 0.25, 2.51, 1.96), dark * 0.5, 6, 4),
              ball((0.19, 0.25, 0.24), (q * 0.40, 2.74, 0.72), "#ffffff", 12, 7), ball((0.10, 0.155, 0.15), (q * 0.495, 2.75, 0.82), "#3a2418", 10, 6), ball((0.045, 0.05, 0.05), (q * 0.57, 2.83, 0.90), "#ffffff", 6, 4),
              tube([(q * 0.20, 3.04, 0.88), (q * 0.42, 3.12, 0.72), (q * 0.58, 3.00, 0.50)], [0.05, 0.085, 0.05], dark, 6),
              ball((0.10, 0.12, 0.17), (q * 0.50, 2.28, 0.86), "#f0906a", 8, 5),
              tube([(q * 0.28, 2.85, 0.28), (q * 0.46, 3.28, 0.02), (q * 0.60, 3.62, -0.08), (q * 0.62, 3.98, 0.02)], [0.15, 0.12, 0.085, 0.03], light, 7),
              tube([(q * 0.50, 3.34, -0.02), (q * 0.66, 3.52, -0.34), (q * 0.66, 3.78, -0.50)], [0.09, 0.07, 0.025], light, 6)]
        for y, z, w, yaw in ((2.55, 0.10, 0.62, 0.75), (2.22, 0.02, 0.55, 0.65), (1.93, 0.00, 0.44, 0.55)):  # the frill
            fin = upright(slab([(0.10, -0.16), (0.10, 0.18), (-w * 0.5, 0.24), (-w, 0.30), (-w * 0.55, -0.02)], 0.09, gold * 1.04, light))
            m.append(fin.move((q * 0.42, y, z), yaw=-q * yaw))
        for z, y in ((1.15, 2.06), (1.45, 2.00), (1.72, 1.97)):  # little teeth, all of them harmless
            m.append(lathe([(0.055, 0.06), (0.05, 0.0), (0.0, -0.13)], (q * 0.34, y, z), "#fff8e6", around=5))
        m.append(lathe([(0.05, -0.05), (0.045, 0.02), (0.0, 0.13)], (q * 0.24, 1.76, 1.42), "#fff8e6", around=5))
    for k, (y, z, h) in enumerate(((3.02, 0.22, 0.42), (2.78, -0.12, 0.46), (2.30, -0.32, 0.46), (1.80, -0.34, 0.44), (1.30, -0.30, 0.40), (0.82, -0.26, 0.36), (0.36, -0.24, 0.30))):
        fin = upright(slab([(0.16, -0.22), (0.16, 0.20), (-h * 0.35, 0.26), (-h, 0.30), (-h * 0.5, 0.0)], 0.13, light, dark))
        m.append(fin.move((0, y, z), pitch=0.9 if k == 0 else 0.35 if k == 1 else 0.0))
    for q in m:
        s.add("Figure", q.move(at, size=size))


# --- the ship with wheels ---

GREEN = {"hull": "#1f8a86", "hull_low": "#176b6b", "inside": "#2a7f7d", "trim": "#1f8a86", "trim_dark": "#176b6b", "deck": "#d9a566", "wood": "#b97a42", "iron": "#8b9098", "iron_dark": "#4a4d57",
         "cream": "#fff0d4", "red": "#e2453a", "glow": "#8fd6ff", "pane": "#e6f8ff"}
BRASS = {"trim": "#dba24a", "trim_dark": "#a87430"}


def steamer():
    floor = 1.9
    hull = Round(15.0, 6.5, [(-7.5, 3.10), (-5.6, 3.05), (-4.3, 2.62), (2.9, 2.58), (4.0, 2.92), (7.5, 3.42)], keel=-1.5, line=(1.5, 0.3), rake=(2.4, 1.5), wide_at=0.49, aft=(2.6, 0.5), fore=(2.6, 0.55))
    s = Yard("steamer", hull, GREEN, 6)
    low, high = (lambda z: 0.62 + 0.35 * abs(z / 7.5) ** 2.2), (lambda z: hull.top(z) - 0.72 + 0.10 * abs(z / 7.5) ** 2)
    s.plates([(low, "hull", "Planks", 5), (high, "cream", "Hull", 3), (hull.top, "hull", "Planks", 2)], floor)
    s.rim(0.38, 0.24)
    for y in (low, high):  # rounded edges between the colours
        s.add("Planks", sweep(s.ring(y, -0.01), [(0.03, 0.07), (-0.06, 0.05), (-0.06, -0.05), (0.03, -0.07)], s.color("hull"), closed=True))
    s.belt(lambda z: hull.top(z) - 0.02, 0.955, 1.0, 0.46, 0.16, "hull", "Planks")
    s.deck(floor, -8, 8)
    # the cabin: in front the tall part with the red roof, behind it the engine
    z0, zm, z1 = -2.85, 0.3, 2.35
    s.tower([(floor - 0.05, 1.24, z0, zm + 0.2, 0.45, "red"), (floor + 0.50, 1.24, z0, zm + 0.2, 0.45, "red"), (floor + 0.50, 1.24, z0, zm + 0.2, 0.45, "red"), (floor + 0.53, 1.20, z0 + 0.04, zm + 0.2, 0.42, "red"), (floor + 0.53, 1.20, z0 + 0.04, zm + 0.2, 0.42, "cream"),
             (3.42, 1.20, z0 + 0.04, zm + 0.2, 0.42, "cream"), (3.52, 1.10, z0 + 0.14, zm + 0.2, 0.36, "cream")])
    s.tower([(floor - 0.05, 1.34, zm, z1, 0.62, "red"), (floor + 0.55, 1.34, zm, z1, 0.62, "red"), (floor + 0.55, 1.34, zm, z1, 0.62, "red"), (floor + 0.58, 1.29, zm + 0.05, z1 - 0.05, 0.58, "red"), (floor + 0.58, 1.29, zm + 0.05, z1 - 0.05, 0.58, "cream"), (4.35, 1.29, zm + 0.05, z1 - 0.05, 0.58, "cream")], 6)
    s.tower([(4.20, 1.38, zm - 0.06, z1 + 0.08, 0.66, "red"), (4.26, 1.58, zm - 0.26, z1 + 0.30, 0.80, "red"), (4.44, 1.60, zm - 0.28, z1 + 0.32, 0.80, "red"), (4.56, 1.54, zm - 0.14, z1 + 0.18, 0.70, "red"), (4.66, 1.12, zm + 0.3, z1 - 0.26, 0.6, "red")], 6)
    s.houses = [[1.24, z0, zm, 3.5], [1.60, zm, z1, 4.7]]
    s.feet = [(1.24, z0, zm), (1.38, zm, z1)]
    s.lamp((0, 4.63, 1.75), 1.15)

    def holes():
        for x in (-0.54, 0.54):
            s.porthole((x, 3.45, z1 - 0.05), 0, 0.33)
        for q in (-1, 1):
            s.wall_door((q * 1.32, floor + 0.06, 0.98), q * RIGHT, 0.80, 1.72, "red")
            s.porthole((q * 1.29, 3.45, 1.88), q * RIGHT, 0.27)
            for g in (-0.45, -1.35, -2.25):
                s.porthole((q * 1.20, 2.94, g), q * RIGHT, 0.23)
            for g in (3.9, 2.95, -4.6):
                p, n = hull.skin(g, 1.42, 1)
                s.porthole(p * A((q, 1, 1)), q * math.atan2(n[0], n[2]), 0.25)
        s.port_gun(1.95, 1.34, 0.95)
        s.fish_head((0, 2.15, 8.0), 1.12)
    s.dressed(BRASS, holes)
    # the funnel with the fish
    black, o, cream, r = lin("#3d4250"), A((0, 0, -0.75)), lin(s.color("cream")), 0.70
    s.add("Hull", lathe([(r + 0.24, 3.45), (r + 0.24, 3.60), (r + 0.06, 3.72), (r + 0.02, 3.72), (r, 4.75), (r + 0.03, 4.75), (r + 0.03, 6.05), (r, 6.05), (r + 0.01, 6.95), (r + 0.14, 6.98), (r + 0.16, 7.05), (r + 0.16, 7.28), (r + 0.10, 7.36), (r - 0.08, 7.36), (r - 0.12, 7.28), (r - 0.14, 6.5), (0.01, 6.4)],
                        o, [black * 0.9] * 2 + [black * 1.1] * 3 + [cream] * 2 + [black * 1.1] * 2 + [black * 0.85] * 6 + ["#15161b"] * 2, around=18))
    for a in (1.0, -1.0, math.pi):
        funnel_fish(s, o + A((0, 5.40, 0)), r + 0.045, a, 1.10)
    s.smoke = [[0, 7.4, -0.75]]
    s.add("Hull", lathe([(0.34, 3.48), (0.34, 3.58), (0.22, 3.62)], (0.0, 0, -2.25), s.color("iron"), around=10, closed=False),
          tube([(0, 3.5, -2.25), (0, 4.35, -2.25), (0, 4.62, -2.32), (0, 4.76, -2.52), (0, 4.78, -2.78)], [0.2, 0.2, 0.2, 0.22, 0.31], s.color("iron"), 10, False),
          tube([(0, 4.78, -2.72), (0, 4.78, -2.80)], [0.25, 0.25], "#2a2c33", 10), torus((0, 4.78, -2.78), 0.31, 0.05, s.color("iron"), (0, 0, 1), 12, 4))
    helm = []
    s.dressed({**BRASS, "wood": "#b97a42"}, lambda: helm.extend(s.wheel(-4.9, floor)))
    # the wheels
    for q, name in ((1, "SpinXL"), (-1, "SpinXR")):
        g, y = -0.55, 0.95
        wall = hull.half(g, y)
        at = (q * (wall + 0.72), y, g)
        s.origin(name, at)
        paddle(s, name, at, 1.88)
        s.add("Hull", lathe([(0.46, -0.1), (0.46, 0.10), (0.32, 0.16), (0.16, 0.16), (0.16, 0.5)], (q * (wall - 0.02), y, g), s.color("iron"), (q, 0, 0), 12))
    for i, g in enumerate((4.35, -4.05)):
        for q in (1, -1):
            s.gun(q, i, g, floor, 1.0, 0.44)
    s.barrel((1.15, floor, -6.05), 0.3, 0.62, "#ffffff")
    s.pole((1.15, 4.55, 0.62), 3.75, "iron", "#3f8fe0", 1.5, 0.75)
    s.rudder(1.5, 0.95)
    s.snow(8)
    s.finish({"helm": helm, "bow": [0, 0, 5.45, 0], "fish": [[2.1, 0, 2.5, RIGHT], [-2.1, 0, 2.5, -RIGHT], [1.0, 0, 5.25, RIGHT], [-1.0, 0, 5.25, -RIGHT], [-0.75, 0, -6.0, -RIGHT]],
              "stand": [[1.5, 0, -5.0, 0.3], [-1.5, 0, -5.0, -0.3], [0.0, 0, -6.4, 0], [0, 0, -3.6, 0], [2.25, 0, -2.0, 0.4], [-2.25, 0, -2.0, -0.4], [2.25, 0, 0.6, 0.5], [-2.25, 0, 0.6, -0.5], [0.5, 0, 3.2, 0.2], [-0.9, 0, 3.2, -0.2], [0, 0, 4.4, 0]]})


def funnel_fish(s, o, r, angle, size):
    """A white fish painted on a round wall, with a dark edge."""
    def half(u):
        body = 0.24 * max(1 - ((u + 0.12) / 0.38) ** 2, 0) ** 0.5
        return max(body, 0.035 + 0.19 * max((u - 0.22) / 0.28, 0) ** 0.8 if u > 0.16 else 0.0)

    def at(u, y, lift):
        a = angle + u * size / r
        return o + A((math.sin(a) * (r + lift), y * size, math.cos(a) * (r + lift)))
    for grow, lift, color in ((0.035, 0.0, "#4a5263"), (0.0, 0.010, "#ffffff")):
        us = list(np.linspace(-0.5 - grow, 0.22, 11)) + [0.30, 0.38, 0.45, 0.5 + grow]
        v = []
        for u in us:
            h = half(min(max(u, -0.497), 0.5)) + grow
            v += [at(u, -h, lift), at(u, h, lift)]
        s.add("Hull", Mesh(v, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(us) - 1)], color))
    s.add("Hull", Mesh([at(-0.34 + 0.035 * math.cos(a), 0.05 + 0.035 * math.sin(a), 0.020) for a in np.linspace(0, TAU, 9)[:-1]], [tuple(range(8))], "#3d4250"))
    gill = [(-0.20 + 0.05 * math.cos(a), 0.16 * math.sin(a)) for a in np.linspace(-1.2, 1.2, 6)]
    s.add("Hull", Mesh([at(u + w, y, 0.020) for u, y in gill for w in (-0.014, 0.014)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(5)], "#8b93a5"))


def paddle(s, name, at, r, wide=0.86):
    """A paddle wheel round x."""
    red, deep = lin("#e2423a"), lin("#b52c2c")
    m = []
    for q in (-1, 1):
        x, t, e, a, b = q * wide / 2, 0.075, 0.03, r, r - 0.30
        m.append(lathe([(b, -t + e), (b + e, -t), (a - e, -t), (a, -t + e), (a, t - e), (a - e, t), (b + e, t), (b, t - e), (b, -t + e)], (x, 0, 0), red, (1, 0, 0), 24, False))
        m.append(lathe([(0.34, -0.06), (0.38, -0.02), (0.38, 0.06), (0.22, 0.09), (0.20, 0.15), (0.0, 0.17)], (x, 0, 0), red, (q, 0, 0), 12))
        for k in range(8):
            m.append(box((0.10, r - 0.5, 0.15), (0, (r - 0.5) / 2 + 0.28, 0), red * 0.95).move((x, 0, 0), pitch=TAU * k / 8))
    for k in range(16):
        m.append(box((wide - 0.1, 0.40, 0.07), (0, r - 0.27, 0), deep).move(pitch=TAU * (k + 0.5) / 16))
    m.append(tube([(-wide / 2, 0, 0), (wide / 2, 0, 0)], 0.17, deep, 8, False))
    for q in m:
        s.add(name, q.move(at))


# --- the ship for the ice ---

ICE = {"hull": "#f4672a", "hull_low": "#c94e1c", "inside": "#dd5a25", "trim": "#f4672a", "trim_dark": "#c94e1c", "deck": "#d9a870", "wood": "#b97a42", "iron": "#8f959e", "iron_dark": "#4b4e58", "black": "#454954",
       "white": "#f7f9fc", "glow": "#8ccdf2", "pane": "#dcf3ff", "frame": "#5b6675", "door": "#f4672a", "gold": "#f2c14b"}


def icebreaker():
    floor = 2.0
    hull = Round(18.0, 7.5, [(-9, 3.35), (-6.4, 3.2), (-4.6, 2.78), (2.6, 2.76), (4.0, 3.30), (9, 3.85)], keel=-1.7, line=(1.6, 0.4), rake=(4.2, 2.2), wide_at=0.5, aft=(2.7, 0.5), fore=(2.5, 0.52), tumble=0.03)
    s = Yard("icebreaker", hull, ICE, 9)
    s.plates([(lambda z: 0.78 + 0.45 * max(z / 9, 0) ** 2, "black", "Hull", 5), (hull.top, "hull", "Planks", 5)], floor)
    s.rim(0.46, 0.26)
    s.deck(floor, -10, 10)
    s.belt(lambda z: hull.top(z) - 0.52, 0.86, 1.0, 0.66, 0.20, "iron")  # the iron brow
    for q in (0.872, 0.90, 0.928):
        for y in (-0.18, 0.18):
            s.add("Hull", ball(0.05, hull.inset(q, hull.top(hull.back + 18 * q) - 0.52 + y, -0.20), s.color("iron_dark"), 6, 3), both_sides=True)
    s.belt(lambda z: hull.top(z) - 0.42, 0.0, 0.16, 0.40, 0.24, "black", stern=True, soft=0.11)
    for z in (4.6, -3.1):  # rivets
        for k in range(7):
            if 1.0 + 0.24 * k < hull.top(z) - 0.2:
                s.add("Hull", ball(0.035, hull.skin(z, 1.0 + 0.24 * k, 1)[0], lin(s.color("hull_low")) * 0.9, 5, 3), both_sides=True)
    for z in (5.3, 4.95 - 1.0):  # holes for the ropes
        p, n = hull.skin(z, hull.top(z) - 0.52, 1)
        m = slab([(0.24 * math.cos(a), 0.11 * math.sin(a)) for a in np.linspace(0, TAU, 11)[:-1]], 0.10, "#33363f", s.color("iron"))
        s.add("Hull", m.move(p, math.atan2(n[0], n[2])), both_sides=True)
    anchor(s, 6.55, 1.55, 0.52, pocket=True)
    # the house: first floor, then the bridge with the windows
    white, z0, zm, z1 = "white", -3.5, -0.5, 2.5
    s.tower([(floor - 0.05, 1.72, z0, z1, 0.55, "#dfe5ee"), (floor + 0.30, 1.72, z0, z1, 0.55, white), (3.78, 1.68, z0 + 0.04, z1 - 0.06, 0.55, white), (3.86, 1.62, z0 + 0.10, z1 - 0.12, 0.5, white)], 5)
    s.tower([(3.7, 1.66, zm, z1 - 0.1, 0.55, white), (4.05, 1.70, zm, z1 - 0.02, 0.6, white), (4.18, 1.90, zm - 0.06, z1 + 0.18, 0.7, white), (4.80, 1.94, zm - 0.06, z1 + 0.24, 0.7, white), (4.88, 1.88, zm, z1 + 0.18, 0.66, white)], 6)
    s.tower([(4.80, 1.46, zm + 0.2, z1 - 0.30, 0.42, white), (5.95, 1.54, zm + 0.2, z1 - 0.06, 0.42, white)], 4)
    s.tower([(5.86, 1.58, zm + 0.12, z1 + 0.02, 0.45, "hull"), (5.90, 1.76, zm - 0.06, z1 + 0.24, 0.55, "hull"), (6.16, 1.70, zm, z1 + 0.18, 0.55, "hull"), (6.26, 1.58, zm + 0.12, z1 + 0.06, 0.48, "hull"), (6.26, 1.58, zm + 0.12, z1 + 0.06, 0.48, white), (6.30, 1.52, zm + 0.18, z1, 0.45, white)], 5)
    s.houses = [[1.72, z0, zm, 3.9], [1.94, zm, z1 + 0.2, 6.3]]
    s.feet = [(1.72, z0, z1)]
    for k in range(5):
        s.pane(((k - 2) * 0.49, 5.42, z1 - 0.165), 0, 0.36, 0.66, math.atan2(0.24, 1.15))
    for q in (-1, 1):
        for g in (1.72, 1.10, 0.12):
            s.pane((q * 1.508, 5.42, g), q * RIGHT, 0.42, 0.60, 0.07)
        s.pane((q * 0.5, 5.45, zm + 0.17), math.pi, 0.5, 0.55)

    def holes():
        for q in (-1, 1):
            for g in (1.95, -0.35, -1.5, -2.7):
                s.porthole((q * 1.70, 3.05, g), q * RIGHT, 0.21)
            s.wall_door((q * 1.71, floor + 0.05, 0.75), q * RIGHT, 0.82, 1.42)
        for x in (-0.95, 0, 0.95):
            s.porthole((x, 3.15, z1 - 0.05), 0, 0.23)
            if x:
                s.porthole((x, 3.05, z0 + 0.05), math.pi, 0.23)
        s.wall_door((0, floor + 0.05, z0 + 0.01), math.pi, 0.82, 1.42, "iron")
    s.dressed({"trim": s.color("iron"), "trim_dark": s.color("iron_dark")}, holes)
    # the funnel leans back
    yellow, black = lin("#fbc02d"), lin("#434752")
    s.add("Hull", lathe([(0.98, 0), (0.94, 0.10), (0.86, 2.15), (0.89, 2.15), (0.86, 2.95), (0.80, 3.02), (0.70, 3.0), (0.66, 2.3), (0.01, 2.2)], (0, 3.8, -1.6), [yellow * 0.95, yellow, yellow, black * 1.05, black * 1.05, black, black * 0.7, "#15161b", "#15161b"], (0, 1, -0.10), 18))
    s.smoke = [[0, 6.85, -1.9]]
    for q in (-1, 1):
        s.rail([(q * 1.55, 3.84, -0.7), (q * 1.55, 3.84, -3.3), (q * 0.1, 3.84, -3.3)])
    crane(s, (0.85, 3.84, -2.95))
    # on the roof
    gray = lin("#c9d0da")
    s.add("Hull", lathe([(0.42, 0), (0.40, 0.10), (0.26, 0.16), (0.17, 1.15), (0.20, 1.2)], (0, 6.27, 0.55), gray, around=8))
    s.origin("SpinY0", (0, 7.45, 0.55))
    radar(s, (0, 7.45, 0.55), gray)
    for q in (-1, 1):
        s.lamp((q * 1.0, 6.28, 1.75), 0.95)
    s.add("Hull", tube([(1.1, 6.25, -0.1), (1.1, 8.9, -0.1)], [0.05, 0.03], gray, 5), ball(0.07, (1.1, 8.92, -0.1), "#e2453a", 6, 4))
    for y, w in ((8.15, 0.25), (8.5, 0.18)):
        s.add("Hull", tube([(1.1 - w, y, -0.1), (1.1 + w, y, -0.1)], 0.03, gray, 4), ball(0.05, (1.1 - w, y, -0.1), gray, 5, 3), ball(0.05, (1.1 + w, y, -0.1), gray, 5, 3))
    s.pole((-1.1, 6.25, -0.1), 2.3, "#c9d0da", "#3f8fe0", 1.5, 0.7, False)
    helm = []
    s.dressed(BRASS, lambda: helm.extend(s.wheel(-6.0, floor, 0.54)))
    for i, g in enumerate((4.9, -5.05)):
        for q in (1, -1):
            s.gun(q, i, g, floor, 1.08, 0.46)
    for g in (1.9, -1.6):
        round_gun(s, g, 1.62)
    s.dressed({"trim": "#f5aa44", "trim_dark": "#d3862f"}, lambda: s.fish_head((0, 2.35, 9.5), 1.25))
    s.barrel((1.55, floor, -7.2), 0.34, 0.7, "#ffffff")
    s.rudder(1.5, 1.05, "black")
    # snow that never melts here
    half = s.rails[0][0]
    other = half * A((-1, 1, 1))
    for a, b, k in ((0.0, 0.17, 1), (0.74, 1.0, 5)):  # round the stern and round the bow
        one, two = lay(half, a, b, 0.5), lay(other, a, b, 0.5)
        s.add("Hull", s.heap([*one[:0:-1], *two] if a == 0 else [*one[:-1], *two[::-1]], 0.66, 0.20, k))
    for q in (1, -1):
        for a, b, k in ((0.25, 0.36, 2), (0.42, 0.50, 3), (0.60, 0.69, 4)):
            s.add("Hull", s.heap(lay(half, a, b, 0.5) * A((q, 1, 1)), 0.66, 0.20, k + (q > 0) * 7))
        s.add("Hull", s.heap([(q * 0.85, 6.29, 2.35), (q * 1.35, 6.27, 2.2), (q * 1.52, 6.25, 1.4), (q * 1.52, 6.25, 0.8)], 0.5, 0.20, 31 + q), s.heap([(q * 1.72, 4.86, 2.1), (q * 1.72, 4.86, 1.2), (q * 1.72, 4.86, 0.6)], 0.34, 0.14, 41 + q))
    s.add("Hull", s.heap([(-0.5, 6.29, 2.40), (0.1, 6.3, 2.38), (0.55, 6.29, 2.40)], 0.5, 0.18, 51))
    for z, y, r, q in ((3.0, 1.75, 0.34, 1), (0.2, 2.1, 0.36, 1), (-3.0, 2.3, 0.28, 1), (2.8, 2.05, 0.36, -1), (-0.4, 1.7, 0.34, -1), (-3.0, 2.25, 0.28, -1)):
        s.add("Hull", s.splat(z, y, r, q, z))
    for x, z, r in ((1.45, 3.2, 0.5), (-1.5, 3.1, 0.55), (1.9, -6.3, 0.4), (-1.9, -6.6, 0.36)):  # thin patches on the deck
        v = [(x, floor + 0.10, z)] + [(x + r * k * math.cos(a), floor + 0.012, z + 0.8 * r * k * math.sin(a)) for a, k in zip(np.linspace(0, TAU, 11)[:-1], (1, 1.15, 0.9, 1.1, 1, 0.85, 1.1, 0.95, 1.15, 0.9))]
        s.add("Hull", Mesh(v, [(0, 1 + (k + 1) % 10, 1 + k) for k in range(10)], [lin(s.color("snow"))] + [mix("#c4dcf4", "#ffffff", 0.5)] * 10))
    s.snow(9)
    s.finish({"helm": helm, "bow": [0, 0, 6.9, 0], "fish": [[2.5, 0, 2.9, RIGHT], [-2.5, 0, 2.9, -RIGHT], [1.5, 0, 6.2, RIGHT], [-1.5, 0, 6.2, -RIGHT], [-1.25, 0, -7.0, -RIGHT]],
              "stand": [[1.5, 0, -6.2, 0.3], [-1.5, 0, -6.2, -0.3], [0, 0, -7.6, 0], [0, 0, -4.7, 0], [2.5, 0, -2.4, 0.4], [-2.5, 0, -2.4, -0.4], [2.5, 0, 0.5, 0.5], [-2.5, 0, 0.5, -0.5], [0.8, 0, 3.3, 0.2], [-0.8, 0, 3.3, -0.2], [0, 0, 5.4, 0], [0, 0, 4.2, 0]]})


def round_gun(s, z, y):
    """A muzzle in a round iron ring."""
    for side in (1, -1):
        p, n = s.hull.skin(z, y, 1)
        n = unit((n[0], 0, n[2]))
        d, i, b = s.color("iron_dark"), s.color("iron"), s.color("bore")
        q = lathe([(0.42, -0.08), (0.42, 0.05), (0.36, 0.11), (0.25, 0.11), (0.21, 0.12), (0.20, 0.36), (0.27, 0.40), (0.27, 0.54), (0.23, 0.57), (0.17, 0.57), (0.14, 0.50), (0.01, 0.36)], (0, 0, 0), [d, d, d, d, i, i, i, i, i, d, b, b], (0, 0, 1), 12)
        q.move(p, math.atan2(n[0], n[2]))
        if side < 0:
            q.mirror()
        s.add("Hull", q)
        e = p + n * 0.55
        s.ports[side].append([side * e[0], e[1], e[2]])


def anchor(s, z, y, size, pocket=False):
    """An anchor hanging on both sides of the bow; pocket: in a dark niche."""
    p, n = s.hull.skin(z, y, 1)
    yaw, c = math.atan2(n[0], n[2]), s.color("iron") if pocket else s.color("iron_dark")
    pitch, k, m = -math.asin(min(max(n[1], -0.9), 0.9)), 0.14, []
    if pocket:
        m.append(slab([(0.95, -1.05), (1.05, -0.9), (1.05, 0.95), (0.95, 1.1), (-0.95, 1.1), (-1.05, 0.95), (-1.05, -0.9), (-0.95, -1.05)], 0.16, "#30333c", s.color("iron_dark")))
    m += [tube([(0, 0.75, k), (0, -0.75, k)], 0.11, c, 6), tube([(-0.38, 0.45, k), (0.38, 0.45, k)], 0.09, c, 6), torus((0, 0.88, k), 0.15, 0.055, c, (0, 0, 1), 10, 4),
          tube([(0.72 * math.cos(a), -0.12 + 0.66 * math.sin(a), k) for a in np.linspace(math.pi * 1.06, math.pi * 1.94, 9)], [0.05, 0.09, 0.11, 0.12, 0.13, 0.12, 0.11, 0.09, 0.05], c, 6)]
    for q in (-1, 1):
        m.append(slab([(-0.2, -0.16), (0.2, -0.16), (0, 0.2)], 0.12, c).move((q * 0.70, -0.20, k), roll=q * 0.35))
    for q in m:
        q.v = q.v * size
        s.add("Hull", q.move(p + n * 0.03, yaw, pitch=pitch), both_sides=True)


def radar(s, at, gray):
    """The big dish, turning round y."""
    white = lin("#eef2f7")
    m = [lathe([(0.16, -0.02), (0.22, 0.06), (0.22, 0.20), (0.12, 0.28)], (0, 0, 0), gray, around=10), ball((0.26, 0.24, 0.42), (0, 0.42, -0.22), gray, 10, 6)]
    o, u = A((0, 0.55, 0.10)), unit((0, 0.16, 1))
    m.append(lathe([(0.10, -0.06), (0.50, 0.02), (0.84, 0.20), (0.92, 0.30), (0.92, 0.37), (0.84, 0.37), (0.80, 0.30), (0.48, 0.12), (0.10, 0.06), (0.01, 0.06)], o, [gray, gray, gray, white, white, white, gray * 0.95, gray * 0.85, gray * 0.8, gray * 0.8], u, 20))
    for k in range(6):
        a = TAU * k / 6
        r = A((1.0, 0, 0)) * math.cos(a) + np.cross(u, (1.0, 0, 0)) * math.sin(a)
        m.append(tube([o + u * 0.10 + r * 0.14, o + u * 0.16 + r * 0.46, o + u * 0.35 + r * 0.80], [0.05, 0.04, 0.03], white, 4))
    m += [ball(0.16, o + u * 0.16, white, 10, 6), tube([o + u * 0.2, o + u * 0.52], 0.04, gray, 5), ball(0.08, o + u * 0.55, "#e2453a", 7, 5)]
    for q in m:
        s.add("SpinY0", q.move(at))


def crane(s, at):
    """A little crane on the roof of the house: it reaches over the stern."""
    gray, dark, o = lin("#aeb6c1"), s.color("iron_dark"), A(at, float)
    a, b = o + A((0, 0.78, -0.18)), o + A((0.75, 2.95, -2.15))
    s.add("Hull", lathe([(0.48, 0), (0.46, 0.12), (0.34, 0.16), (0.34, 0.34)], o, gray, around=12), block((0.62, 0.62, 0.72), o + A((0, 0.64, 0)), gray, 0.09), lathe([(0.17, -0.4), (0.17, 0.4)], a, dark, (1, 0, 0), 9))
    d, long = unit(b - a), np.linalg.norm(b - a)
    side = unit(np.cross(d, (0, 1, 0)))
    up = np.cross(side, d)
    edge = [lambda t, q=q, w=w: a + d * long * t + (side * q * 0.20 + up * w * 0.17) * (1 - 0.6 * t) for q, w in ((-1, -1), (1, -1), (0, 1.2))]
    for e in edge:
        s.add("Hull", tube([e(0), e(1)], 0.04, gray, 4, False))
    for i, j in ((0, 1), (1, 2), (2, 0)):
        p = [edge[i if k % 2 == 0 else j](k / 7) for k in range(8)]
        for k in range(7):
            s.add("Hull", tube([p[k], p[k + 1]], 0.025, gray, 3, False))
    s.add("Hull", lathe([(0.17, -0.07), (0.17, 0.07)], b, dark, tuple(side), 10))
    hook = b + A((0, -0.95, -0.12))
    s.line(b + A((0, 0, -0.12)), hook, r=0.022)
    s.line(o + A((0, 0.98, 0.1)), b + A((0, 0.16, 0)), r=0.02)
    s.add("Hull", ball(0.08, hook, dark, 6, 4), tube([hook + A((0, 0.12 * math.sin(t) - 0.22, 0.12 * math.cos(t))) for t in np.linspace(math.pi * 0.5, -math.pi * 0.9, 7)], 0.035, dark, 5))


# --- the ship under the balloon ---

def airship():
    main, back, fore = 2.0, 3.25, 2.55
    wall, step = -4.0, 4.1
    hull = Hull(17.0, 6.5, [(-8.5, 3.62), (-3.9, 3.42), (-2.6, 2.60), (3.3, 2.60), (4.4, 3.05), (6.4, 3.12), (8.5, 3.45)], bow=0.55, rake=(3.2, 1.7))
    s = Yard("airship", hull, {"hull": "#b87a46", "trim": "#dfa04c", "trim_dark": "#b87833", "wood": "#b57542", "deck": "#d6a064"}, 7)
    s.shell(inside_from=main)
    s.rim()
    s.stem()
    s.dressed({"blue": "#3b93d6", "blue_dark": "#2c6fae"}, lambda: s.wale(0.62, "blue", high=0.22))
    s.wale(2.34, z1=-3.5, rise=0.0, high=0.17)
    s.deck(main, wall, step)
    s.deck(back, -8.35, wall)
    s.deck(fore, step, 7.9)
    s.bulkhead(wall, main, back)
    s.bulkhead(step, main, fore, -1)
    s.door(0, wall, main, 0.98, 1.08)
    s.keep_free = [(-4.0, -1.7, main)]
    for x in (-2.0, 2.0):
        s.stairs(x, wall, wall + 1.65, main, back, 1.65)
    for x in (-1.45, 1.45):
        s.stairs(x, step, step - 0.55, main, fore, 1.5)
    ss = [q for q in hull.columns() if hull.back + 17 * q <= wall + 0.3]
    side = [hull.rim(q, 1, up=0.10) for q in ss]
    side[0][2] += 0.1
    s.balustrade(side[::-1] + [p * A((-1, 1, 1)) for p in side], 0.58)
    s.balustrade([(-1.1, back, wall - 0.02), (1.1, back, wall - 0.02)], 0.66, 0.5)
    ss = [q for q in hull.columns() if 4.5 < hull.back + 17 * q < 7.9]
    for q in (1, -1):
        s.balustrade([hull.rim(k, q, up=0.10) for k in ss], 0.44, 0.7)
    helm = s.wheel(-5.3, back)
    s.chest((-1.75, back, -7.5), 0.5)
    # the bowsprit, its net and the sail in front
    tip = A((0, 4.9, 11.5))
    s.add("Hull", tube([(0, 3.1, 7.1), (0, 3.7, 8.5), tip], [0.22, 0.20, 0.12], s.color("mast"), 8), tube([(0, 3.5, 8.05), (0, 3.66, 8.4)], 0.25, s.color("rope"), 8), ball(0.17, tip, s.color("trim"), 8, 5))
    s.spars.append((A((0, 3.9, 8.9)), A((0, 4.85, 11.2)), 0.14))
    s.dressed({"trim": "#f5aa44", "trim_dark": "#d3862f"}, lambda: s.fish_head((0, 2.4, 9.1), 1.2))
    nose = A((0, 10.85, 10.2))
    s.jib("Sail0", nose + A((0, -0.55, -0.05)), (0, 5.05, 11.15), (0, 4.35, 8.3), 0.42)
    s.rope(nose, tip, r=0.036)
    net(s, hull)
    balloon(s, nose)
    # down from the balloon: ladders of rope and little blocks
    for z in (-5.2, 0.85, 3.6):
        for q in (-1, 1):
            foot = hull.rim((z + 8.5) / 17, q, up=0.15 if z > -3 else 0.72)
            s.ratlines(foot, (q * 2.35, 8.75, z * 0.9 + 0.25), 1.05, 9)
            for k in (-0.5, 0, 0.5):
                s.add("Hull", lathe([(0.06, 0), (0.11, 0.06), (0.11, 0.26), (0.05, 0.32)], A(foot) + A((0, 0, k * 1.05)), s.color("iron"), around=6))
    s.pole((2.15, 3.6, -8.35), 3.2, flag="#e8483c", long=1.6, tall=0.8)
    wings(s, hull)
    propeller(s, (0, 2.55, -9.8))
    # fighting
    for i, g in enumerate((2.3, -0.65)):
        for q in (1, -1):
            s.gun(q, i, g, main, 1.05)
    for g in (3.6, 1.1):
        s.port_gun(g, 1.38)
    for g in (-7.3, -5.7):
        s.window(g, 2.52, 0.52, 0.60)
    for q in (-1, 1):
        s.porthole((q * 1.55, 2.35, hull.ends(2.35)[0] - 0.03), math.pi, 0.25)
        s.lantern((q * 3.2, 3.5, -8.75), 1.0, (q * 2.4, 3.4, -8.4))
    anchor(s, 5.0, 1.55, 0.72)
    s.rudder(1.2, 0.95)
    s.snow()
    s.finish({"helm": helm, "bow": [0, 0, 6.2, 0], "fish": [[2.1, 0, 0.9, RIGHT], [-2.1, 0, 0.9, -RIGHT], [1.6, 0, 5.6, RIGHT], [-1.6, 0, 5.6, -RIGHT]],
              "stand": [[1.6, 0, -6.8, 0.4], [-1.2, 0, -6.4, -0.4], [1.9, 0, -5.1, 0.3], [-1.9, 0, -5.0, -0.3], [0, 0, -2.7, 0], [0.9, 0, 0.9, 0.6], [-0.9, 0, 0.9, -0.6], [0, 0, 3.2, 0], [-1.0, 0, 5.1, -0.4], [0.9, 0, 5.1, 0.4]]})


def balloon(s, nose):
    """The big striped balloon: its cloth is the node Balloon, the ropes round it, the nose and the fins belong to the hull."""
    red, blue, yellow = "#ee4a3e", "#3f97dc", "#fcc636"
    length, r0, o, gores = 19.6, 3.15, A((0, 10.85, 0.35)), 16
    s.origin("Balloon", o)

    def radius(t):  # t = 0 at the tail .. 1 at the nose
        a = abs(t - 0.56) / (0.56 if t < 0.56 else 0.44)
        return r0 * max(1 - a ** (2.1 if t < 0.56 else 2.3), 0) ** (0.72 if t < 0.56 else 0.60)

    def at(t, a, up=0.0):
        r = radius(t) * (1 + 0.030 * abs(math.sin(a * gores / 2))) + up
        return o + A((r * math.sin(a), r * math.cos(a), (t - 0.5) * length))
    edges = [0.0, 0.05, 0.27, 0.44, 0.63, 0.80, 0.955, 1.0]
    looks = [(red, red), (blue, red), (yellow, yellow), (blue, blue), (red, red), (yellow, blue), (red, red)]
    for (a, b), (one, two), rows in zip(zip(edges, edges[1:]), looks, (2, 5, 3, 3, 3, 4, 3)):
        v, f, c, n = [], [], [], []
        ts = [0.0, 0.02, 0.05] if a == 0 else [0.955, 0.975, 0.992, 1.0] if b == 1 else [a + (b - a) * k / rows for k in range(rows + 1)]
        for g in range(gores):
            k0 = len(v)
            color = lin(one if g // 2 % 2 == 0 else two)
            for t in ts:
                slope = (radius(min(t + 0.01, 1)) - radius(max(t - 0.01, 0))) / (0.02 * length)
                for i in range(3):
                    w = TAU * (g + i / 2) / gores
                    v.append(at(t, w))
                    n.append(unit(A((math.sin(w), math.cos(w), -slope))) if 0 < t < 1 else A((0, 0, 1.0 if t else -1.0)))
                    c.append(color * (0.84 + 0.16 * min(max((v[-1][1] - o[1]) / r0 + 0.8, 0), 1)) * (0.90 if i != 1 else 1.04))
            for j in range(len(ts) - 1):
                for i in range(2):
                    p = k0 + j * 3 + i
                    f.append((p, p + 3, p + 4, p + 1))
        s.add("Hull" if b == 1 else "Balloon", Mesh(v, f, c, n=A(n), solid=True))
    rope = s.color("rope")
    m = [tube([at(t, a, 0.05) for a in np.linspace(0, TAU, 33)], 0.075, rope, 5, False) for t in edges[2:6]]
    m += [tube([at(t, a, 0.03) for a in np.linspace(0, TAU, 17)], 0.05, rope, 4, False) for t in (edges[1], edges[6])]
    for q in (-1, 1):  # along both sides, with bows hanging from it
        low = math.pi * 0.60
        m.append(tube([at(t, q * low, 0.05) for t in np.linspace(edges[2], edges[6], 16)], 0.06, rope, 4, False))
        for a, b in zip(edges[2:5], edges[3:6]):
            m.append(tube([at(a + (b - a) * u, q * (low + 0.16 * 4 * u * (1 - u)), 0.05) for u in np.linspace(0, 1, 7)], 0.045, rope, 4, False))
        m += [ball(0.15, at(t, q * low, 0.07), rope, 7, 5) for t in edges[2:6]]
    m.append(torus(nose, 0.13, 0.05, rope, (1, 0, 0), 10, 4))
    for k in range(4):  # fins: (z from the middle of the balloon, distance from its axis)
        for pts, thick, color in (([(-5.6, 1.2), (-6.6, 2.5), (-7.6, 3.15), (-8.9, 3.05), (-9.1, 2.5), (-8.6, 0.7), (-7.6, 0.5)], 0.20, red), ([(-8.25, 3.13), (-8.92, 3.06), (-9.12, 2.5), (-8.78, 1.4), (-8.15, 1.6)], 0.25, yellow)):
            m.append(upright(slab(pts, thick, color)).move(o, roll=TAU * k / 4))
    s.add("Hull", *m)


def net(s, hull):
    """A net under the bowsprit."""
    a0, a1 = A((0, 4.55, 10.7)), A((0, 3.62, 8.9))
    for q in (-1, 1):
        edge, rows, grid = hull.rim(0.90, q, up=0.05), 5, []
        for i in range(rows + 1):
            t = i / rows
            start, end = a1 + (a0 - a1) * t, edge + (A((q * 0.15, 3.3, 8.45)) - edge) * (t * 0.9)
            grid.append([start + (end - start) * u - A((0, 2.0 * u * (1 - u) * (0.4 + 0.6 * t), 0)) for u in np.linspace(0, 1, 6)])
        for line in grid:
            for p, w in zip(line, line[1:]):
                s.line(p, w, r=0.02)
        for k in range(1, 5):
            for i in range(rows):
                s.line(grid[i][k], grid[i + 1][k], r=0.02)


def wings(s, hull):
    """Wings of cloth on wooden fingers (nodes WingL, WingR, the hinge at the hull)."""
    z, y = -1.2, 1.55
    o = A((hull.half(z, y) + 0.02, y, z))
    wood, cloth, fold = s.color("wood"), lin("#fbeccb"), lin("#d9c293")
    s.add("Hull", block((0.34, 0.62, 0.9), o, s.color("trim"), 0.08), both_sides=True)
    wrist = o + A((1.9, 0.35, 0.35))
    tips = [o + A(p) for p in ((5.7, -0.25, -0.5), (5.5, -0.60, -2.8), (3.7, -0.65, -4.2), (1.4, -0.40, -3.9))]
    m = [tube([o - A((0.1, 0, 0)), (o + wrist) / 2 + A((0, 0.10, 0.06)), wrist], [0.17, 0.15, 0.13], wood, 7), ball(0.17, wrist, s.color("trim"), 8, 5)]
    lines = []
    for k, t in enumerate(tips):
        mid = (wrist + t) / 2 + A((0, 0.34 if k < 3 else 0.2, 0))
        line = [wrist, (wrist + mid) / 2 + A((0, 0.06, 0)), mid, (mid + t) / 2 + A((0, 0.06, 0)), t]
        lines.append(line)
        m.append(tube(line, [0.10, 0.085, 0.07, 0.055, 0.035], wood, 5))
    lines.append([wrist] + [o + A(p) for p in ((1.0, 0.05, -0.6), (0.65, 0.0, -1.1), (0.4, -0.05, -1.6), (0.2, -0.1, -2.1))])
    sheets, n = [], 4
    for a, b in zip(lines, lines[1:]):
        v, c, f = [], [], []
        for i in range(5):
            for k in range(n + 1):
                hang = 4 * k / n * (1 - k / n)
                p = A(a[i]) + (A(b[i]) - A(a[i])) * k / n + A((0, -0.16 * hang * i / 4, 0))
                v.append(p + (wrist - p) * 0.17 * hang * (i / 4) ** 3)
                e = 0.5 * (1 - hang) ** 3
                c.append(cloth * (1 - e) + fold * e)
        for i in range(4):
            f += [(p, p + n + 1, p + n + 2, p + 1) for p in range(i * (n + 1), i * (n + 1) + n)]
        sheets.append(Mesh(v, f, c))
    for name, q in (("WingL", 1), ("WingR", -1)):
        s.origin(name, o * A((q, 1, 1)))
        for one, kind in [(w, "paint") for w in m] + [(w, "both") for w in sheets]:
            w = copy.deepcopy(one)
            s.add(name, w.mirror() if q < 0 else w, kind=kind)


def propeller(s, at):
    """Three bright blades behind the stern (node SpinZ0)."""
    o = A(at, float)
    s.origin("SpinZ0", o)
    z = s.hull.ends(at[1])[0]
    s.add("Hull", lathe([(0.52, -0.05), (0.50, 0.14), (0.24, 0.26), (0.17, 0.30), (0.17, abs(at[2] - z) - 0.1)], (0, at[1], z), s.color("iron"), (0, 0, -1), 12))
    red, blue, yellow = "#ee4a3e", "#3f97dc", "#fcc636"
    m = [ball((0.36, 0.36, 0.40), o, red, 12, 8), ball((0.17, 0.17, 0.14), o + A((0, 0, -0.38)), yellow, 9, 5)]
    for k, (one, two) in enumerate(((yellow, red), (blue, yellow), (red, yellow))):
        v, c, f = [], [], []
        ends = ((0.22, 0.16), (0.65, 0.31), (1.15, 0.46), (1.58, 0.51), (1.58, 0.51), (1.92, 0.45), (2.16, 0.29), (2.27, 0.06))
        for i, (t, w) in enumerate(ends):
            twist = 0.55 - 0.20 * t
            for x, q in ((-w, 0), (0, 0.07), (w, 0), (0, -0.07)):
                v.append((x * math.cos(twist), t, x * math.sin(twist) + q))
                c.append(lin(one if i < 4 else two))
        for i in range(len(ends) - 1):
            f += [(i * 4 + q, i * 4 + (q + 1) % 4, (i + 1) * 4 + (q + 1) % 4, (i + 1) * 4 + q) for q in range(4)]
        f += [(3, 2, 1, 0), tuple((len(ends) - 1) * 4 + q for q in range(4))]
        m.append(Mesh(v, f, c, solid=True).move(o, roll=TAU * k / 3))
    for q in m:
        s.add("SpinZ0", q)


SHIPS = {"viking": viking, "steamer": steamer, "icebreaker": icebreaker, "airship": airship}

if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for ship in names or SHIPS:
        SHIPS[ship]()
