"""The lake of milk in the land of sweets -> assets/models/kart/world_milk.glb and .json (docs/references/kart_tracks_candy.jpg, on the left): an island of pink icing, a road round a
lake of milk with swimming cookies; the shortcut runs over the biggest ones. Shared with the other two: kart_sweets.py.
Usage: tools/blender/build.sh kart_milk.py"""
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
from kart_soft import A, TAU, Heap, lathe, lin, lump, mix, node, smooth  # noqa: E402
from shapes import reset  # noqa: E402

MILK = -1.3
BAR = 528                       # the bar of chocolate over the road
STANDS = [(8, 1), (22, 1), (850, 1), (838, 1), (12, -1)]
# the lake: lines of (x, z, half as wide)
LAKE = (((-60, -80, 20), (-20, -78, 28), (22, -72, 30), (64, -74, 24)), ((22, -72, 30), (10, -20, 34), (0, 20, 36), (4, 60, 30)), ((4, 60, 30), (-52, 64, 25)), ((4, 60, 30), (52, 60, 22)))


def milk(x, z):
    best = 1e9
    for line in LAKE:
        for (ax, az, aw), (bx, bz, bw) in zip(line, line[1:]):
            dx, dz = bx - ax, bz - az
            t = min(1.0, max(0.0, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz)))
            best = min(best, math.hypot(x - ax - dx * t, z - az - dz * t) - aw - (bw - aw) * t)
    return best + 1.2 * math.sin(x * 0.15) * math.cos(z * 0.19)


def floating(track):
    """The metres of the shortcut that swim on the milk."""
    wet = [i for i, p in enumerate(track.cut.xz) if milk(*p) < 0.5]
    return wet[0], wet[-1]


def shape(track):
    plain = sweet.island(track)

    def f(x, z, gap, level):
        bank = max(float(smooth(-2.0, 2.6, milk(x, z))), 1 - float(smooth(3.0, 7.0, gap)))
        return (MILK - 1.4) * (1 - bank) + plain(x, z, gap, level) * bank
    return f


def shore(x, z, gap, c):
    w = milk(x, z)
    return mix(c, "#e2ad6c", 0.9 * float(1 - smooth(0.2, 1.6, w)) if gap > 3 else 0.0)


def surface(world):
    """The milk with soft rings, and what swims in it."""
    v, c, f, index, cell = [], [], [], {}, 5.0

    def corner(i, j):
        if (i, j) not in index:
            index[i, j] = len(v)
            x, z = i * cell, j * cell
            v.append((x, -z, MILK))
            c.append(mix("#fffdf6", "#f0e4d6", 0.75 * float(smooth(-5, 1.0, milk(x, z))) + 0.25 * max(0.0, math.sin(x * 0.19 + 2 * math.sin(z * 0.11)))))
        return index[i, j]
    for i in range(-22, 22):
        for j in range(-24, 24):
            if milk((i + 0.5) * cell, (j + 0.5) * cell) < 4.5:
                f.append((corner(i, j + 1), corner(i + 1, j + 1), corner(i + 1, j), corner(i, j)))
    world.set(Heap().faces(v, f, A(c), "glow_both"), (0, 0, 0), hush=True)
    rnd, done = random.Random(4), []
    biscuits = [(sweet.cookie(1, 0.24, 7, k), sweet.cookie(1, 0.24, 0, k, 8)) for k in range(3)] + [(sweet.sandwich(1), sweet.sandwich(1, around=8))]
    tries = 0
    while len(done) < 17 and tries < 5000:
        tries += 1
        x, z = rnd.uniform(-75, 75), rnd.uniform(-105, 90)
        r = rnd.uniform(3.0, 5.2)
        if milk(x, z) > -r - 1.5 or world.track.gap(x, z) < r + 2.5 or any(math.hypot(x - a, z - b) < r + q + 4 for a, b, q in done):
            continue
        done.append((x, z, r))
        near, low = biscuits[len(done) % 4]
        world.set(near, (x, MILK - 0.10 * r, z), rnd.uniform(0, TAU), r, tilt=rnd.uniform(-0.07, 0.07), roll=rnd.uniform(-0.07, 0.07), low=low)
        rings(world, x, z, r)
    return done


def rings(world, x, z, r):
    h = Heap()
    for k in (1.18, 1.42):
        n = 22
        v = [((r * k + q) * math.cos(TAU * i / n), (r * k + q) * math.sin(TAU * i / n), 0) for q in (0, 0.28) for i in range(n)]
        h.faces(v, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], ["#e6d6c6"] * (2 * n), "glow_both")
    world.set(h, (x, MILK + 0.05, z), hush=True)


def raft(world):
    """The shortcut over the milk: one big cookie after the other."""
    lane = world.track.cut
    a, b = floating(world.track)
    n = round((b - a) / 11.5)
    ready = [(sweet.cookie(7.4, 0.17, 0, k, 24), sweet.cookie(7.4, 0.17, 0, k, 9)) for k in range(3)]
    for k in range(n):
        s = a + (b - a) * (k + 0.5) / n
        x, y, z = lane.at(s)
        world.set(ready[k % 3][0], (x, y - 1.55, z), k, s=lane.on(s), hush=True, low=ready[k % 3][1])
        rings(world, x, z, 7.4)
        for side in (-1, 1):
            x, y, z = lane.at(s, side * 6.6)
            if world.track.gap(x, z) > 0.8:
                world.set(sweet.gumdrop(0.62, sweet.SPRINKLES[k % 4]), (x, y - 0.35, z), s=lane.on(s), hush=True, low=False)


def crumbs(track):
    """The paint of the shortcut: biscuit with chips of chocolate."""
    lane = track.cut
    a, b = floating(track)
    n = round((b - a) / 11.5)

    def f(s, u, h):
        c = mix("#e6b16c", "#d29a54", 0.5 + 0.5 * math.sin(s * 0.9 + 2 * math.sin(u * 0.8)))
        m = (s - a) / (b - a) * n
        if 0 < m < n:  # a dark line where two of them meet
            c = mix(c, "#a86a30", 0.75 * float(smooth(0.42, 0.5, abs(m % 1 - 0.5))))
        return mix(c, "#f4cf94", 0.6 * float(smooth(0.75, 1.0, abs(u) / h)))
    chips = random.Random(3)
    return f, [(chips.uniform(lane.split_ + 4, lane.join_ - 4), chips.uniform(-3.6, 3.6), chips.uniform(0.22, 0.42)) for _ in range(60)]


def bar(world):
    """The giant bar of chocolate that lies over the road, on piles of marshmallows."""
    track = world.track
    x, y, z = track.at(BAR)
    turn = track.yaw(BAR)
    size = 4.6
    near, low = sweet.chocolate(6, 3, size, 0.42), Heap().set(sweet.boxy((6 * size, 3 * size, 1.7), (0, 0, 0.9), "#7f4b32", 0.2))
    world.set(near, (x, y + 7.6, z), turn, s=BAR, hush=True, low=low, roll=0.035)
    out = []
    for side in (-1, 1):
        for along in (-1, 1):
            x, y, z = track.at(BAR + along * 4.3, side * (track.half(BAR) + 3.2))
            for k in range(3):
                world.set(sweet.marshmallow(1.95 - 0.1 * k, (sweet.WHITE, "#ffd3e4")[(k + (side > 0)) % 2]), (x, y - 0.3 + 2.75 * k, z), k, s=BAR, hush=True)
            out.append((x, z, 3.5))
    return out


def groves(world, level, dry):
    """Lollipops, hills of cream, marshmallows, a rolled wafer at the shore."""
    track, clear = world.track, []

    def place(s, side, out, r):
        x, z = track.beside(s, side, out)
        clear.append((x, z, r))
        return (x, level(x, z) - 0.1, z), track.yaw(s, side) + side * 0.5
    for k, (s, side, out, r, tall) in enumerate(((282, 1, 7.5, 3.4, 11.5), (290, 1, 11, 2.6, 8.2), (298, 1, 7, 2.9, 10.0), (310, 1, 13, 3.6, 13.0), (322, 1, 7, 2.5, 7.8), (276, 1, 14, 3.0, 9.5), (300, 1, 19, 3.2, 12.0), (334, 1, 10, 3.0, 10.6), (346, 1, 6.5, 2.2, 7.0),
                                                 (470, 1, 7, 2.6, 8.4), (478, 1, 11, 3.2, 11.0), (770, 1, 8, 3.0, 9.8), (762, 1, 12, 2.6, 8.0), (782, 1, 13, 3.4, 12.0), (205, 1, 8, 2.8, 9.0), (240, 1, 9, 3.2, 10.5), (505, 1, 8, 2.8, 9.4))):
        at, turn = place(s, side, out, r * 0.9)
        near, low = sweet.lolly_tree(k, r, tall)
        world.set(near, at, turn, s=s, low=low, roll=0.05 * math.sin(k * 2.0))
    big, small = sweet.cream(1.0), sweet.cream(1.0, around=7)
    pink, pink_low = sweet.cream(1.0, "#ffd0e4", "#eb9cc0", cherry=True), sweet.cream(1.0, "#ffd0e4", "#eb9cc0", 7)
    for k, (s, side, out, r) in enumerate(((365, 1, 9, 4.6), (377, 1, 8, 3.6), (371, 1, 15, 5.0), (232, 1, 17, 4.4), (252, 1, 8, 3.4), (258, 1, 14, 4.2), (560, 1, 9, 3.6), (545, 1, 15, 4.6), (730, -1, 6, 2.8), (738, -1, 9, 3.4), (800, 1, 9, 3.8), (20, 1, 17, 5.0), (400, 1, 13, 4.4), (60, -1, 6.5, 2.7), (520, -1, 6, 2.6), (200, -1, 5.0, 2.2))):
        at, turn = place(s, side, out, r)
        world.set((big, pink)[k % 2], at, turn, r, low=(small, pink_low)[k % 2])
    for k, (s, side, out, r) in enumerate(((420, 1, 7, 2.6), (430, 1, 8, 3.0), (425, 1, 14, 3.4), (440, 1, 12, 3.2), (452, 1, 7, 2.4), (745, 1, 9, 2.8), (738, 1, 14, 3.0), (820, 1, 14, 2.6), (828, 1, 10, 2.2), (30, 1, 12, 2.4), (460, 1, 14, 3.0))):
        at, turn = place(s, side, out, r)
        world.set(sweet.marshmallow(r, (sweet.WHITE, "#ffe0ec", "#fff2d8")[k % 3]), at, turn, low=sweet.marshmallow(r, (sweet.WHITE, "#ffe0ec", "#fff2d8")[k % 3], 7))
    # the rolled wafer that lies between the road and the milk, as in the picture
    (x, y, z), turn = place(95, -1, 7.0, 8)
    roll = Heap()
    v, f, c, n, m = [], [], [], 18, 14
    for r in (2.7, 2.2):
        first = len(v)
        for k in range(m + 1):
            for i in range(n):
                a = TAU * (i / n + 0.05 * k)
                v.append((-8 + 16 * k / m, r * math.cos(a), r * math.sin(a)))
        for k in range(m):
            for i in range(n):
                j = (i + 1) % n
                f.append((first + k * n + i, first + k * n + j, first + (k + 1) * n + j, first + (k + 1) * n + i))
                c.append(lin("#8a5230" if (i + 9 * (k % 2) * 0) % 6 < 2 else "#f0cf94"))
    for k in (0, m):
        for i in range(n):
            j = (i + 1) % n
            o = (m + 1) * n
            f.append((k * n + i, k * n + j, o + k * n + j, o + k * n + i))
            c.append(lin("#fff2d8"))
    roll.faces(v, f, A(c), "paint_both", shade=0.3)
    for x_ in (-7.4, 7.4):  # chocolate cream inside
        roll.faces([(x_, 2.3 * math.cos(TAU * i / 14), 2.3 * math.sin(TAU * i / 14)) for i in range(14)], [tuple(range(14))], ["#7a4a30"] * 14, "paint_both")
    world.set(roll, (x, y + 2.5, z), turn - 0.75, low=Heap().set(lathe([(2.6, -8), (2.6, 8)], ["#cfa066"] * 2, 7), tilt=0, roll=math.pi / 2))
    return clear


def main():
    reset()
    track = kit.Track("milk")
    track.cut.lift(*floating(track))
    world = valley.valley(track, pieces=8, floors=3)
    ground = shape(track)
    level = valley.ground_level(track, ground)
    seats = []

    def dry(x, z, r=0.0):
        return milk(x, z) > r + 1.0
    surface(world)
    raft(world)
    clear = bar(world) + groves(world, level, dry)
    clear += [sweet.stand(world, s, side, seats) for s, side in STANDS]
    paint, chips = crumbs(track)
    kit.road(world, sweet.tar(track), sweet.MARKS, columns=6, step=3.0, shoulder="#e88ab4", sides=("#ff6fa8", "#fff2c0", "#7fd0f0"), lip="#ffffff", arrows="#ffffff", cut_colour=valley.cut_paint(track, paint, lambda s, u, h, edge=1.0: sweet.tar(track)(s, u, h)), cut_marks=[], wedge="#f79cc4")
    for s, u, r in chips:
        valley.spot(world, track.cut, s, u, r, "#7a4a30", 9)
    sweet.cane_barrier(world)
    valley.chevrons(world, "#ffffff", "#f0568a")
    valley.fork(world, level)
    kit.land(world, ground, sweet.icing("#ffa9cc", "#f78fbc", spots=shore), (-175, 175, -185, 175), spacing=lambda x, z, gap: 3.8 if abs(milk(x, z)) < 5 or 22 < gap < 42 else min(16.0, max(3.8, 2.4 + 0.42 * gap)), step=3.5)
    sweet.sea(world)
    clear += [sweet.lollies_late(world, "LateLollies0", 392, 1, 7.0, level), sweet.lollies_late(world, "LateLollies1", 488, 1, 7.0, level), sweet.lollies_late(world, "LateLollies2", 792, 1, 6.5, level)]
    sweet.balloons_late(world, "LateBalloons", [(-20 + 14 * k, 9 + 4 * (k % 3), -30 + 17 * ((k * 2) % 5), 2.2 + 0.5 * (k % 2)) for k in range(7)])
    drops = [(sweet.gumdrop(1, c), sweet.gumdrop(1, c, 6)) for c in (sweet.RED, sweet.GREEN, sweet.ORANGE, sweet.BLUE, sweet.VIOLET, sweet.YELLOW)]
    sweet.scatter(world, clear, level, [q[0] for q in drops], 60, 2.2, 14, (0.6, 1.5), 21, dry, low=[q[1] for q in drops])
    trees = [(sweet.cotton(1, c, k), sweet.cotton(1, c, k, True)) for k, c in enumerate(("#ff9fcf", "#9fd8ff", "#cdb0ff"))]
    sweet.scatter(world, clear, level, [q[0] for q in trees], 30, 9, 20, (1.9, 2.9), 22, dry, apart=1.2, low=[q[1] for q in trees])
    marsh = [sweet.marshmallow(1, c, 9) for c in (sweet.WHITE, "#ffd3e4")]
    sweet.scatter(world, clear, level, marsh, 26, 2.4, 16, (0.7, 1.3), 23, dry, low=False)
    puffs = [(sweet.cream(1, around=12), sweet.cream(1, around=6)), (sweet.cream(1, "#ffd0e4", "#eb9cc0", 12), sweet.cream(1, "#ffd0e4", "#eb9cc0", 6))]
    sweet.scatter(world, clear, level, [q[0] for q in puffs], 44, 2.2, 18, (0.7, 1.7), 24, dry, low=[q[1] for q in puffs])
    sweet.sprinkles(world, level, 900, dry)
    paths = sweet.airship(world, [[90, 24, 40], [60, 27, 95], [0, 25, 110], [-70, 27, 96], [-104, 24, 40], [-80, 27, -30], [-110, 25, -80], [-50, 28, -120], [40, 25, -122], [112, 27, -90], [96, 24, -20]])
    sweet.horizon(world)
    world.save(sweet.numbers(seats, paths=paths))


if __name__ == "__main__":
    main()
