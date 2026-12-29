"""The chocolate fountain in the land of sweets -> assets/models/kart/world_choco.glb and .json (docs/references/kart_tracks_candy.jpg, in the middle): an eight on an island of
chocolate, round a fountain with four bowls, over a belt of sour candy, through a doughnut; the shortcut runs behind the chocolate that falls out of the fountain. Shared: kart_sweets.py.
Usage: tools/blender/build.sh kart_choco.py"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kart_road as kit  # noqa: E402
import kart_sweets as sweet  # noqa: E402
import kart_valley as valley  # noqa: E402
import kart_ways as ways  # noqa: E402
from kart_soft import A, TAU, Heap, ball, lathe, lin, lump, mix, node, rope, smooth  # noqa: E402
from shapes import reset  # noqa: E402

FOUNTAIN = (24.0, -78.0)
BELT = (222, 304)               # metres of the lap: the rainbow belt
OPEN = (244, 284)               # here it is a bridge: the own road runs below
RING = 846                      # the doughnut over the road
MELT = -1.2                     # the height of the melted chocolate
STANDS = [(8, 1), (22, 1), (1066, 1), (1054, 1), (14, -1)]
MILK, DARK, DEEP = "#8a5238", "#6f3f28", "#4e2c1e"
POND = (((-52, 74, 9), (-20, 70, 15), (20, 74, 17), (52, 74, 12)),)


def pool(x, z):
    """How far from the melted chocolate: round the fountain and in the lower half."""
    best = math.hypot(x - FOUNTAIN[0], z - FOUNTAIN[1]) - 27.0
    for line in POND:
        for (ax, az, aw), (bx, bz, bw) in zip(line, line[1:]):
            dx, dz = bx - ax, bz - az
            t = min(1.0, max(0.0, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz)))
            best = min(best, math.hypot(x - ax - dx * t, z - az - dz * t) - aw - (bw - aw) * t)
    return best + 1.0 * math.sin(x * 0.2) * math.cos(z * 0.23)


def shape(track):
    plain = sweet.island(track, 1.0)

    def f(x, z, gap, level):
        bank = max(float(smooth(-2.0, 2.4, pool(x, z))), 1 - float(smooth(2.0, 6.0, gap)))
        return (MELT - 1.4) * (1 - bank) + plain(x, z, gap, level) * bank
    return f


def melted(world):
    v, c, f, index, cell = [], [], [], {}, 4.0

    def corner(i, j):
        if (i, j) not in index:
            index[i, j] = len(v)
            x, z = i * cell, j * cell
            r = math.hypot(x - FOUNTAIN[0], z - FOUNTAIN[1])
            v.append((x, -z, MELT))
            c.append(mix("#7a4630", "#a5684a", 0.5 + 0.5 * math.sin(r * 0.9) if r < 34 else 0.4 * max(0.0, math.sin(x * 0.2 + 2 * math.sin(z * 0.14)))))
        return index[i, j]
    for i in range(-22, 24):
        for j in range(-32, 28):
            if pool((i + 0.5) * cell, (j + 0.5) * cell) < 4.0:
                f.append((corner(i, j + 1), corner(i + 1, j + 1), corner(i + 1, j), corner(i, j)))
    world.set(Heap().faces(v, f, A(c), "glow_both"), (0, 0, 0), hush=True)


def curtain(r0, z0, r1, z1, waves, seed, n=48, rows=5):
    """Chocolate that runs over the edge of a bowl: from the ring (r0, z0) outwards and down to (r1, z1), in tongues of different length."""
    rnd = random.Random(seed)
    long = [0.66 + 0.34 * (0.5 + 0.5 * math.sin(waves * TAU * i / n + 0.8 * math.sin(2 * TAU * i / n + seed))) for i in range(n)]
    v, c, f = [], [], []
    for k in range(rows + 1):
        for i in range(n):
            t = k / rows * long[i]
            a = TAU * i / n
            r = r0 + (r1 - r0) * min(1.0, 2.2 * t) ** 0.6 + 0.12 * r0 * 0.4 * math.sin(waves * a) * t
            v.append((r * math.cos(a), r * math.sin(a), z0 + (z1 - z0) * t ** 1.7))
            c.append(mix("#7d4830", "#b57a58", 0.75 * max(0.0, math.sin(a * 13 + seed)) ** 2 * (0.4 + 0.6 * k / rows)))
    for k in range(rows):
        for i in range(n):
            j = (i + 1) % n
            f.append((k * n + i, (k + 1) * n + i, (k + 1) * n + j, k * n + j))
    return Heap().faces(v, f, A(c), "paint_both", shade=0.25)


def fountain(world):
    """The four bowls. What runs over their edges turns slowly round them: it looks as if it flowed."""
    x, z = FOUNTAIN
    y = MELT - 1.0
    white, grey = "#f6eee2", "#cfc2b2"
    h = lathe([(9.5, 0), (10.0, 6.5), (13.5, 8.0), (14.2, 10.5), (13.2, 10.6), (12.6, 9.2), (0, 9.2)], [grey, white, white, white, white, grey, grey], 36)
    h.set(lathe([(12.7, 9.4), (0, 9.6)], ["#8a5238", "#9a6044"], 36))
    trunk = [((4.4, 9.4), (3.4, 14), (4.0, 17.5)), ((3.3, 18), (2.6, 21), (3.0, 24)), ((2.4, 24.6), (1.9, 27), (2.4, 29.4))]
    for p in trunk:
        h.set(lathe(list(p), [DARK, MILK, DARK], 16, lambda a, k: 1 + 0.06 * math.cos(6 * a)))
    bowls = ((9.6, 17.6), (7.0, 24.2), (4.6, 29.8))
    for r, up in bowls:
        h.set(lathe([(r * 0.45, up - 1.4), (r * 0.92, up - 0.5), (r, up + 0.2), (r * 0.9, up + 0.75), (0, up + 0.9)], [DARK, MILK, "#a8684a", "#9a5c40", "#8a5238"], 30))
    h.set(lathe([(1.9, 30.4), (2.1, 32), (3.0, 33.2), (3.1, 34.0), (2.3, 34.9), (0, 35.1)], [DARK, MILK, MILK, "#a8684a", "#b57a58", "#a8684a"], 20))
    for i in range(9):  # from the lowest bowl into the pool
        a = TAU * i / 9 + 0.2
        w = 1.1 + 0.5 * (i % 3)
        pts = [(13.0 * math.cos(a), 13.0 * math.sin(a), 10.3), (14.6 * math.cos(a), 14.6 * math.sin(a), 10.2), (15.3 * math.cos(a), 15.3 * math.sin(a), 6.5), (15.4 * math.cos(a), 15.4 * math.sin(a), 0.8)]
        h.pieces(rope(pts, [w * 0.7, w, w * 0.9, w * 1.2], MILK, 7, 8, (0.2, 0.3, 1)))
    low = lathe([(9.5, 0), (10, 6.5), (14, 9), (13, 10.6), (4, 10), (4, 16.5), (9.6, 17.6), (3, 18.5), (3, 23.4), (7, 24.2), (2.4, 25), (2.4, 29), (4.6, 29.8), (2, 31), (3, 33.6), (0, 35)], [grey, white, white, white, DARK, DARK, MILK, MILK, DARK, MILK, MILK, DARK, MILK, MILK, MILK, MILK], 12)
    world.set(h, (x, y, z), low=low, hush=True)
    for k, ((r, up), down, wide) in enumerate(zip(bowls, (10.6, 18.6, 25.2), (1.0, 0.8, 0.6))):
        node("SpinFlow%d" % k, curtain(r * 0.93, up + 0.55, r + wide, down, (9, 7, 5)[k], k, (54, 42, 30)[k]), (x, y, z))
    node("SpinFlow3", curtain(2.7, 34.0, 3.9, 30.8, 5, 7, 30, 4), (x, y, z))
    return [(x, z, 30)]


def falls(world):
    """Three thick jets that shoot out of the fountain over the shortcut and fall on its other side: one drives below them."""
    lane = world.track.cut
    x0, z0 = FOUNTAIN
    out = []
    for k, s in enumerate((78, 104, 130)):
        x, y, z = lane.at(s)
        d = A((x - x0, z - z0))
        far = np.linalg.norm(d)
        d /= far
        end = far + 8.6
        while world.track.gap(x0 + d[0] * end, z0 + d[1] * end) < 3.4 and end < far + 16:
            end += 0.3
        base = float(world.track.level(x0 + d[0] * end, z0 + d[1] * end))
        pts, n = [], 11
        for i in range(n):
            t = i / (n - 1)
            r = 6 + (end - 6) * t
            up = 21.5 + 7.0 * math.sin(math.pi * min(1, t * 1.05)) * (1 - t) - (21.5 - base) * t ** 5
            pts.append((x0 + d[0] * r, -(z0 + d[1] * r), up))
        h = Heap()
        for q, (w, tone) in enumerate(((1.25, MILK), (0.75, "#a06448"))):
            e = [(p[0] - d[1] * (q * 1.5 - 0.2), p[1] - d[0] * (q * 1.5 - 0.2) * -1, p[2] - 0.25 * q) for p in pts]
            h.pieces(rope(e, [w * (0.75 + 0.35 * i / (n - 1)) for i in range(n)], tone, 22, 9, (0, 0, 1)))
        h.pieces(rope([(p[0], p[1], p[2] + 0.95) for p in pts[1:-1]], [0.28] * (n - 2), "#c99272", 16, 5, (0, 0, 1)))
        a, b = x0 + d[0] * end, z0 + d[1] * end
        h.set(lathe([(3.6, -0.1), (3.0, 0.25), (1.8, 0.7), (0, 0.9)], [DARK, MILK, "#a5684a", "#a5684a"], 14, lambda e, j: 1 + 0.12 * math.sin(4 * e + k)), (a, base, b))
        world.set(h, (0, 0, 0), s=lane.on(s), hush=True, low=Heap().pieces(rope(pts, [1.2] * n, MILK, 7, 5, (0, 0, 1))))
        out.append((a, b, 4.0))
    return out


def belt(track):
    """The colours of the road: the belt of sour candy, then grey."""
    tar = sweet.tar(track)

    def f(s, u, h):
        k = float(smooth(BELT[0], BELT[0] + 5, s) * (1 - smooth(BELT[1] - 5, BELT[1], s)))
        if k <= 0:
            return tar(s, u, h)
        q = (u / h * 0.5 + 0.5) * 6
        i = min(5, max(0, int(q)))
        c = lin(sweet.RAINBOW[i])
        return mix(tar(s, u, h), c * (0.97 + 0.05 * math.sin(s * 2.1)), k)
    return f


def bridge(world):
    """What carries the belt: its sides, hills of biscuit at both ends, pillars of cookies."""
    track = world.track
    out = []
    for side in (-1, 1):
        h = valley.sweep(track, BELT[0] + 3, BELT[1] - 3, 3.0, lambda s: [(side * (track.half(s) + 0.9), 0.02), (side * (track.half(s) + 0.9), -0.9), (side * (track.half(s) - 1.0), -1.0)], lambda i, j, up: lin(sweet.RAINBOW[0 if side < 0 else 5]) * (1.0 if j == 0 else 0.7))
        world.set(h, (0, 0, 0), s=(BELT[0] + BELT[1]) / 2, hush=True)
    v, c = [], []
    for s in range(OPEN[0] - 2, OPEN[1] + 3, 4):
        for u in (-1, 1):
            v.append(valley.P(track, s, u * (track.half(s) + 0.6), -0.95))
            c.append(lin("#c98a54"))
    world.set(Heap().faces(v, [(i, i + 1, i + 3, i + 2) for i in range(0, len(v) - 2, 2)], A(c), "paint_both"), (0, 0, 0), s=sum(OPEN) / 2, hush=True)
    for s in (OPEN[0] + 1, OPEN[1] - 1):  # walls of chocolate where the land ends below it
        h = Heap()
        for side in (-1, -0.5, 0, 0.5, 1):
            x, y, z = track.at(s, side * (track.half(s) - 1.2))
            if track.gap(x, z) < 1.6:
                continue
            deep = y - 1.0 - float(track.level(x, z))
            if deep > 1:
                h.set(sweet.boxy((3.4, 3.0, deep + 1.0), (0, 0, (deep + 1.0) / 2 - 0.5), "#7f4b32", 0.25), (x, y - 1.0 - deep, z), track.yaw(s))
        if h.parts:
            world.set(h, (0, 0, 0), s=s, hush=True)
    for s in range(OPEN[0] - 4, OPEN[1] + 5, 6):
        x, _, z = track.at(s)
        out.append((x, z, 11))
    return out


def ring(world):
    """The huge doughnut that one drives through."""
    track = world.track
    x, y, z = track.at(RING)
    turn = track.yaw(RING) + math.pi
    world.set(sweet.doughnut(11.6, 3.0, "#ff8fc4", 40, 90, 3), (x, y + 2.6, z), turn, s=RING, hush=True, low=sweet.doughnut(11.6, 3.0, "#ff8fc4", 14, 0, 3))
    out = []
    for side in (-1, 1):
        x, y, z = track.at(RING, side * (track.half(RING) + 4.2))
        for along in (-1, 1):
            a, _, b = track.at(RING + along * 3.6, side * (track.half(RING) + 3.6))
            world.set(sweet.lump((2.6, 2.4, 2.0), "#8f573c", DEEP, 3, 9, 5, 0.1), (a, y - 0.3, b), s=RING, hush=True)
        out.append((x, z, 6))
    return out


def peak(r, high, seed, cap=sweet.WHITE):
    """A mountain of chocolate with cream on its top."""
    rnd = random.Random(seed)
    n = 14
    p = [(1.0, -0.05), (0.78, 0.22), (0.58, 0.48), (0.42, 0.68), (0.26, 0.86), (0.0, 1.0)]
    line = [0.60 + 0.10 * math.sin(3 * TAU * i / n + seed) + 0.07 * math.sin(5 * TAU * i / n) for i in range(n)]

    def tone(a, k):
        i = round(a / TAU * n) % n
        return lin(cap) if p[k][1] > line[i] else mix(DEEP, "#9a6044", 0.35 + 0.5 * p[k][1] + 0.2 * math.sin(a * 4 + seed))
    return lathe([(q * r, z * high) for q, z in p], tone, n, lambda a, k: 1 + 0.12 * math.sin(4 * a + seed + k) * (k < 5))


def sights(world, level):
    track, clear = world.track, []

    def place(s, side, out, r):
        x, z = track.beside(s, side, out)
        clear.append((x, z, r))
        return (x, level(x, z) - 0.1, z), track.yaw(s, side) + side * 0.5
    caps = (sweet.WHITE, "#ff9ecb", sweet.WHITE, "#ffe0b0")
    for k, (s, side, out, r, high) in enumerate(((500, -1, 15, 11, 19), (520, -1, 17, 9, 14), (484, -1, 17, 8, 12), (580, -1, 16, 9, 14), (596, -1, 15, 10, 18), (560, -1, 18, 7, 10), (390, -1, 17, 9, 13), (1000, 1, 34, 9, 13), (110, 1, 17, 9, 14), (125, 1, 18, 7, 10))):
        at, turn = place(s, side, out, r * 0.85)
        world.set(peak(r, high, k, caps[k % 4]), at, k, low=peak(r, high, k, caps[k % 4]))
    dark, tall = [(sweet.sandwich(1), sweet.sandwich(1, around=8)), (sweet.sandwich(1, "#b9763c"), sweet.sandwich(1, "#b9763c", around=8))], []
    for k, (s, side, out, r, many) in enumerate(((440, -1, 9, 3.6, 4), (452, -1, 13, 3.0, 3), (350, -1, 9, 3.0, 2), (338, -1, 14, 3.4, 3), (955, -1, 9, 2.8, 2), (60, 1, 9, 3.2, 3), (1030, 1, 11, 3.0, 2), (196, 1, 10, 3.0, 3), (780, -1, 9, 2.6, 2), (538, 1, 6, 2.0, 2))):
        at, turn = place(s, side, out, r)
        for j in range(many):
            for heap, simple in (dark[k % 2],):
                world.set(heap, (at[0] + 0.12 * r * math.sin(j * 2.3), at[1] + 0.54 * r * j, at[2] + 0.12 * r * math.cos(j * 1.7)), j, r, low=simple)
    for k, (s, side, out, size, lean) in enumerate(((470, -1, 12, 1.9, 1.25), (320, -1, 12, 1.7, 1.2), (150, 1, 11, 1.9, 1.3), (1040, -1, 8, 1.4, 1.2), (690, 1, 9, 1.8, 1.2), (400, -1, 9, 1.5, 1.2))):  # leaning bars and biscuits
        at, turn = place(s, side, out, size * 2.0)
        slab_ = sweet.chocolate(3, 4, size, 0.5) if k % 2 else Heap().set(sweet.boxy((3.4 * size, 4.2 * size, 0.42 * size), (0, 0, 0.2 * size), "#e8b56e", 0.12 * size))
        if not k % 2:
            for i in range(4):
                for j in range(5):
                    slab_.pieces(ball(((i - 1.5) * 0.75 * size, (j - 2) * 0.78 * size, 0.42 * size), (0.09 * size, 0.09 * size, 0.04 * size), "#b8763a", None, 6, 2))
        world.set(slab_, (at[0], at[1] + 1.95 * size, at[2]), turn, tilt=-lean, low=Heap().set(sweet.boxy((3.4 * size, 4.2 * size, 0.42 * size), (0, 0, 0.2 * size), "#7f4b32" if k % 2 else "#e8b56e", 0.05)))
    reds = ((sweet.RED, 6.4), ("#5fd068", 5.6), ("#ff9a3c", 4.6))
    for k, (s, side, out, which) in enumerate(((60, -1, 11, 0), (84, -1, 13, 1), (980, -1, 13, 2), (670, 1, 15, 1), (706, 1, 12, 0), (420, -1, 9, 2))):
        colour, r = reds[which]
        at, turn = place(s, side, out, r)
        node("SwayJelly%d" % k, sweet.jelly(r, colour, 0.98), at) if k < 3 else world.set(sweet.jelly(r * 0.8, colour, 0.98), at, turn, low=lathe([(r * 0.8, 0), (r * 0.66, r * 0.5), (r * 0.4, r * 0.74), (0, r * 0.7)], [colour] * 4, 9))
    for k, (s, side, out) in enumerate(((300, 1, 5.5), (310, 1, 9), (735, 1, 6), (815, -1, 8), (940, -1, 7), (30, -1, 9), (1010, -1, 8))):  # pralines
        at, turn = place(s, side, out, 1.8)
        world.set(sweet.boxy((2.8, 2.8, 1.9), (0, 0, 0.95), "#7f4b32", 0.35, 0.8), at, turn, low=sweet.boxy((2.8, 2.8, 1.9), (0, 0, 0.95), "#7f4b32", 0.1, 0.8))
        world.set(sweet.cream(0.8, around=10), (at[0], at[1] + 1.85, at[2]), low=False)
    return clear


def main():
    reset()
    track = kit.Track("choco")
    track.lifted.clear()
    track.lift(*OPEN)
    world = valley.valley(track, pieces=9, floors=3)
    ground = shape(track)
    level = valley.ground_level(track, ground)
    seats = []

    def dry(x, z, r=0.0):
        return pool(x, z) > r + 0.8
    melted(world)
    clear = fountain(world) + falls(world) + bridge(world) + ring(world) + sights(world, level)
    clear += [sweet.stand(world, s, side, seats) for s, side in STANDS]
    tar = belt(track)
    lane = track.cut

    def glaze(s, u, h):
        c = mix("#a8694a", "#8f5438", 0.5 + 0.5 * math.sin(s * 0.7 + 2.2 * math.sin(u * 0.8)))
        c = mix(c, "#e0b08c", 0.55 * max(0.0, math.sin(s * 0.35 - u * 0.9 + math.sin(u))) ** 2)
        return mix(c, "#fff0dc", 0.65 * float(smooth(0.74, 0.96, abs(u / h) + 0.05 * math.sin(s * 0.8))))
    kit.road(world, tar, sweet.MARKS, columns=12, step=3.0, shoulder="#4e2c1e", sides=("#ff6fa8", "#fff2c0", "#7fd0f0"), lip="#ffffff", arrows="#ffffff", cut_colour=valley.cut_paint(track, glaze, lambda s, u, h, edge=1.0: tar(s, u, h)), cut_marks=[], wedge="#7f4b36")
    sweet.cane_barrier(world)
    valley.chevrons(world, "#ffffff", "#f0568a")
    valley.fork(world, level)
    kit.land(world, ground, sweet.icing("#8f573c", "#754430", ("#e2ab66", "#b8763a")), (-175, 175, -215, 185), spacing=lambda x, z, gap: 3.8 if abs(pool(x, z)) < 5 or 22 < gap < 42 else min(16.0, max(3.8, 2.4 + 0.42 * gap)), step=3.5)
    sweet.sea(world)
    clear += [sweet.lollies_late(world, "LateLollies0", 366, -1, 7.0, level), sweet.lollies_late(world, "LateLollies1", 608, -1, 7.0, level), sweet.lollies_late(world, "LateLollies2", 1045, 1, 7.5, level)]
    sweet.balloons_late(world, "LateBalloons", [(30 * math.cos(k * 0.9) + 24, 20 + 5 * (k % 3), 30 * math.sin(k * 0.9) - 78, 2.4 + 0.5 * (k % 2)) for k in range(7)])
    drops = [(sweet.gumdrop(1, c), sweet.gumdrop(1, c, 6)) for c in (sweet.RED, "#4fc85a", sweet.ORANGE, sweet.PINK, sweet.YELLOW, sweet.BLUE)]
    sweet.scatter(world, clear, level, [q[0] for q in drops], 90, 2.2, 16, (0.8, 2.1), 21, dry, low=[q[1] for q in drops])
    puffs = [(sweet.cream(1, around=12), sweet.cream(1, around=6)), (sweet.cream(1, "#ffd0e4", "#eb9cc0", 12), sweet.cream(1, "#ffd0e4", "#eb9cc0", 6))]
    sweet.scatter(world, clear, level, [q[0] for q in puffs], 46, 2.2, 18, (0.7, 1.8), 24, dry, low=[q[1] for q in puffs])
    lumps = [(sweet.boxy((1.6, 1.6, 1.1), (0, 0, 0.5), t, 0.2, 0.82), sweet.boxy((1.6, 1.6, 1.1), (0, 0, 0.5), t, 0.05, 0.82)) for t in ("#6b3d28", "#9a6044", "#fff0dc")]
    sweet.scatter(world, clear, level, [q[0] for q in lumps], 50, 2.2, 18, (0.6, 1.4), 25, dry, low=False)
    pops = [sweet.lolly_tree(k, 1.0, 3.4) for k in range(6)]
    sweet.scatter(world, clear, level, [q[0] for q in pops], 34, 3.4, 18, (1.6, 2.9), 26, dry, low=[q[1] for q in pops], turned=0.4)
    sweet.sprinkles(world, level, 900, dry)
    paths = sweet.airship(world, [[90, 26, 60], [60, 27, 110], [0, 25, 130], [-70, 27, 110], [-112, 26, 60], [-70, 28, 0], [-120, 27, -70], [-90, 28, -150], [-10, 27, -170], [80, 28, -150], [125, 27, -90], [80, 27, -10]])
    sweet.horizon(world, ("#d9a98c", "#c4957c"), "#fff2e4")
    world.save(sweet.numbers(seats, "#c99a7c", paths=paths, spin={"SpinFlow0": 0.5, "SpinFlow1": -0.7, "SpinFlow2": 0.9, "SpinFlow3": -1.0}, sky={"top": "#6cc6f0", "horizon": "#fff2e4", "ground": "#e0b89c"}))


if __name__ == "__main__":
    main()
