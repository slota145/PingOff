"""The shipyard: everything a ship of the sea adventure is made of (used by sea_ships.py and the rivals).

AXES: everything here is written as in Godot: (x, y, z), y up, the bow towards +z, port (left) = +x, y = 0 is the calm water. Metres.
A ship is built like this (complete examples: sea_ships.py):

    hull = Hull(length=16, beam=6.5, sheer=[(z, y), ...])        the shape: hull.half(z, y) = half width there, hull.top(z) = top of the solid side
    ship = Ship("galleon", hull, colors)                         colors: see COLORS, give only what differs
    ship.shell() ; ship.rim() ; ship.wale(0.6)                   planks outside and inside, the thick rail on top of them, bands round the hull
    ship.deck(2.0, -3.8, 4.0) ; ship.bulkhead(-3.8, 2.0, 3.5)    floors and walls across
    ship.stairs(x, z_top, z_bottom, y_low, y_high, wide)
    ship.balustrade(...), ship.mast(...), ship.yard(...), ship.sail(...), ship.nest(...), ship.gun(...), ship.port_gun(...), ship.lantern(...) ...
    ship.snow(...)                                               four layers
    ship.finish(spots, ...)                                      soft shadows in the corners, walking grid by rays, .glb, entry in the json

Everything goes into a node: ship.add("Hull", mesh). A node with a hinge first gets its origin: ship.origin("Rudder", (x, y, z)); positions are always
given in the ship's axes, the kit shifts them itself. Shapes (box, block, tube, sweep, lathe, ball, card...) return a Mesh: points, faces, colours.
Kinds of material: "paint" and "glow" (shines by itself); "both" = cloth, two layers of paint. Nothing else may be used in this game. In the game sails should cast no shadows."""
import copy
import json
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kart_soft import Heap, lin, mix, node, smooth  # noqa: E402,F401
from shapes import reset  # noqa: E402

A = np.array
TAU = 2 * math.pi
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
FOLDER = os.path.join(ROOT, "assets", "models", "sea")

COLORS = {
    "hull": "#bd7b4a", "hull_low": "#96593a", "seam": "#643a22", "inside": "#a4683e", "deck": "#cf9a62", "deck_seam": "#8a5a35",
    "trim": "#f5aa44", "trim_dark": "#d3862f", "mast": "#b0713f", "wood": "#b87a48", "wood_dark": "#7d4a2b", "iron": "#74716f", "iron_dark": "#46444a",
    "bore": "#15161b", "rope": "#d8bd8c", "sail": "#fff5de", "sail_fold": "#dccba6", "emblem": "#e2683f", "flag": "#e8483c", "gold": "#f8b544",
    "gold_dark": "#b07a1f", "glow": "#ffd873", "glow_edge": "#ff9d2e", "pane": "#ffe9a6", "snow": "#ffffff", "snow_low": "#c4dcf4",
}
BUNTING = ("#e8483c", "#3f8fe0", "#f5bf35", "#4bb457", "#9a5fd0")
WALL = 0.2  # thickness of the side above the deck
REACH = 0.45  # radius of a walking penguin


def steps(points, z):
    """A soft curve through (z, y) with level pieces staying level."""
    zs, ys = [p[0] for p in points], [p[1] for p in points]
    if z <= zs[0]:
        return ys[0]
    for a, b, p, q in zip(zs, zs[1:], ys, ys[1:]):
        if z <= b:
            return p + (q - p) * float(smooth(a, b, z))
    return ys[-1]


# --- meshes ---

def single(c):
    """One colour, not a list of them."""
    return isinstance(c, str) or len(c) == 3 and isinstance(c[0], (int, float, np.floating))


CLOTH = ("Sail", "Flag")  # nodes made bigger by Ship.big()


class Mesh:
    """v: points, f: faces, c: one colour for every face, or for every point (then `own` is False)."""

    def __init__(self, v, f, c, flat=False, n=None, solid=False):
        """solid: a closed body, its faces are turned outwards by themselves."""
        self.v = np.asarray(v, float).reshape(-1, 3)
        self.f, self.flat, self.n, self.solid = [tuple(int(i) for i in q) for q in f], flat, n, solid
        self.c = A([lin(q) for q in ([c] * len(self.v) if single(c) else c)])
        self.outwards()

    def outwards(self):
        if self.solid:
            v = self.v - self.v.mean(0)
            if sum(np.dot(v[q[0]], np.cross(v[q[k]], v[q[k + 1]])) for q in self.f for k in range(1, len(q) - 1)) < 0:
                self.f = [q[::-1] for q in self.f]
        return self

    def move(self, at=(0, 0, 0), yaw=0.0, size=1.0, pitch=0.0, roll=0.0):
        """Turned round z (roll), x (pitch), then y (yaw: 0 looks along +z), then put down at `at`."""
        r = rot(yaw, pitch, roll)
        self.v = (self.v * A(size, float)) @ r.T + A(at, float)
        if self.n is not None:
            self.n = np.asarray(self.n, float) @ r.T
        return self

    def mirror(self):
        self.v = self.v * A((-1, 1, 1))
        self.f = [q[::-1] for q in self.f]
        if self.n is not None:
            self.n = np.asarray(self.n) * A((-1, 1, 1))
        return self

    def tint(self, f):
        """f(point) -> factor or colour factor."""
        if len(self.c) == len(self.v):
            self.c = A([c * f(p) for c, p in zip(self.c, self.v)])
        return self


def rot(yaw=0.0, pitch=0.0, roll=0.0):
    cy, sy, cp, sp, cr, sr = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)
    return A([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ A([[1, 0, 0], [0, cp, -sp], [0, sp, cp]]) @ A([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]])


def unit(a):
    a = np.asarray(a, float)
    return a / max(np.linalg.norm(a), 1e-9)


def box(size, at, color, top=None):
    """12 triangles, hard edges. top: another colour of its upper face."""
    x, y, z = (q / 2 for q in size)
    v = [(sx * x, sy * y, sz * z) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return Mesh(v, f, [color, color, color, color if top is None else top, color, color], True, solid=True).move(at)


def block(size, at, color, soft=0.05):
    """A box with rounded edges (44 triangles): for what is seen from near."""
    h = A(size) / 2
    s = min(soft, *(h * 0.9))
    v, own = [], {}
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                for a in range(3):
                    own[(sx, sy, sz, a)] = len(v)
                    p = A((sx, sy, sz)) * (h - s)
                    p[a] = (sx, sy, sz)[a] * h[a]
                    v.append(p)
    f = []
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3
        for s0 in (-1, 1):
            ring = []
            for sb, sc in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                k = [0, 0, 0]
                k[a], k[b], k[c] = s0, sb, sc
                ring.append(own[(*k, a)])
            f.append(ring if s0 > 0 else ring[::-1])
            for s1 in (-1, 1):  # the edge between a and b
                k0, k1 = [0, 0, 0], [0, 0, 0]
                k0[a] = k1[a] = s0
                k0[b] = k1[b] = s1
                k0[c], k1[c] = -1, 1
                q = [own[(*k0, a)], own[(*k0, b)], own[(*k1, b)], own[(*k1, a)]]
                f.append(q if s0 * s1 > 0 else q[::-1])
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                q = [own[(sx, sy, sz, a)] for a in range(3)]
                f.append(q if sx * sy * sz > 0 else q[::-1])
    return Mesh(v, f, [color] * len(v), solid=True).move(at)


def tube(path, radius, color, around=6, caps=True, squash=1.0):
    """A rope, spar or pole along points. radius and color: one or one for every point."""
    path = np.asarray(path, float)
    n = len(path)
    r = radius if hasattr(radius, "__len__") else [radius] * n
    c = [color] * n if single(color) else color
    way = np.gradient(path, axis=0)
    side = np.cross(unit(way[0]), (0, 1, 0) if abs(unit(way[0])[1]) < 0.9 else (0, 0, 1))
    v, f, col = [], [], []
    for i in range(n):
        d = unit(way[i])
        side = unit(side - d * np.dot(side, d))
        up = np.cross(side, d)
        for k in range(around):
            a = TAU * (k + 0.5) / around
            v.append(path[i] + r[i] * (side * math.cos(a) + up * math.sin(a) * squash))
            col.append(c[i])
    for i in range(n - 1):
        for k in range(around):
            j = (k + 1) % around
            f.append((i * around + k, i * around + j, (i + 1) * around + j, (i + 1) * around + k))
    if caps:
        for i, back in ((0, False), (n - 1, True)):
            base = len(v)
            v.append(path[i])
            col.append(c[i])
            for k in range(around):
                q = (i * around + k, i * around + (k + 1) % around, base)
                f.append(q if back else q[::-1])
    return Mesh(v, f, col, solid=True)


def sweep(path, profile, color, closed=False, caps=True, flat=False, bottom=True):
    """A bar with the cross section `profile` [(aside, up), ...] (counter clockwise, seen looking back along the path) along points. The sides stay level and corners are
    mitred. aside > 0 is to the right of the way. color: one, or f(k of the profile, point) -> colour. bottom=False leaves out the side between the last and the first point of the profile."""
    path = np.asarray(path, float)
    n, m = len(path), len(profile)
    v, c = [], []
    for i in range(n):
        a = path[i] - path[i - 1] if i or closed else path[1] - path[0]
        b = path[(i + 1) % n] - path[i] if i < n - 1 or closed else a
        a, b = unit(a), unit(b)
        d = unit(a + b)
        flat_way = unit((d[0], 0, d[2])) if abs(d[0]) + abs(d[2]) > 1e-6 else A((0, 0, 1.0))
        side = A((-flat_way[2], 0, flat_way[0]))
        up = unit(np.cross(side, d))
        pa, pb = unit((a[0], 0, a[2])), unit((b[0], 0, b[2]))
        stretch = 1 / max(math.sqrt(max((1 + float(np.dot(pa, pb))) / 2, 0)), 0.6)
        for k, (q, w) in enumerate(profile):
            p = path[i] + side * q * stretch + up * w
            v.append(p)
            c.append(color(k, p) if callable(color) else color)
    f = []
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        for k in range(m if bottom else m - 1):
            q = (k + 1) % m
            f.append((i * m + k, i * m + q, j * m + q, j * m + k))
    if caps and not closed:
        f.append(tuple(range(m))[::-1])
        f.append(tuple((n - 1) * m + k for k in range(m)))
    return Mesh(v, f, c, flat, solid=True)


def bar(wide, high, soft=0.05):
    """A cross section for sweep(), standing on 0, rounded above; use it with bottom=False."""
    w, s = wide / 2, min(soft, high * 0.45, wide * 0.45)
    return [(w, 0), (w, high - s), (w - s, high), (-w + s, high), (-w, high - s), (-w, 0)]


def lathe(profile, at, color, along=(0, 1, 0), around=10, closed=True):
    """Turned round `along` from (radius, distance); color: one or one for every point of the profile."""
    d = unit(along)
    side = unit(np.cross(d, (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0)))
    up = np.cross(side, d)
    v, c, f = [], [], []
    m = len(profile)
    cc = [color] * m if single(color) else color
    for (r, h), q in zip(profile, cc):
        for k in range(around):
            a = TAU * k / around
            v.append(A(at, float) + d * h + r * (side * math.cos(a) + up * math.sin(a)))
            c.append(q)
    for i in range(m - 1):
        for k in range(around):
            j = (k + 1) % around
            f.append((i * around + k, (i + 1) * around + k, (i + 1) * around + j, i * around + j))
    if closed:
        for i, back in ((0, True), (m - 1, False)):
            if profile[i][0] > 0.004:
                q = tuple(i * around + k for k in range(around))
                f.append(q if back else q[::-1])
    return Mesh(v, f, c, solid=True)


def ball(size, at, color, around=10, rings=6, low=None):
    """An ellipsoid; low: colour of its underside."""
    size = A(size if hasattr(size, "__len__") else (size,) * 3, float)
    v, c, f = [(0, -1, 0)], [color if low is None else low], []
    for i in range(1, rings):
        b = -math.pi / 2 + math.pi * i / rings
        for k in range(around):
            a = TAU * k / around
            v.append((math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)))
            c.append(mix(color if low is None else low, color, i / rings * 1.3))
    v.append((0, 1, 0))
    c.append(color)
    top = 1 + (rings - 2) * around
    for k in range(around):
        j = (k + 1) % around
        f += [(0, 1 + j, 1 + k), (len(v) - 1, top + k, top + j)]
        for i in range(rings - 2):
            a = 1 + i * around
            f.append((a + k, a + j, a + around + j, a + around + k))
    return Mesh(A(v) * size, f, c, solid=True).move(at)


def torus(at, radius, thick, color, along=(0, 0, 1), around=14, sides=5):
    d = unit(along)
    side = unit(np.cross(d, (0, 1, 0) if abs(d[1]) < 0.9 else (1, 0, 0)))
    up = np.cross(d, side)
    v, f = [], []
    for i in range(around):
        a = TAU * i / around
        o = side * math.cos(a) + up * math.sin(a)
        for k in range(sides):
            b = TAU * k / sides
            v.append(A(at, float) + o * (radius + thick * math.cos(b)) + d * thick * math.sin(b))
    for i in range(around):
        for k in range(sides):
            f.append((i * sides + k, ((i + 1) % around) * sides + k, ((i + 1) % around) * sides + (k + 1) % sides, i * sides + (k + 1) % sides))
    return Mesh(v, f, color, solid=True)


def card(points, color, middle=None):
    """A flat piece from its outline (convex, or seen well from its middle): a fan. middle: colour there."""
    p = np.asarray(points, float)
    return Mesh([p.mean(0), *p], [(0, 1 + i, 1 + (i + 1) % len(p)) for i in range(len(p))], [color if middle is None else middle] + [color] * len(p), True)


def slab(outline, thick, color, edge=None):
    """An outline [(x, y), ...] (counter clockwise, seen from +z) with thickness along z, front at +thick / 2."""
    n = len(outline)
    v = [(x, y, s * thick / 2) for s in (1, -1) for x, y in outline]
    m = np.mean(outline, 0)
    v += [(m[0], m[1], thick / 2), (m[0], m[1], -thick / 2)]
    f = [(2 * n, i, (i + 1) % n) for i in range(n)] + [(2 * n + 1, n + (i + 1) % n, n + i) for i in range(n)]
    f += [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
    return Mesh(v, f, [color] * (2 * n) + [color if edge is None else edge] * n, True, solid=True)


# --- the shape of a ship ---

class Hull:
    """length and beam over everything of wood without the bowsprit; keel: lowest y; sheer: [(z, y), ...] top of the solid side, joined by soft steps;
    planks: number of planks below the line `line` (y in the middle, how much it rises at the ends); stern: width of the stern (0..1 of the beam);
    bow: how blunt the bow is (0.4 = tub, 0.9 = sharp); rake: how far the bow and the stern go back under water."""

    def __init__(self, length, beam, sheer, keel=-1.7, planks=7, line=(1.7, 0.5), stern=0.80, bow=0.62, rake=(3.4, 1.7), wide_at=0.45, tumble=0.08):
        self.length, self.beam, self.sheer, self.keel, self.planks = length, beam, sheer, keel, planks
        self.line_, self.stern, self.bow, self.rake, self.wide_at, self.tumble = line, stern, bow, rake, wide_at, tumble
        self.high = max(y for _, y in sheer)
        self.back, self.front = -length / 2, length / 2

    def top(self, z):
        return steps(self.sheer, z)

    def line(self, z):
        return min(self.line_[0] + self.line_[1] * abs(z / self.front) ** 2.2, self.top(z) - 0.05)

    def level(self, y):
        return min(max((y - self.keel) / (self.high - self.keel), 0.0), 1.0)

    def ends(self, y):
        """z of the stern and of the bow at this height."""
        h = 1 - self.level(y)
        return self.back + self.rake[1] * h ** 1.3, self.front - self.rake[0] * h ** 2.2

    def z(self, s, y):
        a, b = self.ends(y)
        return a + (b - a) * s

    def at(self, s, y):
        """Half width at s = 0 (stern) .. 1 (bow)."""
        h, m = self.level(y), self.wide_at
        s = min(max(s, 0.0), 1.0)
        wide = (1 - (1 - min(h / 0.6, 1)) ** 2.4) ** 0.55 * (1 - self.tumble * max((h - 0.6) / 0.4, 0) ** 2)
        if s < m:
            e = self.stern * (0.62 + 0.38 * min(h / 0.7, 1))
            plan = e + (1 - e) * (1 - (1 - s / m) ** 2)
        else:
            plan = max(1 - ((s - m) / (1 - m)) ** 2.5, 0) ** self.bow
        return self.beam / 2 * wide * plan

    def half(self, z, y):
        a, b = self.ends(y)
        return 0.0 if z > b else self.at((z - a) / (b - a), y)

    def skin(self, z, y, side=1):
        """A point outside on the planks and the direction away from the ship there."""
        p = A((self.half(z, y), y, z))
        a = A((self.half(z + 0.1, y), y, z + 0.1)) - A((self.half(z - 0.1, y), y, z - 0.1))
        b = A((self.half(z, y + 0.1), y + 0.1, z)) - A((self.half(z, y - 0.1), y - 0.1, z))
        n = unit(np.cross(b, a))
        return p * A((side, 1, 1)), n * A((side, 1, 1))

    def columns(self, many=12):
        """s of the ribs: closer at the bow and at the steps of the sheer."""
        s = set(np.round(np.linspace(0, 1, many + 1)[:-1], 4)) | {0.90, 0.965, 0.99, 1.0}
        for (a, p), (b, q) in zip(self.sheer, self.sheer[1:]):
            if abs(p - q) > 0.25 and b - a < self.length * 0.2:
                s |= {round((a + (b - a) * k - self.back) / self.length, 4) for k in (0, 0.3, 0.65, 1)}
        out = []
        for q in sorted(s):
            if not out or q - out[-1] > 0.016 or q == 1.0:
                out.append(q)
        return out

    def rim(self, s, side=1, inside=WALL / 2, up=0.0):
        """A point in the middle of the top of the solid side."""
        y = self.top(self.back + self.length * s)
        return A((side * max(self.at(s, y) - inside, 0.0), y + up, self.z(s, y) - (inside if s > 0.97 else 0)))


# --- the ship ---

class Ship:
    ## The player's ships can be painted and get another figure at the bow (the shipyard of the game): sea_ships.py sets these to "Planks" and "Figure".
    planks = "Hull"
    figures = "Hull"

    def __init__(self, name, hull, colors=None, seed=5):
        reset()
        self.cloths = {}  # Sail* -> [top, bottom, width at the top, width at the bottom] of every square sail in it, from the node
        self.figure = None
        self.name, self.hull = name, hull
        self.colors = {**COLORS, **(colors or {})}
        self.nodes = {}  # name -> [(kind, Mesh)]
        self.origins = {"Hull": A((0.0, 0, 0))}
        self.turned = {}
        self.rnd = random.Random(seed)
        self.decks = []  # (y, z0, z1)
        self.rails = []  # curves for the snow: (points, width)
        self.spars = []
        self.ports = {1: [], -1: []}
        self.gunners = {1: [], -1: []}
        self.tops = 0.0
        self.grown = None  # big()
        self.tally = {}  # triangles put down by every function

    # basics

    def color(self, name):
        return self.colors.get(name, name)

    def origin(self, name, at, turned=0.0):
        """The hinge of a node, in the ship's axes. turned: the node itself is turned round y (its own z then points there)."""
        self.origins[name] = self.up(at) if name.startswith(CLOTH) else A(at, float)
        self.turned[name] = turned

    def big(self, wide, high, low, fore, deep=1.35):
        """Big sails: everything in the rigging above `low` is made so much wider and higher. fore: z of the front mast; from there to the tip of the bowsprit
        it gets less and less. Cloth (Sail*, Flag*) is made bigger in add(), the rest is asked by its own function."""
        self.grown = (wide, high, low, fore + 0.7, deep)

    def up(self, p):
        """Where a point of the rigging goes."""
        x, y, z = (float(q) for q in p)
        if self.grown is None or y <= self.grown[2]:
            return A((x, y, z))
        wide, high, low, fore, _ = self.grown
        t = min(max((z - fore) / max(self.hull.front * 1.25 - fore, 0.1), 0.0), 1.0)
        k = (1 - t) * 1.0
        s = min((y - low) / 0.7, 1.0)
        return A((x * (1 + (wide - 1) * s * k), low + (y - low) * (1 + (high - 1) * k), z))

    def add(self, name, *meshes, kind="paint", both_sides=False, cloth=False):
        """both_sides: also mirrored to starboard. kind="both": cloth, see cloth_sides()."""
        who = sys._getframe(1).f_code.co_name
        if self.grown is not None and (cloth or name.startswith(CLOTH)):
            for m in meshes:
                m.v = np.array([self.up(p) for p in m.v])
                if name.startswith("Sail") and not self.turned.get(name):
                    z = self.origins[name][2]
                    m.v[:, 2] = z + (m.v[:, 2] - z) * self.grown[4]
        if kind == "both":
            kind, meshes = "paint", sum([self.cloth_sides(m) for m in meshes], [])
        for m in meshes:
            self.tally[who] = self.tally.get(who, 0) + sum(len(q) - 2 for q in m.f) * (1 + both_sides)
            if name not in self.origins:
                self.origins[name] = A((0.0, 0, 0))
            self.nodes.setdefault(name, []).append((kind, m.outwards()))
            if both_sides:
                n = copy.deepcopy(m)
                self.nodes[name].append((kind, n.mirror()))

    @staticmethod
    def cloth_sides(m):
        """Cloth is drawn as two layers, front and back; their normals are bent upwards, so that both sides look sunny and soft (and one material is enough)."""
        if m.n is None:
            m.n = np.zeros_like(m.v)
            for q in m.f:
                m.n[list(q)] += np.cross(m.v[q[1]] - m.v[q[0]], m.v[q[2]] - m.v[q[0]])
        n = m.n / np.maximum(np.linalg.norm(m.n, axis=1, keepdims=True), 1e-9)
        q = m.f[0]
        if np.dot(np.cross(m.v[q[1]] - m.v[q[0]], m.v[q[2]] - m.v[q[0]]), n[q[0]]) < 0:
            m.f = [q[::-1] for q in m.f]
        out = []
        for s in (1, -1):
            b = s * n * 0.55 + A((0, 0.8, 0))
            out.append(Mesh(m.v, m.f if s > 0 else [q[::-1] for q in m.f], m.c, n=b / np.linalg.norm(b, axis=1, keepdims=True)))
        return out

    def vary(self, color, much=0.10):
        """The same wood, another board."""
        k = 1 + self.rnd.uniform(-much, much)
        return lin(self.color(color)) * A((k, k * (1 + self.rnd.uniform(-0.03, 0.03)), k))

    # hull

    def shell(self, many=12, inside_from=None, board=0.48):
        """Planks outside (each lies a little over the one below it), the flat stern, the inner side of the walls from inside_from (default: the lowest deck
        given later is not known yet, so say it if it is not 2.0), stem and keel."""
        h, ss = self.hull, self.hull.columns(many)
        zn = [h.back + h.length * s for s in ss]
        rows = []  # y of every row in every column
        for k in range(h.planks + 1):
            q = (k / h.planks) ** 0.9
            rows.append([h.keel + (h.line(z) - h.keel) * q for z in zn])
        k = 1
        while min(h.line(z) + board * (k - 1) - h.top(z) for z in zn) < 0:
            rows.append([min(h.line(z) + board * k, h.top(z)) for z in zn])
            k += 1
        lap = 0.035
        for r in range(len(rows) - 1):
            v, c, f = [], [], []
            deep = max(rows[r + 1]) < 0.25  # always under water: simple
            cut = self.rnd.randrange(3, 7)
            shade = self.vary("hull")
            for j, s in enumerate(ss):
                lo, hi = rows[r][j], rows[r + 1][j]
                if j == cut:
                    shade = self.vary("hull")
                    cut += self.rnd.randrange(3, 7)
                    if not deep and j < len(ss) - 1 and hi - lo > 0.05:  # the end of a board: a dark line
                        z = h.z(s, lo)
                        p, n = h.skin(z, lo + 0.03)
                        q, _ = h.skin(h.z(s, hi), hi - 0.02)
                        w = A((0, 0, 0.022))
                        self.add(self.planks, Mesh([p + n * 0.045 - w, p + n * 0.045 + w, q + n * 0.022 + w, q + n * 0.022 - w], [(0, 1, 2, 3)], self.color("seam")), both_sides=True)
                low = smooth(0.35, -0.5, lo)
                tone = shade * (1 - low) + lin(self.color("hull_low")) * low
                seam = min(0.045, (hi - lo) * 0.5)
                for y, out, q in ((lo, 0.0, self.color("seam")), (lo + seam, lap, tone * 0.86), (hi + (0.02 if hi - lo > 0.05 else 0), -0.004, tone * 1.08)):
                    v.append((h.at(s, y) + (out if s < 1 else 0), y, h.z(s, y) + out * float(s > 0.9)))
                    c.append(q)
            for j in range(len(ss) - 1):
                for i in range(2):
                    a, b = j * 3 + i, (j + 1) * 3 + i
                    if deep:
                        if i == 0:
                            f.append((a, a + 2, b + 2, b))
                        continue
                    if np.linalg.norm(A(v[a]) - v[a + 1]) + np.linalg.norm(A(v[b]) - v[b + 1]) > 0.02:
                        f.append((a, a + 1, b + 1, b))
            m = Mesh(v, f, c)
            self.add(self.planks, m, both_sides=True)
            # the stern
            lo, hi = rows[r][0], rows[r + 1][0]
            if hi - lo > 0.02:
                tone = self.vary("hull")
                e = min(0.045, (hi - lo) / 2)
                v, c = [], []
                for y, out, q in ((lo, 0.0, self.color("seam")), (lo + e, lap, tone * 0.86), (hi, 0.0, tone * 1.08)):
                    for x in (-1, 1):
                        v.append((x * (h.at(0, y) + 0.01), y, h.z(0, y) - out))
                        c.append(q)
                self.add(self.planks, Mesh(v, [(0, 2, 3, 1), (2, 4, 5, 3)], c))
        for x in (-1, 1):  # posts at the corners of the stern
            ys = [h.keel + 0.3] + [q[0] for q in rows[2::2]] + [h.top(h.back)]
            self.add("Hull", tube([(x * h.at(0, y), y, h.z(0, y)) for y in ys], 0.13, self.color("trim"), 4, False))
        # inside
        low = 2.0 if inside_from is None else inside_from
        v, c = [], []
        for s in ss:
            y1 = max(h.top(h.back + h.length * s), low + 0.01)
            for q in (0.0, 1.0):
                y = low - 0.05 + (y1 - low + 0.05) * q
                x = max(h.at(s, y) - WALL, 0)
                v.append((x, y, h.z(s, y) - (WALL if s > 0.97 else 0)))
                c.append(lin(self.color("inside")) * (0.80 + 0.2 * q))
        self.add("Hull", Mesh(v, [(j * 2, j * 2 + 2, j * 2 + 3, j * 2 + 1) for j in range(len(ss) - 1)], c), both_sides=True)
        y = [low - 0.05, h.top(h.back)]
        self.add("Hull", Mesh([(x * (h.at(0, q) - 0.02), q, h.z(0, q) + WALL) for q in y for x in (-1, 1)], [(0, 1, 3, 2)], self.color("inside")))

    def stem(self, color="trim", wide=0.34, up=0.05):
        """The thick timber in front and under the keel."""
        h = self.hull
        top = h.top(h.front) + up
        ys = [top - (top - h.keel) * q for q in (0, 0.2, 0.4, 0.55, 0.7, 0.82, 0.92, 0.98, 1)]
        path = [(0, y, h.ends(y)[1] - 0.05) for y in ys] + [(0, h.keel, h.ends(h.keel)[0])]
        v, f, c = [], [], []
        for i, p in enumerate(path):
            a, b = A(path[max(i - 1, 0)]), A(path[min(i + 1, len(path) - 1)])
            d = unit(b - a)
            out = A((0, -d[2], d[1])) if i else A((0, 0, 1.0))
            out = out if np.dot(out, (0, -0.4, 1)) > 0 else -out
            for x, q in ((-wide / 2, -0.12), (-wide / 2, 0.12), (-wide / 4, 0.2), (wide / 4, 0.2), (wide / 2, 0.12), (wide / 2, -0.12)):
                v.append(A(p) + A((x, 0, 0)) + out * q)
                c.append(lin(self.color(color)) * (1 if p[1] > 0.2 else 0.8))
        n = 6
        for i in range(len(path) - 1):
            for k in range(n - 1):
                f.append((i * n + k, i * n + k + 1, (i + 1) * n + k + 1, (i + 1) * n + k)[::-1])
        f.append((0, 1, 2, 3, 4, 5)[::-1])
        self.add("Hull", Mesh(v, f, c))

    def loop(self, s0=0.0, up=0.0, inside=WALL / 2):
        """The top of the side as one closed way: port stern, bow, starboard, across the stern."""
        ss = [s for s in self.hull.columns() if s >= s0]
        port = [self.hull.rim(s, 1, inside, up) for s in ss]
        path = port + [p * A((-1, 1, 1)) for p in port[-2::-1]]
        for p in (path[0], path[-1]) if s0 == 0 else ():
            p[2] += inside
        return path

    def rim(self, wide=0.36, high=0.2, color="trim"):
        """The thick rail lying on the walls all round."""
        dark, light = lin(self.color(color + "_dark") if color + "_dark" in self.colors else self.color(color)), lin(self.color(color))
        path = self.loop(up=-0.04)
        self.add("Hull", sweep(path, bar(wide, high, 0.06), lambda k, p: light if k in (1, 2, 3, 4) else dark, closed=True, bottom=False))
        half = path[:len(path) // 2 + 1]
        self.rails.append((A([p + A((0, high - 0.02, 0)) for p in half]), wide))

    def wale(self, y, color="trim", high=0.2, thick=0.09, rise=None, z0=None, z1=None, stern=True):
        """A band round the outside: y in the middle, rising to the ends like the planks. stern: also across it."""
        h = self.hull
        rise = h.line_[1] if rise is None else rise
        z0 = h.back if z0 is None else z0
        path = []
        for s in h.columns():
            z = h.back + h.length * s
            if z0 - 0.01 <= z <= (h.front if z1 is None else z1):
                q = y + rise * abs(z / h.front) ** 2.2
                path.append((h.at(s, q) + 0.02, q, h.z(s, q)))
        a, b = lin(self.color(color)), lin(self.color(color + "_dark") if color + "_dark" in self.colors else self.color(color))
        pro = [(-0.05, -high / 2), (thick, -high / 2 + 0.05), (thick, high / 2 - 0.05), (-0.05, high / 2)]
        # aside > 0 is to the right of the way (towards the bow), port is on the left
        m = sweep(path, [(-q, w) for q, w in pro], lambda k, p: (a if k else b * 0.5 + a * 0.5) * (1 if p[1] > 0 else 0.85), bottom=False)
        self.add("Hull", m, both_sides=True)
        if stern and z0 == h.back:
            q = y + rise
            self.add("Hull", block((2 * h.at(0, q) + 0.16, high, thick * 2), (0, q, h.z(0, q) - 0.03), self.color(color), 0.04))
        return path

    # inside

    def deck(self, y, z0, z1, board=0.42, color="deck", edge=True):
        """A floor of boards from wall to wall."""
        h = self.hull
        self.decks.append((y, z0, z1))
        n = int(math.ceil((h.beam / 2) / board))
        zs = list(np.linspace(z0, z1, max(int((z1 - z0) / 1.25), 3) + 1))
        wall = [max(h.half(z, y) - WALL * 0.6, 0.0) for z in zs]
        gap = 0.028
        for k in range(-n, n):
            x0, x1 = k * board, (k + 1) * board
            v, c, f = [], [], []
            tone, cut = self.vary(color, 0.07), self.rnd.randrange(1, 5)
            for j, z in enumerate(zs):
                w = wall[j]
                a, b = min(max(x0, -w), w), min(max(x1 - gap, -w), w)
                e = min(max(x1, -w), w)
                for twice in range(2 if j == cut and 0 < j < len(zs) - 1 else 1):
                    if twice:  # a new board begins
                        tone = self.vary(color, 0.07)
                        cut += self.rnd.randrange(2, 5)
                    v += [(a, y, z), (b, y, z), (b, y, z), (e, y, z)]
                    dark = lin(self.color(color + "_seam"))
                    c += [tone, tone, dark, dark]
                    if len(v) >= 8 and not twice:
                        o = len(v) - 8
                        for i in (0, 2):
                            q = (o + i, o + 4 + i, o + 5 + i, o + 1 + i)
                            if abs(v[q[0]][0] - v[q[3]][0]) + abs(v[q[1]][0] - v[q[2]][0]) > 0.01:
                                f.append(q)
                    if twice:
                        self.add("Hull", Mesh([(a, y + 0.004, z - 0.015), (a, y + 0.004, z + 0.015), (b, y + 0.004, z + 0.015), (b, y + 0.004, z - 0.015)], [(0, 1, 2, 3)], dark))
            if f:
                self.add("Hull", Mesh(v, f, c, True))

    def bulkhead(self, z, low, high, look=1, color="wood", board=0.42, trim="trim", lip=0.12):
        """A wall across, seen from +z (look = 1) or from behind (-1), with a beam on its upper edge."""
        h = self.hull
        w = min(h.half(z, low), h.half(z, high)) - WALL * 0.6
        n = max(int(2 * w / board), 2)
        for k in range(n):
            x0, x1 = -w + 2 * w * k / n, -w + 2 * w * (k + 1) / n
            tone = self.vary(color)
            q = [(x0, low, z), (x1 - 0.03, low, z), (x1 - 0.03, high, z), (x0, high, z)]
            s = [(x1 - 0.03, low, z), (x1, low, z), (x1, high, z), (x1 - 0.03, high, z)]
            for p, c in ((q, [tone * 0.8, tone * 0.8, tone, tone]), (s, self.color("wood_dark"))):
                self.add("Hull", Mesh(p, [(0, 1, 2, 3) if look > 0 else (3, 2, 1, 0)], c))
        if trim:
            self.add("Hull", block((2 * w, 0.16, lip * 2), (0, high - 0.085, z), self.color(trim), 0.04))

    def stairs(self, x, z_top, z_bottom, low, high, wide=1.4, color="wood", sides=(True, True)):
        """Steps between two floors along z, closed below. sides: a slanted board at -x and at +x."""
        n = max(int(round((high - low) / 0.27)), 1)
        for k in range(n - 1 if n > 1 else 1):
            q = (k + 1) / n
            z0 = z_bottom + (z_top - z_bottom) * k / (n - 1 if n > 1 else 1)
            y = low + (high - low) * q
            z1 = z_top
            tone = self.vary(color, 0.06)
            m = box((wide, 0.09, abs(z0 - z1) + 0.05), (x, y - 0.045, (z0 + z1) / 2), tone, lin(self.color("deck")) * 1.04)
            zz, x0, x1 = z0 + (0.05 if z_top > z_bottom else -0.05), x - wide / 2, x + wide / 2
            y0 = max(y - (high - low) / n - 0.1, low - 0.01)
            riser = Mesh([(x0, y0, zz), (x1, y0, zz), (x1, y - 0.05, zz), (x0, y - 0.05, zz)], [(0, 1, 2, 3) if z_top < z_bottom else (3, 2, 1, 0)], self.color("wood_dark"))
            self.add("Hull", m, riser)
        way = 1 if z_top > z_bottom else -1
        for s, on in ((-1, sides[0]), (1, sides[1])):
            if on:
                rise = (high - low) / n
                p = [(z_bottom - way * 0.12, low), (z_bottom - way * 0.12, low + rise + 0.12), (z_top, high + 0.12), (z_top, low)]
                m = slab(p, 0.10, self.color("wood"), self.color("trim"))
                m.v = np.stack([m.v[:, 2] + x + s * (wide / 2 + 0.0), m.v[:, 1], m.v[:, 0]], 1)
                self.add("Hull", m)
        return self

    def door(self, x, z, low, wide=0.95, high=1.3, look=1):
        """A round-topped door in a wall."""
        def arch(w, h, n=8):
            r = w / 2
            return [(-r, 0), (r, 0)] + [(r * math.cos(a), h - r + r * math.sin(a)) for a in np.linspace(0, math.pi, n)]
        m = [slab(arch(wide, high), 0.10, self.color("trim"), self.color("trim_dark")).move((x, low, z)),
             slab(arch(wide - 0.2, high - 0.1), 0.14, self.color("wood_dark")).move((x, low, z))]
        n = 3
        for k in range(n):
            w = (wide - 0.26) / n
            xx = -((wide - 0.26) / 2) + w * (k + 0.5)
            hh = high - 0.16 - (0.18 if k != 1 else 0.02)
            m.append(box((w - 0.03, hh, 0.04), (x + xx, low + hh / 2, z + 0.08 * look), self.vary("wood")))
        m.append(ball(0.05, (x + wide * 0.26, low + high * 0.45, z + 0.13 * look), self.color("gold"), 6, 4))
        self.add("Hull", *m)

    def grating(self, x, z, y, wide=1.3, long=1.3, bars=5):
        """A hatch in the floor: flat, one may walk on it."""
        m = [box((wide, 0.03, long), (x, y + 0.0, z), lin(self.color("wood_dark")) * 0.45)]
        for k in range(bars):
            q = -0.5 + (k + 0.5) / bars
            m.append(box((0.10, 0.03, long), (x + q * wide, y + 0.025, z), self.color("wood")))
            m.append(box((wide, 0.03, 0.10), (x, y + 0.030, z + q * long), self.color("wood")))
        for s in (-1, 1):
            m += [box((0.12, 0.07, long + 0.24), (x + s * (wide / 2 + 0.06), y + 0.02, z), self.color("wood")), box((wide, 0.07, 0.12), (x, y + 0.02, z + s * (long / 2 + 0.06)), self.color("wood"))]
        for q in m:
            q.solid = False
            q.f, q.c = [q.f[3]] if q is m[0] else [q.f[i] for i in (0, 1, 3, 4, 5)], q.c[:1] if q is m[0] else q.c[:5]
        self.add("Hull", *m)

    def balustrade(self, path, up=0.62, gap=0.66, color="wood", rail="trim", wide=0.26, around=6, snowy=True):
        """Turned little posts and a rail on them; path: points on the floor or on the rim."""
        path = [A(p, float) for p in path]
        top = [p + A((0, up - 0.14, 0)) for p in path]
        self.add("Hull", sweep(top, bar(wide, 0.15, 0.05), self.color(rail), bottom=False))
        if snowy:
            self.rails.append((A(top) + A((0, 0.14, 0)), wide))
        high = up - 0.12
        if np.linalg.norm(path[0] - path[-1]) > 0.1:
            for p in (path[0], path[-1]):
                self.add("Hull", box((0.2, up + 0.06, 0.2), p + A((0, (up + 0.06) / 2, 0)), self.color(rail)))
        for a, b in zip(path, path[1:]):
            long = np.linalg.norm(b - a)
            n = max(int(round(long / gap)), 1)
            for k in range(n):
                p = a + (b - a) * (k + 0.5) / n
                self.add("Hull", lathe([(0.06, 0), (0.115, high * 0.36), (0.055, high * 0.72), (0.08, high)], p, self.color(color), around=around, closed=False))

    # rigging

    def mast(self, x, z, low, high, r=0.27, thin=0.12, collar=True, knob="gold"):
        c = self.color("mast")
        high = self.up((x, high, z))[1]
        ys = np.linspace(low, high, 4)
        self.add("Hull", tube([(x, y, z) for y in ys], list(np.linspace(r, thin, 4)), [lin(c) * k for k in (0.88, 1.04, 0.97, 1.05)], 10))
        if collar:
            self.add("Hull", lathe([(r + 0.20, 0), (r + 0.18, 0.12), (r + 0.07, 0.20), (r + 0.05, 0.32)], (x, low, z), self.color("iron"), around=11, closed=False),
                     lathe([(r - 0.01, 0), (r + 0.05, 0.03), (r + 0.05, 0.19), (r - 0.02, 0.22)], (x, low + 1.05, z), self.color("iron"), around=10, closed=False))
        if knob:
            self.add("Hull", ball(thin * 1.6, (x, high + thin, z), self.color(knob), 8, 5))
        self.tops = max(self.tops, high)

    def yard(self, y, z, long, r=0.10, x=0.0, ties=True):
        """A spar across, with ropes round it where it hangs. z: its own middle (in front of the mast)."""
        h, y = self.up((long / 2, y, z))[:2]
        self.add("Hull", tube([(x - h, y, z), (x - h * 0.5, y, z), (x + h * 0.5, y, z), (x + h, y, z)], [r * 0.7, r, r, r * 0.7], self.color("mast"), 6))
        for q in (-0.86, 0.86) if ties else ():
            self.add("Hull", tube([(x + q * h - 0.07, y, z), (x + q * h + 0.07, y, z)], r * 1.25, self.color("rope"), 6, False))
        self.add("Hull", tube([(x - 0.17, y, z), (x + 0.17, y, z)], r * 1.35, self.color("rope"), 6, False))
        self.add("Hull", box((0.2, 0.16, 0.36), (x, y, z - 0.18), self.color("rope")))
        self.spars.append((A((x - h, y + r * 0.7, z)), A((x + h, y + r * 0.7, z)), r))

    def rope(self, a, b, sag=0.0, r=0.028, n=None):
        return self.line(self.up(a), self.up(b), sag, r, n)

    def line(self, a, b, sag=0.0, r=0.028, n=None):
        n = n or (2 if sag == 0 else 7)
        a, b = A(a, float), A(b, float)
        path = [a + (b - a) * t - A((0, sag * 4 * t * (1 - t), 0)) for t in np.linspace(0, 1, n)]
        m = tube(path, r, self.color("rope"), 3 if n > 2 or r < 0.025 else 4, False)
        m.thin = True  # nobody is stopped by a rope
        self.add("Hull", m)
        return path

    def bunting(self, a, b, sag=0.5, many=7, size=0.42, colors=BUNTING):
        path = self.rope(a, b, sag, n=many + 2)
        for k in range(1, many + 1):
            p, d = path[k], unit(A(path[k + 1]) - path[k - 1])
            q = [p - d * size * 0.42, p + d * size * 0.42, p - A((0, size, 0))]
            self.add("Hull", Mesh(q, [(0, 1, 2)], colors[k % len(colors)]), kind="both")

    def ratlines(self, foot, head, wide=1.3, rungs=8):
        """A rope ladder from the rail (foot: its middle) up to the mast."""
        foot, head = self.up(foot), self.up(head)
        rungs = int(rungs * (1.25 if self.grown else 1))
        for q in (-0.5, 0, 0.5):
            self.line(foot + A((0, 0, q * wide)), head + A((0, 0, q * 0.16)), r=0.03)
        for k in range(1, rungs + 1):
            t = k / (rungs + 1.5)
            p = foot + (head - foot) * t
            w = wide * (1 - t) + 0.16 * t
            self.line(p - A((0, 0, w / 2)), p + A((0, 0, w / 2)), r=0.022)

    def nest(self, x, z, y, r=1.02, high=0.72, shift=0.32):
        """The crow's nest round a mast at (x, z); y: its floor. It hangs in front of the mast, so that a penguin has room. Returns where one stands."""
        y = self.up((x, y, z))[1]
        c = (x, y, z + shift)
        n = 12
        v, f, col = [], [], []
        for k in range(n):
            a, b = TAU * (k + 0.06) / n, TAU * (k + 0.94) / n
            tone = self.vary("wood", 0.12)
            i = len(v)
            for q, w in ((r * 0.86, 0.0), (r, high)):
                for t in (a, b):
                    v += [(q * math.sin(t), w, q * math.cos(t))]
            col += [tone * 0.85] * 2 + [tone] * 2
            f.append((i, i + 1, i + 3, i + 2))
        self.add("Hull", Mesh(v, f, col).move(c))
        dark = lathe([(r * 0.86 - 0.05, 0.0), (r - 0.05, high)], c, self.color("wood_dark"), around=n, closed=False)
        # it is seen from inside too
        inner = copy.deepcopy(dark)
        inner.solid, inner.f = False, [q[::-1] for q in inner.f]
        self.add("Hull", inner)
        self.add("Hull", dark, lathe([(0.25, -0.35), (r * 0.7, -0.12), (r * 0.9, -0.02), (r * 0.9, 0.0)], c, self.color("wood_dark"), around=n))
        self.add("Hull", torus((c[0], y + high, c[2]), r - 0.03, 0.075, self.color("wood"), (0, 1, 0), n, 5))
        self.add("Hull", torus((c[0], y + 0.12, c[2]), r * 0.88, 0.06, self.color("trim"), (0, 1, 0), n, 4))
        self.nest_at = (c, r, high)
        return [x, y, z + shift + 0.30, 0.0]

    def rungs(self, x, z, low, high, r=0.27, gap=0.42):
        """Steps on the back of a mast."""
        high = self.up((x, high, z))[1]
        for k in range(int((high - low) / gap)):
            y = low + gap * (k + 0.7)
            self.add("Hull", box((0.62, 0.07, 0.09), (x, y, z - r * (1 - 0.45 * (y - low) / (high - low)) - 0.03), self.color("wood")))

    def cloth(self, top, bottom, wide_top, wide_bottom, deep, pinch=0.10, lift=0.30):
        """The shape of a square sail: f(u -1..1, v 0..1 downwards) -> point round the middle of its yard."""
        def f(u, v):
            w = (wide_top + (wide_bottom - wide_top) * v) / 2 * (1 - pinch * math.sin(math.pi * v))
            y = -(top - bottom) * v + lift * (1 - u * u) * v ** 3
            z = deep * math.sin(math.pi * min(v, 1) ** 0.85) ** 0.8 * (1 - 0.5 * u * u) if 0 < v < 1 else 0.0
            return A((w * u, y, z + 0.10 * deep * (1 - u * u) * v))
        return f

    def sail(self, name, z, top, bottom, wide_top, wide_bottom, deep=0.85, color=None, emblem=None, panels=5, rows=5, at=None, border=None):
        """A square sail hanging from the yard at (y = top, z). Several sails of one mast may share the node (one `z`): the first one gives the origin.
        color: f(panel, u, v) -> colour or None; emblem: size of the fish bones or None; border: colour of a line along the edge."""
        if name not in self.origins:
            self.origin(name, (0, top, z))
        high, low = self.up((wide_top / 2, top, z)), self.up((wide_bottom / 2, bottom, z))
        self.cloths.setdefault(name, []).append([round(float(q), 3) for q in (high[1] - self.origins[name][1], low[1] - self.origins[name][1], high[0] * 2, low[0] * 2)])
        o, soft, e = A((0, top, z)), self.cloth(top, bottom, wide_top, wide_bottom, deep), 0.025
        us = sorted({round(q, 5) for p in range(panels + 1) for q in (-1 + 2 * p / panels - e, -1 + 2 * p / panels, -1 + 2 * p / panels + e) if -1.001 < q < 1.001})

        def shape(u, q):
            """The cloth as it is drawn, with its flat pieces: what is painted on it must not sink into it."""
            u, q = min(max(u, -1.0), 1.0), min(max(q, 0.0), 1.0)
            i = min(max(int(np.searchsorted(us, u)) - 1, 0), len(us) - 2)
            j = min(int(q * rows), rows - 1)
            a, b = (u - us[i]) / (us[i + 1] - us[i]), q * rows - j
            p00, p10, p01, p11 = (soft(us[i + g], (j + h) / rows) for h in (0, 1) for g in (0, 1))
            # the quad is cut from (i, j) to (i + 1, j + 1)
            return p00 + (p11 - p01) * a + (p01 - p00) * b if b > a else p00 + (p10 - p00) * a + (p11 - p10) * b
        v, c, f = [], [], []
        base, fold = lin(self.color("sail")), lin(self.color("sail_fold"))
        for p in range(panels):
            a, b = -1 + 2 * p / panels, -1 + 2 * (p + 1) / panels
            cols = [(a, 1.0), (a + e, 0.3), (b - e, 0.3), (b, 1.0)]
            k0 = len(v)
            for r in range(rows + 1):
                q = r / rows
                for u, dark in cols:
                    v.append(o + soft(u, q))
                    tone = color(p, u, q) if color else None
                    tone = base if tone is None else lin(self.color(tone) if isinstance(tone, str) else tone)
                    dark = dark * 0.55 + 0.22 * abs(2 * q - 0.8) ** 2
                    c.append(tone * (1 - dark * (1 - fold / np.maximum(base, 0.01))) if color is None else tone * (1 - 0.18 * dark))
            m = len(cols)
            for r in range(rows):
                for k in range(m - 1):
                    i = k0 + r * m + k
                    f.append((i, i + m, i + m + 1, i + 1))
        n = self._normals(soft, v, o)
        self.add(name, Mesh(v, f, c, n=n), kind="both")
        if border:
            across = [-0.9] + [-1 + 2 * p / panels for p in range(1, panels)] + [0.9]  # bends where the cloth bends
            down = [0.06] + [q / rows for q in range(1, rows)] + [0.93]
            self.decal(name, shape, o, [[(u, q) for u in across] for q in (0.06, 0.93)] + [[(u, q) for q in down] for u in (-0.9, 0.9)], self.color(border), 0.018)
        if emblem:
            self.fish(name, shape, o, emblem, 2 / (wide_top * 0.95), 1 / (top - bottom), 0.5)
        return shape, o

    def _normals(self, shape, v, o):
        v = np.asarray(v)
        nn = np.zeros_like(v)
        t = A([o + shape(u, q) for u in np.linspace(-1, 1, 15) for q in np.linspace(0, 1, 15)])
        g = [(u, q) for u in np.linspace(-1, 1, 15) for q in np.linspace(0, 1, 15)]
        for i, p in enumerate(v):
            u, q = g[int(np.argmin(((t - p) ** 2).sum(1)))]
            nn[i] = self.away(shape, u, q)
        return nn

    @staticmethod
    def away(shape, u, q):
        u, q = min(max(u, -0.97), 0.97), min(max(q, 0.03), 0.97)
        return unit(np.cross(shape(u + 0.1, q) - shape(u - 0.1, q), shape(u, q - 0.08) - shape(u, q + 0.08)))

    def decal(self, name, shape, o, lines, color, wide, ends=(1.0, 1.0), colors=None):
        """Painted strokes on a sail, on both sides: lines of (u, v); wide in u."""
        ratio = np.linalg.norm(shape(0.5, 0.5) - shape(-0.5, 0.5)) / max(np.linalg.norm(shape(0, 0.75) - shape(0, 0.25)) * 2, 0.1)
        for line in lines:
            line = [A(p, float) for p in line]
            v, f, n = [], [], []
            for i, p in enumerate(line):
                d = line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]
                d = A((d[0], d[1] / ratio))
                d /= max(np.linalg.norm(d), 1e-9)
                w = wide * (ends[0] + (ends[1] - ends[0]) * i / max(len(line) - 1, 1))
                for s in (-1, 1):
                    q = p + s * w * A((-d[1], d[0] * ratio))
                    a = self.away(shape, *q)
                    v.append(o + shape(*q) + a * 0.03)
                    n.append(a)
            f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(line) - 1)]
            self._twice(name, v, f, n, color)

    def _twice(self, name, v, f, n, color, lift=0.03):
        """On the front and on the back of the cloth."""
        v, n = A(v), A(n)
        front, back = self.cloth_sides(Mesh(v, f, color, n=n))
        back.v = v - 2 * lift * n
        self.add(name, front, back)

    def patch(self, name, shape, o, points, color, lift=0.03):
        """A filled outline on a sail (seen from its middle): points (u, v)."""
        pts = [np.mean(points, 0), *points]
        n = [self.away(shape, *p) for p in pts]
        v = [o + shape(*p) + a * lift for p, a in zip(pts, n)]
        self._twice(name, v, [(0, 1 + i, 1 + (i + 1) % len(points)) for i in range(len(points))], n, color, lift)

    def fish(self, name, shape, o, size, ku, kv, middle=0.5, color="emblem"):
        """Fish bones, the sign of the ship: head to the left when seen from the front."""
        c = self.color(color)

        def at(x, y):
            return (-x * size * ku * -1, middle - y * size * kv)
        x0 = -0.22
        head = [(-0.50, 0.02), (-0.44, 0.10), (-0.34, 0.17), (-0.24, 0.20), (x0, 0.12), (x0 - 0.005, 0.0), (x0, -0.12), (-0.24, -0.20), (-0.34, -0.15), (-0.43, -0.09), (-0.39, -0.03)]
        self.patch(name, shape, o, [at(x, y) for x, y in head], c)
        eye = [(-0.35 + 0.035 * math.cos(a), 0.06 + 0.035 * math.sin(a)) for a in np.linspace(0, TAU, 9)[:-1]]
        n = [self.away(shape, *at(x, y)) for x, y in eye]
        self._twice(name, [o + shape(*at(x, y)) + a * 0.036 for (x, y), a in zip(eye, n)], [tuple(range(8))], n, lin(self.color("sail")))
        self.decal(name, shape, o, [[at(x, 0) for x in np.linspace(x0 - 0.02, 0.40, 6)]], c, 0.030 * size * ku)
        for k, tall in enumerate((0.17, 0.155, 0.135, 0.105)):
            x = -0.12 + 0.115 * k
            for s in (-1, 1):
                self.decal(name, shape, o, [[at(x - 0.01, 0), at(x + 0.012, s * tall * 0.55), at(x + 0.045, s * tall)]], c, 0.027 * size * ku, (1.0, 0.7))
        for s in (-1, 1):
            self.patch(name, shape, o, [at(x, s * y) for x, y in ((0.36, 0.0), (0.42, 0.075), (0.50, 0.165), (0.485, 0.07), (0.445, 0.0))], c)

    def jib(self, name, a, b, c, deep=0.28, border=None, still=False):
        """The three-cornered sail in front: a = upper corner, b = lower front corner, c = lower back corner. Its node is turned, so that its own z (which is
        flattened without wind) points to the side. still: it becomes a part of the Hull instead."""
        a, b, c = (A(q, float) for q in (a, b, c))
        node_ = "Hull" if still else name
        if not still and name not in self.origins:
            self.origin(name, a, math.pi / 2)
        n = 5
        v, col, f = [], [], []
        base, fold = lin(self.color("sail")), lin(self.color("sail_fold"))
        ts = ss = list(np.linspace(0, 1, n + 1))
        if border:
            ts, ss = [0, 0.33, 0.66, 0.92, 0.921, 1.0], [0, 0.07, 0.071, 0.36, 0.64, 0.929, 0.93, 1.0]
        for i, t in enumerate(ts):
            for k, s in enumerate(ss):
                front, back = a + (b - a) * t, a + (c - a) * t
                back = back + (b - a) * 0.10 * math.sin(math.pi * t) * 0.5
                p = front + (back - front) * s
                p = p + A((deep * math.sin(math.pi * min(s, 1)) * math.sin(math.pi * min(t * 0.9 + 0.05, 1)), 0.18 * math.sin(math.pi * s) * t ** 3, 0))
                v.append(p)
                edge = max(1 - min(s, 1 - s) * 7, 0) * 0.5 + 0.35 * max(t - 0.8, 0) / 0.2
                q = lin(self.color(border)) if border and (t > 0.9205 or s < 0.0705 or s > 0.9295) else base
                col.append(q * (1 - edge * 0.6) + fold * edge * 0.6 if q is base else q)
        m = len(ss)
        for i in range(len(ts) - 1):
            for k in range(m - 1):
                if ts[i + 1] - ts[i] > 0.01 and ss[k + 1] - ss[k] > 0.01:
                    q = i * m + k
                    f.append((q, q + m, q + m + 1, q + 1))
        self.add(node_, Mesh(v, f, col), kind="both", cloth=True)

    def flag(self, name, at, long=1.7, high=0.75, color="flag", tails=True, still=False, wave=0.10):
        """Stretched along -z from the pole; at = its upper corner at the pole."""
        node_ = "Hull" if still else name
        if not still:
            self.origin(name, at)
        n, v, f, c = 6, [], [], []
        base = lin(self.color(color))
        for i in range(n + 1):
            t = i / n
            for k in range(3):
                y = -high * k / 2 * (1 if tails else 1 - t * 0.96) - (0 if tails else high * 0.48 * t)
                z = -long * t * (1.0 if k != 1 or not tails else 1 - 0.28 * max(t - 0.7, 0) / 0.3)
                v.append(A(at) + A((wave * math.sin(t * 5.2) * t ** 0.5, y + 0.05 * math.sin(t * 5), z)))
                c.append(base * (0.94 + 0.16 * math.sin(t * 5.2 + 1.4)))
        for i in range(n):
            for k in range(2):
                q = i * 3 + k
                f.append((q, q + 3, q + 4, q + 1))
        self.add(node_, Mesh(v, f, c), kind="both", cloth=True)

    # things

    def wheel(self, z, floor, r=0.52, x=0.0, up=0.98):
        """The steering wheel (node Wheel, turns round its own z) on its post; the helmsman stands behind it."""
        o = A((x, floor + up, z))
        self.origin("Wheel", o)
        c = self.color("wood")
        m = [torus(o, r, 0.065, c, (0, 0, 1), 16, 4), torus(o, r * 0.99, 0.035, self.color("trim"), (0, 0, 1), 16, 3).move((0, 0, -0.045)),
             ball((0.13, 0.13, 0.12), o, self.color("trim"), 6, 4)]
        for k in range(8):
            a = TAU * k / 8
            d = A((math.cos(a), math.sin(a), 0))
            m.append(tube([o + d * q for q in (0.08, r + 0.07, r + 0.15, r + 0.25)], [0.036, 0.034, 0.06, 0.04], self.color("wood" if k else "trim"), 4, False))
        self.add("Wheel", *m)
        self.add("Hull", block((0.34, up + 0.12, 0.26), (x, floor + up / 2 + 0.02, z + 0.24), self.color("wood"), 0.07), box((0.62, 0.16, 0.5), (x, floor + 0.08, z + 0.24), self.color("wood_dark")),
                 tube([o + A((0, 0, 0.02)), o + A((0, 0, 0.2))], 0.07, self.color("iron"), 6), ball((0.2, 0.09, 0.16), (x, floor + up + 0.14, z + 0.24), self.color("trim"), 6, 4))
        return [x, floor, z - 0.80, 0.0]

    def rudder(self, high=1.3, long=0.95, color="hull"):
        """Behind the stern, turns round its own y."""
        h = self.hull
        z = h.ends(0.4)[0] - 0.10
        self.origin("Rudder", (0, 0, z))
        low = h.keel + 0.15
        shape = [(0.05, low), (0.05, high), (-0.26, high), (-0.34, high * 0.55), (-0.52, high * 0.35), (-long, 0.05), (-long, low)]
        m = slab(shape, 0.2, self.color(color), self.color("trim"))
        m.v = np.stack([-m.v[:, 2], m.v[:, 1], m.v[:, 0] + z], 1)
        self.add("Rudder", m)
        for y in (0.1, 0.62 * high):
            self.add("Rudder", box((0.26, 0.10, 0.55 if y < 0.5 else 0.3), (0, y, z - (0.2 if y < 0.5 else 0.1)), self.color("iron")))
        path = [(0, y, h.ends(y)[0] - 0.02) for y in np.linspace(h.keel, high + 0.1, 5)]
        self.add("Hull", tube(path, 0.13, self.color("trim_dark"), 6))

    def gun(self, side, number, z, floor, size=1.0, out=0.42, along=None):
        """A deck cannon, node GunL<number> or GunR<number>: its origin is at the back end of the wagon on the floor, the barrel points outwards.
        out: how far the muzzle looks over the outer side. Notes the muzzle and the place of the gunner."""
        h = self.hull
        name = "Gun%s%d" % ("L" if side > 0 else "R", number)
        wall = h.half(z, floor + 0.4)
        long = 1.42 * size  # from the back end of the wagon to the muzzle
        x0 = wall + out - long
        self.origin(name, (side * x0, floor, z))
        y = 0.80 * size
        s = size
        iron, dark = self.color("iron"), self.color("iron_dark")
        x1 = min(wall - WALL - 0.14 - x0, 1.0 * s)  # the wagon stops at the wall
        m = [lathe([(0.075, -0.09), (0.05, 0.02), (0.19, 0.06), (0.235, 0.20), (0.27, 0.22), (0.27, 0.31), (0.215, 0.33), (0.175, 1.10), (0.25, 1.18), (0.25, 1.30), (0.15, 1.30), (0.12, 1.12)],
                   (0.12, 0, 0), [iron] * 10 + [dark, self.color("bore")], (1, 0, 0), 8, True)]
        cut = m[0]
        cut.v = cut.v * s + A((0, y, 0))
        tone = self.color("wood")
        for q in (-1, 1):
            m.append(slab([(0, 0.17), (x1 / s, 0.17), (x1 / s, 0.80), (0.60, 0.80), (0.0, 0.42)], 0.11, tone).move((0, 0, q * 0.27 * s), size=s))
            for x in (0.18 * s, x1 - 0.16 * s):
                m.append(lathe([(0.17 * s, 0), (0.17 * s, 0.11 * s)], (x, 0.17 * s, q * 0.33 * s - (0.11 * s if q < 0 else 0)), self.color("wood_dark"), (0, 0, 1), 6))
        m.append(box((x1, 0.09 * s, 0.5 * s), (x1 / 2, 0.24 * s, 0), self.color("wood_dark")))
        for q in m:
            if side < 0:
                q.mirror()
            q.move((side * x0, floor, z))
        self.add(name, *m)
        self.ports[side].append([side * (x0 + long), floor + y, z])
        self.gunners[side].append([side * (x0 - 0.62), floor, z, side * math.pi / 2])

    def port_gun(self, z, y, size=1.0, lid=None, sides=(1, -1)):
        """A window in the hull with a muzzle in it."""
        h = self.hull
        for side in sides:
            p, n = h.skin(z, y, 1)
            n = unit((n[0], 0, n[2]))
            yaw = math.atan2(n[0], n[2])
            s = size
            m = [Mesh([(q * 0.31 * s, w * 0.28 * s, 0.07) for q, w in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], self.color("bore"))]
            for q in (-1, 1):
                m += [box((0.11 * s, 0.76 * s, 0.17), (q * 0.35 * s, 0, 0.05), self.color("trim")), box((0.60 * s, 0.11 * s, 0.17), (0, q * 0.325 * s, 0.05), self.color("trim"))]
            m.append(lathe([(0.175 * s, 0.0), (0.165 * s, 0.26), (0.215 * s, 0.31), (0.215 * s, 0.42), (0.13 * s, 0.42), (0.10 * s, 0.32)], (0, 0, 0), [self.color("iron")] * 4 + [self.color("iron_dark"), self.color("bore")], (0, 0, 1), 8, False))
            m.append(Mesh([(0.13 * s * q, 0.13 * s * w, 0.35) for q, w in ((-1, 0), (0, -1), (1, 0), (0, 1))], [(0, 1, 2, 3)], self.color("bore")))
            if lid:
                m.append(box((0.62 * s, 0.05, 0.36 * s), (0, 0.40 * s, 0.26 * s), self.color(lid)).move(pitch=-0.12))
            for q in m:
                q.move(p, yaw)
                if side < 0:
                    q.mirror()
            self.add("Hull", *m)
            e = p + n * 0.42
            self.ports[side].append([side * e[0], e[1], e[2]])

    def arch(self, wide, high, n=7):
        r = wide / 2
        return [(-r, 0), (r, 0)] + [(r * math.cos(a), high - r + r * math.sin(a)) for a in np.linspace(0, math.pi, n)]

    def window(self, z, y, wide=0.55, high=0.8, sides=(1, -1), colors=None):
        """A lit window with a round top in the side; y: its lower edge."""
        for side in sides:
            p, n = self.hull.skin(z, y + high * 0.4, 1)
            p[1] = y
            yaw = math.atan2(n[0], n[2])
            self._pane(wide, high, p, yaw, 0.0, side, colors)

    def _pane(self, wide, high, p, yaw, pitch=0.0, side=1, colors=None):
        """Frame, crossing bars and glass."""
        frame = [(x * 1.0, q) for x, q in self.arch(wide + 0.2, high + 0.17, 7)]
        m = [slab(frame, 0.14, self.color("trim"), self.color("trim_dark")).move((0, -0.09, 0.02)), box((0.045, high - 0.02, 0.03), (0, high / 2, 0.115), self.color("trim")),
             box((wide - 0.02, 0.045, 0.03), (0, high * 0.48, 0.115), self.color("trim"))]
        a = self.arch(wide, high, 7)
        glass = Mesh([(0, high * 0.45, 0.10)] + [(x, q, 0.10) for x, q in a], [(0, 1 + i, 1 + (i + 1) % len(a)) for i in range(len(a))],
                     [self.color("pane")] + [colors[i % len(colors)] if colors else self.color("glow") for i in range(len(a))], True)
        for q, where, kind in [(q, "Hull", "paint") for q in m] + [(glass, "Glow", "glow")]:
            q.move(p, yaw, pitch=pitch)
            if side < 0:
                q.mirror()
            self.add(where, q, kind=kind)

    def porthole(self, p, yaw, r=0.24, lit=True, pitch=0.0):
        """A round window; p on the wall, yaw: where it looks."""
        m = [torus((0, 0, 0.03), r, 0.075, self.color("trim"), (0, 0, 1), 10, 4)]
        glass = card([(r * math.cos(a), r * math.sin(a), 0.045) for a in np.linspace(0, TAU, 11)[:-1]], self.color("glow"), self.color("pane"))
        for q in m:
            self.add("Hull", q.move(p, yaw, pitch=pitch))
        self.add("Glow" if lit else "Hull", glass.move(p, yaw, pitch=pitch), kind="glow" if lit else "paint")

    def lantern(self, at, size=1.0, arm=None, glow=None):
        """Hanging: at = the hook. arm: the point on the ship where its iron arm begins."""
        s, iron = size, self.color("iron_dark")
        at = A(at, float)
        m = [lathe([(0.03, 0), (0.09, -0.12), (0.25, -0.26), (0.25, -0.31)], (0, 0, 0), iron, around=6), lathe([(0.13, -0.80), (0.18, -0.77), (0.17, -0.70)], (0, 0, 0), iron, around=6),]
        for k in range(6):
            a = TAU * k / 6
            d = A((math.cos(a), 0, math.sin(a)))
            m.append(tube([d * 0.215 + A((0, -0.30, 0)), d * 0.155 + A((0, -0.72, 0))], 0.022, iron, 3, False))
        for q in m:
            self.add("Hull", q.move(at, size=s))
        g = glow or (self.color("glow"), self.color("glow_edge"))
        self.add("Glow", lathe([(0.14, -0.71), (0.175, -0.52), (0.20, -0.31)], (0, 0, 0), [g[1], "#fff2c0" if glow is None else g[0], g[0]], around=6).move(at, size=s), kind="glow")
        if arm is not None:
            arm = A(arm, float)
            mid = (arm + at) / 2 + A((0, 0.26, 0))
            self.add("Hull", tube([arm, mid, at + A((0, 0.17, 0)), at + A((0, 0, 0))], 0.035, iron, 4))

    def chest(self, at, yaw=0.0, size=1.0):
        s = size
        m = [block((0.9, 0.42, 0.6), (0, 0.21, 0), self.color("wood"), 0.04)]
        r = 0.30
        arc = [(r * math.cos(a), 0.42 + r * 0.85 * math.sin(a)) for a in np.linspace(0, math.pi, 7)]
        lid = slab(arc, 0.9, self.color("wood"))
        lid.v = np.stack([-lid.v[:, 2], lid.v[:, 1], lid.v[:, 0]], 1)
        m.append(lid)
        for x in (-0.36, 0.36):
            band = slab([(q * 1.07, 0.42 + (w - 0.42) * 1.09) for q, w in arc] + [(-0.32, 0.0), (0.32, 0.0)], 0.12, self.color("gold"))
            band.v = np.stack([-band.v[:, 2] + x, band.v[:, 1], band.v[:, 0]], 1)
            m.append(band)
        m += [box((0.94, 0.07, 0.65), (0, 0.42, 0), self.color("gold")), block((0.18, 0.2, 0.08), (0, 0.38, 0.33), self.color("gold"), 0.03)]
        for q in m:
            self.add("Hull", q.move(at, yaw, s))

    def barrel(self, at, r=0.34, high=0.85, top=None):
        c, i = self.color("wood"), self.color("iron")
        e, d = self.color("wood_dark"), self.color("deck")
        self.add("Hull", lathe([(r * 0.82, 0), (r * 0.94, high * 0.22), (r, high * 0.24), (r * 1.03, high * 0.36), (r * 1.03, high * 0.66), (r, high * 0.78), (r * 0.94, high * 0.8), (r * 0.82, high), (r * 0.7, high - 0.04)], at, [c, c, i, c, c, i, c, c, e if top else d], around=9))
        if top:
            for k in (0, 1, 2, 5):
                a = TAU * k / 3
                q = 0.0 if k == 5 else r * 0.40
                self.add("Hull", ball(r * 0.42, A(at) + A((q * math.cos(a), high + (0.04 if k < 5 else r * 0.45), q * math.sin(a))), top, 6, 4, "#c4dcf4"))

    def fish_head(self, at, size=1.0, color="trim"):
        """The golden fish under the bowsprit: it looks forward."""
        light, dark = lin(self.color(color)), lin(self.color(color + "_dark") if color + "_dark" in self.colors else self.color("gold_dark"))
        n, rings = 12, 8
        v, c, f = [], [], []
        for i in range(rings + 1):  # rings from the mouth to the tail
            t = i / rings
            z = 0.80 - 1.75 * t
            r = 0.66 * math.sin(math.pi * min(0.16 + 0.80 * t ** 0.85, 1)) ** 0.8 * (1 - 0.15 * t)
            for k in range(n):
                a = TAU * (k + 0.5 * (i % 2)) / n
                v.append((r * 0.86 * math.sin(a), r * 1.08 * math.cos(a), z))
                scale = 0.0 if t < 0.36 else (0.5 if (i + k) % 2 else 0.0)
                c.append(light * (1 - scale) + dark * scale)
        for i in range(rings):
            for k in range(n):
                j = (k + 1) % n
                a, b, p, q = i * n + k, i * n + j, (i + 1) * n + k, (i + 1) * n + j
                f += [(a, p, b), (b, p, q)] if i % 2 == 0 else [(a, p, q), (a, q, b)]
        m = [Mesh(v, f, c)]
        lip = torus((0, 0, 0), 0.25, 0.085, light * 1.05, (0, 0, 1), 10, 4)
        lip.v = lip.v * A((1.0, 0.72, 1.1))
        m += [lip.move((0, -0.06, 0.84)), ball((0.24, 0.16, 0.05), (0, -0.06, 0.82), dark * 0.45, 8, 4)]
        for s in (-1, 1):
            m += [ball((0.09, 0.19, 0.19), (s * 0.44, 0.22, 0.40), light * 1.08, 8, 5), ball((0.07, 0.10, 0.10), (s * 0.50, 0.23, 0.43), dark * 0.35, 7, 4), ball((0.03, 0.035, 0.035), (s * 0.565, 0.27, 0.47), "#ffffff", 5, 4)]
            fin = [(0, 0.10), (-0.30, 0.36), (-0.62, 0.42), (-0.52, 0.16), (-0.70, 0.02), (-0.52, -0.12), (-0.60, -0.34), (-0.28, -0.26), (0, -0.10)]
            g = slab([(x, y) for x, y in fin], 0.09, light, dark)
            g.v = np.stack([g.v[:, 2] * 1.0, g.v[:, 1], g.v[:, 0]], 1)
            m.append(g.move((s * 0.50, -0.10, 0.0), yaw=-s * 0.55))
        top = slab([(0.35, 0.60), (0.10, 0.95), (-0.25, 0.92), (-0.60, 0.72), (-0.62, 0.45), (0.1, 0.5)], 0.10, light, dark)
        top.v = np.stack([top.v[:, 2], top.v[:, 1], top.v[:, 0]], 1)
        m.append(top)
        self.bow_figure(at, size * 0.8)
        for q in m:
            self.add(self.figures, q.move(at, size=size))

    def bow_figure(self, at, size=1.0):
        """Here stands the figure of the bow (node self.figures); size 1 = about 1.6 m high."""
        if self.figures != "Hull":
            self.origin(self.figures, at)
        self.figure = [round(float(q), 3) for q in (*at, size)]

    def crystal(self, at, size=0.4, color="#4fd8e8", kind="glow"):
        """A standing gem with painted facets (node Glow)."""
        at, c = A(at, float), lin(self.color(color))
        n = 5
        ring = [at + A((size * 0.36 * math.cos(TAU * k / n), size * 0.62, size * 0.36 * math.sin(TAU * k / n))) for k in range(n)]
        v, col, f = [], [], []
        for k in range(n):
            a, b = ring[k], ring[(k + 1) % n]
            for tip, light in ((at + A((0, size * 1.45, 0)), (1.25, 0.95, 1.1, 0.8, 1.4)[k]), (at, (0.75, 0.6, 0.85, 0.55, 0.9)[k])):
                f.append((len(v), len(v) + 1, len(v) + 2))
                v += [a, b, tip]
                col += [c * light + 0.10 * light] * 3
        m = Mesh(v, f, np.clip(col, 0, 1), True, solid=True)
        self.add("Glow" if kind == "glow" else "Hull", m, kind=kind)

    def gem(self, z, y, size=0.3, color="#4fd8e8"):
        """A diamond on both sides of the hull in a golden frame."""
        for side in (1, -1):
            p, n = self.hull.skin(z, y, 1)
            yaw = math.atan2(n[0], n[2])
            w = [(0, -1.0), (0.62, 0), (0, 1.0), (-0.62, 0)]
            m = [(slab([(a * size * 1.4, b * size * 1.35) for a, b in w], 0.14, self.color("trim"), self.color("trim_dark")), "Hull", "paint")]
            c, v, col, f = lin(color), [], [], []
            for k in range(4):
                a, b = w[k], w[(k + 1) % 4]
                f.append((3 * k, 3 * k + 1, 3 * k + 2))
                v += [(a[0] * size, a[1] * size, 0.08), (b[0] * size, b[1] * size, 0.08), (0, 0, 0.17)]
                col += [np.clip(c * (0.7, 1.0, 1.45, 1.1)[k] + 0.05, 0, 1)] * 3
            m.append((Mesh(v, f, col, True), "Glow", "glow"))
            for q, where, kind in m:
                q.move(p, yaw)
                if side < 0:
                    q.mirror()
                self.add(where, q, kind=kind)

    def scroll(self, points, r=0.07, color="trim", around=5):
        """Carving that lies on both sides of the hull; points (z, y)."""
        path = [self.hull.skin(z, y, 1) for z, y in points]
        thick = [r * (0.55 + 0.45 * math.sin(math.pi * (0.15 + 0.7 * i / (len(path) - 1)))) for i in range(len(path))]
        self.add("Hull", tube([p + n * r * 0.6 for p, n in path], thick, self.color(color), around), both_sides=True)

    # snow

    def heap(self, path, wide, high, seed=0, rag=0.25):
        """Soft snow lying along a line: thick in the middle, thin at the ends."""
        rnd = random.Random(seed)
        path = [A(p, float) for p in path]
        n = len(path)
        v, c, f = [], [], []
        up = A((0, 1.0, 0))
        prof = [(-0.5, -0.10), (-0.26, 0.92), (0.26, 0.92), (0.5, -0.10)]
        for i in range(n):
            d = path[min(i + 1, n - 1)] - path[max(i - 1, 0)]
            side = unit(np.cross(up, unit(d)))
            t = i / (n - 1)
            k = math.sin(math.pi * (0.06 + 0.88 * t)) ** 0.5 * (1 + rag * rnd.uniform(-1, 1))
            for q, h in prof:
                hang = 0.5 * rnd.random() * high if h < 0 else 0
                v.append(path[i] + side * q * wide * (0.6 + 0.4 * k) + up * (h * high * k - hang))
                c.append(lin(self.color("snow")) if h > 0.6 else mix(self.color("snow_low"), self.color("snow"), 0.55 if h > 0 else 0.1))
        m = len(prof)
        for i in range(n - 1):
            for k in range(m - 1):
                q = i * m + k
                f.append((q, q + m, q + m + 1, q + 1))
        f += [tuple(range(m)), tuple((n - 1) * m + k for k in range(m))[::-1]]
        return Mesh(v, f, c, solid=True)

    def splat(self, z, y, size, side, seed=0):
        """A lump of snow stuck on the outer side."""
        rnd = random.Random(seed)
        p, n = self.hull.skin(z, y, side)
        a = unit(np.cross((0, 1, 0), n))
        b = np.cross(n, a)
        around = 8
        v, c = [p + n * size * 0.34], [self.color("snow")]
        waves = [rnd.uniform(0.8, 1.2) for _ in range(around)]
        for r, h in ((0.62, 0.27), (1.0, -0.06)):
            for k in range(around):
                t = TAU * k / around
                w = waves[k] if r == 1 else 1
                drop = 1.25 if math.sin(t) < -0.3 and k % 2 else 1.0
                q = p + size * r * w * (a * math.cos(t) + b * math.sin(t) * drop) + n * size * h
                v.append(q)
                c.append(mix(self.color("snow_low"), self.color("snow"), 0.9 if r < 1 else 0.25))
        f = [(0, 1 + k, 1 + (k + 1) % around) for k in range(around)] + [(1 + k, 1 + around + k, 1 + around + (k + 1) % around, 1 + (k + 1) % around) for k in range(around)]
        return Mesh(v, f, c)

    def snow(self, sides=10, edge=0.24, seed=3, gap=0.85):
        """Snow0..Snow3 from the rails, yards, walls and sides noted while building. Each layer adds to the ones before."""
        rnd = random.Random(seed)

        def part(path, a, b, long=0.55):
            """The piece a..b (0..1) of a way, with points every `long` metres."""
            path = A(path)
            d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
            n = max(int((b - a) * d[-1] / long) + 1, 3)
            q = np.linspace(a, b, n) * d[-1]
            return np.stack([np.interp(q, d, path[:, i]) for i in range(3)], 1)
        both = [(p, w, s) for p, w in self.rails for s in ((1, -1) if np.abs(p[:, 0]).min() > 0.2 or len(p) > 12 else (1,))]
        both = [(p * A((s, 1, 1)), w) for p, w, s in both]
        for layer in range(4):
            name = "Snow%d" % layer
            for i, (p, w) in enumerate(both):
                parts = {0: [(0.05, 0.20), (0.55, 0.68)], 1: [(0.24, 0.40), (0.72, 0.90)], 2: [(0.40, 0.55), (0.0, 0.12)], 3: [(0.02, 0.98)]}[layer]
                if np.linalg.norm(np.diff(p, axis=0), axis=1).sum() < 4:
                    parts = {0: [], 1: [(0.05, 0.5)], 2: [(0.5, 0.95)], 3: []}[layer]
                shift = 0.03 * (i % 2)
                for a, b in parts:
                    self.add(name, self.heap(part(p, min(a + shift, 0.9), min(b + shift, 1), gap if layer < 3 else gap * 1.75), w * (1.25 if layer < 3 else 1.45), 0.24 if layer < 3 else 0.34, rnd.random(), 0.25 if layer < 3 else 0.42))
            for i, (a, b, r) in enumerate(self.spars):
                if i % 2 == layer % 2:
                    q0, q1 = ((0.05, 0.45), (0.55, 0.95))[layer // 2]
                    self.add(name, self.heap([a + (b - a) * (q0 + (q1 - q0) * t) for t in np.linspace(0, 1, 4)], r * 3.0, 0.2, rnd.random()))
            for k in range(sides // 3 + 2 * layer):
                z = rnd.uniform(self.hull.back * 0.82, self.hull.front * 0.62)
                y = rnd.uniform(0.75, max(self.hull.top(z) - 0.35, 0.8))
                side, big = (-1, 1)[(k + layer) % 2], rnd.uniform(0.30, 0.46) + 0.03 * layer
                if all(math.hypot(p[1] - y, p[2] - z) > big + 0.45 for p in self.ports[1]):
                    self.add(name, self.splat(z, y, big, side, rnd.random()))
            for y, z0, z1 in self.decks:  # in the corners between floor and wall
                if layer == 0 or z1 - z0 < 1.5:
                    continue
                for s in (-1, 1):
                    a, b = ((0.1, 0.4), (0.62, 0.95), (0.36, 0.66))[layer - 1]
                    zz = np.linspace(z0 + (z1 - z0) * a, z0 + (z1 - z0) * b, 5)
                    if any(abs(g[2] - z) < 0.65 and abs(g[1] - y) < 0.1 for g in self.gunners[s] for z in zz) or any(st[0] - 0.4 < zz.max() and st[1] + 0.4 > zz.min() and abs(st[2] - y) < 0.1 for st in getattr(self, "keep_free", [])):
                        zz = zz[:3] if not any(abs(g[2] - z) < 0.65 for g in self.gunners[s] for z in zz[:3]) else []
                    path = [(s * (self.hull.half(z, y) - WALL - edge * 0.30), y, z) for z in zz]
                    if len(path) > 2:
                        self.add(name, self.heap(path, edge * 1.4, 0.26, rnd.random()))
            if layer == 2 and hasattr(self, "nest_at"):
                (x, y, z), r, high = self.nest_at
                self.add(name, self.heap([(x + r * math.sin(t), y + high + 0.05, z + r * math.cos(t)) for t in np.linspace(-2.6, 0.8, 8)], 0.22, 0.17, 0.5))

    # the end

    def heaps(self):
        out = {}
        for name, parts in self.nodes.items():
            o = self.origins[name]
            yaw = self.turned.get(name, 0.0)
            h = Heap()
            for kind, m in parts:
                v = (m.v - o) @ rot(yaw)  # (the inverse turn)
                n = None if m.n is None else np.asarray(m.n) @ rot(yaw)
                g = np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)
                gn = None if n is None else np.stack([n[:, 0], -n[:, 2], n[:, 1]], 1)
                h.faces(g, m.f, m.c, kind, m.flat, gn)
            out[name] = h
        return out

    def _tree(self, names, walls=False):
        v, f = [], []
        for name in names:
            for _, m in self.nodes.get(name, []):
                if walls and getattr(m, "thin", False):
                    continue
                base = len(v)
                v += [tuple(p) for p in m.v]
                f += [tuple(base + i for i in q) for q in m.f]
        return BVHTree.FromPolygons(v, f)

    def _corners(self, heaps, strength=0.5, far=1.1):
        """Soft shadows: how much of the sky every corner sees nearby."""
        tree = self._tree([n for n in self.nodes if n in ("Hull", self.planks) or n.startswith("Gun")])
        rays = []
        for i in range(14):
            y = 1 - (i + 0.5) / 14
            a = i * 2.39996
            rays.append(A((math.sqrt(1 - y * y) * math.cos(a), math.sqrt(1 - y * y) * math.sin(a), y)))
        for name, h in heaps.items():
            if name.startswith(("Glow", "Sail", "Flag", "Snow", "Wheel")):
                continue
            o = self.origins[name]
            known = {}
            for kind, parts in h.parts.items():
                for i, (v, t, n, c) in enumerate(parts):
                    p = v[t].reshape(-1, 3)
                    p = np.stack([p[:, 0], p[:, 2], -p[:, 1]], 1) + o
                    nn = n.reshape(-1, 3)
                    nn = np.stack([nn[:, 0], nn[:, 2], -nn[:, 1]], 1)
                    dark = np.empty(len(p))
                    middle = np.repeat(p.reshape(-1, 3, 3).mean(1), 3, 0)
                    for j in range(len(p)):
                        key = (*np.round(p[j], 2), *np.round(nn[j], 1))
                        if key not in known:
                            a = unit(np.cross(nn[j], (0.3, 0.9, 0.1)))
                            b = np.cross(a, nn[j])
                            q = Vector(p[j] * 0.96 + middle[j] * 0.04 + nn[j] * 0.035)
                            s = 0.0
                            for r in rays:
                                hit = tree.ray_cast(q, Vector(a * r[0] + b * r[1] + nn[j] * r[2]), far)
                                if hit[3] is not None:
                                    s += 1 - hit[3] / far
                            known[key] = s / len(rays)
                        dark[j] = known[key]
                    k = (1 - strength * np.clip(dark * 1.6, 0, 1))[:, None]
                    warm = np.concatenate([k ** 0.85, k, k ** 1.05], 1)
                    parts[i] = (v, t, n, c * warm.reshape(-1, 3, 3))

    def walk(self, start, step=0.25):
        """Heights of the floor where a penguin has room, by rays from above; only what can be reached from `start` (x, z)."""
        h = self.hull
        tree = self._tree([n for n in self.nodes if n in ("Hull", self.planks) or n.startswith("Gun")], True)
        high = max(d[0] for d in self.decks)
        low = min(d[0] for d in self.decks)
        x0 = -math.ceil(h.beam / 2 / step) * step
        z0 = math.floor(h.back / step) * step
        w, l = int(round(-2 * x0 / step)) + 1, int(math.ceil(h.length / step)) + 1
        sky = high + 1.45

        def ray(x, z):
            hit = tree.ray_cast(Vector((x, sky, z)), Vector((0, -1, 0)), sky - low + 0.3)
            return -99.0 if hit[0] is None else hit[0].y
        ring = [(r * math.cos(TAU * k / m), r * math.sin(TAU * k / m)) for r, m in ((REACH, 16), (REACH * 0.55, 8)) for k in range(m)]
        grid = np.full((l, w), -99.0)
        for j in range(l):
            for i in range(w):
                x, z = x0 + i * step, z0 + j * step
                y = ray(x, z)
                if y < low - 0.05:
                    continue
                round_ = [ray(x + a, z + b) for a, b in ring]
                if max(round_) < y + 0.52 and min(round_) > y - 0.75:
                    # on stairs: the middle of the steps around, so that nobody hops
                    line = [ray(x, z + q) for q in (-0.3, -0.2, -0.1, 0, 0.1, 0.2, 0.3)]
                    grid[j, i] = np.mean(line) if max(line) - min(line) > 0.08 else y
        keep = np.full((l, w), False)
        todo = [(int(round((start[1] - z0) / step)), int(round((start[0] - x0) / step)))]
        if grid[todo[0]] < -90:
            print("model   ERROR: nobody can stand at the start", start)
            todo = []
        while todo:
            j, i = todo.pop()
            if keep[j, i]:
                continue
            keep[j, i] = True
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (j + a, i + b)
                if 0 <= q[0] < l and 0 <= q[1] < w and not keep[q] and grid[q] > -90 and abs(grid[q] - grid[j, i]) < 0.5:
                    todo.append(q)
        grid[~keep] = -99
        self.grid = grid
        return {"step": step, "x0": x0, "z0": z0, "w": w, "h": l, "y": [round(float(q), 2) if q > -90 else -99 for q in grid.ravel()]}

    def floor(self, walk, x, z):
        i, j = int(round((x - walk["x0"]) / walk["step"])), int(round((z - walk["z0"]) / walk["step"]))
        return self.grid[j, i] if 0 <= i < walk["w"] and 0 <= j < walk["h"] else -99.0

    def finish(self, spots, book="ships.json", file=None, helm=None):
        """spots: helm, nest, nest_foot, fish, stand, bow with (x, y, z, yaw) (guns come by themselves); heights of those on the decks are taken from the floor.
        Writes the model and its entry in assets/models/sea/<book>."""
        h = self.hull
        spots = {"nest": [], "nest_foot": [], **spots, "guns_l": self.gunners[1], "guns_r": self.gunners[-1]}
        walk = self.walk((spots["helm"][0], spots["helm"][2]))
        for name, value in spots.items():
            for p in value if value and isinstance(value[0], (list, tuple)) else [value]:
                if name == "nest" or not p:
                    continue
                y = self.floor(walk, p[0], p[2])
                if y < -90:
                    print("model   ERROR: %s %s: no room" % (name, [round(q, 2) for q in p]))
                else:
                    p[1] = float(y)
        stand = [p for p in spots.get("stand", [])]
        for i, p in enumerate(stand):
            for q in stand[:i]:
                if math.hypot(p[0] - q[0], p[2] - q[2]) < 1.0:
                    print("model   ERROR: stand places too near", p, q)

        def tidy(v):
            return [tidy(q) for q in v] if isinstance(v, (list, tuple)) else round(float(v), 3)
        self._report(walk)
        heaps = self.heaps()
        self._corners(heaps)
        total = 0
        for name in sorted(heaps, key=lambda n: (n != "Hull", n)):
            node(name, heaps[name], self.origins[name], turned=self.turned.get(name, 0.0))
            total += heaps[name].count()
        for mat in bpy.data.materials:
            if mat.name.startswith("paint") and mat.use_nodes:
                mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.5
        print("model   " + ", ".join("%s %d" % q for q in sorted(self.tally.items(), key=lambda q: -q[1])))
        print("model %s: %d triangles, %d nodes" % (self.name, total, len(heaps)))
        os.makedirs(FOLDER, exist_ok=True)
        path = os.path.join(FOLDER, (file or "ship_" + self.name) + ".glb")
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_apply=True, export_yup=True, export_attributes=False, export_colors=True, export_animations=False)
        top = max(m.v[:, 1].max() for _, m in self.nodes["Hull"])
        if self.figure:
            spots["figure"] = [self.figure]
        data = {"cloths": self.cloths, "length": h.length, "beam": h.beam, "height": round(float(top), 2), "eye": min(d[0] for d in self.decks), "walk": walk, "spots": {k: tidy(v) for k, v in spots.items()},
                "ports_l": tidy(self.ports[1]), "ports_r": tidy(self.ports[-1]), "wake": [round(h.half(q * h.length / 2, 0.0), 2) for q in (0.62, 0.0, -0.80)]}
        book = os.path.join(FOLDER, book)
        old = json.load(open(book)) if os.path.exists(book) else {}
        old[self.name] = data
        with open(book, "w") as f:
            f.write("{\n" + ",\n".join("%s: %s" % (json.dumps(k), json.dumps(v, separators=(",", ":"))) for k, v in old.items()) + "\n}\n")

    def _report(self, walk):
        """The walking grid as letters (bow at the bottom)."""
        low = min(d[0] for d in self.decks)
        for j in range(0, walk["h"]):
            row = self.grid[j]
            print("model   " + "%6.2f " % (walk["z0"] + j * walk["step"]) + "".join("." if q < -90 else str(int(min(max((q - low) * 5, 0), 9))) for q in row))


