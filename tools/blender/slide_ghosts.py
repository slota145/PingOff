"""The merry castle with ghosts on the belly slide (assets/models/slide/ghosts.glb, docs/references/slide_worlds.jpg, fourth from the left, and
slide_world_things.jpg, the fourth column); scripts/world/slide/ghosts.gd puts the things along the track. Pumpkins, ghosts, towers and candles come
from the castle of the karts (kart_ghosts.py). The penguin slides towards +Y and sees the front (-Y). tools/blender/build.sh slide_ghosts.py"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kart_ghosts as spook  # noqa: E402
import shapes  # noqa: E402
import slide_paint  # noqa: E402
import slide_space  # noqa: E402
from kart_ghosts import DARK, FIRE, PALE, SHADE, STONE, WARM  # noqa: E402
from kart_movers import boxy  # noqa: E402
from kart_soft import A, TAU, Heap, ball, lathe, lin, lump, mix, rope  # noqa: E402
from slide_dino import ship  # noqa: E402
from slide_reef import as_glow  # noqa: E402

IRON, IRON_LIGHT = "#4a4070", "#7a6cac"
BARK, BARK_LIGHT = "#5c4668", "#8a6f94"
BLUE_ROOF = "#4f72c4"
VIOLET, PURPLE = "#c86aff", "#7a4fd0"


def jack(r, which=0, cheeks=True):
    h = spook.jack(r, which)
    if cheeks:
        for s in (-1, 1):
            h.pieces(ball((s * 0.68 * r, -0.70 * r, 0.62 * r), (0.13 * r, 0.06 * r, 0.09 * r), "#ff9a8a", None, 8, 4))
    return h


def lamp(size=1.0):
    """A small iron lantern with warm light that hangs: its ring at 0."""
    h = Heap().pieces(rope([(0, 0, 0), (0, 0, -0.22)], [0.025, 0.025], IRON, 2, 4, (0, 1, 0)))
    h.set(lathe([(0.20, -0.44), (0.05, -0.20)], [IRON, IRON_LIGHT], 6)).set(lathe([(0.12, -0.78), (0.17, -0.46)], [WARM, FIRE], 6, kind="glow")).set(lathe([(0.0, -0.86), (0.17, -0.84), (0.17, -0.76)], [IRON, IRON_LIGHT, IRON], 6))
    for k in range(3):
        a = TAU * k / 6 * 2 + 0.52
        h.pieces(rope([(0.13 * math.cos(a), 0.13 * math.sin(a), -0.78), (0.18 * math.cos(a), 0.18 * math.sin(a), -0.44)], [0.018, 0.018], IRON, 2, 3, (0, 1, 0)))
    return Heap().set(h, size=size)


def little_ghosts():
    ship("Snowman", jack(0.80, 0))
    ship("Hatchling", spook.ghost(0.50, 1))
    ship("Ghost", spook.ghost(0.62, 0))
    ship("GhostPink", spook.ghost(0.62, 1, tint="#ffe2f6"))


def pumpkins():
    h = Heap().set(jack(0.72, 1), (0, 0, 0.2)).set(jack(0.50, 2), (1.05, 0, 0.45), 0.3).set(jack(0.42, 0), (-0.92, 0, 0.5), -0.3).set(spook.pumpkin(0.34), (0.45, 0, 0.95))
    h.set(spook.vine([(-1.5, 0.3, 0.1), (-0.6, 0.8, 0.35), (0.6, 0.8, 0.3), (1.6, 0.2, 0.1)], 0.07, 2))
    ship("Pumpkins", h)
    # for the meadow far from the way: fewer ribs
    ship("PumpkinFar", Heap().set(spook.pumpkin(1.0, True)).set(spook.face(1.0, 0)).set(spook.pumpkin(0.6, True), (1.35, 0, 0.3)).set(spook.face(0.6, 1), (1.35, 0, 0.3)))
    ship("PumpkinBig", Heap().set(jack(1.35, 0)).set(spook.vine([(-1.9, -0.2, 0.05), (-1.3, 1.0, 0.4), (0.4, 1.5, 0.5), (1.9, 0.6, 0.1)], 0.10, 4)).set(spook.pumpkin(0.40), (1.55, 0, 0.8)))


def tree(tall, seed, side=1, low=False):
    """Bare and crooked, with a lantern on its longest arm; its arms reach to +X."""
    rnd = random.Random(seed)
    h = Heap()
    ends = []

    def grow(p, d, long, r, deep):
        n = 2 if low else 4
        line, rad = [A(p)], [r]
        for i in range(n):
            d = d + A((rnd.uniform(-0.30, 0.30), rnd.uniform(-0.25, 0.25), rnd.uniform(-0.05, 0.26)))
            d = d / np.linalg.norm(d)
            line.append(line[-1] + d * long / n)
            rad.append(r * (1 - 0.55 * (i + 1) / n))
        h.pieces(rope(line, rad, mix(BARK, BARK_LIGHT, 0.20 * deep), n * (2 if deep < 2 and not low else 1), ((5, 4, 3, 3) if low else (9, 7, 5, 4))[deep], (0.2, 1, 0.1)))
        ends.append((line[-1], deep))
        if deep < (2 if low else 3):
            for k in range(3 if deep == 0 else 2):
                i = n - 1 - (k % 2) if deep else n - (k > 0)
                a = TAU * k / 3 + seed + deep
                out = A((math.cos(a), 0.6 * math.sin(a), 0.55)) if deep == 0 else d + A((rnd.uniform(-1, 1), rnd.uniform(-0.7, 0.7), rnd.uniform(0.0, 0.7)))
                grow(line[i], out / np.linalg.norm(out), long * 0.62, rad[i] * 0.82, deep + 1)
    grow((0, 0, -0.2), A((0.18, 0, 1)), tall * 0.46, 0.085 * tall, 0)
    for k in range(0 if low else 5):  # roots
        a = TAU * k / 5 + 0.4
        h.pieces(rope([(0, 0, 0.09 * tall), (0.10 * tall * math.cos(a), 0.10 * tall * math.sin(a), 0.02 * tall), (0.20 * tall * math.cos(a), 0.20 * tall * math.sin(a), -0.02 * tall)], [0.05 * tall, 0.04 * tall, 0.012 * tall], BARK, 4, 5, (0.1, 0.1, 1)))
    arm = [A((0, 0, 0.40 * tall)), A((0.16 * tall, -0.05 * tall, 0.50 * tall)), A((0.34 * tall, -0.10 * tall, 0.52 * tall)), A((0.40 * tall, -0.12 * tall, 0.47 * tall))]
    h.pieces(rope([(side * p[0], p[1], p[2]) for p in arm], [0.045 * tall, 0.034 * tall, 0.024 * tall, 0.012 * tall], mix(BARK, BARK_LIGHT, 0.3), 3 if low else 7, 4 if low else 6, (0, 1, 0)))
    e = arm[-1]
    h.set(lamp(0.20 * tall), (side * e[0], e[2], -e[1]))
    return h


def plants():
    ship("TreeA", tree(5.2, 3))
    ship("TreeB", tree(6.2, 8, -1))
    ship("TreeFar", tree(6.0, 5, 1, True))
    rnd = random.Random(3)
    h = Heap()
    for k in range(9):  # tufts and fallen leaves
        x, y = rnd.uniform(-0.9, 0.9), rnd.uniform(-0.7, 0.7)
        for j in range(4):
            a, t = rnd.uniform(0, TAU), rnd.uniform(0.25, 0.50)
            d, e = A((math.cos(a), math.sin(a), 0)), A((-math.sin(a), math.cos(a), 0))
            r = A((x, y, 0))
            h.faces([r + e * 0.05, r - e * 0.05, r + d * 0.22 + A((0, 0, t))], [(0, 1, 2)], ["#43587a", "#43587a", "#7fae9a"], "paint_both")
    for k in range(7):
        x, y, a, q = rnd.uniform(-1.2, 1.2), rnd.uniform(-0.9, 0.9), rnd.uniform(0, TAU), rnd.uniform(0.10, 0.17)
        v = [(x + q * (1.0 if i % 2 == 0 else 0.55) * math.cos(a + TAU * i / 10), y + q * (1.0 if i % 2 == 0 else 0.55) * math.sin(a + TAU * i / 10), 0.05 + 0.03 * (i % 3)) for i in range(10)]
        h.faces(v, [tuple(range(10))], [("#e8803a", "#d85a4a", "#f2b04a")[k % 3]] * 10, "paint_both")
    ship("Grass", h)
    ship("Bush", Heap().set(spook.bush(0.85, 2, True, "#5a6fa0", "#3a3a70")).set(spook.bush(0.6, 4, True, "#6a7ab0", "#3f3d78"), (0.85, 0, 0.2)))
    h = Heap()
    for x, z, r, seed in ((0, 0, 0.9, 1), (1.05, 0.3, 0.5, 2), (-0.85, 0.4, 0.42, 5)):
        h.set(lump((r, r * 0.9, r * 0.7), "#a79fd0", "#615a92", seed, 8, 4, 0.13), (x, 0, z))
    ship("Rocks", h)


def lights():
    h = Heap()
    for x, z, r, t in ((0, 0, 0.26, 1.35), (0.55, 0.2, 0.20, 0.85), (-0.50, 0.25, 0.22, 0.62), (0.15, 0.6, 0.16, 0.40)):
        h.set(spook.candle(r, t, "#fff0dc"), (x, 0, z))
        for k in range(3):  # wax that ran down
            a = TAU * k / 3 + x
            h.pieces(rope([(x + 0.95 * r * math.cos(a), -z + 0.95 * r * math.sin(a), 0.96 * t), (x + 1.05 * r * math.cos(a), -z + 1.05 * r * math.sin(a), (0.75 - 0.15 * k) * t)], [0.05, 0.065], "#fff8ea", 2, 4, (0.1, 1, 0)))
    ship("Candles", h)
    h = Heap().pieces(rope([(0, 0, -0.2), (0, 0, 2.5)], [0.10, 0.065], IRON, 2, 6, (0, 1, 0)), rope([(0, 0, 2.35), (0.25, 0, 2.62), (0.55, 0, 2.60), (0.62, 0, 2.45)], [0.05, 0.045, 0.04, 0.03], IRON, 7, 5, (0, 1, 0)))
    h.set(lathe([(0.26, -0.05), (0.22, 0.12), (0.10, 0.22)], [IRON, IRON_LIGHT, IRON], 8)).set(lamp(1.15), (0.62, 2.47, 0))
    ship("Lamp", h)
    h = Heap()  # a piece of the iron fence, 3 m long
    for k in range(7):
        x = -1.5 + 0.5 * k
        t = 1.35 + 0.12 * math.sin(k * 2.2)
        h.pieces(rope([(x, 0, -0.1), (x + 0.05 * math.sin(k), 0.0, t)], [0.045, 0.04], IRON, 2, 4, (0, 1, 0)))
        h.set(lathe([(0.0, 0.0), (0.11, 0.10), (0.0, 0.34)], [IRON, IRON_LIGHT, PURPLE], 4), (x + 0.05 * math.sin(k), t, 0))
    for z in (0.35, 1.05):
        h.pieces(rope([(-1.6, 0, z), (0, 0, z - 0.05), (1.6, 0, z)], [0.04] * 3, IRON, 4, 4, (0, 1, 0)))
    ship("Fence", h)
    h = Heap().set(spook.cauldron(0.95))
    ship("Cauldron", h)


def bats():
    h = Heap().pieces(ball((0, 0, 0), (0.24, 0.22, 0.26), "#7a62b8", None, 9, 6))
    for s in (-1, 1):
        h.pieces(ball((s * 0.10, -0.18, 0.06), (0.075, 0.05, 0.09), "#ffffff", None, 7, 4), ball((s * 0.09, -0.225, 0.05), (0.04, 0.03, 0.05), "#241c3c", None, 6, 4))
        h.set(lathe([(0.075, 0), (0, 0.20)], ["#7a62b8", "#ffb0d8"], 5), (s * 0.13, 0.17, 0))
    h.pieces(rope([(-0.06, -0.225, -0.07), (0, -0.235, -0.10), (0.06, -0.225, -0.07)], [0.014] * 3, "#ffe0f0", 3, 3, (0, 1, 0)))
    ship("Bat", h)
    h = Heap()
    for s in (-1, 1):
        p = [(0.10, 0.10), (0.45, 0.42), (0.95, 0.38), (0.80, 0.14), (0.62, 0.20), (0.50, 0.0), (0.33, 0.08), (0.18, -0.10)]
        h.faces([(s * x, 0.03, z) for x, z in p], [tuple(range(8))], ["#6a4fb0", "#8a6fd8", "#a58af0", "#7a5fc4", "#8a6fd8", "#6a4fb0", "#7a5fc4", "#5a419c"], "paint_both")
    ship("BatWings", h)


# --- stone ---

def arch_wall(inner, foot, top, wide, thick, tone=STONE):
    """A wall as wide as 2 * wide with a round hole: the arch starts at the height foot."""
    h = Heap()
    n = 16
    line = [(-inner, 0.0)] + [(-inner * math.cos(math.pi * i / n), foot + inner * 0.86 * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(inner, 0.0)]
    for y in (-thick / 2, thick / 2):
        v, c, f = [], [], []
        for i, (x, z) in enumerate(line):
            for k in range(4):
                q = k / 3
                v.append((x, y, z + (top - z) * q) if 0 < i < len(line) - 1 or True else (x, y, z))
                c.append(mix(mix(tone, SHADE, 0.32), PALE, 0.18 * ((i * 5 + k * 3) % 4 == 0) + 0.25 * q))
        m = len(line)
        f = [(i * 4 + k, (i + 1) * 4 + k, (i + 1) * 4 + k + 1, i * 4 + k + 1) for i in range(m - 1) for k in range(3) if not (line[i][0] == line[i + 1][0])]
        h.faces(v, f, c, "paint_both", shade=0.2)
        for s in (-1, 1):
            h.faces([(s * inner, y, -0.3), (s * wide, y, -0.3), (s * wide, y, top), (s * inner, y, top)], [(0, 1, 2, 3)], [mix(tone, SHADE, 0.5), mix(tone, SHADE, 0.5), tone, tone], "paint_both")
    rim = [(x, z) for x, z in line]
    for i in range(1, len(rim) - 2):  # big stones round the hole
        (x0, z0), (x1, z1) = rim[i], rim[i + 1]
        a = math.atan2(z1 - z0, x1 - x0)
        mid = A(((x0 + x1) / 2, (z0 + z1) / 2))
        out = A((-math.sin(a), math.cos(a)))
        c = mid + out * 0.24
        one = boxy((math.hypot(x1 - x0, z1 - z0) * 0.98, thick + 0.30, 0.62), (0, 0, 0), mix(PALE, tone, 0.65 * (i % 2)), 0.07)
        h.set(one, (c[0], c[1], 0), roll=-a)
    for s in (-1, 1):
        for k in range(max(1, round(foot / 0.7))):
            h.set(boxy((0.75 + 0.2 * (k % 2), thick + 0.30, 0.64), (s * (inner + 0.32), 0, 0.3 + 0.68 * k), mix(PALE, tone, 0.65 * (k % 2)), 0.07))
    return h


def banner(at, long, colour):
    """A little pole with a flag that waves to +X."""
    x, y, z = at
    h = Heap().pieces(rope([(x, y, z), (x, y, z + long)], [0.06, 0.05], DARK, 2, 5, (0, 1, 0)), ball((x, y, z + long), (0.11,) * 3, "#f2c04a", None, 6, 4))
    n, v = 5, []
    for i in range(n + 1):
        t = i / n
        for k in (0, 1):
            v.append((x + 1.35 * t, y + 0.16 * math.sin(t * 5.5), z + long - 0.08 - 0.62 * k * (1 - 0.15 * t) + 0.10 * math.sin(t * 5.0) + (0.0 if i < n else (0.12 - 0.24 * k) * -1)))
    return h.faces(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], [mix(colour, "#ffffff", 0.25 * (i % 2)) for i in range(n + 1) for _ in (0, 1)], "paint_both")


def brazier(tall=1.5, size=1.0, flames=VIOLET):
    h = Heap().set(lathe([(0.34, -0.1), (0.30, 0.10), (0.09, 0.22), (0.08, tall - 0.2), (0.16, tall - 0.06), (0.44, tall + 0.30), (0.36, tall + 0.30), (0, tall + 0.18)], [IRON, IRON_LIGHT, IRON, IRON, IRON_LIGHT, IRON, WARM, WARM], 9))
    for x, z, r in ((0, 0, 0.27), (0.17, 0.05, 0.17), (-0.18, 0.02, 0.18)):
        h.set(lathe([(0.0, 0.0), (r, 0.9 * r), (0.70 * r, 2.2 * r), (0.25 * r, 3.6 * r), (0, 4.6 * r)], [flames, flames, mix(flames, "#ffffff", 0.35), "#f4d8ff", "#ffffff"], 7, kind="glow"), (x, tall + 0.18, z))
    return Heap().set(h, size=size)


def gate():
    h = arch_wall(3.95, 1.5, 6.1, 5.2, 1.3)
    for k in range(6):
        h.set(boxy((0.95, 1.45, 0.75), ((k - 2.5) * 1.55, 0, 6.42), PALE, 0.06))
    h.set(boxy((9.4, 1.6, 0.30), (0, 0, 6.0), PALE, 0.05))
    for s in (-1, 1):
        h.set(spook.tower(1.40, 7.2, "crown", windows=1, seed=s + 2), (s * 5.9, 0, 0), 0.52)
        h.set(banner((0, 0, 0), 2.0, PURPLE if s < 0 else "#5a6fe0"), (s * 5.9, 7.3, 0))
        h.set(brazier(1.5, 1.15), (s * 4.75, 0, 1.15))
        h.set(jack(0.50, 1 if s < 0 else 2), (s * 5.95, 0, 1.75), -s * 0.25)
    h.set(jack(0.55, 0), (0, 6.75, 0.35))
    ship("Arch", h)


def bows():
    """Old arches over the whole way: one with pumpkins on it, one with lamps, one with candles."""
    for name in ("BowA", "BowB", "BowC"):
        h = Heap()
        n = 13
        for i in range(n):
            a = math.pi * (i + 0.5) / n
            r = 5.75
            one = boxy((1.36, 1.15, 0.95), (0, 0, 0), mix(PALE if i % 2 else STONE, SHADE, 0.12 + 0.12 * (i % 3)), 0.10)
            h.set(one, (-r * math.cos(a), -0.35 + 1.06 * r * math.sin(a), 0), roll=a - math.pi / 2)
        for s in (-1, 1):
            h.set(boxy((1.5, 1.5, 0.9), (s * 5.75, 0, -0.1), mix(STONE, SHADE, 0.4), 0.10))
        tops = [(k, -5.75 * math.cos(k), 0.14 + 1.06 * 5.75 * math.sin(k)) for k in (math.pi * 0.36, math.pi * 0.5, math.pi * 0.64)]
        for j, (k, x, z) in enumerate(tops):
            if name == "BowA":
                h.set(jack(0.46, j), (x, z, 0), 0, roll=(k - math.pi / 2) * 0.8)
            elif name == "BowC":
                h.set(spook.candle(0.17, 0.62 + 0.2 * (j == 1)), (x, z, 0))
            else:
                h.set(lamp(1.35), (x, z - 1.05, 0))
        ship(name, h)


def castle():
    h = Heap()
    h.set(spook.tower(2.3, 8.2, "roof", windows=2, seed=1, roof=BLUE_ROOF), (0, 0, 0), 0.3)
    h.set(spook.tower(1.25, 9.6, "roof", windows=1, seed=2, roof=BLUE_ROOF, flag=False), (-2.3, 0, -1.2), 0.5)
    h.set(spook.tower(1.45, 5.0, "crown", windows=1, seed=3), (2.9, 0, 0.6), 0.2)
    h.set(spook.tower(1.35, 4.2, "crown", windows=1, seed=4), (-2.9, 0, 1.2), 0.9)
    door = [(-0.62, 0), (0.62, 0), (0.62, 1.2), (0.36, 1.68), (0, 1.86), (-0.36, 1.68), (-0.62, 1.2)]
    h.faces([(x * 1.35, -2.46, z * 1.12) for x, z in door], [tuple(range(7))], [PALE] * 7, "paint_both").faces([(x, -2.52, z) for x, z in door], [tuple(range(7))], ["#8a5230", "#8a5230", "#b0703c", "#b0703c", "#c08048", "#b0703c", "#b0703c"], "paint_both")
    h.set(boxy((2.2, 0.8, 0.22), (0, -2.8, 0.05), PALE, 0.05)).set(jack(0.5, 0), (1.6, 0, 2.9)).set(jack(0.38, 1), (-1.5, 0, 3.0))
    h.set(lump((4.6, 3.6, 0.8), "#6f64a0", "#4c4478", 4, 12, 3, 0.10))
    ship("Castle", h)


def posts():
    h = Heap().pieces(rope([(0, 0, -0.2), (0, 0, 0.72)], [0.075, 0.065], IRON, 2, 6, (0, 1, 0))).set(lathe([(0.13, 0.66), (0.13, 0.74), (0.05, 0.78), (0.12, 0.88), (0.0, 1.12)], [IRON, IRON_LIGHT, IRON, IRON_LIGHT, PURPLE], 6))
    ship("Post", h)
    h = Heap()
    for z in (0.28, 0.63):
        h.pieces(rope([(0, 0, z), (0, 1, z)], [0.032, 0.032], IRON, 2, 4))
    for k in range(3):
        y = 0.25 + 0.25 * k
        h.pieces(rope([(0, y, 0.0), (0, y, 0.76)], [0.026, 0.026], IRON, 2, 4, (0, 1, 0))).set(lathe([(0.0, 0.74), (0.06, 0.80), (0.0, 0.96)], [IRON, IRON_LIGHT, IRON_LIGHT], 4), (0, 0, -y))
    ship("Rope", h)


def horizon():
    night = "#6a4fa8"

    def hazy(h, much):
        out = Heap()
        for kind, parts in h.parts.items():
            one = Heap()
            one.parts[kind] = parts
            if not kind.startswith("glow"):
                one.paint(lambda v, n, c: (c * (0.62 + 0.38 * np.clip(0.5 + 0.5 * n[:, 0] - 0.4 * n[:, 1], 0, 1))[:, None]) * (1 - much) + A(lin(night)) * much)
            for k, p in one.parts.items():
                out.parts.setdefault(k, []).extend(p)
        return out
    h = Heap()
    for x, z, r, t, top in ((0, 0, 5.2, 27, "roof"), (-9.5, 2, 3.6, 19, "roof"), (9.5, 2, 3.6, 21, "roof"), (-17, 0, 4.2, 12, "crown"), (17, 0, 4.2, 12, "crown"), (4.5, -3, 2.4, 33, "roof")):
        h.set(spook.tower(r, t, top, windows=2, seed=int(x) % 5, roof="#5a4ab0"), (x, 0, z), 0.4)
    h.set(spook.wall(34, 9.5, windows=6, crown=True), (0, 0, 1.5))
    h.set(lump((30, 8, 7), "#5a4a8c", "#3f3470", 3, 14, 3, 0.10), (0, -3.5, -3))
    ship("FarCastle", as_glow(hazy(h, 0.30)))
    h, rnd = Heap(), random.Random(6)
    for k in range(6):
        h.set(lump((rnd.uniform(13, 20), 4, rnd.uniform(7, 14)), "#5f4f98", "#473a80", k, 10, 3, 0.12), (-45 + 18 * k, -3, 0))
    for k in range(5):
        h.set(tree(rnd.uniform(9, 13), k + 20, 1, True), (-38 + 19 * k, 5, 3), 0, 1.0)
    ship("FarHills", as_glow(hazy(h, 0.45)))
    ship("FarMoon", slide_space.yellow_moon())


if __name__ == "__main__":
    shapes.reset()
    little_ghosts()
    pumpkins()
    plants()
    lights()
    bats()
    gate()
    bows()
    castle()
    posts()
    horizon()
    slide_paint.ramp("#8a62c8", "#f59a3c", "#6a4aa8", "#4a3580", bump=lambda p, n, c: slide_paint.mix(c, "#ffd06a", 0.8 * slide_paint.smooth(1.08, 1.28, abs(p.x))))
    slide_paint.boost("#5a4a8c", "#2f2660", "#ffb84a", "#cbbcf0")
    slide_paint.merged(["Ramp"])
    shapes.export("slide/ghosts")
    slide_paint.count()
