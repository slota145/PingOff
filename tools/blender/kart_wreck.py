"""The pirate wreck in the land under the sea -> assets/models/kart/world_wreck.glb and .json (docs/references/kart_tracks_sea.jpg, in the middle): over the sand, round a pool, past a chest
as big as a house; the shortcut runs through the hull of the ship. Shared: kart_deep.py. Usage: tools/blender/build.sh kart_wreck.py"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kart_deep as deep  # noqa: E402
import kart_road as kit  # noqa: E402
import kart_valley as valley  # noqa: E402
from kart_movers import boxy  # noqa: E402
from kart_soft import A, TAU, Heap, ball, lathe, lin, mix, node, rope, smooth  # noqa: E402
from shapes import reset  # noqa: E402

POOL = [[(48, -118, 19), (84, -128, 21)]]
STANDS = [(8, 1), (22, 1), (1044, 1), (1030, 1), (14, -1)]
SHIP = 74                    # metres of the shortcut: here it runs through the hull
WOOD, DARK, PALE, CREAM = "#9a6638", "#6b4426", "#c08c50", "#e8dcc0"
FROM, TO = -54.0, 13.0       # the ship lies across the shortcut: its bow far inside of the loop, its stern just behind the road
HOLE = 6.9


def wide(t):
    """Half its width on deck; t 0 = the bow, 1 = the stern."""
    return 0.25 + 8.2 * min(1.0, (t / 0.36)) ** 0.62 * (1 - 0.16 * max(0.0, (t - 0.72) / 0.28))


def deck(t):
    return 10.6 + 3.0 * max(0.0, 1 - t / 0.30) ** 1.6 + 1.3 * max(0.0, (t - 0.6) / 0.4)


def ship(low=False):
    """x along the ship (the shortcut crosses it at x = 0), the road runs along y."""
    h = Heap()
    n, rows = (17, 3) if low else (34, 7)
    X = [FROM + (TO - FROM) * i / n for i in range(n + 1)]
    v, f, c = [], [], []

    def hull(x, side, k):
        t, q = (x - FROM) / (TO - FROM), k / rows
        w = wide(t) * (0.34 + 0.66 * math.sin(math.pi / 2 * min(1.0, q * 1.12)) ** 0.8)
        return (x - 3.0 * (1 - q) * -1 * max(0.0, 1 - t / 0.25), side * w, -1.2 + (deck(t) + 1.2) * q)
    for side in (-1, 1):
        for i in range(n):
            for k in range(rows):
                m = (X[i] + X[i + 1]) / 2
                top = deck((m - FROM) / (TO - FROM)) * (k + 1) / rows
                if abs(m) < HOLE + 0.4 and top < 9.0:
                    continue
                if not low and ((i, k, side) in ((9, 4, 1), (10, 4, 1), (15, 3, -1), (5, 3, -1), (6, 3, -1), (18, 5, 1))):
                    continue  # planks that are missing
                b = len(v)
                v += [hull(X[i], side, k), hull(X[i + 1], side, k), hull(X[i + 1], side, k + 1), hull(X[i], side, k + 1)]
                f.append((b, b + 1, b + 2, b + 3))
                tone = mix(WOOD, DARK, 0.18 + 0.55 * (k % 2) + 0.12 * math.sin(i * 2.7 + k)) if k < rows - 1 else lin(PALE)
                c += [mix(tone, "#4f9c84", 0.45 * max(0.0, 1 - k / 2.0)), mix(tone, "#4f9c84", 0.45 * max(0.0, 1 - k / 2.0)), tone, tone]
    h.faces(v, f, A(c), "paint_both", shade=0.3)
    d, g, e = [], [], []
    for i, x in enumerate(X):  # the deck
        t = (x - FROM) / (TO - FROM)
        for s in (-1, 1):
            d.append((x, s * (wide(t) - 0.1), deck(t) - 1.0))
            e.append(mix(PALE, WOOD, 0.35 * (i % 2)))
    h.faces(d, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], A(e), "paint_both")
    stern = [hull(TO, s, k) for k in range(rows + 1) for s in (-1, 1)]
    h.faces(stern, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(rows)], [mix(WOOD, DARK, 0.4 * (k // 2 % 2)) for k in range(len(stern))], "paint_both")
    # the house on its stern
    a, b, base_ = 1.5, TO + 1.0, deck(0.95) - 1.0
    for s in (-1, 1):
        for q, (z0, z1) in enumerate(((0, 1.6), (1.6, 3.2), (3.2, 4.6))):
            h.set(boxy((b - a, 0.6, z1 - z0), ((a + b) / 2, s * 6.7, base_ + (z0 + z1) / 2), (WOOD, PALE, WOOD)[q], 0.05))
    for x in (a, b - 0.3):
        h.set(boxy((0.6, 13.4, 4.6), (x, 0, base_ + 2.3), WOOD, 0.08))
    h.set(boxy((b - a + 1.2, 14.6, 0.5), ((a + b) / 2, 0, base_ + 4.8), PALE, 0.12))
    if low:
        for x, tall in ((-40, 15), (-17, 22), (7, 15)):
            h.pieces(rope([(x, 0, 8), (x, 0, 9 + tall)], [0.6, 0.35], DARK, 2, 4, (1, 0, 0)))
        return h
    for k in range(9):  # railing
        x = a + (b - a) * k / 8
        for s in (-1, 1):
            h.set(boxy((0.28, 0.28, 1.5), (x, s * 7.0, base_ + 5.7), PALE, 0.04))
    for s in (-1, 1):
        h.set(boxy((b - a + 0.6, 0.45, 0.3), ((a + b) / 2, s * 7.0, base_ + 6.5), "#e0ac5c", 0.06))
        for x in (3.4, 7.2, 11.0):  # windows with light
            h.set(boxy((2.3, 0.3, 2.3), (x, s * 7.0, base_ + 2.4), "#e0ac5c", 0.05)).set(deep.glowing(boxy((1.7, 0.3, 1.7), (x, s * 7.1, base_ + 2.4), "#ffe9a0", 0.05)))
    for y in (-4.2, 0, 4.2):
        h.set(boxy((0.3, 2.6, 2.6), (b + 0.05, y, base_ + 2.4), "#e0ac5c", 0.05)).set(deep.glowing(boxy((0.3, 2.0, 2.0), (b + 0.14, y, base_ + 2.4), "#ffe9a0", 0.05)))
    for s in (-1, 1):  # the edge of the deck, cannons
        p = [(x, s * (wide((x - FROM) / (TO - FROM)) + 0.12), deck((x - FROM) / (TO - FROM)) + 0.1) for x in X[1:]]
        h.pieces(rope(p, [0.34], "#d8a050", 40, 5, (0, 0, 1)))
        for x in (-41, -34, -26, -18, -11):
            t = (x - FROM) / (TO - FROM)
            y = s * wide(t) * 0.985
            h.set(boxy((2.0, 0.5, 1.9), (x, y, 6.9), DARK, 0.08), (0, 0, 0))
            h.pieces(rope([(x, y - s * 0.5, 6.9), (x, y + s * 1.6, 6.9)], [0.55, 0.62], "#3d4a5c", 2, 9, (1, 0, 0)), ball((x, y + s * 1.62, 6.9), (0.42, 0.08, 0.42), "#1c2430", None, 8, 4))
    # masts, yards, torn sails, a string of flags
    tops = []
    for x, tall, yards in ((-40, 15.5, ((10.5, 6.5),)), (-17, 23.0, ((10.0, 9.0), (17.5, 6.5))), (6.5, 14.5, ((10.5, 5.5),))):
        up = deck((x - FROM) / (TO - FROM)) - 1.0
        lean = 0.05 if x > -30 else -0.10
        top = (x + lean * tall, 0, up + tall)
        h.pieces(rope([(x, 0, up), top], [0.66, 0.34], DARK, 3, 9, (1, 0, 0)))
        tops.append(top)
        for q, w in yards:
            at = A((x + lean * q, 0, up + q))
            h.pieces(rope([at + A((0, -w, 0.7)), at + A((0, w, -0.7))], [0.26, 0.26], WOOD, 2, 7, (1, 0, 0)))
            m = 12
            sail, faces, tones = [], [], []
            for i in range(m + 1):
                y = -w + 2 * w * i / m
                long = (4.6 + 2.0 * math.sin(i * 1.9 + x) + (2.0 if i % 3 == 0 else 0)) * (0.55 if 4 <= i <= 6 else 1.0)
                for j in range(4):
                    r = j / 3
                    sail.append((at[0] + 0.3 + 1.7 * math.sin(math.pi * 0.62 * r), y, at[2] - 0.7 * y / w - long * r))
                    tones.append(mix(CREAM, "#a8a890", 0.12 + 0.35 * r + 0.10 * (i % 2)))
            faces = [(i * 4 + j, (i + 1) * 4 + j, (i + 1) * 4 + j + 1, i * 4 + j + 1) for i in range(m) for j in range(3) if (i, j) not in ((3, 1), (8, 2), (9, 1))]
            h.faces(sail, faces, A(tones), "paint_both", shade=0.25)
    crow = lathe([(1.0, 0), (1.55, 1.4), (1.35, 1.4), (0.9, 0.3)], [DARK, PALE, WOOD, DARK], 12)
    h.set(crow, (-16.0, deck(0.55) + 18.6, 0))
    h.faces([(-15.8, 0.05, tops[1][2] - 0.2), (-12.0, 0.4, tops[1][2] - 0.6), (-12.3, 0.1, tops[1][2] - 3.0), (-15.8, 0, tops[1][2] - 2.6)], [(0, 1, 2, 3)], ["#2c2e40"] * 4, "paint_both")  # the flag
    for s in (-0.08, 0.30):
        h.pieces(ball((-14.0, s, tops[1][2] - 1.35), (0.55, 0.06, 0.5), "#ffffff", None, 9, 5), ball((-14.0, s, tops[1][2] - 1.95), (0.32, 0.06, 0.22), "#ffffff", None, 7, 4))
    ends = [(FROM - 6, 0, deck(0) + 3.4), tops[0], tops[1], tops[2], (TO + 1, 0, base_ + 6)]
    k = 0
    for p, q in zip(ends, ends[1:]):
        p, q = A(p), A(q)
        m = max(5, round(np.linalg.norm(q - p) / 2.0))
        line = [p + (q - p) * i / m - A((0, 0, 2.2 * math.sin(math.pi * i / m))) for i in range(m + 1)]
        h.pieces(rope(line, [0.07], CREAM, m + 1, 3, (0, 1, 0)))
        for i in range(m):
            x0, x1 = line[i], line[i + 1]
            h.faces([x0, x0 * 0.2 + x1 * 0.8, x0 * 0.6 + x1 * 0.4 - A((0, 0, 1.5))], [(0, 1, 2)], [("#f0503c", "#ffcf3a", "#3f8ff0", "#4cc25a", "#a57be0")[k % 5]] * 3, "paint_both")
            k += 1
    h.pieces(rope([(FROM + 5, 0, deck(0.05) - 0.6), (FROM - 7, 0, deck(0) + 3.6)], [0.6, 0.25], DARK, 3, 8, (0, 1, 0)))  # bowsprit
    h.set(lathe([(0.0, 0.1), (0.7, 0.2), (0.95, 0.5), (0.7, 0.8), (0, 0.9)], [deep.GOLD] * 5, 12), (FROM - 7.4, deck(0) + 3.0, 0))
    for x in (-30, -24):  # shrouds
        for s in (-1, 1):
            foot = (x * 1.0 + 2, s * wide(0.45), deck(0.4))
            h.pieces(rope([foot, (-17.2 + (x + 27) * 0.05, 0, deck(0.5) + 15)], [0.09, 0.09], CREAM, 2, 3, (1, 0, 0)))
    return h


def hole(world):
    """The tunnel through the hull: ribs of the ship, lanterns, broken planks round its mouths."""
    import kart_ways as base
    lane = world.track.cut
    on = base.Along(world, lane)
    rnd = random.Random(3)
    for part, (a, b) in enumerate(((SHIP - 8.6, SHIP), (SHIP, SHIP + 8.6))):
        h, low = Heap(), Heap()
        n = 5
        for k in range(n):
            s0, s1 = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
            for i in range(12):
                base.arch(on, h, s0, s1, HOLE, HOLE + 0.55, math.pi * i / 12, math.pi * (i + 1) / 12, mix(DARK, WOOD, 0.2 + 0.5 * ((i + k) % 2)), -0.4, 1.18)
            for i in range(4):
                base.arch(on, low, s0, s1, HOLE, HOLE + 0.55, math.pi * i / 4, math.pi * (i + 1) / 4, mix(DARK, WOOD, 0.4), -0.4, 1.18)
        for s in (a + 1.6, b - 1.6):
            for i in range(12):
                base.arch(on, h, s - 0.4, s + 0.4, HOLE - 0.35, HOLE + 0.1, math.pi * i / 12, math.pi * (i + 1) / 12, PALE, -0.4, 1.18)
        x = on.p((a + b) / 2, 0, HOLE * 1.18 - 1.7)
        h.pieces(ball(x, (0.5, 0.5, 0.62), "#ffe28a", None, 9, 6), kind="glow").pieces(rope([x, A(x) + A((0, 0, 1.4))], [0.08, 0.08], DARK, 2, 4, (1, 0, 0)))
        s = a if part == 0 else b
        for i in range(17):  # splinters all round the mouth
            e = math.pi * i / 16
            long = rnd.uniform(0.7, 2.1)
            p = [base.round_(on, s + 0.2 * (i % 2), e - 0.075, HOLE - 0.1, -0.4, 1.18), base.round_(on, s + 0.2 * (i % 2), e + 0.075, HOLE - 0.1, -0.4, 1.18), base.round_(on, s + (0.3 if part else -0.3), e + rnd.uniform(-0.05, 0.05), HOLE + 0.5 + long, -0.4, 1.18)]
            h.faces(p, [(0, 1, 2)], [WOOD, WOOD, PALE], "paint_both")
        world.set(h, (0, 0, 0), s=lane.on((a + b) / 2), hush=True, low=low)


def hut(low=False):
    """A crooked hut of planks."""
    h = Heap()
    for s in (-1, 1):
        for k in range(1 if low else 5):
            q = 1 if low else 5
            h.set(boxy((0.5, 7.0, 5.0 / q), (s * 3.6, 0, 2.5 / q + 5.0 / q * k), mix(WOOD, DARK, 0.35 * (k % 2)), 0.05))
    for y, door in ((-3.4, True), (3.4, False)):
        for i in range(7):
            x = -3.0 + i
            z0 = 3.5 if door and abs(x) < 1.6 else -0.2
            top = 5.0 + 2.6 * (1 - abs(x) / 4.0)
            h.set(boxy((0.96, 0.4, top - z0), (x, y, (top + z0) / 2), mix(PALE, WOOD, 0.5 * (i % 2)), 0.04))
    for s in (-1, 1):
        for k in range(2 if low else 4):
            q = 2 if low else 4
            t = (k + 0.5) / q
            h.set(Heap().set(boxy((5.6 / q + 0.25, 8.6, 0.35), (0, 0, 0), mix(DARK, WOOD, 0.5 * (k % 2)), 0.05)), (s * 4.6 * (1 - t), 4.75 + 3.2 * t, 0), 0.0, roll=s * 0.62)
    return h


def bones(r):
    """A smile of a skull and two bones in the sand."""
    white = "#f4ecd8"
    h = Heap().pieces(ball((0, 0, 0.62 * r), (0.72 * r, 0.7 * r, 0.66 * r), white, None, 12, 8), ball((0, -0.45 * r, 0.16 * r), (0.42 * r, 0.32 * r, 0.26 * r), white, None, 9, 5))
    for s in (-1, 1):
        h.pieces(ball((s * 0.27 * r, -0.62 * r, 0.62 * r), (0.19 * r, 0.12 * r, 0.21 * r), "#4a3a34", None, 8, 5), ball((s * 0.27 * r - 0.05 * r, -0.72 * r, 0.70 * r), (0.05 * r,) * 3, "#ffffff", None, 5, 3))
    h.pieces(rope([(0.10 * r * i - 0.2 * r, -0.76 * r + 0.02 * r * abs(i - 2), 0.17 * r + 0.03 * r * abs(i - 2)) for i in range(5)], [0.035 * r], "#4a3a34", 5, 3, (0, 0, 1)))
    for k, (x, a) in enumerate(((1.3, 0.5), (-1.3, -0.4))):
        d = A((math.cos(a), math.sin(a), 0)) * 0.6 * r
        m = A((x * r, 0.2 * r, 0.14 * r))
        h.pieces(rope([m - d, m + d], [0.10 * r, 0.10 * r], white, 2, 6, (0, 0, 1)))
        for e in (-1, 1):
            for q in (-1, 1):
                h.pieces(ball(m + d * e * 1.05 + A((-d[1], d[0], 0)) * 0.18 * q, (0.15 * r,) * 3, white, None, 6, 4))
    return h


def anchor(r):
    iron = "#5a6a7c"
    h = Heap().pieces(rope([(0, 0, 0.1 * r), (0, 0, 2.3 * r)], [0.13 * r, 0.11 * r], iron, 2, 7, (0, 1, 0)), rope([(-0.6 * r, 0, 1.95 * r), (0.6 * r, 0, 1.95 * r)], [0.09 * r], "#a8733f", 2, 6, (0, 1, 0)))
    p = [(1.05 * r * math.sin(a), 0, 1.05 * r - 1.0 * r * math.cos(a)) for a in np.linspace(-1.3, 1.3, 9)]
    h.pieces(rope(p, [0.10 * r, 0.15 * r, 0.10 * r], iron, 12, 6, (0, 1, 0)))
    ring = [(0.24 * r * math.cos(a), 0, 2.5 * r + 0.24 * r * math.sin(a)) for a in np.linspace(0, TAU, 10)]
    h.pieces(rope(ring, [0.06 * r], iron, 12, 5, (0, 1, 0)))
    for s in (-1, 1):
        h.faces([(s * 1.05 * r, 0, 1.15 * r), (s * 0.62 * r, 0, 0.72 * r), (s * 1.25 * r, 0, 0.5 * r)], [(0, 1, 2)], [mix(iron, "#ffffff", 0.2)] * 3, "paint_both")
    return h


def barrel(r):
    return lathe([(0, 0), (0.72 * r, 0), (0.95 * r, 0.55 * r), (0.97 * r, 0.75 * r), (0.97 * r, 1.25 * r), (0.95 * r, 1.45 * r), (0.72 * r, 2.0 * r), (0, 1.95 * r)], [DARK, DARK, "#5a6a7c", WOOD, WOOD, "#5a6a7c", PALE, WOOD], 11)


def sights(world, level):
    track, out = world.track, []

    def place(s, side, away, r):
        x, z = track.beside(s, side, away)
        out.append((x, z, r))
        return (x, level(x, z) - 0.15, z), track.yaw(s, side)
    x, z = -58, -92  # the chest as big as a house
    world.set(deep.chest(12.0), (x, level(x, z) - 0.6, z), math.atan2(28, -44), low=deep.chest(12.0, True))
    out.append((x, z, 17))
    for dx, dz, r in ((20, -6, 4.2), (-14, 14, 3.6), (12, -18, 2.8)):
        world.set(deep.coins(r, 0.5, 4), (x + dx, level(x + dx, z + dz) - 0.1, z + dz), low=deep.coins(r, 0.5, 4, True))
        out.append((x + dx, z + dz, r))
    x, z = -4, 80  # the hill of gold
    world.set(deep.coins(12.0, 0.5, 2), (x, level(x, z) - 0.3, z), low=deep.coins(12.0, 0.5, 2, True))
    out.append((x, z, 13))
    at, turn = place(858, -1, 13, 7)
    world.set(hut(), at, turn + 0.3, 1.25, low=hut(True))
    for k, (s, side, away, r) in enumerate(((845, -1, 6, 1.9), (1000, 1, 9, 1.7), (290, 1, 8, 2.0), (520, 1, 9, 1.8), (930, -1, 9, 1.8))):
        at, turn = place(s, side, away, r * 1.8)
        world.set(bones(r), at, turn, low=False)
    for k, (s, side, away, r) in enumerate(((250, 1, 9, 2.6), (620, -1, 9, 2.4), (980, 1, 12, 2.8), (40, -1, 9, 2.4))):
        at, turn = place(s, side, away, r * 1.2)
        world.set(anchor(r), (at[0], at[1] - 0.5, at[2]), turn + 0.4, roll=0.22, low=False)
    ready = barrel(1.0)
    for k, (s, side, away) in enumerate(((270, -1, 5), (330, 1, 7), (560, -1, 6), (610, 1, 6), (800, 1, 6), (905, 1, 7), (1010, -1, 7), (120, 1, 14))):
        at, turn = place(s, side, away, 3)
        for j, (dx, dz) in enumerate(((0, 0), (2.1, 0.6), (0.8, 2.0))[:2 + k % 2]):
            world.set(ready, (at[0] + dx, at[1], at[2] + dz), j, 1.1, low=lathe([(0.9, 0), (0.9, 2.0), (0, 2.0)], [WOOD] * 3, 6))
    for k, (s, side, away) in enumerate(((66, -1, 16), (300, -1, 8), (590, -1, 8), (820, 1, 8), (965, -1, 10), (500, -1, 8))):
        at, turn = place(s, side, away, 3.4)
        world.set(deep.chest(2.3), at, turn + side * 0.3, low=deep.chest(2.3, True))
    return out


def main():
    reset()
    track = kit.Track("wreck")
    world = valley.valley(track, pieces=9, floors=3)
    pool = deep.basin(POOL)
    ground = deep.sunk(track, pool, 0.7)
    level = valley.ground_level(track, ground)
    seats = []

    def dry(x, z, r=0.0):
        return pool(x, z) > r + 1.0
    lane = track.cut
    x, y, z = lane.at(SHIP)
    turn = lane.yaw(SHIP) + math.pi
    world.set(ship(), (x, y, z), turn, s=lane.on(SHIP), hush=True, low=ship(True))
    hole(world)
    clear = [(lane.at(SHIP, u)[0], lane.at(SHIP, u)[2], 9.5) for u in range(-60, 15, 6)]
    clear += sights(world, level)
    clear += [deep.stand(world, s, side, seats) for s, side in STANDS]
    clear += deep.coral_arch(world, 320, deep.ORANGE, 4) + deep.coral_arch(world, 940, deep.CORAL, 5)
    paths = deep.shoals(world, [[[60, 1, -118], [84, 0, -138], [96, 1, -124], [74, 0, -112]], [[110, 13, 110], [130, 12, 40], [90, 15, -20], [100, 12, -90], [60, 15, -160], [-20, 12, -130], [-90, 15, -120], [-100, 12, -40], [-80, 14, 30], [-100, 12, 90], [0, 15, 110]]])
    node("DriveManta0", deep.ray(4.0))
    manta = [[-40, 17, -60], [20, 18, -40], [60, 24, 30], [10, 18, 70], [-60, 16, 60], [-90, 15, 0]]
    paths["Manta"] = {"points": manta, "speed": 6.0, "gap": 100.0}
    late = [(track.at(s, u)[0], track.at(s)[1] + 9.5 + 1.5 * (k % 3), track.at(s, u)[2], 1.9 + 0.5 * (k % 2)) for k, (s, u) in enumerate(((50, 7), (130, 8), (260, -8), (400, -7), (590, 6), (700, -8), (850, 7), (960, -6)))]
    deep.jellies_late("LateJellies", late)
    clear += [deep.corals_late(world, "LateCorals%d" % k, s, side, 9.0, level) for k, (s, side) in enumerate(((215, 1), (575, -1), (985, -1)))]

    def spots(x, z, gap, c):  # weeds on the upper half, sand everywhere else
        k = float(smooth(-10, -50, z + 14 * math.sin(x * 0.06)))
        sand = mix("#f2dca6", "#e2c084", 0.5 + 0.5 * math.sin(x * 0.11 + 1.5 * math.sin(z * 0.09)))
        return mix(sand, c, k)

    def cut(s, u, h):
        c = mix("#b98a54", "#a37444", 0.5 + 0.5 * float(np.sign(math.sin(s * 2.0))))
        c = mix(c, "#7a5230", 0.8 * float(smooth(0.93, 1.0, abs(math.sin(s * 2.0 + math.pi / 2)))))
        return mix(c, "#f0d8a4", 0.75 * float(smooth(0.72, 0.96, abs(u / h) + 0.06 * math.sin(s * 0.8))))
    light = [(0, 40), (60, -120), (-60, -60), (120, 20), (-110, 60), (40, 110), (-40, -150), (110, -140), (-140, -60), (70, 60), (30, 0), (-20, 110)]
    deep.finish(world, ground, level, deep.ground(side=("#a87a4c", "#6f4c32"), spots=spots), seats, clear, dry, (-170, 180, -220, 185),
                lambda x, z, gap: 4.8 if abs(pool(x, z)) < 6 or 22 < gap < 40 else min(16.0, max(4.8, 2.4 + 0.42 * gap)), paths, "wreck", cut, stone=("#b98a58", "#e0bd84"), much=0.8, light=light, seed=40)


if __name__ == "__main__":
    main()
