"""Below the deck (docs/references/sea_rooms.jpg): four rooms standing side by side like a doll's house, open to the player, and the hatch on the deck.
assets/models/sea/room_{cabin,galley,crew,hold,end}.glb, hatch.glb and rooms.json: what stands in the way, where to stand, how things hang.
A room: x -4..4, the side of the ship at z = -2.6, open at z = 2.6, the floor at y = 0, beams at 4. Nodes: Room, Glow (shines), Pane (the sea outside),
Lamp* (swing), Globe, Hammock*, Crank, Soup, Fire, Lid*, Dice, Pawn*, Pile* and Royal (only in the royal ship).
Usage: tools/blender/build.sh "sea_rooms.py [name ...]" """
import json
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sea_land import (A, SKIN, TAU, Heap, barrel, box, crate, disc, export, lathe, lin, lump, mix, one_kind, out, post, put, reset, rope, sag, shell, smooth, solid)  # noqa: E402
import sea_land  # noqa: E402
from sea_things import coin  # noqa: E402

FILE = os.path.join(sea_land.OUT, "sea", "rooms.json")
HALF, BACK, FRONT, TALL = 4.0, -2.6, 2.6, 4.0
WOOD, WOOD_DARK, WOOD_LIGHT = "#ba7b45", "#7f4c2c", "#dfa86c"
WALL, WALL_LOW, SEAM = "#dba868", "#b3753f", "#7a4a28"
BEAM, BEAM_LIGHT = "#94562c", "#c98547"
FLOOR = ("#b9743f", "#c27d46", "#ae6a37", "#c98750")
GOLD, GOLD_DARK, GOLD_LIGHT = "#f0b13a", "#b87a18", "#ffe08a"
IRON, IRON_DARK, IRON_LIGHT = "#6d7480", "#454a56", "#a3adba"
CREAM = "#fff1d6"


def far(y):
    """The side of the ship: how far behind it is at this height."""
    return BACK - 0.34 * math.sin(math.pi * min(max(y / TALL, 0), 1) * 0.92)


class Room:
    def __init__(self, name):
        self.name, self.heap, self.glow, self.pane, self.nodes = name, Heap(), Heap(), Heap(), []
        self.block, self.stops, self.stand, self.lamps = [], {}, [], []
        self.rnd = random.Random(len(name) * 7 + 3)

    def set(self, other, at=(0, 0, 0), turn=0.0, size=1.0, **more):
        self.heap.set(other, at, turn, size, **more)

    def moving(self, name, heap, at, kind=SKIN):
        self.nodes.append((name, one_kind(heap, kind), at))

    def solid(self, x0, x1, z0, z1, shade=True):
        self.block.append((x0, x1, z0, z1, shade))

    # --- the shell ---

    def shell(self, low=WALL_LOW, wall=WALL, gold=False):
        self.floor()
        h, rnd = self.heap, self.rnd
        wide = 2 * HALF
        ys = [0.0, 1.15] + [1.15 + 0.405 * k for k in range(1, 8)]
        # a dark skin behind the boards
        n = 10
        v = [(x, y, far(y) - 0.03) for y in np.linspace(0, TALL, n + 1) for x in (-HALF, HALF)]
        put(h, v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], [lin(SEAM)] * len(v), normals=[(0, 0, 1)] * len(v), shade=0)

        def board(x0, x1, y0, y1, c, e=0.016, lift=0.0):
            v, col = [], []
            for x, y in ((x0 + e, y0 + e), (x1 - e, y0 + e), (x1 - e, y1 - e), (x0 + e, y1 - e)):
                v.append((x, y, far(y) + lift))
                rib = min(abs(x - q) for q in (-HALF, -HALF / 3, HALF / 3, HALF))
                dark = 0.34 * math.exp(-max(rib - 0.2, 0) / 0.35) + 0.30 * math.exp(-y / 0.45) + 0.25 * math.exp(-(TALL - y) / 0.4)
                col.append(mix(c, SEAM, min(dark, 0.6)))
            put(h, v, [(0, 1, 2, 3)], A(col), normals=[(0, 0, 1)] * 4, shade=0)
        for k in range(1, len(ys) - 1):  # long boards above
            x = -HALF
            while x < HALF - 0.01:
                to = min(HALF, x + rnd.uniform(2.4, 4.2))
                if HALF - to < 1.0:
                    to = HALF
                c = mix(wall, WOOD_LIGHT if rnd.random() < 0.5 else WOOD, rnd.uniform(0.0, 0.45))
                for a, b in zip(np.linspace(x, to, 7), np.linspace(x, to, 7)[1:]):
                    board(a, b, ys[k], ys[k + 1], c, 0.0 if a > x and b < to else 0.012)
                x = to
        for k in range(20):  # short upright ones below
            c = mix(low, WOOD, rnd.uniform(0, 0.4))
            board(-HALF + wide * k / 20, -HALF + wide * (k + 1) / 20, 0.0, 1.15, c, 0.016, 0.02)
        trim = GOLD if gold else WOOD_LIGHT
        box((wide, 0.13, 0.12), (0, 1.16, far(1.16) + 0.05), trim, h=h, bevel=0.03)
        box((wide, 0.22, 0.10), (0, 0.10, far(0) + 0.05), BEAM, h=h, bevel=0.03)
        # ribs bent like the ship, a rail over everything, ends of beams
        for x in (-HALF / 3, HALF / 3):
            self.rib(x, 0.34)
        box((wide, 0.34, 0.52), (0, TALL + 0.12, far(TALL) + 0.05), BEAM_LIGHT, h=h, bevel=0.06, top="#dda062")
        for x in (-2 * HALF / 3, 0.0, 2 * HALF / 3):
            box((0.36, 0.36, 1.15), (x, TALL - 0.06, far(TALL) + 0.75), BEAM_LIGHT, h=h, bevel=0.04)
            self.rings((x, TALL - 0.06, far(TALL) + 1.33), 0.15)
        if gold:
            box((wide, 0.09, 0.09), (0, 3.36, far(3.36) + 0.04), GOLD, h=h, bevel=0.02)
            for x in (-3.0, -2.05, -0.5, 0.5, 2.05, 3.0):
                self.curl(x, 3.62, 1 if x > 0 else -1)
            for x in np.arange(-3.6, 3.7, 0.8):
                if min(abs(x - HALF / 3), abs(x + HALF / 3)) > 0.3:
                    self.frame(x, 0.62, 0.30, 0.24)

    def rings(self, at, r):
        """The end of a sawn beam."""
        x, y, z = at
        for k, (q, c) in enumerate(((r, "#e6b678"), (r * 0.62, "#b87c44"), (r * 0.42, "#e0ac6c"))):
            v = [(x, y, z + 0.004 * k)] + [(x + q * math.cos(TAU * i / 9), y + q * math.sin(TAU * i / 9), z + 0.004 * k) for i in range(9)]
            put(self.heap, v, [(0, 1 + i, 1 + (i + 1) % 9) for i in range(9)], [lin(c)] * 10, normals=[(0, 0, 1)] * 10, shade=0)

    def curl(self, x, y, side):
        for s in (-1, 1):
            p = [(x + s * side * (0.05 + 0.17 * t + 0.10 * math.sin(t * 5.2)), y + 0.09 * math.cos(t * 5.2), far(y) + 0.05) for t in np.linspace(0, 1.4, 9)]
            rope(p, 0.03, GOLD, 4, self.heap)

    def frame(self, x, y, w, t):
        z = far(y) + 0.05
        rope([(x - w, y - t, z), (x + w, y - t, z), (x + w, y + t, z), (x - w, y + t, z)], 0.03, GOLD, 4, self.heap, True)

    def rib(self, x, deep, wide=0.32):
        h = self.heap
        ys = np.linspace(0, TALL, 9)
        v, c = [], []
        for y in ys:
            k = deep + 0.55 * max(0, (y - 2.9) / 1.1) ** 2  # a knee under the beam
            for dx, dz, col in ((-wide / 2, 0, BEAM), (-wide / 2 + 0.05, k, BEAM_LIGHT), (wide / 2 - 0.05, k, BEAM_LIGHT), (wide / 2, 0, BEAM)):
                v.append((x + dx, y, far(y) + dz))
                c.append(mix(col, SEAM, 0.35 * math.exp(-y / 0.4)))
        f = [(4 * i + k, 4 * i + k + 1, 4 * i + k + 5, 4 * i + k + 4) for i in range(8) for k in range(3)]
        n = [q for _ in ys for q in ((-1, 0, 0.2), (-0.5, 0, 1), (0.5, 0, 1), (1, 0, 0.2))]
        put(h, v, f, A(c), normals=n, shade=0)

    def floor(self):
        h, rnd = self.heap, self.rnd
        self.later = lambda: None

        def lay():
            rows = 13
            for k in range(rows):
                z0, z1 = BACK + (FRONT - BACK) * k / rows, BACK + (FRONT - BACK) * (k + 1) / rows
                x = -HALF
                while x < HALF - 0.01:
                    to = min(HALF, x + rnd.uniform(1.4, 2.8))
                    if HALF - to < 0.6:
                        to = HALF
                    base = lin(FLOOR[rnd.randrange(4)])
                    m = max(2, round((to - x) / 0.25))
                    xs = np.linspace(x, to, m + 1)
                    xs[0] += 0.014
                    xs[-1] -= 0.014
                    zs = [z0 + 0.014, (z0 + z1) / 2, z1 - 0.014]
                    v = [(a, 0.0, z) for z in zs for a in xs]
                    c = [base * (1 - self.dark(a, z)) + self.warm(a, z) for _, z, a in [(0, z, a) for z in zs for a in xs]]
                    q = m + 1
                    put(h, v, [(j * q + i, (j + 1) * q + i, (j + 1) * q + i + 1, j * q + i + 1) for j in range(2) for i in range(m)], A(c), normals=[(0, 1, 0)] * len(v), shade=0)
                    x = to
            put(h, [(-HALF, -0.012, BACK), (HALF, -0.012, BACK), (HALF, -0.012, FRONT), (-HALF, -0.012, FRONT)], [(0, 3, 2, 1)], [lin(SEAM)] * 4, normals=[(0, 1, 0)] * 4, shade=0)
            box((2 * HALF, 0.42, 0.34), (0, -0.20, FRONT + 0.15), BEAM_LIGHT, h=h, bevel=0.07, top="#d89c5e")
            for x in np.arange(-3.0, 3.5, 2.0):  # joints
                box((0.03, 0.36, 0.02), (x + 0.4, -0.22, FRONT + 0.325), SEAM, h=h)
            box((2 * HALF, 0.5, 0.2), (0, -0.62, FRONT + 0.02), BEAM, h=h)
        self.lay = lay

    def dark(self, x, z):
        k = 0.42 * math.exp(-(z - BACK) / 0.4)
        for x0, x1, z0, z1, shade in self.block:
            if shade:
                d = math.hypot(max(x0 - x, 0, x - x1), max(z0 - z, 0, z - z1))
                k = max(k, 0.50 * math.exp(-d / 0.28))
        return min(k, 0.55)

    def warm(self, x, z):
        k = sum(math.exp(-((x - a) ** 2 + (z - b) ** 2) / 1.6) for a, b in self.lamps)
        return A((0.13, 0.065, 0.015)) * min(k, 1.2)

    # --- things of every room ---

    def window(self, x, y=2.42, r=0.46):
        """A round window: gold round the sea."""
        h, z = self.heap, far(y)
        n = 20
        ring = lambda q, dz: [(x + q * math.cos(TAU * i / n), y + q * math.sin(TAU * i / n), z + dz) for i in range(n)]  # noqa: E731
        prof = [(r + 0.20, 0.0), (r + 0.20, 0.10), (r + 0.10, 0.17), (r + 0.02, 0.15), (r, 0.03)]
        cols = [GOLD_DARK, GOLD, GOLD_LIGHT, GOLD, GOLD_DARK]
        v = sum((ring(*p) for p in prof), [])
        nn = []
        for k in range(5):
            o, f = ((1, 0.1), (0.8, 0.7), (0, 1), (-0.7, 0.7), (-1, 0.1))[k]
            nn += [(o * math.cos(TAU * i / n), o * math.sin(TAU * i / n), f) for i in range(n)]
        put(h, v, [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(4) for i in range(n)], sum(([lin(c)] * n for c in cols), []), normals=nn, shade=0.25)
        for i in range(8):
            a = TAU * (i + 0.5) / 8
            self.set(lump((0.045, 0.045, 0.045), GOLD_LIGHT, GOLD_DARK, 1, 6, 2, 0, low=-1), (x + (r + 0.12) * math.cos(a), y + (r + 0.12) * math.sin(a), z + 0.155))
        v = [(x, y, z + 0.035)] + [(x + r * math.cos(TAU * i / n), y + r * math.sin(TAU * i / n), z + 0.035) for i in range(n)]
        # colours carry the place in the picture: x and y round the middle
        c = [A((0.5 + 0.5 * (p[0] - x) / r, 0.5 + 0.5 * (p[1] - y) / r, 0.5)) for p in v]
        put(self.pane, v, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], A(c), normals=[(0, 0, 1)] * len(v), shade=0, kind="glow")

    def lamp(self, x, z, y=TALL - 0.2, long=0.45):
        """A lantern on a chain; its origin is the hook."""
        h, g = Heap(), Heap()
        for k in range(int(long / 0.11)):
            rope([(0.035 * math.cos(q) * (k % 2 == 0), -0.06 - 0.11 * k + 0.06 * math.sin(q), 0.035 * math.cos(q) * (k % 2)) for q in np.linspace(0, TAU, 7)[:-1]], 0.013, IRON_DARK, 3, h, True)
        y0 = -long - 0.62
        for prof, c in (([(0.10, y0 + 0.62), (0.16, y0 + 0.56), (0.25, y0 + 0.44), (0.23, y0 + 0.40)], [IRON, IRON, IRON_LIGHT, IRON_DARK]),
                        ([(0.0, y0 - 0.06), (0.16, y0 - 0.05), (0.24, y0), (0.22, y0 + 0.05)], [IRON_DARK, IRON_DARK, IRON_LIGHT, IRON_DARK])):
            h.set(lathe(prof, c, 6), (0, 0, 0))
        for i in range(6):
            a = TAU * i / 6
            post((0.20 * math.cos(a), y0 + 0.03, 0.20 * math.sin(a)), (0.21 * math.cos(a), y0 + 0.42, 0.21 * math.sin(a)), 0.022, IRON_DARK, 4, h=h)
        g.set(lathe([(0.0, y0 + 0.03), (0.17, y0 + 0.05), (0.19, y0 + 0.22), (0.16, y0 + 0.40)], ["#ffb84a", "#ffc95c", "#fff3bf", "#ffc95c"], 6, kind="glow"), (0, 0, 0))
        k = len(self.lamps) + 1
        self.moving("Lamp%d" % k, h, (x, y, z))
        self.moving("LampGlow%d" % k, g, (x, y, z), "glow_both")
        self.lamps.append((x, z + 0.3))
        self.hang = getattr(self, "hang", []) + [[x, y + y0 + 0.2, z]]

    def partition(self, side):
        """Half a wall towards the next room: boards at the back, a post and a beam over the way through."""
        h = self.heap
        x = side * (HALF - 0.09)
        z1 = -0.55
        n = 8
        for k in range(n):
            y0, y1 = TALL * k / n + 0.012, TALL * (k + 1) / n - 0.012
            c = mix(WALL if k > 2 else WALL_LOW, WOOD, self.rnd.uniform(0, 0.4))
            v = [(x, y0, far(y0)), (x, y0, z1), (x, y1, z1), (x, y1, far(y1))]
            put(h, v, [(0, 1, 2, 3)], [mix(c, SEAM, 0.45), c, c, mix(c, SEAM, 0.45)], normals=[(-side, 0, 0)] * 4, shade=0)
        box((0.18, TALL, 0.30), (side * (HALF - 0.09), TALL / 2, z1), BEAM_LIGHT, h=h, bevel=0.0)
        box((0.18, 0.36, FRONT - z1 + 0.2), (side * (HALF - 0.09), TALL + 0.10, (FRONT + z1) / 2 + 0.1), BEAM_LIGHT, h=h, top="#dda062")
        box((0.18, 0.12, z1 - BACK), (side * (HALF - 0.1), 1.16, (BACK + z1) / 2), WOOD_LIGHT, h=h)
        self.set(lathe([(0.0, 0), (0.26, 0), (0.26, 0.16), (0.2, 0.2)], [IRON_DARK, IRON, IRON_LIGHT, IRON], 8), (side * HALF, 0, z1))
        self.solid(*sorted((side * HALF, side * (HALF - 0.12))), BACK, z1 + 0.15)

    def stop(self, name, x, z, yaw, near):
        self.stops[name] = {"at": [x, z], "yaw": yaw, "near": near}

    def save(self, info):
        self.lay()
        out("Room", one_kind(self.heap, SKIN))
        if self.glow.parts:
            out("Glow", one_kind(self.glow, "glow_both"))
        if self.pane.parts:
            out("Pane", one_kind(self.pane, "glow_both"))
        for name, heap, at in self.nodes:
            out(name, heap, at)
        export("sea/room_" + self.name)
        info[self.name] = {"block": [[round(q, 2) for q in b[:4]] for b in self.block], "stops": self.stops, "stand": self.stand, "lamps": [[round(q, 2) for q in p] for p in getattr(self, "hang", [])]}


# --- furniture ---

def table_leg(h, x, z, y, r=0.07, color=WOOD):
    h.set(lathe([(r * 1.2, 0), (r * 1.3, 0.05), (r * 0.7, 0.12), (r * 1.1, y * 0.45), (r * 0.7, y * 0.75), (r * 1.3, y * 0.85), (r * 1.2, y)], [WOOD_DARK, color, WOOD_DARK, color, WOOD_DARK, color, color], 8), (x, 0, z))


def stool(tall=0.52, r=0.30):
    h = Heap()
    for i in range(3):
        a = TAU * i / 3 + 0.5
        post((1.0 * r * math.cos(a), 0, 1.0 * r * math.sin(a)), (0.6 * r * math.cos(a), tall - 0.08, 0.6 * r * math.sin(a)), 0.055, WOOD_DARK, 6, h=h)
    h.set(lathe([(0.0, tall - 0.12), (r, tall - 0.12), (r * 1.06, tall - 0.05), (r, tall), (0, tall + 0.01)], [WOOD_DARK, WOOD_DARK, WOOD, WOOD_LIGHT, "#e0a868"], 12), (0, 0, 0))
    return h


def pillow(w, t, d, colors, h, at, turn=0.0, tilt=0.0, roll=0.0, stripes=2):
    """A soft cushion of patches."""
    n = 8
    v, c, f = [], [], []
    for s in (1, -1):
        for j in range(n + 1):
            for i in range(n + 1):
                a, b = 2 * i / n - 1, 2 * j / n - 1
                e = (max(0, 1 - a ** 4) * max(0, 1 - b ** 4)) ** 0.5
                k = 1 - 0.06 * (a * a * b * b < 0.3)
                v.append((a * w / 2 * k, s * t / 2 * e, b * d / 2 * k))
                c.append(lin(colors[(int((i / n) * stripes * 0.999) + int((j / n) * stripes * 0.999)) % len(colors)]))
    q = (n + 1) ** 2
    for o in (0, q):
        for j in range(n):
            for i in range(n):
                g = (o + j * (n + 1) + i, o + j * (n + 1) + i + 1, o + (j + 1) * (n + 1) + i + 1, o + (j + 1) * (n + 1) + i)
                f.append(g if o else g[::-1])
    one = put(Heap(), v, f, A(c), shade=0.35)
    h.set(one, at, turn, tilt=tilt, roll=roll)


def fish_hung(h, x, y, z, k=1.0):
    n = 9
    v, c = [], []
    for i, (t, w) in enumerate(((0, 0.03), (0.08, 0.06), (0.22, 0.095), (0.4, 0.10), (0.56, 0.06), (0.66, 0.03), (0.8, 0.10))):
        for s in range(6):
            a = TAU * s / 6
            v.append((x + w * k * math.cos(a), y - t * k, z + (w * 0.45 if i < 6 else 0.012) * k * math.sin(a)))
            c.append(mix("#8fa3b8", "#dfe9f2", 0.5 - 0.5 * math.cos(a)))
    put(h, v, [(6 * i + s, 6 * i + (s + 1) % 6, 6 * i + 6 + (s + 1) % 6, 6 * i + 6 + s) for i in range(6) for s in range(6)], A(c), shade=0.2)
    disc_ = [(x + 0.055 * k + 0.012 * math.cos(q), y - 0.10 * k + 0.018 * math.sin(q), z + 0.04 * k) for q in np.linspace(0, TAU, n)[:-1]]
    put(h, disc_, [tuple(range(8))], [lin("#22242c")] * 8, normals=[(0, 0, 1)] * 8, shade=0)


def star_fish(h, at, r=0.2, color="#ff9d5c"):
    v = [(0, 0, 0.09)] + [(q * math.sin(TAU * i / 10), q * math.cos(TAU * i / 10), 0) for i in range(10) for q in [r if i % 2 == 0 else r * 0.42]]
    v = A(v) + A(at)
    put(h, v, [(0, 1 + i, 1 + (i + 1) % 10) for i in range(10)], [mix(color, "#ffffff", 0.35)] + [lin(color)] * 10, normals=[(0, 0, 1)] * 11, shade=0.1)


# --- the rooms ---

def cabin(info):
    m = Room("cabin")
    m.shell(gold=True)
    h = m.heap
    for x in (-3.15, 0.0, 2.7):
        m.window(x)
    m.lamp(-1.5, -1.2)
    m.lamp(1.6, -1.2)
    # the globe on its stand
    gx, gz = -3.0, -0.95
    for i in range(4):
        a = TAU * i / 4 + 0.6
        table_leg(h, gx + 0.52 * math.cos(a), gz + 0.52 * math.sin(a), 0.86, 0.06)
    rope([(gx + 0.60 * math.cos(TAU * i / 18), 0.90, gz + 0.60 * math.sin(TAU * i / 18)) for i in range(18)], 0.075, WOOD_LIGHT, 6, h, True)
    m.set(lathe([(0, 0.18), (0.42, 0.18), (0.46, 0.22), (0.42, 0.27), (0, 0.27)], [WOOD_DARK, WOOD_DARK, WOOD, WOOD_LIGHT, WOOD], 14), (gx, 0, gz))
    rope([(gx + 0.60 * math.sin(q) * math.cos(0.4), 1.0 + 0.60 * math.cos(q), gz + 0.60 * math.sin(q) * math.sin(0.4)) for q in np.linspace(-0.45, math.pi + 0.45, 15)], 0.03, GOLD, 5, h)
    globe = Heap()
    v, c, f = [], [], []
    nu, nv = 28, 16
    rnd = random.Random(4)
    lands = [(rnd.uniform(0, TAU), rnd.uniform(-0.9, 1.0), rnd.uniform(0.32, 0.62)) for _ in range(9)]
    for j in range(nv + 1):
        b = math.pi * (j / nv - 0.5)
        for i in range(nu):
            a = TAU * i / nu
            p = A((math.cos(b) * math.cos(a), math.sin(b), math.cos(b) * math.sin(a)))
            v.append(p * 0.50)
            k = min(math.acos(float(np.clip(p @ (math.cos(lb) * math.cos(la), math.sin(lb), math.cos(lb) * math.sin(la)), -1, 1))) / r for la, lb, r in lands)
            k += 0.16 * math.sin(5 * a + 3 * b) * math.cos(4 * b)
            c.append(lin(CREAM) if abs(b) > 1.25 else lin("#62c04a") if k < 0.8 else lin("#a9dd6a") if k < 1.0 else lin("#3f9ede"))
    for j in range(nv):
        f += [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for i in range(nu)]
    put(globe, v, f, A(c), normals=A(v) * 2, shade=0.25)
    m.moving("Globe", globe, (gx, 1.02, gz))
    m.solid(gx - 0.6, gx + 0.6, gz - 0.6, gz + 0.6)
    m.stop("globe", -2.05, 0.15, -2.4, [gx, 1.2, gz])
    # shelves with treasures, a writing desk
    for k, y in enumerate((2.02, 2.76)):
        box((1.65, 0.09, 0.42), (-1.50 - 0.62, y, far(y) + 0.24), WOOD_LIGHT, h=h, bevel=0.02)
        for x in (-2.75, -1.55):
            box((0.09, 0.2, 0.30), (x, y - 0.13, far(y) + 0.18), WOOD_DARK, h=h)
    dx, dz = -1.72, -2.12
    box((1.35, 0.10, 0.72), (dx, 0.92, dz), WOOD_LIGHT, h=h, bevel=0.03)
    box((1.2, 0.24, 0.58), (dx, 0.76, dz), WOOD, h=h)
    for s in (-1, 1):
        box((0.5, 0.16, 0.03), (dx + s * 0.29, 0.76, dz + 0.30), WOOD_LIGHT, h=h)
        m.set(lump((0.035, 0.035, 0.035), GOLD_LIGHT, GOLD, 1, 6, 2, 0, low=-1), (dx + s * 0.29, 0.76, dz + 0.33))
        for z in (-0.24, 0.24):
            table_leg(h, dx + s * 0.55, dz + z, 0.66, 0.055)
    box((0.62, 0.02, 0.40), (dx + 0.02, 0.985, dz), CREAM, h=h, turn=0.12)
    for k in range(4):
        box((0.42, 0.004, 0.02), (dx + 0.02, 0.998, dz - 0.12 + 0.08 * k), "#c9a87a", h=h, turn=0.12)
    m.set(lathe([(0.10, 0), (0.12, 0.07), (0.05, 0.13), (0.06, 0.16)], ["#3b3f52", "#565c78", "#3b3f52", "#565c78"], 9), (dx + 0.48, 0.97, dz - 0.1))
    rope([(dx + 0.48, 1.08, dz - 0.1), (dx + 0.54, 1.35, dz - 0.1), (dx + 0.66, 1.58, dz - 0.1)], 0.05, CREAM, 4, h, sizes=[0.012, 0.07, 0.01])
    m.set(stool(), (dx + 0.1, 0, dz + 0.78))
    m.solid(dx - 0.7, dx + 0.7, BACK, dz + 1.05)
    # the map table on a rug
    tx, tz = 0.75, 0.05
    for r, c in ((1.62, "#2f5f9c"), (1.48, "#f0c25a"), (1.38, "#3f7cc0"), (0.9, "#f0c25a"), (0.84, "#2f5f9c")):
        m.set(disc((0, 0, 0), r, c, around=28), (tx, 0.012 + 0.004 * (1.7 - r), tz))
    m.set(lathe([(0.52, 0.0), (0.5, 0.10), (0.18, 0.2), (0.15, 0.6), (0.24, 0.74), (0.0, 0.75)], [WOOD_DARK, WOOD, WOOD_DARK, WOOD, WOOD_DARK, WOOD], 10), (tx, 0, tz))
    m.set(lathe([(0.9, 0.74), (1.0, 0.76), (1.03, 0.82), (0.98, 0.88), (0.0, 0.88)], [WOOD_DARK, WOOD_DARK, WOOD, WOOD_LIGHT, "#dca462"], 26), (tx, 0, tz))
    n = 8
    v = [(-0.62 + 1.24 * i / n, 0.895 + 0.012 * math.sin(i * 1.3), s * 0.40) for s in (-1, 1) for i in range(n + 1)]
    sheet = put(Heap(), v, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], [mix("#f7e2b0", "#e8c98a", 0.5 + 0.5 * math.cos(i)) for i in range(2 * n + 2)], up=True, shade=0)
    rnd = random.Random(8)
    for x, z, r, c in ((-0.32, -0.12, 0.13, "#8fcf6a"), (0.05, 0.16, 0.15, "#e6b86a"), (0.35, -0.14, 0.12, "#8fcf6a")):
        sheet.set(disc((x, 0.915, z), r, c, around=9, wobble=0.2, seed=rnd.random() * 6))
    for t in np.linspace(0, 1, 8):
        sheet.set(disc((-0.32 + 0.62 * t, 0.92, -0.10 + 0.24 * math.sin(t * 4)), 0.022, "#c0523c", around=6))
    for s in (-1, 1):
        box((0.20, 0.012, 0.05), (0.35, 0.925, -0.12), "#e0402f", h=sheet, turn=s * 0.8)
        post((s * 0.66, 0.955, -0.44), (s * 0.66, 0.955, 0.44), 0.065, "#f2d79c", 8, end="#c79f5c", h=sheet, foot=True)
    m.set(sheet, (tx, 0, tz), 0.15)
    m.solid(tx - 0.95, tx + 0.95, tz - 0.85, tz + 0.85)
    m.stop("map", 0.75, 1.45, math.pi, [tx, 1.3, tz])
    # drawers with a little chest
    box((0.95, 1.12, 0.60), (1.42, 0.56, BACK + 0.30), WOOD, h=h, bevel=0.0, top=WOOD_LIGHT)
    for k in range(3):
        box((0.80, 0.28, 0.03), (1.42, 0.24 + 0.33 * k, BACK + 0.61), WOOD_LIGHT, h=h)
        m.set(lump((0.045, 0.045, 0.045), GOLD_LIGHT, GOLD, 1, 6, 2, 0, low=-1), (1.42, 0.24 + 0.33 * k, BACK + 0.64))
    box((1.05, 0.08, 0.70), (1.42, 1.15, BACK + 0.32), WOOD_LIGHT, h=h, bevel=0.02)
    m.solid(0.9, 1.92, BACK, BACK + 0.7)
    # the bed, its head at the back
    bx, bz = 2.98, -1.25
    for z, y in ((BACK + 0.22, 1.45), (bz + 1.18, 0.80)):
        n = 8
        v = [(bx - 0.78 + 1.56 * i / n, 0.12, z + s * 0.06) for s in (-1, 1) for i in range(n + 1)] + [(bx - 0.78 + 1.56 * i / n, y - 0.28 + 0.28 * math.sin(math.pi * i / n), z + s * 0.06) for s in (-1, 1) for i in range(n + 1)]
        q = n + 1
        f = [(i, i + 1, 2 * q + i + 1, 2 * q + i) for i in range(n)] + [(q + i, q + i + 1, 3 * q + i + 1, 3 * q + i) for i in range(n)] + [(2 * q + i, 2 * q + i + 1, 3 * q + i + 1, 3 * q + i) for i in range(n)]
        solid(h, v, f, [mix(WOOD, WOOD_LIGHT, 0.5)] * len(f) + [lin(WOOD)] * 0, flat=True)
        rope([(bx - 0.78 + 1.56 * i / n, y - 0.26 + 0.28 * math.sin(math.pi * i / n), z) for i in range(n + 1)], 0.09, WOOD_LIGHT, 6, h)
        for s in (-1, 1):
            post((bx + s * 0.82, 0, z), (bx + s * 0.82, y - 0.12, z), 0.09, WOOD, 8, h=h)
            m.set(lump((0.13, 0.13, 0.13), WOOD_LIGHT, WOOD, 1, 9, 4, 0, low=-1.2), (bx + s * 0.82, y + 0.0, z))
    box((1.56, 0.34, 2.36), (bx, 0.36, bz - 0.05), WOOD_DARK, h=h)
    box((1.46, 0.26, 2.24), (bx, 0.62, bz - 0.05), CREAM, h=h, bevel=0.07)
    n, k_ = 6, 8
    v, c = [], []
    patches = ("#3f7cc0", "#f3dca2", "#5b9bdc", "#e9b04a", "#2f5f9c")
    quilt = Heap()
    for j in range(k_):
        for i in range(n):
            e = lambda a: 0.80 - 0.32 * smooth(0.74, 1.0, abs(a))  # noqa: E731
            x0, x1 = 2 * i / n - 1, 2 * (i + 1) / n - 1
            z0, z1 = -0.42 + 1.52 * j / k_, -0.42 + 1.52 * (j + 1) / k_
            put(quilt, [(bx + x0 * 0.80, float(e(x0)), bz + z0), (bx + x1 * 0.80, float(e(x1)), bz + z0), (bx + x1 * 0.80, float(e(x1)), bz + z1), (bx + x0 * 0.80, float(e(x0)), bz + z1)], [(0, 3, 2, 1)],
                [lin(patches[(i // 1 * 2 + j * 3) % 5])] * 4, normals=[(x0 * 0.8, 1, 0), (x1 * 0.8, 1, 0), (x1 * 0.8, 1, 0), (x0 * 0.8, 1, 0)], shade=0.1)
    h.set(quilt)
    rope([(bx + a * 0.80, 0.83 - 0.30 * float(smooth(0.74, 1.0, abs(a))), bz - 0.44) for a in np.linspace(-1, 1, 11)], 0.075, CREAM, 6, h)
    pillow(0.66, 0.30, 0.46, [CREAM, "#efe0c4"], h, (bx - 0.36, 0.90, bz - 0.85), 0.05, -0.45)
    pillow(0.66, 0.30, 0.46, ["#5b9bdc", "#3f7cc0"], h, (bx + 0.36, 0.90, bz - 0.85), -0.05, -0.45)
    m.solid(bx - 0.95, HALF, BACK, bz + 1.35)
    m.stop("bed", 2.85, 0.6, math.pi, [bx, 1.6, bz])
    pillow(0.85, 0.30, 0.85, ["#5b9bdc", "#f3dca2"], h, (2.9, 0.17, 1.05), 0.5)
    m.partition(1)
    royal = Heap()  # red curtains with gold for the king of the seas
    for x in (-3.15, 0.0, 2.7):
        for s in (-1, 1):
            v = [(x + s * (0.62 + 0.05 * i + 0.03 * (i % 2)), y, far(y) + 0.10 + 0.05 * (i % 2)) for y in (3.2, 2.5, 1.55) for i in range(6)]
            put(royal, v, [(6 * j + i, 6 * j + i + 1, 6 * j + 7 + i, 6 * j + 6 + i) for j in range(2) for i in range(5)], [mix("#c62f3c", "#8f1a2c", 0.8 * (i % 2)) for _ in range(3) for i in range(6)], normals=[(0, 0, 1)] * 18, shade=0)
        post((x - 1.0, 3.24, far(3.24) + 0.16), (x + 1.0, 3.24, far(3.24) + 0.16), 0.05, GOLD, 7, h=royal, foot=True)
    m.moving("Royal", royal, (0, 0, 0))
    m.stand = [[-0.6, 0.9, 0.3], [2.0, 1.7, -0.4], [-1.2, 1.9, 0.2], [-3.0, 1.2, 0.5]]
    m.shelf = [[-2.75 + 0.32 * i, y + 0.05, far(y) + 0.26] for y in (2.02, 2.76) for i in range(5)]
    m.save(info)
    info["cabin"]["shelf"] = [[round(q, 3) for q in p] for p in m.shelf]
    info["cabin"]["bed"] = [bx, 0.95, bz + 0.1]


def galley(info):
    m = Room("galley")
    m.shell()
    h = m.heap
    for x in (-2.7, 0.0):
        m.window(x)
    m.lamp(-1.35, -1.0)
    m.lamp(1.2, -1.0)
    # barrels, a crate, sacks
    m.set(barrel(1.25, 1.0, 14), (-3.25, 0, -1.55), 0.3)
    rnd = random.Random(2)
    for k in range(13):
        a, r = rnd.uniform(0, TAU), 0.34 * rnd.random() ** 0.5
        m.set(lump((0.13, 0.13, 0.13), ("#ee4a3a", "#f07a3c", "#e2362f")[k % 3], "#a81f24", k, 8, 4, 0.02, low=-1), (-3.25 + r * math.cos(a), 1.22 + 0.12 * (1 - r / 0.34) + 0.05 * (k % 2), -1.55 + r * math.sin(a)))
    m.set(barrel(1.25, 1.0, 14), (-2.1, 0, -2.05), 1.0)
    m.set(crate(0.85), (-1.15, 0, -2.1), 0.08)
    for x, y, z, s in ((-1.15, 0.85, -2.1, 0.8), (-0.35, 0.0, -1.75, 1.0)):
        m.set(lathe([(0.26 * s, 0), (0.36 * s, 0.14 * s), (0.37 * s, 0.36 * s), (0.25 * s, 0.58 * s), (0.11 * s, 0.66 * s), (0.20 * s, 0.80 * s), (0.0, 0.76 * s)],
                    ["#b99a68", "#d9bd8a", "#e6cd9c", "#d9bd8a", "#a5814f", "#e6cd9c", "#b99a68"], 11, wobble=lambda a, k: 1 + 0.05 * math.sin(3 * a + k)), (x, y, z))
        rope([(x + 0.12 * s * math.cos(TAU * i / 9), y + 0.665 * s, z + 0.12 * s * math.sin(TAU * i / 9)) for i in range(9)], 0.03 * s, "#8a5a2c", 4, h, True)
    m.solid(-3.8, -1.55, BACK, -1.0)
    m.solid(-1.6, 0.05, BACK, -1.35)
    # the counter
    box((1.72, 0.86, 0.72), (1.05, 0.44, -2.18), WOOD, h=h)
    box((1.86, 0.10, 0.86), (1.05, 0.92, -2.16), WOOD_LIGHT, h=h, bevel=0.03, top="#e6b274")
    for s in (-1, 1):
        box((0.72, 0.62, 0.03), (1.05 + s * 0.40, 0.45, -1.81), WOOD_LIGHT, h=h)
        box((0.54, 0.44, 0.02), (1.05 + s * 0.40, 0.45, -1.79), WOOD, h=h)
        m.set(lump((0.045, 0.045, 0.045), GOLD_LIGHT, GOLD, 1, 6, 2, 0, low=-1), (1.05 + s * 0.11, 0.52, -1.77))
    m.set(lathe([(0.10, 0), (0.24, 0.13), (0.26, 0.18), (0.21, 0.16), (0.0, 0.10)], ["#3a7f86", "#4f9ea4", "#8fd3d6", "#3a7f86", "#fff3da"], 12), (0.52, 0.97, -2.1))
    post((0.85, 1.04, -1.98), (1.32, 1.04, -2.10), 0.075, "#e2ae70", 9, h=h, foot=True)
    for s in (-1, 1):
        a, b = A((1.085, 1.04, -2.04)), A((0.47, 0, -0.12)) / math.hypot(0.47, 0.12)
        post(a + b * s * 0.24, a + b * s * 0.38, 0.035, WOOD_DARK, 6, h=h)
    m.set(lathe([(0.22, 0), (0.30, 0.10), (0.32, 0.17), (0.27, 0.15), (0, 0.12)], ["#9a6a34", "#c99250", "#e0b070", "#9a6a34", "#7c5226"], 12), (1.62, 0.97, -2.2))
    for k in range(4):
        m.set(lump((0.26, 0.10, 0.10), "#efb865", "#b8742c", k, 9, 4, 0.03, low=-0.8), (1.60 + 0.07 * k, 1.16 + 0.05 * (k % 2), -2.28 + 0.07 * k), 1.0 + 0.25 * k)
    m.solid(0.05, 2.0, BACK, -1.72)
    # the stove: bricks, a hood, a pot over the fire
    sx, sz = 2.92, -1.72
    rnd = random.Random(5)
    for k in range(4):
        w = 5
        for i in range(w):
            for side in range(2):
                y, c = 0.12 + 0.21 * k, mix("#cbb292", "#a88a6c", rnd.random())
                off = 0.5 * (k % 2)
                x0, x1 = max(-0.92, -0.92 + 1.84 * (i - off) / w), min(0.92, -0.92 + 1.84 * (i + 1 - off) / w)
                if side == 0 and x1 > x0 + 0.05:
                    box((x1 - x0 - 0.025, 0.185, 0.14), (sx + (x0 + x1) / 2, y, sz + 0.60), c, h=h, bevel=0.025)
                elif side == 1 and i < 4:
                    box((0.14, 0.185, 0.29), (sx - 0.90, y, sz - 0.46 + 0.31 * i), c, h=h, bevel=0.025)
    box((1.74, 0.84, 1.2), (sx, 0.43, sz), "#6f5a48", h=h)
    box((2.02, 0.13, 1.42), (sx, 0.95, sz + 0.02), IRON_DARK, h=h, bevel=0.03, top=IRON)
    box((0.62, 0.52, 0.10), (sx - 0.30, 0.42, sz + 0.66), IRON_DARK, h=h, bevel=0.03)
    box((0.50, 0.40, 0.06), (sx - 0.30, 0.42, sz + 0.71), IRON, h=h, bevel=0.02)
    fire = Heap()
    for k in range(3):
        box((0.08, 0.24, 0.02), (sx - 0.44 + 0.14 * k, 0.42, sz + 0.75), "#ffb43c", h=fire, kind="glow")
    v = [(0.24 * math.cos(q), 0.24 * math.sin(q) if q <= math.pi else 0, 0) for q in np.linspace(0, math.pi, 9)]
    put(h, A(v) * (1.2, 1.2, 1) + A((sx + 0.52, 0.26, sz + 0.675)), [tuple(range(9))], [lin("#241712")] * 9, normals=[(0, 0, 1)] * 9, shade=0)
    for k, (w, t, c) in enumerate(((0.22, 0.24, "#ff7a2a"), (0.15, 0.17, "#ffc23c"), (0.08, 0.10, "#fff2b0"))):
        put(fire, [(sx + 0.52 - w, 0.27, sz + 0.68 + 0.006 * k), (sx + 0.52 + w, 0.27, sz + 0.68 + 0.006 * k), (sx + 0.52 + w * 0.5, 0.27 + t * 0.7, sz + 0.68 + 0.006 * k), (sx + 0.52 + 0.02, 0.27 + t, sz + 0.68 + 0.006 * k), (sx + 0.52 - w * 0.5, 0.27 + t * 0.6, sz + 0.68 + 0.006 * k)],
            [(0, 1, 2, 3, 4)], [lin(c)] * 5, normals=[(0, 0, 1)] * 5, kind="glow", shade=0)
    fire.set(lathe([(0.0, 0), (0.40, 0.0), (0.36, 0.06)], ["#ffcf4a", "#ff8a2a", "#ff6a1a"], 12, kind="glow"), (sx - 0.30, 1.02, sz + 0.05))
    m.moving("Fire", fire, (0, 0, 0), "glow_both")
    pot = (sx - 0.30, 1.10, sz + 0.05)
    m.set(lathe([(0.0, 0), (0.34, 0.0), (0.52, 0.16), (0.56, 0.36), (0.47, 0.56), (0.53, 0.60), (0.53, 0.66), (0.44, 0.66), (0.42, 0.52)], [IRON_DARK, IRON_DARK, "#575e6c", IRON, "#575e6c", IRON_LIGHT, IRON_LIGHT, IRON, "#2f333c"], 18), pot)
    for s in (-1, 1):
        rope([(pot[0] + s * 0.52, 1.10 + 0.50, pot[2]), (pot[0] + s * 0.68, 1.62, pot[2]), (pot[0] + s * 0.66, 1.44, pot[2]), (pot[0] + s * 0.55, 1.42, pot[2])], 0.035, IRON_LIGHT, 5, h)
    soup = Heap()
    m.moving("Soup", lathe([(0.0, 0.02), (0.24, 0.02), (0.44, 0.0)], ["#ffffff", "#f4f4f4", "#dddddd"], 16), (pot[0], 1.66, pot[2]))
    del soup
    # the hood
    for (w0, y0), (w1, y1) in (((0.85, 2.62), (0.30, 3.12)), ((0.30, 3.12), (0.26, TALL + 0.3))):
        v = [(pot[0] + a * w, y, sz - 0.1 + b * w * 0.8) for w, y in ((w0, y0), (w1, y1)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        put(h, v, [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)], [lin(IRON)] * 4 + [lin(IRON_LIGHT)] * 4, normals=[(a, 0.3, b) for _ in range(2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], shade=0.3)
    box((1.76, 0.12, 1.42), (pot[0], 2.60, sz - 0.1), IRON_LIGHT, h=h)
    m.set(lathe([(0.10, 0), (0.17, 0.10), (0.13, 0.24), (0.15, 0.27)], ["#a5502c", "#d2703f", "#b55c34", "#e08a55"], 10), (sx + 0.62, 1.02, sz - 0.1))
    box((2.4, 0.03, 0.9), (sx - 0.1, 0.014, sz + 1.15), "#8a8d96", h=h, top="#9aa0aa")
    m.solid(sx - 1.0, HALF, BACK, sz + 0.75)
    m.stop("soup", 3.40, -0.45, math.atan2(-0.8, -1.2), [pot[0], 2.1, pot[2]])
    # what hangs: fish, garlic, ladles
    y, z = 3.2, far(3.2) + 0.45
    rope(sag((-3.75, y + 0.1, z), (-1.5, y + 0.1, z), 0.12, 10), 0.02, "#d8bd8c", 4, h)
    for k in range(5):
        x = -3.45 + 0.42 * k
        fish_hung(h, x, y - 0.10 - 0.08 * math.sin(math.pi * (k + 0.7) / 5.4), z, 0.95)
    rope(sag((-1.15, y + 0.2, z), (1.2, y + 0.2, z), 0.16, 10), 0.02, "#d8bd8c", 4, h)
    for x, long in ((-0.85, 5), (0.80, 5), (1.05, 4)):
        post((x, y + 0.05, z), (x, y - 0.14 * long, z), 0.012, "#a5814f", 4, h=h)
        for k in range(long):
            for s in (-1, 1):
                m.set(lump((0.075, 0.075, 0.085), "#fffaf0", "#d9c6b8", k, 7, 4, 0.03, low=-1), (x + s * 0.06, y - 0.04 - 0.13 * k, z + 0.03 * (k % 2)))
    for k, c in enumerate(("#e2473a", "#ea6a3a", "#c7352f")):
        rope([(-0.45 + 0.12 * k, y + 0.03, z), (-0.45 + 0.12 * k, y - 0.10, z), (-0.42 + 0.12 * k, y - 0.42, z + 0.02)], 0.05, c, 5, h, sizes=[0.01, 0.055, 0.008])
    box((1.0, 0.09, 0.06), (1.85, 2.95, far(2.95) + 0.10), WOOD_DARK, h=h)
    for k in range(3):
        x = 1.50 + 0.30 * k
        post((x, 2.95, far(2.9) + 0.18), (x, 2.42, far(2.9) + 0.18), 0.022, IRON_LIGHT, 5, h=h)
        m.set(lump((0.10, 0.06, 0.10), IRON_LIGHT, IRON, 1, 8, 4, 0, low=-1), (x, 2.36, far(2.9) + 0.18))
    # a table to eat at
    tx, tz = -1.35, 0.45
    box((1.9, 0.10, 0.84), (tx, 0.74, tz), WOOD_LIGHT, h=h, bevel=0.03, top="#e0aa6a")
    for sx_ in (-0.78, 0.78):
        for sz_ in (-0.30, 0.30):
            table_leg(h, tx + sx_, tz + sz_, 0.70, 0.065)
    for k, c in enumerate(("#ea5a4a", "#4a9fdc", "#f3c23c")):
        m.set(lathe([(0.10, 0), (0.19, 0.09), (0.21, 0.14), (0.17, 0.12), (0.0, 0.10)], [c, c, CREAM, c, "#f0a83c"], 11), (tx - 0.6 + 0.6 * k, 0.79, tz + 0.12 * (-1) ** k))
    m.solid(tx - 0.95, tx + 0.95, tz - 0.45, tz + 0.45)
    m.partition(-1)
    m.partition(1)
    m.stand = [[1.55, 0.2, 2.5], [0.55, -0.6, 1.9], [-2.0, 1.5, 0.2], [-0.7, 1.6, -0.3], [2.9, 1.2, -0.4]]
    m.save(info)
    info["galley"]["pot"] = [pot[0], 1.68, pot[2]]
    info["galley"]["cook"] = [1.55, -0.95, 2.0]


def hammock(colors, long, blanket=None):
    """Hangs between two hooks at x = 0 and x = long, y = 0; the origin is the line of the hooks."""
    h = Heap()
    n, w = 14, 6
    v, c = [], []
    a0, a1 = 0.30, long - 0.30
    deep = 0.78
    for i in range(n + 1):
        t = i / n
        x = a0 + (a1 - a0) * t
        half = 0.52 * math.sin(math.pi * (0.10 + 0.80 * t)) ** 0.55
        y = -0.14 - deep * math.sin(math.pi * t) ** 0.9
        for j in range(w + 1):
            s = 2 * j / w - 1
            v.append((x, y + 0.30 * abs(s) ** 2.2 * math.sin(math.pi * (0.1 + 0.8 * t)), half * s))
            c.append(mix(colors[(i // 1) % 2], colors[2], 0.45 * (j % 2)))
    f = [(i * (w + 1) + j, i * (w + 1) + j + 1, (i + 1) * (w + 1) + j + 1, (i + 1) * (w + 1) + j) for i in range(n) for j in range(w)]
    put(h, v, f, A(c), shade=0.25)
    for i, hook in ((0, (0, 0, 0)), (n, (long, 0, 0))):
        for j in range(w + 1):
            post(hook, v[i * (w + 1) + j], 0.014, "#e6d3aa", 3, h=h)
        rope([v[i * (w + 1) + j] for j in range(w + 1)], 0.045, colors[0], 5, h)
    for j in (0, w):
        rope([v[i * (w + 1) + j] for i in range(n + 1)], 0.035, colors[0], 5, h)
    if blanket:
        k0 = 8
        b, bc = [], []
        for i in range(3):
            row = A(v[(k0 + i) * (w + 1):(k0 + i + 1) * (w + 1)])
            pts = [row[k] + (0, 0.03, 0.02) for k in range(w + 1)] + [row[-1] + (0, -0.16, 0.07), row[-1] + (0, -0.36, 0.06)]
            b += pts
            bc += [mix(blanket, "#ffffff", 0.35 * ((i + k) % 2)) for k in range(len(pts))]
        q = w + 3
        put(h, b, [(i * q + k, i * q + k + 1, (i + 1) * q + k + 1, (i + 1) * q + k) for i in range(2) for k in range(q - 1)], A(bc), shade=0.15)
    return h


def crew(info):
    m = Room("crew")
    m.shell()
    h = m.heap
    for x in (-2.7, 0.0, 2.7):
        m.window(x, 2.55)
    # posts and a beam for the hammocks
    pz = -1.35
    xs = (-1.38, 1.22)
    for x in xs:
        box((0.30, TALL, 0.30), (x, TALL / 2, pz), BEAM_LIGHT, h=h, bevel=0.0)
        box((0.42, 0.20, 0.42), (x, 0.10, pz), IRON, h=h, bevel=0.03)
        for y in (1.42, 2.72):
            for k in range(3):
                rope([(x + 0.19 * a, y + 0.055 * k, pz + 0.19 * b) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 0.035, "#e6d3aa", 4, h, True)
        m.solid(x - 0.2, x + 0.2, pz - 0.2, pz + 0.2)
    box((2 * HALF, 0.30, 0.30), (0, TALL + 0.02, pz), BEAM_LIGHT, h=h, bevel=0.04)
    sets = [("#e2473a", "#f7b04a", "#c22f35"), ("#f3bd3a", "#fbe08a", "#d9962a"), ("#3f86d2", "#8fc4f2", "#2f62ac"), ("#5cb845", "#b4e07a", "#3f8f3a")]
    places = [(-3.72, 1.50, 2.16, 0, "#4fae8f"), (-1.20, 1.50, 2.26, 2, "#f3c25a"), (-3.72, 2.80, 2.16, 1, None), (-1.20, 2.80, 2.26, 3, None)]
    beds = []
    for k, (x, y, long, c, blanket) in enumerate(places):
        m.moving("Hammock%d" % (k + 1), hammock(sets[c], long, blanket), (x, y, pz))
        beds.append([round(x + long / 2, 2), round(y - 0.80, 2), pz])
    for y in (1.50, 2.80):
        box((0.10, 0.16, 0.16), (-3.78, y, pz), IRON, h=h)
    m.solid(-3.8, 1.2, pz - 0.35, pz + 0.35, False)
    m.solid(-3.8, 1.2, BACK, pz, False)
    m.stop("hammock", -0.1, -0.35, math.pi, [-0.1, 1.9, pz])
    m.lamp(-0.1, 0.0, TALL - 0.05, 0.3)
    m.lamp(2.75, -1.2)
    # a shelf with the music box
    mx, mz = 2.85, BACK + 0.42
    box((1.5, 0.10, 0.80), (mx, 1.05, mz), WOOD_LIGHT, h=h, bevel=0.03)
    for s in (-1, 1):
        box((0.10, 0.5, 0.5), (mx + s * 0.6, 0.78, mz - 0.10), WOOD_DARK, h=h)
        box((0.12, 1.0, 0.12), (mx + s * 0.6, 0.5, mz + 0.25), WOOD, h=h)
    box((0.82, 0.10, 0.62), (mx, 1.15, mz), WOOD_DARK, h=h, bevel=0.02)
    box((0.72, 0.42, 0.52), (mx, 1.40, mz), WOOD, h=h, bevel=0.03)
    box((0.80, 0.08, 0.60), (mx, 1.64, mz), WOOD_LIGHT, h=h, bevel=0.02)
    v = [(mx + 0.13 * math.sin(TAU * i / 10) * (1 if i % 2 == 0 else 0.45), 1.40 + 0.13 * math.cos(TAU * i / 10) * (1 if i % 2 == 0 else 0.45), mz + 0.27) for i in range(10)]
    put(h, [(mx, 1.40, mz + 0.28)] + v, [(0, 1 + i, 1 + (i + 1) % 10) for i in range(10)], [lin(GOLD_LIGHT)] * 11, normals=[(0, 0, 1)] * 11, shade=0)
    dance = Heap()  # a little penguin turns on the lid
    dance.set(lathe([(0.26, 0), (0.28, 0.05), (0.24, 0.07), (0, 0.07)], [GOLD_DARK, GOLD, GOLD_LIGHT, GOLD_LIGHT], 14))
    dance.set(lathe([(0.0, 0.07), (0.12, 0.08), (0.16, 0.20), (0.14, 0.34), (0.12, 0.42), (0.10, 0.50), (0.0, 0.55)], ["#2b3350"] * 7, 12))
    dance.set(lump((0.11, 0.06, 0.15), "#ffffff", "#dfe6f2", 1, 9, 4, 0, low=-1), (0, 0.22, 0.10))
    dance.set(lathe([(0.04, 0), (0.0, 0.10)], ["#ffa53a", "#ff8a1e"], 6), (0, 0.42, 0.10), tilt=math.pi / 2)
    for s in (-1, 1):
        dance.set(lump((0.018, 0.012, 0.022), "#ffffff", "#ffffff", 1, 5, 3, 0, low=-1), (s * 0.05, 0.47, 0.085))
        dance.set(lump((0.03, 0.05, 0.10), "#2b3350", "#1e2540", 1, 6, 3, 0, low=-1), (s * 0.17, 0.27, 0.0), roll=s * 0.7)
    m.moving("Dancer", dance, (mx, 1.68, mz))
    crank = Heap()
    post((0, 0, 0), (0.14, 0, 0), 0.03, IRON_LIGHT, 6, h=crank)
    post((0.13, 0, 0), (0.13, 0.20, 0), 0.028, IRON_LIGHT, 6, h=crank)
    post((0.10, 0.20, 0), (0.28, 0.20, 0), 0.045, "#e2473a", 7, h=crank, foot=True)
    m.moving("Crank", crank, (mx + 0.36, 1.40, mz))
    m.solid(mx - 0.8, HALF, BACK, mz + 0.45)
    m.stop("music", mx - 0.1, mz + 1.15, math.pi, [mx, 2.1, mz])
    # the game: a round table with a ring of fields
    tx, tz = 1.9, 0.75
    m.set(lathe([(0.34, 0.0), (0.36, 0.08), (0.13, 0.16), (0.12, 0.48), (0.2, 0.58), (0.0, 0.59)], [WOOD_DARK, WOOD, WOOD_DARK, WOOD, WOOD_DARK, WOOD], 10), (tx, 0, tz))
    m.set(lathe([(0.72, 0.58), (0.84, 0.60), (0.86, 0.66), (0.82, 0.70), (0.0, 0.70)], [WOOD_DARK, WOOD_DARK, WOOD, WOOD_LIGHT, "#dca462"], 24), (tx, 0, tz))
    m.set(disc((0, 0, 0), 0.74, "#fff3d6", around=24), (tx, 0.712, tz))
    path = []
    for k in range(10):
        a = TAU * k / 10
        p = (tx + 0.55 * math.sin(a), 0.722, tz + 0.55 * math.cos(a))
        path.append([round(p[0], 3), 0.74, round(p[2], 3)])
        c = "#ffd23c" if k == 0 else ("#ea5a4a", "#4a9fdc", "#5cc45a")[k % 3]
        m.set(disc((0, 0, 0), 0.155 if k == 0 else 0.13, c, around=12), p)
    m.set(disc((0, 0, 0), 0.25, "#8fd6ee", around=16), (tx, 0.72, tz))
    for k, c in enumerate(("#e2473a", "#3f86d2")):
        pawn = Heap().set(lathe([(0.10, 0), (0.11, 0.03), (0.05, 0.10), (0.04, 0.16), (0.085, 0.20), (0.07, 0.27), (0.0, 0.29)], [c, mix(c, "#ffffff", 0.4), c, c, mix(c, "#ffffff", 0.4), c, mix(c, "#ffffff", 0.5)], 10))
        m.moving("Pawn%d" % (k + 1), pawn, (path[0][0] + 0.08 - 0.16 * k, 0.74, path[0][2]))
    dice = Heap()
    s = 0.13
    box((2 * s,) * 3, (0, 0, 0), "#fffdf5", h=dice)
    dots = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)]}
    for axis in range(3):
        for sign in (-1, 1):
            many = dots[axis + 1]
            for a, b in many:
                p = np.zeros((9, 3))
                q = np.arange(8) * TAU / 8
                u, w = (axis + 1) % 3, (axis + 2) % 3
                p[0, u], p[0, w] = a * 0.065, b * 0.065
                p[1:, u], p[1:, w] = a * 0.065 + 0.032 * np.cos(q), b * 0.065 + 0.032 * np.sin(q)
                p[:, axis] = sign * (s + 0.004)
                nn = np.zeros((9, 3))
                nn[:, axis] = sign
                put(dice, p, [(0, 1 + i, 1 + (i + 1) % 8) for i in range(8)], [lin("#2b3350")] * 9, normals=nn, shade=0)
    m.moving("Dice", dice, (tx, 0.86, tz))
    for a in (1.5, 2.9):
        x, z = tx + 1.18 * math.sin(a + 0.9), tz + 1.05 * math.cos(a + 0.9)
        if z < 1.6 and x < 3.4:
            m.set(stool(0.46, 0.26), (x, 0, z))
    m.solid(tx - 0.8, tx + 0.8, tz - 0.75, tz + 0.75)
    m.stop("game", tx - 1.2, tz + 0.15, math.pi / 2, [tx, 1.2, tz])
    # a striped rug
    for k in range(9):
        box((0.25, 0.012, 1.25), (-3.0 + 0.25 * k, 0.010, 1.05), ("#e2473a", "#fff1d6", "#3f86d2")[k % 3], h=h)
    m.partition(-1)
    m.partition(1)
    m.stand = [[-2.0, 1.1, 0.3], [-3.1, 0.7, 0.8], [0.2, 1.2, -0.3], [3.2, 0.2, -0.8], [-1.0, 1.7, 0.1]]
    m.save(info)
    info["crew"].update({"beds": beds, "path": path, "mate": [round(tx + 1.2, 2), round(tz + 0.15, 2), -1.57], "table": [tx, 0.86, tz]})


def hold(info):
    m = Room("hold")
    m.shell("#8a5228", "#b57a42")
    h = m.heap
    for x in (-2.7, 0.0):
        m.window(x, 2.6)
    m.lamp(-1.35, -1.0)
    m.lamp(1.35, -1.0)
    # crates on crates
    m.set(crate(1.05), (-3.25, 0, -2.0), 0.05)
    m.set(crate(0.95), (-2.15, 0, -2.05), -0.08)
    m.set(crate(0.85), (-2.85, 1.05, -2.02), 0.2)
    m.solid(-3.8, -1.65, BACK, -1.45)
    # three barrels where somebody small can hide
    lids = []
    for k, (x, z) in enumerate(((-0.85, -1.9), (0.35, -2.0), (1.50, -1.85))):
        n = 14
        m.set(lathe([(0.40, 0.0), (0.49, 0.20), (0.53, 0.50), (0.53, 0.70), (0.49, 1.0), (0.44, 1.18), (0.37, 1.18), (0.38, 0.75), (0.0, 0.75)], lambda a, j: mix(("#8a5530", "#b9763e", "#c07c40", "#c07c40", "#b9763e", "#d99b5c", "#d99b5c", "#3a2114", "#2a170d")[j], "#6b3f22", 0.30 * (j < 5) * (0.5 + 0.5 * math.sin(a * n / 2))), n), (x, 0, z))
        for y0, y1, r in ((0.12, 0.26, 0.475), (0.92, 1.06, 0.485)):
            m.set(lathe([(r - 0.01, y0), (r + 0.035, y0 + 0.01), (r + 0.035, y1), (r - 0.02, y1)], [IRON_DARK, IRON_LIGHT, IRON, IRON_DARK], n), (x, 0, z))
        lid = Heap().set(lathe([(0.0, 0), (0.46, 0), (0.48, 0.05), (0.45, 0.10), (0.0, 0.10)], [WOOD_DARK, WOOD_DARK, WOOD, WOOD_LIGHT, "#dca462"], n))
        box((0.80, 0.05, 0.13), (0, 0.12, 0), WOOD, h=lid, bevel=0.015)
        rope([(-0.09, 0.14, 0), (-0.06, 0.24, 0), (0.06, 0.24, 0), (0.09, 0.14, 0)], 0.028, "#e6d3aa", 5, lid)
        m.moving("Lid%d" % (k + 1), lid, (x, 1.18, z))
        lids.append([x, 1.18, z])
        m.solid(x - 0.5, x + 0.5, z - 0.5, z + 0.45)
        m.stop("barrel%d" % (k + 1), x + 0.62, z + 1.05, math.atan2(-0.62, -1.05), [x, 1.7, z])
    # ropes on the wall
    for x, y, r in ((-1.95, 3.05, 0.34), (1.35 + 0.65, 3.0, 0.30)):
        for k in range(4):
            q = r + 0.035 * k
            rope([(x + q * math.cos(TAU * i / 14), y - 0.12 * k + q * 1.25 * math.sin(TAU * i / 14), far(y) + 0.10 + 0.03 * k) for i in range(14)], 0.04, mix("#e6d3aa", "#c9a870", 0.25 * k), 5, h, True)
    rope(sag((-1.35, 3.75, far(3.7) + 0.4), (1.35, 3.75, far(3.7) + 0.4), 0.42, 12), 0.045, "#d8bd8c", 5, h)
    # the ladder to the deck, a frame of the hatch over it
    lx, lz = 2.95, -1.75
    top = (lx, TALL + 0.7, lz - 0.55)
    foot = (lx, 0.0, lz + 0.55)
    for s in (-1, 1):
        post((lx + s * 0.38, foot[1], foot[2]), (lx + s * 0.38, top[1], top[2]), 0.075, WOOD_LIGHT, 7, h=h, foot=True)
    for k in range(10):
        t = (k + 0.7) / 10.2
        y, z = foot[1] + (top[1] - foot[1]) * t, foot[2] + (top[2] - foot[2]) * t
        post((lx - 0.40, y, z), (lx + 0.40, y, z), 0.055, "#e0aa6a", 6, h=h)
    for size, at in (((2.0, 0.34, 0.26), (lx - 0.05, TALL + 0.10, -0.75)), ((0.26, 0.34, 1.9), (lx - 0.95, TALL + 0.10, -1.6)), ((0.26, 0.34, 1.9), (lx + 0.92, TALL + 0.10, -1.6))):
        box(size, at, BEAM_LIGHT, h=h, bevel=0.04, top="#dda062")
    light = Heap()  # daylight from above
    put(light, [(lx - 0.8, TALL + 0.26, -2.5), (lx + 0.78, TALL + 0.26, -2.5), (lx + 0.78, TALL + 0.26, -0.9), (lx - 0.8, TALL + 0.26, -0.9)], [(0, 1, 2, 3)], [lin("#dff6ff")] * 4, normals=[(0, -1, 0)] * 4, kind="glow", shade=0)
    m.glow.set(light)
    m.solid(lx - 0.5, HALF, BACK, foot[2] + 0.15)
    m.stop("up", lx, foot[2] + 0.75, math.pi, [lx, 2.2, lz])
    # gold: the more treasures, the higher the heap
    gx, gz = -1.75, 0.55
    rnd = random.Random(11)
    sizes = [(0.78, 0.32), (0.96, 0.44), (1.12, 0.56), (1.28, 0.70), (1.42, 0.84)]
    for k, (r, tall) in enumerate(sizes):
        g = Heap()
        g.set(lump((r, r * 0.74, tall), GOLD, GOLD_DARK, 3 + k, 16, 6, 0.06, low=0))
        for i in range(22 + 14 * k):
            a, q = rnd.uniform(0, TAU), rnd.random() ** 0.55 * 1.12
            x, z = r * q * math.cos(a), r * 0.74 * q * math.sin(a)
            y = tall * math.sqrt(max(0, 1 - q * q)) if q < 1 else 0.0
            coin(g, (x, y, z), rnd.uniform(0, 6), rnd.uniform(-0.45, 0.45) if q < 1 else 0.0, 0.17)
        for i in range(3 + 2 * k):
            a, q = rnd.uniform(0, TAU), rnd.uniform(0.2, 0.9)
            c = ("#ff5f8a", "#7ae0ff", "#b48aff", "#7af0a0")[i % 4]
            g.set(lathe([(0.0, -0.10), (0.11, 0.0), (0.07, 0.06), (0.0, 0.065)], [c, c, "#ffffff", "#ffffff"], 6), (r * q * math.cos(a), tall * math.sqrt(1 - q * q) + 0.06, r * 0.74 * q * math.sin(a)), tilt=rnd.uniform(-0.6, 0.6))
        m.moving("Pile%d" % k, g, (gx, 0, gz))
    m.solid(gx - 1.15, gx + 1.15, gz - 0.75, gz + 0.75, False)
    m.stop("gold", gx + 1.55, gz + 0.75, -1.9, [gx, 1.3, gz])
    m.solid(-3.8, -2.7, -0.3, 0.6)
    m.solid(2.7, HALF, 0.95, 1.8)
    m.partition(-1)
    m.stand = [[0.4, 0.4, 0.2], [1.9, 1.3, -0.6], [-0.2, 1.7, -0.2], [1.6, 1.5, 0.3]]
    m.save(info)
    info["hold"].update({"lids": lids, "pile": [gx, gz], "heights": [q[1] for q in sizes], "chests": [[-3.2, 0.15, 0.9], [3.2, 1.35, -0.6]]})


def end(info):
    """The last wall of a row (at the left; the game turns it round for the right side): a rib and boards from the back to the front."""
    reset()
    h = Heap()
    rnd = random.Random(6)
    n = 9
    bulge = lambda y: -HALF - 0.05 - 0.26 * math.sin(math.pi * y / TALL * 0.92)  # noqa: E731
    for k in range(n):
        y0, y1 = TALL * k / n + 0.012, TALL * (k + 1) / n - 0.012
        zs = np.linspace(BACK - 0.05, FRONT, 5)
        c = mix(WALL if k > 2 else WALL_LOW, WOOD, rnd.uniform(0, 0.4))
        v = [(bulge(y), y, z) for y in (y0, y1) for z in zs]
        col = [mix(c, SEAM, 0.5 * math.exp(-(z - BACK) / 0.5)) for _ in (0, 1) for z in zs]
        put(h, v, [(i, i + 1, 6 + i, 5 + i) for i in range(4)], A(col), normals=[(1, 0, 0)] * 10, shade=0)
    put(h, [(bulge(y) - 0.02, y, z) for y in np.linspace(0, TALL, 7) for z in (BACK - 0.1, FRONT)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(6)], [lin(SEAM)] * 14, normals=[(1, 0, 0)] * 14, shade=0)
    v = [(x, y, far(y) - 0.01) for y in np.linspace(-0.2, TALL + 0.1, 9) for x in (-HALF - 0.5, -HALF + 0.1)]  # the corner behind
    put(h, v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(8)], [mix(BEAM, SEAM, 0.5)] * len(v), normals=[(0, 0, 1)] * len(v), shade=0)
    for z in (BACK + 0.1, FRONT - 0.05):  # ribs
        p = [(bulge(y) + 0.10, y, z) for y in np.linspace(-0.3, TALL + 0.1, 10)]
        rope(p, 0.24, BEAM_LIGHT, 4, h)
    box((0.62, 0.36, FRONT - BACK + 0.55), (-HALF - 0.05, TALL + 0.12, 0.0), BEAM_LIGHT, h=h, bevel=0.06, top="#dda062")
    box((0.14, 0.13, FRONT - BACK), (bulge(1.16) + 0.05, 1.16, 0), WOOD_LIGHT, h=h, bevel=0.03)
    box((0.45, 0.85, FRONT - BACK + 0.5), (-HALF - 0.15, -0.42, 0.06), BEAM, h=h, bevel=0.06)
    box((0.42, 0.42, 0.34), (-HALF - 0.15, -0.20, FRONT + 0.15), BEAM_LIGHT, h=h, bevel=0.07)
    out("End", one_kind(h, SKIN))
    export("sea/room_end")


def hatch(info):
    """An open hatch on the deck, 1.1 m: a frame, the dark inside with a ladder and warm light, the lid leaning back. Front = +z."""
    reset()
    h = Heap()
    w = 1.05
    for s in (-1, 1):
        box((0.14, 0.20, w + 0.14), (s * w / 2, 0.10, 0), "#c98547", h=h, bevel=0.03)
        box((w + 0.14, 0.20, 0.14), (0, 0.10, s * w / 2), "#c98547", h=h, bevel=0.03)
    put(h, [(-w / 2, 0.035, -w / 2), (w / 2, 0.035, -w / 2), (w / 2, 0.035, w / 2), (-w / 2, 0.035, w / 2)], [(0, 3, 2, 1)], [lin("#2a170d"), lin("#2a170d"), lin("#7a4218"), lin("#7a4218")], normals=[(0, 1, 0)] * 4, shade=0)
    g = Heap()
    put(g, [(-0.30, 0.04, 0.12), (0.30, 0.04, 0.12), (0.36, 0.04, 0.44), (-0.36, 0.04, 0.44)], [(0, 3, 2, 1)], [lin("#c8701f"), lin("#c8701f"), lin("#ffcf62"), lin("#ffcf62")], normals=[(0, 1, 0)] * 4, kind="glow", shade=0)
    for s in (-1, 1):
        post((s * 0.26, 0.05, 0.1), (s * 0.26, 0.62, -0.42), 0.05, "#e0aa6a", 6, h=h, foot=True)
    for k in range(3):
        t = 0.2 + 0.33 * k
        post((-0.27, 0.05 + 0.57 * t, 0.1 - 0.52 * t), (0.27, 0.05 + 0.57 * t, 0.1 - 0.52 * t), 0.04, "#e0aa6a", 6, h=h)
    tilt = -0.30
    for k in range(4):
        box((w / 4 - 0.02, w, 0.08), (-w * 0.375 + w / 4 * k, 0.17 + w / 2 * math.cos(tilt), -w / 2 - 0.10 + w / 2 * math.sin(tilt)), mix("#b8743c", "#d99a5a", 0.4 * (k % 2)), tilt=tilt, h=h)
    for y in (0.3, 0.82):
        box((w - 0.08, 0.10, 0.05), (0, 0.17 + y * math.cos(tilt) + 0.0, -w / 2 - 0.04 + y * math.sin(tilt)), "#8a5530", tilt=tilt, h=h)
    out("Hatch", one_kind(h, SKIN))
    out("Glow", one_kind(g, "glow_both"))
    export("sea/hatch")


ALL = {"cabin": cabin, "galley": galley, "crew": crew, "hold": hold, "end": end, "hatch": hatch}

if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    book = json.load(open(FILE)) if os.path.exists(FILE) else {}
    for one in names or ALL:
        reset()
        ALL[one](book)
    with open(FILE, "w") as f:
        json.dump(book, f, indent=1, sort_keys=True)
