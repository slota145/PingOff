"""The ice cave of the belly slide (assets/models/slide/cave.glb, docs/references/race_tracks.jpg): one mesh per object, like slide.py.
The walls themselves are counted in scripts/world/slide/cave.gd. Run through tools/blender/build.sh.
Blender axes: Z up, the penguin slides towards +Y and sees the front (-Y) of everything."""
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapes import _object, blob, crystal, export, join, material, reset, sheet, tube  # noqa: E402

reset()
random.seed(23)
SNOW = material("snow", "#f3f8ff", 0.85)
SHADE = material("shade", "#c9dcf6", 0.85)
ICE = material("ice", "#8fe0ee", 0.25)
DEEP = material("deep", "#4fb2d8", 0.25)
ROCK = material("rock", "#6c86b4", 0.9)
ROCK2 = material("rock2", "#8ba6cf", 0.9)
WOOD = material("wood", "#a5683f", 0.9)
ROPE = material("rope", "#e0b277", 0.9)
COAL = material("coal", "#2c2a33", 0.5)
WHITE = material("white", "#ffffff", 0.4)
BLUSH = material("blush", "#ffb3b8", 0.7)
GEM = material("gem", "#7ff0f5", 0.3)
VIOLET = material("violet", "#b685ff", 0.3)
LAMP = material("lamp", "#ffe27a", 0.3)


def finish(name, parts):
    join(parts[0], parts[1:])
    parts[0].name = parts[0].data.name = name


def moved(obj, at, turn=0.0, axis="Y"):
    obj.data.transform(Matrix.Translation(at) @ Matrix.Rotation(turn, 4, axis))
    return obj


def crystals(name, mat, lean, plan):
    """A group of crystals: (x, y, how far it leans to the side, length, width)."""
    finish(name, [crystal("c", (x, y, -0.15), (side * lean, -0.10 + 0.25 * y, 1.0), long, wide, mat) for x, y, side, long, wide in plan])


def icicles():
    """Hanging from z = 0, the longest one metre: the game stretches them."""
    parts = []
    for x, y, long, r in ((0, 0, 1.0, 0.30), (-0.62, 0.12, 0.62, 0.23), (0.58, -0.1, 0.74, 0.25), (1.12, 0.1, 0.42, 0.20), (-1.12, -0.05, 0.36, 0.19), (-0.30, -0.2, 0.34, 0.16), (0.30, 0.18, 0.45, 0.17)):
        def spike(u, v, x=x, y=y, long=long, r=r):
            a = 2 * math.pi * u
            k = r * (1.25 * (1 - v) ** 2 + 0.55 * (1 - v)) + 0.004
            return (x + k * math.cos(a), y + k * math.sin(a), 0.12 - v * (long + 0.12))
        parts.append(sheet("spike", spike, 6, 3, GEM, closed=True, flat=True))
    finish("Icicles", parts)


def shard():
    """Broken ice leaning on the wall: tall, with flat faces."""
    parts = []
    for x, y, tall, r, lean in ((0, 0, 3.6, 0.95, 0.05), (1.15, -0.25, 2.3, 0.72, 0.22), (-1.05, -0.2, 2.7, 0.78, -0.16), (0.45, -0.85, 1.3, 0.55, 0.10), (-0.7, -0.9, 0.9, 0.45, -0.2)):
        parts.append(crystal("s", (x, y, -0.4), (lean, 0.10, 1.0), tall, r, DEEP, sides=5))
    finish("Shard", parts)


def stone():
    parts = []
    for x, y, r, h, mat in ((0, 0, 0.95, 0.85, ROCK), (1.15, -0.35, 0.62, 0.52, ROCK2), (-0.95, -0.45, 0.48, 0.38, ROCK2)):
        rough = [random.uniform(0.85, 1.12) for _ in range(8)]

        def rock(u, v, x=x, y=y, r=r, h=h, rough=rough):
            a = 2 * math.pi * u
            k = rough[round(u * 8) % 8] * r * (1.0, 0.92, 0.60)[round(v * 2)]
            return (x + k * math.cos(a), y + k * 0.85 * math.sin(a), (-0.3, h * 0.55, h)[round(v * 2)])
        parts.append(sheet("rock", rock, 8, 2, mat, closed=True, caps=True, flat=True))
        parts.append(blob("cap", (r * 0.80, r * 0.68, h * 0.30), (x, y, h * 0.96), SNOW, around=12, rings=6))
    finish("Stone", parts)


def front():
    """The way into the cave: a hill of rock, ice and snow, 56 m wide, with an opening of ice blocks 11 m wide and 6.9 m high."""
    parts = []
    n, m = 40, 7
    grid = []
    for j in range(m + 1):
        t = j / m
        for i in range(n + 1):
            a = math.pi * i / n
            c, s = -math.cos(a), math.sin(a)
            inner = np.array((5.7 * math.copysign(abs(c) ** 0.8, c), 6.9 * s ** 0.8))
            peak = 15.5 + 2.6 * math.sin(i * 1.9) + 1.6 * math.sin(i * 0.7 + 1)
            outer = np.array((29.0 * math.copysign(abs(c) ** 0.8, c), peak * s ** 0.6))
            p = inner * (1 - t) + outer * t
            rough = 0.0 if j in (0, m) else 1.0
            r = math.hypot(p[0] * 0.75, p[1])
            deep = -0.9 - 1.4 * math.sin(min(1.0, t * 4) * math.pi / 2) + max(0.0, r - 9.5) * 0.55
            low = -4.0 if i in (0, n) else 0.0
            grid.append((p[0] + rough * random.uniform(-0.7, 0.7), deep + rough * random.uniform(-0.8, 0.8), p[1] + low + rough * random.uniform(-0.5, 0.5)))
    faces = []
    for j in range(m):
        for i in range(n):
            q = [j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1]
            faces += [(q[0], q[1], q[2]), (q[0], q[2], q[3])] if (i + j) % 2 else [(q[0], q[1], q[3]), (q[1], q[2], q[3])]
    hill = _object("hill", grid, faces, ROCK)
    for mat in (ROCK2, DEEP, ICE, SNOW):
        hill.data.materials.append(mat)
    for p in hill.data.polygons:
        p.use_smooth = False
        c = p.center
        r = math.hypot(c[0] * 0.8, c[2])
        lot = random.random()
        p.material_index = 4 if p.normal[2] > 0.42 + 0.2 * lot or c[2] > 12.5 else (2 if lot < 0.6 else 3) if r < 9.5 + 2 * lot else (0 if lot < 0.55 else 1)
    parts.append(hill)
    # blocks of ice round the opening
    count = 15
    for i in range(count):
        a = math.pi * i / (count - 1)
        x, z = -5.75 * math.copysign(abs(math.cos(a)) ** 0.8, math.cos(a)), 0.2 + 6.7 * math.sin(a) ** 0.8
        size = random.uniform(0.92, 1.12)

        def block(u, v, size=size):
            b = 2 * math.pi * (u + 0.125)
            w = (0.0, 0.80, 1.0, 1.0, 0.80, 0.0)[round(v * 5)]
            k = max(abs(math.cos(b)), abs(math.sin(b))) ** -0.75 * w
            return (k * math.cos(b) * 0.92 * size, k * math.sin(b) * 0.95, (-0.80, -0.80, -0.62, 0.62, 0.80, 0.80)[round(v * 5)] * size)
        parts.append(moved(sheet("stone", block, 8, 5, (ICE, DEEP, ICE, GEM)[i % 4], closed=True, flat=True), (x, -2.0 + random.uniform(-0.15, 0.15), z), a - math.pi / 2))
    # snow lies on the opening and drips
    for i in range(9):
        x = -5.2 + i * 1.3
        z = 8.05 - 0.082 * x * x
        parts.append(blob("snow", (1.15, 1.25, 0.62 + 0.12 * (i % 2)), (x, -2.2, z), SNOW, around=12, rings=7))
        if i % 2:
            parts.append(blob("drip", (0.34, 0.30, 0.75), (x + 0.2, -3.1, z - 0.55), SNOW, around=8, rings=6))
    for side in (-1, 1):
        for i, (x, y, r) in enumerate(((7.4, -2.6, 1.5), (9.4, -2.6, 1.9), (12.2, -2.0, 2.3), (15.5, -0.6, 2.6))):
            parts.append(blob("heap", (r * 1.2, r, r * 0.55), (side * x, y, 0.1), SNOW, around=12, rings=6))
        for x, y, lean, long, wide, mat in ((7.6, -3.7, 0.15, 3.6, 0.62, GEM), (8.5, -3.8, 0.5, 2.5, 0.46, VIOLET), (6.9, -4.0, -0.25, 1.9, 0.36, VIOLET), (9.2, -4.1, 0.7, 1.5, 0.32, GEM), (7.9, -4.4, 0.1, 1.2, 0.30, GEM)):
            parts.append(crystal("gem", (side * x, y, 0.0), (side * lean, -0.15, 1), long, wide, mat if side > 0 else (VIOLET if mat is GEM else GEM)))
    finish("Front", parts)


def snowman():
    """The obstacle: a snowman who digs crystals, with a red scarf, an orange helmet and a lamp."""
    helmet, red = material("helmet", "#ff9a2e", 0.35), material("scarf", "#ea3f45", 0.8)
    parts = [blob("low", (0.64, 0.60, 0.56), (0, 0, 0.44), SNOW, around=16, rings=10), blob("head", (0.43, 0.41, 0.40), (0, 0, 1.18), SNOW, around=16, rings=10)]
    for i in range(6):
        a = 2 * math.pi * i / 6 + 0.3
        parts.append(blob("heap", (0.26, 0.20, 0.13), (0.62 * math.cos(a), 0.56 * math.sin(a), 0.05), SNOW, around=8, rings=5))
    ring = [(0.40 * math.cos(a), 0.38 * math.sin(a), 0.86) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)]
    parts.append(tube("scarf", ring, 0.095, red, around=7, steps=1, closed=True))
    parts.append(tube("end", [(0.16, -0.42, 0.84), (0.24, -0.56, 0.62), (0.27, -0.62, 0.40)], 0.075, red, around=6, steps=2, wide=1.6))

    def dome(u, v):
        a, t = 2 * math.pi * u, v * math.pi / 2
        return (0.455 * math.cos(t) ** 0.8 * math.cos(a), 0.435 * math.cos(t) ** 0.8 * math.sin(a), 1.33 + 0.37 * math.sin(t))
    parts.append(sheet("helmet", dome, 16, 5, helmet, closed=True))
    brim = [(0.47 * math.cos(a), 0.46 * math.sin(a) - (0.07 if math.sin(a) < -0.3 else 0), 1.345) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
    parts.append(tube("brim", brim, 0.045, helmet, around=6, steps=1, closed=True, wide=1.5))
    parts.append(tube("comb", [(0, -0.40, 1.47), (0, -0.22, 1.67), (0, 0.05, 1.735), (0, 0.32, 1.57)], 0.05, helmet, around=6, steps=2))
    parts += [tube("lamp", [(0, -0.38, 1.50), (0, -0.53, 1.50)], 0.115, COAL, around=10, steps=1, up=(1, 0, 0)), blob("light", (0.095, 0.05, 0.095), (0, -0.53, 1.50), LAMP, around=10, rings=6)]
    for x in (-1, 1):
        parts.append(blob("eye", (0.052, 0.035, 0.066), (0.150 * x, -0.375, 1.23), COAL, around=9, rings=6))
        parts.append(blob("shine", (0.016, 0.012, 0.018), (0.150 * x - 0.018, -0.408, 1.255), WHITE, around=6, rings=4))
        parts.append(blob("blush", (0.065, 0.02, 0.040), (0.245 * x, -0.325, 1.11), BLUSH, around=8, rings=5))
        parts.append(tube("arm", [(0.50 * x, 0, 0.66), (0.72 * x, -0.10, 0.78), (0.84 * x, -0.16, 0.98)], [0.045, 0.040, 0.034], WOOD, around=6))
    parts.append(blob("nose", (0.066, 0.20, 0.066), (0, -0.52, 1.14), material("carrot", "#f5862a", 0.6), taper=0.9, around=10, rings=6))
    # a pickaxe in the hand
    parts.append(tube("handle", [(0.84, -0.18, 0.50), (0.84, -0.18, 1.52)], 0.035, WOOD, around=6, steps=2, up=(1, 0, 0)))
    parts.append(tube("pick", [(0.50, -0.18, 1.38), (0.68, -0.18, 1.50), (0.84, -0.18, 1.53), (1.0, -0.18, 1.50), (1.18, -0.18, 1.38)], [0.012, 0.045, 0.06, 0.045, 0.012], COAL, around=6, steps=2, up=(0, 1, 0)))
    finish("Snowman", parts)


def ramp():
    """Exactly the shape of the usual ramp (slide.py): snow on a body of glowing ice."""
    def top(u, v):
        x = (u - 0.5) * 2
        edge = max(0.0, abs(x) - 0.86) / 0.14
        z = 1.1 * v ** 1.5
        return (x * (1.30 + 0.14 * edge + 0.06 * math.sin(v * 9 + x * 3) * edge), v * 4.5, z * (1 - edge * edge) - 0.03 + 0.05 * (1 - edge) * min(1, v * 8))
    surface = sheet("top", top, 24, 18, SNOW)
    parts = [surface]
    stripe = material("stripe", "#ff9a4d", 0.7)
    for y in (0.75, 1.95, 3.15):  # orange arrows say: this way up
        def arrow(u, v, y=y):
            x = (u - 0.5) * 1.9
            along = y + 0.55 * (1 - abs(x) / 0.95) + 0.45 * v
            return (x, along, 1.1 * (along / 4.5) ** 1.5 + 0.045)
        parts.append(sheet("arrow", arrow, 8, 2, stripe))

    def back(u, v):
        x = (u - 0.5) * 2
        return (x * 1.40, 4.5 - 0.10 * math.sin(math.pi * v), 1.12 * v * max(0.0, 1 - max(0.0, abs(x) - 0.86) / 0.14) ** 0.5)
    wall = sheet("back", back, 16, 5, ICE)
    wall.data.flip_normals()
    parts.append(wall)
    for s in (-1, 1):
        parts += [crystal("side", (1.34 * s, 1.7 + i * 0.8, -0.05), (0.35 * s, 0.1, 1), 0.55 + 0.26 * i, 0.17 + 0.02 * i, (GEM, VIOLET)[i % 2]) for i in range(4)]
    finish("Ramp", parts)


def post():
    """A post of the fence with a little warm lantern."""
    parts = [tube("post", [(0, 0, -0.4), (0, 0, 0.86)], 0.115, WOOD, around=8, steps=1, up=(1, 0, 0)), blob("cap", (0.18, 0.18, 0.09), (0, 0, 0.88), SNOW, around=10, rings=5)]
    parts.append(crystal("light", (0, 0, 0.92), (0, 0, 1), 0.36, 0.10, LAMP))
    ring = [(0.13 * math.cos(a), 0.13 * math.sin(a), 0.63) for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)]
    parts.append(tube("ring", ring, 0.055, ROPE, around=5, steps=1, closed=True))
    finish("Post", parts)
    finish("Rope", [tube("rope", [(0, t, 0.63 - 0.24 * 4 * t * (1 - t)) for t in np.linspace(0, 1, 7)], 0.036, ROPE, around=5, steps=1)])


def bat():
    """A little round bat asleep upside down, 0.9 m, hanging from z = 0."""
    fur, wing, light = material("fur", "#8a6fd6", 0.9), material("wing", "#6750b8", 0.8), material("belly", "#cdbdf7", 0.9)
    parts = [blob("body", (0.34, 0.32, 0.38), (0, 0, -0.62), fur, around=16, rings=10), blob("belly", (0.23, 0.10, 0.25), (0, -0.245, -0.56), light, around=12, rings=7)]
    for x in (-1, 1):
        parts.append(tube("leg", [(0.10 * x, 0, 0.06), (0.10 * x, 0, -0.30)], 0.035, wing, around=5, steps=1, up=(1, 0, 0)))
        parts.append(blob("ear", (0.10, 0.05, 0.16), (0.19 * x, -0.02, -1.00), fur, rot=(0, 0.35 * x, 0), around=8, rings=6))
        parts.append(blob("wing", (0.13, 0.27, 0.40), (0.32 * x, -0.02, -0.56), wing, rot=(0, 0.12 * x, 0.25 * x), around=10, rings=8))
        # closed happy eyes
        parts.append(tube("eye", [(0.13 * x - 0.055, -0.305, -0.79), (0.13 * x, -0.312, -0.755), (0.13 * x + 0.055, -0.300, -0.79)], 0.016, COAL, around=5, steps=2))
        parts.append(blob("blush", (0.05, 0.02, 0.032), (0.215 * x, -0.262, -0.72), BLUSH, around=7, rings=5))
    parts.append(tube("smile", [(-0.05, -0.318, -0.68), (0, -0.325, -0.70), (0.05, -0.318, -0.68)][::-1], 0.013, COAL, around=5, steps=2))
    finish("Bat", parts)


def cart():
    """A mine cart full of crystals, 1.5 m long towards +Y, and one metre and a half of its rails."""
    iron, paint = material("iron", "#5b6b8f", 0.4), material("cart", "#e2574c", 0.5)

    def tub(u, v):
        b = 2 * math.pi * (u + 0.125)
        k = max(abs(math.cos(b)), abs(math.sin(b))) ** -0.85
        w = 0.72 + 0.28 * v
        return (0.52 * w * k * math.cos(b), 0.80 * w * k * math.sin(b), 0.28 + 0.62 * v)
    parts = [sheet("tub", tub, 16, 2, paint, closed=True, both=False, flat=True), blob("bed", (0.52, 0.78, 0.12), (0, 0, 0.80), SHADE, around=12, rings=5)]
    rim = [tuple(np.array(tub(i / 12, 1.0))) for i in range(12)]
    parts.append(tube("rim", rim, 0.055, iron, around=6, steps=1, closed=True))
    for x in (-1, 1):
        for y in (-0.42, 0.42):
            parts.append(tube("wheel", [(0.38 * x, y, 0.20), (0.50 * x, y, 0.20)], 0.19, iron, around=12, steps=1))
            parts.append(tube("hub", [(0.49 * x, y, 0.20), (0.53 * x, y, 0.20)], 0.07, LAMP, around=8, steps=1))
    for x, y, long, wide, mat in ((-0.18, -0.30, 0.75, 0.17, GEM), (0.20, -0.18, 0.58, 0.15, VIOLET), (0.0, 0.18, 0.85, 0.19, VIOLET), (-0.22, 0.40, 0.55, 0.14, GEM), (0.24, 0.40, 0.65, 0.15, GEM)):
        parts.append(crystal("gem", (x, y, 0.75), (x * 1.3, y * 0.5, 1), long, wide, mat))
    finish("Cart", parts)
    rails = [tube("rail", [(x, -0.78, 0.0), (x, 0.78, 0.0)], 0.045, iron, around=5, steps=1) for x in (-0.43, 0.43)]
    rails += [blob("sleeper", (0.66, 0.11, 0.05), (0, y, -0.05), WOOD, around=8, rings=4) for y in (-0.5, 0.0, 0.5)]
    finish("Rail", rails)


def narwhal():
    """A friendly narwhal looks out of the water: only the front half, standing up, its face to -Y; the horn glows."""
    skin, light = material("narwhal", "#6fa6e6", 0.6), material("belly2", "#eaf5ff", 0.6)
    parts = [blob("body", (0.62, 0.58, 1.05), (0, 0.05, 0.0), skin, around=20, rings=12), blob("belly", (0.47, 0.30, 0.80), (0, -0.33, -0.10), light, around=16, rings=9)]
    for x in (-1, 1):
        parts.append(blob("eye", (0.070, 0.04, 0.090), (0.27 * x, -0.455, 0.42), COAL, around=9, rings=7))
        parts.append(blob("glint", (0.024, 0.02, 0.028), (0.27 * x - 0.02, -0.492, 0.455), WHITE, around=6, rings=5))
        parts.append(blob("blush", (0.085, 0.03, 0.055), (0.37 * x, -0.435, 0.24), BLUSH, around=8, rings=5))
        parts.append(blob("fin", (0.36, 0.09, 0.17), (0.74 * x, -0.10, 0.10), skin, rot=(0, -0.55 * x, 0), around=10, rings=7))
    parts.append(tube("smile", [(-0.12, -0.590, 0.25), (0, -0.612, 0.20), (0.12, -0.590, 0.25)], 0.018, COAL, around=5, steps=3))

    def horn(u, v):
        a = 2 * math.pi * u + v * 5.0
        r = 0.115 * (1 - v) * (1 + 0.16 * math.cos(3 * (2 * math.pi * u))) + 0.004
        return (r * math.cos(a), -0.22 - 0.25 * v + r * math.sin(a), 0.90 + 1.05 * v)
    parts.append(sheet("horn", horn, 9, 9, LAMP, closed=True))
    finish("Narwhal", parts)
    pool = [blob("water", (1.05, 1.05, 0.06), (0, 0, 0.10), material("water", "#2a8fd0", 0.12), around=20, rings=5)]
    for i in range(12):
        a = 2 * math.pi * i / 12
        pool.append(blob("rim", (0.36, 0.24, 0.20 + 0.04 * (i % 2)), (1.12 * math.cos(a), 1.12 * math.sin(a), 0.06), SNOW if i % 3 else ICE, rot=(0, 0, a + math.pi / 2), around=9, rings=6))
    finish("Pool", pool)


crystals("Crystals", GEM, 1.0, [(0, 0, 0.02, 2.7, 0.46), (0.62, 0.1, 0.34, 1.75, 0.34), (-0.60, 0.05, -0.36, 1.95, 0.36), (0.30, -0.50, 0.22, 1.05, 0.25), (-0.38, -0.52, -0.25, 0.80, 0.22), (1.05, -0.25, 0.62, 0.95, 0.22), (-1.05, -0.2, -0.65, 0.85, 0.21)])
crystals("Violet", VIOLET, 1.0, [(0, 0, -0.10, 2.3, 0.42), (0.55, 0.0, 0.28, 1.55, 0.31), (-0.58, 0.1, -0.42, 1.30, 0.29), (0.12, -0.52, 0.10, 0.75, 0.21), (0.95, -0.25, 0.60, 0.75, 0.20), (-0.75, -0.42, -0.5, 0.60, 0.18)])
for thing in (icicles, shard, stone, front, snowman, ramp, post, bat, cart, narwhal):
    thing()
export("slide/cave")
for o in bpy.data.objects:
    print("model   %s: %d" % (o.name, sum(len(p.vertices) - 2 for p in o.data.polygons)))
