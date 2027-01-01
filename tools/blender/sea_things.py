"""Things of the galleon game (docs/references/sea_things.jpg, sea_marks.jpg): assets/models/sea/{barrel,chest,bottle,snowball,ring,buoy,pier,cross,wind_swirl,floe,
parcel,shovel,net,crate}.glb. Metres; what floats has its origin at the water line, what lies on land at the ground. Front = +z.
Usage: tools/blender/build.sh "sea_things.py [name ...]" """
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sea_land import (A, GRASS, ICE, ICE_DARK, ICE_LIGHT, SAND, SAND_DARK, SKIN, SNOW, SNOW_DARK, TAU, WOOD, WOOD_DARK, WOOD_LIGHT, Heap, box, disc, export, lathe, lin, loop, lump, mix,  # noqa: E402,F401
                      one_kind, out, outward, pier, polar, post, put, reset, rope, rot, shell, smooth, solid, stone)
import sea_land  # noqa: E402

GOLD, GOLD_DARK, GOLD_LIGHT = "#f6b92c", "#c07d14", "#ffe98a"
IRON, IRON_LIGHT = "#5a6272", "#9aa5b8"
RED, WHITE = "#ea453f", "#fffaf0"


def save(name, **nodes):
    for k, h in nodes.items():
        h, at = h if isinstance(h, tuple) else (h, (0, 0, 0))
        out(k, one_kind(h, "glow_both" if k == "Glow" else SKIN), at)
    export("sea/" + name)


def staves(around, base, dark):
    def f(a, k):
        return mix(base, dark, 0.30 * (0.5 + 0.5 * math.sin(a * around / 2)))
    return f


def barrel():
    """1.7 m high, a third under water."""
    h = Heap()
    n = 18
    prof = [(0.50, 0.0), (0.60, 0.20), (0.665, 0.45), (0.685, 0.85), (0.665, 1.25), (0.60, 1.50), (0.52, 1.70)]
    wood = staves(18, "#c07c40", "#7d4826")
    h.set(lathe(prof, wood, n), (0, 0, 0))
    h.set(lathe([(0.52, 1.70), (0.44, 1.71), (0.43, 1.60), (0.0, 1.60)], ["#d99b5c", "#d99b5c", "#8a5530", "#c98a50"], n), (0, 0, 0))
    h.set(lathe([(0.0, 0.0), (0.50, 0.0)], [WOOD_DARK, WOOD_DARK], n), (0, 0, 0))
    for y0, y1, r0, r1 in ((0.16, 0.34, 0.595, 0.645), (0.50, 0.68, 0.685, 0.695), (1.02, 1.20, 0.695, 0.685), (1.36, 1.54, 0.645, 0.590)):
        h.set(lathe([(r0 - 0.03, y0 - 0.01), (r0 + 0.035, y0), (r1 + 0.035, y1), (r1 - 0.03, y1 + 0.01)], ["#4b5262", IRON_LIGHT, IRON, "#4b5262"], n), (0, 0, 0))
        for k in range(4):
            a = TAU * k / 4 + 0.4
            h.set(lump((0.05, 0.05, 0.05), "#c3ccd9", IRON, 1, 5, 2, 0, low=-1), ((r0 + 0.045) * math.sin(a), (y0 + y1) / 2, (r0 + 0.045) * math.cos(a)))
    final = Heap().set(h, (0, -0.42, 0))
    save("barrel", Barrel=final)


def coin(h, at, turn, tilt, r=0.23):
    v = [(r * math.sin(TAU * i / 7), y, r * math.cos(TAU * i / 7)) for y in (0, 0.06) for i in range(7)] + [(0.62 * r * math.sin(TAU * i / 7), 0.062, 0.62 * r * math.cos(TAU * i / 7)) for i in range(7)]
    f = [(i, (i + 1) % 7, 7 + (i + 1) % 7, 7 + i) for i in range(7)] + [(7 + i, 7 + (i + 1) % 7, 14 + (i + 1) % 7, 14 + i) for i in range(7)] + [tuple(range(14, 21))]
    put(h, A(v) @ rot(turn, tilt).T + A(at), f, [lin(GOLD_DARK)] * 7 + [lin(GOLD_LIGHT)] * 7 + [lin(GOLD)], flat=True, shade=0.3)


def chest():
    """2 m wide, 1.35 m deep; its lid turns round x in the node Lid (rotation.x = -1.9 is wide open)."""
    h = Heap()
    w, d, y0, y1 = 2.0, 1.3, -0.45, 0.62
    t = 0.10
    for z, turn in ((d / 2 - t / 2, 0), (-d / 2 + t / 2, 0)):
        for k in range(3):
            q = (y1 - y0) / 3
            box((w - 0.06, q - 0.02, t), (0, y0 + q * (k + 0.5), z), mix(WOOD, WOOD_LIGHT, 0.25 * k), h=h)
    for x in (-w / 2 + t / 2 + 0.02, w / 2 - t / 2 - 0.02):
        for k in range(3):
            q = (y1 - y0) / 3
            box((t, q - 0.02, d - 0.08), (x, y0 + q * (k + 0.5), 0), mix(WOOD, WOOD_LIGHT, 0.12 + 0.2 * k), h=h)
    box((w - 0.1, 0.08, d - 0.1), (0, y0 + 0.05, 0), WOOD_DARK, h=h)
    for x in (-w / 2, w / 2):
        for z in (-d / 2, d / 2):
            box((0.20, y1 - y0 + 0.02, 0.20), (x * 0.965, (y0 + y1) / 2, z * 0.955), GOLD, top=GOLD_LIGHT, h=h)
    for y in (y0 + 0.07, y1 - 0.05):
        for z in (-d / 2, d / 2):
            box((w - 0.1, 0.15, 0.16), (0, y, z * 0.965), GOLD, top=GOLD_LIGHT, h=h)
        for x in (-w / 2, w / 2):
            box((0.16, 0.15, d - 0.1), (x * 0.975, y, 0), GOLD, top=GOLD_LIGHT, h=h)
    box((0.44, 0.50, 0.10), (0, y1 - 0.24, d / 2 + 0.09), GOLD_LIGHT, h=h, bevel=0.03)
    box((0.10, 0.20, 0.03), (0, y1 - 0.28, d / 2 + 0.145), "#5b3a14", h=h)
    # the treasure
    h.set(lump((0.86, 0.52, 0.42), GOLD, GOLD_DARK, 4, 12, 4, 0.05), (0, 0.30, 0))
    rnd = random.Random(5)
    for k in range(12):
        a, q = rnd.uniform(0, TAU), rnd.uniform(0.05, 0.85) ** 0.6
        x, z = 0.78 * q * math.sin(a), 0.44 * q * math.cos(a)
        coin(h, (x, 0.32 + 0.40 * math.sqrt(max(0, 1 - q * q)), z), rnd.uniform(0, 6), rnd.uniform(-0.6, 0.6))
    # the lid: a half barrel round x, its hinge at the back edge
    lid = Heap()
    n = 8
    r = d / 2 + 0.03
    arch = [(r * math.cos(math.pi * i / n), 0.46 * math.sin(math.pi * i / n) + 0.05) for i in range(n + 1)]
    half = w / 2 + 0.02

    def shell_(x0, x1, grow, color, dark):
        v, f, c = [], [], []
        for i in range(n):
            (za, ya), (zb, yb) = arch[i], arch[i + 1]
            for x in (x0, x1):
                v += [(x, ya * grow + 0, za * grow), (x, yb * grow, zb * grow)]
            b = 4 * i
            f.append((b, b + 2, b + 3, b + 1))
            c += [mix(color, dark, 0.35 * (i % 2))] * 4
        put(lid, v, f, A(c), flat=True, shade=0.5)
    shell_(-half, half, 1.0, WOOD_LIGHT, WOOD)
    for x in (-half + 0.06, half - 0.06, -0.42, 0.42):
        e = 0.11
        shell_(x - e, x + e, 1.055, GOLD, GOLD_LIGHT)
        for s in (-1, 1):
            v = [(x + s * e, y * g, z * g) for g in (0.98, 1.055) for z, y in arch]
            put(lid, v, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], [lin(GOLD_DARK)] * len(v), shade=0.2)
    for s in (-1, 1):  # the round ends
        v = [(s * half, 0, 0)] + [(s * half, y, z) for z, y in arch]
        put(lid, v, [(0, i + 1, i + 2) for i in range(n)], [lin(WOOD)] + [lin(WOOD_LIGHT)] * (n + 1), normals=[(s, 0, 0)] * len(v), shade=0.2)
    v = [(x, 0.03, z) for x, z in ((-half, -r), (half, -r), (half, r), (-half, r))]
    put(lid, v, [(0, 1, 2, 3)], [lin("#6b3f22")] * 4, normals=[(0, -1, 0)] * 4)
    for z in (-r, r):
        box((w + 0.1, 0.14, 0.12), (0, 0.08, z), GOLD, top=GOLD_LIGHT, h=lid)
    for x in (-half, half):
        box((0.12, 0.14, 2 * r), (x, 0.08, 0), GOLD, h=lid)
    box((0.40, 0.42, 0.12), (0, 0.10, r + 0.09), GOLD_LIGHT, h=lid, bevel=0.03)
    save("chest", Chest=h, Lid=(Heap().set(lid, (0, 0, r)), (0, y1 + 0.01, -r)))


def bottle():
    """2.3 m long, it leans and floats with 2 m over the water. The glass is painted, so nothing has to be transparent."""
    h = Heap()
    n = 16
    prof = [(0.0, 0.0), (0.42, 0.02), (0.55, 0.12), (0.58, 0.32), (0.58, 1.18), (0.50, 1.46), (0.30, 1.68), (0.22, 1.82), (0.22, 2.02)]

    def glass(a, k):
        g = 0.5 + 0.5 * math.sin(a * 2 + 0.6)
        return mix(mix("#58c2c8", "#b9f0ec", 0.25 + 0.75 * g ** 2), "#2f9fb0", 0.6 * (k < 2))
    h.set(lathe(prof, glass, n, shade=0.3), (0, 0, 0))
    h.set(lathe([(0.22, 1.98), (0.31, 2.00), (0.31, 2.12), (0.22, 2.14)], ["#8fdfe0", "#d8fbf8", "#d8fbf8", "#8fdfe0"], n), (0, 0, 0))
    h.set(lathe([(0.19, 2.10), (0.235, 2.42), (0.20, 2.46), (0.0, 2.46)], ["#a8713c", "#d39a5c", "#e6b87c", "#e6b87c"], 12), (0, 0, 0))
    # the letter shows through: a roll of paper set a little into the glass at the front
    letter = Heap()
    v, c, f = [], [], []
    m = 8
    for k, y in enumerate((0.22, 0.30, 0.68, 0.80, 1.16, 1.24)):
        for i in range(m + 1):
            a = -0.62 + 1.24 * i / m
            r = 0.600
            v.append((r * math.sin(a), y + 0.05 * math.sin(a * 4 + k) * (k in (0, 5)), r * math.cos(a)))
            c.append(mix("#fff0c8", "#d9b578", 0.75 * abs(a / 0.62) ** 3))
    for k in range(5):
        for i in range(m):
            f.append((k * (m + 1) + i, k * (m + 1) + i + 1, (k + 1) * (m + 1) + i + 1, (k + 1) * (m + 1) + i))
    put(letter, v, f, A(c), shade=0.2)
    rope([(0.62 * math.sin(a), 0.74, 0.62 * math.cos(a)) for a in np.linspace(-0.62, 0.62, 7)], 0.045, RED, 4, letter)
    for s in (-1, 1):
        rope([(0, 0.74, 0.66), (s * 0.13, 0.86, 0.68), (s * 0.20, 0.76, 0.66), (0, 0.74, 0.66)], 0.03, "#d23a36", 4, letter)
    h.set(letter)
    for a, y0, y1, w in ((-1.0, 0.45, 1.20, 0.10), (-0.80, 0.95, 1.22, 0.06), (1.05, 0.30, 0.62, 0.06)):  # shine
        v = [(0.595 * math.sin(a + s * w), y, 0.595 * math.cos(a + s * w)) for y in (y0, y1) for s in (-1, 1)]
        put(h, v, [(0, 1, 3, 2)], [lin("#ffffff")] * 4, shade=0)
    r = Heap().set(h, (0, 0, 0), 0, 1.0, None, 0.0, 0.30)
    save("bottle", Bottle=Heap().set(r, (0.25, -0.35, 0)))


def snowball():
    """Radius 0.5: the game makes it larger or smaller."""
    h = Heap()
    v, f = [], []
    n, m = 14, 9
    for k in range(m + 1):
        b = -math.pi / 2 + math.pi * k / m
        for i in range(n):
            a = TAU * i / n
            r = 0.5 * (1 + 0.035 * math.sin(3 * a + 2 * b) * math.sin(2.3 * b + a) + 0.02 * math.sin(5 * a - 3 * b))
            v.append((r * math.cos(b) * math.sin(a), r * math.sin(b), r * math.cos(b) * math.cos(a)))
    for k in range(m):
        for i in range(n):
            f.append((k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i))
    c = [mix(SNOW, "#bcd9f4", max(0, 0.25 - p[1] * 1.3) + 0.12 * (math.sin(p[0] * 14) * math.sin(p[2] * 13 + p[1] * 9) > 0.35)) for p in v]
    put(h, v, f, A(c), shade=0.3)
    save("snowball", Snowball=h)


def torus(h, R, r, color, around=32, sides=12, squash=1.0, y=0.0):
    v, c, f = [], [], []
    for i in range(around):
        a = TAU * i / around
        for k in range(sides):
            b = TAU * k / sides
            q = R + r * math.cos(b)
            v.append((q * math.sin(a), y + r * squash * math.sin(b), q * math.cos(a)))
    for i in range(around):
        for k in range(sides):
            j, l = (i + 1) % around, (k + 1) % sides
            f.append((i * sides + k, j * sides + k, j * sides + l, i * sides + l))
            c.append(lin(color(i)))
    n = []
    for i in range(around):
        for k in range(sides):
            n.append((math.sin(TAU * i / around) * math.cos(TAU * k / sides), math.sin(TAU * k / sides), math.cos(TAU * i / around) * math.cos(TAU * k / sides)))
    return put(h, v, f, A(c), normals=n, shade=0.45)


def ring():
    """A lifebuoy, 2.2 m."""
    h = Heap()
    torus(h, 0.78, 0.33, lambda i: RED if (i // 4) % 2 else WHITE, 32, 12, 0.9, 0.06)
    pts = []
    for i in range(32):
        a = TAU * i / 32
        s = 0.5 - 0.5 * math.cos(4 * a)
        pts.append((1.13 * math.sin(a) * (1 + 0.05 * s), 0.06 - 0.09 * s, 1.13 * math.cos(a) * (1 + 0.05 * s)))
    rope(pts, 0.045, "#e0b878", 4, h, True)
    for k in range(4):
        a = TAU * k / 4
        rope([(( 0.78 + 0.36 * math.cos(b)) * math.sin(a), 0.06 + 0.33 * math.sin(b), (0.78 + 0.36 * math.cos(b)) * math.cos(a)) for b in np.linspace(-1.0, 1.0, 5)], 0.07, "#c92f2e", 4, h)
    save("ring", Ring=h)


def buoy():
    """A bell buoy, 4 m high. Node Bell swings, Glow is its lamp."""
    h, glow, bell = Heap(), Heap(), Heap()
    n = 24
    for r0, y0, r1, y1 in ((1.0, -0.75, 1.18, -0.45), (1.18, -0.45, 1.25, -0.05), (1.25, 0.0, 1.22, 0.38), (1.22, 0.38, 1.02, 0.55), (1.02, 0.55, 0.0, 0.62)):
        v = [(r * math.sin(TAU * i / n), y, r * math.cos(TAU * i / n)) for r, y in ((r0, y0), (r1, y1)) for i in range(n)]
        put(h, v, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], [lin(RED if y0 < -0.04 or (i // 3) % 2 else WHITE) for i in range(n)], normals=[(math.sin(TAU * i / n), 0.1 + (r0 - r1) * 1.6, math.cos(TAU * i / n)) for _ in (0, 1) for i in range(n)], shade=0.4)
    h.set(lathe([(1.27, -0.07), (1.29, -0.02), (1.25, 0.02)], ["#b32c2c"] * 3, n), (0, 0, 0))
    for k in range(4):
        a = TAU * k / 4 + math.pi / 4
        s, c = math.sin(a), math.cos(a)
        post((0.86 * s, 0.5, 0.86 * c), (0.42 * s, 2.55, 0.42 * c), 0.075, RED, 6, h=h)
        h.set(lathe([(0.16, 0.0), (0.15, 0.08), (0.0, 0.10)], [IRON] * 3, 7), (0.86 * s, 0.54, 0.86 * c))
        b = a + math.pi / 2
        post((0.66 * s, 1.45, 0.66 * c), (0.66 * math.sin(b), 1.45, 0.66 * math.cos(b)), 0.045, RED, 4, h=h)
    h.set(lathe([(0.52, 2.50), (0.54, 2.66), (0.0, 2.68)], ["#c9332f", RED, RED], 14), (0, 0, 0))
    rope([(0.50 * math.sin(TAU * i / 12), 2.98, 0.50 * math.cos(TAU * i / 12)) for i in range(12)], 0.045, IRON, 4, h, True)
    for k in range(6):
        a = TAU * k / 6
        post((0.40 * math.sin(a), 2.66, 0.40 * math.cos(a)), (0.50 * math.sin(a), 2.98, 0.50 * math.cos(a)), 0.03, IRON, 3, h=h)
    glow.set(lathe([(0.20, 2.68), (0.33, 2.88), (0.33, 3.14), (0.20, 3.36)], ["#ffd35c", "#fff4bc", "#fffbe2", "#ffd35c"], 12, kind="glow"), (0, 0, 0))
    h.set(lathe([(0.40, 3.34), (0.40, 3.40), (0.27, 3.60), (0.08, 3.70), (0.0, 3.70)], [IRON_LIGHT, IRON_LIGHT, IRON, IRON, IRON], 12), (0, 0, 0))
    rope([(0.13 * math.sin(TAU * i / 8), 3.84 + 0.13 * math.cos(TAU * i / 8), 0) for i in range(8)], 0.035, IRON, 4, h, True)
    bell.set(lathe([(0.0, -0.66), (0.34, -0.66), (0.38, -0.74), (0.40, -0.70), (0.30, -0.52), (0.24, -0.24), (0.13, -0.10), (0.0, -0.08)], [GOLD_DARK, GOLD_DARK, GOLD, GOLD_LIGHT, GOLD, GOLD_LIGHT, GOLD, GOLD], 14), (0, 0, 0))
    bell.set(lump((0.10, 0.10, 0.10), IRON_LIGHT, IRON, 1, 6, 4, 0, low=-1.3), (0, -0.80, 0))
    post((0, -0.12, 0), (0, 0.06, 0), 0.05, IRON, 5, h=bell)
    save("buoy", Buoy=h, Bell=(bell, (0, 2.48, 0)), Glow=glow)


def pier_piece():
    """4 m wide, 6 m long along z, its boards at 1.2 m; the pieces can stand one behind the other."""
    h = Heap()
    pier(h, Heap(), 0, -3, 3, 1.2, 3.6)
    save("pier", Pier=h)


def cross():
    """A big X of red boards lying on the sand, 3.4 m."""
    h = Heap()
    h.set(sand_heap(2.35, 0.20), (0, 0, 0))
    for turn, y in ((math.pi / 4, 0.24), (-math.pi / 4, 0.40)):
        board(h, 3.9, 0.82, 0.22, y, turn)
    for x, z in ((0, 0), (0.24, 0.1), (-0.2, -0.14)):
        h.set(lump((0.09, 0.09, 0.06), "#f0c8a8", "#8f2622", 1, 6, 2, 0), (x, 0.51, z))
    h.set(shell(0.26), (1.5, 0.10, 0.5), 0.6)
    h.set(stone(0.22, 0.18, 3), (-1.6, 0.05, 0.2))
    save("cross", Cross=h)


def sand_heap(r, tall, seed=1.0):
    return lathe([(r, -0.12), (r * 0.72, tall * 0.55), (r * 0.40, tall), (0, tall * 1.05)], [SAND_DARK, SAND, SAND, "#fff0c4"], 16, lambda a, k: 1 + 0.07 * math.sin(3 * a + seed) + 0.05 * math.sin(5 * a + 2 * seed), shade=0.3)


def board(h, long, wide, thick, y, turn, color=RED, dark="#b82a2a", light="#ff8072"):
    """A board with ragged ends and painted grain, lying flat."""
    r = rot(turn)
    n = 6
    zs = [-long / 2 + long * i / n for i in range(n + 1)]
    lanes = [-0.5, -0.18, 0.16, 0.5]
    for i in range(3):
        a, b = lanes[i] * wide, lanes[i + 1] * wide
        e0, e1 = [0.0, 0.14, -0.05][i], [0.10, -0.08, 0.05][i]
        for k in range(n):
            z0, z1 = zs[k] - (e0 if k == 0 else 0), zs[k + 1] + (e1 if k == n - 1 else 0)
            v = [(a, y, z0), (b, y, z0), (b, y, z1), (a, y, z1)]
            tone = mix(color, dark if (i + k) % 2 else light, 0.22 + 0.10 * ((i * 5 + k * 3) % 4))
            put(h, A(v) @ r.T, [(0, 1, 2, 3)], [tone] * 4, up=True, shade=0.1)
        for z, s in ((zs[0] - e0, -1), (zs[-1] + e1, 1)):
            v = [(a, y, z), (b, y, z), (b, y - thick, z), (a, y - thick, z)]
            put(h, A(v) @ r.T, [(0, 1, 2, 3)], [lin("#ffab94"), lin("#ffab94"), lin(dark), lin(dark)], normals=[r @ (0, 0, s)] * 4, shade=0)
    for s in (-1, 1):
        v = [(s * wide / 2, q, z) for q in (y, y - thick) for z in (zs[0], zs[-1])]
        put(h, A(v) @ r.T, [(0, 1, 3, 2)], [lin(color), lin(color), lin(dark), lin(dark)], normals=[r @ (s, 0, 0)] * 4, shade=0.2)


def wind_swirl():
    """A ring of wind lying over the water, 9 m wide, 3.4 m high; the game turns the node Swirl round y (against the clock) and makes it see-through if it likes."""
    h = Heap()
    for k, (r0, y0, y1, long, wide, start) in enumerate(((4.2, 0.35, 1.5, 4.6, 0.95, 0.0), (3.7, 1.0, 2.6, 4.4, 1.05, 2.2), (3.2, 0.7, 3.3, 4.0, 0.80, 4.3), (4.5, 0.2, 0.7, 2.4, 0.45, 3.4), (2.2, 0.9, 1.6, 3.4, 0.55, 1.0))):
        n = 22
        v, c, f = [], [], []
        for i in range(n + 1):
            t = i / n
            a = start + long * t
            w = wide * math.sin(math.pi * t ** 0.75) ** 0.8 + 0.01
            r = r0 * (1 - 0.28 * t)
            y = y0 + (y1 - y0) * t
            for q, up in ((-0.5, 0.0), (0.0, 0.32), (0.5, 0.0)):
                rr = r + q * w * 0.75 + up * w * 0.6
                v.append((rr * math.sin(a), y + q * w * 1.0, rr * math.cos(a)))
                c.append(mix("#f6fcff", "#a9d2ee", {-0.5: 0.85, 0.0: 0.05, 0.5: 0.35}[q]))
        for i in range(n):
            for j in range(2):
                f.append((i * 3 + j, (i + 1) * 3 + j, (i + 1) * 3 + j + 1, i * 3 + j + 1))
        put(h, v, f, A(c), shade=0)
    clouds = Heap()
    for a, y, s in ((0.9, 1.0, 0.85), (4.0, 2.4, 0.75), (2.7, 0.7, 0.55)):
        for dx, dy, q in ((0, 0.15, 1.0), (0.8, 0, 0.66), (-0.8, 0, 0.70), (0.35, 0.45, 0.62)):
            e = A((math.cos(a), 0, -math.sin(a))) * dx * s
            clouds.set(lump((q * s, q * s * 0.8, q * s * 0.8), "#ffffff", "#c4dff4", 2, 7, 3, 0.03, low=-1.2), (4.1 * math.sin(a) + e[0], y + dy * s, 4.1 * math.cos(a) + e[2]))
    save("wind_swirl", Swirl=one_kind(h, SKIN), Clouds=clouds)


def floe():
    """An ice floe, 5 m, its top 0.45 m over the water."""
    h = Heap()
    ring = loop(polar([2.6, 2.3, 2.75, 2.4, 2.6, 2.2, 2.7, 2.35, 2.55]), 0.62)
    n = outward(ring)
    m = len(ring)
    rows = [(-1.5, 0.40, SNOW), (-0.30, 0.47, SNOW), (-0.05, 0.40, "#eef8ff"), (0.03, 0.22, "#d2ecfb"), (-0.02, 0.10, ICE_LIGHT), (0.16, -0.12, ICE), (-0.30, -1.0, ICE_DARK)]
    v = [(x + a * d + (0.0 if k != 3 else 0.05 * math.sin(i * 1.9)), y - (0.07 * math.sin(i * 2.3) if k == 3 else 0), z + b * d) for k, (d, y, _) in enumerate(rows) for i, ((x, z), (a, b)) in enumerate(zip(ring, n))]
    c = [mix(col, ICE_LIGHT if k < 4 else "#ffffff", 0.28 * (math.sin(i * 1.7) > 0.2) * (k > 2)) for k, (_, _, col) in enumerate(rows) for i in range(m)]
    f = [(k * m + i, (k + 1) * m + i, (k + 1) * m + (i + 1) % m, k * m + (i + 1) % m) for k in range(len(rows) - 1) for i in range(m)]
    v.append((0, 0.42, 0))
    c.append(lin(SNOW))
    f += [(len(v) - 1, i, (i + 1) % m) for i in range(m)]
    a, b, q = (A(v[i]) for i in f[0][:3])
    if np.cross(b - a, q - a)[1] < 0:
        f = [t[::-1] for t in f]
    put(h, v, f, A(c), shade=0.25)
    for x, z, r in ((1.4, -1.2, 0.36), (-1.6, -0.7, 0.28), (1.0, -1.65, 0.22)):
        h.set(lump((r, r, r * 0.7), "#e4f5ff", ICE, 3, 6, 3, 0.15, True), (x, 0.42, z))
    save("floe", Floe=h)


def parcel():
    """A parcel with a red bow, 1.3 m wide; it stands on the ground."""
    h = Heap()
    w, t, d = 1.35, 0.95, 1.05
    box((w, t, d), (0, t / 2, 0), "#d9a96c", h=h, bevel=0.06, top="#eac58c")
    for s in (-1, 1):
        put(h, [(-w / 2 + 0.1, t - 0.12, s * (d / 2 + 0.006)), (w / 2 - 0.1, t - 0.12, s * (d / 2 + 0.006)), (0, t * 0.42, s * (d / 2 + 0.006))], [(0, 1, 2)], [lin("#e6bd84"), lin("#e6bd84"), lin("#c8935a")], normals=[(0, 0, s)] * 3, shade=0)
    for (sx, sz) in ((0.11, d + 0.05), (w + 0.05, 0.11)):
        box((sx, t + 0.03, sz), (0, t / 2 + 0.005, 0), RED, h=h, top="#ff6a5e")
    for s in (-1, 1):
        rope([(0, t + 0.03, 0), (s * 0.20, t + 0.32, 0.02), (s * 0.44, t + 0.34, 0.02), (s * 0.46, t + 0.14, 0.04), (s * 0.2, t + 0.06, 0.02), (0, t + 0.05, 0)], 0.055, RED, 5, h)
        rope([(0, t + 0.06, 0), (s * 0.22, t + 0.05, 0.26), (s * 0.34, t + 0.05, 0.46)], 0.05, "#d23a36", 4, h)
    h.set(lump((0.11, 0.11, 0.11), "#ff6a5e", "#c92f2e", 1, 7, 4, 0, low=-1.0), (0, t + 0.09, 0))
    # the label
    colors = ("#ff9db0", "#fff3c0", "#8fd8c8", "#ffc46a")
    for k in range(4):
        x0, x1 = 0.22 + 0.11 * k, 0.33 + 0.11 * k
        put(h, [(x0, t * 0.42 - 0.12 + 0.04 * k, d / 2 + 0.05), (x1, t * 0.42 - 0.08 + 0.04 * k, d / 2 + 0.05), (x1, t * 0.42 + 0.20 + 0.04 * k, d / 2 + 0.05), (x0, t * 0.42 + 0.16 + 0.04 * k, d / 2 + 0.05)], [(0, 1, 2, 3)], [lin(colors[k])] * 4, normals=[(0, 0, 1)] * 4, shade=0)
    save("parcel", Parcel=h)


def shovel():
    """1.35 m long; its origin is the tip of the blade, the handle goes up."""
    h = Heap()
    v, c = [], []
    outline = [(0, 0.0), (0.17, 0.08), (0.24, 0.24), (0.24, 0.46), (0.13, 0.52)]
    pts = outline + [(-x, y) for x, y in outline[:0:-1]]
    for z, k in ((0.03, 0.10), (-0.03, 0.5)):
        for x, y in pts:
            v.append((x, y, z - 0.10 * (abs(x) / 0.24) ** 2 * -1 - 0.05 * (1 - y)))
            c.append(mix("#ffd23c", "#e09a18", k + 0.4 * (abs(x) < 0.05)))
    m = len(pts)
    f = [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))] + [(i, m + i, m + (i + 1) % m, (i + 1) % m) for i in range(m)]
    put(h, v, f, A(c), flat=True, shade=0.4)
    rope([(0, 0.24, 0.02), (0, 0.44, 0.03), (0, 0.62, 0.0)], 0.055, "#f0b428", 7, h, sizes=[0.02, 0.05, 0.065])
    post((0, 0.55, 0), (0, 1.02, 0), 0.05, "#c98a50", 8, h=h)
    post((0, 0.96, 0), (0, 1.08, 0), 0.075, RED, 8, h=h)
    rope([(0, 1.05, 0), (-0.13, 1.14, 0), (-0.17, 1.32, 0), (0, 1.35, 0), (0.17, 1.32, 0), (0.13, 1.14, 0)], 0.048, RED, 6, h, True)
    save("shovel", Shovel=h)


def net():
    """A landing net on a long pole, 3 m: origin at the end of the handle, the pole along +z, the hoop at its far end."""
    h = Heap()
    post((0, 0, 0), (0, 0, 2.0), 0.055, "#c98a50", 7, h=h, foot=True)
    post((0, 0, 0), (0, 0, 0.35), 0.075, "#3c8fd0", 8, h=h, foot=True)
    hoop = [(0.52 * math.sin(TAU * i / 16), 0, 2.5 - 0.52 * math.cos(TAU * i / 16)) for i in range(16)]
    rope(hoop, 0.05, "#e9b838", 5, h, True)
    rows = []
    for k, (r, y) in enumerate(((0.52, 0.0), (0.47, -0.25), (0.36, -0.48), (0.18, -0.62))):
        rows.append([(r * math.sin(TAU * i / 10), y, 2.5 - r * math.cos(TAU * i / 10)) for i in range(10)])
        if k:
            rope(rows[-1], 0.018, "#fff6df", 3, h, True)
    for i in range(10):
        rope([row[i] for row in rows] + [(0, -0.64, 2.5)], 0.018, "#fff6df", 3, h)
    save("net", Net=h)


def crate():
    """A floating box, 1.6 m, two thirds over the water."""
    h = Heap()
    s = 1.6
    box((s * 0.92, s * 0.92, s * 0.92), (0, 0.25, 0), "#c98f52", h=h)
    e = 0.2
    for y in (0.25 - s / 2 + e / 2, 0.25 + s / 2 - e / 2):
        for k in range(4):
            a = k * math.pi / 2
            box((s, e, e), (math.sin(a) * (s - e) / 2, y, math.cos(a) * (s - e) / 2), "#a5693a", a, h=h, bevel=0.03)
    for k in range(4):
        a = k * math.pi / 2
        r = rot(a)
        box((e, s - 2 * e, e), r @ (s / 2 - e / 2, 0, s / 2 - e / 2) + (0, 0.25, 0), "#b87a44", a, h=h)
        box((e * 0.9, (s - e) * 1.25, 0.08), r @ (0, 0, s * 0.46 + 0.03) + (0, 0.25, 0), "#b87a44", a, 0, 0.78, h=h)
        for x in (-0.35, 0.35):
            box((0.03, s * 0.8, 0.02), r @ (x, 0, s * 0.462) + (0, 0.25, 0), "#8a5a34", a, h=h)
    save("crate", Crate=h)


# --- battles ---

def sword():
    """A wooden toy sword, 1.15 m: origin in the hand, the blade goes up."""
    h = Heap()
    v, c = [], []
    outline = [(0.085, 0.14), (0.10, 0.60), (0.085, 0.84), (0.0, 1.0), (-0.085, 0.84), (-0.10, 0.60), (-0.085, 0.14)]
    for z, k in ((0.028, 0.0), (-0.028, 0.35)):
        for x, y in outline:
            v.append((x, y, z))
            c.append(mix("#ffe3a8", "#d69a55", k + 0.3 * (y < 0.3)))
    m = len(outline)
    f = [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))] + [(i, m + i, m + (i + 1) % m, (i + 1) % m) for i in range(m)]
    put(h, v, f, A(c), flat=True, shade=0.3)
    box((0.40, 0.085, 0.12), (0, 0.12, 0), RED, h=h, bevel=0.02)
    post((0, -0.15, 0), (0, 0.10, 0), 0.052, "#3c8fd0", 8, h=h, foot=True)
    h.set(lump((0.085, 0.085, 0.085), GOLD, GOLD_DARK, 1, 8, 4, 0, low=-1), (0, -0.18, 0))
    save("sword", Sword=h)


def boom():
    """A barrel full of fireworks: red, a big star on it, rockets look out. A third under water."""
    h = Heap()
    prof = [(0.56, 0.0), (0.68, 0.20), (0.76, 0.50), (0.78, 0.92), (0.76, 1.34), (0.68, 1.62), (0.60, 1.80)]
    h.set(lathe(prof, staves(16, "#f0514a", "#b52a30"), 18), (0, 0, 0))
    h.set(lathe([(0.60, 1.80), (0.50, 1.81), (0.49, 1.62), (0.0, 1.62)], ["#ffb35c", "#ffb35c", "#7a2a22", "#5a2018"], 18), (0, 0, 0))
    h.set(lathe([(0.0, 0.0), (0.56, 0.0)], [WOOD_DARK, WOOD_DARK], 14), (0, 0, 0))
    for y0, y1, r0, r1 in ((0.18, 0.38, 0.67, 0.735), (1.42, 1.62, 0.735, 0.675)):
        h.set(lathe([(r0 - 0.03, y0 - 0.01), (r0 + 0.04, y0), (r1 + 0.04, y1), (r1 - 0.03, y1 + 0.01)], [GOLD_DARK, GOLD_LIGHT, GOLD, GOLD_DARK], 18), (0, 0, 0))
    for side in range(3):  # a yellow star on three sides
        r = rot(TAU * side / 3)
        star = [(0.34 * (1.0 if i % 2 == 0 else 0.46) * math.sin(TAU * i / 10), 0.90 + 0.34 * (1.0 if i % 2 == 0 else 0.46) * math.cos(TAU * i / 10), 0) for i in range(10)]
        pts = [(x, y, math.sqrt(0.84 ** 2 - x * x)) for x, y, _ in star] + [(0, 0.90, 0.88)]
        put(h, A(pts) @ r.T, [(i, (i + 1) % 10, 10) for i in range(10)] + [((i + 1) % 10, i, 10) for i in range(10)], A([lin("#ffd23c")] * 10 + [lin("#fff2b0")]), flat=True, shade=0.1)
    for x, z, top, color in ((0.20, 0.12, 2.45, "#49b6f0"), (-0.22, 0.06, 2.60, "#ffd23c"), (0.02, -0.24, 2.38, "#7bdc62")):
        post((x, 1.5, z), (x * 1.3, top - 0.35, z * 1.3), 0.11, color, 8, h=h)
        post((x * 1.3, top - 0.35, z * 1.3), (x * 1.38, top, z * 1.38), 0.17, "#ff5f6d", 8, r2=0.01, h=h)
    final = Heap().set(h, (0, -0.5, 0))
    save("boom", Boom=final)


def heap():
    """A hill of snow over a whole ship: 1 m long (z), 1 m wide, 1 m high; the game stretches it. Bottom open."""
    h = Heap()
    v, f = [], []
    n, m = 26, 9
    for k in range(m + 1):
        t = k / m
        for i in range(n):
            a = TAU * i / n
            r = 0.5 * math.cos(t * math.pi / 2) ** 0.62 * (1 + 0.10 * math.sin(3 * a + 4 * t) + 0.07 * math.sin(5 * a - 3 * t + 1))
            y = math.sin(t * math.pi / 2) ** 1.15 * (0.94 + 0.10 * math.sin(2 * a + 1.3)) - 0.06 * (1 - t) * math.sin(4 * a)
            v.append((r * math.sin(a), max(-0.02, y), r * math.cos(a)))
    for k in range(m):
        for i in range(n):
            f.append((k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i))
    put(h, v, f, A([mix(SNOW, "#b9d6f2", 0.45 * max(0, 1 - p[1] * 2.2) + 0.10 * (math.sin(p[0] * 23) * math.sin(p[2] * 19) > 0.3)) for p in v]), shade=0.35)
    save("heap", Heap=h)


def banner(h, color, dark, border=None, wide=1.5, tall=1.0, pole=2.3):
    """A pole with a cloth that waves (along +z), seen from both sides."""
    post((0, 0, 0), (0, pole, 0), 0.05, "#a5693a", 7, h=h, foot=True)
    h.set(lump((0.10, 0.10, 0.10), GOLD, GOLD_DARK, 1, 7, 4, 0, low=-1), (0, pole + 0.05, 0))
    n, m = 12, 4
    pts, c, f = [], [], []
    for j in range(m + 1):
        for i in range(n + 1):
            t = i / n
            pts.append((0.10 * math.sin(t * 6.2) * t, pole - 0.10 - tall * j / m - 0.06 * t, 0.04 + wide * t - 0.22 * (i == n) * (j == m // 2)))
            c.append(lin(border) if border and (j in (0, m) or i == n) else mix(color, dark, 0.45 * (math.sin(t * 6.2 + 0.8) < -0.2)))
    for j in range(m):
        for i in range(n):
            a = j * (n + 1) + i
            f += [(a, a + 1, a + n + 2, a + n + 1), (a + n + 1, a + n + 2, a + 1, a)]
    put(h, pts, f, A(c), shade=0.1)


def white():
    h = Heap()
    banner(h, "#ffffff", "#cfe0f2", None, 1.7, 1.15, 2.6)
    save("white", White=h)


def trophy(kind):
    """The flag of a beaten ship with its picture, made of soft flat drops on both sides."""
    color, dark, rim, drops = {
        # (along, up, half width, half height, roll, colour): 0, 0 = the middle of the cloth
        "gull": ("#3f9be8", "#2a72c4", "#ffffff", [(-0.20, 0.06, 0.27, 0.085, 0.55, "w"), (0.20, 0.06, 0.27, 0.085, -0.55, "w"), (0.0, -0.06, 0.12, 0.15, 0, "w"), (0.0, 0.06, 0.05, 0.05, 0, "#ffb02e")]),
        "crab": ("#ffc23c", "#e89a1e", "#e8483f", [(0, -0.10, 0.24, 0.16, 0, "#e8483f"), (-0.30, 0.14, 0.12, 0.15, 0.4, "#e8483f"), (0.30, 0.14, 0.12, 0.15, -0.4, "#e8483f"), (-0.09, 0.10, 0.05, 0.08, 0, "w"), (0.09, 0.10, 0.05, 0.08, 0, "w")]),
        "walrus": ("#2fa59a", "#1f7f78", "#fff2c8", [(0, 0.14, 0.24, 0.16, 0, "#8a5a3c"), (-0.11, 0.03, 0.14, 0.10, 0, "#d9a67c"), (0.11, 0.03, 0.14, 0.10, 0, "#d9a67c"), (-0.11, -0.19, 0.045, 0.17, 0.1, "w"), (0.11, -0.19, 0.045, 0.17, -0.1, "w"), (0, 0.11, 0.06, 0.04, 0, "k")]),
        "bear": ("#e8574f", "#b93a3c", "#ffe08a", [(0, -0.10, 0.20, 0.16, 0, "w"), (-0.25, 0.10, 0.07, 0.10, 0.4, "w"), (-0.09, 0.21, 0.07, 0.10, 0.1, "w"), (0.09, 0.21, 0.07, 0.10, -0.1, "w"), (0.25, 0.10, 0.07, 0.10, -0.4, "w")]),
        "fox": ("#3b4a8c", "#283466", "#ffb02e", [(0, -0.02, 0.25, 0.19, 0, "#ff8a3c"), (-0.19, 0.19, 0.08, 0.14, 0.35, "#ff8a3c"), (0.19, 0.19, 0.08, 0.14, -0.35, "#ff8a3c"), (-0.11, -0.09, 0.11, 0.09, 0, "w"), (0.11, -0.09, 0.11, 0.09, 0, "w"), (0, -0.13, 0.05, 0.045, 0, "k")]),
        "octopus": ("#a45be0", "#7a3cb4", "#ffd23c", [(0, 0.12, 0.20, 0.20, 0, "#ffd0f0"), (-0.27, -0.12, 0.06, 0.19, 0.9, "#ffd0f0"), (-0.10, -0.19, 0.06, 0.17, 0.3, "#ffd0f0"), (0.10, -0.19, 0.06, 0.17, -0.3, "#ffd0f0"), (0.27, -0.12, 0.06, 0.19, -0.9, "#ffd0f0"), (-0.07, 0.12, 0.035, 0.05, 0, "k"), (0.07, 0.12, 0.035, 0.05, 0, "k")]),
    }[kind]
    h = Heap()
    banner(h, color, dark, rim)
    for k, (along, up, a, b, roll, tone) in enumerate(drops):
        tone = {"w": "#ffffff", "k": "#26304a"}.get(tone, tone)
        t = (0.75 + along * 1.15) / 1.5
        small = lump((0.075 + 0.012 * k, b * 1.1, a * 1.1), tone, tone, 1, 10, 4, 0, low=-1)
        h.set(small, (0.10 * math.sin(t * 6.2) * t, 2.3 - 0.60 + up * 1.15, 0.04 + 1.5 * t), tilt=roll)
    save("trophy_" + kind, Trophy=h)


ALL = {"barrel": barrel, "chest": chest, "bottle": bottle, "snowball": snowball, "ring": ring, "buoy": buoy, "pier": pier_piece, "cross": cross, "wind_swirl": wind_swirl,
       "floe": floe, "parcel": parcel, "shovel": shovel, "net": net, "crate": crate, "sword": sword, "boom": boom, "heap": heap, "white": white,
       **{"trophy_" + k: (lambda k=k: trophy(k)) for k in ("gull", "crab", "walrus", "bear", "fox", "octopus")}}

if __name__ == "__main__":
    os.makedirs(os.path.join(sea_land.OUT, "sea"), exist_ok=True)
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for one in names or ALL:
        reset()
        ALL[one]()
