"""Toys of "the last one on the floe", part two: things to pick up, chests, the present under its balloon, gliders, the flying whale, the jellyfish to
jump on, barrels and crates (pictures: docs/references/floe_things.jpg and floe_drop.jpg). Part one with the shapes: floe_toys.py.
Usage: tools/blender/build.sh "floe_toys_2.py [name ...]" """
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from floe_kit import build  # noqa: E402
from floe_toys import (AMBER, BLACK, BLUE, BROWN, DEEPRED, GOLD, LIGHTOAK, OAK, ORANGE, RED, STEEL, TAU, WHITE, YELLOW, ahead, aside,  # noqa: E402
                       ball, brick, even, fin, finish, glass, ring, skin, spin)
from shapes import _object, _outwards, blob, linear, sheet, tube  # noqa: E402
from slide_kit import M, ROPE, SNOW, box, put, turned  # noqa: E402

ICE, PALEICE, DEEPICE = ("ice", "#8fd0ec"), ("paleice", "#c4ecfa"), ("deepice", "#5fa9d2")
PLANK, PLANK2, INSIDE = ("plank", "#b0703e"), ("plank2", "#8f552c"), ("inside", "#5a3420")
IRON = ("iron", "#5d6573")
COIN = ("glowcoin", "#ffd23e")


# --- to pick up ---

def cocoa():
    """The red mug, chocolate and marshmallows on top."""
    parts = [spin([(RED, [(0.0, 0.0), (0.15, 0.005), (0.215, 0.06), (0.25, 0.16), (0.26, 0.42)]), (WHITE, [(0.262, 0.42), (0.272, 0.435), (0.262, 0.455), (0.235, 0.455), (0.228, 0.40)]),
                   (("cocoa", "#7a4426"), [(0.228, 0.402), (0.12, 0.415), (0.0, 0.415)])], 18)]
    parts.append(tube("ear", [(0.235, 0, 0.35), (0.35, 0, 0.375), (0.42, 0, 0.29), (0.39, 0, 0.17), (0.28, 0, 0.12), (0.22, 0, 0.12)], [0.036, 0.036, 0.038, 0.036, 0.034, 0.03], M(RED), around=8, steps=2, up=(0, 1, 0)))
    for i, (x, y, t) in enumerate([(-0.11, -0.05, 0.3), (0.06, -0.11, 0.9), (0.10, 0.06, 0.1), (-0.03, 0.10, 0.6), (-0.01, -0.01, 1.2)]):
        parts.append(brick((0.085, 0.085, 0.075), (x, y, 0.44), WHITE, 0.013, turn=t, tilt=0.25 * (i % 2)))
    steam = ("glowsteam", "#eef6ff")
    for x, high in ((-0.07, 0.14), (0.06, 0.19)):
        parts.append(tube("steam", [(x, 0.03, 0.47), (x + 0.03, 0.03, 0.47 + high * 0.33), (x - 0.02, 0.03, 0.47 + high * 0.66), (x + 0.01, 0.03, 0.47 + high)], [0.004, 0.016, 0.014, 0.003], M(steam), around=5, steps=2, up=(0, 1, 0)))
    return finish("cocoa", parts)


def shield():
    """The round bottle with a bubble drink: glowing blue in clear glass, a cork and a cord."""
    bright, deep = ("glowaqua", "#6ff0ea"), ("glowblue", "#4aa8ff")
    parts = [spin([(deep, [(0.0, 0.03), (0.12, 0.04), (0.19, 0.10), (0.215, 0.18)]), (bright, [(0.215, 0.18), (0.208, 0.25), (0.18, 0.305), (0.0, 0.31)])], 16),
             spin([(("cork", "#c8925a"), [(0.0, 0.46), (0.055, 0.46), (0.06, 0.56), (0.075, 0.57), (0.08, 0.645), (0.065, 0.66), (0.0, 0.66)])], 11),
             spin([(PALEICE, [(0.075, 0.525), (0.10, 0.53), (0.105, 0.555), (0.095, 0.575), (0.07, 0.575)])], 14),
             spin([(("cord", "#3f7fc4"), [(0.07, 0.445), (0.10, 0.45), (0.105, 0.47), (0.10, 0.49), (0.07, 0.495)])], 12),
             spin([(PALEICE, [(0.0, 0.0), (0.12, 0.0), (0.135, 0.02), (0.12, 0.045)])], 14)]
    for a, b in (((0.09, -0.05, 0.47), (0.19, -0.09, 0.40)), ((0.09, -0.05, 0.47), (0.13, -0.13, 0.36))):
        parts.append(tube("cord", [a, ((a[0] + b[0]) / 2 + 0.02, (a[1] + b[1]) / 2 - 0.02, a[2] - 0.01), b], 0.014, M(("cord", "#3f7fc4")), around=5, steps=2))
    for x, y, z, r in ((0.08, -0.20, 0.13, 0.035), (-0.09, -0.195, 0.20, 0.024), (0.10, -0.175, 0.23, 0.018), (-0.17, 0.12, 0.16, 0.03), (0.12, 0.17, 0.20, 0.024)):
        parts.append(ball(r, (x, y, z), ("glowfoam", "#f2ffff"), 7, 4))
    obj = finish("shield", parts)
    return glass(obj, [spin([(WHITE, [(0.10, 0.015), (0.19, 0.05), (0.245, 0.12), (0.26, 0.20), (0.24, 0.29), (0.18, 0.365), (0.09, 0.415), (0.075, 0.45), (0.075, 0.54)])], 16)], "Bottle", "#c9f0ff", 0.30)


def basket():
    """A wicker basket full of snowballs."""
    dark = ("wicker", "#a8702f")
    parts = [spin([(BROWN, [(0.0, 0.0), (0.17, 0.0), (0.185, 0.03)])], 16)]
    # weaving: the rows bulge, every other one the other way round
    def point(u, v):
        r = 0.185 + 0.10 * v ** 0.8
        z = 0.02 + 0.22 * v
        k = round(v * 4)
        return ((r + 0.012 * (1 if (round(u * 16) + k) % 2 else -1)) * math.cos(TAU * u), (r + 0.012 * (1 if (round(u * 16) + k) % 2 else -1)) * math.sin(TAU * u), z)
    parts.append(sheet("wicker", point, 16, 4, M(("straw", "#d79a4c")), closed=True, flat=True))
    for z, r, t in ((0.085, 0.222, 0.017), (0.165, 0.262, 0.017)):
        parts.append(put(ring(r, t, dark, 16, 4), (0, 0, z)))
    parts.append(put(ring(0.292, 0.036, ("rim", "#e2a857"), 16, 6), (0, 0, 0.25)))
    parts.append(tube("handle", [(0.285 * math.cos(a), 0, 0.26 + 0.40 * math.sin(a)) for a in [math.pi * i / 8 for i in range(9)]], 0.028, M(("rim", "#e2a857")), around=6, steps=1, up=(0, 1, 0)))
    for s in (-1, 1):
        parts.append(blob("knot", (0.045, 0.05, 0.055), (0.285 * s, 0, 0.28), M(dark), around=7, rings=5))
    for r, n, z in ((0.185, 7, 0.27), (0.095, 3, 0.385), (0.0, 1, 0.47)):
        for i in range(n):
            a = TAU * i / n + 0.4
            parts.append(ball(0.092, (r * math.cos(a), r * math.sin(a), z), SNOW, 8, 5))
    return finish("basket", parts)


# --- chests and crates ---

def lid(parts, open_=False):
    """The round lid of the chest with its hinge at (0, 0, 0): the lid goes to -Y."""
    w, d = 0.60, 0.80
    around = lambda r, n: [(-d / 2 - (d / 2 + r) * math.cos(math.pi * i / n), 0.40 * math.sin(math.pi * i / n) + r * math.sin(math.pi * i / n)) for i in range(n + 1)]  # noqa: E731
    arch = around(0.0, 8)
    for i in range(8):  # planks over the arch
        (y1, z1), (y2, z2) = arch[i], arch[i + 1]
        verts = [(-w, y1, z1), (w, y1, z1), (w, y2, z2), (-w, y2, z2)]
        parts.append(_object("plank", verts, [(0, 1, 2, 3)], M(PLANK if i % 2 else PLANK2)))
        if open_:
            inner = [(x, -d / 2 + (y + d / 2) * 0.90, z * 0.90) for x, y, z in verts]
            parts.append(_object("inner", inner, [(3, 2, 1, 0)], M(INSIDE)))
    for s in (-1, 1):
        side = [(w * 0.99 * s, y, z) for y, z in arch]
        parts.append(_object("side", side, [tuple(range(9)) if s < 0 else tuple(range(8, -1, -1))], M(PLANK)))
        if open_:
            parts.append(_object("side", [(x * 0.95, y, z) for x, y, z in side], [tuple(range(9)) if s > 0 else tuple(range(8, -1, -1))], M(INSIDE)))
        edge = around(0.03, 8)
        parts.append(tube("hoop", [(0.575 * s, y, z) for y, z in edge], 0.055, M(ICE), around=6, steps=1, up=(1, 0, 0), wide=1.45))
        for i in (2, 4, 6):
            y, z = around(0.075, 8)[i]
            parts.append(ball(0.028, (0.575 * s, y, z), PALEICE, 6, 4))
        for y in (0.0, -d):
            parts.append(brick((0.17, 0.12, 0.17), (0.57 * s, y, 0.05), PALEICE, 0.04))
    for y in (0.0, -d):
        parts.append(brick((1.10, 0.075, 0.085), (0, y, 0.035), ICE, 0.02))
    parts.append(brick((0.22, 0.06, 0.24), (0, -d - 0.045, 0.02), GOLD, 0.03))
    return parts


def chest_box(parts):
    w, d, _h = 0.60, 0.40, 0.44
    for i in range(3):
        z = 0.06 + 0.13 * i + 0.065
        what = PLANK if i % 2 else PLANK2
        for s in (-1, 1):
            parts.append(board((1.14, 0.134), (0, (d - 0.006 - 0.004 * (i % 2)) * s, z), what, 0 if s < 0 else math.pi))
            parts.append(board((0.76, 0.134), ((w - 0.006 - 0.004 * (i % 2)) * s, 0, z), what, math.pi / 2 * s))
    for x in (-1, 1):
        for y in (-1, 1):
            parts.append(box((0.10, 0.10, 0.44), (0.57 * x, 0.37 * y, 0.22), ICE))
            parts.append(brick((0.19, 0.19, 0.15), (0.57 * x, 0.37 * y, 0.055), PALEICE, 0.05))
            parts.append(brick((0.17, 0.17, 0.09), (0.57 * x, 0.37 * y, 0.415), PALEICE, 0.035))
            for dx, dy, long_ in ((0.055, 0.0, 0.17), (-0.02, 0.0, 0.10), (0.0, 0.055, 0.13)):  # icicles
                parts.append(put(spin([(PALEICE, [(0.0, -long_), (0.032, 0.0)])], 5), ((0.57 + 0.045 - dx) * x, (0.37 + 0.045 - dy) * y, 0.38)))
        parts.append(box((0.07, 0.76, 0.07), (0.585 * x, 0, 0.415), ICE))
        parts.append(box((0.07, 0.76, 0.07), (0.585 * x, 0, 0.035), ICE))
        parts.append(tube("handle", [(0.61 * x, -0.12, 0.27), (0.665 * x, -0.09, 0.19), (0.67 * x, 0.09, 0.19), (0.61 * x, 0.12, 0.27)], 0.022, M(GOLD), around=5, steps=2, up=(1, 0, 0)))
    for y in (-1, 1):
        parts.append(box((1.10, 0.07, 0.07), (0, 0.385 * y, 0.415), ICE))
        parts.append(box((1.10, 0.07, 0.07), (0, 0.385 * y, 0.035), ICE))
    return parts


def keyhole(parts, y, z):
    parts.append(ahead(spin([(BLACK, [(0.032, 0.0), (0.030, 0.008), (0.0, 0.010)])], 9), (0, y, z)))
    parts.append(brick((0.028, 0.012, 0.075), (0, y - 0.002, z - 0.045), BLACK, 0.005))


def chest():
    parts = chest_box([])
    parts += [put(p, (0, 0.40, 0.45)) for p in lid([])]
    # a golden fish as the padlock
    parts.append(tube("shackle", [(-0.045, -0.48, 0.32), (-0.045, -0.485, 0.42), (0.0, -0.49, 0.455), (0.045, -0.485, 0.42), (0.045, -0.48, 0.32)], 0.018, M(DEEPICE), around=5, steps=2, up=(0, 1, 0)))
    parts.append(blob("fish", (0.115, 0.045, 0.075), (-0.015, -0.485, 0.27), M(YELLOW), around=11, rings=7))
    parts.append(fin([(0.17, -0.485, 0.34), (0.15, -0.485, 0.27), (0.17, -0.485, 0.20)], [(0.085, -0.485, 0.285), (0.085, -0.485, 0.27), (0.085, -0.485, 0.255)], YELLOW, 0.022))
    parts.append(ball(0.014, (-0.075, -0.522, 0.29), BLACK, 6, 4))
    return finish("chest", parts, dirt=0.15)


def chest_open():
    """The lid thrown back, coins that shine by themselves."""
    parts = chest_box([])
    parts += [put(p, (0, 0.41, 0.47), 0, 1, -1.15) for p in lid([], True)]
    parts.append(brick((0.20, 0.05, 0.22), (0, -0.435, 0.31), GOLD, 0.03))
    keyhole(parts, -0.46, 0.33)
    for z in (0.36,):
        parts.append(put(_heap(1.06, 0.70, 0.22), (0, 0, z)))
    rng = random.Random(4)
    for i in range(17):
        x, y = rng.uniform(-0.45, 0.45), rng.uniform(-0.28, 0.27)
        z = 0.425 + 0.21 * math.cos(x * 2.6) * math.cos(y * 4.0)
        parts.append(put(spin([(("glowrim", "#ffe98f"), [(0.0, -0.014), (0.078, -0.014), (0.078, 0.014), (0.056, 0.017)]), (COIN if i % 3 else ("glowdeep", "#ffb52a"), [(0.056, 0.012), (0.0, 0.012)])], 8), (x, y, z), rng.uniform(0, 6), 1.0, rng.uniform(-0.35, 0.35)))
    for x, y, what in ((-0.33, -0.14, ("glowgem", "#b8f2ff")), (0.31, -0.02, ("glowruby", "#ff7d9c"))):
        parts.append(put(spin([(what, [(0.0, -0.07), (0.075, 0.02), (0.05, 0.06), (0.0, 0.062)])], 6), (x, y, 0.60), 0.4, 1.0, 0.3))
    return finish("chest_open", parts, dirt=0.15)


def _heap(wide, deep, tall):
    return sheet("heap", lambda u, v: ((u - 0.5) * wide, (v - 0.5) * deep, tall * math.sin(math.pi * u) * math.sin(math.pi * v)), 6, 4, M(("glowheap", "#ee9a1e")))


def board(size, at, what, turn=0.0):
    """One flat board of a wall, seen from the front of the turned place."""
    x, z = size[0] / 2, size[1] / 2
    return put(_object("board", [(-x, 0, -z), (x, 0, -z), (x, 0, z), (-x, 0, z)], [(0, 1, 2, 3)], M(what)), at, turn)


def crate_body(parts, half, high, planks, bottom=0.0):
    """A wooden crate: planks on all sides, a frame and a slanting board."""
    step = 2 * half / planks
    for i in range(planks):
        x = -half + step * (i + 0.5)
        what = PLANK if i % 2 else ("plank3", "#b87a45")
        for s in (-1, 1):
            deep = half - 0.05 - 0.004 * (i % 2)
            parts.append(board((step * 1.06, high + bottom), (x, deep * s, (high - bottom) / 2), what, 0 if s < 0 else math.pi))
            parts.append(board((step * 1.06, high + bottom), (deep * s, x, (high - bottom) / 2), what, math.pi / 2 * s))
        top = board((step, 2 * half - 0.06), (0, 0, 0), what)
        parts.append(put(top, (x, 0, high - 0.03), 0, 1, -math.pi / 2))
    frame = ("frame", "#cf9256")
    b = 0.13
    for s in (-1, 1):
        for t in (-1, 1):
            parts.append(brick((b, b, high + bottom), ((half - b / 2) * s, (half - b / 2) * t, (high - bottom) / 2), frame, 0.022))
        for z in (b / 2, high - b / 2):
            parts.append(brick((2 * half - b, b * 0.75, b), (0, (half - b * 0.375) * s, z), frame, 0.02))
            parts.append(brick((b * 0.75, 2 * half - b, b), ((half - b * 0.375) * s, 0, z), frame, 0.02))
        long_ = math.hypot(2 * half - 2 * b, high - 2 * b) + 0.06
        lean = math.atan2(high - 2 * b, 2 * half - 2 * b)
        parts.append(brick((long_, b * 0.5, b), (0, (half - b * 0.30) * s, high / 2), frame, 0.02, roll=-lean * s))
        parts.append(brick((b * 0.5, long_, b), ((half - b * 0.30) * s, 0, high / 2), frame, 0.02, tilt=lean * s))
    return parts


def snow_cap(wide, deep, z, tall, around=16):
    """Soft snow lying on a square thing, hanging a little over its edge."""
    def point(u, v):
        a = TAU * u
        c, s = math.cos(a), math.sin(a)
        k = 1.0 / (abs(c) ** 5 + abs(s) ** 5) ** 0.2
        edge = [(1.0, -0.35 + 0.30 * math.sin(3 * a + 1) * math.sin(2 * a)), (1.07, 0.25), (0.90, 0.80), (0.5, 1.0), (0.0, 1.05)][round(v * 4)]
        return (wide * k * c * edge[0], deep * k * s * edge[0], z + tall * edge[1])
    return sheet("snow", point, around, 4, M(SNOW), closed=True)


def crate():
    parts = crate_body([], 0.6, 1.08, 4, 0.4)
    parts.append(snow_cap(0.56, 0.56, 1.06, 0.13))
    return finish("crate", parts, dirt=0.2)


def crate_gift():
    """The present that comes down on the balloon: a crate with a red ribbon and a big bow."""
    parts = crate_body([], 0.62, 1.12, 5)
    for turn in (0, math.pi / 2):
        for s in (-1, 1):
            parts.append(put(brick((0.20, 0.035, 1.16), (0, 0.635 * s, 0.57), RED, 0.012), turn=turn))
        parts.append(put(brick((0.20, 1.30, 0.035), (0, 0, 1.145), RED, 0.012), turn=turn))
    for s in (-1, 1):
        for y in (-1, 1):  # bows in front and behind
            loop = [(0.0, -0.66 * 1, 0.92), (0.13 * s, -0.74, 1.05), (0.30 * s, -0.75, 1.07), (0.34 * s, -0.73, 0.93), (0.20 * s, -0.70, 0.86), (0.0, -0.66, 0.92)]
            parts.append(tube("bow", [(x, q * -y, z) for x, q, z in loop], [0.03, 0.06, 0.075, 0.075, 0.055, 0.03], M(("bow", "#ff5a52")), around=6, steps=2, up=(0, 0, 1), wide=0.65))
            parts.append(tube("tail", [(0.02 * s, -0.67 * -y, 0.90), (0.12 * s, -0.70 * -y, 0.76), (0.17 * s, -0.68 * -y, 0.62)], [0.04, 0.05, 0.06], M(RED), around=6, steps=2, up=(0, 1, 0), wide=0.9))
    for y in (-1, 1):
        parts.append(ball(0.08, (0, 0.70 * y, 0.92), DEEPRED, 9, 6))
    return finish("crate_gift", parts)


def drop_shape(wide, low, high, pinch=0.16):
    """A balloon round Z between low and high: round above, narrow below."""
    def point(u, v):
        t = math.pi * v
        r = wide * (math.sin(t) ** (0.9 if v > 0.5 else 1.0)) * (1 - 0.30 * (1 - v) ** 2) + pinch * (1 - v) ** 6
        if v == 1.0:
            r = 0.0
        return (r * math.cos(TAU * u), r * math.sin(TAU * u), low + (high - low) * (0.5 - 0.5 * math.cos(t)))
    return point


def balloon_big():
    """A striped balloon with a net of ropes that come together where the crate is tied."""
    point = drop_shape(0.93, 0.62, 2.55)
    blue = ("sky", "#3fa6dc")
    parts = [skin(point, even([YELLOW, blue, RED, YELLOW, blue, RED, blue, RED][:6] + [YELLOW, blue, RED][:3], 2), 11)]
    parts.append(put(spin([(RED, [(0.13, 0.0), (0.17, 0.02), (0.16, 0.11), (0.10, 0.13)])], 12), (0, 0, 0.55)))
    parts.append(put(spin([(YELLOW, [(0.20, -0.02), (0.17, 0.03), (0.0, 0.045)])], 12), (0, 0, 2.53)))
    v = 0.43
    spots = []
    for i in range(24):
        x, y, z = point(i / 24, v)
        k = 1.025
        spots.append((x * k, y * k, z + 0.05 * abs(math.sin(math.pi * i / 4)) * -1 + 0.03))
    parts.append(tube("rope", spots, 0.022, M(ROPE), around=4, steps=1, closed=True))
    for i in range(6):
        x, y, z = spots[i * 4]
        parts.append(ball(0.04, (x, y, z), ROPE, 6, 4))
        a = math.atan2(y, x)
        c, s = math.cos(a), math.sin(a)
        parts.append(tube("rope", [(x, y, z), (0.52 * c, 0.52 * s, 0.80), (0.21 * c, 0.21 * s, 0.28)], 0.018, M(ROPE), around=4, steps=2))
    parts.append(put(ring(0.22, 0.026, ROPE, 12, 5), (0, 0, 0.28)))
    for x in (-1, 1):
        for y in (-1, 1):
            parts.append(tube("rope", [(0.15 * x, 0.15 * y, 0.28), (0.55 * x, 0.55 * y, -0.02)], 0.022, M(ROPE), around=4, steps=1))
    return finish("balloon_big", parts)


# --- gliders ---

def umbrella():
    """Red and white, held in the right wing: the stick stands beside the head."""
    side, top = -0.56, 1.12
    n = 8

    def dome(inner):
        def point(u, v):
            r = 1.0 * math.sin(v * 1.35) / math.sin(1.35)
            z = 0.46 * (math.cos(v * 1.35) - math.cos(1.35)) / (1 - math.cos(1.35))
            k = abs(math.sin(math.pi * u * n))  # the cloth hangs between the ribs
            r *= 1 - 0.07 * k * v * v
            z += 0.07 * k * v ** 3 - (0.02 if inner else 0.0)
            return (r * math.cos(TAU * u), r * math.sin(TAU * u), z)
        return point
    parts = [skin(dome(False), even([RED, WHITE] * 4, 3), 5)]
    under = skin(dome(True), even([("redin", "#c93a3c"), ("whitein", "#dfe3f2")] * 4, 2), 3)
    under.data.flip_normals()
    parts.append(under)
    for i in range(n):
        a = TAU * i / n
        parts.append(ball(0.028, (math.cos(a), math.sin(a), 0.0), BROWN, 6, 4))
    for p in parts:
        put(p, (0, 0, top - 0.46))
    parts = [put(p, (side * 0.40, 0, 0)) for p in parts]
    x = side * 0.40
    parts.append(tube("stick", [(side, -0.02, -0.16), (side * 0.9, -0.01, 0.10), (x, 0, top - 0.02)], 0.026, M(("stick", "#5d6478")), around=6, steps=2))
    parts.append(put(spin([(("stick", "#5d6478"), [(0.04, 0.0), (0.03, 0.05), (0.018, 0.16), (0.0, 0.17)])], 7), (x, 0, top - 0.02)))
    parts.append(tube("hook", [(side, -0.02, -0.10), (side, -0.02, -0.28), (side, -0.05, -0.38), (side, -0.13, -0.40), (side, -0.18, -0.32)], 0.036, M(BROWN), around=7, steps=2, up=(1, 0, 0)))
    return finish("umbrella", parts)


def balloons():
    """A bunch of eight, their strings meet in the wing."""
    random.Random(2)
    colors = [RED, YELLOW, ("sky", "#45b0ee"), ("leaf", "#5fc95a"), ORANGE, ("pink", "#ff7fb0"), BLUE, YELLOW]
    spots = [(-0.40, -0.18, 1.16), (0.36, -0.28, 1.12), (0.02, -0.36, 1.42), (-0.62, 0.12, 1.50), (0.62, 0.08, 1.48), (-0.18, 0.34, 1.28), (0.28, 0.30, 1.66), (-0.22, 0.02, 1.86)]
    parts = []
    for (x, y, z), what in zip(spots, colors):
        lean = (x * 0.35, y * 0.35)
        shape = spin([(what, [(0.0, -0.36), (0.045, -0.36), (0.02, -0.315), (0.13, -0.22), (0.225, -0.09), (0.262, 0.05), (0.235, 0.19), (0.15, 0.285), (0.0, 0.325)])], 11)
        parts.append(put(shape, (x, y, z), 0, 1, -lean[1], lean[0]))
        parts.append(blob("shine", (0.03, 0.02, 0.06), (x - 0.10, y - 0.215, z + 0.14), M(WHITE), rot=(-0.5, 0.35, 0), around=6, rings=4))
        x0, y0 = x - 0.35 * lean[0], y - 0.35 * lean[1]
        parts.append(tube("string", [(x0, y0, z - 0.34), (x0 * 0.45, y0 * 0.45, (z - 0.34) * 0.5), (0, 0, 0.0)], 0.007, M(("string", "#f4f0e8")), around=3, steps=2))
    parts.append(tube("ends", [(0, 0, 0.02), (0.02, -0.02, -0.10), (-0.03, 0, -0.20)], [0.02, 0.016, 0.006], M(("string", "#f4f0e8")), around=5, steps=2))
    return finish("balloons", parts, moves=lambda p: max(0.0, (p.z - 0.5) / 1.8) * 0.5)


def paper_wings():
    """Wings of folded paper on wooden ribs with a little tail, two loops of leather for the wings of the penguin."""
    paper, fold, belt = ("paper", "#f7ecd2"), ("fold", "#e3cfa4"), ("belt", "#a5642f")
    z0 = 0.60
    parts = []

    def wing(s):
        # folds across the wing: high and low lines
        n = 5
        front, back = [], []
        for i in range(n + 1):
            t = i / n
            x = (0.06 + 0.98 * t) * s
            z = z0 + 0.16 * t + (0.045 if i % 2 else 0.0)
            front.append((x, -0.36 + 0.12 * t, z))
            back.append((x, 0.36 - 0.14 * t, z - 0.06))
        return front, back
    for s in (-1, 1):
        front, back = wing(s)
        for i in range(5):
            quad = [front[i], front[i + 1], back[i + 1], back[i]]
            if s < 0:
                quad.reverse()
            what = paper if i % 2 else fold
            parts.append(_object("paper", quad, [(0, 1, 2, 3)], M(what)))
            parts.append(_object("paper", [(x, y, z - 0.02) for x, y, z in quad], [(3, 2, 1, 0)], M(what)))
        parts.append(tube("rib", [front[0], front[2], front[5]], 0.026, M(OAK), around=5, steps=2))
        parts.append(tube("rib", [back[0], back[2], back[5]], 0.018, M(OAK), around=5, steps=2))
        parts.append(tube("tip", [(front[5][0], front[5][1] - 0.01, front[5][2]), (back[5][0], back[5][1], back[5][2])], 0.022, M(RED), around=5, steps=1))
        for t in (2, 4):  # leather round the wing
            f, b = front[t], back[t]
            parts.append(tube("strap", [(f[0], f[1] - 0.03, f[2]), (f[0], 0, (f[2] + b[2]) / 2 + 0.03), (b[0], b[1] + 0.03, b[2]), (b[0], 0, (f[2] + b[2]) / 2 - 0.04)], 0.02, M(belt), around=5, steps=1, closed=True, up=(1, 0, 0), wide=1.8))
        parts.append(tube("loop", [(0.30 * s, -0.12, z0 + 0.02), (0.42 * s, -0.10, 0.22), (0.36 * s, -0.04, 0.0), (0.28 * s, 0.02, 0.20), (0.26 * s, 0.05, z0)], 0.028, M(belt), around=5, steps=2, up=(0, 1, 0), wide=1.5))
    parts.append(tube("spine", [(0, -0.52, z0 + 0.0), (0, 0.1, z0 - 0.02), (0, 0.80, z0 + 0.06)], [0.05, 0.045, 0.028], M(OAK), around=7, steps=2))
    parts.append(ahead(spin([(RED, [(0.0, -0.06), (0.06, -0.05), (0.07, 0.0), (0.045, 0.06), (0.0, 0.08)])], 9), (0, -0.52, z0)))
    for s in (-1, 1):
        parts.append(fin([(0.36 * s, 0.66, z0 + 0.09), (0.36 * s, 0.86, z0 + 0.09)], [(0.0, 0.56, z0 + 0.05), (0.0, 0.84, z0 + 0.05)], paper, 0.014, 0.9))
    parts.append(fin([(0, 0.70, z0 + 0.38), (0, 0.88, z0 + 0.36)], [(0, 0.54, z0 + 0.06), (0, 0.84, z0 + 0.06)], RED, 0.016, 0.9))
    return finish("paper_wings", parts)


# --- on the island ---

def jelly():
    """The jellyfish to jump on: a ring of soft pillows in pearly colours, a glowing skin, curly arms, a steel frame."""
    n = 12
    pinks = [("p%d" % i, c) for i, c in enumerate(["#ffb3cf", "#f7a8dc", "#d8aef5", "#b4bcfb", "#97d4f7", "#a5ecee"])]
    colors = pinks + pinks[::-1]
    big, high = 1.05, 0.62
    parts = []

    def pillow(k):
        def point(u, v):
            t = v * 2 - 1
            r = 0.26 * (1 - abs(t) ** 4 * 0.38)
            a = TAU * (k + 0.5 + t * 0.5) / n
            b = TAU * u
            q = big + r * math.cos(b)
            return (q * math.cos(a), q * math.sin(a), high + 0.92 * r * math.sin(b))
        return point
    for k in range(n):
        parts.append(sheet("pillow", pillow(k), 8, 6, M(colors[k]), closed=True))
        a = TAU * (k + 0.42) / n
        q = big - 0.05
        parts.append(blob("shine", (0.028, 0.085, 0.018), (q * math.cos(a), q * math.sin(a), high + 0.232), M(("glowpearl", "#ffffff")), rot=(0, 0, a), around=6, rings=3))
    # the skin: pink in the middle, blue at the edge, shining by itself
    parts.append(spin([(("glowskin", "#fffffe"), [(0.88, 0.61), (0.70, 0.665), (0.48, 0.70), (0.24, 0.725), (0.0, 0.73)])], 20))

    def pearl(p, c):
        if min(c[:3]) < 0.985 or abs(p.z - 0.67) > 0.063 or math.hypot(p.x, p.y) > 0.89 or math.hypot((p.x + 0.28) / 0.21, (p.y + 0.30) / 0.21) < 1 and p.z > 0.7105 + 0.0 and abs(math.hypot(p.x, p.y) - 0.24) > 0.01 and abs(math.hypot(p.x, p.y) - 0.48) > 0.01:
            return c
        r_ = math.hypot(p.x, p.y) / 0.88
        pink, lilac, sky = linear("#ff9fd6"), linear("#c4b0ff"), linear("#8fd0ff")
        a, b, t = (pink, lilac, r_ / 0.6) if r_ < 0.6 else (lilac, sky, (r_ - 0.6) / 0.4)
        return [a[k] + (b[k] - a[k]) * min(1.0, t) for k in range(3)]
    parts.append(blob("gleam", (0.20, 0.06, 0.012), (-0.28, -0.30, 0.722), M(("glowpearl", "#ffffff")), rot=(0, 0, -0.5), around=9, rings=3))
    for k in range(9):  # arms
        a = TAU * (k + 0.3) / 9
        c, s = math.cos(a), math.sin(a)
        curl = 0.16 * (1 if k % 2 else -1)
        path = [(1.12, 0.0, 0.46), (1.24, 0.02, 0.32), (1.25, curl * 0.4, 0.16), (1.33, curl, 0.05), (1.45, curl * 1.3, 0.09)]
        parts.append(tube("arm", [(r * c - w * s, r * s + w * c, z) for r, w, z in path], [0.075, 0.07, 0.062, 0.052, 0.035], M(colors[(k * 5) % 12]), around=5, steps=2))
    steel = ("frame", "#8794ad")
    parts.append(put(ring(1.02, 0.045, steel, 20, 5), (0, 0, 0.07)))
    for k in range(8):
        a = TAU * (k + 0.5) / 8
        c, s = math.cos(a), math.sin(a)
        parts.append(tube("leg", [(1.03 * c, 1.03 * s, -0.35), (1.03 * c, 1.03 * s, 0.10), (1.0 * c, 1.0 * s, 0.50)], 0.038, M(steel), around=5, steps=1, up=(-s, c, 0)))
    parts.append(spin([(("dark", "#6b6a94"), [(0.97, 0.0), (0.92, 0.55)])], 16))
    return finish("jelly", parts, tint=pearl, moves=lambda p: 0.35 if p.z < 0.3 and math.hypot(p.x, p.y) > 1.15 else 0.0)


def staves(profile, count, colors, columns=1):
    """The wooden wall of a barrel round Z, closed at the ends elsewhere."""
    def point(u, v):
        x = v * (len(profile) - 1)
        i = min(int(x), len(profile) - 2)
        r = profile[i][0] + (profile[i + 1][0] - profile[i][0]) * (x - i)
        z = profile[i][1] + (profile[i + 1][1] - profile[i][1]) * (x - i)
        return (r * math.cos(TAU * u), r * math.sin(TAU * u), z)
    return skin(point, even([colors[i % len(colors)] for i in range(count)], columns), len(profile) - 1)


def barrel():
    """A standing barrel, half in the snow, a cap of snow on top."""
    parts = [staves([(0.40, -0.30), (0.50, 0.12), (0.555, 0.50), (0.50, 0.90), (0.46, 1.02)], 12, [PLANK, ("plank3", "#b87a45")])]
    parts.append(spin([(BROWN, [(0.46, 1.02), (0.41, 1.02), (0.41, 0.97), (0.0, 0.97)])], 12))
    for z, r in ((0.20, 0.525), (0.78, 0.535)):
        parts.append(spin([(IRON, [(r - 0.015, z - 0.055), (r + 0.018, z - 0.045), (r + 0.018, z + 0.045), (r - 0.015, z + 0.055)])], 14))
    parts.append(turned([(0.46, 1.00), (0.50, 1.05), (0.43, 1.13), (0.24, 1.18), (0.0, 1.19)], SNOW, 16, 0.10, 4))
    return finish("barrel", parts, dirt=0.25)


def big_barrel():
    """A huge barrel lying on its side, open in front: a place to hide in. Snow on its back."""
    c = 0.99
    half = 1.26
    outer = [(0.98, -half), (1.075, -0.65), (1.105, 0.0), (1.075, 0.65), (0.98, half)]
    parts = [ahead(staves(outer, 18, [PLANK, ("plank3", "#b87a45"), PLANK2]), (0, 0, c))]
    # the edge of the wood and the dark inside, one can walk in
    parts.append(ahead(spin([(LIGHTOAK, [(0.98, half), (0.965, half + 0.03), (0.87, half + 0.03), (0.86, half)]), (("in1", "#8a5430"), [(0.86, half), (0.93, 0.5)]), (INSIDE, [(0.93, 0.5), (0.93, -0.6), (0.88, -1.08)]), (("in2", "#472919"), [(0.88, -1.08), (0.0, -1.08)])], 18), (0, 0, c)))
    parts.append(put(spin([(PLANK2, [(0.0, 0.0), (0.98, 0.0)])], 18), (0, half, c), 0, 1, math.pi / 2))
    for y in (-0.72, 0.72):
        parts.append(ahead(spin([(IRON, [(1.05, -0.10), (1.10, -0.09), (1.10, 0.09), (1.05, 0.10)])], 20), (0, y, c)))
        for i in range(6):
            a = TAU * (i + 0.5) / 6
            parts.append(ball(0.04, (1.10 * math.cos(a), y, c + 1.10 * math.sin(a)), STEEL, 6, 3))

    def snow(u, v):  # lies on the back
        a = (u - 0.5) * 2.0
        y = -1.18 + 2.36 * v
        edge = max(abs(u - 0.5) * 2, abs(v - 0.5) * 2)
        r = 1.09 + 0.16 * (1 - edge ** 4) - 0.05 * (edge > 0.99) - 0.05 * abs(v - 0.5)
        a *= 1 + 0.18 * math.sin(v * 9)
        return (r * math.sin(a), y, c + r * math.cos(a))
    parts.append(sheet("snow", snow, 9, 8, M(SNOW)))
    for s in (-1, 1):  # drifts that hold it
        parts.append(blob("drift", (0.36, 1.22, 0.36), (1.10 * s, 0.05, 0.0), M(SNOW), around=12, rings=6))
        parts.append(blob("drift", (0.40, 0.42, 0.24), (1.02 * s, -1.0, -0.02), M(SNOW), around=10, rings=6))
    parts.append(blob("drift", (0.8, 0.30, 0.35), (0, 1.46, 0.0), M(SNOW), around=10, rings=5))
    return finish("big_barrel", parts, dirt=0.1)


def whale():
    """The flying whale: a smiling blue whale carrying a wooden ship on ropes, flags along its sides, propellers behind."""
    blue, back, cream, groove = ("whale", "#4d8fd0"), ("back", "#3c78ba"), ("cream", "#fff0d4"), ("groove", "#ead3ab")
    long_ = 14.6
    nose = -7.6

    def radius(v):
        if v < 0.32:
            return 2.75 * math.sin(math.pi / 2 * v / 0.32) ** 0.50
        return 2.75 * (1.0 - 0.90 * ((v - 0.32) / 0.68) ** 1.45)

    def middle(v):  # the tail rises
        return 1.9 * max(0.0, (v - 0.45) / 0.55) ** 1.8

    def body(u, v):
        r = radius(v)
        a = TAU * u
        high = 0.92 if math.sin(a) > 0 else 0.90
        return (r * 1.02 * math.cos(a), nose + long_ * v, middle(v) + r * high * math.sin(a))

    def border(v):  # where the belly begins: the mouth in front, lower towards the tail
        smile = 0.035 * math.sin(min(1.0, v / 0.30) * math.pi) * -1
        return 0.015 + smile - 0.02 + 0.10 * max(0.0, v - 0.30) / 0.7 * -1

    left = lambda v: 0.5 - border(v)  # noqa: E731
    right = lambda v: 1.0 + border(v)  # noqa: E731
    stripes = [(lambda v: border(v), 0.16, 3, blue), (0.16, 0.34, 4, back), (0.34, left, 3, blue)]
    count = 9
    for i in range(count):
        a = lambda v, i=i: left(v) + (right(v) - left(v)) * i / count  # noqa: E731
        b = lambda v, i=i: left(v) + (right(v) - left(v)) * (i + 1) / count  # noqa: E731
        stripes.append((a, b, 1, cream if i % 2 == 0 else groove))
    parts = [skin(body, stripes, 18)]

    def on(u, v, out_=1.0):
        x, y, z = body(u, v)
        m = middle(v)
        return (x * out_, y, m + (z - m) * out_)
    navy = ("mouth", "#2c5a92")
    for s in (0, 1):  # the smile, eyes, cheeks
        side = -1 if s else 1
        line = []
        for i in range(8):
            v = 0.012 + 0.24 * i / 7
            u = border(v) if not s else left(v)
            line.append(on(u, v, 1.005))
        x, y, z = line[-1]
        line.append((x, y + 0.35, z + 0.42))
        parts.append(tube("smile", line, [0.04] + [0.075] * 7 + [0.03], M(navy), around=5, steps=1))
        u = 0.055 if not s else 0.445
        x, y, z = on(u, 0.20, 0.99)
        parts.append(blob("white", (0.24, 0.50, 0.56), (x, y, z), M(WHITE), rot=(0, 0, 0.28 * side), around=12, rings=8))
        parts.append(blob("pupil", (0.16, 0.30, 0.38), (x + 0.15 * side, y - 0.10, z), M(BLACK), rot=(0, 0, 0.28 * side), around=10, rings=7))
        parts.append(ball(0.12, (x + 0.27 * side, y - 0.22, z + 0.16), WHITE, 7, 5))
        x, y, z = on(0.015 if not s else 0.485, 0.285, 1.0)
        parts.append(blob("cheek", (0.07, 0.46, 0.27), (x, y, z), M(("blush", "#ff9d9d")), around=10, rings=5))
        x, y, z = on(0.10 if not s else 0.40, 0.20, 1.02)
        parts.append(tube("brow", [(x + 0.02 * side, y - 0.38, z + 0.10), (x, y, z + 0.24), (x, y + 0.35, z + 0.12)], 0.055, M(navy), around=4, steps=2))
        # flippers
        root = [(2.35 * side, -2.7, -1.25), (2.45 * side, -2.0, -1.2), (2.35 * side, -1.2, -1.25)]
        edge = [(3.9 * side, -1.6, -2.15), (4.9 * side, -0.4, -2.65), (4.2 * side, -0.15, -2.35)]
        parts.append(_plate(root, [(3.2 * side, -2.5, -1.55), (3.5 * side, -1.5, -1.75), (3.1 * side, -0.75, -1.65)], edge, blue, 0.26))
    # the tail
    x, y, z = on(0.25, 1.0, 0.0)
    for side in (-1, 1):
        parts.append(_plate([(0.0, y - 0.6, z), (0.0, y + 0.1, z + 0.05), (0.0, y + 0.55, z + 0.05)], [(1.2 * side, y + 0.0, z + 0.35), (1.3 * side, y + 0.65, z + 0.35), (1.1 * side, y + 1.15, z + 0.35)],
                            [(2.5 * side, y + 1.0, z + 0.85), (2.85 * side, y + 1.5, z + 1.0), (2.45 * side, y + 1.75, z + 0.9)], blue, 0.24))
    parts.append(fin([(0, 2.6, 3.0), (0, 3.4, 3.1), (0, 3.7, 2.4)], [(0, 1.5, 2.05), (0, 2.7, 1.8), (0, 3.7, 1.7)], back, 0.20))
    rng = random.Random(5)
    for i in range(16):  # light freckles on the back
        u, v = rng.uniform(0.07, 0.43), rng.uniform(0.10, 0.75)
        x, y, z = on(u, v, 1.0)
        r = rng.uniform(0.10, 0.24)
        a = TAU * u
        parts.append(put(spin([(("freckle", "#8dbdec"), [(1.0, 0.0), (0.6, 0.035), (0.0, 0.05)])], 7), (x, y, z), 0, (r, r * 1.3, 1.0), 0, math.pi / 2 - a))
    # ropes over the back down to the ship
    deck = -4.0
    for v in (0.27, 0.62):
        rope = []
        for i in range(11):
            u = 0.25 + (i / 10 - 0.5) * 0.52
            rope.append(on(u, v, 1.03))
        y = rope[0][1]
        w = 1.45 if v < 0.5 else 1.5
        rope = [(w, y, deck - 0.1)] + rope + [(-w, y, deck - 0.1)]
        parts.append(tube("rope", rope, 0.10, M(ROPE), around=5, steps=1, up=(0, 1, 0)))
        for s in (-1, 1):
            parts.append(ball(0.20, (rope[1 if s > 0 else -2][0], y, rope[1][2] - 0.12), AMBER, 7, 5))
            parts.append(ball(0.17, (w * s, y, deck + 0.05), AMBER, 7, 5))
    # flags between the ropes along both sides
    colors = [RED, YELLOW, ("sky", "#5fc4e8")]
    for s in (0, 1):
        side = -1 if s else 1
        line = []
        for i in range(15):
            t = i / 14
            v = 0.27 + 0.35 * t
            u = 0.10 - 0.07 * 4 * t * (1 - t)
            line.append(on(u if not s else 0.5 - u, v, 1.05))
        parts.append(tube("line", line, 0.045, M(WHITE), around=4, steps=1))
        for i in range(7):
            a, b = line[i * 2], line[i * 2 + 2]
            m = line[i * 2 + 1]
            low = (m[0] + 0.12 * side, m[1], m[2] - 0.78)
            a = tuple(a[k] + (m[k] - a[k]) * 0.12 for k in range(3))
            b = tuple(b[k] + (m[k] - b[k]) * 0.12 for k in range(3))
            parts.append(_object("flag", [a, b, low, a, b, low], [(0, 1, 2), (5, 4, 3)], M(colors[i % 3])))
    parts += _ship(deck)
    obj = finish("whale", parts)
    layer = obj.data.color_attributes.active_color
    for v in obj.data.vertices:  # the belly is mostly seen from below: keep it as light as cream
        c = layer.data[v.index].color
        if v.co.z > -3.2 and v.normal.z < 0.3 and c[3] < 0.1 and c[0] > 0.45 and c[1] > 0.4 and c[2] > 0.25:
            up = 0.5 + 0.5 * v.normal.z
            layer.data[v.index].color = (min(1.0, c[0] * (1.55 - 0.5 * up)), min(1.0, c[1] * (1.35 - 0.3 * up)), c[2], c[3])
    return obj


def _plate(root, middle, edge, what, thick):
    """A thick soft flipper from three rows of three points: root, middle, tip."""
    rows = [(root, thick), (middle, thick * 0.85), (edge, thick * 0.35)]
    verts, faces = [], []
    for row, t in rows:
        for k, p in enumerate(row):
            verts.append((p[0], p[1], p[2] + (t if k == 1 else 0.0)))
        for k, p in enumerate(row):
            verts.append((p[0], p[1], p[2] - (t if k == 1 else 0.0)))
    # 0 1 2 above, 3 4 5 below; the edges of both share their place
    for j in range(2):
        a, b = j * 6, j * 6 + 6
        for i in range(2):
            faces.append([a + i, a + i + 1, b + i + 1, b + i])
            faces.append([a + 3 + i, b + 3 + i, b + 4 + i, a + 4 + i])
    faces.append([12, 13, 14, 17, 16, 15])
    # welded, so that the light runs softly over the edge
    same = {}
    index = []
    for i, p in enumerate(verts):
        key = tuple(round(c, 4) for c in p)
        index.append(same.setdefault(key, i))
    clean = []
    for f in faces:
        g = []
        for i in f:
            if index[i] not in g:
                g.append(index[i])
        if len(g) > 2:
            clean.append(g)
    used = sorted({i for f in clean for i in f})
    new = {i: k for k, i in enumerate(used)}
    verts = [verts[i] for i in used]
    clean = [[new[i] for i in f] for f in clean]
    return _object("flipper", verts, _outwards(verts, clean), M(what))


def _ship(deck):
    """The wooden ship under the whale: the hull, a railing, round windows, a hatch with penguins, lanterns, two propellers."""
    parts = []
    front, back = -4.6, 4.4

    def wide(t):
        return 1.75 * (min(1.0, t / 0.35)) ** 0.55 * (1 - 0.18 * max(0.0, t - 0.6) / 0.4) if t > 0 else 0.0

    def rim(t):
        return deck + 0.55 * (1 - min(1.0, t / 0.35)) ** 2 + 0.75 * max(0.0, min(1.0, (t - 0.62) / 0.08))

    def hull(u, v):  # u along, v from one rim under the keel to the other
        a = math.pi * v
        w = wide(u)
        deep = 1.95 * (0.55 + 0.45 * min(1.0, u / 0.3)) * (1 - 0.25 * max(0.0, u - 0.7) / 0.3)
        k = math.sin(a) ** 0.75
        x = w * math.copysign(abs(math.cos(a)) ** 0.6, math.cos(a))
        y = front + (back - front) * u + 0.9 * k * (1 - u) ** 3
        return (x, y, rim(u) - deep * k)
    n = 8
    for j in range(n):  # planks
        what = PLANK if j % 2 else ("plank3", "#b87a45")
        part = sheet("hull", lambda u, v, j=j: hull(u, (j + v) / n), 10, 1, M(what))
        part.data.flip_normals()
        parts.append(part)
    parts.append(_object("stern", [hull(1.0, i / 8) for i in range(9)], [tuple(range(8, -1, -1))], M(PLANK2)))
    floor = [(wide(i / 8) * 0.97 * s, front + (back - front) * i / 8, deck - 0.12) for s in (-1, 1) for i in range(9)]
    parts.append(_object("deck", floor, [(i, 9 + i, 10 + i, i + 1) for i in range(8)], M(LIGHTOAK)))
    edge = [hull(i / 10, 0.0) for i in range(11)]
    for s in (-1, 1):
        parts.append(tube("edge", [(x * s, y, z) for x, y, z in edge], 0.12, M(BROWN), around=5, steps=1))
        rail = [(x * s, y, z + 0.55) for x, y, z in edge[1:]]
        parts.append(tube("rail", rail, 0.065, M(OAK), around=5, steps=1))
        for k in range(1, 11):
            x, y, z = edge[k]
            parts.append(box((0.10, 0.10, 0.50), (x * s, y, z + 0.28), OAK))
        for y, r in ((-1.9, 0.33), (-0.7, 0.33), (3.2, 0.30)):  # windows that shine
            u = (y - front) / (back - front)
            x = [c * k for c, k in zip(hull(u, 0.19), (0.95, 1, 1))]
            parts.append(aside(spin([(GOLD, [(r + 0.02, -0.12), (r + 0.10, 0.02), (r + 0.06, 0.09), (r, 0.09)]), (("glowglass", "#aee4ff"), [(r, 0.05), (0.0, 0.08)])], 11), (x[0] * s, y, x[2]), s > 0))
        # the open hatch with somebody waving
        y = 1.5
        x = hull((y - front) / (back - front), 0.22)
        parts.append(box((0.16, 1.45, 1.35), (x[0] * s, y, x[2]), LIGHTOAK))
        parts.append(box((0.10, 1.15, 1.10), ((x[0] + 0.06) * s, y, x[2] - 0.03), INSIDE))
        parts.append(brick((1.05, 1.15, 0.10), ((x[0] + 0.55) * s, y, x[2] - 0.72), OAK, 0.03, roll=0.14 * s))
        parts += [put(p, ((x[0] + 0.45) * s, y + 0.05, x[2] - 0.64), math.pi / 2 * s, 0.95) for p in _penguin(RED if s > 0 else BLUE)]
        # lanterns
        for y in (-3.3,):
            x = hull((y - front) / (back - front), 0.08)
            parts.append(put(spin([(IRON, [(0.0, -0.36), (0.16, -0.34), (0.17, -0.28)]), (("glowwarm", "#ffdf8c"), [(0.15, -0.28), (0.18, 0.05)]), (IRON, [(0.24, 0.05), (0.10, 0.22), (0.0, 0.24)])], 7), ((x[0] + 0.32) * s, y, x[2] - 0.25)))
            parts.append(tube("arm", [(x[0] * s, y, x[2] + 0.15), ((x[0] + 0.32) * s, y, x[2] + 0.12), ((x[0] + 0.32) * s, y, x[2] - 0.05)], 0.045, M(IRON), around=4, steps=1, up=(0, 1, 0)))
    # the bowsprit
    parts.append(tube("nose", [(0, front + 0.7, deck + 0.15), (0, front - 1.6, deck + 0.95)], [0.22, 0.15], M(OAK), around=8, steps=1))
    parts.append(ball(0.22, (0, front - 1.62, deck + 0.96), GOLD, 8, 5))
    # the cabin at the back
    parts.append(brick((2.1, 1.7, 1.25), (0, 3.2, deck + 0.5), PLANK2, 0.10))
    parts.append(brick((2.45, 2.0, 0.22), (0, 3.2, deck + 1.18), RED, 0.09))
    parts.append(brick((0.8, 0.08, 0.95), (0, 2.33, deck + 0.40), LIGHTOAK, 0.04))
    # propellers
    for x, z, size in ((-1.15, deck + 0.75, 1.0), (1.15, deck + 0.75, 1.0)):
        parts.append(tube("axle", [(x * 0.8, back - 0.6, z - 0.3), (x, back + 0.3, z), (x, back + 0.85, z)], [0.17, 0.14, 0.13], M(OAK), around=7, steps=2))
        hub = spin([(IRON, [(0.0, -0.25), (0.20, -0.22), (0.24, 0.05)]), (GOLD, [(0.24, 0.05), (0.18, 0.20), (0.0, 0.28)])], 9)
        parts.append(put(hub, (x, back + 0.95, z), 0, 1, -math.pi / 2))
        for k in range(4):
            a = TAU * k / 4 + (0.4 if x > 0 else 0.0)
            blade = blob("blade", (0.26, 0.055, 0.62), (0, 0, 0.72), M(YELLOW), rot=(0, 0, 0.45), around=6, rings=4)
            parts.append(put(blade, (x, back + 1.0, z), 0, 1, 0, a))
    return parts


def _penguin(scarf):
    """A tiny passenger, wings up, its front to -Y."""
    coat, belly = ("coat", "#3b4058"), ("belly", "#ffffff")
    parts = [spin([(coat, [(0.0, 0.0), (0.30, 0.10), (0.33, 0.32), (0.25, 0.56), (0.25, 0.74), (0.15, 0.90), (0.0, 0.94)])], 9),
             blob("belly", (0.25, 0.14, 0.25), (0, -0.20, 0.32), M(belly), around=7, rings=5), blob("face", (0.19, 0.10, 0.13), (0, -0.175, 0.71), M(belly), around=7, rings=5),
             blob("beak", (0.06, 0.11, 0.045), (0, -0.30, 0.68), M(ORANGE), around=5, rings=3), spin([(scarf, [(0.25, 0.50), (0.31, 0.55), (0.24, 0.61)])], 9)]
    for s in (-1, 1):
        parts.append(blob("eye", (0.035, 0.02, 0.05), (0.09 * s, -0.265, 0.76), M(BLACK), around=5, rings=3))
        parts.append(blob("wing", (0.055, 0.09, 0.22), (0.40 * s, -0.02, 0.62), M(coat), rot=(0, 0.75 * s, 0), around=5, rings=4))
        parts.append(blob("foot", (0.10, 0.15, 0.04), (0.13 * s, -0.16, 0.03), M(ORANGE), around=5, rings=3))
    return parts


if __name__ == "__main__":
    build({"cocoa": cocoa, "shield": shield, "basket": basket, "chest": chest, "chest_open": chest_open, "crate_gift": crate_gift, "balloon_big": balloon_big,
           "umbrella": umbrella, "balloons": balloons, "paper_wings": paper_wings, "whale": whale, "jelly": jelly, "big_barrel": big_barrel, "barrel": barrel, "crate": crate})
