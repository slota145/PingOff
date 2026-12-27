"""Machines of the factory of inventions (docs/references/factory_machines.jpg, factory_hall.jpg): assets/models/factory/{snow,fish,wood,ore,ball,press,spring,can,lab,
cream,feathers,bubbles}.glb. Each stands on 2 x 2 tiles with its origin in the middle, front = +z.
Nodes: Body stands still; SpinX_*, SpinY_*, SpinZ_* turn round their axis, RockX_*, RockZ_* swing a little, PumpY_* go up and down, Lamp_* shine and blink.
The drill of ore is a child of its boom. Usage: tools/blender/build.sh "factory_machines.py [name ...]" """
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from factory_goods import basis, eye, feather, fish_picture, fish_shape, swirl  # noqa: E402
from factory_parts import (A, CREAM, GOLD, GOLD_DARK, GOLD_LIGHT, NONE, RUBBER, SHADE, SKIN, SNOW, SNOW_DARK, STEEL, STEEL_DARK, STEEL_LIGHT, TAU, WOOD, WOOD_DARK, WOOD_LIGHT, Heap, aim, around_,  # noqa: E402,F401
                           ball, beam, lin, lump, main, mix, pin, place, put, rbox, rope, rot, round_end, save, slab, soft_box, spun)
from kart_soft import smooth  # noqa: E402

GLOW = "glow_both"
X, Y, Z = aim((0, 0, 0), (1, 0, 0)), NONE, aim((0, 0, 0), (0, 0, 1), (0, -1, 0))  # what is turned round y lies along this axis
RED, YELLOW, GREEN, BLUE = "#ff5a4e", "#ffd23e", "#7fe05a", "#5cc8ff"


# --- things that many machines have ---

def base(color, light=CREAM, dark=None, w=1.9):
    """The coloured plate with nine tiles."""
    dark = mix(color, "#2b3350", 0.22) if dark is None else dark
    h = rbox((w, 0.06, w), (0, 0.03, 0), color, 0.015, low=dark, top=dark)
    s = w / 3
    for i in range(3):
        for k in range(3):
            c = color if (i + k) % 2 == 0 else light
            q = s / 2 - 0.008
            x, z = (i - 1) * s, (k - 1) * s
            put(h, [(x + a * q, 0.066, z + b * q) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], [lin(c)] * 4, normals=[(0, 1, 0)] * 4, shade=0)
    return h


def heap_of(h, at, size, color=SNOW, dark="#a9cdee", seed=3, around=9, rings=4, rough=0.09):
    h.set(lump((size[0], size[2], size[1]), color, dark, seed, around, rings, rough, kind=SKIN, low=0.0), at)


def gear(h, at, r, color, dark, teeth=8, deep=0.06, turn=NONE, hole=STEEL_DARK, bevel=0.012):
    """A chubby gear in the plane x-y."""
    p = []
    for i in range(teeth):
        a = TAU * i / teeth
        for d, q in ((-0.30, 0.78), (-0.19, 1.0), (0.19, 1.0), (0.30, 0.78)):
            p.append((q * r * math.cos(a + d * TAU / teeth), q * r * math.sin(a + d * TAU / teeth)))
    slab(p, deep, at, color, bevel, turn, dark, h, hard=20)
    q = A(at) + A(turn) @ (0, 0, deep / 2)
    pin(q, q + A(turn) @ (0, 0, 0.03), r * 0.34, hole, 9, STEEL_LIGHT if hole == STEEL_DARK else hole, h, 0.01)


def bolt(h, at, way, r=0.03, color=STEEL_LIGHT):
    w = A(way, float) / np.linalg.norm(way)
    spun([(r, 0, STEEL_DARK), (r * 0.72, 0.016, color), (0, 0.02, color)], 7, at, aim((0, 0, 0), w, (0.02, 1, 0.03) if abs(w[1]) < 0.9 else (0, 0, 1)), h, hard=80)


def hopper(h, at, w, high, color, light, dark, fill, low=None, narrow=0.55, square=True):
    """A funnel with a thick rim and a heap in it; at = the middle of its foot."""
    x, y, z = at
    r = w / 2 ** 0.5 if square else w / 2
    n = 4 if square else 14
    turn = rot(math.pi / 4) if square else NONE
    k = 1 / math.cos(math.pi / 4) * 0.5 * 2 ** 0.5
    spun([(r * narrow, 0, dark), (r * 0.92, high * 0.72, color), (r * 1.02, high * 0.74, light), (r * 1.02, high * 0.96, light), (r * 0.98, high, light), (r * 0.84, high, light), (r * 0.80, high * 0.96, dark), (r * 0.62, high * 0.6, dark)], n, at, turn, h, hard=20 if square else 40)
    heap_of(h, (x, y + high * 0.72, z), (w * 0.38 * k, high * 0.42, w * 0.38 * k), fill, low or mix(fill, "#5d7fb0", 0.35), 4, 9, 3, 0.12)


def lamp(at, color, r=0.07, high=0.15, way=(0, 1, 0)):
    """The glass of a lamp (glow); its origin at its foot."""
    light = mix(color, "#ffffff", 0.55)
    return spun([(r, 0, color), (r, high * 0.55, mix(color, "#ffffff", 0.15)), (r * 0.72, high * 0.86, light), (0, high, light)], 9, turn=aim((0, 0, 0), way, (0, 0, 1) if abs(way[2]) < 0.9 else (0, 1, 0)), hard=80, kind=GLOW), at


def socket(h, at, r=0.09, way=(0, 1, 0), color=STEEL):
    spun([(r, -0.05, STEEL_DARK), (r, 0.0, color), (r * 0.85, 0.02, STEEL_LIGHT), (0, 0.021, STEEL_LIGHT)], 9, at, aim((0, 0, 0), way, (0, 0, 1) if abs(way[2]) < 0.9 else (0, 1, 0)), h)


def dial(h, at, r, turn=Z, rim=GOLD):
    """A gauge that looks along the axis of turn; returns its needle as a heap in the plane x-y."""
    spun([(r, -0.02, mix(rim, "#7a4a10", 0.3)), (r, 0.035, rim), (r * 0.84, 0.05, mix(rim, "#ffffff", 0.35)), (r * 0.80, 0.03, "#dfe5ee"), (r * 0.80, 0.03, "#fffdf5"), (0, 0.03, "#fffdf5")], 14, at, turn, h)
    for i in range(7):
        a = -2.0 + 4.0 * i / 6
        e = [A(at) + A(turn) @ (q * math.sin(a + d), 0.034, -q * math.cos(a + d)) for q, d in ((r * 0.58, -0.08), (r * 0.58, 0.08), (r * 0.74, 0.08), (r * 0.74, -0.08))]
        put(h, e, [(0, 1, 2, 3)], [lin("#4a5160" if i < 5 else "#e2463c")] * 4, normals=[A(turn) @ (0, 1, 0)] * 4, shade=0)
    k = Heap()
    slab([(-0.10 * r, -0.10 * r), (0.10 * r, -0.10 * r), (0.03 * r, 0.62 * r), (-0.03 * r, 0.62 * r)], 0.012, (0, 0, 0), "#e2463c", 0, h=k, back=False)
    pin((0, 0, 0), (0, 0, 0.016), 0.13 * r, STEEL_DARK, 7, h=k)
    return k


def tracks(h, x, z, long, color, light, wide=0.22, r=0.15):
    """A caterpillar track along x."""
    n = 5
    p = round_end(r, long / 2 - r, r, -math.pi / 2, math.pi / 2, n) + round_end(r, -long / 2 + r, r, math.pi / 2, 1.5 * math.pi, n)
    slab(p, wide, (x, 0.06, z), "#39404e", 0.025, h=h, side="#4a5262")
    for i in range(6):  # ribs above
        q = x - long / 2 + r + (long - 2 * r) * i / 5
        put(h, [(q + a * 0.022, 0.065 + 2 * r, z + b * (wide / 2 - 0.02)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], [lin("#262b36")] * 4, normals=[(0, 1, 0)] * 4, shade=0)
    for s in (1 if z > 0 else -1, ):
        q = z + s * wide / 2
        slab(soft_box(long - 1.35 * r, r * 1.05, r * 0.45, 2), 0.04, (x, 0.06 + r, q), color, 0.012, h=h)
        for k in (-1, 1):
            pin((x + k * (long / 2 - r), 0.06 + r, q - s * 0.01), (x + k * (long / 2 - r), 0.06 + r, q + s * 0.045), r * 0.66, color, 10, light, h, 0.012)
            pin((x + k * (long / 2 - r), 0.06 + r, q + s * 0.04), (x + k * (long / 2 - r), 0.06 + r, q + s * 0.06), r * 0.26, STEEL_DARK, 7, STEEL_LIGHT, h)


def joint(h, at, r, wide, color, light):
    x, y, z = at
    pin((x, y, z - wide / 2), (x, y, z + wide / 2), r, color, 10, light, h, 0.0, True)
    pin((x, y, z + wide / 2 - 0.01), (x, y, z + wide / 2 + 0.02), r * 0.5, STEEL_DARK, 7, STEEL, h)


def girder(h, a, b, w0, w1, deep, color, light, dark, steps=4):
    """A strong arm from a to b in the plane x-y, wide at a and narrow at b, with a hollow in its side."""
    a, b = A(a, float), A(b, float)
    long = np.linalg.norm((b - a)[:2])
    r = aim(a, b)
    p = round_end(w0 / 2, 0, 0, math.pi * 1.05, math.pi * 1.95, steps) + round_end(w1 / 2, 0, long, 0.05, math.pi - 0.05, steps)
    slab(p, deep, a, color, 0.022, r, light, h)
    q = [(w0 * 0.24, w0 * 0.7), (w1 * 0.24, long - w1 * 0.8), (-w1 * 0.24, long - w1 * 0.8), (-w0 * 0.24, w0 * 0.7)]
    put(h, [a + r @ (x, y, deep / 2 + 0.003) for x, y in q], [(0, 1, 2, 3)], [lin(dark)] * 4, normals=[r @ (0, 0, 1)] * 4, shade=0)


def piston(h, a, b, r, color):
    a, b = A(a, float), A(b, float)
    m = a + (b - a) * 0.55
    pin(a, m, r, color, 8, h=h, bevel=0.008, both=True)
    pin(m, b, r * 0.55, STEEL_LIGHT, 7, h=h)


def digger(h, color, light, dark, glass, side, fill, low=None):
    """The body of a digger that looks to side (-1 = left): tracks, engine, cab, hopper. Returns where its boom begins."""
    s = side
    for z in (-0.42, 0.38):
        tracks(h, -s * 0.28, z, 1.12, color, light)
    rbox((0.62, 0.14, 0.62), (-s * 0.28, 0.32, -0.02), dark, 0.03, h=h)
    pin((-s * 0.28, 0.36, -0.02), (-s * 0.28, 0.44, -0.02), 0.27, STEEL_DARK, 12, h=h)
    rbox((0.98, 0.16, 0.84), (-s * 0.32, 0.50, -0.02), color, 0.04, h=h, low=dark, bottom=True)
    rbox((0.56, 0.44, 0.80), (-s * 0.52, 0.78, -0.02), color, 0.07, h=h, top=light)  # the engine
    # the cab, its front leans back
    p = [(0.0, 0.0), (0.44, 0.0), (0.44, 0.20), (0.33, 0.55), (0.28, 0.60), (0.03, 0.60), (0.0, 0.57)]
    slab([(-s * 0.27 + s * x, y) for x, y in p], 0.44, (0, 0.56, 0.21), color, 0.035, h=h, side=light)
    w = [(0.06, 0.24), (0.20, 0.24), (0.20, 0.50), (0.06, 0.50)]
    q = [(0.235, 0.24), (0.38, 0.24), (0.295, 0.50), (0.235, 0.50)]
    for win in (w, q):
        put(h, [(-s * 0.27 + s * x, 0.56 + y, 0.434) for x, y in win], [(0, 1, 2, 3)], [lin(glass)] * 2 + [mix(glass, "#ffffff", 0.6)] * 2, normals=[(0, 0, 1)] * 4, shade=0)
    nn = A((s * 0.35, 0.11, 0)) / 0.367
    v = [A((-s * 0.27 + s * x, 0.56 + y, z)) + nn * 0.004 for x, y, z in ((0.425, 0.25, 0.05), (0.425, 0.25, 0.37), (0.34, 0.52, 0.37), (0.34, 0.52, 0.05))]
    put(h, v, [(0, 1, 2, 3)], [lin(glass)] * 2 + [mix(glass, "#ffffff", 0.6)] * 2, normals=[(s * 0.95, 0.3, 0)] * 4, shade=0)
    hopper(h, (-s * 0.52, 0.99, -0.06), 0.56, 0.36, color, light, dark, fill, low, 0.5)
    joint(h, (s * 0.10, 0.70, -0.24), 0.13, 0.24, dark, color)
    return s * 0.10, 0.70


def snow():
    c, light, dark = "#f8992e", "#ffb957", "#cf7016"
    h, boom, g1, g2 = base("#f6a23c"), Heap(), Heap(), Heap()
    digger(h, c, light, dark, "#8fcfe8", -1, SNOW)
    # the origin of the boom is its foot; everything moves with it
    foot = A((-0.10, 0.70, -0.24))
    girder(boom, (0, 0, 0), (-0.16, 0.86, 0), 0.24, 0.20, 0.17, c, light, dark)
    girder(boom, (-0.16, 0.86, 0), (-0.50, 1.10, 0), 0.20, 0.18, 0.15, c, light, dark)
    girder(boom, (-0.50, 1.10, 0), (-0.60, 0.36, 0), 0.20, 0.13, 0.15, c, light, dark)
    for at, r in (((-0.16, 0.86, 0), 0.10), ((-0.50, 1.10, 0), 0.10), ((-0.60, 0.36, 0), 0.075)):
        joint(boom, at, r, 0.21, c, light)
    piston(boom, (-0.08, 1.00, 0), (-0.40, 1.24, 0), 0.035, c)
    piston(boom, (0.10, 0.08, 0.10), (0.02, 0.70, 0.10), 0.04, c)
    piston(boom, (-0.68, 0.98, 0), (-0.70, 0.46, 0), 0.04, c)
    # the bucket: open to the right and below
    p = [(-0.16, 0.10), (0.06, 0.12), (0.12, 0.05), (0.10, -0.30), (0.02, -0.24), (-0.16, -0.27), (-0.24, -0.10), (-0.23, 0.02)]
    slab([(1.12 * x, 1.12 * y) for x, y in p], 0.52, (-0.62, 0.22, 0.06), "#ffb13b", 0.045, h=boom, side="#ffc35c")
    for k in range(4):
        rbox((0.05, 0.10, 0.06), (-0.51, -0.12, -0.12 + 0.12 * k), STEEL_LIGHT, 0.015, rot(0, 0, 0.1), h=boom, bottom=True)
    for g, at, r in ((g1, (0.62, 0.88, 0.40), 0.16), (g2, (0.42, 0.73, 0.40), 0.11)):
        gear(g, (0, 0, 0), r, STEEL, STEEL_DARK, 8, 0.05)
    # snow
    heap_of(h, (-0.60, 0.06, 0.04), (0.34, 0.40, 0.52), seed=5, around=12, rings=5, rough=0.12)
    heap_of(h, (-0.42, 0.06, 0.52), (0.44, 0.20, 0.33), seed=8, around=11)
    heap_of(h, (-0.72, 0.06, -0.48), (0.22, 0.22, 0.34), seed=9)
    heap_of(h, (0.12, 0.06, 0.78), (0.13, 0.09, 0.10), seed=2, around=7, rings=3)
    save("snow", {"Body": h, "RockZ_a": (boom, tuple(foot)), "SpinZ_a": (g1, (0.62, 0.88, 0.405)), "SpinZ_b": (g2, (0.40, 0.73, 0.415))})


def ore():
    c, light, dark = "#8a63c0", "#ac88dd", "#5f4193"
    h, boom, drill = base("#9a7cc8", "#d9d2ea"), Heap(), Heap()
    digger(h, c, light, dark, "#8fdcee", 1, "#a9afbf", "#5e6476")
    foot = A((0.10, 0.70, -0.24))
    girder(boom, (0, 0, 0), (0.16, 0.86, 0), 0.24, 0.20, 0.17, c, light, dark)
    girder(boom, (0.16, 0.86, 0), (0.50, 1.10, 0), 0.20, 0.18, 0.15, c, light, dark)
    girder(boom, (0.50, 1.10, 0), (0.56, 0.50, 0), 0.20, 0.14, 0.15, c, light, dark)
    for at, r in (((0.16, 0.86, 0), 0.10), ((0.50, 1.10, 0), 0.10), ((0.56, 0.50, 0), 0.08)):
        joint(boom, at, r, 0.21, c, light)
    piston(boom, (0.08, 1.00, 0), (0.40, 1.24, 0), 0.035, c)
    piston(boom, (-0.10, 0.08, 0.10), (-0.02, 0.70, 0.10), 0.04, c)
    piston(boom, (0.68, 0.98, 0), (0.67, 0.56, 0), 0.04, c)
    pin((0.56, 0.36, 0), (0.56, 0.48, 0), 0.10, dark, 10, light, boom, 0.015, True)
    # the drill hangs from its origin
    spun([(0.0, -0.66, STEEL_LIGHT), (0.10, -0.40, STEEL), (0.13, -0.14, STEEL), (0.13, -0.14, STEEL_LIGHT), (0.21, -0.12, STEEL_LIGHT), (0.21, 0.02, STEEL), (0.18, 0.05, STEEL_LIGHT), (0, 0.05, STEEL)], 12, h=drill)
    n, turns = 30, 3.2
    pts = [((0.045 + 0.125 * t) * math.sin(TAU * turns * t), -0.60 + 0.46 * t, (0.045 + 0.125 * t) * math.cos(TAU * turns * t)) for t in np.linspace(0, 1, n)]
    rope(pts, 0.035, lambda t: mix(STEEL_LIGHT, STEEL_DARK, 0.4 * t), 3, drill)
    rnd = random.Random(4)
    for k in range(14):  # stones
        a, d = TAU * k * 0.382, 0.05 + 0.33 * math.sqrt(k / 14)
        r = rnd.uniform(0.09, 0.15) * (1.15 - 0.9 * d)
        x, z = 0.59 + d * math.sin(a) * 0.80, 0.10 + d * math.cos(a) * 1.35
        c0 = mix("#b7bccb", "#eef1f7", rnd.random())
        h.set(lump((r, r * 0.9, r * 1.1), c0, "#6b7186", k, 6, 3, 0.16, True, SKIN, 0.0), (x, 0.06 + 0.11 * max(0, 1 - d / 0.22), z))
    for x, z, r in ((0.40, 0.72, 0.07), (0.80, 0.76, 0.08), (0.62, 0.80, 0.05)):
        h.set(lump((r, r, r), "#5aa7f0", "#2f58c0", 3, 6, 3, 0.1, True, SKIN, 0.0), (x, 0.06, z))
    save("ore", {"Body": h, "RockZ_a": (boom, tuple(foot)), "SpinY_a": (drill, tuple(foot + (0.56, 0.32, 0)), "RockZ_a")})


def fish():
    teal, light, dark = "#3bb8ac", "#74d8c8", "#248880"
    ice, ice_dark = "#d9f1fb", "#9fd2ea"
    h, rod, crank = Heap(), Heap(), Heap()
    # ice with a hole
    rbox((1.9, 0.07, 1.9), (0, 0.035, 0), ice_dark, 0.02, h=h, top="#8cc6e4", low="#7ab8dc")
    n, (cx, cz), r = 24, (-0.36, 0.26), 0.44
    v, c, f = [], [], []
    for i in range(n):
        a = TAU * i / n
        q = r * (1 + 0.05 * math.sin(3 * a + 1) + 0.03 * math.sin(7 * a))
        e = A((math.sin(a), math.cos(a)))
        k = min((0.93 - np.sign(e) * A((cx, cz))) / np.maximum(np.abs(e), 1e-6))
        for t, y, col in ((k, 0.074, ice), (1.12 * q, 0.078, "#eefaff"), (q, 0.076, "#ffffff"), (q * 0.93, 0.074, "#2f86b8")):
            v.append((cx + e[0] * t, y, cz + e[1] * t))
            c.append(lin(col))
    for i in range(n):
        j = (i + 1) % n
        f += [(4 * i + k, 4 * j + k, 4 * j + k + 1, 4 * i + k + 1) for k in range(3)]
    f.append(tuple(4 * i + 3 for i in range(n)))
    put(h, v, f, A(c), normals=[(0, 1, 0)] * len(v), shade=0)
    v = [(cx + math.copysign(0.931, a), 0.0741, cz) for a in ()]
    for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):  # the corners that the rays round the hole leave out
        put(h, [(sx * 0.93, 0.0725, sz * 0.93), (sx * 0.93, 0.0725, sz * 0.2), (sx * 0.2, 0.0725, sz * 0.93)], [(0, 1, 2)], [lin(ice)] * 3, normals=[(0, 1, 0)] * 3, shade=0)
    for q, col in ((0.30, "#4aa9d6"), (0.27, "#2b7db0"), (0.13, "#5cb8e0"), (0.105, "#2b7db0")):
        put(h, [(cx + 0.02 + q * math.sin(TAU * i / 16), 0.080 + 0.001 * (0.3 - q) * 20, cz + q * math.cos(TAU * i / 16)) for i in range(16)], [tuple(range(16))], [lin(col)] * 16, normals=[(0, 1, 0)] * 16, shade=0)
    for p in (((0.10, 0.75), (0.24, 0.62), (0.40, 0.70)), ((-0.9, -0.35), (-0.72, -0.42), (-0.6, -0.36)), ((0.3, 0.3), (0.42, 0.22), (0.55, 0.26))):  # cracks
        rope([(x, 0.075, z) for x, z in p], 0.008, "#8cc3de", 3, h)
    # the machine
    p = [(0.36, 0.0), (0.36, 0.86)] + round_end(0.20, 0.16, 0.84, 0, math.pi / 2, 4)[1:] + round_end(0.34, -0.04, 0.70, math.pi / 2, math.pi, 5) + [(-0.42, 0.0)]
    slab(p, 0.86, (0.42, 0.10, -0.44), teal, 0.06, h=h, side=light)
    rbox((0.90, 0.10, 0.98), (0.40, 0.11, -0.44), dark, 0.03, h=h, top=teal)
    for z in (-0.66, -0.22):  # slots of the rod
        beam((0.03, 0.88, z), (0.22, 1.10, z), 0.06, 0.05, "#1f5f5c", 0.02, h=h)
    slab(soft_box(0.42, 0.30, 0.06, 2), 0.03, (0.44, 0.42, 0.0), light, 0.012, h=h)
    fish_picture(h, lambda x, y: (A((0.44 + x, 0.42 + y, 0.018)), A((0, 0, 1))), 1.7)
    joint(h, (0.12, 1.12, -0.44), 0.10, 0.34, STEEL_DARK, STEEL)
    # the rod leans over the hole; its origin is the reel
    foot = A((0.12, 1.12, -0.44))
    tip = A((cx, 2.12, cz)) - foot
    pts = [A((0.10, -0.12, -0.10)), A((0, 0.02, 0)), tip * (0.34, 0.45, 0.34), tip * (0.68, 0.80, 0.68), tip * (0.90, 0.96, 0.90), tip]
    rope(pts, 0.05, lambda t: mix("#9a5b2c", "#d08a4a", t), 7, rod, sizes=[0.065, 0.06, 0.045, 0.034, 0.026, 0.02])
    pin(pts[0] - (0, 0.02, 0), pts[1], 0.075, "#e8a14a", 8, h=rod, bevel=0.01, both=True)
    spun([(0.0, -0.09, STEEL_DARK), (0.13, -0.09, STEEL), (0.13, -0.06, STEEL_LIGHT), (0.075, -0.05, "#e9eef5"), (0.075, 0.05, "#e9eef5"), (0.13, 0.06, STEEL_LIGHT), (0.13, 0.09, STEEL), (0, 0.09, STEEL_LIGHT)], 12, (-0.02, 0.08, 0.06), basis((0.72, 0, 0.5), (0, 0, 1)), rod)
    line = [A((0, 0.12, 0.10)), pts[2] + (0, -0.10, 0.04), pts[3] + (0, -0.07, 0.03), tip + (0, -0.02, 0)]
    rope(line, 0.007, "#5d7f95", 3, rod)
    for q in pts[2:5]:
        spun([(0.035, -0.012, STEEL), (0.05, 0, STEEL_LIGHT), (0.035, 0.012, STEEL)], 7, q, basis(tip, (0, 1, 0)), rod, hard=90)
    rope([tip, tip * (1, 0, 1) + (0, 0.10 - foot[1], 0)], 0.008, "#4d7086", 3, rod)
    q = tip * (1, 0, 1) + (0, 0.60 - foot[1], 0)  # the float
    spun([(0.0, -0.20, "#b0512c"), (0.025, -0.19, "#b0512c"), (0.03, -0.12, "#c8693a"), (0.03, -0.12, "#ffffff"), (0.11, -0.05, "#ffffff"), (0.125, 0.0, "#ffffff"), (0.125, 0.0, "#f0483f"), (0.11, 0.06, "#f0483f"), (0.04, 0.12, "#ff7468"), (0.03, 0.13, STEEL_DARK), (0.025, 0.19, STEEL), (0, 0.20, STEEL)], 12, q, h=rod)
    # the crank on the front
    pin((0, 0, 0), (0, 0, 0.06), 0.085, STEEL, 10, STEEL_LIGHT, crank, 0.012)
    beam((0, 0, 0.055), (0.17, 0.12, 0.055), 0.065, 0.045, STEEL, 0.016, h=crank)
    pin((0.17, 0.12, 0.06), (0.17, 0.12, 0.24), 0.04, "#c9793a", 8, "#e8a562", crank, 0.012)
    # a basket with fish and a bucket
    bx, bz = 0.63, 0.47
    q = rot(0.2)
    rbox((0.40, 0.25, 0.32), (bx, 0.195, bz), "#d1914c", 0.03, q @ np.diag((1, 1, 1)), h=h, top="#7a4a22")
    for y in (0.12, 0.20):
        for a, b, s in ((0.41, 0.33, 1), ):
            rbox((a, 0.022, b), (bx, y, bz), "#a8682e", 0.008, q, h=h, bottom=True)
    for s in (-1, 1):
        beam(A((bx, 0.32, bz)) + q @ (-0.22, 0, s * 0.165), A((bx, 0.32, bz)) + q @ (0.22, 0, s * 0.165), 0.05, 0.05, "#e8b06c", 0.015, (0, 1, 0), h=h)
        beam(A((bx, 0.32, bz)) + q @ (s * 0.205, 0, -0.17), A((bx, 0.32, bz)) + q @ (s * 0.205, 0, 0.17), 0.05, 0.05, "#e8b06c", 0.015, (0, 1, 0), h=h)
    for k, (dx, dz, t, y) in enumerate(((-0.05, 0.02, 0.35, 0.42), (0.10, -0.04, -0.30, 0.37))):
        one = fish_shape()
        for z in (0.074, ):
            eye(one, (0.03, 0.135, z), 0.032)
        place(h, one, A((bx + dx, y, bz + dz)), basis((-0.8, -0.35 + 0.3 * k, 0.3), (0.2, 0.5, 1)), 0.88)
    spun([(0.105, 0, STEEL_DARK), (0.135, 0.22, STEEL), (0.15, 0.22, STEEL_LIGHT), (0.15, 0.25, STEEL_LIGHT), (0.125, 0.25, STEEL_LIGHT), (0.12, 0.21, "#6fc4e6"), (0, 0.215, "#a9e2f6")], 12, (0.26, 0.075, 0.70), h=h)
    rope([(0.26 + 0.15 * math.cos(a), 0.29 - 0.10 * math.sin(a), 0.70 + 0.13 * math.sin(a) + 0.03) for a in np.linspace(0, math.pi, 5)], 0.013, STEEL_DARK, 4, h)
    save("fish", {"Body": h, "RockZ_a": (rod, tuple(foot)), "SpinZ_a": (crank, (0.68, 0.72, -0.01))})


def wood():
    c, light, dark = "#6dbb46", "#97d968", "#47902f"
    h, saw, roll, lamp_a = base("#74bd4c"), Heap(), Heap(), Heap()
    # behind the saw a high housing with a round top, before it a lower one
    p = [(0.40, 0.0), (0.40, 0.95)] + round_end(0.34, 0.06, 0.95, 0, math.pi / 2, 4)[1:] + round_end(0.40, 0.0, 0.89, math.pi / 2, math.pi, 4) + [(-0.40, 0.0)]
    slab(p, 0.42, (0.34, 0.06, -0.56), c, 0.055, h=h, side=light)
    p = [(0.40, 0.0), (0.40, 0.74)] + round_end(0.22, 0.18, 0.76, 0, math.pi / 2, 4)[1:] + round_end(0.22, -0.10, 0.76, math.pi / 2, math.pi, 4) + [(-0.32, 0.0)]
    slab(p, 0.40, (0.42, 0.06, 0.12), c, 0.055, h=h, side=light)
    rbox((0.96, 0.08, 1.14), (0.36, 0.10, -0.22), dark, 0.02, h=h, top=c)
    # the opening with sawdust, a gauge, a lamp and a button
    slab(soft_box(0.42, 0.36, 0.08, 2), 0.03, (0.44, 0.30, 0.32), light, 0.012, h=h)
    slab(soft_box(0.34, 0.28, 0.06, 2), 0.03, (0.44, 0.30, 0.33), "#2f5a22", 0.004, h=h)
    heap_of(h, (0.44, 0.17, 0.35), (0.17, 0.17, 0.10), "#f3d08e", "#c08a4a", 6)
    dial(h, (0.30, 0.76, 0.315), 0.10, rim=STEEL_LIGHT)
    socket(h, (0.68, 0.78, 0.32), 0.075, (0, 0, 1))
    pin((0.52, 0.80, 0.30), (0.52, 0.80, 0.35), 0.035, YELLOW, 8, h=h, bevel=0.01)
    # the saw between them
    n, r = 16, 0.56
    p = []
    for i in range(n):
        a = -TAU * i / n
        p += [(r * math.cos(a), r * math.sin(a)), (r * 0.99 * math.cos(a - 0.06), r * 0.99 * math.sin(a - 0.06)), (0.83 * r * math.cos(a - 0.13), 0.83 * r * math.sin(a - 0.13)), (0.84 * r * math.cos(a - 0.27), 0.84 * r * math.sin(a - 0.27))]
    slab(p, 0.045, (0, 0, 0), "#c3cad7", 0.008, h=saw, side=STEEL)
    for s in (-1, 1):  # shining sectors
        for i in range(12):
            a0, a1 = TAU * i / 12, TAU * (i + 1) / 12
            col = mix("#aeb7c7", "#f1f5fa", 0.5 + 0.5 * math.cos(2 * a0 + 0.6))
            put(saw, [(0, 0, s * 0.026), (0.74 * r * math.cos(a0), 0.74 * r * math.sin(a0), s * 0.026), (0.74 * r * math.cos(a1), 0.74 * r * math.sin(a1), s * 0.026)], [(0, 1, 2)], [col] * 3, normals=[(0, 0, s)] * 3, shade=0)
    pin((0, 0, -0.10), (0, 0, 0.10), 0.13, STEEL_DARK, 12, STEEL, saw, 0.02, True)
    pin((0, 0, 0.09), (0, 0, 0.17), 0.055, "#c9793a", 9, "#e8a562", saw, 0.01)
    # rollers and a log
    for z in (-0.44, 0.10):
        beam((-0.90, 0.36, z), (0.02, 0.36, z), 0.13, 0.055, WOOD, 0.02, h=h)
        for x in (-0.76, -0.30):
            beam((x, 0.06, z), (x, 0.32, z), 0.10, 0.09, WOOD_DARK, 0.02, h=h)
            bolt(h, (x, 0.36, z + 0.027), (0, 0, 1), 0.028)
    for k in range(5):
        pin((-0.82 + 0.17 * k, 0.40, -0.42), (-0.82 + 0.17 * k, 0.40, 0.08), 0.055, STEEL, 9, h=h)
    bark, end = "#b87a46", "#edc58a"
    spun([(0.0, 0.0, "#b9814a"), (0.05, 0.0, end), (0.05, 0.0, "#c9925a"), (0.075, 0.0, "#c9925a"), (0.075, 0, end), (0.12, 0, end), (0.12, 0, "#c9925a"), (0.14, 0, "#c9925a"), (0.14, 0, end), (0.165, 0.0, end), (0.18, 0.01, "#7a4a26"), (0.19, 0.04, bark), (0.19, 0.92, bark), (0.0, 0.93, bark)],
         14, (-0.92, 0.63, -0.17), X, h, tone=lambda a, y: 1 + 0.13 * math.sin(a * 7 + y * 3))
    pin((-0.55, 0.78, -0.17), (-0.55, 0.89, -0.15), 0.05, bark, 7, end, h)
    # boards in front, a box of sawdust behind
    rnd = random.Random(2)
    for k, (y, m) in enumerate(((0.10, 3), (0.18, 3), (0.26, 2), (0.34, 1))):
        for i in range(m):
            q = rot(rnd.uniform(-0.05, 0.05))
            rbox((0.64, 0.07, 0.13), (0.50 + rnd.uniform(-0.03, 0.03), y + 0.02, 0.52 + 0.145 * (i + (3 - m) / 2)), mix("#d59a58", "#eabb7c", rnd.random()), 0.014, q, h=h, low="#b87a40")
    for x in (0.16, 0.86):
        rbox((0.06, 0.20, 0.50), (x, 0.16, 0.66), WOOD_DARK, 0.016, h=h, top=WOOD)
    rbox((0.34, 0.36, 0.34), (-0.42, 0.24, -0.70), c, 0.04, h=h, low=dark)
    hopper(h, (-0.42, 0.42, -0.70), 0.46, 0.34, c, light, dark, "#f3d08e", "#c08a4a", 0.6)
    for x, z in ((-0.20, 0.52), (-0.10, 0.66), (-0.36, 0.66), (0.02, 0.48), (-0.55, 0.50)):
        heap_of(h, (x, 0.065, z), (0.055, 0.03, 0.045), "#f3d08e", "#d9a765", 3, 6, 2)
    a, at = lamp((0.68, 0.78, 0.34), RED, 0.058, 0.09, (0, 0, 1))
    save("wood", {"Body": h, "SpinZ_a": (saw, (0.24, 1.18, -0.215)), "Lamp_a": (a, at)})


def ball_machine():
    c, light, dark = "#6fb4e6", "#a6d8f7", "#3f7fba"
    h, big, crank = base("#8cc4e2"), Heap(), Heap()
    # a round body with a wide foot
    spun([(0.70, 0.06, dark), (0.72, 0.09, dark), (0.72, 0.16, c), (0.68, 0.19, light), (0.66, 0.19, dark), (0.655, 0.24, c), (0.65, 0.70, c), (0.60, 0.98, c), (0.47, 1.20, light), (0.28, 1.33, light), (0.20, 1.35, light)], 20, (-0.12, 0, -0.18), h=h)
    spun([(0.21, 1.32, STEEL_DARK), (0.23, 1.34, STEEL), (0.23, 1.40, STEEL_LIGHT), (0.19, 1.42, STEEL)], 14, (-0.12, 0, -0.18), h=h)
    hopper(h, (-0.12, 1.40, -0.18), 0.74, 0.44, c, light, dark, SNOW, "#a9cdee", 0.46, False)
    # the opening
    m = A((-0.02, 0.72, 0.38))
    n = A((0.12, 0.12, 1.0))
    r = basis(n, (0, 1, 0))
    spun([(0.44, -0.16, c), (0.44, 0.06, c), (0.41, 0.10, light), (0.36, 0.10, light), (0.33, 0.05, dark), (0.32, -0.10, "#2f5f94"), (0, -0.12, "#2a5080")], 18, m, r, h)
    ball((0, 0, 0), 0.30, SNOW, "#a3c8ec", 14, 9, h=big, wobble=lambda a, y: 1 + 0.03 * math.sin(3 * a + 14 * y) + 0.02 * math.sin(5 * a - 20 * y))
    # two half shells, open like doors
    for s, at, way in ((-1, (-0.52, 0.70, 0.36), (-0.62, 0.0, 0.8)), (1, (0.60, 0.94, 0.52), (0.62, 0.22, -0.75))):
        q = basis(way, (0, 1, 0))
        spun([(0.27, 0.0, light), (0.265, 0.05, c), (0.20, 0.17, c), (0.09, 0.235, light), (0.0, 0.245, light)], 14, at, q, h)
        spun([(0.0, 0.17, "#4b86bd"), (0.13, 0.13, "#4b86bd"), (0.21, 0.03, "#5b9ad0"), (0.23, 0.0, light), (0.27, 0.0, light)], 14, at, q, h)
        p = A(at) + q @ (0, 0.24, 0)
        pin(p, p + q @ (0, 0.07, 0), 0.05, dark, 9, c, h, 0.015)
    beam((0.34, 0.86, 0.36), (0.50, 0.92, 0.46), 0.10, 0.08, dark, 0.02, h=h)
    # tray with a finished ball
    rbox((0.42, 0.05, 0.50), (0.34, 0.18, 0.66), c, 0.015, h=h, top=dark, bottom=True)
    for s in (-1, 1):
        rbox((0.05, 0.14, 0.52), (0.34 + s * 0.205, 0.23, 0.66), light, 0.018, h=h)
    rbox((0.46, 0.12, 0.05), (0.34, 0.22, 0.90), light, 0.018, h=h)
    ball((0.34, 0.33, 0.70), 0.135, SNOW, "#a3c8ec", 11, 7, h=h)
    # a window with light, a wheel, a little door, a ball at the side
    def on(a, y, rad=0.665):
        return A((-0.12 + rad * math.sin(a), y, -0.18 + rad * math.cos(a))), rot(a)
    p, q = on(-0.95, 0.90, 0.63)
    slab(soft_box(0.24, 0.22, 0.05, 2), 0.06, p, light, 0.015, q, h=h)
    slab(soft_box(0.17, 0.15, 0.035, 2), 0.065, p, "#fff0c9", 0.006, q, h=h)
    p, q = on(-0.80, 0.35)
    slab(soft_box(0.22, 0.18, 0.03, 2), 0.03, p, c, 0.01, q, light, h=h)
    ball((-0.80, 1.06, -0.36), 0.17, SNOW, "#a3c8ec", 11, 7, h=h)
    pin((-0.60, 0.98, -0.32), (-0.72, 1.02, -0.35), 0.10, dark, 10, c, h)
    pin((0, 0, 0), (0, 0, 0.07), 0.13, STEEL_DARK, 12, STEEL, crank, 0.02)
    for k in range(3):
        a = TAU * k / 3
        beam((0, 0, 0.07), (0.10 * math.sin(a), 0.10 * math.cos(a), 0.07), 0.035, 0.03, STEEL_LIGHT, 0.01, h=crank)
    pin((0.42, 0.52, 0.10), (0.42, 0.52, 0.30), 0.09, dark, 9, h=h)
    save("ball", {"Body": h, "SpinX_a": (big, tuple(m + n * 0.10)), "SpinZ_a": (crank, (0.42, 0.52, 0.30))})


def press():
    c, light, dark = "#e8473c", "#ff7a66", "#b02a2c"
    h, ram = base("#8cc4e2"), Heap()
    # a C seen from the side: its foot, its back and its head (depth along z)
    p = [(-0.44, 0.0), (0.44, 0.0), (0.44, 0.42), (0.06, 0.42), (-0.04, 0.52), (-0.04, 1.02), (0.06, 1.12), (0.38, 1.12)] + round_end(0.12, 0.38, 1.24, -math.pi / 2, 0, 3)[1:] + [(0.50, 1.40)] + round_end(0.12, 0.38, 1.44, 0, math.pi / 2, 3) + round_end(0.40, -0.04, 1.16, math.pi / 2, math.pi, 5)
    side = rot(-math.pi / 2)  # x of the outline goes to +z
    slab(p, 0.62, (-0.22, 0.10, -0.30), c, 0.06, side, light, h)
    rbox((0.86, 0.12, 1.12), (-0.22, 0.12, -0.24), dark, 0.03, h=h, top=c)
    # the head: a round collar where the piston goes through
    px, pz = -0.22, 0.02
    pin((px, 1.18, pz), (px, 1.62, pz), 0.30, c, 16, light, h, 0.05, True)
    spun([(0.22, 1.61, STEEL_DARK), (0.22, 1.65, STEEL), (0.19, 1.67, STEEL_LIGHT), (0.15, 1.67, STEEL_DARK)], 14, (px, 0, pz), h=h)
    pin((px, 1.10, pz), (px, 1.19, pz), 0.17, STEEL_DARK, 14, h=h, both=True)
    # the piston: goes up and down by 0.15
    pin((0, -0.10, 0), (0, 0.62, 0), 0.15, STEEL_LIGHT, 14, "#e7ecf4", ram, 0.025)
    pin((0, -0.55, 0), (0, -0.08, 0), 0.105, STEEL, 12, h=ram)
    pin((0, -0.66, 0), (0, -0.52, 0), 0.20, STEEL_DARK, 14, STEEL_LIGHT, ram, 0.03, True)
    # the trough with a pipe in it, along x
    p = [(-0.24, 0.20), (-0.24, 0.10), (-0.17, -0.02), (0.17, -0.02), (0.24, 0.10), (0.24, 0.20), (0.15, 0.20)] + round_end(0.14, 0, 0.19, 0, -math.pi, 6)[1:-1] + [(-0.15, 0.20)]
    slab(p, 1.24, (-0.24, 0.52, pz), STEEL, 0.018, rot(math.pi / 2), STEEL_LIGHT, h, hard=30)
    pipe_c = lambda a, y: 1 + 0.18 * math.cos(2 * a)  # noqa: E731
    spun([(0.08, 0.10, "#39404f"), (0.08, 0.0, STEEL_LIGHT), (0.115, 0.0, STEEL_LIGHT), (0.12, 0.01, "#c2cad8"), (0.12, 0.95, "#c2cad8")], 14, (-0.90, 0.72, pz), X, h, tone=pipe_c)
    spun([(0.0, 0.05, "#39404f"), (0.08, 0.05, "#39404f")], 14, (-0.90, 0.72, pz), aim((0, 0, 0), (-1, 0, 0)) @ np.diag((1, -1, 1)), h)
    a, b = A((0.05, 0.72, pz)), A((0.42, 1.02, pz))
    rope([a - (0.03, 0, 0), a + (0.05, 0.015, 0), a + (0.14, 0.08, 0), b], 0.12, "#c2cad8", 14, h)
    d = (b - a - (0.14, 0.08, 0)) / np.linalg.norm(b - a - (0.14, 0.08, 0))
    spun([(0.12, 0, STEEL_LIGHT), (0.08, 0.005, STEEL_LIGHT), (0.08, 0.004, "#39404f"), (0, 0.004, "#39404f")], 14, b, basis(d, (0, 0, 1)), h, hard=5)
    # a rack with bent pipes in front
    for x in (0.22, 0.86):
        for z in (0.52, 0.86):
            pin((x, 0.06, z), (x, 0.44, z), 0.035, WOOD, 7, WOOD_LIGHT, h, 0.01)
        beam((x, 0.36, 0.52), (x, 0.36, 0.86), 0.045, 0.04, WOOD_LIGHT, 0.012, (0, 1, 0), h=h)
    for z in (0.55, 0.69, 0.83):
        beam((0.20, 0.15, z), (0.88, 0.15, z), 0.10, 0.04, WOOD, 0.012, (0, 1, 0), h=h)
    for k, (z, y) in enumerate(((0.60, 0.25), (0.77, 0.25), (0.69, 0.40))):
        pts = [(0.30 + 0.48 * t, y + 0.13 * math.sin(math.pi * t), z) for t in np.linspace(0, 1, 7)]
        rope(pts, 0.075, "#c2cad8", 10, h)
        for e, w in ((pts[0], A(pts[0]) - A(pts[1])), (pts[-1], A(pts[-1]) - A(pts[-2]))):
            spun([(0.075, 0, STEEL_LIGHT), (0.05, 0.004, STEEL_LIGHT), (0.05, 0.003, "#39404f"), (0, 0.003, "#39404f")], 10, e, basis(w, (0, 0, 1)), h, hard=5)
    # the switch with two lamps on the front of the back
    slab(soft_box(0.19, 0.38, 0.03, 2), 0.05, (-0.545, 0.90, -0.24), STEEL, 0.012, rot(-math.pi / 2), STEEL_LIGHT, h=h)
    nodes = {"Body": h, "PumpY_a": (ram, (px, 1.47, pz))}
    for k, (y, col) in enumerate(((0.99, RED), (0.82, "#ffab3a"))):
        one, at = lamp((-0.57, y, -0.24), col, 0.055, 0.07, (-1, 0, 0))
        nodes["Lamp_" + "ab"[k]] = (one, at)
    # and two big ones on the head, to be seen from the front
    for k, (x, col) in enumerate(((-0.33, RED), (-0.11, "#ffab3a"))):
        socket(h, (x, 1.40, 0.30), 0.075, (0, 0, 1))
        one, at = lamp((x, 1.40, 0.315), col, 0.055, 0.06, (0, 0, 1))
        nodes["Lamp_" + "ab"[k]][0].parts.setdefault(GLOW, []).extend(place(Heap(), one, A(at) - A(nodes["Lamp_" + "ab"[k]][1])).parts[GLOW])
    save("press", nodes)


def spring():
    c, light, dark = "#f6bc34", "#ffd76a", "#cf8a18"
    h, coil, spool = base("#8cc4e2"), Heap(), Heap()
    # two cheeks and a trough between them
    y0 = 0.92
    for x in (-0.68, 0.52):
        p = [(-0.38, 0.0), (0.38, 0.0), (0.36, 0.22), (0.24, 0.70)] + round_end(0.23, 0, 0.72, 0.15, math.pi - 0.15, 5) + [(-0.24, 0.70), (-0.36, 0.22)]
        slab(p, 0.20, (x, 0.18, 0.26), c, 0.045, rot(math.pi / 2), light, h)
        for s in (-1, 1):
            pin((x + s * 0.09, y0, 0.26), (x + s * 0.13, y0, 0.26), 0.13, STEEL, 12, STEEL_LIGHT, h, 0.015)
    rbox((1.44, 0.14, 0.88), (-0.08, 0.13, 0.26), dark, 0.03, h=h, top=c)
    p = [(-0.36, 0.0), (0.36, 0.0), (0.36, 0.26), (0.28, 0.30), (0.16, 0.20), (-0.16, 0.20), (-0.28, 0.30), (-0.36, 0.26)]
    slab(p, 1.10, (-0.08, 0.18, 0.26), c, 0.03, rot(math.pi / 2), light, h)
    # the coil on its axle; its origin is the middle of the axle
    pin((-0.60, 0, 0), (1.02 - 0.06, 0, 0), 0.055, STEEL_DARK, 9, STEEL, coil, both=True)
    for x, s in ((-0.45, 1), (0.45, -1)):
        spun([(0.0, -0.05, dark), (0.30, -0.05, dark), (0.33, -0.02, c), (0.33, 0.03, c), (0.30, 0.05, light), (0, 0.05, light)], 16, (x, 0, 0), X, coil)
    n, turns = 66, 6.5
    pts = []
    for i in range(n + 1):
        t = i / n
        a = TAU * turns * t
        pts.append((-0.40 + 0.80 * t, 0.235 * math.cos(a), 0.235 * math.sin(a)))
    rope(pts, 0.034, lambda t: mix("#8a93a6", "#d5dce8", 0.5 + 0.5 * math.cos(TAU * turns * t - 0.7)), 4, coil)
    beam((0.90, -0.03, 0), (0.90, 0.27, 0.0), 0.10, 0.07, STEEL_DARK, 0.02, (1, 0, 0), h=coil, top=STEEL)
    pin((0.84, 0, 0), (0.96, 0, 0), 0.085, STEEL_DARK, 10, STEEL, coil, 0.015)
    pin((0.88, 0.24, 0), (1.02, 0.24, 0), 0.042, "#c9793a", 8, "#e8a562", coil, 0.012, True)
    # the spool with wire behind, on a higher stand
    sx, sy, sz = -0.12, 1.36, -0.52
    rbox((0.92, 0.50, 0.62), (sx, 0.30, sz), c, 0.05, h=h, low=dark, top=light)
    for x in (-0.36, 0.36):
        p = [(-0.20, 0.0), (0.20, 0.0)] + round_end(0.115, 0, 0.86, 0, math.pi, 5)
        slab(p, 0.09, (sx + x, 0.50, sz), c, 0.025, rot(math.pi / 2), light, h)
        q = np.sign(x)
        pin((sx + x + q * 0.03, sy, sz), (sx + x + q * 0.08, sy, sz), 0.055, STEEL, 9, STEEL_LIGHT, h, 0.01)
    prof = [(0.0, -0.30, dark), (0.29, -0.30, dark), (0.32, -0.27, c), (0.32, -0.23, c), (0.29, -0.21, light), (0.21, -0.21, STEEL_DARK)]
    for k in range(6):
        y = -0.21 + 0.42 * k / 6
        prof += [(0.20, y, STEEL_DARK), (0.225, y + 0.035, STEEL_LIGHT)]
    prof += [(0.20, 0.21, STEEL_DARK), (0.29, 0.21, light), (0.32, 0.23, c), (0.32, 0.27, c), (0.29, 0.30, dark), (0, 0.30, dark)]
    spun(prof, 13, turn=X, h=spool, hard=20)
    for x in (-1, 1):  # so that one sees it turning
        for k in range(3):
            a = TAU * k / 3
            bolt(spool, (x * 0.30, 0.20 * math.cos(a), 0.20 * math.sin(a)), (x, 0, 0), 0.045)
    rope([(sx + 0.12, sy + 0.20, sz + 0.10), (sx + 0.16, sy + 0.10, sz + 0.34), (0.20, y0 + 0.36, 0.10), (0.24, y0 + 0.26, 0.26)], 0.022, STEEL_LIGHT, 5, h)
    slab(soft_box(0.30, 0.22, 0.02, 1), 0.02, (-0.08, 0.31, 0.632), light, 0.006, h=h)
    # finished springs in a box on the right
    for k, (x, z) in enumerate(((0.78, -0.40), (0.62, -0.66))):
        pts = [(x + 0.105 * math.sin(a), 0.10 + 0.028 * a / 1.3, z + 0.105 * math.cos(a)) for a in np.linspace(0, TAU * 3, 25)]
        rope(pts, 0.028, "#ea4a40", 3, h)
    save("spring", {"Body": h, "SpinX_a": (coil, (-0.08, y0, 0.26)), "SpinX_b": (spool, (sx, sy, sz))})


def can():
    c, light, dark = "#7fd3bd", "#a9ecd0", "#3f9d90"
    red = "#ee6a62"
    h = base("#7fcfc0")
    rbox((1.36, 1.30, 1.10), (0, 0.79, -0.30), c, 0.10, h=h, top=light, low="#6cc4b0")
    rbox((1.44, 0.24, 1.18), (0, 0.16, -0.30), red, 0.05, h=h, low="#b8433f")
    f = 0.25  # the front
    # a big picture of a can
    slab(soft_box(0.52, 0.52, 0.09, 3), 0.05, (0.36, 1.06, f), CREAM, 0.018, h=h, side=GOLD)
    q = A((0.36, 1.06, f + 0.028))
    p = [(-0.17, -0.13), (-0.10, -0.165), (0.10, -0.165), (0.17, -0.13), (0.17, 0.13), (-0.17, 0.13)]
    slab(p, 0.03, tuple(q), "#3d97e0", 0.008, h=h)
    for y in (-0.135, 0.135):
        v = [q + (0.185 * math.cos(TAU * i / 14), y + 0.055 * math.sin(TAU * i / 14), 0.019 + 0.002 * (y > 0)) for i in range(14)]
        put(h, v, [tuple(range(14))], [lin(STEEL_LIGHT if y > 0 else STEEL)] * 14, normals=[(0, 0, 1)] * 14, shade=0)
    put(h, [q + (0.17 * math.cos(TAU * i / 14), -0.105 + 0.05 * math.sin(TAU * i / 14), 0.0235) for i in range(14)], [tuple(range(14))], [lin("#3d97e0")] * 14, normals=[(0, 0, 1)] * 14, shade=0)
    put(h, [q + (0.13 * math.cos(TAU * i / 12), 0.135 + 0.034 * math.sin(TAU * i / 12), 0.024) for i in range(12)], [tuple(range(12))], [lin("#eef2f7")] * 12, normals=[(0, 0, 1)] * 12, shade=0)
    fish_picture(h, lambda x, y: (q + (x, y - 0.01, 0.026), A((0, 0, 1))), 1.45)
    # two gauges and buttons
    nodes = {}
    for k, (x, y) in enumerate(((-0.42, 1.18), (-0.16, 0.98))):
        nodes["RockZ_" + "ab"[k]] = (dial(h, (x, y, f), 0.165), (x, y, f + 0.042))
    for k, col in enumerate((YELLOW, GREEN, RED)):
        pin((-0.52 + 0.12 * k, 0.86, f), (-0.52 + 0.12 * k, 0.86, f + 0.04), 0.04, col, 9, mix(col, "#ffffff", 0.4), h, 0.012)
    # the mouth with a short belt and cans
    p = [(-0.27, 0.0), (0.27, 0.0), (0.27, 0.34)] + round_end(0.13, 0.14, 0.34, 0, math.pi / 2, 3)[1:] + round_end(0.13, -0.14, 0.34, math.pi / 2, math.pi, 3)
    slab([(x * 1.2, y * 1.1) for x, y in p], 0.10, (0.10, 0.24, f + 0.01), red, 0.03, h=h, side="#ff9288")
    slab(p, 0.02, (0.10, 0.26, f + 0.062), "#2b3a48", 0.0, h=h)
    for k in range(5):
        rbox((0.075, 0.20, 0.012), (0.10 - 0.20 + 0.10 * k, 0.60, f + 0.078), "#5d6b7c", 0.004, h=h)
    rbox((0.48, 0.14, 0.62), (0.10, 0.27, 0.58), "#ffb63f", 0.03, h=h, low=dark, top=RUBBER)
    pin((-0.14, 0.27, 0.86), (0.34, 0.27, 0.86), 0.075, RUBBER, 10, STEEL, h, both=True)
    for s in (-1, 1):
        rbox((0.05, 0.17, 0.66), (0.10 + s * 0.245, 0.28, 0.57), "#fbb236", 0.018, h=h, top="#ffcf66")
        for z in (0.40, 0.62, 0.82):
            bolt(h, (0.10 + s * 0.27, 0.28, z), (s, 0, 0), 0.025)
        rbox((0.07, 0.20, 0.07), (0.10 + s * 0.22, 0.14, 0.78), dark, 0.015, h=h)

    def tin(x, y, z, r=0.135):
        spun([(r * 1.04, 0, STEEL), (r * 1.04, 0.03, STEEL_LIGHT), (r * 0.95, 0.032, "#2f86d6"), (r * 0.95, 0.17, "#54b4f0"), (r * 1.04, 0.172, STEEL), (r * 1.04, 0.20, STEEL_LIGHT), (r * 0.9, 0.205, "#eef2f7"), (0, 0.20, "#d5dce6")], 12, (x, y, z), h=h)
        fish_picture(h, lambda a, b: (A((x, y + 0.10 + b, z)) + A((math.sin(a / r), 0, math.cos(a / r))) * r * 0.975, A((math.sin(a / r), 0, math.cos(a / r)))), 0.95)
    tin(0.10, 0.345, 0.72)
    tin(-0.62, 0.065, 0.62, 0.15)
    tin(-0.40, 0.065, 0.78, 0.15)
    tin(-0.51, 0.27, 0.68, 0.15)
    # lamps and a pipe above
    for k, (x, z, col, s) in enumerate(((-0.44, -0.42, "#3fe0c0", 1.0), (-0.12, -0.60, YELLOW, 0.9), (-0.14, -0.12, RED, 1.0))):
        socket(h, (x, 1.48, z), 0.125 * s)
        nodes["Lamp_" + "abc"[k]] = lamp((x, 1.50, z), col, 0.09 * s, 0.24 * s)
    rope([(0.40, 1.40, -0.40), (0.40, 1.78, -0.40), (0.42, 1.90, -0.40), (0.52, 1.97, -0.40), (0.72, 1.97, -0.40)], 0.085, STEEL, 10, h)
    for at, way, r in (((0.40, 1.44, -0.40), (0, 1, 0), 0.13), ((0.40, 1.70, -0.40), (0, 1, 0), 0.105), ((0.68, 1.97, -0.40), (1, 0, 0), 0.12)):
        pin(at, A(at) + A(way) * 0.06, r, STEEL, 12, STEEL_LIGHT, h, 0.012, True)
    spun([(0.12, 0.062, STEEL_LIGHT), (0.085, 0.064, STEEL_LIGHT), (0.085, 0.064, "#39404f"), (0, 0.064, "#39404f")], 12, (0.68, 1.97, -0.40), X, h, hard=5)
    for x in (-0.60, 0.60):
        for y in (0.38, 1.34):
            bolt(h, (x, y, f), (0, 0, 1), 0.032)
    save("can", {"Body": h, **nodes}, 0.4)


def star_shape(r, deep, color, light):
    """A chubby golden star with facets that stands up."""
    v, c = [(0, 0, deep), (0, 0, -deep)], [lin(light)] * 2
    p = []
    for i in range(10):
        a = TAU * i / 10
        q = r if i % 2 == 0 else r * 0.55
        p.append((q * math.sin(a), q * math.cos(a)))
    h = Heap()
    slab(p, deep, (0, 0, 0), color, 0.03, h=h, side=light, hard=5)
    for s in (-1, 1):
        for i in range(10):
            j = (i + 1) % 10
            a, b = A((*p[i], 0)) * 0.80 + (0, 0, s * deep / 2), A((*p[j], 0)) * 0.80 + (0, 0, s * deep / 2)
            m = A((0, 0, s * (deep / 2 + 0.05)))
            n = np.cross(a - m, b - m)
            n = n / np.linalg.norm(n) * (1 if n[2] * s > 0 else -1)
            put(h, [m, a, b], [(0, 1, 2)], [mix(color, light, (0.1, 0.9)[i % 2])] * 3, normals=[n] * 3, shade=0.2)
    return h


def lab():
    c, light, dark = "#ee6fae", "#ff9fca", "#b8417f"
    h, star = base("#f08fbd"), Heap()
    o = (0, 0, -0.14)
    spun([(0.76, 0.06, "#8a6cc4"), (0.76, 0.18, "#a98be0"), (0.735, 0.19, dark), (0.74, 0.22, c), (0.72, 0.70, c), (0.74, 0.74, light), (0.74, 0.80, light), (0.71, 0.84, light), (0.65, 0.84, light), (0.63, 0.80, dark), (0.62, 0.72, "#d9c3dd"), (0.62, 0.70, "#a8adc0"), (0, 0.70, "#c3c8d8")], 22, o, h=h)
    # the glass: its back half pale blue, in front only bright streaks
    R, top = 0.68, 1.40

    def glass(a, b, r=R):
        return A((o[0] + r * math.cos(b) * math.sin(a), 0.82 + (top - 0.82) * math.sin(b), o[2] + r * math.cos(b) * math.cos(a)))
    m, k = 12, 4
    v, n, col, f = [], [], [], []
    for i in range(m + 1):
        a = math.pi * 0.5 + math.pi * i / m
        for j in range(k + 1):
            b = 1.18 * j / k
            p = glass(a, b)
            v.append(p)
            q = A((o[0], 0.9, o[2])) - p
            n.append(q / np.linalg.norm(q))
            col.append(mix("#9fd6f0", "#eafaff", 0.15 + 0.85 * j / k))
    for i in range(m):
        for j in range(k):
            a = i * (k + 1) + j
            f.append((a, a + 1, a + k + 2, a + k + 1))
    put(h, v, f, A(col), normals=n, shade=0.1)
    outer = [p + (p - A((o[0], 0.9, o[2]))) * 0.012 for p in v]
    put(h, outer, f, A(col), normals=-A(n), shade=0.2)
    for a in (math.pi / 2, -math.pi / 2):  # its edges
        rope([glass(a, b) for b in np.linspace(0, 1.18, 7)], 0.018, "#f4fdff", 5, h)
    for a, wide, b0, b1 in ((-0.98, 0.10, 0.16, 0.92), (-0.72, 0.04, 0.24, 0.80), (-0.52, 0.03, 0.40, 0.75)):
        v = [glass(a + s * wide * math.sin(math.pi * (0.12 + 0.76 * t)), b0 + (b1 - b0) * t, R + 0.01) for t in np.linspace(0, 1, 6) for s in (-1, 1)]
        put(h, v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(5)], [lin("#ffffff")] * 12, normals=[(0, 0.5, 0.8)] * 12, shade=0)
    spun([(0.29, 1.355, dark), (0.33, 1.375, c), (0.30, 1.42, light), (0.18, 1.475, light), (0.10, 1.49, light)], 18, o, h=h)
    spun([(0.13, 1.47, GOLD_DARK), (0.14, 1.50, GOLD), (0.10, 1.535, GOLD_LIGHT), (0.055, 1.55, GOLD), (0.05, 1.66, GOLD)], 12, o, h=h)
    place(star, star_shape(0.29, 0.13, "#fcc238", "#ffe88e"), (0, 0.25, 0))
    # two little arms that work inside
    nodes = {"Body": h, "SpinY_a": (star, (o[0], 1.63, o[2]))}
    for s in (-1, 1):
        a = Heap()
        pin((s * 0.36, 0.70, o[2] + 0.14), (s * 0.36, 0.78, o[2] + 0.14), 0.12, dark if s < 0 else GOLD_DARK, 11, light if s < 0 else GOLD, h, 0.015)
        girder(a, (0, 0, 0), (s * 0.03, 0.27, 0), 0.12, 0.10, 0.09, c, light, dark, 2)
        girder(a, (s * 0.03, 0.27, 0.0), (-s * 0.20, 0.34, 0.0), 0.10, 0.08, 0.08, c, light, dark, 2)
        for at, r in (((0, 0, 0), 0.055), ((s * 0.03, 0.27, 0), 0.055), ((-s * 0.20, 0.34, 0), 0.045)):
            pin(A(at) - (0, 0, 0.06), A(at) + (0, 0, 0.06), r, dark, 8, light, a)
        e = A((-s * 0.20, 0.34, 0))
        q = e + (-s * 0.03, -0.11, 0)
        pin(e, q, 0.028, STEEL, 6, h=a)
        for w in (-1, 1):
            rope([q, q + (w * 0.065, -0.05, 0), q + (w * 0.035, -0.13, 0)], 0.022, STEEL_LIGHT, 4, a)
        nodes["RockZ_" + ("a" if s < 0 else "b")] = (a, (s * 0.36, 0.84, o[2] + 0.14))
    # what they are building
    gear(h, (-0.12, 0.735, o[2] + 0.33), 0.09, STEEL, STEEL_DARK, 7, 0.05, rot(0, -math.pi / 2), bevel=0)
    rbox((0.14, 0.09, 0.10), (0.12, 0.745, o[2] + 0.34), "#5cc8ff", 0.02, rot(0.4), h=h, top="#a4e4ff")
    # the front: two gates with belts and a panel
    for s in (-1, 1):
        a = s * 0.72
        q = rot(a)
        at = A(o) + q @ (0, 0.06, 0.70)
        p = [(0.225, 0.0), (0.225, 0.30)] + round_end(0.225, 0, 0.30, 0, math.pi, 5)[1:] + [(-0.225, 0.0)]
        slab(p, 0.16, at, c, 0.035, q, light, h)
        p = [(0.155, 0.0), (0.155, 0.29)] + round_end(0.155, 0, 0.29, 0, math.pi, 5)[1:] + [(-0.155, 0.0)]
        slab(p, 0.01, at + q @ (0, 0, 0.081), "#5a2a52", 0.0, q, h=h)
        rbox((0.27, 0.10, 0.36), at + q @ (0, 0.13, 0.20), "#4a5160", 0.03, q, h=h, low=dark, bottom=True)
        for w in (-1, 1):
            rbox((0.035, 0.13, 0.37), at + q @ (w * 0.15, 0.13, 0.20), "#9fb4d8", 0.014, q, h=h)
        for k in range(3):
            v = [at + q @ (x * 0.12, 0.183, 0.12 + 0.095 * k + z * 0.014) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            put(h, v, [(0, 1, 2, 3)], [lin("#2a2f3a")] * 4, normals=[(0, 1, 0)] * 4, shade=0)
    slab(soft_box(0.38, 0.19, 0.05, 2), 0.05, (0, 0.46, o[2] + 0.735), STEEL, 0.015, h=h, side=STEEL_LIGHT)
    pin((-0.11, 0.46, o[2] + 0.75), (-0.11, 0.46, o[2] + 0.785), 0.052, BLUE, 10, "#c5efff", h, 0.012)
    for k, col in enumerate((YELLOW, RED)):
        rbox((0.04, 0.11, 0.03), (0.02 + 0.08 * k, 0.46, o[2] + 0.77), col, 0.012, h=h, bottom=True)
    # lamps on bent pipes, golden caps on the sides
    for s in (-1, 1):
        rope([(s * 0.70, 0.92, o[2]), (s * 0.80, 0.94, o[2]), (s * 0.84, 1.02, o[2]), (s * 0.84, 1.12, o[2])], 0.04, STEEL, 7, h)
        socket(h, (s * 0.84, 1.16, o[2]), 0.085)
        nodes["Lamp_" + ("a" if s < 0 else "b")] = lamp((s * 0.84, 1.18, o[2]), YELLOW if s < 0 else RED, 0.065, 0.17)
        pin((s * 0.71, 0.55, o[2]), (s * 0.80, 0.55, o[2]), 0.13, GOLD_DARK, 12, GOLD, h, 0.03)
    save("lab", nodes)


# --- the three that bring what comes from outside: one family of round friends ---

def dispenser(c, light, dark, tile, second, trim=GOLD):
    """A round body with a mouth and a chute in front, a gear on its left and a lamp on its right; its top ends at y = 1.10 with a plate of radius 0.42."""
    h, g = base(tile), Heap()
    o = (0, 0, -0.16)
    stripe = lambda a, y: 1  # noqa: E731
    spun([(0.70, 0.06, dark), (0.73, 0.09, dark), (0.73, 0.17, second), (0.69, 0.21, second), (0.64, 0.21, dark), (0.66, 0.26, c), (0.72, 0.52, c), (0.70, 0.74, c), (0.60, 0.94, light), (0.47, 1.04, light), (0.47, 1.04, trim), (0.50, 1.06, trim), (0.50, 1.11, trim), (0.46, 1.14, mix(trim, "#ffffff", 0.4)), (0.40, 1.14, trim),
          (0.38, 1.10, second), (0, 1.10, second)], 24, o, h=h, tone=stripe)
    # the mouth
    at = A((0, 0.44, o[2] + 0.66))
    slab(soft_box(0.60, 0.46, 0.20, 4), 0.14, at, second, 0.04, h=h, side=mix(second, "#ffffff", 0.3))
    slab(soft_box(0.44, 0.31, 0.14, 4), 0.02, at + (0, 0, 0.068), mix(dark, "#2a2036", 0.6), 0.0, h=h)
    # the chute
    p = [(0.0, 0.0), (0.38, 0.0), (0.38, 0.10), (0.34, 0.12), (0.0, 0.25)]
    slab([(-z, y) for z, y in p], 0.40, (0, 0.07, o[2] + 0.70), c, 0.02, rot(math.pi / 2), light, h)
    for s in (-1, 1):
        p = [(0.0, 0.0), (0.42, 0.0), (0.42, 0.18), (0.38, 0.21), (0.0, 0.34)]
        slab([(-z, y) for z, y in p], 0.05, (s * 0.215, 0.07, o[2] + 0.68), second, 0.016, rot(math.pi / 2), h=h)
    # two friendly round windows like eyes and rivets
    for s in (-1, 1):
        a = s * 0.40
        q = A((0.68 * math.sin(a), 0.80, o[2] + 0.665 * math.cos(a)))
        r = basis((math.sin(a), 0.34, math.cos(a)), (0, 1, 0))
        spun([(0.115, -0.03, mix(trim, "#7a4a10", 0.3)), (0.115, 0.02, trim), (0.095, 0.035, mix(trim, "#ffffff", 0.4)), (0.09, 0.02, "#ffffff"), (0.0, 0.03, "#ffffff")], 14, q, r, h)
        spun([(0.055, 0.032, "#2a3040"), (0.0, 0.038, "#2a3040")], 10, q + (-s * 0.012, -0.012, 0.004), r, h)
        spun([(0.02, 0.042, "#ffffff"), (0.0, 0.044, "#ffffff")], 7, q + (0.02, 0.02, 0.004), r, h)
    gear(g, (0, 0, 0), 0.20, trim, mix(trim, "#7a4a10", 0.35), 9, 0.08)
    a = -1.05
    q = A((0.72 * math.sin(a), 0.52, o[2] + 0.72 * math.cos(a)))
    rope([(0.66, 0.62, o[2]), (0.78, 0.64, o[2]), (0.82, 0.72, o[2]), (0.82, 0.82, o[2])], 0.045, STEEL, 7, h)
    socket(h, (0.82, 0.86, o[2]), 0.09)
    one = lamp((0.82, 0.88, o[2]), RED, 0.07, 0.17)
    pin((q[0], q[1], q[2] - 0.10), (q[0], q[1], q[2] + 0.12), 0.07, STEEL_DARK, 9, STEEL, h)
    return h, {"Body": h, "SpinZ_a": (g, tuple(q + (-0.02, 0, 0.12))), "Lamp_a": one}, (o[0], 1.10, o[2])


def cream():
    h, nodes, top = dispenser("#fbe08e", "#fff0bd", "#d9a63e", "#f6d784", "#fff6df", "#f2a24a")
    s = Heap()
    swirl(s, (0, 0, 0), 0.42, 18, ("#fffdf6", "#efd9b4"), 4, 1.65)
    ball((0.17, 0.60, 0.15), 0.135, "#ee2c44", "#9c1228", 12, 8, h=s, light="#ff8f98")
    rope([(0.17, 0.71, 0.15), (0.19, 0.82, 0.15), (0.26, 0.90, 0.13)], 0.018, "#7a4a22", 5, s)
    rnd = random.Random(3)
    for k in range(12):  # sugar sprinkles
        a, t = TAU * k * 0.382, k / 12
        y = 0.10 + 0.40 * t
        r = 0.40 * (1 - 0.66 * t)
        d = A((math.sin(a), 0, math.cos(a)))
        q = d * r + (0, y, 0)
        beam(q - (d[2] * 0.03, 0.012, -d[0] * 0.03), q + (d[2] * 0.03, 0.012, -d[0] * 0.03), 0.028, 0.028, ("#ff7fae", "#6cc8ff", "#8fdc62", "#ffb638")[k % 4], 0.009, h=s)
    nodes["SpinY_a"] = (s, top)
    save("cream", nodes)


def feathers():
    h, nodes, top = dispenser("#ea4f48", "#ff7d6e", "#a82a30", "#f0776c", "#fff8ee")
    s = Heap()
    for k, (a, low, high, long) in enumerate(((-0.62, "#c9202c", "#ff7060", 0.98), (0.62, "#1f7fd0", "#6cc6fa", 0.98), (-0.30, "#3aa84a", "#a6e868", 1.08), (0.32, "#8a4fc8", "#c99af4", 1.08), (0.0, "#f0a020", "#ffe27a", 1.20))):
        d = A((math.sin(a), math.cos(a), 0.10))
        r = basis(d, (0.1 * a, 0.35, 1))
        z = 0.05 + 0.035 * k
        f = feather(long, 0.17, low, high)
        place(s, f, (0, 0.02, z), r)
        
        rope([r @ (0, 0.0, 0) + (0, 0.0, z), r @ (0, 0.24 * long, 0.01) + (0, 0.02, z)], 0.022, "#fff3d8", 5, s)
    spun([(0.16, 0.0, "#c98a50"), (0.20, 0.05, "#e8b77c"), (0.17, 0.12, "#c98a50"), (0.21, 0.17, "#e8b77c"), (0.14, 0.20, "#c98a50"), (0, 0.18, "#7c4524")], 12, (0, 0, 0.09), h=s, hard=80)
    nodes["RockZ_a"] = (s, (top[0], top[1], top[2] - 0.05))
    save("feathers", nodes)


def bubbles():
    h, nodes, top = dispenser("#9aa5f0", "#c3cbff", "#6266b8", "#b3b8f2", "#e9e4ff", "#7fdcd8")
    x, y, z = top
    # a jar of soap water with a wand
    spun([(0.26, 0.0, "#3fb4c8"), (0.33, 0.05, "#55cbd8"), (0.35, 0.20, "#74e0e6"), (0.33, 0.36, "#a9f2f2"), (0.25, 0.46, "#dcffff"), (0.25, 0.46, "#2fa89a"), (0.29, 0.47, "#3fbfae"), (0.29, 0.58, "#7fe2cc"), (0.27, 0.60, "#a5f0dc"), (0.22, 0.60, "#a5f0dc"), (0.21, 0.54, "#3fbfae"), (0.21, 0.54, "#8eeaf0"), (0, 0.55, "#d8ffff")], 20, top, h=h)
    for a, w in ((-0.75, 0.10), (-0.50, 0.035)):
        v = [(x + 0.355 * math.sin(a + s * w), y + q, z + 0.355 * math.cos(a + s * w)) for q in (0.08, 0.32) for s in (-1, 1)]
        put(h, v, [(0, 1, 3, 2)], [lin("#f2ffff")] * 4, normals=[(math.sin(a), 0, math.cos(a))] * 4, shade=0)
    wand, foam = Heap(), Heap()
    r = rot(0, 0, -0.30)
    pin(r @ (0, -0.05, 0), r @ (0, 0.34, 0), 0.032, "#8a6be0", 8, h=wand)
    rope([r @ (0.17 * math.sin(TAU * i / 16), 0.50 + 0.18 * math.cos(TAU * i / 16), 0) for i in range(16)], 0.038, "#a98cf4", 7, wand, True)
    v = [r @ (0.15 * math.sin(TAU * i / 14), 0.50 + 0.16 * math.cos(TAU * i / 14), 0) for i in range(14)]
    put(wand, v, [tuple(range(14))], [mix("#ffd0f2", "#c4f6ff", 0.5 + 0.5 * math.cos(TAU * i / 14)) for i in range(14)], normals=[(0, 0, 1)] * 14, shade=0)

    def bubble(q, at, s):
        ball(at, s, "#eafcff", "#c4a4f4", 10, 6, h=q, light="#ffffff")
        d = basis((-0.4, 0.6, 0.8), (0, 1, 0))
        spun([(s * 0.30, s * 0.985, "#ffffff"), (0, s * 1.02, "#ffffff")], 8, at, d, q)
        d = basis((0.5, -0.3, 0.8), (0, 1, 0))
        spun([(s * 0.22, s * 0.995, "#ffc4ee"), (0, s * 1.02, "#ffc4ee")], 8, at, d, q)
    bubble(foam, (-0.13, 0.06, 0.06), 0.15)
    bubble(foam, (0.04, 0.02, 0.15), 0.09)
    bubble(foam, (-0.02, 0.27, 0.02), 0.10)
    bubble(foam, (-0.22, 0.33, 0.02), 0.07)
    nodes["RockZ_a"] = (wand, (x + 0.06, y + 0.56, z - 0.04))
    nodes["PumpY_a"] = (foam, (x, y + 0.60, z))
    save("bubbles", nodes)


ALL = {"snow": snow, "fish": fish, "wood": wood, "ore": ore, "ball": ball_machine, "press": press, "spring": spring, "can": can, "lab": lab, "cream": cream, "feathers": feathers, "bubbles": bubbles}

if __name__ == "__main__":
    main(ALL)
