"""What the three worlds of the merry ghost castle share (kart_pumpkins.py, kart_hall.py, kart_towers.py; docs/references/kart_tracks_castle.jpg): pumpkins with faces of light, ghosts who wave,
lanterns, hedges, towers and walls with warm windows, books, candles, gears, the road of smooth stones, the violet night with a smiling moon, and what pops up on the last lap.
Heaps as in kart_soft.py: Z up, front -Y, foot at 0."""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kart_road as kit  # noqa: E402
import kart_sweets as sweet  # noqa: E402
import kart_valley as valley  # noqa: E402
from kart_movers import boxy  # noqa: E402
from kart_soft import A, TAU, Heap, ball, lathe, lin, lump, mix, node, rope, smooth  # noqa: E402

STONE, SHADE, PALE = "#a79bb4", "#6a5f86", "#c9bdd0"
ORANGE, DARK_ORANGE, GREEN, LEAF = "#f58a2a", "#c4561a", "#4c8a4a", "#7cba5a"
WOOD, DARK = "#9a6640", "#5f3d2a"
WARM, FIRE, GHOST, CYAN = "#ffc65a", "#ffe9a0", "#f4fbff", "#8fe8ff"
RED, GOLD, ROOF = "#c8344a", "#f2b63c", "#6a4fa8"
SEA = sweet.SEA


# --- pumpkins ---

def pumpkin(r, low=False, colour=ORANGE, dark=DARK_ORANGE, flat=0.80):
    """Ribs from top to bottom and a crooked stem."""
    n, rows = (8, 4) if low else (24, 7)
    p = [(r * math.sin(a), r * flat * (0.94 - math.cos(a))) for a in np.linspace(0.45, math.pi - 0.08, rows)]

    def rib(a, k):
        return 1.0 if low else 1 - 0.10 * abs(math.cos(4 * a)) ** 6
    h = lathe(p, lambda a, k: mix(mix(colour, "#ffb04a", 0.35 * k / rows), dark, 0.0 if low else 0.7 * abs(math.cos(4 * a)) ** 6), n, rib)
    top = p[-1][1]
    h.pieces(rope([(0, 0, top - 0.1 * r), (0.03 * r, 0, top + 0.16 * r), (0.17 * r, 0, top + 0.36 * r)], [0.15 * r, 0.10 * r, 0.09 * r], "#5f8a3a", 2 if low else 4, 4 if low else 6, (0, 1, 0)))
    return h


FACES = ("happy", "round", "sharp")


def face(r, which=0, flat=0.80, light=WARM):
    """The face of light that sits on such a pumpkin; it looks to the front."""
    h = Heap()
    mid = 0.94 * r * flat

    def on(x, z):
        q = max(0.02, 1 - x * x - z * z)
        return x * r, -math.sqrt(q) * r * 1.03, mid + z * r * flat

    def poly(points, colour=light):
        m = A(points, float).mean(0)
        v = [on(*m)] + [on(*p) for p in points]
        k = len(points)
        h.faces(v, [(0, 1 + i, 1 + (i + 1) % k) for i in range(k)] + [(0, 1 + (i + 1) % k, 1 + i) for i in range(k)], [FIRE] + [colour] * k, "glow")
    for s in (-1, 1):
        if which % 3 == 0:  # laughing eyes: bows
            poly([(s * (0.33 + 0.17 * math.cos(a)), 0.16 + 0.27 * math.sin(a)) for a in np.linspace(0, math.pi, 7)])
        elif which % 3 == 1:
            poly([(s * 0.33 + 0.14 * math.cos(a), 0.26 + 0.18 * math.sin(a)) for a in np.linspace(0, TAU, 9)[:-1]])
        else:
            poly([(s * 0.14, 0.14), (s * 0.52, 0.18), (s * 0.40, 0.48)])
    poly([(-0.08, 0.02), (0.08, 0.02), (0.0, 0.16)])
    m = 10  # the mouth, with teeth
    v = []
    for i in range(m + 1):
        x = -0.60 + 1.2 * i / m
        up, down = -0.17 + 0.20 * (x / 0.6) ** 2, -0.17 + 0.20 * (x / 0.6) ** 2 - 0.36 * math.sqrt(max(0.0, 1 - (x / 0.62) ** 2))
        if i in (3, 4) or i in (7, 8):
            up -= 0.10
        if i in (5, 6):
            down += 0.10
        v += [on(x, up), on(x, down)]
    f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(m)]
    h.faces(v, f + [q[::-1] for q in f], [light, FIRE] * (m + 1), "glow")
    return h


def jack(r, which=0, low=False):
    return pumpkin(r, True) if low else pumpkin(r).set(face(r, which))


def vine(points, r=0.16, seed=1, low=False):
    """A green tendril with leaves over some places (x, y, z in Blender axes)."""
    rnd = random.Random(seed)
    h = Heap().pieces(rope(points, [r] * (len(points) - 1) + [0.3 * r], GREEN, 3 * len(points), 4 if low else 5, (0.2, 1, 0.1)))
    for x, y, z in points[1:]:
        a, q = rnd.uniform(0, TAU), 5.5 * r
        c, s = math.cos(a) * q, math.sin(a) * q
        h.faces([(x, y, z), (x + c * 0.6 - s * 0.6, y + s * 0.6 + c * 0.6, z + 0.5 * q), (x + 1.3 * c, y + 1.3 * s, z + 0.2 * q), (x + c * 0.6 + s * 0.6, y + s * 0.6 - c * 0.6, z + 0.5 * q)], [(0, 1, 2), (0, 2, 3)], [GREEN, LEAF, LEAF, LEAF], "paint_both")
    return h


# --- ghosts ---

def ghost(r=1.0, seed=0, low=False, tint=GHOST):
    """A round ghost 2.6 r tall who laughs and waves; it shines softly. Its hem hangs at 0."""
    n = 8 if low else 18
    p = [(1.02, 0.0), (0.92, 0.45), (0.86, 1.0), (0.84, 1.6), (0.70, 2.12), (0.40, 2.47), (0.0, 2.6)]
    edge = mix(tint, "#7fb4ea", 0.55)

    def hem(a, k):
        return 1 + (0.10 * math.sin(5 * a + seed) if k == 0 else 0.0)
    h = lathe([(q * r, z * r) for q, z in p], lambda a, k: mix(edge, tint, min(1.0, 0.18 + 0.2 * k) * (0.86 + 0.14 * math.cos(a + 1.9))), n, hem, "glow_both")
    for s in (-1, 1):
        up = 0.75 if s * (1 if seed % 2 else -1) > 0 else 0.10
        h.pieces(rope([(s * 0.70 * r, -0.10 * r, 1.25 * r), (s * 1.10 * r, -0.2 * r, (1.25 + 0.35 * up) * r), (s * 1.32 * r, -0.25 * r, (1.25 + up) * r)], [0.27 * r, 0.24 * r, 0.17 * r], mix(tint, edge, 0.25), 3 if low else 6, 5 if low else 8, (0, 1, 0)), kind="glow")
        h.pieces(ball((s * 0.27 * r, -0.80 * r, 1.76 * r), (0.11 * r, 0.06 * r, 0.17 * r), "#26304a", None, 6 if low else 9, 4 if low else 6), kind="glow")
        if not low:
            h.pieces(ball((s * 0.23 * r, -0.86 * r, 1.83 * r), (0.035 * r, 0.02 * r, 0.05 * r), "#ffffff", None, 5, 3), ball((s * 0.48 * r, -0.74 * r, 1.53 * r), (0.12 * r, 0.05 * r, 0.07 * r), "#ffb0bc", None, 7, 4), kind="glow")
    m = [(-0.17, 1.52)] + [(0.17 * math.cos(a), 1.52 - 0.20 * math.sin(a)) for a in np.linspace(math.pi, 0, 7)[1:]]
    h.faces([(x * r, -0.885 * r, z * r) for x, z in m], [tuple(range(len(m)))], ["#3a3f5c"] * len(m), "glow_both")
    return h


def ghosts(world, name, places):
    """Ghosts who float: places = [(x, y, z, turn, size)]; one node, one draw call."""
    x, y, z = places[0][:3]
    h = Heap()
    for k, (a, b, c, turn, size) in enumerate(places):
        h.set(ghost(size, k + len(name), tint=(GHOST, "#e4fbff", "#fff2fb")[k % 3]), (a - x, b - y, c - z), turn)
    node("Bob" + name, h, (x, y, z))


def beside(world, level, s, side, out, up=0.8, size=1.6):
    """A place for a ghost who looks at the road."""
    x, z = world.track.beside(s, side, out)
    return x, max(level(x, z), world.track.at(s)[1]) + up, z, world.track.yaw(s, side), size


def flight(name, points, count=3, size=1.5, speed=7.0):
    """Ghosts who fly round after each other. Returns the path for the json."""
    for k in range(count):
        node("Drive%s%d" % (name, k), Heap().set(ghost(size, k, tint=(GHOST, "#dffaff", "#ffeefa")[k % 3]), (0, -1.3 * size, 0), tilt=-0.35))
    return {name: {"points": points, "speed": speed, "gap": 7.0}}


# --- small things ---

def lantern(tall=4.2, low=False):
    """An iron lamp on a post."""
    h = Heap().pieces(rope([(0, 0, -0.3), (0, 0, tall)], [0.16, 0.11], "#3d3654", 2, 4 if low else 6, (0, 1, 0)))
    h.set(lathe([(0.30, tall), (0.46, tall + 0.8)], [WARM, FIRE], 5, kind="glow_both"))
    return h.set(lathe([(0.62, tall + 0.75), (0.3, tall + 1.15), (0, tall + 1.45)], ["#4a4068", "#5a4f80", "#6a5f94"], 5)).set(lathe([(0.1, tall - 0.16), (0.42, tall + 0.03), (0.0, tall + 0.04)], ["#4a4068"] * 3, 5))


def flame(at, r=0.16, colour=WARM):
    x, y, z = at
    return Heap().set(lathe([(0.0, 0.0), (r, 0.9 * r), (0.62 * r, 2.0 * r), (0, 3.6 * r)], [colour, colour, FIRE, "#ffffff"], 5, kind="glow"), (x, z, -y))


def candle(r=0.3, tall=1.6, colour="#fff4dc", low=False):
    n = 5 if low else 9
    return lathe([(r, -0.1), (0.96 * r, 0.86 * tall), (1.08 * r, tall), (0.7 * r, tall), (0, 0.94 * tall)], [mix(colour, "#d8a878", 0.4), colour, "#ffffff", FIRE, FIRE], n).set(flame((0, 0, tall), 0.5 * r + 0.05))


def candelabra(size=1.0, low=False):
    """Three candles on a golden foot."""
    n = 6 if low else 12
    h = lathe([(0.9, 0), (0.75, 0.18), (0.16, 0.4), (0.13, 1.6), (0.26, 1.75), (0, 1.8)], [mix(GOLD, DARK, 0.4), GOLD, GOLD, GOLD, "#ffe08a", GOLD], n)
    for s in (-1, 1):
        h.pieces(rope([(0, 0, 1.0), (s * 0.7, 0, 0.95), (s * 0.95, 0, 1.6)], [0.09, 0.09, 0.08], GOLD, 4 if low else 7, 5, (0, 1, 0)))
    for x, z in ((-0.95, 1.55), (0, 1.75), (0.95, 1.55)):
        h.set(candle(0.18, 1.1, low=low), (x, z, 0))
    return Heap().set(h, size=size)


BOOKS = ("#d84a5a", "#3f8fd0", "#4aa86a", "#f0a83c", "#8a5fd0", "#e87aa8", "#3fb0b0")


def book(size=1.0, colour=None, open_=False, seed=0):
    """A thick book that lies flat, or one that flies with open pages."""
    colour = colour or BOOKS[seed % 7]
    if not open_:
        return Heap().set(boxy((1.3, 1.8, 0.10), (0, 0, 0.05), colour, 0)).set(boxy((1.2, 1.7, 0.30), (0.04, 0, 0.25), "#fff4dc", 0)).set(boxy((1.3, 1.8, 0.10), (0, 0, 0.45), colour, 0)).set(boxy((0.1, 1.8, 0.5), (-0.62, 0, 0.25), mix(colour, "#201040", 0.25), 0)) if size == 1.0 else Heap().set(book(1.0, colour), size=size)
    h = Heap()
    for s in (-1, 1):
        rows = [(0.0, 0.0), (0.35, 0.20), (0.8, 0.22), (1.25, 0.42)]
        for up, tone, more in ((0.0, colour, 0.12), (0.12, "#fff8e6", 0.0)):
            v = [(s * (x + (more if k == 3 else 0)), y, z + up) for k, (x, z) in enumerate(rows) for y in (-0.85 - more, 0.85 + more)]
            h.faces(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(3)], [mix(tone, "#c8b48c" if up else "#201040", 0.22 * (k // 2 == 0)) for k in range(8)], "paint_both")
    return Heap().set(h, size=size)


def shelf(long=4.6, tall=5.6, seed=1, low=False):
    """A bookcase; its books look to the front."""
    rnd = random.Random(seed)
    h = Heap().set(boxy((long + 0.4, 0.4, tall + 0.3), (0, 0.95, tall / 2), STONE, 0)).set(boxy((long, 0.9, tall), (0, 0.30, tall / 2 - 0.1), mix(DARK, "#3a2440", 0.35), 0)).set(boxy((long + 0.4, 1.6, 0.4), (0, 0.05, tall), WOOD, 0))
    if low:
        for k in range(3):
            z = 0.35 + (tall - 0.6) * k / 3
            h.faces([(-long / 2 + 0.2, -0.32, z), (long / 2 - 0.2, -0.32, z), (long / 2 - 0.2, -0.32, z + 1.2), (-long / 2 + 0.2, -0.32, z + 1.2)], [(0, 1, 2, 3)], [BOOKS[(k + seed) % 7], BOOKS[(k + seed + 2) % 7], BOOKS[(k + 3) % 7], BOOKS[(k + 5) % 7]], "paint_both")
        return h
    h.set(window(0.30 * tall, 0.52 * tall, (0, 0, 0)), (0, 0.26 * tall, -1.22), math.pi)
    for s in (-1, 1):
        h.set(boxy((0.3, 1.5, tall), (s * (long / 2), 0.05, tall / 2 - 0.1), WOOD, 0))
    room = (tall - 0.4) / 3
    for k in range(3):
        z = 0.12 + room * k
        h.set(boxy((long, 1.3, 0.22), (0, 0.0, z), WOOD, 0))
        x = -long / 2 + 0.25
        while x < long / 2 - 0.45:
            w, up = rnd.uniform(0.26, 0.48), rnd.uniform(0.62, 0.86) * room
            if rnd.random() < 0.9:
                c = rnd.choice(BOOKS)
                h.faces([(x, -0.46, z + 0.1), (x + w - 0.04, -0.46, z + 0.1), (x + w - 0.04, -0.46, z + up), (x, -0.46, z + up), (x, 0.2, z + up), (x + w - 0.04, 0.2, z + up)], [(0, 1, 2, 3), (3, 2, 5, 4)], [mix(c, "#201040", 0.25), mix(c, "#201040", 0.25), c, c, "#fff0d0", "#fff0d0"], "paint_both")
            x += w
    return h


def gear(r, thick=0.6, teeth=10, colour=GOLD, low=False, spokes=5):
    """A wheel with teeth that lies flat round 0; its axle is Z."""
    dark, light = mix(colour, "#7a4a1a", 0.55), mix(colour, "#fff2b0", 0.45)
    n = teeth * (2 if low else 4)
    v, c, f = [], [], []

    def at(i, q):
        if low:
            return q * (1.0 if i % 2 else 0.84)
        return q * (1.0 if i % 4 in (1, 2) else 0.83)
    inner = 0.62 * r
    for z, tone in ((thick / 2, light), (-thick / 2, dark)):
        for i in range(n):
            a = TAU * i / n
            v += [(inner * math.cos(a), inner * math.sin(a), z), (at(i, r) * math.cos(a), at(i, r) * math.sin(a), z)]
            c += [mix(tone, colour, 0.5), lin(tone)]
    o = 2 * n
    for i in range(n):
        j = (i + 1) % n
        f += [(2 * i, 2 * i + 1, 2 * j + 1, 2 * j), (o + 2 * i, o + 2 * j, o + 2 * j + 1, o + 2 * i + 1), (2 * i + 1, o + 2 * i + 1, o + 2 * j + 1, 2 * j + 1), (2 * i, 2 * j, o + 2 * j, o + 2 * i)]
    h = Heap().faces(v, f, A(c), "paint_both", shade=0.35, flat=True)
    for k in range(3 if low else spokes):
        a = TAU * k / (3 if low else spokes)
        h.set(boxy((0.66 * r, 0.16 * r, 0.6 * thick), (0.33 * r, 0, 0), colour, 0), turn=a)
    return h.set(lathe([(0.0, -0.7 * thick), (0.2 * r, -0.7 * thick), (0.2 * r, 0.7 * thick), (0, 0.8 * thick)], [dark, colour, light, light], 6 if low else 10))


def dial(r, low=False):
    """The white face of a clock, upright, it looks to the front; twelve strokes instead of numbers."""
    n = 10 if low else 24
    h = Heap()
    for q, y, tone in ((1.12, 0.0, GOLD), (0.98, -0.05 * r, "#fff6dc")):
        v = [(0, y, 0)] + [(q * r * math.cos(TAU * i / n), y, q * r * math.sin(TAU * i / n)) for i in range(n)]
        h.faces(v, [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)] + [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], [tone] * (n + 1), "glow")
    if not low:
        for k in range(12):
            a = TAU * k / 12
            e, w = A((math.cos(a), 0, math.sin(a))), A((-math.sin(a), 0, math.cos(a))) * 0.035 * r * (1.6 if k % 3 == 0 else 1)
            p = [e * 0.74 * r - w, e * 0.90 * r - w, e * 0.90 * r + w, e * 0.74 * r + w]
            h.faces([q + A((0, -0.08 * r, 0)) for q in p], [(0, 1, 2, 3)], ["#4a3a6a"] * 4, "glow_both")
    for a, long, w in ((1.15, 0.5, 0.05), (2.35, 0.72, 0.035)):
        e, d = A((math.cos(a), 0, math.sin(a))), A((-math.sin(a), 0, math.cos(a))) * w * r
        h.faces([q + A((0, -0.10 * r, 0)) for q in (-d, e * long * r - 0.4 * d, e * long * r + 0.4 * d, d)], [(0, 1, 2, 3)], ["#4a3a6a"] * 4, "glow_both")
    return h


def bush(r, seed=1, low=False, colour="#5a9a56", dark="#2f5a52"):
    return lump((r, r * 0.92, r * 0.9), colour, dark, seed, 6 if low else 9, 3 if low else 5, 0.16, low=-0.2)


def flower(r, colour):
    """Five petals on a stalk."""
    h = Heap().pieces(rope([(0, 0, -0.1), (0, 0, 1.3 * r)], [0.07 * r, 0.06 * r], GREEN, 2, 3, (0, 1, 0)))
    v = [(0, 0, 1.36 * r)] + [((0.62 if i % 2 else 0.30) * r * math.cos(TAU * i / 10), (0.62 if i % 2 else 0.30) * r * math.sin(TAU * i / 10), (1.42 if i % 2 else 1.32) * r) for i in range(10)]
    return h.faces(v, [(0, 1 + i, 1 + (i + 1) % 10) for i in range(10)], ["#fff0a0"] + [colour] * 10, "paint_both")


def cauldron(r=2.4, low=False):
    """The black pot with green soup that bubbles, on a fire of logs."""
    n = 9 if low else 20
    h = lathe([(0.5 * r, 0.45 * r), (0.95 * r, 0.85 * r), (1.08 * r, 1.4 * r), (0.86 * r, 1.95 * r), (1.0 * r, 2.05 * r), (0.98 * r, 2.15 * r), (0.84 * r, 2.12 * r)], ["#2f2a44", "#443d60", "#5a5278", "#4a4268", "#6f668e", "#8a80a8", "#443d60"], n)
    h.set(lathe([(0.86 * r, 2.02 * r), (0.5 * r, 2.06 * r), (0, 2.08 * r)], ["#5fd04a", "#a4f06a", "#d4ff9a"], n, kind="glow"))
    if low:
        return h
    for x, y, q in ((0.3, 0.2, 0.17), (-0.35, 0.1, 0.13), (0.0, -0.45, 0.20), (0.45, -0.3, 0.10), (-0.1, 0.5, 0.12)):
        h.pieces(ball((x * r, y * r, 2.12 * r), (q * r,) * 3, "#d8ff8a", None, 8, 5), kind="glow")
    for k in range(5):
        a = TAU * k / 5
        h.pieces(rope([(1.0 * r * math.cos(a), 1.0 * r * math.sin(a), 0.1), (0.1 * r * math.cos(a), 0.1 * r * math.sin(a), 0.35 * r)], [0.16 * r, 0.13 * r], DARK, 2, 6, (0.1, 0.1, 1)))
        h.set(flame((0.55 * r * math.cos(a + 0.6), 0.55 * r * math.sin(a + 0.6), 0.1), 0.22 * r, "#ff9a3a"))
    return h


def smoke(r, colour="#bff0a8", seed=1):
    """Round clouds that climb up: hang them on a Sway node."""
    h = Heap()
    for k in range(4):
        h.pieces(ball((0.5 * r * math.sin(k * 1.9 + seed), 0.2 * r * math.cos(k), 1.25 * k * r), (r * (0.62 + 0.12 * k),) * 3, mix(colour, "#ffffff", 0.2 * k), None, 9, 6), kind="glow")
    return h


# --- buildings ---

def window(w, tall, at, turn=0.0, light=WARM):
    """A pointed window full of light, flat, it looks to the front; at in Godot axes."""
    p = [(-w / 2, 0), (w / 2, 0), (w / 2, 0.62 * tall), (0.27 * w, 0.88 * tall), (0, tall), (-0.27 * w, 0.88 * tall), (-w / 2, 0.62 * tall)]
    h = Heap()
    for q, y, tone in ((1.35, 0.0, PALE), (1.0, -0.06, light)):
        pts = [(x * q, y, (z - tall / 2) * (1 + (q - 1) * w / tall) + tall / 2) for x, z in p]
        h.faces(pts, [(0, 1, 2, 3, 4, 5, 6)], [tone if q > 1 else (FIRE if z > 0 else tone) for x, z in p], "glow_both" if q == 1 else "paint_both")
    h.faces([(-0.05 * w, -0.1, 0), (0.05 * w, -0.1, 0), (0.05 * w, -0.1, tall * 0.98), (-0.05 * w, -0.1, tall * 0.98), (-w / 2, -0.1, 0.42 * tall), (w / 2, -0.1, 0.42 * tall), (w / 2, -0.1, 0.50 * tall), (-w / 2, -0.1, 0.50 * tall)], [(0, 1, 2, 3), (4, 5, 6, 7)], ["#8a5a4a"] * 8, "glow_both")
    return Heap().set(h, at, turn)


def tower(r, tall, top="crown", low=False, windows=2, seed=0, flag=True, roof=ROOF, tone=STONE):
    """Round, of big stones, with a crown or a pointed roof."""
    n = 8 if low else 16
    dark = mix(tone, SHADE, 0.6)

    def brick(a, k):
        i = round(a / TAU * n)
        return mix(mix(dark, tone, 0.35 + 0.16 * min(k, 4)), PALE, 0.30 * ((i * 7 + k * 5 + seed) % 4 == 0))
    rows = [(1.12 * r, -1.0), (1.02 * r, 0.10 * tall), (0.98 * r, 0.35 * tall), (0.96 * r, 0.6 * tall), (0.95 * r, 0.86 * tall), (1.20 * r, 0.93 * tall), (1.20 * r, tall), (0, tall)]
    if low:
        rows = [rows[0], rows[4], rows[5], rows[6], rows[7]]
    h = lathe(rows, brick, n)
    if top == "crown" and not low:
        m = max(7, round(r * 3.2))
        for k in range(m):
            a = TAU * k / m
            h.set(boxy((TAU * 1.1 * r / m * 0.56, 0.24 * r + 0.2, 0.34 * r + 0.4), (0, 0, 0.17 * r + 0.1), PALE, 0), (1.06 * r * math.cos(a), tall, -1.06 * r * math.sin(a)), a + math.pi / 2)
    if top == "roof":
        up = 2.3 * r
        h.set(lathe([(1.42 * r, tall - 0.25), (0.92 * r, tall + 0.32 * up), (0.42 * r, tall + 0.70 * up), (0, tall + up)], [mix(roof, "#241a50", 0.35), roof, mix(roof, "#ffffff", 0.12), mix(roof, "#ffffff", 0.3)], n))
        h.pieces(ball((0, 0, tall + up), (0.12 * r + 0.1,) * 3, GOLD, None, 6, 4))
        if flag and not low:
            z = tall + up
            h.pieces(rope([(0, 0, z), (0, 0, z + 0.8 * r + 1)], [0.07, 0.07], DARK, 2, 4, (0, 1, 0)))
            h.faces([(0, 0, z + 0.8 * r + 1), (0, 0, z + 0.8 * r - 0.3), (1.0 * r, 0.3, z + 0.8 * r + 0.25)], [(0, 1, 2)], [RED, RED, "#ff7a6a"], "paint_both")
    if low:
        return h
    for k in range(windows * 3):
        a = TAU * k / (windows * 3) + 0.4 * (k % 2)
        up = tall * (0.34 + 0.27 * (k % windows))
        h.set(window(0.52 * r, 0.95 * r, (0, 0, 0)), (1.03 * r * math.sin(a), up, 1.03 * r * math.cos(a)), a)
    return h


def wall(long, tall, low=False, windows=0, thick=1.4, crown=True, tone=STONE, light=WARM, foot=1.0):
    """A piece of a wall, x along it, windows to the front."""
    h = Heap().set(boxy((long, thick, tall + foot), (0, 0, (tall - foot) / 2), mix(tone, SHADE, 0.12), 0)).set(boxy((long, thick + 0.5, 0.5), (0, 0, tall), PALE, 0))
    if low:
        return h
    if crown:
        n = max(2, round(long / 2.0))
        for k in range(n):
            h.set(boxy((1.05, thick + 0.1, 1.0), ((k - (n - 1) / 2) * long / n, 0, tall + 0.7), PALE, 0))
    rnd = random.Random(round(long * 7 + tall))
    for k in range(round(long * tall / 14)):  # single stones that are lighter or darker
        x, z = rnd.uniform(-long / 2 + 0.8, long / 2 - 0.8), rnd.uniform(0.6, tall - 0.8)
        h.set(boxy((1.2, thick + 0.12, 0.6), (x, 0, z), mix(tone, PALE if k % 2 else SHADE, 0.30), 0))
    for k in range(windows):
        x = (k - (windows - 1) / 2) * long / windows
        for turn in (0, math.pi):
            h.set(window(0.24 * tall, 0.46 * tall, (0, 0, 0), light=light), (x, 0.30 * tall, (0.5 * thick + 0.1) * (1 if turn == 0 else -1)), turn)
    return h


def gate(world, s, lane=None, wide=7.6, high=8.4, towers=True, deep=1.6, tone=STONE, level=None):
    """A wall with an arch over a road; two towers beside it."""
    import kart_ways as base
    lane = lane or world.track
    on, h, low, out = Of(world, lane), Heap(), Heap(), []
    n = 12
    for heap, m in ((h, n), (low, 5)):
        for i in range(m):
            a0, a1 = math.pi * i / m, math.pi * (i + 1) / m
            base.arch(on, heap, s - deep, s + deep, wide - 0.4, wide + 1.1, a0, a1, PALE if i % 2 else mix(tone, SHADE, 0.2), 0.0, high / wide * 0.92)
        for i in range(m):  # what stands on the arch
            x0, x1 = (-wide - 1.0 + (2 * wide + 2.0) * q / m for q in (i, i + 1))
            top = [high * 0.92 * math.sqrt(max(0.0, 1 - (x / (wide + 0.6)) ** 2)) - 0.2 if abs(x) < wide + 0.6 else -0.6 for x in (x0, x1)]
            base.box(heap, [on.p(q, x, y) for q in (s - deep * 0.7, s + deep * 0.7) for x, y in ((x0, top[0]), (x1, top[1]), (x1, high + 3.2), (x0, high + 3.2))], tone)
    for i in range(9):
        u = -wide + 0.2 + (2 * wide - 0.4) * i / 8
        base.beam(on, h, s - deep * 0.8, s + deep * 0.8, u - 0.55, u + 0.55, high + 3.2, high + 4.2, PALE)
    for side in (-1, 1):
        for way in (-1, 1):
            x, y, z = lane.at(s + way * deep * 0.72, side * 3.6, high + 0.9)
            h.set(window(1.0, 1.9, (0, 0, 0)), (x, y, z), lane.yaw(s) + (0 if way > 0 else math.pi))
    x, y, z = lane.at(s - deep * 1.3, 0, high + 0.2)
    h.set(jack(1.3, 0), (x, y, z), lane.yaw(s) + math.pi)
    low.set(pumpkin(1.3, True), (x, y, z), lane.yaw(s) + math.pi)
    world.set(h, (0, 0, 0), s=lane.on(s) if lane is not world.track else s, hush=True, low=low)
    if towers and level:
        for side in (-1, 1):
            x, _, z = lane.at(s, side * (wide + 2.0))
            if world.track.gap(x, z) > 2.6:
                y = min(level(x, z), lane.at(s)[1]) - 0.4
                tall = lane.at(s)[1] + high + 5.5 - y
                world.set(tower(2.3, tall, "roof", seed=round(s)), (x, y, z), lane.yaw(s), s=lane.on(s) if lane is not world.track else s, hush=True, low=tower(2.3, tall, "roof", True))
                out.append((x, z, 3.2))
    return out


class Of:
    """Builds along any lane with the pieces of kart_ways.py: they only ask for p()."""
    def __init__(self, world, lane):
        self.world, self.lane = world, lane

    def p(self, s, u, up=0.0):
        x, y, z = self.lane.at(s, u, up)
        return x, -z, y


# --- the road ---

def stones(track, ramp="#ffb24a", base=("#a596a6", "#94859c")):
    """What lies between the stones, a little lighter at the edges."""
    def f(s, u, h):
        c = mix(base[0], base[1], 0.5 + 0.5 * math.sin(s * 0.11 + math.sin(u * 0.5)))
        c = mix(c, "#c8b8b4", 0.45 * float(smooth(0.80, 1.0, abs(u) / h)))
        up = track.rise(s)
        return mix(c, ramp, 0.9 * float(smooth(0.0, 0.5, up))) if up > 0 else c
    return f


COBBLES = ("#c2b3b4", "#b5a7b2", "#cdbdb6", "#ad9fb0", "#bdaaa8")


def cobbles(world, lanes=None, colours=COBBLES, along=3.0, seed=3):
    """Big flat stones on the road."""
    rnd, track = random.Random(seed), world.track
    for lane in lanes or [track]:
        main = lane is track
        n = round(lane.n / along)
        for k in range(n):
            s = lane.n * (k + 0.5) / n
            if main and (s < 6 or s > lane.n - 4 or lane.rise(s - 2) > 0 or lane.rise(s + 2) > 0 or lane.rise(s) > 0) or not main and not lane.split_ + 3 < s < lane.join_ - 3:
                continue
            wide = lane.half(s) - 0.95
            m = max(2, round(2 * wide / 2.7))
            for i in range(m):
                if rnd.random() < 0.16:
                    continue
                u = -wide + 2 * wide * (i + 0.5) / m + 0.5 * (-1) ** k
                a, b, t = along * 0.40 * rnd.uniform(0.8, 1.05), wide / m * 0.82 * rnd.uniform(0.8, 1.02), rnd.uniform(0, 1)
                valley.patch(world, lane, [(s + a * math.cos(q), min(wide + 0.3, max(-wide - 0.3, u + b * math.sin(q)))) for q in (TAU * (j + t) / 6 for j in range(6))], colours[rnd.randrange(len(colours))], 0.03)


def fence(world, long=3.3, skip=(), skip_cut=(), wood=("#b07a4c", "#8a5a38")):
    """Two round rails between posts; a small pumpkin of light on every eighth post."""
    small = Heap().set(pumpkin(0.42, True)).set(face(0.42, 0))
    for track, side, a, b, k, first, last in sweet.stretches(world, long, skip, skip_cut):
        h, low = Heap(), Heap()
        for y, r in ((0.34, 0.13), (0.78, 0.13)):
            v = [valley.P(track, s, side * (track.half(s) + 0.36 + q), y + z + 0.05 * math.sin(k * 2.1)) for s in (a, b) for q, z in ((-0.10, -r), (-0.13, 0.6 * r), (0.10, r), (0.13, -r))]
            f = [(j, 4 + j, 5 + j, j + 1) for j in range(3)]
            h.faces(v, f, [mix(wood[k % 2], "#ffffff", 0.0), mix(wood[k % 2], "#ffffff", 0.12), mix(wood[k % 2], "#ffffff", 0.3), wood[1]] * 2, "paint_both")
            q = [valley.P(track, s, side * (track.half(s) + 0.30), z) for z in (y - r, y + r) for s in (a, b)]
            low.faces(q, [(0, 1, 3, 2)], [wood[k % 2]] * 4, "paint_both")
        # a wall of earth and grass below, so that everybody sees the edge
        shape = ((0.02, -0.1), (0.04, 0.24), (0.75, 0.16))
        v = [valley.P(track, s, side * (track.half(s) + q), y) for s in (a, b) for q, y in shape]
        f = [(j, 3 + j, 4 + j, j + 1) for j in range(2)]
        for heap in (h, low):
            heap.faces(v, f if side > 0 else [q[::-1] for q in f], [mix(DARK, "#7a5a50", 0.6), LEAF, GREEN] * 2, "paint_both")
        for s in (a, b) if last else (a,):
            x, y, z = track.at(s, side * (track.half(s) + 0.42))
            h.set(lathe([(0.24, -0.2), (0.21, 1.08), (0.0, 1.2)], [DARK, wood[0], mix(wood[0], "#ffffff", 0.25)], 5), (x, y, z), k)
            if k % 8 == 0 and s == a:
                h.set(small, (x, y + 1.12, z), track.yaw(s, side))
        world.set(h, (0, 0, 0), s=track.on((a + b) / 2), low=low)


def ramparts(world, long=2.7, skip=(), skip_cut=(), tone=(STONE, "#94889f")):
    """Low walls of the castle with their teeth; a lamp on every ninth."""
    lamp = Heap().set(lathe([(0.24, 0), (0.34, 0.5)], [WARM, FIRE], 5, kind="glow_both")).set(lathe([(0.42, 0.46), (0, 0.85)], ["#4a4068", "#6a5f94"], 5))
    for track, side, a, b, k, first, last in sweet.stretches(world, long, skip, skip_cut):
        up = 1.02 if k % 2 == 0 else 0.58
        shape = ((0.04, -0.10), (0.04, up), (0.78, up), (0.80, -0.1))
        c = mix(tone[k % 2], PALE, 0.25 if k % 2 == 0 else 0.05)
        w = len(shape)
        v = [valley.P(track, s, side * (track.half(s) + q), y) for s in (a, b) for q, y in shape]
        f = [(j, w + j, w + j + 1, j + 1) for j in range(w - 1)] + [(0, 1, 2, 3), (7, 6, 5, 4)]
        light = (0.72, 1.0, 1.14, 0.6)
        h = Heap().faces(v, [q if side > 0 else q[::-1] for q in f], A([lin(c) * light[j % w] for j in range(2 * w)]), "paint_both", flat=True)
        low = Heap().set(h)
        if k % 9 == 0 and b - a > 1.5:
            x, y, z = track.at((a + b) / 2, side * (track.half(a) + 0.42), up)
            h.set(lamp, (x, y, z), k)
        world.set(h, (0, 0, 0), s=track.on((a + b) / 2), low=low)


# --- the land and the night ---

def meadow(top="#7cb45c", deep="#4c8e62", side=("#94705c", "#6a4c50"), spots=None):
    """colour(...) for kit.land(): soft grass in the light of the lamps; walls of earth or of stone where it is steep."""
    def f(x, z, gap, y, n):
        c = mix(top, deep, 0.5 + 0.5 * math.sin(x * 0.09 + 1.6 * math.sin(z * 0.06)) * math.cos(z * 0.08))
        c = mix(c, "#a8d06a", 0.30 * max(0.0, math.sin(x * 0.16 + 1.3 * math.sin(z * 0.13))) ** 2 + 0.30 * float(smooth(9.0, 1.0, gap)))
        if spots:
            c = spots(x, z, gap, c)
        if n[1] < 0.80 or y < SEA + 1.0:
            wall_ = mix(side[0], side[1], 0.5 + 0.5 * math.sin(y * 1.9 + 0.6 * math.sin(x * 0.4 + z * 0.4)))
            c = mix(c, wall_, float(smooth(0.86, 0.70, n[1])) if y > SEA + 1 else 1.0)
        return c * (0.84 + 0.16 * n[1])
    return f


def water(world, line, light="#7af0dc", deep="#2f9fc0"):
    """The pond shines like a jewel: line = [(x, z, half its width)] as for kart_deep.basin()."""
    h = Heap()
    for k, (x, z, r) in enumerate(line):
        for q, up, tone in ((1.35, 0.10, deep), (0.80, 0.18, mix(deep, light, 0.55)), (0.42, 0.26, light)):
            n = 18
            h.set(Heap().faces([(0, 0, 0)] + [(q * r * (1 + 0.08 * math.sin(3 * a + k)) * math.cos(a), q * r * (1 + 0.08 * math.sin(3 * a + k)) * math.sin(a), 0) for a in np.linspace(0, TAU, n + 1)[:-1]], [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], [tone] * (n + 1), "glow"), (x, SEA + up + 0.02 * k, z))
    world.distance(h)


def fill(world, clear, level, what, count, size, seed, dry=lambda x, z, r=0.0: True, box=(-120, 120, -150, 120), room=9.0, sink=0.1):
    """Things in the middle of the lap, away from the road. what = [(heap of size 1, simple one)]."""
    rnd, within, done = random.Random(seed), sweet.inside(world.track), 0
    for _ in range(count * 12):
        x, z, r = rnd.uniform(*box[:2]), rnd.uniform(*box[2:]), rnd.uniform(*size)
        if done >= count or not within(x, z) or world.track.gap(x, z) < room or not dry(x, z, r) or any(math.hypot(x - a, z - b) < r + q for a, b, q in clear):
            continue
        near, low = what[done % len(what)]
        world.set(near, (x, level(x, z) - sink * r, z), rnd.uniform(-0.9, 0.9), r, low=low)
        clear.append((x, z, r))
        done += 1


def numbers(seats, dust="#cbbcd0", **more):
    """The json of a world of the castle: night, but a bright and warm one."""
    out = {"seats": seats, "fans": 0.16, "fan_size": 1.3, "sky": {"top": "#3a3490", "horizon": "#a45fc4", "ground": "#5a4a90"}, "sun": {"color": "#ffe6cc", "energy": 0.66, "yaw": 0.7, "pitch": -0.80},
           "ambient": {"color": "#cfc0f4", "energy": 0.72}, "fog": {"color": "#7a5cb4", "density": 0.42, "begin": 80, "end": 400}, "dust": dust,
           "sea": {"deep": "#3a3f8c", "shallow": "#5f6ab8", "foam": "#a8b0ee"}}
    out.update(more)
    return out


def disc_at(way, far, r, points, colour, middle=None, dx=0.0, dy=0.0):
    """A flat shape in the sky that looks at the middle of the world: points (x, y) round it, in parts of r."""
    way = A(way, float) / np.linalg.norm(way)
    side = np.cross(way, (0, 0, 1))
    side /= np.linalg.norm(side)
    up = np.cross(side, way)
    v = [way * far + side * (x * r + dx) + up * (y * r + dy) for x, y in [(sum(p[0] for p in points) / len(points), sum(p[1] for p in points) / len(points))] + list(points)]
    n = len(points)
    f = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    return Heap().faces(v, f + [q[::-1] for q in f], [middle or colour] + [colour] * n, "glow")


def horizon(world, moon=(0.50, 0.80, 0.29)):
    """Violet and blue, big soft clouds, stars, a big moon that smiles, lanterns that swim on the sea."""
    def sky(a, up):
        c = mix("#c070cc", "#7a50b8", float(smooth(0.0, 0.16, up)))
        c = mix(c, "#4a42a4", float(smooth(0.10, 0.40, up)))
        return mix(c, "#2c2a78", float(smooth(0.34, 1.0, up)))
    world.far = [kit.dome(sky, 430.0, 36, rows=(-0.12, 0.0, 0.05, 0.12, 0.22, 0.4, 0.75, 1.57)),
                 kit.ridge(388, lambda a: 26 + 13 * math.sin(a * 5 + 2) + 9 * math.sin(a * 11), lambda a, v: mix("#5a4596", "#8a62b8", v), 1, count_=64)]
    rnd, h = random.Random(8), Heap()
    ring = [(math.cos(TAU * i / 28), math.sin(TAU * i / 28)) for i in range(28)]
    for q, far, tone in ((1.55, 404, "#6a58b4"), (1.22, 402, "#9a86cc"), (1.0, 400, "#fff0b8")):  # its glow in two soft rings
        h.set(disc_at(moon, far, 34, [(x * q, y * q) for x, y in ring], tone, "#fffbe0" if q == 1.0 else None))
    for x, y, q in ((-0.52, 0.52, 0.15), (0.62, 0.42, 0.10), (0.44, -0.62, 0.13), (-0.70, -0.28, 0.08)):
        h.set(disc_at(moon, 399, 34 * q, ring[::2], "#f0dc9a", dx=x * 34, dy=y * 34))
    for s in (-1, 1):
        bow = [(s * 0.36 + 0.17 * math.cos(a), 0.10 + 0.17 * math.sin(a)) for a in np.linspace(0.1, math.pi - 0.1, 8)]
        h.set(disc_at(moon, 398, 34, bow + [(s * 0.36 + 0.10 * math.cos(a), 0.10 + 0.10 * math.sin(a)) for a in np.linspace(math.pi - 0.1, 0.1, 8)], "#7a5a86"))
        h.set(disc_at(moon, 398.4, 34 * 0.14, ring[::2], "#ffb8a8", dx=s * 0.58 * 34, dy=-0.10 * 34))
    smile_ = [(0.32 * math.cos(a), -0.16 - 0.28 * math.sin(a)) for a in np.linspace(0, math.pi, 12)]
    h.set(disc_at(moon, 398, 34, smile_ + [(0.32 * math.cos(a), -0.16 - 0.12 * math.sin(a)) for a in np.linspace(math.pi, 0, 12)], "#a8506a"))
    for k in range(170):
        a, e = rnd.uniform(0, TAU), rnd.uniform(0.12, 0.9)
        d = (math.cos(e) * math.sin(a), math.cos(e) * math.cos(a), math.sin(e))
        if np.dot(d, A(moon) / np.linalg.norm(moon)) > 0.982:
            continue
        big = rnd.uniform(1.6, 2.8) if k % 6 else 6.0
        h.set(disc_at(d, 412, big, [((1.0 if i % 2 == 0 else 0.30) * math.cos(TAU * i / 8), (1.0 if i % 2 == 0 else 0.30) * math.sin(TAU * i / 8)) for i in range(8)], "#e8dcff" if k % 3 else "#ffeeb0", "#ffffff"))
    for k in range(13):  # clouds
        a, up = TAU * (k + rnd.uniform(-0.3, 0.3)) / 13, (66, 104, 50)[k % 3] + rnd.uniform(-8, 8)
        x, z = 372 * math.sin(a), 372 * math.cos(a)
        if math.sin(a) * moon[0] + math.cos(a) * moon[1] > 0.80:
            up = 40
        for j in range(5):
            q, t = rnd.uniform(15, 22) * (1.0 - 0.18 * abs(j - 2)), (j - 2) * 15
            b = ball((x + t * math.cos(a), z - t * math.sin(a), up + 0.45 * q), (q, 0.6 * q, q * 0.85), mix("#8f6cc4", "#b48ad8", (k % 3) / 2), None, 8, 5)
            b.shade = 0.78 + 0.26 * np.clip(b.n[:, 2:] + 0.3, 0, 1) * np.ones(3)
            h.pieces(b, kind="glow")
    for k in range(20):  # paper lanterns on the water
        a, r = TAU * (k + rnd.uniform(-0.3, 0.3)) / 20, rnd.uniform(190, 270)
        h.set(lathe([(2.2, 0.0), (2.6, 4.4), (0.0, 4.6)], ["#ff9a4a", FIRE, WARM], 4, kind="glow"), (r * math.cos(a), SEA + 0.2, r * math.sin(a)), k)
        h.set(disc_flat(6.0, "#8a7ab8"), (r * math.cos(a), SEA + 0.12, r * math.sin(a)))
    world.distance(h)


def disc_flat(r, colour, n=10):
    return Heap().faces([(0, 0, 0)] + [(r * math.cos(TAU * i / n), 0.6 * r * math.sin(TAU * i / n), 0) for i in range(n)], [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], [colour] * (n + 1), "glow")


# --- beside the road ---

def stand(world, s, side, seats):
    return sweet.stand(world, s, side, seats, bench=(STONE, "#8f84a0"), top_=("#f59a3c", "#8a5fd0"), pole=("#6a4fa8", "#f2c04a"))


def garden(world, clear, level, dry=lambda x, z, r=0.0: True, much=1.0, seed=20, pumpkins=1.0):
    """Pumpkins with faces, plain ones, bushes and flowers."""
    j = [(jack(1, k), pumpkin(1, True)) for k in range(3)]
    sweet.scatter(world, clear, level, [q[0] for q in j], int(46 * much * pumpkins), 2.4, 12, (0.9, 2.0), seed, dry, low=[q[1] for q in j], turned=0.3, sink=0.1)
    sweet.scatter(world, clear, level, [pumpkin(1), pumpkin(1, colour="#ffab4a")], int(24 * much * pumpkins), 2.4, 14, (0.6, 1.3), seed + 1, dry, low=[pumpkin(1, True), pumpkin(1, True, "#ffab4a")], sink=0.1)
    b = [(bush(1, k, colour=c), bush(1, k, True, c)) for k, c in enumerate(("#5fa05a", "#4f8a6a", "#79a84f"))]
    sweet.scatter(world, clear, level, [q[0] for q in b], int(70 * much), 3.0, 20, (1.1, 2.6), seed + 2, dry, low=[q[1] for q in b], sink=0.15)
    f = [flower(1, c) for c in ("#ffb0e0", "#ffd86a", "#c8b0ff", "#ff9a7a")]
    sweet.scatter(world, clear, level, f, int(110 * much), 1.8, 13, (0.5, 0.95), seed + 3, dry, low=False)


def lanterns(world, clear, level, step=46.0, out=2.6, skip=()):
    track = world.track
    near, low = lantern(), lantern(low=True)
    n = round(track.n / step)
    for k in range(n):
        s, side = track.n * (k + 0.4) / n, 1 if k % 2 else -1
        x, z = track.beside(s, side, out)
        if track.gap(x, z) < 1.8 or any(a < s < b for a, b in skip) or any(math.hypot(x - a, z - b) < r + 1 for a, b, r in clear):
            continue
        world.set(near, (x, level(x, z) - 0.1, z), k, s=s, low=low)
        clear.append((x, z, 1.0))


def pennants(world, name, a, b, sag=2.2, count=12, colours=("#f59a3c", "#8a5fd0", "#f2d04a", "#5fb86a", "#e85a6a")):
    """Little flags on a line between two places (Godot axes)."""
    a, b = A(a, float), A(b, float)
    h = Heap()
    p = [a + (b - a) * t - A((0, sag * 4 * t * (1 - t), 0)) for t in np.linspace(0, 1, count + 1)]
    for k in range(count):
        q0, q1 = p[k] + (p[k + 1] - p[k]) * 0.08, p[k] + (p[k + 1] - p[k]) * 0.92
        m = (q0 + q1) / 2 - A((0, 1.5, 0))
        h.faces([(q[0], -q[2], q[1]) for q in (q0, q1, m)], [(0, 1, 2)], [lin(colours[k % 5])] * 3, "paint_both")
    line = [(q[0], -q[2], q[1]) for q in p]
    h.pieces(rope(line, [0.06] * len(line), DARK, count, 3, (0.1, 0.1, 1)))
    world.set(h, (0, 0, 0), s=world.track.near(a[0], a[2])[0], hush=True, low=False)


def chimneys(world, name, places, colours=("#ff9af0", "#8af0ff", "#ffe07a")):
    """The last lap: candles as tall as houses with coloured flames shoot out of the ground. places = [(x, y, z)]."""
    x, y, z = places[0]
    h = Heap()
    for k, (a, b, c) in enumerate(places):
        r = 0.9 + 0.25 * (k % 2)
        h.set(sweet.cane(r, 5.5 + 1.5 * (k % 3), (colours[k % 3], "#fffaf0"), 1.6, 9, kind="glow"), (a - x, b - y, c - z))
        h.set(flame((0, 0, 0), 1.15, colours[(k + 1) % 3]), (a - x, b - y + 6.0 + 1.5 * (k % 3), c - z))
    node(name, h, (x, y, z))


def finish(world, ground_, level, colours, seats, clear, dry, bounds, spacing, paths, own, barrier, much=1.0, seed=20, pumpkins=1.0, step=4.0, tufts=420, cut_stones=True, skip=(), arrows="#8a4fd8", **more):
    """The road, its walls, the land, everything beside it; then it is saved."""
    track = world.track
    tar = stones(track)
    kit.road(world, tar, [], columns=8, step=3.0, shoulder="#6a5a72", sides=("#f59a3c", "#fff2c0", "#8a5fd0"), lip="#ffffff", arrows="#ffffff",
             cut_colour=valley.cut_paint(track, own, lambda s, u, h, edge=1.0: tar(s, u, h)), cut_marks=[], wedge="#8a7a88")
    cobbles(world)
    barrier(world, skip=skip)
    valley.chevrons(world, "#fff8ea", arrows)
    valley.fork(world, level)
    kit.land(world, ground_, colours, bounds, spacing=spacing, step=step)
    sweet.sea(world)
    lanterns(world, clear, level)
    garden(world, clear, level, dry, much, seed, pumpkins)
    sweet.sprinkles(world, level, tufts, lambda x, z: dry(x, z, 0.0), ("#8ac070", "#3f7a5f", "#a8cc78", "#5f8a7a", "#c8a8d8"), long=(0.5, 1.2))
    horizon(world)
    world.save(numbers(seats, paths=paths, **more))


def ghosts_late(name, places):
    """The last lap: big ghosts of every colour come out and dance over the road. places = [(x, y, z, turn, size)]."""
    from kart_soft import empty
    x, y, z = places[0][:3]
    home = empty(name, (x, y, z))
    for g in range(2):
        h = Heap()
        for k, (a, b, c, turn, size) in enumerate(places):
            if k % 2 == g:
                h.set(ghost(size, k, tint=("#ffd0f0", "#c8fff0", "#fff0b0", "#d8d0ff")[k % 4]), (a - x, b - y, c - z), turn)
        if h.parts:
            node("Bob%s%d" % (name, g), h, (0, 0, 0), home)


def over(world, places, up=8.6, size=2.0):
    """Places for them beside and over the road: [(s, u)]."""
    track = world.track
    out = []
    for k, (s, u) in enumerate(places):
        x, y, z = track.at(s, u)
        out.append((x, y + up + 1.2 * (k % 3), z, track.yaw(s) + math.pi + 0.3 * math.sin(k * 2.0), size + 0.4 * (k % 2)))
    return out


def enclose(world, level, s0, s1, out=10.0, long=11.0, tall=9.0, side=1, windows=2, free=8.0, holes=(), towers=(), light=WARM):
    """Walls that follow the road at some distance, in straight pieces. holes: numbers of pieces that are missing; towers: numbers of the corners with a tower. Returns the clear places."""
    track, corners, clear = world.track, [], []
    n = max(1, round((s1 - s0) / long))
    for k in range(n + 1):
        s = s0 + (s1 - s0) * k / n
        for q in np.arange(out, out + 40, 1.0):  # also round the second roads
            x, z = track.beside(s, side, q)
            if track.gap(x, z) >= free:
                break
        corners.append((x, z, s))
    for k, ((ax, az, s), (bx, bz, _)) in enumerate(zip(corners, corners[1:])):
        if k in holes:
            continue
        x, z = (ax + bx) / 2, (az + bz) / 2
        w = math.hypot(bx - ax, bz - az)
        if track.gap(x, z) < 4 or w < 2:
            continue
        y = level(x, z) - 0.5
        turn = math.atan2(-(bz - az), bx - ax)
        m = windows if w > 6.5 else 1
        world.set(wall(w + 0.7, tall, windows=m, light=light, foot=7), (x, y, z), turn, s=s, hush=True, low=wall(w + 0.7, tall, True, foot=7))
        clear += [(ax + (bx - ax) * q, az + (bz - az) * q, 1.8) for q in (0.15, 0.4, 0.6, 0.85)]
    for k in towers:
        x, z, s = corners[k]
        up = tall + 4.5 + 1.5 * (k % 3)
        world.set(tower(3.4, up, "crown" if k % 2 else "roof", seed=k), (x, level(x, z) - 0.8, z), k, s=s, hush=True, low=tower(3.4, up, "crown" if k % 2 else "roof", True))
        clear.append((x, z, 4.8))
    return clear


def table(low=False, long=24.0):
    """The banquet: a long table with a white cloth, chairs, cakes and candles."""
    from kart_castle_ways import plate
    h = Heap().set(boxy((long, 6.4, 0.4), (0, 0, 3.0), "#fffaf6", 0)).set(boxy((long + 0.3, 6.7, 1.5), (0, 0, 2.2), "#ece2f2", 0)).set(boxy((long + 0.36, 6.76, 0.35), (0, 0, 1.5), "#e8607a", 0)).set(boxy((long - 1.6, 5.0, 1.8), (0, 0, 0.7), DARK, 0))
    n = round(long / 4.6)
    for k in range(n):
        x = (k - (n - 1) / 2) * long / n
        h.set(plate(k * 3 + 1, low), (x, 3.2, 0.3 * (-1) ** k), size=1.05)
        if low:
            continue
        for s in (-1, 1):
            h.set(lathe([(0.75, 3.2), (0.8, 3.3), (0, 3.3)], ["#ffffff", "#ffe0ea", "#ffffff"], 10), (x + 1.6, 0, s * 2.3))
            chair = Heap().set(boxy((2.2, 2.0, 0.4), (0, 0, 1.7), RED, 0)).set(boxy((2.2, 0.4, 4.2), (0, 0.95, 3.0), RED, 0)).set(boxy((2.5, 0.5, 0.4), (0, 0.95, 5.1), GOLD, 0)).set(boxy((1.9, 1.7, 1.6), (0, 0.1, 0.8), DARK, 0))
            h.set(chair, (x, 0, s * 4.7), 0 if s < 0 else math.pi)
    for x in (-long * 0.32, long * 0.32):
        h.set(candelabra(1.5, low), (x + 1.0, 3.2, 0))
    return h


def friend_tree(tall=20.0, low=False):
    """The old tree with a friendly face."""
    n, r = (8 if low else 18), 0.13 * tall
    bark, dark = "#9a6a48", "#5f3f34"
    p = [(2.1 * r, -0.5), (1.35 * r, 0.05 * tall), (1.0 * r, 0.16 * tall), (0.92 * r, 0.30 * tall), (1.15 * r, 0.42 * tall), (0.9 * r, 0.5 * tall)]
    h = lathe(p, lambda a, k: mix(bark, dark, 0.5 * abs(math.sin(a * 4.5)) + (0.3 if k == 0 else 0)), n, lambda a, k: 1 + (0.20 * math.cos(5 * a) if k == 0 else 0.06 * math.cos(5 * a)))
    greens = ("#5fae58", "#7cc262", "#4a9660", "#8ed070")
    for k, (x, y, z, q) in enumerate(((0, 0, 0.72, 0.30), (-0.27, 0.02, 0.60, 0.21), (0.28, 0.0, 0.61, 0.22), (0.02, 0.24, 0.62, 0.22), (-0.13, -0.17, 0.70, 0.19), (0.17, -0.14, 0.72, 0.20), (-0.1, 0.1, 0.87, 0.18), (0.14, 0.08, 0.86, 0.17))):
        if low and k > 3:
            break
        h.set(Heap().set(lump((q * tall, q * tall, q * tall * 0.85), greens[k % 4], "#35705a", k + 2, 7 if low else 12, 4 if low else 7, 0.13, low=-1.1)), (x * tall, z * tall - q * tall * 0.1, -y * tall))
    if low:
        return h
    f = Heap()
    d = -1.02 * r
    for s in (-1, 1):
        f.pieces(ball((s * 0.36 * r, d + 0.05 * r, 0.30 * tall), (0.15 * r, 0.12 * r, 0.24 * r), "#33283a", None, 9, 6), ball((s * 0.32 * r, d - 0.06 * r, 0.312 * tall), (0.05 * r, 0.04 * r, 0.07 * r), "#ffffff", None, 5, 3))
        f.pieces(ball((s * 0.62 * r, d + 0.30 * r, 0.255 * tall), (0.16 * r, 0.10 * r, 0.10 * r), "#f0907a", None, 8, 5))
        h.pieces(rope([(s * 0.8 * r, 0, 0.40 * tall), (s * 1.7 * r, -0.2 * r, 0.44 * tall), (s * 2.2 * r, -0.3 * r, 0.54 * tall)], [0.34 * r, 0.26 * r, 0.16 * r], bark, 5, 7, (0, 1, 0)))
    m = [(-0.42 * r, d + 0.02, 0.255 * tall)] + [(0.42 * r * math.cos(a), d - 0.05 * r, 0.255 * tall - 0.34 * r * math.sin(a)) for a in np.linspace(math.pi, 0, 9)[1:]]
    f.faces(m, [tuple(range(len(m)))], ["#4a2438"] * len(m), "paint_both")
    return h.set(f)


def deck(world, lane, a, b, wood=("#b07a4c", "#9a6640", "#c08a58"), deep=3.4, ropes=True):
    """An old bridge of wood: planks that stick out, piles, posts with ropes. The lane has to be lifted there."""
    import kart_ways as base
    on, n = Of(world, lane), round((b - a) / 1.7)
    rnd = random.Random(4)
    for first in range(0, n, 8):
        h, low = Heap(), Heap()
        for k in range(first, min(n, first + 8)):
            s0, s1 = a + (b - a) * k / n + 0.06, a + (b - a) * (k + 1) / n - 0.06
            e = lane.half(s0) + 1.2 + 0.3 * rnd.random()
            tone = wood[rnd.randrange(3)]
            base.beam(on, h, s0, s1, -e, e, -0.42, -0.04, tone)
            w = lane.half(s0) - 0.15
            world.floor([lane.at(s, u, 0.035) for s in (s0, s1) for u in (-w, w)], [(0, 1, 3, 2)], [tone] * 4)
        s0, s1 = (a + (b - a) * q / n for q in (first, min(n, first + 8)))
        base.beam(on, low, s0, s1, -lane.half(s0) - 1.3, lane.half(s0) + 1.3, -0.42, -0.06, wood[0])
        for side in (-1, 1):
            u = side * (lane.half(s0) + 0.9)
            for heap in (h, low):
                heap.pieces(rope([on.p(s0 + 1, u, -deep), on.p(s0 + 1, u, 2.7)], [0.42, 0.34], DARK, 2, 6, (1, 0.2, 0)))
            h.set(lathe([(0.5, 2.6), (0.55, 2.85), (0, 3.2)], [wood[0], wood[2], "#e0b080"], 7), lane.at(s0 + 1, u))
            if ropes and s1 < b + 1:
                h.pieces(rope([on.p(s0 + 1 + (s1 - s0) * q, u, 2.5 - 1.0 * math.sin(math.pi * q)) for q in np.linspace(0, 1, 7)], [0.11] * 7, "#e0c498", 7, 4, (0.1, 0.1, 1)))
        world.set(h, (0, 0, 0), s=lane.on((s0 + s1) / 2), hush=True, low=low)
