"""The waterfall in the valley of the dinosaurs -> assets/models/kart/world_falls.glb and .json (docs/references/kart_tracks_dino.jpg, on the left): a sandy road round
a long pond, over a wooden bridge; the shortcut runs behind the falling water. Shared with the other two: kart_valley.py, animals and plants: kart_beasts.py.
Usage: tools/blender/build.sh kart_falls.py"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kart_beasts as beasts  # noqa: E402
import kart_dino as dino  # noqa: E402
import kart_road as kit  # noqa: E402
import kart_valley as valley  # noqa: E402
from kart_soft import A, TAU, Heap, ball, lin, lump, mix, node, rope, smooth  # noqa: E402
from shapes import reset  # noqa: E402

WATER = -1.5
BRIDGE = (325, 354)             # the main road runs over the water here
CLIFF = (47, 124)               # metres of the shortcut: the green rocks beside it
MIDDLE, WIDE = 85.0, 13.5       # the falling water: its middle and half of its width, along the shortcut
HIGH = 15.0                     # the edge of the cliff over the shortcut
GATES = (59, 111)
# the water: lines of (x, z, half as wide)
POND = (((10, -45.5, 6.0), (28, -44.5, 8.2), (43, -47, 5.0)), ((28, -44, 7.5), (25, -27, 6.8), (23, -10, 8), (22, 8, 15), (28, 34, 20), (34, 56, 15)), ((24, 22, 15), (-12, 34, 13), (-36, 52, 9.5)))
STANDS = [(8, 1), (22, 1), (745, 1), (734, -1)]


def water(x, z):
    """How far from the water: below zero in it."""
    best = 1e9
    for line in POND:
        for (ax, az, aw), (bx, bz, bw) in zip(line, line[1:]):
            dx, dz = bx - ax, bz - az
            t = min(1.0, max(0.0, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz)))
            best = min(best, math.hypot(x - ax - dx * t, z - az - dz * t) - aw - (bw - aw) * t)
    return best + 0.5 * math.sin(x * 0.23) * math.cos(z * 0.31)


def height(track):
    def f(x, z, gap, level):
        far = float(smooth(4, 40, gap))
        out = track.near(x, z)[1] > 0
        y = level * (1 - far) + far * ((2.5 + 0.10 * max(0, gap - 20)) if out else 1.0) + (0.35 + 1.2 * far * out) * dino.hills(x, z) * float(smooth(1.0, 9, gap))
        bank = float(smooth(-2.0, 3.6, water(x, z)))
        return (WATER - 1.5) * (1 - bank) + y * bank
    return f


def grass(x, z, gap, y, n):
    c = mix("#86d24c", "#58b23e", 0.5 + 0.5 * math.sin(x * 0.21 + 1.3 * math.sin(z * 0.13)) * math.cos(z * 0.17))
    c = mix(c, "#b4e45e", 0.55 * max(0.0, math.sin(x * 0.11 - z * 0.15)))
    c = mix(c, "#36964a", 0.5 * float(smooth(10, 40, gap)))
    w = water(x, z)
    c = mix(c, "#d9b56c", 0.75 * float(1 - smooth(0.3, 1.9 + 0.7 * math.sin(x * 0.9 + z), gap)))
    c = mix(c, "#e9cd8a", 0.95 * float(1 - smooth(0.6, 3.2, w)))
    c = mix(c, "#a98a6c", 0.85 * float(1 - smooth(0.66, 0.82, n[1])))
    return c * (0.80 + 0.20 * n[1])


def wet_stone(s, u, h):
    """The path behind the water: cool wet stones with ripples of light."""
    c = mix("#8fc3cf", "#6fa6bb", 0.5 + 0.5 * math.sin(s * 1.1 + 2.0 * math.sin(u * 0.9)))
    c = mix(c, "#d8f6f8", 0.5 * max(0.0, math.sin(s * 0.55 - u * 0.8 + math.sin(u))))
    return mix(c, "#e6fbff", 0.6 * float(smooth(0.72, 1.0, abs(u / h))))


def sea(world):
    """All the water in one net, wider than its bed, and the stream on the cliff that feeds the fall."""
    v, c, f = [], [], []
    cell = 3.2
    index = {}

    def corner(i, j):
        if (i, j) not in index:
            index[i, j] = len(v)
            x, z = i * cell, j * cell
            w = water(x, z)
            v.append((x, WATER, z))
            c.append(mix("#46bcd6", "#a8f0ea", float(smooth(-5, 1.5, w))))
        return index[i, j]
    for i in range(-20, 24):
        for j in range(-18, 27):
            if water((i + 0.5) * cell, (j + 0.5) * cell) < 3.6:
                f.append((corner(i, j), corner(i + 1, j), corner(i + 1, j + 1), corner(i, j + 1)))
    lane = world.track.cut
    base = len(v)
    for i, u in enumerate((6.2, 14, 22, 30)):
        for q in (-1, 0, 1):
            v.append(lane.at(MIDDLE + 2.5 * math.sin(i) + q * (WIDE - 1.4 * i), u, HIGH + 0.55 + 0.25 * i))
            c.append("#8fe6f0")
    f += [(base + i * 3 + j, base + i * 3 + j + 1, base + i * 3 + j + 4, base + i * 3 + j + 3) for i in range(3) for j in range(2)]
    world.moving("Sea", [kit.upward(kit.raw(v, f, c, "ice"))], (24, WATER, 10))


def arc(t):
    """The way of the water: t = 0 at the edge of the cliff, 1 in the pool -> (u, height over the shortcut)."""
    u = 6.4 - 17.6 * t ** 0.62
    low = HIGH + 0.6 + 3.6
    return u, HIGH + 0.6 - low * (0.10 * t ** 0.62 + 0.90 * t ** 1.75)


def cliff(world):
    """The green rocks beside the shortcut, the water that falls over it, foam and gates of stone. Returns the clear places."""
    lane = world.track.cut
    a, b = CLIFF
    rnd = random.Random(4)
    bumps = {}

    def bump(i, j, much):
        return bumps.setdefault((round(i * 2), j), rnd.uniform(-1, 1)) * much

    def outside(s):
        t = float(smooth(a, a + 17, s) * (1 - smooth(b - 19, b, s)))
        lip = float(smooth(WIDE + 3, WIDE - 1, abs(s - MIDDLE)))
        top = HIGH + (1 - lip) * (2.6 + 1.2 * math.sin(s * 0.35))
        rows = [(6.0, -1.0), (6.7, 2.4), (6.3, 6.2), (7.6, 9.6), (6.3, top - 2.4), (7.0, top), (15, top + 0.4 - 0.4 * lip), (24, top - 0.4), (31, top * 0.72), (37, top * 0.36), (44, -1.0)]
        rows = [(u, max(up * t, -1.0 + 0.02 * j)) for j, (u, up) in enumerate(rows)]
        return [(u + bump(s, j, 0.6 if j > 5 else 0.3) * (j > 0), up + bump(s, j + 20, 0.5 if 1 < j < 9 else 0.0) * t * (1 - 0.8 * lip * (j > 4))) for j, (u, up) in enumerate(rows)]

    def rock(i, j, up):
        if j == 4 or (j == 3 and i % 3 == 1) or (j == 1 and i % 5 == 2):  # moss hangs down from the top
            return mix("#7cc84a", "#4f9e3c", 0.5 + 0.5 * math.sin(i * 1.7 + j))
        band = ("#a67a58", "#cfa67a", "#b98a64", "#d8b288")[j % 4]
        return mix(band, "#8f6a54", 0.35 + 0.35 * math.sin(i * 2.3 + j * 4.1)) * (0.84 + 0.016 * up)
    for p, q in ((a, a + 26), (a + 26, a + 52), (a + 52, b)):
        world.set(valley.grown(valley.sweep(lane, p, q, 3.25, outside, rock), "#8fd64c", "#66b840", 0.80), (0, 0, 0), s=lane.on((p + q) / 2), hush=True,
                  low=valley.grown(valley.sweep(lane, p, q, 6.5, outside, rock), "#8fd64c", "#66b840", 0.80))
    # boulders and bushes at both ends and at its foot
    stones = [valley.grown(lump((1.0, 0.95, 1.15), "#cda880", "#8a6650", 70 + k, 8, 5, 0.13, flat=True), "#8fd64c", "#66b840", 0.62, False) for k in range(3)]
    plain = [valley.grown(lump((1.0, 0.95, 1.15), "#cda880", "#8a6650", 70 + k, 6, 3, 0.10, flat=True), "#8fd64c", "#66b840", 0.62, False) for k in range(3)]
    for k, (s, u, r) in enumerate(((44, 10.5, 3.2), (48, 9.6, 3.6), (52, 15, 6.0), (50, 23, 5.4), (47, 31, 4.6), (57, 8.9, 2.4), (127, 10, 3.0), (121, 10.4, 3.8), (117, 16, 6.2), (120, 25, 5.2), (113, 9.0, 2.2), (70, 7.9, 1.3), (81, 7.7, 1.0), (90, 7.8, 1.2), (101, 8.0, 1.5))):
        x, y, z = lane.at(s, u, -0.5)
        world.set(stones[k % 3], (x, y, z), k * 1.1, (r, r * 0.95, r * (1.15 if r > 3 else 0.9)), s=lane.on(s), hush=True, low=plain[k % 3])
        if r > 3:
            world.set(beasts.fern(k, 2.0), (x, y + r * 1.25, z), k, s=lane.on(s), hush=True, low=False)
    for k, (s, u) in enumerate(((45, 15), (55, 10.6), (124, 14.5), (115, 10.2), (46, 25), (126, 20))):
        x, y, z = lane.at(s, u, -0.4)
        world.set(beasts.bush(k, *valley.GREENS[k % 3]), (x, y, z), k, 1.9, s=lane.on(s), hush=True, low=lump((2.6, 1.8, 1.9), *valley.GREENS[k % 3], 3, 6, 3))
    # the curtain
    cols, rows = 36, 13
    v, c, f = [], [], []
    tone = [rnd.random() for _ in range(cols + 1)]
    for k in range(rows):
        t = k / (rows - 1)
        u, up = arc(t)
        for i in range(cols + 1):
            q = i / cols * 2 - 1
            wave = 0.30 * math.sin(i * 1.9) * min(1, t * 4) + 0.35 * math.sin(i * 0.6 + 1)
            v.append(valley.P(lane, MIDDLE + q * WIDE * (1 + 0.06 * t), u + wave * 0.8 - 0.8 * q * q * t, up + 0.2 * abs(wave)))
            stripe = tone[i] * 0.55 + 0.45 * (i % 2)
            c.append(mix(mix("#5cc8ea", "#eafcff", stripe), "#ffffff", 0.75 * float(smooth(0.78, 1.0, t)) + 0.35 * float(1 - smooth(0.0, 0.12, t))))
    for k in range(rows - 1):
        for i in range(cols):
            p = k * (cols + 1) + i
            f.append((p, p + cols + 1, p + cols + 2, p + 1))
    h = Heap().faces(v, f, A(c), "glow_both")
    # thin strands beside it: the first drops before and behind
    for m, wide in ((MIDDLE - WIDE - 2.6, 0.7), (MIDDLE - WIDE - 5.2, 0.35), (MIDDLE + WIDE + 2.4, 0.6), (MIDDLE + WIDE + 4.8, 0.35)):
        v, c = [], []
        for k in range(9):
            u, up = arc(k / 8)
            v += [valley.P(lane, m - wide, u + 0.5 * k / 8, up), valley.P(lane, m + wide, u + 0.5 * k / 8, up)]
            c += [lin("#d8f8ff"), lin("#8fdcf2")]
        h.faces(v, [(k * 2, k * 2 + 1, k * 2 + 3, k * 2 + 2) for k in range(8)], A(c), "glow_both")
    # foam where it hits the pool
    foot = arc(1.0)[0]
    for k in range(22):
        m = MIDDLE - WIDE - 1 + (2 * WIDE + 2) * k / 21
        x, y, z = lane.at(m, foot - 0.4 + 1.1 * math.sin(k * 2.4))
        r = rnd.uniform(1.0, 1.7)
        b_ = ball((0, 0, 0), (r * 1.15, r, r * 0.8), "#ffffff", None, 7, 4)
        b_.shade = 0.86 + 0.14 * np.clip(b_.n[:, 2:] + 0.3, 0, 1) * np.ones(3)
        h.set(Heap().pieces(b_, kind="glow"), (x, WATER + 0.1, z))
    world.set(h, (0, 0, 0), hush=True)
    # rings of foam on the pool
    for k, r in enumerate((3.4, 5.2)):
        ring, faces = [], []
        for i in range(29):
            t = i / 28 * 2 - 1
            m = MIDDLE + t * (WIDE + r * 0.5)
            u = foot - r * math.sqrt(max(0.05, 1 - t * t * 0.9)) + 0.4 * math.sin(i * 1.7 + k)
            for q in (0, 0.55 - 0.12 * k):
                x, _, z = lane.at(m, u - q)
                ring.append((x, -z, WATER + 0.06))
            if i:
                faces.append((i * 2 - 2, i * 2 - 1, i * 2 + 1, i * 2))
        world.set(Heap().faces(ring, faces, ["#eefeff"] * len(ring), "glow_both"), (0, 0, 0), hush=True)
    # mist that breathes
    for g in range(2):
        h = Heap()
        at = lane.at(MIDDLE + (g * 2 - 1) * WIDE * 0.55, foot - 0.8)
        for k in range(5):
            r = rnd.uniform(1.2, 2.2)
            b_ = ball(((k - 2) * 2.4, 0.9 * math.sin(k * 2.3 + g), 0.9 * (k % 2)), (r, r * 0.9, r * 0.75), "#ffffff", None, 7, 4)
            b_.shade = 0.90 + 0.10 * np.clip(b_.n[:, 2:] + 0.3, 0, 1) * np.ones(3)
            h.pieces(b_, kind="glow")
        node("BobMist%d" % g, h, (at[0], WATER + 0.9, at[2]), None, lane.yaw(MIDDLE) + math.pi / 2)
    # bright bands that run down the water, all the time
    for g in range(5):
        v, c, f = [], [], []
        m = 24
        for i in range(m + 1):
            q = i / m * 2 - 1
            z = 0.9 * math.sin(i * 1.3 + g * 2) + 0.5 * math.sin(i * 2.9 + g)
            wide = 0.25 + 0.55 * abs(math.sin(i * 0.9 + g))
            v += [(q * WIDE * 0.96, -z - wide, 0), (q * WIDE * 0.96, -z + wide, 0)]
            c += [lin("#ffffff"), lin("#c8f4ff")]
            if i and (i + g) % 5:
                f.append((i * 2 - 2, i * 2 - 1, i * 2 + 1, i * 2))
        node("DriveFoam%d" % g, Heap().faces(v, f, A(c), "glow_both"), (0, 0, 0))
    way = []
    for k in range(15):
        u, up = arc(k / 14)
        e = 0.28  # a little in front of the curtain
        way.append([round(q, 2) for q in lane.at(MIDDLE, u - e, up + e)])
    x, y, z = lane.at(MIDDLE, foot - 0.3, -9)
    way += [[round(q, 2) for q in lane.at(MIDDLE, foot - 0.3, -9)], [round(q, 2) for q in lane.at(MIDDLE, 12, -9)], [round(q, 2) for q in lane.at(MIDDLE, 12, HIGH - 1.5)]]
    # gates of stone before and behind the water, with little springs
    for k, s in enumerate(GATES):
        valley.stone_gate(world, lane, s, 6.5, 6.4, 1.25, seed=12 + k, colour="#c9a988", dark="#8f7058", crystals="#6cd8ff" if k == 0 else None)
        x, y, z = lane.at(s + (1.8 if k == 0 else -1.8), -7.2)
        spray = Heap()
        for i in range(6):
            r = 0.45 + 0.12 * (i % 3)
            spray.pieces(ball((0.5 * math.sin(i * 2.1), 0.8 * math.cos(i * 1.7), 0.2 + 0.32 * i), (r, r, r * 0.9), "#f2feff", None, 6, 4), kind="glow")
        world.set(spray, (x, y - 0.2, z), hush=True)
    # palms and ferns on top
    for k, (s, u) in enumerate(((66, 11), (70, 19), (103, 10.5), (99, 20), (58, 17), (112, 18))):
        rows = outside(s)
        up = float(np.interp(u, [q[0] for q in rows[5:]], [q[1] for q in rows[5:]]))
        x, y, z = lane.at(s, u, up)
        world.set(beasts.palm(k, 7.5 + k % 3, 7), (x, y - 0.3, z), k * 1.3, s=lane.on(s), hush=True, low=beasts.palm(k, 7.5 + k % 3, 5, 3, True))
        x, y, z = lane.at(s + (4 if s < 85 else -4), 9.2, HIGH + 0.4)
        world.set(beasts.fern(k, 1.9), (x, y, z), k, s=lane.on(s), hush=True, low=False)
    out = []
    for m in range(a - 2, b + 6, 7):
        for u, r in ((9, 5), (20, 9), (34, 10)):
            x, _, z = lane.at(m, u)
            out.append((x, z, r))
    return out, {"Foam": {"points": way, "speed": 9.0, "gap": 9.6}}


def bridge(world):
    """Boards, wooden sides and railings over the stream between the pool and the pond."""
    track = world.track
    a, b = BRIDGE
    valley.planks(world, track, a, b)
    valley.beams(world, track, a, b, 0.9)
    valley.rails(world, track, a, b, out=0.42, step=3.2)
    for s in (a + 5, (a + b) / 2, b - 5):
        h = Heap()
        for side in (-1, 1):
            foot, top = valley.P(track, s, side * (track.half(s) + 0.1), WATER - 3.5), valley.P(track, s, side * (track.half(s) + 0.1), -0.5)
            h.pieces(rope([foot, top], [0.42, 0.38], valley.WOOD_DARK, 2, 7, (0.3, 0.2, 1)))
        h.pieces(rope([valley.P(track, s, -track.half(s) - 0.4, -1.0), valley.P(track, s, track.half(s) + 0.4, -1.0)], [0.3, 0.3], valley.WOOD, 2, 6, (0, 0, 1)))
        world.set(h, (0, 0, 0), s=s, hush=True)
    out = []
    for s in range(a + 4, b, 5):
        x, _, z = track.at(s)
        out.append((x, z, 12))
    return out


def animals(world, level):
    """Stegosaurs, horned ones, long necks (one of them stands in the pond), eggs. Returns the clear places."""
    track = world.track
    clear = []

    def place(s, side, out, r):
        x, z = track.beside(s, side, out)
        clear.append((x, z, r))
        return (x, level(x, z) - 0.05, z), track.yaw(s, side)
    nx, ny, nz = beasts.NECK
    colors = {"teal": ("#4fbcae", "#f6e9b0", "#2f8f8c"), "green": ("#6cc24a", "#e9e79a", "#3f9638")}
    necks = {k: beasts.long_neck(*c) for k, c in colors.items()}
    simple = {k: beasts.far(beasts.long_neck, *c)[0] for k, c in colors.items()}
    x, z = 24.0, 30.0
    for k, (kind, at, turn, size) in enumerate((("teal", (x, WATER - 2.6, z), 0.5, 6.2), ("green", *place(212, 1, 11.0, 8.0), 4.6))):
        if k:
            turn -= 0.5
        world.set(necks[kind][0], at, turn, size, low=simple[kind])
        root = (at[0] + size * (nx * math.cos(turn) - ny * math.sin(turn)), at[1] + size * nz, at[2] - size * (nx * math.sin(turn) + ny * math.cos(turn)))
        node("SwayNeck%d" % k, Heap().set(necks[kind][1], size=size), root, None, turn)
    rings = Heap()  # where the big one stands in the water
    for r in (6.0, 7.4):
        v = [((r + q) * math.cos(TAU * i / 24), (r * 0.8 + q) * math.sin(TAU * i / 24), 0) for q in (0, 0.4) for i in range(24)]
        rings.faces(v, [(i, (i + 1) % 24, 24 + (i + 1) % 24, 24 + i) for i in range(24)], ["#d8fbff"] * 48, "glow_both")
    world.set(rings, (x - 0.5, WATER + 0.06, z), 0.5)
    kinds = [(beasts.stego, ("#5fc27a", "#e4f3b0", "#f0703c")), (beasts.stego, ("#f0a04a", "#ffe6b0", "#e8503c")), (beasts.trike, ("#8fc84e", "#f0f2b8", "#ffb03c")), (beasts.trike, ("#6fa8e8", "#e2f0ff", "#f08bb4"))]
    ready = [(make(*c), beasts.far(make, *c)) for make, c in kinds]
    for kind, s, side, out, more, size in ((0, 52, -1, 7.5, 0.7, 3.6), (1, 66, -1, 9.5, -0.5, 3.0), (2, 676, -1, 7.0, -0.6, 3.2), (3, 172, -1, 7.0, 0.7, 2.8), (1, 232, 1, 6.5, -0.6, 3.2), (0, 312, -1, 7.0, 0.6, 3.0), (3, 428, 1, 9.0, -0.6, 3.2), (0, 486, 1, 6.5, -0.6, 3.4), (2, 508, -1, 6.5, 0.6, 2.8),
                                           (1, 560, -1, 6.5, 0.6, 3.0), (3, 632, 1, 6.5, -0.6, 3.2), (0, 142, 1, 6.5, -0.7, 2.7)):
        at, turn = place(s, side, out, size * 1.35)
        world.set(ready[kind][0], at, turn + more, size, low=ready[kind][1])
    shells = (("#f6f0e4", ["#9a7be0", "#5cc4c8", "#8fb0ee"], 2), ("#fff1cf", ["#f07a4a", "#f5a45a"], 1), ("#d8f3ff", ["#f58fc0", "#ffcf4a"], 3))
    eggs = [(beasts.egg(*q), beasts.far(beasts.egg, *q)) for q in shells] + [(beasts.baby(), beasts.far(beasts.baby))]
    for s, side, out, size, kind in ((84, 1, 5.2, 4.8, 1), (89, 1, 4.6, 3.5, 3), (184, 1, 5.0, 4.6, 0), (189, 1, 4.6, 3.4, 2), (447, -1, 5.0, 4.4, 2), (452, -1, 4.6, 3.4, 3), (536, 1, 5.0, 4.8, 0), (590, 1, 5.0, 4.6, 1), (595, 1, 4.6, 3.6, 3), (702, 1, 5.0, 4.0, 2)):
        at, turn = place(s, side, out, size * 0.55)
        world.set(eggs[kind][0], (at[0], at[1] - 0.12 * size * (kind != 3), at[2]), turn + 0.3 * math.sin(s), size, roll=0.10 * math.sin(s * 3) if kind != 3 else 0, low=eggs[kind][1])
    return clear


def pond_life(world, level):
    """Water lilies and stones, palms and flowers on the shore."""
    rnd = random.Random(8)
    pads = Heap()
    done = []
    while len(done) < 26:
        x, z = rnd.uniform(-45, 48), rnd.uniform(-5, 70)
        if not -7 < water(x, z) < -1.2 or any(math.hypot(x - a, z - b) < 3.2 for a, b in done) or math.hypot(x - 24, z - 30) < 10:
            continue
        done.append((x, z))
        r = rnd.uniform(0.9, 1.6)
        v = [(0, 0, 0)] + [(r * math.cos(0.3 + 5.7 * i / 8), r * math.sin(0.3 + 5.7 * i / 8), 0.02) for i in range(9)]
        one = Heap().faces(v, [(0, i, i + 1) for i in range(1, 9)], ["#8fe06a"] + ["#4fb857"] * 9, "paint_both", normals=[(0, 0, 1)] * 10)
        if len(done) % 2:
            for q in range(6):
                a = TAU * q / 6
                e = lambda d, w, up: (d * math.cos(a) - w * math.sin(a), d * math.sin(a) + w * math.cos(a), up)  # noqa: E731,B023
                one.faces([e(0.05, 0, 0.1), e(0.35, -0.2, 0.35), e(0.62, 0, 0.55), e(0.35, 0.2, 0.35)], [(0, 1, 2, 3)], ["#fff0a0", "#ff9fd0", "#ffd0ea", "#ff9fd0"], "paint_both", normals=[(0, 0, 1)] * 4)
        world.set(one, (x, WATER + 0.10, z), rnd.uniform(0, TAU), low=False)
    clear = []
    palms = [beasts.palm(20 + k, 8.5 + k, 7) for k in range(3)]
    far = [beasts.palm(20 + k, 8.5 + k, 5, 3, True) for k in range(3)]
    tries = 0
    while len(clear) < 40 and tries < 4000:
        tries += 1
        x, z = rnd.uniform(-60, 65), rnd.uniform(-15, 82)
        w = water(x, z)
        if not 2.2 < w < 6 or world.track.gap(x, z) < 3.5 or any(math.hypot(x - a, z - b) < 4.6 for a, b, _ in clear):
            continue
        clear.append((x, z, 1.2))
        k = len(clear)
        y = level(x, z) - 0.1
        if k % 3 == 0:
            world.set(palms[k % 2], (x, y, z), rnd.uniform(0, TAU), low=far[k % 2])
        elif k % 3 == 1:
            world.set(beasts.rock(k % 4), (x, y - 0.2, z), rnd.uniform(0, TAU), rnd.uniform(0.8, 1.7), low=lump((1.3, 1.1, 0.95), "#b7ada2", "#7d746f", k, 5, 3))
        else:
            world.set(beasts.flower(k, ("#ff8f6a", "#ff8fc0", "#ffd84a")[k % 3 - 1], 1.0), (x, y, z), rnd.uniform(0, TAU), 1.7, low=False)
    return clear


def sky(a, up):
    c = mix("#fdf6d8", "#c8f0f4", float(smooth(0.02, 0.20, up)))
    return mix(c, "#4fb4f2", float(smooth(0.12, 0.7, up)))


def main():
    reset()
    track = kit.Track("falls")
    track.lift(*BRIDGE)
    world = valley.valley(track, pieces=8, floors=3)
    ground = height(track)
    level = valley.ground_level(track, ground)
    seats = []
    clear, paths = cliff(world)
    clear += bridge(world)
    clear += animals(world, level)
    clear += pond_life(world, level)
    clear += [valley.stand(world, s, side, seats) for s, side in STANDS]
    kit.road(world, valley.main_paint(track, "#ff8f6a"), marks=[], columns=7, step=3.0, shoulder="#8a6a40", checks=("#fff6e0", "#5a4636"), sides=("#3fa9d8", "#fff2c0", "#ff8f6a"), lip="#fff2c0", arrows="#fff2c0", cut_colour=valley.cut_paint(track, wet_stone))
    valley.mossy_barrier(world, 2.9, skip=[BRIDGE], skip_cut=[(GATES[0] - 1.5, GATES[0] + 1.5), (GATES[1] - 1.5, GATES[1] + 1.5)])
    valley.chevrons(world, "#ffffff", "#3fb0e0")
    valley.fork(world, level)
    sea(world)
    kit.land(world, ground, grass, (-255, 275, -215, 235), spacing=lambda x, z, gap: min(26.0, max(3.6, 2.4 + 0.42 * gap) if water(x, z) > 9 or water(x, z) < -8 else 3.6), step=3.5)
    clear += [valley.flowers_late(world, "LateFlowers0", 126, -1, 7.0, level), valley.flowers_late(world, "LateFlowers1", 522, 1, 6.5, level, ("#6cd8ff", "#ff6fc4", "#ffd24a"))]
    x, y, z = track.at(24, -30)
    valley.butterflies_late(world, "LateButterflies", [(x + 34, 6, z + 4, 0.4, 2.4), (x + 26, 9, z - 5, 1.4, 1.9), (x + 42, 8, z - 8, 2.2, 2.1), (x - 30, 6, z + 12, 0.0, 2.0), (x - 40, 9, z + 4, 1.0, 2.4), (x + 10, 11, z - 6, 3.0, 1.9)])
    node("LateRainbow", valley.rainbow(100, 12, 48), (24, -4, 20), None, math.pi / 2)

    def dry(x, z, r=1.0):
        return water(x, z) > r + 1.2
    valley.spread(world, clear, level, dry, 0.77, forest=((66, 20, 52, (5.0, 9.0), (1,)), (10, 13, 24, (2.6, 3.6), (-1,)), (16, 9, 19, (2.4, 4.0), (1,))), seed=3, grass=("#4aa83e", "#b0ea5a"))
    flying = dino.flyers(world)
    flying["Flyer"]["points"] = [[80, 23, 70], [30, 20, 60], [-30, 22, 66], [-66, 25, 50], [-60, 24, 0], [-50, 24, -44], [0, 27, -40], [60, 25, -26], [96, 25, -20], [96, 23, 30]]
    far = kit.dome(sky, 430.0, 32, rows=(-0.12, 0.0, 0.05, 0.12, 0.22, 0.4, 0.75, 1.57))
    world.far = [far, kit.ridge(375, lambda a: 40 + 14 * math.sin(a * 5 + 2) + 9 * math.sin(a * 11), lambda a, v: mix("#b4ecdc", "#a4d4ee", v), 1, count_=72),
                 kit.ridge(310, lambda a: 26 + 10 * math.sin(a * 6 + 2) + 5 * math.sin(a * 17), lambda a, v: mix("#8ad890", "#9adfb4", v), 2, count_=80)]
    world.distance(dino.clouds(world))
    world.save({"seats": seats, "fans": 0.10, "fan_size": 1.3, "sky": {"top": "#4fb4f2", "horizon": "#fdf6d8", "ground": "#a0dc80"}, "sun": {"color": "#fff6dc", "energy": 0.84, "yaw": -0.6, "pitch": -0.85},
                "ambient": {"color": "#dcf2f6", "energy": 0.64}, "fog": {"color": "#d8f6ec", "density": 0.32, "begin": 70, "end": 430}, "dust": "#e8c890",
                "sea": {"deep": "#3fb8dc", "shallow": "#8fe8ec", "foam": "#f2ffff"}, "paths": {**flying, **paths}})


if __name__ == "__main__":
    main()
