"""The islands of the galleon game (docs/references/sea_islands.jpg, sea_map.jpg, sea_seas.jpg): assets/models/sea/{harbor,palm_a,palm_b,palm_c,igloo,temple,volcano,
mushroom,night}.glb and their entries in islands.json. Nodes: Near, Low, Glow, Flag0.., harbor also SpinLight, volcano also Lava. Kit: sea_land.py.
Every pier looks towards +z. Usage: tools/blender/build.sh "sea_islands.py [name ...]" """
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sea_harbor as B  # noqa: E402
from sea_land import (A, EARTH, EARTH_DARK, EARTH_LIGHT, GRASS, GRASS_DARK, GRASS_LIGHT, ICE, ICE_DARK, ICE_LIGHT, SAND, SAND_DARK, SKIN, SNOW, SNOW_DARK, STONE, STONE_DARK,  # noqa: E402,F401
                      STONE_LIGHT, TAU, WOOD, WOOD_DARK, WOOD_LIGHT, Heap, Island, aim, barrel, barrel_low, box, bush, bush_low, chunk, crate, crate_low, crystals, disc, fern, flat_star, gem,
                      lantern, lathe, lin, lump, mix, one_kind, palm, pine, place, polar, post, put, reset, rope, rope_bridge, rot, shell, smooth, solid, spread, stairs, stone, tree, tree_low, tuft)

ROCK = (STONE, STONE_DARK, STONE_LIGHT)
MUD = (EARTH, EARTH_DARK, EARTH_LIGHT)


def grass(seed=1, colors=(GRASS_DARK, GRASS_LIGHT)):
    return tuft(5, 0.55, *colors, seed, 0.09, 0.45)


def flower(seed=1, colors=("#ff8fb8", "#fff3a8", "#ffffff")):
    h = tuft(4, 0.4, GRASS_DARK, GRASS_LIGHT, seed, 0.07, 0.4)
    for k in range(3):
        a = TAU * k / 3 + seed
        h.set(lump((0.11, 0.11, 0.09), colors[seed % len(colors)], "#e8a030", k, 4, 2, 0, low=-0.5), (0.24 * math.sin(a), 0.42 + 0.06 * k, 0.24 * math.cos(a)))
    return h


def seaside(isl, sand, seed=1, count=10):
    """Shells, starfish and pebbles on the beach."""
    looks = [lambda k: flat_star(0.62, "#f0694a", "#ff9a78"), lambda k: shell(0.42), lambda k: stone(0.35, 0.28, k), lambda k: shell(0.34, "#d8b8f0", "#fbf0ff"), lambda k: flat_star(0.5, "#f5943c", "#ffc878")]
    isl.scatter(lambda k: looks[k % 5](k), count, sand, (0.8, 1.3), seed, 1.6, edge=2.0, sink=0.02)


# --- the home ---

def harbor():
    isl = Island("harbor")
    sand = isl.beach([(-28, 8), (-26, 18), (-16, 25), (-5, 27), (5, 26), (13, 21), (20, 18), (30, 16), (34, 7), (28, -2), (0, -4), (-24, -2)], 1.25)
    town = isl.plate([(-29, 9), (-34, -4), (-29, -18), (-15, -27), (3, -30), (20, -29), (31, -22), (34, -9), (28, -1), (17, 3), (13, 10), (3, 13), (-9, 12), (-21, 14)], 2.6, (GRASS, GRASS_DARK, GRASS_LIGHT), ROCK, over=sand)
    quay = isl.plate([(1, 15), (0.6, 22), (1, 31), (7, 31.4), (13.4, 31), (13.8, 22), (13, 14), (7, 12)], 1.5, ("#c9c0b4", "#aaa095", "#e2dacd"), ("#b3a89c", "#857b75", "#d2c8ba"), over=sand, lip=False)
    hill = isl.plate(polar([8.5, 9.6, 9.2, 9.8, 9.0, 8.8, 9.4, 9.0, 8.6], (21, -15.5)), 6.6, (GRASS, GRASS_DARK, GRASS_LIGHT), ROCK, 1.8, over=town, seed=4)
    road = ("#d9ccb6", "#b3a58f")
    isl.path(town, [(7, 13.5), (6.5, 7), (3, 1), (-2, -6), (-4, -14)], *road, wide=7.0)
    isl.path(town, [(-3, -5), (-12, -4), (-22, -5), (-27, -3)], *road, wide=4.0)
    isl.path(town, [(0, -8), (4, -9), (6.5, -9.8)], *road, wide=4.0)
    isl.path(town, [(5, 4), (13, 3), (21, -2)], *road, wide=3.4)
    isl.path(town, [(-12, 13), (-11, 6), (-12, -4)], *road, wide=3.0)
    isl.path(hill, [(11, -11.8), (16, -12.0), (21, -11.5)], *road, wide=3.0)
    isl.path(quay, [(7, 11), (7, 32)], "#d6ccbe", "#b5a99b", wide=7, stones=True)
    isl.ground()
    h, low, glow = isl.near, isl.low, isl.glow
    isl.climb(town, (7, 9), (7, 18), 5.0)
    isl.climb(town, (-12, 9), (-12, 20))
    isl.climb(town, (20.4, -3), (21, 7))
    isl.climb(hill, (15, -11.9), (5, -9.8))
    # houses and stalls
    tower = (21.5, -17.0)
    a, b, g, lamp = B.lighthouse(20.0)
    isl.set(a, *tower, -0.35, low=b, y=6.55, clear=4.2)
    glow.set(g, (tower[0], 6.55, tower[1]), -0.35)
    isl.moving.append(("SpinLight", B.beam(), (tower[0], 6.55 + lamp, tower[1])))
    a, b, g = B.cottage()
    isl.set(a, -20.5, -14.5, 0.55, 1.15, low=b, y=2.6, clear=4.6)
    glow.set(g, (-20.5, 2.6, -14.5), 0.55, 1.15)
    a, b, g = B.round_house()
    isl.set(a, -5.5, -22.5, 0.12, 1.1, low=b, y=2.6, clear=3.6)
    glow.set(g, (-5.5, 2.6, -22.5), 0.12, 1.1)
    for k, (x, z, turn, colors, goods) in enumerate(((-20.5, 2.5, 1.0, ("#3f8fd8", "#eef6ff"), ("#f2693c", "#ff9d3c", "#e8483f")), (-12.5, -12.0, 0.7, ("#ffcf45", "#fff6da"), ("#58b8e0", "#8ad06a", "#4a94de")),
                                                     (11.5, 5.6, -1.0, ("#34b8b8", "#effcf8"), ("#f08cc0", "#ffd23c", "#b67ae0")), (-16, 20.5, 0.35, ("#ea453f", "#fff8ee"), ("#8ad06a", "#ffd23c", "#ee6a5a")))):
        a, b = B.stall(colors, goods, seed=k)
        isl.set(a, x, z, turn, 1.1, low=b, clear=2.9)
        s, c = math.sin(turn), math.cos(turn)
        for dx, dz, what in ((2.9, 0.6, barrel(1.1, 0.85, 7)), (-3.0, 0.2, crate(1.0)), (-2.9, -1.1, crate(0.8))):
            isl.set(what, x + dx * c + dz * s, z - dx * s + dz * c, turn + 0.3, low=False)
    # the shipyard
    a, b = B.crane()
    isl.set(a, 11.6, 25.0, -0.10, low=b, y=1.5, clear=2.2)
    a, b = B.rowboat()
    isl.set(a, 17.9, 25.65, 0.12, low=b, y=3.0)
    isl.set(a, 18.6, 30.2, 0.75, low=b, y=-0.32)
    isl.set(a, 23.6, 22.6, -0.5, low=False, y=-0.32)
    a, b = B.skeleton_ship()
    isl.set(a, 26.0, 9.5, 0.35, low=b, y=1.0, clear=5.2)
    for k in range(5):
        box((0.34, 0.14, 4.0), (21.2 + 0.4 * (k % 3), 1.25 + 0.15 * (k // 3), 11.4), mix(WOOD, WOOD_LIGHT, 0.2 * k), 0.15, h=h)
    for x, z, s in ((3.0, 27.2, 1.2), (3.2, 25.6, 1.0), (2.9, 26.4, 0.95)):
        isl.set(crate(s), x, z, x + z, y=1.5 if s != 0.95 else 2.62, low=False if s != 1.2 else crate_low(s))
    for x, z in ((2.2, 23.8), (3.3, 23.9)):
        isl.set(barrel(1.2, 0.95, 10), x, z, y=1.5, low=False)
    for x, z in ((1.4, 30.3), (12.8, 30.3), (1.3, 19), (13.2, 19.5)):
        post((x, 1.0, z), (x, 2.3, z), 0.28, "#6f7683", 7, "#9aa5b8", 0.22, 0.06, h)
    isl.pier(7, 30.2, 43.0, 1.4, 4.0)
    lantern(h, glow, 9.6, 1.5, 29.8, 3.4, 0.9, -1.57)
    lantern(h, glow, 3.4, 2.6, 9.6, 3.2, 0.8, 1.2)
    lantern(h, glow, -7.6, 2.6, -9.6, 3.2, 0.8, 0.9)
    lantern(h, glow, 14.0, 6.6, -8.8, 3.0, 0.8, 0.4)
    for p, q in (((-7.6, 5.7, -9.6), (3.4, 5.7, 9.6)),):
        h.set(B.pennants((-16.4, 6.4, -9.7), (-7.6, 5.7, -9.6), 0.5, 8))
        h.set(B.pennants(p, q, 1.0, 16))
    for x, z, t, l, a, s in ((-29.5, -6, 9.2, 1.8, -1.5, 1), (-26, -12, 7.6, 1.4, -2.4, 2), (-12.5, -23, 9.8, 1.7, -0.9, 3), (3.5, -26, 8.6, 1.9, 0.9, 4), (29, -5.5, 7.4, 1.5, 1.6, 5), (-25.5, 13.5, 8.0, 2.2, -0.7, 6)):
        isl.palm(x, z, t, l, a, s)
    isl.stops = {"market": (-8.5, -7), "lighthouse": (19.8, -11.6), "shipyard": (20.6, 8.5), "house": (-17.0, -8.5), "quay": (7, 26)}
    isl.digs = [(-22, 17.5), (-3.5, 22.5), (29.5, -14), (-26, 5), (9, -22)]
    isl.free += [(x, z, 1.5) for x, z in isl.digs] + [(x, z, 1.2) for x, z in isl.stops.values()]
    isl.scatter(lambda k: bush(1.2, k), 8, town, (0.8, 1.3), 5, 2.4, low=lambda k: bush_low(1.2))
    isl.scatter(lambda k: bush(1.0, k), 2, hill, (0.8, 1.1), 6, 2.0, low=lambda k: bush_low(1.0))
    isl.scatter(lambda k: flower(k) if k % 2 else grass(k), 9, town, (0.8, 1.4), 7, 1.0)
    isl.scatter(lambda k: flower(k) if k % 2 else grass(k), 5, hill, (0.8, 1.4), 8, 1.0)
    seaside(isl, sand, 3, 10)
    spread(isl, town, lambda k: stone(1.5, 2.6, k), 11, 0.9, 2, clear=lambda x, z: z > 9)
    isl.finish(22000)


# --- the south: sand and palms ---

def jungle(isl, plate, ferns, bushes, tufts, seed=1, **more):
    isl.scatter(lambda k: bush(1.2, k + seed), bushes, plate, (0.8, 1.3), seed, 2.2, low=lambda k: bush_low(1.2), **more)
    isl.scatter(lambda k: fern(1.8, 6, k), ferns, plate, (0.8, 1.2), seed + 1, 1.7, **more)
    isl.scatter(lambda k: flower(k) if k % 3 == 0 else grass(k), tufts, plate, (0.8, 1.5), seed + 2, 0.9, **more)


def palm_a():
    """The hill with the big X."""
    isl = Island("palm_a")
    hill = (4, -8, 4.6, 10.5)
    sand = isl.beach(polar([25, 26, 28, 25, 29, 31, 28, 26, 29, 32, 29, 25]), 1.25, [hill, (-14, -4, 1.2, 8), (18, 0, 0.8, 7)])
    isl.path(sand, [(8, 25), (6, 17), (0, 10), (1, 4), (4, 0)], "#ffeebc", "#f0d596", 3.4, False)
    isl.patch(sand, polar([7, 9, 7.5, 9.5, 10, 8], (-16, -1)))
    isl.patch(sand, polar([5.5, 7.5, 8, 6, 7, 6], (19, 3)))
    isl.patch(sand, polar([5, 9, 5, 5, 8, 5], (2, -21), squash=0.7))
    isl.ground()
    # the X lies on the slope that looks at the pier
    x, z = 4.0, -1.8
    y = isl.height(x, z)
    tilt = math.atan2(isl.height(x, z - 2.5) - isl.height(x, z + 2.5), 5.0)
    from sea_things import board
    mark, plain = Heap(), Heap()
    for turn, up in ((math.pi / 4, 0.32), (-math.pi / 4, 0.58)):
        board(mark, 8.6, 1.75, 0.34, up, turn)
        put(plain, A([(-0.87, up, -4.3), (0.87, up, -4.3), (0.87, up, 4.3), (-0.87, up, 4.3)]) @ rot(turn).T, [(0, 1, 2, 3)], [lin("#ea453f")] * 4, up=True, shade=0.1)
    for q in ((0, 0), (0.5, 0.2), (-0.45, -0.25)):
        mark.set(lump((0.17, 0.17, 0.12), "#f0c8a8", "#8f2622", 1, 7, 3, 0), (q[0], 0.60, q[1]))
    isl.set(mark, x, z, 0, y=y, low=plain, tilt=tilt, clear=5.0)
    for px, pz, t, l, a, s in ((-20, 1, 9.0, 2.2, -1.4, 1), (-14, -5, 10.4, 1.8, 0.4, 2), (-12, 4, 7.4, 1.8, 0.9, 3), (20, 1, 8.8, 2.4, 1.2, 4), (16.5, 6, 7.0, 1.8, -0.7, 5), (-3, -21, 8.6, 1.6, -0.6, 6), (8, -21, 9.4, 2.0, 0.8, 7)):
        isl.palm(px, pz, t, l, a, s)
    isl.pier(8, 21.5, 39.7)
    isl.stops = {"x": (4, 6.0), "top": (4, -8.5), "palms": (-8, 7)}
    isl.digs = [(4.0, 5.0), (-9, 15), (18, 12.5), (-22, -11), (12, -17)]
    isl.free += [(a, b, 1.4) for a, b in isl.digs] + [(a, b, 1.2) for a, b in isl.stops.values()]
    boxes = ((-30, -6, -14, 10), (11, 28, -4, 12), (-10, 14, -29, -17))
    for k, q in enumerate(boxes):
        jungle(isl, sand, 4, 2, 9, 10 + k * 5, box=(q[0] + 2, q[1] - 2, q[2] + 2, q[3] - 2))
    seaside(isl, sand, 2, 14)
    isl.scatter(lambda k: stone(1.1, 0.9, k), 6, sand, (0.7, 1.3), 9, 3.0, edge=1.5)
    isl.finish()


def hut():
    """A straw hut on short legs, open towards +z."""
    h, low = Heap(), Heap()
    box((5.0, 0.25, 4.4), (0, 0.22, 0), WOOD_LIGHT, h=h, bevel=0.05)
    for x in (-2.2, 2.2):
        for z in (-1.8, 1.8):
            post((x, -0.6, z), (x, 2.9, z), 0.16, "#c9a05c", 6, h=h)
    n = 14
    for k in range(n):
        x = -2.2 + 4.4 * k / (n - 1)
        post((x, 0.3, -1.8), (x, 2.8, -1.8), 0.15, mix("#e2c078", "#b98d4c", (k * 3 % 5) / 5), 5, h=h)
    for s in (-1, 1):
        for k in range(8):
            z = -1.6 + 2.0 * k / 7
            post((s * 2.2, 0.3, z), (s * 2.2, 2.0 if k > 3 else 2.8, z), 0.15, mix("#e2c078", "#b98d4c", (k * 3 % 5) / 5), 5, h=h)
    for k, (r0, y0, r1, y1) in enumerate(((3.9, 2.35, 2.6, 3.6), (3.0, 3.25, 1.7, 4.5), (2.1, 4.1, 0.05, 5.7))):
        h.set(lathe([(r0 * 0.9, y0 - 0.05), (r0, y0), (r1, y1)], ["#9a7434", "#d9ae58", "#f3d58a"], 18, lambda a, i: 1 + (0.05 * math.cos(9 * a) if i < 2 else 0)), (0, 0, 0))
    low.set(lathe([(3.8, 2.3), (0.05, 5.7)], ["#d2a650", "#f3d58a"], 7), (0, 0, 0))
    box((4.4, 2.6, 3.4), (0, 1.3, 0), "#c79c58", h=low)
    rope([(-1.9, 1.7, 1.5), (-0.8, 1.05, 1.5), (0.8, 1.05, 1.5), (1.9, 1.7, 1.5)], 0.0, "#4aa3e0", 6, h, sizes=[0.05, 0.42, 0.42, 0.05])  # a hammock
    return h, low


def palm_b():
    """The jungle hill with a straw hut."""
    isl = Island("palm_b")
    sand = isl.beach(polar([24, 25, 26, 28, 29, 28, 27, 27, 29, 28, 27, 25]), 1.25)
    top = isl.plate(polar([9, 13, 16, 17, 16, 15, 17, 18, 16, 12], (-1, -7)), lambda x, z: 4.0 + 1.6 * np.exp(-((x + 7) ** 2 + (z + 11) ** 2) / 60), over=sand, base=0.5, cliff=MUD, seed=2)
    peak = isl.plate(polar([5.4, 6.4, 6, 6.6, 6, 6.2], (7, -13)), 7.6, over=top, base=3.0, cliff=MUD, seed=5)
    isl.path(sand, [(7, 24), (5, 16), (1, 11), (1, 7)], "#ffeebc", "#f0d596", 3.2, False)
    isl.path(top, [(1, 3), (1, -2), (-4, -5), (-9, -6)], wide=3.0)
    isl.path(peak, [(4, -12), (8, -13)], wide=3.0)
    isl.ground()
    h, low = isl.near, isl.low
    isl.climb(top, (1, -1), (1, 9), 3.4)
    isl.climb(peak, (7, -11.4), (-4, -8.6), 2.8)
    a, b = hut()
    isl.set(a, 8.5, -13.6, -0.75, low=b, y=7.6, clear=3.6)
    # the fireplace
    for k in range(9):
        q = TAU * k / 9
        isl.set(stone(0.36, 0.34, k), -10 + 1.1 * math.sin(q), -6 + 1.1 * math.cos(q), q, low=False)
    for k in range(3):
        q = TAU * k / 3
        y = isl.height(-10, -6)
        post((-10 + 0.6 * math.sin(q), y, -6 + 0.6 * math.cos(q)), (-10 - 0.2 * math.sin(q), y + 0.8, -6 - 0.2 * math.cos(q)), 0.11, WOOD_DARK, 5, "#e2b47c", h=h)
        isl.glow.set(lathe([(0.02, 0.05), (0.26, 0.35), (0.02, 1.05)], ["#ff7a2a", "#ffc23c", "#fff0a0"], 6, kind="glow"), (-10 + 0.14 * math.sin(q), y, -6 + 0.14 * math.cos(q)), q, 1.0 - 0.15 * k)
    for k in (-1, 1):
        post((-10 + k * 1.2 - 1.2, y + 0.25, -6 - 2.3 - 0.3 * k), (-10 + k * 1.2 + 1.2, y + 0.25, -6 - 2.3 + 0.3 * k), 0.3, "#a5693a", 7, "#e2b47c", h=h, foot=True)
    isl.free.append((-10, -6.5, 3.0))
    for px, pz, t, l, a, s in ((-15, -12, 9.5, 2.2, -1.4, 1), (-8, -19, 10.2, 1.8, -2.6, 2), (13.4, -8.6, 8.0, 1.6, 1.0, 3), (4, -18.0, 8.4, 1.6, 2.8, 4), (-16.5, -1.5, 8.6, 2.0, -1.0, 5), (9.5, -1.0, 8.8, 2.0, 1.0, 6), (-6, 1.0, 7.6, 1.6, 0.4, 7), (-20, 10, 8.4, 3.0, -0.8, 8), (20.5, 9, 8.6, 3.0, 0.8, 9)):
        isl.palm(px, pz, t, l, a, s)
    isl.pier(7, 20.8, 38.7)
    isl.stops = {"hut": (5.2, -11.2), "fire": (-8.0, -3.6), "beach": (-8, 14)}
    isl.digs = [(-15, 13), (17, 13.5), (-13, -8), (22, -4), (4.0, -15.5)]
    isl.free += [(a, b, 1.3) for a, b in isl.digs] + [(a, b, 1.2) for a, b in isl.stops.values()]
    jungle(isl, top, 11, 11, 24, 3)
    jungle(isl, peak, 3, 2, 5, 5)
    seaside(isl, sand, 4, 13)
    isl.scatter(lambda k: stone(1.2, 1.0, k), 8, sand, (0.7, 1.4), 9, 3.0, edge=1.5)
    isl.finish()


def palm_c():
    """The bay with the bow of an old ship in the sand."""
    isl = Island("palm_c")
    sand = isl.beach([(6, 24), (15, 20), (23, 12), (31, 5), (33, -6), (26, -15), (12, -21), (-4, -23), (-19, -20), (-30, -12), (-33, 0), (-29, 11), (-22, 15.5), (-16, 11), (-12, 4), (-5, 2), (0, 8), (0, 18)], 1.25, [(25, -4, 1.6, 8), (-24, -5, 2.4, 8.5), (-2, -13, 1.2, 8)], soft=2.2)
    isl.path(sand, [(7, 24), (8, 16), (9, 5), (3, -6), (-10, -8), (-21, 0)], "#ffeebc", "#f0d596", 3.4, False)
    isl.path(sand, [(9, 5), (16, 1), (21, 2)], "#ffeebc", "#f0d596", 3.2, False)
    isl.patch(sand, polar([5, 7, 8, 6, 7, 6], (26, -6)))
    isl.patch(sand, polar([5, 7, 5, 5, 7, 5], (4, -16), squash=0.8))
    isl.patch(sand, polar([6, 6, 5, 6, 7, 6], (-24, -10)))
    isl.ground()
    # the wreck: only its bow looks out, leaning to the side
    ship, plain = Heap(), Heap()
    at = B.hull(ship, 15.0, 6.0, 4.4, 0.4, 7, low=plain, seats=0, wood=("#a5764c", "#c99a68"), rim="#d9ae78", n=9)
    for t in (-0.1, 0.2, 0.5):
        for s in (-1, 1):
            rope([(s * at(t, a)[0] * 0.92, at(t, a)[1], at(t, a)[2]) for a in (0.1, 0.4, 0.7, 1.0)], 0.16, "#8a5f3c", 4, ship)
    v = [(s * at(t, 0.62)[0] * 0.93, at(t, 0.62)[1], at(t, 0.62)[2]) for t in np.linspace(-0.1, 0.8, 6) for s in (-1, 1)]
    put(ship, v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(5)], [mix("#b98a5a", "#d3a876", 0.6 * (i % 2)) for i in range(5)], up=True, flat=True)
    post((0, 4.6, 6.6), (0, 7.2, 11.4), 0.26, "#a5764c", 7, "#e2b47c", 0.17, 0, ship)
    post((0, 2.0, 1.2), (0, 9.2, 0.4), 0.30, "#a5764c", 7, "#e2b47c", 0.24, 0, ship)
    post((-2.6, 7.4, 0.55), (2.6, 7.9, 0.55), 0.15, "#a5764c", 6, h=ship, foot=True)
    put(ship, [(-2.3, 7.35, 0.62), (2.1, 7.75, 0.62), (1.5, 5.4, 1.1), (0.4, 6.0, 1.1), (-0.5, 4.9, 1.1), (-2.0, 5.6, 1.0)], [(0, 1, 2, 3), (0, 3, 4, 5)], [lin("#fff4dc")] * 2 + [lin("#e2cfae")] * 4, normals=[(0, 0.2, 1)] * 6, shade=0.1)
    post((0, 4.0, 1.2), (0, 9.2, 0.4), 0.3, "#a5764c", 4, h=plain)
    isl.set(ship, -21, 5.2, 2.3, y=0.2, low=plain, tilt=-0.20, roll=0.24, clear=5.5)
    for k in range(5):
        box((0.4, 0.12, 2.6), (-14.0 + 1.0 * k, 1.35, -1.5 + 0.7 * (k % 3)), "#b98a5a", 0.6 * k, 0.05, h=isl.near)
    for px, pz, t, l, a, s in ((27, -8, 9.8, 2.4, 1.6, 1), (23, -4, 8.2, 1.8, 0.2, 2), (29.5, -2, 7.2, 2.0, 2.0, 3), (-26, -11, 9.6, 2.2, -1.7, 4), (-21, -12, 8.0, 1.6, 0.6, 5), (1, -17.5, 9.2, 1.8, -0.8, 6), (7, -16, 7.6, 1.8, 0.9, 7)):
        isl.palm(px, pz, t, l, a, s)
    isl.pier(7, 20.5, 38.2)
    isl.stops = {"wreck": (-13.5, -5.0), "palms": (20, 1), "bay": (2, 0)}
    isl.digs = [(-28, -2), (17, 10), (-9, -16), (13, -13), (30, 1.5)]
    isl.free += [(a, b, 1.4) for a, b in isl.digs] + [(a, b, 1.2) for a, b in isl.stops.values()]
    jungle(isl, sand, 5, 3, 10, 11, box=(19, 32, -12, 0))
    jungle(isl, sand, 4, 2, 9, 21, box=(-4, 12, -20, -12))
    jungle(isl, sand, 4, 3, 9, 31, box=(-29, -18, -16, -6))
    seaside(isl, sand, 5, 15)
    isl.scatter(lambda k: stone(1.3, 1.1, k), 7, sand, (0.7, 1.4), 9, 3.0, edge=1.5)
    isl.finish()


# --- the north ---

FROST = ("#a9dcf3", "#5da9dc", "#dff5fd")


def igloo_house(r=3.4):
    """An igloo of blocks, the entrance towards +z with a warm light behind."""
    h, low, glow = Heap(), Heap(), Heap()
    n, m = 16, 6
    h.set(lathe([(r * math.cos(b), r * 0.92 * math.sin(b)) for b in np.linspace(-0.12, 1.52, 7)], ["#9cc6e6"] * 7, n), (0, 0, 0))
    low.set(lathe([(r * math.cos(b), r * 0.95 * math.sin(b)) for b in (-0.12, 0.7, 1.52)], ["#cfe4f5", "#eef7ff", SNOW], 8), (0, 0, 0))
    q = r * 1.03
    for k in range(m):
        b0, b1 = 1.45 * k / m + 0.012, 1.45 * (k + 1) / m - 0.014
        count = max(5, round(n * math.cos(b0) * 0.95))
        for i in range(count):
            a0 = TAU * (i + 0.5 * (k % 2)) / count + 0.012 / max(math.cos(b0), 0.2)
            a1 = a0 + TAU / count - 0.03 / max(math.cos(b0), 0.2)
            v = [(q * math.cos(b) * math.sin(a), q * 0.92 * math.sin(b), q * math.cos(b) * math.cos(a)) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]
            if v[0][2] > r * 0.78 and max(abs(v[0][0]), abs(v[1][0])) < 1.5 and v[0][1] < 1.5:
                continue
            put(h, v, [(0, 1, 2, 3)], [mix(SNOW, "#d3e8f8", 0.8 * ((i * 5 + k * 3) % 4) / 3)] * 4, normals=[(p[0], p[1] * 1.15, p[2]) / np.linalg.norm(p) for p in v], shade=0.35)
    h.set(lump((0.7, 0.7, 0.3), SNOW, SNOW_DARK, 1, 8, 3, 0), (0, q * 0.9, 0))
    # the porch
    def arch(g, r0, r1, z0, z1, colors, steps=8):
        for i in range(steps):
            a, b = math.pi * i / steps, math.pi * (i + 1) / steps
            e = [(rr * math.cos(t), rr * 1.12 * math.sin(t), z) for t in (a, b) for rr in (r0, r1) for z in (z0, z1)]
            c = mix(colors[0], colors[1], 0.8 * (i % 2))
            m_ = (a + b) / 2
            put(g, [e[3], e[7], e[6], e[2]], [(0, 1, 2, 3)], [c] * 4, normals=[(math.cos(m_), math.sin(m_), 0)] * 4, shade=0.35)
            put(g, [e[1], e[5], e[7], e[3]], [(0, 1, 2, 3)], [c] * 4, normals=[(0, 0, 1)] * 4, shade=0.2)
            put(g, [e[0], e[4], e[5], e[1]], [(0, 1, 2, 3)], [lin("#ffcf8a")] * 4, normals=[(-math.cos(m_), -math.sin(m_), 0)] * 4, shade=0.1)
    arch(h, 1.0, 1.42, r * 0.72, r * 1.28, (SNOW, "#cfe4f6"))
    arch(low, 1.0, 1.42, r * 0.72, r * 1.28, (SNOW, SNOW), 3)
    z = r * 0.95
    v = [(0, 0.5, z)] + [(1.0 * math.cos(math.pi * i / 8), 1.12 * math.sin(math.pi * i / 8), z) for i in range(9)] + [(-1, -0.1, z), (1, -0.1, z)]
    put(glow, v, [(0, i, i + 1) for i in range(1, 11)] + [(0, 11, 1)], [lin("#fff0a8")] + [lin("#ffae45")] * 11, normals=[(0, 0, 1)] * 12, kind="glow")
    return h, low, glow


def cave(wide=6.0, high=6.6, deep=11.0, tall=18.0, seed=1, cap=SNOW):
    """A mountain of ice with a cave towards +z; one can walk in along z from +4 to -deep + 4."""
    h, low, glow = Heap(), Heap(), Heap()
    w = wide / 2
    blocks = ((-w - 3.9, -1.2, 4.4, 5.2, 11.5, 7), (w + 3.7, -1.4, 4.2, 5.0, 9.6, 7), (-w - 4.4, -8.6, 5.0, 5.0, 15.0, 7), (w + 4.2, -9.0, 5.0, 5.0, 14.0, 7), (0.3, -13.2, 6.6, 4.6, tall, 8), (-w - 5.4, 3.4, 2.6, 2.4, 4.8, 6), (w + 5.6, 3.0, 2.4, 2.4, 4.2, 6),
              (w + 7.6, -4.2, 3.0, 3.2, 6.0, 6), (-w - 8.0, -3.6, 3.0, 3.4, 6.6, 6))
    for k, (x, z, rx, rz, t, n) in enumerate(blocks):
        for g, q in ((h, False), (low, True)):
            g.set(chunk(rx, rz, t, seed * 10 + k, n, cap=cap, thick=0.95 if t > 6 else 0.7, low=q, taper=0.74), (x, 0, z))
    # the roof: a front of facets from the edge of the cave up to a snowy ridge
    n = 9
    rnd = random.Random(seed)
    rows = []
    for (gx, gy, z, j) in ((0, 0, 3.4, 0.0), (0.7, 0.9, 4.2, 0.12), (2.3, 2.7, 3.2, 0.4), (3.6, 4.6, 0.4, 0.5), (2.4, 5.6, -4.5, 0.4), (1.0, 6.6, -9.5, 0.2)):
        row = []
        for i in range(n + 1):
            a = math.pi * i / n
            row.append((-(w + gx) * math.cos(a) + rnd.uniform(-j, j), (high + gy) * math.sin(a) ** 0.85 - 0.3 + rnd.uniform(-j, j), z + rnd.uniform(-j, j)))
        rows.append(row)
    v = [p for row in rows for p in row]
    f, c = [], []
    for k in range(len(rows) - 1):
        for i in range(n):
            a, b, q, s = k * (n + 1) + i, k * (n + 1) + i + 1, (k + 1) * (n + 1) + i + 1, (k + 1) * (n + 1) + i
            for t in ((a, b, q), (a, q, s)):
                nn = np.cross(A(v[t[1]]) - v[t[0]], A(v[t[2]]) - v[t[0]])
                up = abs(nn[1]) / max(np.linalg.norm(nn), 1e-9)
                f.append(t)
                c.append(lin(SNOW) if up > 0.62 and k > 1 else mix(mix(ICE, ICE_DARK, 0.6 * rnd.random()), ICE_LIGHT, 0.7 * rnd.random()))
    for g in (h, low):
        put(g, v, f, A(c), flat=True, shade=0.35, normals=None)
    # inside
    v, c = [], []
    zs = (3.4, 1.4, -1.0, -3.6, -deep + 4.6)
    for k, z in enumerate(zs):
        r = 1 - 0.05 * k - (0.10 if k == 4 else 0)
        for i in range(n + 1):
            a = math.pi * i / n
            j = 0.28 * math.sin(i * 2.6 + k * 1.9) if k else 0
            v.append((-(w * r + j) * math.cos(a), (high * r + j) * math.sin(a) ** 0.85 - 0.3, z))
            c.append(mix("#5cb2e2", "#174f9c", 0.26 * k + 0.12 * math.sin(i * 2.6 + k)))
    v.append((0, 1.5, zs[-1] - 0.8))
    c.append(lin("#174c98"))
    f = [(k * (n + 1) + i, k * (n + 1) + i + 1, (k + 1) * (n + 1) + i + 1, (k + 1) * (n + 1) + i) for k in range(4) for i in range(n)] + [(4 * (n + 1) + i, 4 * (n + 1) + i + 1, 5 * (n + 1)) for i in range(n)] + [(5 * (n + 1) - 1, 4 * (n + 1), 5 * (n + 1))]
    mid = A((0, 2, 0))
    v = A(v)
    f = [t if np.cross(v[t[1]] - v[t[0]], v[t[2]] - v[t[0]]) @ (mid + (0, 0, v[t[0]][2]) - v[t[0]]) > 0 else t[::-1] for t in f]
    put(h, v, f, A(c), flat=False, shade=0.15)
    put(low, [(-w, 0, 3.3), (w, 0, 3.3), (w * 0.8, high * 0.75, 3.3), (0, high, 3.3), (-w * 0.8, high * 0.75, 3.3)], [(0, 1, 2, 3, 4)], [lin("#2f72bd")] * 5, normals=[(0, 0, 1)] * 5, shade=0)
    for i in range(1, 12):  # icicles
        a = math.pi * (0.10 + 0.80 * i / 12)
        x, y = -w * 0.97 * math.cos(a), high * math.sin(a) ** 0.85 - 0.25
        long = (0.8 + 0.9 * abs(math.sin(i * 2.1))) * (1.25 if 3 < i < 9 else 0.8)
        h.set(lathe([(0.02, -long), (0.17, -long * 0.35), (0.26, 0.25)], ["#f4fdff", ICE_LIGHT, ICE], 5), (x, y, 3.9))
    for x, z, s in ((-w * 0.7, -3.6, 1.5), (w * 0.72, -2.2, 1.2), (w * 0.4, -5.2, 1.7)):
        glow.set(crystals(4, s, "#4fd0f2", "#e2fdff", int(s * 10)), (x, 0, z))
    return h, low, glow


def igloo():
    isl = Island("igloo")
    ice = isl.plate(polar([25, 27, 26, 30, 28, 31, 29, 30, 28, 31, 27, 28, 25, 27]), lambda x, z: 1.75 + 0.9 * smooth(12, -14, z) + 0.12 * np.sin(x * 0.35) * np.sin(z * 0.3), ("#f4faff", "#d9eafa", "#ffffff"), FROST)
    isl.path(ice, [(8, 26), (6, 17), (0, 11), (0, 4), (4, -3), (3, -9), (3, -13)], "#c4e6f8", "#a3d2ee", 3.6, False)
    isl.path(ice, [(0, 8), (-5, 8.5), (-9, 7)], "#cfeaf9", "#b4dbf2", 2.6, False)
    isl.path(ice, [(2, 8), (7, 8), (11, 9)], "#cfeaf9", "#b4dbf2", 2.6, False)
    isl.path(ice, [(3, -5), (-4, -6), (-8, -5.5)], "#cfeaf9", "#b4dbf2", 2.6, False)
    isl.ground()
    a, b, g = cave()
    y = isl.height(3, -15) - 0.1
    isl.set(a, 3, -15.5, -0.08, low=b, y=y)
    isl.glow.set(g, (3, y, -15.5), -0.08)
    isl.free += [(3, -15, 13), (3, -8, 3)]
    a, b, g = igloo_house()
    for x, z, turn, s in ((-13.5, -6.5, 0.9, 1.0), (-14.5, 7.5, 0.95, 1.1), (15.5, 9.5, -0.95, 1.1)):
        y = isl.height(x, z) - 0.08
        isl.set(a, x, z, turn, s, low=b, y=y, clear=4.4 * s)
        isl.glow.set(g, (x, y, z), turn, s)
    for k, (x, z, t) in enumerate(((-22.5, 2, 6.6), (-20.5, -4, 7.6), (-24, -5, 5.4), (-17.5, -13, 6.8), (22.5, 2, 7.2), (21, -3.5, 6.0), (25.0, -1.5, 5.4), (24.5, 6, 5.6), (-9, 17.5, 5.2), (-22.5, 13, 5.8))):
        isl.set(pine(t, k), x, z, k, low=pine(t, k, low=True), clear=1.6)
    chest = Heap()
    box((1.5, 0.75, 1.0), (0, 0.37, 0), WOOD, h=chest, bevel=0.05)
    box((1.56, 0.14, 1.06), (0, 0.72, 0), "#f6b92c", h=chest)
    isl.set(chest, -8.6, 11.6, 0.6, low=False, clear=1.2)
    isl.pier(8, 24.0, 38.0, 1.45, snow=True)
    isl.stops = {"cave": (3, -15), "igloo": (-9.4, -3.7), "igloo_2": (10.8, 12.5), "pond": (0, 6)}
    isl.digs = [(-4, 18), (18, 1), (-19, 13.5), (9, 1), (-6, -1)]
    isl.free += [(a, b, 1.3) for a, b in isl.digs] + [(a, b, 1.2) for a, b in isl.stops.values()]
    isl.scatter(lambda k: chunk(0.9, 0.8, 0.8, k, 6, thick=0.22, deep=0.4), 9, ice, (0.7, 1.4), 3, 2.2, low=False, edge=1.4)
    isl.scatter(lambda k: lump((1.4, 1.2, 0.42), SNOW, SNOW_DARK, k, 9, 3, 0.10, kind=SKIN), 9, ice, (0.8, 1.6), 4, 2.4, low=False, edge=1.6)
    spread(isl, ice, lambda k: chunk(2.3, 1.9, 0.55, k, 7, thick=0.30, deep=1.2, taper=0.96, slant=0.02, drip=0.3), 11, 4.0, 6, 0.0, clear=lambda x, z: z > 15 and x > -8, size=(0.6, 1.25), low=0.3)
    isl.finish()


# --- the stone fish ---

def stone_fish():
    """The temple: a fish with an open mouth towards +z; steps lead to the floor in it (y = 0.9). One can walk in as far as z = -5."""
    h, low = Heap(), Heap()
    base, dark, light = "#b9ae8c", "#7f7a62", "#dcd3b0"
    rows = [(0.0, 3.2, 3.2, 3.5), (0.05, 3.8, 3.9, 3.8), (0.14, 4.5, 4.7, 4.3), (0.26, 5.0, 5.4, 4.9), (0.38, 5.1, 5.7, 5.3), (0.50, 4.8, 5.4, 5.7), (0.62, 4.1, 4.7, 6.1), (0.73, 3.2, 3.8, 6.6), (0.83, 2.3, 2.8, 7.2), (0.92, 1.5, 2.1, 7.9), (1.0, 1.1, 1.9, 8.5)]
    long = 17.0
    ts = np.linspace(0, 1, 20)
    table = A(rows)

    def ring(t, a, grow=0.0):
        rx, ry, cy = (np.interp(t, table[:, 0], table[:, k]) for k in (1, 2, 3))
        k = grow
        return A(((rx + k) * math.cos(a), cy + (ry + k) * math.sin(a), 1.2 - long * t))
    for g, n, tt in ((h, 24, ts), (low, 8, ts[[0, 2, 5, 9, 14, 19]])):
        v, f, c = [], [], []
        for k, t in enumerate(tt):
            for i in range(n):
                a = TAU * i / n
                up = g is h and t > 0.33
                hit = up and (i + k) % 2 == 0
                v.append(ring(t, a, 0.22 if hit else 0.0))
                moss = 0.5 * smooth(0.55, 1.0, math.sin(a)) * (0.5 + 0.5 * math.sin(i * 2.3 + k * 1.7))
                c.append(mix(mix(base, light if hit else dark, 0.75 if hit else 0.45 if up else 0.15 * (1 + math.sin(i * 1.7 + k))), "#7fae52", float(moss)))
        for k in range(len(tt) - 1):
            for i in range(n):
                j = (i + 1) % n
                a, b, q, s = k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i
                f += [(a, b, s), (b, q, s)] if (i + k) % 2 else [(a, b, q), (a, q, s)]
        f.append(tuple((len(tt) - 1) * n + i for i in range(n)))
        v = A(v)
        m = v.mean(0)
        f = [t if np.cross(v[t[1]] - v[t[0]], v[t[2]] - v[t[0]]) @ (v[list(t)].mean(0) - (0, v[list(t)].mean(0)[1] * 0 + 5.0, v[list(t)].mean(0)[2])) >= 0 else t[::-1] for t in f]
        put(g, v, f, A(c), flat=False, shade=0.6)
    # the lips, the edge of the gills
    lip = [ring(0.0, TAU * i / 24) for i in range(24)]
    rope(lip, 0.62, light, 8, h, True)
    rope(lip[::3], 0.6, light, 4, low, True)
    rope([ring(0.34 + 0.05 * math.cos(a), a, 0.06) for a in np.linspace(-1.2, 1.2, 9)], 0.34, light, 6, h)
    rope([ring(0.34 + 0.05 * math.cos(a), math.pi - a, 0.06) for a in np.linspace(-1.2, 1.2, 9)], 0.34, light, 6, h)
    # inside
    n = 14
    v, c = [], []
    for k, (z, r) in enumerate(((1.2, 1.0), (-0.8, 1.02), (-3.2, 0.95), (-5.6, 0.80), (-7.0, 0.35))):
        for i in range(n):
            a = TAU * i / n
            v.append((3.1 * r * math.cos(a), 3.6 + 3.1 * r * math.sin(a), z))
            c.append(mix("#8f8466", "#3b3a3c", 0.10 + 0.27 * k))
    f = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(4) for i in range(n)] + [tuple(4 * n + i for i in range(n))]
    v = A(v)
    f = [t if np.cross(v[t[1]] - v[t[0]], v[t[2]] - v[t[0]]) @ (A((0, 3.6, v[list(t)].mean(0)[2] + 0.5)) - v[list(t)].mean(0)) >= 0 else t[::-1] for t in f]
    put(h, v, f, A(c), shade=0.1)
    put(low, [(3.0 * math.cos(TAU * i / 8), 3.5 + 3.0 * math.sin(TAU * i / 8), 1.5) for i in range(8)], [tuple(range(8))], [lin("#4a4744")] * 8, normals=[(0, 0, 1)] * 8, shade=0)
    box((4.2, 0.9, 7.6), (0, 0.45, -2.6), "#a79c7e", h=h, top="#c3b893")
    box((5.6, 0.86, 2.6), (0, 0.43, 2.2), "#b0a586", h=h, top="#d0c6a2")
    box((5.6, 0.86, 2.6), (0, 0.43, 2.2), "#b0a586", h=low)
    stairs(h, low, (0, 0.0, 5.6), (0, 0.88, 3.4), 4.0, "#d0c6a2", "#9a9074", 0.25)
    for s in (-1, 1):  # paws of stone beside the steps
        h.set(chunk(0.9, 1.0, 1.5, 5 + s, 6, (base, dark, light), "#8fbf55", "#5f9440", 0.3), (s * 3.1, 0, 4.2))
        # eyes
        q = Heap()
        q.set(lathe([(1.62, -0.4), (1.55, 0.34), (1.22, 0.50), (1.16, 0.34), (0.90, 0.36), (0.86, 0.60), (0.46, 0.68), (0.42, 0.52), (0.0, 0.60)], [dark, light, light, dark, dark, light, light, dark, "#5f5b4a"], 16), (0, 0, 0))
        a = 0.62 if s > 0 else math.pi - 0.62
        p = ring(0.17, a)
        d = A((math.cos(a), math.sin(a) * 0.75, 0.42))
        place(h, q, p, aim(d))
        place(low, lathe([(1.4, 0.0), (1.2, 0.4), (0.5, 0.45), (0, 0.4)], [light, light, dark, dark], 6), p, aim(d))
        # the fins at the sides
        fin(h, [ring(0.44, -0.35 if s > 0 else math.pi + 0.35)], (s * 0.75, -0.42, -0.75), (0, 0.9, -0.55), 4.2, 3.2, light, dark)
    fin(h, [ring(t, math.pi / 2, -0.2) for t in np.linspace(0.22, 0.72, 8)], (0, 1, -0.45), None, 3.0, 0, light, dark, low)
    tail = ring(1.0, 0) * (0, 1, 1)
    for s in (-1, 1):
        fin(h, [tail + (0, 0.5 * s + 0.3 * k * s, -0.2 * k) for k in np.linspace(-1, 1, 6)], (0, 0.85 * s, -0.85), None, 4.2, 0, light, dark, low)
    return h, low


def fin(h, roots, way_, side, long, wide, light, dark, low=None):
    """A folded fan of stone: from a row of roots or, with side, from one point."""
    d = A(way_, float) / np.linalg.norm(way_)
    if side is not None:
        n = 8
        tips = [A(roots[0]) + d * long * (1 - 0.35 * abs(k)) + A(side) * wide * k * 0.7 for k in np.linspace(-1, 1, n)]
        roots = [A(roots[0]) + A(side) * 0.8 * k for k in np.linspace(-1, 1, n)]
        across = np.cross(d, A(side))
    else:
        n = len(roots)
        roots = [A(r) for r in roots]
        tips = [r + d * long * (0.55 + 0.45 * math.sin(math.pi * (0.25 + 0.65 * k / (n - 1)))) for k, r in enumerate(roots)]
        across = A((1.0, 0, 0))
    across = across / np.linalg.norm(across)
    for g in (h, low):
        if g is None:
            continue
        for s in (-1, 1):
            v, c = [], []
            for k in range(n):
                o = across * s * (0.34 if k % 2 else 0.10)
                v += [roots[k] + o * 2.0, tips[k] * (1 if k % 2 else 0.98) + roots[k] * (0 if k % 2 else 0.02) + o]
                c += [mix(light, dark, 0.65 if k % 2 == 0 else 0.15), mix(light, dark, 0.45 if k % 2 == 0 else 0.0)]
            put(g, v, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(n - 1)], A(c), normals=[across * s + (0, 0.35, 0)] * len(v), shade=0.3)


def temple():
    isl = Island("temple")
    first = isl.plate(polar([8, 9.5, 9, 9.5, 9, 9.5, 8.5, 9, 9], (6, 18.5)), 1.6, cliff=ROCK, seed=3)
    main = isl.plate([(5, 10.5), (13, 11), (23, 13), (31, 4), (31, -11), (21, -25), (4, -30), (-9, -27), (-12, -17), (-5, -10), (3, -5), (5, 3)], 4.6, cliff=MUD, seed=2)
    left = isl.plate([(-12, 16), (-4.5, 9), (-3, 0), (-11, -7), (-22, -10), (-32, -4), (-32, 8), (-22, 17)], lambda x, z: 3.6 + 1.2 * np.exp(-((x + 24) ** 2 + (z + 1) ** 2) / 60), cliff=MUD, seed=6)
    isl.path(first, [(8, 27), (8, 20), (9, 14)], wide=3.2)
    isl.path(first, [(8, 20), (2, 19), (-3, 17.5)], wide=3.0)
    isl.path(main, [(9.5, 11.5), (13, 5), (14, -1), (10, -6), (9.5, -9)], wide=3.4)
    isl.path(main, [(10, -6), (2, -13), (-5, -17), (-9, -18)], wide=3.0)
    isl.path(left, [(-7, 14), (-14, 7), (-16, 0), (-14, -8)], "#e9cf98", "#cba972", 3.0, False)
    isl.ground()
    h, low = isl.near, isl.low
    isl.climb(main, (10, 8), (9, 18), 3.4)
    isl.bridge(first, left, (1, 18.6), (-9.5, 11.0), down=0.2)
    isl.bridge(left, main, (-14, -5), (-7.5, -19.5), down=0.4)
    a, b = stone_fish()
    isl.set(a, 9.5, -14.5, -0.28, low=b, y=4.55)
    isl.free += [(9.5, -10, 5), (11, -17, 7), (14, -26, 5)]
    for px, pz, t, l, q, s in ((-27, 4, 9.2, 2.0, -1.5, 1), (-24, 13, 7.8, 2.0, -0.6, 2), (24.5, 8, 9.0, 2.2, 1.0, 3), (27.5, -5, 8.6, 1.9, 1.6, 4), (-4, -24.5, 8.4, 1.8, -2.4, 6), (12.8, 21.5, 6.2, 1.4, 1.2, 7)):
        isl.palm(px, pz, t, l, q, s)
    for x, z, t, r, s in ((-22.5, -4.5, 9.4, 3.4, 1), (28, -10, 7.6, 2.8, 4)):
        isl.set(tree(t, r, s), x, z, s * 1.3, low=tree_low(t, r), clear=1.6)
    isl.pier(8, 25.0, 39.0, 1.45)
    isl.stops = {"fish": (9.5, -13.8), "bridge": (-8.5, 9.4), "lookout": (-20, 3), "steps": (9.5, 6.8)}
    isl.digs = [(-19, 11), (20, 3), (0.5, -19), (24, -9), (1.2, 23)]
    isl.free += [(a, b, 1.4) for a, b in isl.digs] + [(a, b, 1.2) for a, b in isl.stops.values()]
    jungle(isl, main, 7, 6, 12, 3)
    jungle(isl, left, 4, 4, 7, 5)
    jungle(isl, first, 3, 1, 6, 7)
    for k, (x, z, t) in enumerate(((3.6, 5.5, 1.6), (17, 4.5, 1.3), (17.5, -6.5, 2.0), (4.0, -9.5, 1.7))):  # old pillars
        y = isl.height(x, z)
        for g, n in ((h, 8), (low, 5)):
            g.set(lathe([(0.75, -0.1), (0.75, 0.3), (0.55, 0.32), (0.5, t), (0.68, t + 0.02), (0.68, t + 0.32), (0, t + 0.36)], ["#a89d80", "#c9be9b", "#c9be9b", "#b3a886", "#d8ceaa", "#d8ceaa", "#8fbf55"], n), (x, y, z))
    for p, n in ((main, 5), (left, 4), (first, 3)):
        spread(isl, p, lambda k: chunk(1.6, 1.4, 1.8, k, 6, ROCK, "#8fc24c", "#5c9a3c", 0.3, deep=2), n, 1.5, 4, 0.0, low=0, clear=lambda x, z: z > 20 and x > -4)
    isl.finish()


# --- the west: fire ---

BASALT = ("#8f6152", "#5b3c3c", "#b98468")


def cone(foot, top, r0, r1, seed=1.0, around=30, colors=("#9a6a56", "#5a3c3c", "#c08c6e"), simple=False):
    """A volcano: soft flanks with gullies. Returns the heap and on(angle, y) -> a point of its skin."""
    levels = (0.0, 0.10, 0.24, 0.40, 0.56, 0.72, 0.86, 0.95, 1.0) if not simple else (0.0, 0.3, 0.65, 1.0)

    def rad(t, a):
        r = r1 + (r0 - r1) * (1 - t) ** 1.55
        g = 0.13 * math.sin(5 * a + seed) + 0.07 * math.sin(11 * a + 2 * seed + 2 * t) + 0.04 * math.sin(3 * a + 1)
        return r * (1 + g * (1 - 0.55 * t))
    v, c, f = [], [], []
    for t in levels:
        for i in range(around):
            a = TAU * i / around
            r = rad(t, a)
            y = foot + (top - foot) * t + (0.5 * math.sin(4 * a + seed) + 0.3 * math.sin(7 * a) if t == 1 else 0)
            v.append((r * math.sin(a), y, r * math.cos(a)))
            g = math.sin(5 * a + seed) + 0.5 * math.sin(11 * a + 2 * seed + 2 * t)
            c.append(mix(mix(mix(colors[0], colors[1], 0.5 - 0.5 * g), colors[2], max(0, 0.55 * g)), "#e8763c", 0.75 * max(0, t - 0.72) / 0.28))
    m = len(levels)
    for t, k in ((1.0, 0.80), (0.93, 0.70)):  # the rim and the inside
        for i in range(around):
            a = TAU * i / around
            v.append((rad(1, a) * k * math.sin(a), foot + (top - foot) * t + (0.5 * math.sin(4 * a + seed) + 0.3 * math.sin(7 * a) if t == 1 else 0) + 0.1, rad(1, a) * k * math.cos(a)))
            c.append(lin("#d08a5e" if t == 1 else "#7a3a34"))
    f = [(k * around + i, k * around + (i + 1) % around, (k + 1) * around + (i + 1) % around, (k + 1) * around + i) for k in range(m + 1) for i in range(around)]
    return put(Heap(), v, f, A(c), shade=0.5), lambda a, t, out=0.0: ((rad(t, a) + out) * math.sin(a), foot + (top - foot) * t, (rad(t, a) + out) * math.cos(a))


def pool(r=4.0, seed=1):
    """A hot spring: a ring of stones round turquoise water (its top at y = 0.45)."""
    h, low = Heap(), Heap()
    n = 17
    for i in range(n):
        a = TAU * i / n
        s = 0.95 + 0.25 * math.sin(i * 2.7 + seed)
        h.set(stone(s, 0.95 * s + 0.15, i + seed, "#a08c80", "#6b5a58", 6, 3), (r * math.sin(a), 0, r * math.cos(a)), a * 3)
    around = 20
    v, c = [(0, 0.45, 0)], [lin("#5fd0d8")]
    for q, col in ((0.55, "#7fe0de"), (0.84, "#a5efe6"), (0.96, "#e6fffa")):
        for i in range(around):
            a = TAU * i / around
            v.append((q * r * math.sin(a), 0.45, q * r * math.cos(a)))
            c.append(lin(col))
    f = [(0, 1 + i, 1 + (i + 1) % around) for i in range(around)] + [(1 + k * around + i, 1 + (k + 1) * around + i, 1 + (k + 1) * around + (i + 1) % around, 1 + k * around + (i + 1) % around) for k in range(2) for i in range(around)]
    put(h, v, f, A(c), shade=0, up=True)
    low.set(lathe([(r + 0.9, -0.1), (r + 0.4, 0.9), (r - 0.5, 0.6), (r - 0.6, 0.45), (0, 0.45)], ["#6b5a58", "#a08c80", "#8a766c", "#8fe6e0", "#5fd0d8"], 8), (0, 0, 0))
    return h, low


def volcano():
    isl = Island("volcano")
    sand = isl.beach([(-20, 16), (-16, 24), (-6, 27.5), (4, 27), (10, 21), (6, 12), (-6, 8), (-18, 9)], 1.25, colors=("#f0cf98", "#d8ae76", "#ffe6b8"))
    first = isl.plate(polar([8.2, 9, 9.5, 9, 9, 10, 10.5, 9], (9, 17.5)), 1.75, over=None, cliff=BASALT, seed=3)
    main = isl.plate([(4, 11.5), (13, 11), (23, 13), (32, 6), (34, -8), (28, -22), (12, -31), (-8, -32), (-25, -26), (-34, -11), (-32, 5), (-23, 13), (-12, 12)], 4.4, over=None, cliff=BASALT, seed=2)
    upper = isl.plate(polar([14, 16, 17, 17.5, 17, 17, 17.5, 16.5, 15], (1, -14)), 7.4, over=main, base=3.6, cliff=BASALT, seed=5)
    isl.path(first, [(10, 26), (10, 19), (9, 13)], wide=3.2)
    isl.path(first, [(10, 19), (4, 19), (-1, 18)], wide=2.8)
    isl.path(main, [(8.5, 11.5), (6, 6), (4, 3)], wide=3.4)
    isl.path(main, [(6, 6), (-5, 7), (-13, 4)], wide=3.0)
    isl.path(main, [(6, 6), (14, 5), (18, 3)], wide=3.0)
    isl.path(upper, [(-1.5, -1), (-3, -2.6), (-9, -3.2)], wide=3.0)
    isl.ground()
    h, low = isl.near, isl.low
    isl.climb(main, (8.4, 9), (9.4, 18), 3.4, "#cbb7a4", "#8f7a6e")
    isl.climb(first, (3, 18.8), (-6, 18.4), 3.0, "#cbb7a4", "#8f7a6e")
    isl.climb(upper, (0, -2.4), (5, 6), 3.2, "#cbb7a4", "#8f7a6e")
    at = (1.5, -16.5)
    body, on = cone(7.0, 26.0, 13.0, 3.7)
    plain, _ = cone(7.0, 26.0, 13.0, 3.7, around=12, simple=True)
    isl.set(body, *at, y=0, low=plain, clear=12)
    lava = Heap()
    disc((0, 24.7, 0), 2.9, "#ff8a1e", "#ffe45c", 14, h=lava, kind="glow")
    for a0, long, wide, s in ((0.30, 0.86, 1.5, 1), (-0.72, 0.62, 1.25, 2), (1.35, 0.55, 1.2, 3), (2.6, 0.7, 1.3, 4), (4.0, 0.6, 1.2, 5)):
        rows, col, f = [], [], []
        m = 12
        for k in range(m + 1):
            t = 1.03 - long * k / m
            a = a0 + 0.13 * math.sin(k * 0.8 + s)
            w = wide * (1.15 - 0.5 * k / m + 0.18 * math.sin(k * 1.9 + s)) * (0.6 if k == m else 1)
            for q in (-1, -0.42, 0.42, 1):
                r = on(a, min(t, 1))[2] ** 2 + on(a, min(t, 1))[0] ** 2
                p = on(a + q * w / math.sqrt(r), min(t, 1.0), 0.16 if abs(q) < 1 else -0.05)
                rows.append((p[0] * (1 if t <= 1 else 0.86), p[1] + (0.3 if t > 1 else 0.1), p[2] * (1 if t <= 1 else 0.86)))
                col.append(lin("#ffd23c") if abs(q) < 1 else lin("#ff5a1e"))
        for k in range(m):
            for i in range(3):
                b = k * 4 + i
                f.append((b, b + 1, b + 5, b + 4))
        put(lava, rows, f, A(col), kind="glow", up=True)
    isl.moving.append(("Lava", lava, (at[0], 0, at[1])))
    small, _ = cone(3.0, 13.0, 8.0, 2.0, 2.0, 16, simple=True)
    isl.set(small, -21, -19, y=0, low=cone(3.0, 13.0, 8.0, 2.0, 2.0, 8, simple=True)[0], clear=8)
    isl.set(cone(3.0, 11.0, 7.0, 1.6, 4.0, 16, simple=True)[0], 24, -17, y=0, low=cone(3.0, 11.0, 7.0, 1.6, 4.0, 8, simple=True)[0], clear=7)
    for x, z, r, s in ((-19, 3.5, 4.2, 1), (22.5, 4.0, 4.4, 2)):
        a, b = pool(r, s)
        isl.set(a, x, z, low=b, clear=r + 1.4)
    for px, pz, t, l, q, s in ((-28, 2, 8.6, 2.0, -1.3, 1), (-26, -6, 9.4, 1.8, -1.9, 2), (30, 0, 8.8, 2.0, 1.6, 3), (28.5, -7, 7.6, 1.8, 1.9, 4), (-13, 9.5, 6.8, 1.6, -0.6, 5), (15.5, 9.5, 6.6, 1.5, 0.6, 6), (-29, -12, 7.6, 1.8, -2.0, 7)):
        isl.palm(px, pz, t, l, q, s)
    isl.pier(10, 24.6, 40.8, 1.5)
    isl.stops = {"spring": (-13.2, 3.4), "spring_2": (16.2, 3.6), "crater": (-6.5, -2.2), "beach": (-6, 19)}
    isl.digs = [(-11, 20), (28, -11), (-8, 10), (-31, -8), (8.5, -1.5)]
    isl.free += [(a, b, 1.4) for a, b in isl.digs] + [(a, b, 1.2) for a, b in isl.stops.values()]
    jungle(isl, main, 8, 8, 18, 3)
    jungle(isl, upper, 2, 5, 12, 5)
    jungle(isl, first, 2, 1, 8, 7)
    isl.scatter(lambda k: stone(1.0, 0.9, k, BASALT[0], BASALT[1]), 10, main, (0.7, 1.4), 12, 2.4)
    seaside(isl, sand, 2, 7)
    spread(isl, main, lambda k: chunk(1.7, 1.5, 2.2, k, 6, BASALT, None, deep=2, taper=0.6), 9, 1.6, 4, 0.0, clear=lambda x, z: z > 10)
    spread(isl, sand, lambda k: stone(1.2, 1.5, k, BASALT[0], BASALT[1]), 3, 1.2, 5, -0.6, clear=lambda x, z: z < 16 or x > -8)
    isl.finish()


# --- mushrooms and night ---

DUSK = ("#7a5a8c", "#4a3a68", "#a783b0")


def mushroom_one(tall, r, color, light, seed=1, dots=9, stem="#f6e3d6", bend=0.0, simple=False):
    """A giant mushroom: spots on its hat, the lamellae under it shine."""
    h, low, glow = Heap(), Heap(), Heap()
    hat = tall * 0.36 if tall < 8 else r * 0.78
    y0 = tall - hat
    x = bend

    def stem_(g, n):
        pts = [(x * t * t, y0 * t - 0.3 * (t == 0), 0) for t in np.linspace(0, 1.04, 6 if n > 5 else 3)]
        sizes = [r * k for k in ((0.34, 0.25, 0.21, 0.20, 0.21, 0.27) if n > 5 else (0.32, 0.21, 0.25))]
        rope(pts, 0, lambda t: mix(stem, "#c9a3b8", 0.6 * (1 - t) ** 2), n, g, sizes=sizes)
    stem_(h, 10 if r > 4 else 7)
    stem_(low, 4)
    n = 18 if r > 4 else 14
    prof = [(0.96, -0.02), (1.03, 0.06), (1.0, 0.20), (0.86, 0.50), (0.60, 0.78), (0.30, 0.95), (0.0, 1.0)]

    def tint(a, k):
        return mix(color, light, 0.20 * k if k < 5 else 0.95)
    h.set(lathe([(r * q, y0 + hat * y) for q, y in prof], tint, n, lambda a, k: 1 + 0.025 * math.sin(4 * a + seed)), (x, 0, 0))
    low.set(lathe([(r, y0), (r * 0.75, y0 + hat * 0.62), (0, tall)], [color, mix(color, light, 0.5), light], 8), (x, 0, 0))
    # under the hat
    m = 24
    v, c, f = [(0, 0.10 * hat + y0, 0)], [lin("#fff6d8")], []
    for q, y in ((0.30, 0.06), (0.97, -0.02)):
        for i in range(m):
            a = TAU * i / m
            v.append((r * q * math.sin(a), y0 + hat * y, r * q * math.cos(a)))
            c.append(mix(light, "#fff3c0", 0.85 if i % 2 else 0.35))
    f = [(0, 1 + i, 1 + (i + 1) % m) for i in range(m)] + [(1 + i, 1 + m + i, 1 + m + (i + 1) % m, 1 + (i + 1) % m) for i in range(m)]
    glow.set(put(Heap(), v, f, A(c), kind="glow"), (x, 0, 0))
    # the ring round the stem
    h.set(lathe([(r * 0.40, y0 * 0.80), (r * 0.34, y0 * 0.88), (r * 0.20, y0 * 0.93)], ["#e8c8d8", "#fff3ea", "#fff3ea"], 12, lambda a, k: 1 + (0.10 * math.cos(6 * a) if k == 0 else 0)), (x * 0.75, 0, 0))
    rnd = random.Random(seed)
    for k in range(dots):  # spots follow the round hat
        a = TAU * (k * 0.382 + 0.05)
        t = 0.30 + 0.55 * ((k * 0.62) % 1)
        s = r * rnd.uniform(0.10, 0.17)
        q, y = (np.interp(t, np.linspace(0, 1, 7), A(prof)[:, i]) for i in (0, 1))
        q2, y2 = (np.interp(t + 0.05, np.linspace(0, 1, 7), A(prof)[:, i]) for i in (0, 1))
        dq, dy = (q2 - q) * r, (y2 - y) * hat
        d = A((math.sin(a) * dy, -dq, math.cos(a) * dy))
        spot = lathe([(s, -0.05), (0, 0.20 * s + 0.06)], ["#ffeaf4", "#ffffff"], 8 if r > 4 else 6)
        place(h, spot, (x + r * q * math.sin(a), y0 + hat * y, r * q * math.cos(a)), aim(d))
    return h, low, glow


VIOLET, TEAL, PINK, BLUE = ("#a84ed8", "#e0a0f8"), ("#22a8b8", "#8ff0e8"), ("#e85a8a", "#ffb0c4"), ("#5a5fd8", "#a8b4ff")


def mushroom():
    isl = Island("mushroom")
    colors = ("#3f8f8c", "#2f6a86", "#6cc4a4")
    first = isl.plate(polar([8.5, 9.5, 9, 9, 9, 10, 10, 9], (7, 17.5)), 1.7, colors, DUSK, seed=3)
    main = isl.plate([(2, 13), (12, 12), (24, 13), (32, 5), (33, -8), (26, -20), (11, -28), (-7, -29), (-23, -23), (-32, -10), (-32, 5), (-24, 16), (-11, 18)], 3.6, colors, DUSK, seed=2)
    upper = isl.plate(polar([10.5, 12, 13, 13.5, 13, 12.5, 13, 12.5, 11], (3, -12)), 6.6, colors, DUSK, 2.8, over=main, seed=5)
    way_ = ("#a99bc4", "#7f74a4")
    pebbles = ("#c9bce0", "#9a8dbc")
    isl.path(first, [(8, 26), (8, 19), (7.5, 13)], *way_, 3.2, stone=pebbles)
    isl.path(main, [(7, 12), (4, 7), (2, 2)], *way_, 3.4, stone=pebbles)
    isl.path(main, [(4, 7), (-6, 7), (-15, 3), (-21, -3)], *way_, 3.0, stone=pebbles)
    isl.path(main, [(4, 7), (13, 6), (20, 1), (24, -5)], *way_, 3.0, stone=pebbles)
    isl.path(upper, [(1.5, -1), (1.5, -5), (0, -8)], *way_, 3.0, stone=pebbles)
    isl.ground()
    h, low, glow = isl.near, isl.low, isl.glow
    isl.climb(main, (7, 9), (7.8, 18), 3.4, "#b8abd0", "#6f6292")
    isl.climb(upper, (1.4, -3), (2.4, 6), 3.2, "#b8abd0", "#6f6292")
    for k, (x, z, t, r, col, bend) in enumerate(((3.5, -14, 19.0, 7.2, VIOLET, 0.0), (-5.5, -13, 11.0, 4.0, BLUE, -0.8), (12.0, -12.5, 12.0, 4.2, VIOLET, 0.9), (-20, -11, 12.5, 5.0, TEAL, -0.6), (-26, 1.5, 8.6, 3.8, PINK, -0.5), (27.0, 2, 8.8, 3.6, BLUE, 0.5),
                                                 (22, -14, 10.5, 4.2, PINK, 0.6), (-13, 12.5, 5.4, 2.4, TEAL, -0.3), (18, 9.5, 5.0, 2.3, PINK, 0.3), (-22.5, 5.8, 4.4, 1.9, PINK, 0.3), (-15.5, -15.5, 5.0, 2.1, TEAL, 0.2), (29, -4.5, 4.2, 1.8, TEAL, 0.1), (-9.5, -22, 7.0, 3.0, VIOLET, -0.2), (14, -23, 6.4, 2.8, TEAL, 0.2))):
        a, b, g = mushroom_one(t, r, *col, seed=k, bend=bend, dots=10 if r > 4 else 6)
        y = isl.height(x, z)
        isl.set(a, x, z, 0, low=b, y=y, clear=max(1.3, r * 0.36))
        glow.set(g, (x, y, z))
    gems = (("#38c8ea", "#d8fbff"), ("#d05af0", "#ffd8ff"), ("#5a8cf5", "#dce8ff"))
    for k, (x, z, t) in enumerate(((7.5, -5.0, 3.6), (-3.5, -5.6, 3.2), (9.5, -7.6, 4.2), (-8, -8.4, 3.0), (-14.5, 8.2, 3.0), (22, 6.2, 3.4), (12.5, 1.5, 2.2), (-27.5, -6, 2.8), (2.0, 21.0, 2.4), (26, -11, 2.6), (-3, 12.6, 2.2))):
        y = isl.height(x, z)
        glow.set(crystals(5, t, *gems[k % 3], k), (x, y, z), k)
        isl.free.append((x, z, 1.1))
        solid(low, [(x - 0.9, y, z), (x + 0.9, y, z), (x, y, z + 0.9), (x, y + t * 0.8, z)], [(0, 1, 2), (0, 1, 3), (1, 2, 3), (2, 0, 3)], [lin(gems[k % 3][0])] * 4)
        h.set(lump((1.5, 1.3, 0.4), DUSK[0], DUSK[1], k, 7, 2, 0.1, True), (x, y - 0.1, z))
    isl.pier(8, 24.4, 38.4, 1.45)
    lantern(h, glow, 5.2, 1.7, 23.8, 3.4, 0.9, 1.57, WOOD_DARK)
    lantern(h, glow, 10.8, 1.7, 23.6, 3.4, 0.9, -1.57, WOOD_DARK)
    isl.stops = {"giant": (0.5, -7.6), "mushrooms": (-20, -3.6), "crystals": (18, 2.4), "steps": (4, 8)}
    isl.digs = [(-7, 14), (25, -8), (-26, -14), (8, -20), (12.8, 18)]
    isl.free += [(a, b, 1.4) for a, b in isl.digs] + [(a, b, 1.2) for a, b in isl.stops.values()]
    fronds = ("#2f7f9c", "#6fe0c8")
    for p, n, s in ((main, 26, 3), (upper, 10, 4), (first, 8, 5)):
        isl.scatter(lambda k: fern(1.3, 6, k, fronds) if k % 3 == 0 else flower(k, ("#ff8fe0", "#9af8ff", "#ffe0ff")) if k % 3 == 1 else grass(k, ("#2f7f8c", "#7ae0c0")), n, p, (0.8, 1.4), s, 1.3)
    isl.scatter(lambda k: bush(1.1, k, ("#4fa89c", "#2c6a84")), 9, main, (0.8, 1.2), 8, 2.4, low=lambda k: bush_low(1.1, ("#4fa89c", "#2c6a84")))
    for p, n in ((main, 11), (first, 4)):
        spread(isl, p, lambda k: chunk(1.6, 1.4, 1.8, k, 6, DUSK, None, deep=2, taper=0.6), n, 1.6, 4, 0.0, clear=lambda x, z: z > 19 and x > -6)
    isl.finish()


NIGHT = ("#4f4f86", "#2f2f5e", "#7a78b0")


def night():
    """Dark rocks where everything that grows shines turquoise."""
    isl = Island("night")
    colors = ("#3b5a8a", "#2f4274", "#4f86a0")
    first = isl.plate(polar([8.5, 9.5, 9, 9, 9, 10, 10, 9], (6, 17.5)), 1.7, colors, NIGHT, seed=3)
    main = isl.plate([(0, 13), (11, 11), (22, 12), (30, 7), (34, -3), (28, -14), (16, -19), (4, -23), (-9, -28), (-24, -26), (-33, -14), (-30, 0), (-20, 8), (-9, 12)], 3.4, colors, NIGHT, seed=2)
    upper = isl.plate(polar([7.5, 9, 10, 9, 9.5, 11, 10.5, 9], (-17, -12)), 6.6, colors, NIGHT, 2.6, over=main, seed=5)
    way_, pebbles = ("#5f86a8", "#46608c"), ("#8fd0d8", "#5f8fb4")
    isl.path(first, [(7, 26), (7, 19), (6, 13)], *way_, 3.2, stone=pebbles)
    isl.path(main, [(5.6, 12), (3, 6), (-3, 0), (-6, -7)], *way_, 3.4, stone=pebbles)
    isl.path(main, [(3, 6), (12, 4), (20, 1)], *way_, 3.0, stone=pebbles)
    isl.path(upper, [(-10, -9.5), (-14, -10)], *way_, 3.0, stone=pebbles)
    isl.ground()
    h, low, glow = isl.near, isl.low, isl.glow
    isl.climb(main, (5.4, 9), (6.6, 18), 3.4, "#7f9cc0", "#454a80")
    isl.climb(upper, (-13, -10.2), (-3, -7.6), 3.0, "#7f9cc0", "#454a80")
    # mountains with shining cracks
    for k, (x, z, rx, rz, t, s) in enumerate(((-22, -17, 5.6, 5.0, 15.0, 8), (-27, -12, 4.4, 4.2, 9.0, 7), (-15.5, -20, 4.6, 4.0, 10.5, 7), (-28.5, -19, 4.0, 3.6, 7.0, 7), (22, -10, 5.4, 4.6, 11.0, 8), (28, -5, 4.2, 4.0, 7.5, 7), (15.5, -14, 4.2, 3.6, 6.8, 7))):
        y = isl.height(x, z) - 0.2
        for g, q in ((h, False), (low, True)):
            g.set(chunk(rx, rz, t, 20 + k, s, NIGHT, "#3f8f9c", "#2f5a80", 0.7, 0.45, low=q, slant=0.25), (x, y, z))
        isl.free.append((x, z, rx * 0.95))
    leaves = ("#17a8a4", "#8ffbe0")
    for px, pz, t, l, a, s in ((26.5, 4, 8.8, 2.2, 1.3, 1), (22, 7.5, 7.2, 1.8, 0.4, 2), (13, -9, 8.4, 1.8, -0.4, 3), (-12.5, 7.5, 8.6, 2.2, -0.8, 4), (-24.5, -3.5, 8.8, 2.0, -1.2, 5), (0, -18.5, 9.0, 1.8, 2.8, 6), (0.5, 17.5, 6.6, 1.8, -1.2, 7)):
        y = isl.height(px, pz)
        for g, q in ((h, False), (low, True)):
            one = palm(t, l, a, s, colors=leaves, wood=("#6a62a0", "#3b3768"), low=q)
            if not q:  # its leaves shine by themselves
                shine = Heap()
                parts = one.parts[SKIN]
                shine.parts["glow"] = [p for p in parts if p[0][:, 2].max() > t * 0.9 and p[0][:, 2].min() > t * 0.3 and len(p[1]) > 16]
                one.parts[SKIN] = [p for p in parts if not any(p is r for r in shine.parts["glow"])]
                glow.set(shine, (px, y - 0.05, pz))
            else:
                one.parts[SKIN] = one.parts[SKIN][:1]
            g.set(one, (px, y - 0.05, pz))
        isl.free.append((px, pz, 0.9))
        glow.set(Heap().set(lump((0.3, 0.3, 0.32), "#d8fff2", "#5ff0d0", s, 6, 4, 0, low=-1.2, kind="glow")), (px + l * math.sin(a) + 0.3, y + t - 0.35, pz + l * math.cos(a) + 0.2))
    gems = (("#28d8d0", "#dcfff8"), ("#5a8cf5", "#dce8ff"), ("#b46af5", "#f6dcff"))
    for k, (x, z, t) in enumerate(((-12, -14.5, 3.4), (-9.0, -4.5, 2.6), (17.5, -5.8, 3.8), (9.5, -1.5, 2.4), (-18, 3.5, 3.2), (24.5, 0.5, 2.8), (12.5, 8.2, 2.4), (-22, -8.5, 3.4), (6, -15.5, 3.2), (11.8, 20.5, 2.2), (-27.5, -6.0, 2.6))):
        y = isl.height(x, z)
        glow.set(crystals(5, t, *gems[k % 3], k), (x, y, z), k)
        isl.free.append((x, z, 1.1))
        solid(low, [(x - 0.9, y, z), (x + 0.9, y, z), (x, y, z + 0.9), (x, y + t * 0.8, z)], [(0, 1, 2), (0, 1, 3), (1, 2, 3), (2, 0, 3)], [lin(gems[k % 3][0])] * 4)
        h.set(lump((1.5, 1.3, 0.4), NIGHT[0], NIGHT[1], k, 7, 2, 0.1, True), (x, y - 0.1, z))
    # a shining pond
    a, b = pool(3.4, 3)
    isl.set(a, 3.5, -6.0, low=b, clear=4.6)
    y = isl.height(3.5, -6.0)
    disc((3.5, y + 0.50, -6.0), 3.1, "#9ffbe4", "#2fd0c8", 18, h=glow, kind="glow")
    isl.pier(7, 24.4, 38.4, 1.45)
    lantern(h, glow, 4.2, 1.7, 23.8, 3.4, 0.9, 1.57, "#5a4a78", "#8ffbe8")
    lantern(h, glow, 9.8, 1.7, 23.6, 3.4, 0.9, -1.57, "#5a4a78", "#8ffbe8")
    isl.stops = {"pond": (-1.0, -1.6), "mountain": (-13.6, -9.4), "crystals": (18.5, 0.6), "palms": (-9, 3)}
    isl.digs = [(-19, -1), (8.5, 7.5), (12.0, 15.5), (27, 0), (-4, -21)]
    isl.free += [(a, b, 1.4) for a, b in isl.digs] + [(a, b, 1.2) for a, b in isl.stops.values()]
    for p, n, s in ((main, 34, 3), (upper, 8, 4), (first, 9, 5)):
        isl.scatter(lambda k: one_kind(fern(1.4, 6, k, ("#128a8c", "#7ff5dc")), "glow") if k % 2 == 0 else grass(k, ("#1f8f98", "#a0ffe8")), n, p, (0.8, 1.5), s, 1.3)
    isl.scatter(lambda k: Heap().set(lump((0.34, 0.34, 0.26), "#eafff8", "#4fe8d0", k, 6, 3, 0, kind="glow")), 14, main, (0.6, 1.3), 9, 1.2)
    glow_only = [p for p in h.parts.pop("glow", [])]
    if glow_only:
        glow.parts.setdefault("glow", []).extend(glow_only)
    low.parts.pop("glow", None)
    for p, n in ((main, 11), (first, 4)):
        spread(isl, p, lambda k: chunk(1.7, 1.5, 2.2, k, 6, NIGHT, None, deep=2, taper=0.55), n, 1.6, 4, 0.0, clear=lambda x, z: z > 19 and x > -6)
    isl.finish()


ALL = {"harbor": harbor, "palm_a": palm_a, "palm_b": palm_b, "palm_c": palm_c, "igloo": igloo, "temple": temple, "volcano": volcano, "mushroom": mushroom, "night": night}

if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for one in names or ALL:
        reset()
        print("model --- " + one)
        ALL[one]()
